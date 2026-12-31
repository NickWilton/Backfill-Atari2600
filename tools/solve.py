"""Finds joystick inputs that finish a level, by trying moves in the real game (Stella save states).

    python3 tools/solve.py 1 2 3              writes levels/01.keys and so on, for tests/test_levels.py
    python3 tools/solve.py --careful 1 2 3    looks for two more routes, by keeping away from guards, for tools/critic.py: build/routes

Best-first search in three orders at once: soonest finish, a greedier version of that, and fewest
embers left. A move is one tile of running, climbing or falling, a dig, or a short wait. What is
left to do is estimated from walking distances to the remaining embers, digging included.
With PATIENT=1 it also tries long waits.
If the level has a recording already, every point of it that still works is a place to start from too."""
import ctypes as C, heapq, multiprocessing as mp, os, signal, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'harness')]
import build_levels, replay
from routes import Distances

COLS, ROWS, TILE = 28, 14, 10                     # ten frames to cross a tile
EMBER, HOLE, PLUG = 5, 8, 9
PATIENT = 'PATIENT' in os.environ                 # also tries long waits. Level 32 needs that: Jack lets the Watchmen walk past
STEPS = ('L', 'R', 'U', 'D', '') + (('Z',) if PATIENT else ())
MOVES = STEPS + ('F', 'DF')

# ---- in the worker processes: the real game ------------------------------------------------------
def tiles(c):
    m = C.string_at(c.lib.bf_cartram(), 2048); return bytes(v & 15 for v in m[1280:1476] + m[1536:1732])

