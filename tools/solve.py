"""Finds joystick inputs that finish a level, by trying moves in the real game (Stella save states).

    python3 tools/solve.py 1 2 3        writes levels/01.keys and so on, for tests/test_levels.py

Best-first search in three orders at once: soonest finish, a greedier version of that, and fewest
embers left. A move is one tile of running, climbing or falling, a dig, or a short wait. What is
left to do is estimated from walking distances to the remaining embers, digging included."""
import ctypes as C, heapq, multiprocessing as mp, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'harness')]
import build_levels, replay

COLS, ROWS, TILE = 28, 14, 10                     # ten frames to cross a tile
STONE, BED, LADDER, ROPE, EMBER, FALSE, EXIT, HOLE, PLUG = range(1, 10)
STEPS = ('L', 'R', 'U', 'D', '')
MOVES = STEPS + ('F', 'DF')

# ---- in the worker processes: the real game ------------------------------------------------------
def tiles(c):
    m = C.string_at(c.lib.bf_cartram(), 2048); return bytes(v & 15 for v in m[1280:1476] + m[1536:1732])

def facts(c, frames):
    """What the search needs to know about a state."""
    p = c.peek; dead = p('jackDead')
    if dead == c.symbols['FINISHED']: return dict(frames=frames, done=True)
    if dead: return None
    t = tiles(c); loot = tuple(i for i, v in enumerate(t) if v == EMBER)
    guards = tuple(((p('guardY', i) + 6) // 12 * COLS + (p('guardX', i) + 2) // 4 if p('guardY', i) < 240 else -1, p('guardHas', i) > 127) for i in range(p('guards')))
    return dict(frames=frames, done=False, at=(p('jackY') + 6) // 12 * COLS + (p('jackX') + 2) // 4, half=p('jackY') % 12 > 2, loot=loot,
                holes=tuple(i for i, v in enumerate(t) if v in (HOLE, PLUG)), guards=guards, embers=p('embers'))

def work(level, jobs, results):
    c = replay.begin(level); size = c.lib.bf_state_size(); room = C.create_string_buffer(size)
    def save(): c.lib.bf_save(room, size); return room.raw
    results.put(('start', save(), facts(c, 0)))
    for number, state, digs in iter(jobs.get, None):
        out = []
        for keys in MOVES if digs else STEPS:
            c.lib.bf_restore(state, size); x0, y0 = c.peek('jackX'), c.peek('jackY'); played = []
            if 'F' in keys:
                before = tiles(c); c.joy(keys); c.frame(3); c.joy(); c.frame(11); played = [(keys, 3), ('', 11)]
                if sum(v == HOLE for v in tiles(c)) <= sum(v == HOLE for v in before): continue
            else:
                c.joy(keys); n = 0
                while n < 14:
                    c.frame(); n += 1; x, y = c.peek('jackX'), c.peek('jackY')
                    if c.peek('jackDead') or n >= TILE and (not keys or (x % 4 == 0 and y % 12 in (0, 1, 11))): break
                played = [(keys, n)]
                if keys and (x, y) == (x0, y0) and not c.peek('jackDead'): continue      # a wall
            now = facts(c, sum(n for _, n in played))
            if now: out.append((played, None if now['done'] else save(), now))
        results.put((number, out))

# ---- in the main process: the search -------------------------------------------------------------
class Distances:
    """Frames from every tile to a target, digging allowed. Optimistic about digging sideways."""
    def __init__(self, rows):
        self.rows = rows; self.known = {}
    def into(self, exit_open):
        back = [[] for _ in range(COLS * ROWS)]
        t = lambda c, r: BED if not 0 <= c < COLS or r >= ROWS else 0 if r < 0 else (LADDER if exit_open else 0) if self.rows[r][c] == '^' else build_levels.TILES.index(self.rows[r][c])
        wall = lambda v: v in (STONE, BED)
        for r in range(ROWS):
            for c in range(COLS):
                here, below = t(c, r), t(c, r + 1)
                if here == BED: continue
                held = here in (LADDER, ROPE) or below in (STONE, BED, LADDER)
                def go(c2, r2, cost):
                    if 0 <= c2 < COLS and 0 <= r2 < ROWS: back[r2 * COLS + c2].append((r * COLS + c, cost))
                if here == STONE:                                  # inside a brick somebody dug out
                    go(c, r + 1, TILE if not wall(below) else 40 if below == STONE else 9999)
                    for d in (-1, 1): go(c + d, r, 40 if t(c + d, r) != BED else 9999)
                    continue
                if not held: go(c, r + 1, TILE); continue
                for d in (-1, 1):
                    if not wall(t(c + d, r)):
                        go(c + d, r, TILE)
                        if t(c + d, r + 1) == STONE: go(c + d, r + 1, 34)
                if here == LADDER and not wall(t(c, r - 1)): go(c, r - 1, TILE)
                if not wall(below): go(c, r + 1, TILE)
                elif below == STONE: go(c, r + 1, 60)
        return back
    def to(self, target, exit_open=False):
        key = target, exit_open
        if key not in self.known:
            if exit_open not in self.known: self.known[exit_open] = self.into(exit_open)
            back = self.known[exit_open]; far = [1e9] * (COLS * ROWS); far[target] = 0; q = [(0, target)]
            while q:
                d, n = heapq.heappop(q)
                if d > far[n]: continue
                for m, cost in back[n]:
                    if d + cost < far[m]: far[m] = d + cost; heapq.heappush(q, (d + cost, m))
            self.known[key] = far
        return self.known[key]

def estimate(dist, now, exit_top):
    at, total = now['at'], 0
    left = list(now['loot']) + [g for g, has in now['guards'] if has and g >= 0]
    while left:
        n = min(left, key=lambda e: dist.to(e)[at]); total += dist.to(n)[at]; at = n; left.remove(n)
        if total >= 9999: return None
    return total + dist.to(exit_top, True)[at]

def worth_digging(dist, now):
    """Dig only to trap somebody close, on the way to an ember, or beside a hole that is already open."""
    at = now['at']; row, col = divmod(at, COLS)
    if row + 1 >= ROWS: return False
    if any(g >= 0 and abs(g // COLS - row) < 2 and abs(g % COLS - col) < 8 for g, _ in now['guards']): return True
    bricks = [at + COLS + d for d in (-1, 1) if 0 <= col + d < COLS and dist.rows[row + 1][col + d] == '#']
    if any(abs(h // COLS - row) < 3 and abs(h % COLS - col) < 4 for h in now['holes']): return bool(bricks)
    return any(dist.to(e)[b] + 34 <= dist.to(e)[at] < 1e9 for e in now['loot'] for b in bricks)

def solve(level, workers, limit, greeds=(1.5, 4), crowd=5):
    rows = build_levels.tiles(build_levels.read(build_levels.path(level))); dist = Distances(rows); t = time.time()
    exit_top = min(r * COLS + c for r in range(ROWS) for c in range(COLS) if rows[r][c] == '^')
    ctx = mp.get_context('spawn'); jobs, results = ctx.Queue(), ctx.Queue()
    team = [ctx.Process(target=work, args=(level, jobs, results), daemon=True) for _ in range(workers)]
    for w in team: w.start()
    try:
        starts = [results.get(timeout=60) for _ in team]; _, state, now = starts[0]
        nodes = [(None, [], 0, now)]; states = {0: state}; heaps = [[(0, 0)] for _ in range(3)]; turn = 0; seen = set(); crowds = {}; flying = tried = 0; best = now['embers']
        while (states or flying) and time.time() - t < limit:
            while states and flying < workers * 2:
                turn += 1; heap = heaps[turn % 3]
                while heap and heap[0][-1] not in states: heapq.heappop(heap)      # another order had it first
                if not heap: continue
                n = heapq.heappop(heap)[-1]; jobs.put((n, states.pop(n), worth_digging(dist, nodes[n][3]))); flying += 1
            number, out = results.get(timeout=60); flying -= 1; tried += 1
            for played, state, now in out:
                spent = nodes[number][2] + now['frames']; nodes.append((number, played, spent, now)); me = len(nodes) - 1
                if now['done']:
                    path, n = [], me
                    while n is not None: path[:0] = nodes[n][1]; n = nodes[n][0]
                    return path, spent, tried, time.time() - t, best
                best = min(best, now['embers'])
                key = now['at'], now['half'], now['loot'], now['holes'], now['guards']
                place = now['at'], now['half'], now['loot'], len(now['holes'])
                if key in seen or crowds.get(place, 0) >= crowd: continue
                h = estimate(dist, now, exit_top)
                if h is None: continue
                seen.add(key); crowds[place] = crowds.get(place, 0) + 1; states[me] = state
                for heap, order in zip(heaps, (spent + greeds[0] * h, spent + greeds[1] * h, now['embers'] * 1e5 + h + spent * .2)): heapq.heappush(heap, (order, me))
        return None, 0, tried, time.time() - t, best
    finally:
        for w in team: w.terminate()

if __name__ == '__main__':
    workers = int(os.environ.get('JOBS', 8)); limit = float(os.environ.get('LIMIT', 50)); bad = 0
    for level in map(int, sys.argv[1:]):
        path, frames, tried, took, best = solve(level, workers, limit)
        if path:
            replay.write(replay.keys_path(level), path, f'Finishes level {level} in {frames / 60:.0f} seconds. Found by tools/solve.py.')
            print(f'level {level}: finished in {frames / 60:.0f} s of play; {tried} states tried in {took:.0f} s')
        else: bad = 1; print(f'level {level}: NOT solved, {best} embers left at best; {tried} states tried in {took:.0f} s')
    sys.exit(bad)