def facts(c, frames):
    """What the search needs to know about a state."""
    p = c.peek; dead = p('jackDead')
    if replay.out(c): return dict(frames=frames, done=True)
    if dead: return None
    t = tiles(c); loot = tuple(i for i, v in enumerate(t) if v == EMBER)
    guards = tuple(((p('guardY', i) + 6) // 12 * COLS + (p('guardX', i) + 2) // 4 if p('guardY', i) < 240 else -1, p('guardHas', i) > 127) for i in range(p('guards')))
    return dict(frames=frames, done=False, at=(p('jackY') + 6) // 12 * COLS + (p('jackX') + 2) // 4, half=p('jackY') % 12 > 2, loot=loot,
                holes=tuple(i for i, v in enumerate(t) if v in (HOLE, PLUG)), guards=guards, embers=p('embers'))

def work(level, known, jobs, results):
    c = replay.begin(level); size = c.lib.bf_state_size(); room = C.create_string_buffer(size)
    def save(): c.lib.bf_save(room, size); return room.raw
    starts = [([], save(), facts(c, 0))]
    for keys, n in ((k, min(TILE, n - i)) for k, n in known for i in range(0, n, TILE)):
        c.joy(keys)
        for _ in range(n):
            c.frame()
            if c.peek('jackDead') or replay.out(c): break
        now = facts(c, n)
        if not now: break
        starts.append(([(keys, n)], None if now['done'] else save(), now))
        if now['done']: break
    results.put(('start', starts))
    for number, state, digs in iter(jobs.get, None):
        out = []
        for keys in MOVES if digs else STEPS:
            c.lib.bf_restore(state, size); x0, y0 = c.peek('jackX'), c.peek('jackY'); played = []
            if 'F' in keys:
                before = tiles(c); c.joy(keys); c.frame(3); c.joy(); c.frame(11); played = [(keys, 3), ('', 11)]
                if sum(v == HOLE for v in tiles(c)) <= sum(v == HOLE for v in before): continue
            else:
                most, least = (45, 45) if keys == 'Z' else (14, TILE)
                keys = keys.strip('Z'); c.joy(keys); n = 0
                while n < most:
                    c.frame(); n += 1; x, y = c.peek('jackX'), c.peek('jackY')
                    if c.peek('jackDead') or replay.out(c) or n >= least and (not keys or (x % 4 == 0 and y % 12 in (0, 1, 11))): break
                played = [(keys, n)]
                if keys and (x, y) == (x0, y0) and not (c.peek('jackDead') or replay.out(c)): continue      # a wall
            now = facts(c, sum(n for _, n in played))
            if now: out.append((played, None if now['done'] else save(), now))
        results.put((number, out))

# ---- in the main process: the search -------------------------------------------------------------
def estimate(dist, now, exit_top):
    at, total = now['at'], 0
    left = list(now['loot']) + [g for g, has in now['guards'] if has and g >= 0]
    while left:
        n = min(left, key=lambda e: dist.to(e)[at]); total += dist.to(n)[at]; at = n; left.remove(n)
        if total >= 9999: return None
    return total + dist.to(exit_top, True)[at]

def worth_digging(dist, now, exit_top):
    """Dig only to trap somebody close, on the way to an ember or at last the exit, or beside a hole that is already open."""
    at = now['at']; row, col = divmod(at, COLS)
    if row + 1 >= ROWS: return False
    if any(g >= 0 and abs(g // COLS - row) < 2 and abs(g % COLS - col) < 8 for g, _ in now['guards']): return True
    bricks = [at + COLS + d for d in (-1, 1) if 0 <= col + d < COLS and dist.rows[row + 1][col + d] == '#']
    if any(abs(h // COLS - row) < 3 and abs(h % COLS - col) < 4 for h in now['holes']): return bool(bricks)
    ways = [dist.to(e) for e in now['loot']] or [dist.to(exit_top, True)]
    return any(far[b] + 34 <= far[at] < 1e9 for far in ways for b in bricks)

def close(now):
    """How near guards are: up to 8 for each one on Jack's row or the next one"""
    row, col = divmod(now['at'], COLS); return sum(max(0, 8 - abs(g % COLS - col)) for g, _ in now['guards'] if g >= 0 and abs(g // COLS - row) < 2)

def solve(level, workers, limit, greeds=(1.5, 4), crowd=60, care=0):
    """care: how many frames longer a move seems for each step of closeness to a guard"""
    rows = build_levels.tiles(build_levels.read(build_levels.path(level))); dist = Distances(rows); t = time.time()
    exit_top = min(r * COLS + c for r in range(ROWS) for c in range(COLS) if rows[r][c] == '^')
    ctx = mp.get_context('spawn'); jobs, results = ctx.Queue(), ctx.Queue()
    known = replay.read(replay.keys_path(level)) if os.path.exists(replay.keys_path(level)) and not care else []
    team = [ctx.Process(target=work, args=(level, [] if i else known, jobs, results), daemon=True) for i in range(workers)]
    for w in team: w.start()
    try:
        starts = max((results.get(timeout=60)[1] for _ in team), key=len); _, state, now = starts[0]
        nodes = [(None, [], 0, now)]; costs = [0]; states = {0: state}; heaps = [[(0, 0)] for _ in range(3)]; turn = 0; seen = set(); crowds = {}; flying = tried = 0; best = now
        add = lambda spent, h, now, state, me: (states.__setitem__(me, state), [heapq.heappush(heap, (order, me)) for heap, order in zip(heaps, (spent + greeds[0] * h, spent + greeds[1] * h, now['embers'] * 1e5 + h + spent * .2))])
        def way(n):
            path = []
            while n is not None: path[:0] = nodes[n][1]; n = nodes[n][0]
            return path
        for played, state, now in starts[1:]:
            me = len(nodes); spent = nodes[-1][2] + now['frames']; nodes.append((me - 1, played, spent, now)); costs.append(spent)
            if now['done']: return way(me), spent, 0, time.time() - t, now
            h = estimate(dist, now, exit_top)
            if h is not None: add(spent, h, now, state, me)
        while (states or flying) and time.time() - t < limit:
            while states and flying < workers * 2:
                turn += 1; heap = heaps[turn % 3]
                while heap and heap[0][-1] not in states: heapq.heappop(heap)      # another order had it first
                if not heap: continue
                n = heapq.heappop(heap)[-1]; jobs.put((n, states.pop(n), worth_digging(dist, nodes[n][3], exit_top))); flying += 1
            number, out = results.get(timeout=60); flying -= 1; tried += 1
            for played, state, now in out:
                spent = nodes[number][2] + now['frames']; nodes.append((number, played, spent, now)); me = len(nodes) - 1
                if now['done']: return way(me), spent, tried, time.time() - t, best
                costs.append(costs[number] + now['frames'] + care * close(now))
                best = min(best, now, key=lambda x: x['embers'])
                key = now['at'], now['half'], now['loot'], now['holes'], now['guards']
                place = now['at'], now['half'], now['loot'], len(now['holes'])
                if key in seen or crowds.get(place, 0) >= crowd: continue
                h = estimate(dist, now, exit_top)
                if h is None: continue
                seen.add(key); crowds[place] = again = crowds.get(place, 0) + 1; h += (8 if PATIENT else 25) * again      # been here before: later
                add(costs[me], h, now, state, me)
        return None, 0, tried, time.time() - t, best
    finally:
        for w in team: w.terminate()

if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))             # so that `finally` stops the workers too
    workers = int(os.environ.get('JOBS', 8)); limit = float(os.environ.get('LIMIT', 50)); bad = 0
    if '--careful' in sys.argv:
        import critic
        os.makedirs(os.path.join(build_levels.ROOT, 'build/routes'), exist_ok=True)
        for level in [int(a) for a in sys.argv[1:] if a.isdigit()]:
            for care in map(int, os.environ.get('CARE', '4 12').split()):
                path, frames, tried, took, best = solve(level, workers, limit, care=care); print(f'level {level}, care {care}: ' + (f'{frames / 60:.0f} s of play, found in {took:.0f} s' if path else 'nothing found'), flush=True)
                if path: replay.write(os.path.join(build_levels.ROOT, f'build/routes/{level:02d}-{critic.stamp(level)}-{care}.keys'), path, f'Level {level}, keeping away from guards.')
        sys.exit()
    for level in map(int, sys.argv[1:]):
        path, frames, tried, took, best = solve(level, workers, limit)
        if path:
            replay.write(replay.keys_path(level), path, f'Finishes level {level} in {frames / 60:.0f} seconds. Found by tools/solve.py.')
            print(f'level {level}: finished in {frames / 60:.0f} s of play; {tried} states tried in {took:.0f} s')
        else: bad = 1; print(f'level {level}: NOT solved, best left embers at {[divmod(e, COLS) for e in best['loot']]} with Jack at {divmod(best['at'], COLS)} (row, column); {tried} states tried in {took:.0f} s')
    sys.exit(bad)
