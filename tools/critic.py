"""Judges levels: what is wrong with them, in words.

    python3 tools/critic.py             all levels, in short
    python3 tools/critic.py 4 5         these, with every check, and pictures in build/critic
    python3 tools/critic.py a/file.txt  a sketch: everything but danger, which needs a level that is in the game

docs/superpowers/specs/2026-12-30-levels-design.md says what each check is for. Nick's verdicts come first: where the critic
disagrees with one, the critic is wrong. A level may break a rule on purpose if its file says why: "; ok standoffs: the reason"."""
import ctypes, functools, hashlib, multiprocessing as mp, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, 'harness'), os.path.join(ROOT, 'tests')]
import build_levels, core, replay, standoffs
from routes import Distances, COLS, ROWS
from screen import EMBER, Stage, WATCHMAN, place_now, seen

NAMES = dict(G='Stoker', R='Hothead', W='Watchman', B='Heavy')
REACHED, STUCK, HELD, START, ALIKE, NEAR, ROOM = 60, 60, 15, 180, 40, 8, 65          # the limits, see the design
CURVE = [(4, 0, 10), (8, 8, 16), (12, 14, 22), (16, 20, 28), (20, 26, 34), (24, 32, 40), (28, 38, 50), (32, 44, 54), (99, 52, 60)]
def band(level): return next((low, high) for last, low, high in CURVE if level <= last)

# ---- from the drawing ----------------------------------------------------------------------------
def alike(a, b):
    """How much of what is drawn is the same in both, in per cent. Embers don't count, nor does the bottom floor."""
    x, y = (''.join(build_levels.tiles(rows)[:13]).replace('*', '.').replace('^', '.') for rows in (a, b))
    both = [(p, q) for p, q in zip(x, y) if p != '.' or q != '.']; return sum(p == q for p, q in both) * 100 // len(both)

def dead_ends(rows):
    """Tiles where Jack can stand, but from where he can't get to every ember and the exit any more. Digging is allowed, and judged kindly."""
    plain = build_levels.tiles(rows); dist = Distances(plain); (jc, jr), = build_levels.spots(rows, 'J'); start = jr * COLS + jc
    goals = [(r * COLS + c, False) for r in range(ROWS) for c in range(COLS) if plain[r][c] == '*'] + [(plain[0].index('^'), True)]
    stands = lambda r, c: plain[r][c] in 'H-' or r < ROWS - 1 and plain[r][c] not in '#=' and plain[r + 1][c] in '#=H'
    can = [n for n in range(COLS * ROWS) if stands(*divmod(n, COLS)) and dist.to(n)[start] < 9999]
    return [divmod(n, COLS) for n in can if any(dist.to(g, last)[n] >= 9999 for g, last in goals)]

def joined(rows):
    """Embers with another one right beside them. A tile is a single dot of the background wide, so they look like one long bar."""
    return [(r, c) for r in range(ROWS) for c in range(COLS - 1) if rows[r][c:c + 2] == '**']

def at_wall(rows):
    """Embers right beside brick or bedrock, on the same row: they look like more of it"""
    return [(r, c) for r in range(ROWS) for c in range(COLS) if rows[r][c] == '*' and set(rows[r][max(0, c - 1):c + 2]) & set('#=')]

def over_floor(rows):
    """Ropes right above a floor. They are no use there, and nobody can dig below a rope."""
    return [(r, c) for r in range(ROWS - 1) for c in range(COLS) if rows[r][c] == '-' and rows[r + 1][c] in '#=']

def reaches(ways):
    """For each stretch of floor, all those a guard can get to from it"""
    out = {}
    for n in ways:
        todo, out[n] = [n], {n}
        while todo:
            for to, _, _ in ways[todo.pop()]:
                if to not in out[n]: out[n].add(to); todo.append(to)
    return out

def lost(rows):
    """Floor where a guard could put an ember down and Jack couldn't get it. Only Stokers and Hotheads take embers."""
    plain = build_levels.tiles(rows); segs, seg, ways = standoffs.stretches(rows); reach = reaches(ways); dist = Distances(plain); (jc, jr), = build_levels.spots(rows, 'J')
    his = {n for c, r in build_levels.spots(rows, 'GR') for n in reach[seg[r, c]]}
    return [(r, c) for (r, c), n in sorted(seg.items()) if n in his and plain[r][c] in '.*' and dist.to(r * COLS + c)[jr * COLS + jc] >= 9999]

def cornered(rows):
    """[(row, first, last column)] of floors with fewer than two ways off and nothing to dig, that a guard can get to: he comes by the only way there is"""
    plain = build_levels.tiles(rows); segs, seg, ways = standoffs.stretches(rows); reach = reaches(ways); out = []
    his = {n for c, r in build_levels.spots(rows, 'GRB') for n in reach[seg[r, c]]}; solid = lambda r, c: not 0 <= c < COLS or plain[r][c] in '#='
    for n, (r, a, z) in enumerate(segs):
        if n not in his or z - a < 5: continue
        off = {c for c in range(a, z + 1) if plain[r][c] == 'H' and r and not solid(r - 1, c) or plain[r + 1][c] not in '=#' or plain[r + 1][c] == '#' and plain[r][c] not in 'H-'}
        off |= {c for c, d in ((a, a - 1), (z, z + 1)) if not solid(r, d)}
        if len(off) < 2: out.append((r, a, z))
    return out

def needs_digging(rows):
    """Can't he finish by walking, climbing and falling alone? Certain, but for one thing: guards' heads, which he could walk on, don't count."""
    plain = [r.replace('#', '=') for r in build_levels.tiles(rows)]; dist = Distances(plain); (jc, jr), = build_levels.spots(rows, 'J')
    embers = [r * COLS + c for r in range(ROWS) for c in range(COLS) if plain[r][c] == '*']; way = lambda a, b, last=False: dist.to(b, last)[a] < 9999
    if not all(way(jr * COLS + jc, e) for e in embers): return True
    if not all(way(a, b) or way(b, a) for a in embers for b in embers): return True                 # no order in which he can get them all
    return not any(all(way(a, e) for a in embers) and way(e, plain[0].index('^'), True) for e in embers)

@functools.lru_cache
def guess(): return build_levels.pack([build_levels.read(build_levels.path(n)) for n in range(1, build_levels.count() + 1)])[0]
def room(rows):
    """Bytes on the cartridge"""
    return (len(build_levels.pack_map(build_levels.cells(rows), guess())) + len(build_levels.pack_people(rows)) + 7) // 8

# ---- in the real game ----------------------------------------------------------------------------
def stage(rows, level=13):
    guards = [(c, r, 'GRWB'.index(rows[r][c])) for c, r in build_levels.spots(rows, 'GRWB')]
    return Stage(build_levels.tiles(rows)[:13], build_levels.spots(rows, 'J')[0], guards, level), guards

def tour(rows, places=12):
    """Jack stands where the embers are, 7 seconds each, and can't be caught. How many of these places does a guard get to, of those he could
    walk to (not into a chamber that Jack has to dig open)? How much of the time
    is a guard who hunts on the wrong row for over 8 seconds, though he could walk to Jack? How long is an ember held?"""
    spots = [(c, r) for r in range(ROWS) for c in range(COLS) if rows[r][c] == '*']; random.Random(1).shuffle(spots); spots = (spots * places)[:places]
    segs, seg, ways = standoffs.stretches(rows); reach = reaches(ways)
    s, guards = stage(rows); open_ = {k for k, (col, row) in enumerate(spots) if any(seg.get((row, col)) in reach[seg[r, c]] for c, r, _ in guards)}; c = s.c; n = len(guards); row_of = [None] * n; since = [0] * n; able = [0] * n; stuck = [0] * n; reached = set(); held = [0] * n; longest = 0; f = 0
    for k, (col, row) in enumerate(spots):
        for t in range(420):
            if t < 3 or c.peek('jackY') != row * 12: c.poke('jackX', col * 4); c.poke('jackY', row * 12)
            c.frame(); c.poke('jackDead', 0); c.poke('embers', 9); f += 1
            for i in range(n):
                x, y = c.peek('guardX', i), c.peek('guardY', i); at = (y + 6) // 12, (x + 2) // 4
                held[i] = held[i] + 1 if c.peek('guardHas', i) > 127 else 0; longest = max(longest, held[i])
                if at[0] > 12: row_of[i] = None; continue                                              # destroyed, not back yet
                if row_of[i] != at[0]: row_of[i], since[i] = at[0], f
                if abs(x - col * 4) < 6 and abs(y - row * 12) < 12: reached.add(k)
                if guards[i][2] != WATCHMAN and at[0] != row and at in seg and seg.get((row, col)) in reach[seg[at]]: able[i] += 1; stuck[i] += f - since[i] > 480
    hunters = [i for i in range(n) if guards[i][2] != WATCHMAN]
    return dict(reached=len(reached & open_) * 100 // max(1, len(open_)), shut=100 - len(open_) * 100 // len(spots), stuck=sum(stuck[i] * 100 // max(1, able[i]) for i in hunters) // max(1, len(hunters)), held=longest / 60)

def fair_start(rows):
    """Frames until he is caught if he doesn't move at all, 180 at most"""
    s, _ = stage(rows)
    for f in range(START):
        s.c.frame()
        if s.caught: return f
    return START

def danger(level, keys):
    """How often he is caught if he pauses for 1.5 seconds, at points a third of a second apart along this solution"""
    c = replay.begin(level); size = c.lib.bf_state_size(); room = ctypes.create_string_buffer(size); tried = caught = f = 0
    for stick, n in keys:
        for _ in range(n):
            c.joy(stick); c.frame(); f += 1
            if replay.out(c): return caught * 100 // max(1, tried)
            if c.peek('jackDead'): raise RuntimeError(f'level {level}: he is caught after {f / 60:.0f} seconds')
            if f % 20: continue
            c.lib.bf_save(room, size); state = room.raw; c.joy(); tried += 1
            for _ in range(90):
                c.frame()
                if c.peek('jackDead'): caught += 1; break
            c.lib.bf_restore(state, size)
    raise RuntimeError(f'level {level}: the solution does not finish it')

# ---- all together --------------------------------------------------------------------------------
def exceptions(lines):
    out = {}
    for l in lines:
        m = re.match(r'; ok (\w+):\s*(.*)', l)
        if m and not m[2]: raise SystemExit(f'an exception needs a reason: {l}')
        if m: out[m[1]] = m[2].strip()
    return out

def routes(level):
    """The recorded solution and the ones that `solve.py` found with more care for guards"""
    first = replay.keys_path(level); there = os.path.join(ROOT, 'build/routes'); start = f'{level:02d}-{stamp(level)}-'
    return [p for p in [first] + [os.path.join(there, f) for f in sorted(os.listdir(there) if os.path.isdir(there) else []) if f.startswith(start)] if os.path.exists(p)]
def stamp(level):
    """Changes when the drawing does. When the game does, a route may not finish any more; then it doesn't count"""
    return hashlib.sha1('\n'.join(build_levels.read(build_levels.path(level))).encode()).hexdigest()[:8]

def judge(what):
    """what: a level's number or a file. Returns the facts and what is wrong, as [(check, words, [marks: first column, row, last column, row])]"""
    level = int(what) if str(what).isdigit() else None; path = build_levels.path(level) if level else what
    text = [l.rstrip('\n') for l in open(path)]; rows = build_levels.read(path); wrong = []; facts = {}
    say = lambda check, words, marks=(): wrong.append((check, words, list(marks)))
    for w in build_levels.problems(rows): say('drawing', w)
    for kind, (r, c), where in standoffs.locked(rows):
        say('standoffs', f'the {NAMES[kind]} who starts on row {r} can be shut in for ever on ' + ', '.join(f'row {a} columns {b}-{d}' for a, b, d in where), [(b, a, d, a) for a, b, d in where])
    ends = dead_ends(rows)
    if ends: say('ends', f'Jack can get to {len(ends)} tiles from where he can\'t finish, such as row {ends[0][0]} column {ends[0][1]}', [(c, r, c, r) for r, c in ends])
    pairs, ropes = joined(rows), over_floor(rows)
    if pairs: say('joined', f'{len(pairs)} times two embers side by side, which look like one: row {pairs[0][0]} column {pairs[0][1]}', [(c, r, c + 1, r) for r, c in pairs])
    walls = at_wall(rows)
    if walls: say('walls', f'{len(walls)} embers right beside brick, which look like part of it: row {walls[0][0]} column {walls[0][1]}', [(c, r, c, r) for r, c in walls])
    if ropes: say('ropes', f'a rope runs over floor on {len(ropes)} tiles, where nobody can dig: row {ropes[0][0]} column {ropes[0][1]}', [(c, r, c, r) for r, c in ropes])
    gone = lost(rows)
    if gone: say('lost', f'a guard can put an ember down on {len(gone)} tiles where Jack can\'t get it, such as row {gone[0][0]} column {gone[0][1]}', [(c, r, c, r) for r, c in gone])
    traps = cornered(rows)
    if traps: say('cornered', f'a guard can trap Jack on row {traps[0][0]} columns {traps[0][1]}-{traps[0][2]}: nothing to dig there, and at most one way off', [(a, r, z, r) for r, a, z in traps])
    facts['bytes'] = room(rows)
    if facts['bytes'] > ROOM: say('room', f'takes {facts["bytes"]} bytes')
    if (not level or level > 2) and not needs_digging(rows): say('idea', 'can be finished without digging')
    t = tour(rows); facts.update(t)
    if t['reached'] < REACHED: say('hunting', f'a guard gets to Jack in only {t["reached"]}% of the places')
    if t['shut'] > 50: say('hunting', f'no guard can walk to {t["shut"]}% of the embers')
    if t['held'] > HELD: say('embers', f'an ember is held for {t["held"]:.0f} seconds')
    f = fair_start(rows)
    if f < START: say('start', f'he is caught after {f / 60:.1f} seconds if he waits at the start')
    for n in range(1, build_levels.count() + 1):
        if n != level and level and alike(rows, build_levels.read(build_levels.path(n))) > ALIKE: say('sameness', f'{alike(rows, build_levels.read(build_levels.path(n)))}% like level {n}')
    if level:
        low, high = band(level); found = []
        for p in routes(level):
            try: found.append(danger(level, replay.read(p)))
            except RuntimeError:
                if p == replay.keys_path(level): say('solution', f'{os.path.basename(p)} does not finish it')
        if found:
            facts['danger'] = min(found); facts['routes'] = len(found)
            if not low - NEAR <= min(found) <= high + NEAR: say('danger', f'danger {min(found)}%, should be {low} to {high}')
    ok = exceptions(text); return dict(what=what, name=text[0].strip('; ').split('. ')[0], rows=rows, facts=facts, wrong=[w for w in wrong if w[0] not in ok], meant=ok)

def picture(j, path):
    """The level as the game draws it, with a frame round each spot that something is wrong with"""
    s, _ = stage(j['rows'], j['what'] if isinstance(j['what'], int) else 13); s.c.poke('hold', 1); s.c.frame(2); lines = [bytearray(r[24:136]) for r in seen(s.c)]
    for _, _, marks in j['wrong']:
        for a, b, c, d in marks:
            for x in range(a * 4, c * 4 + 4): lines[b * 12][x] = lines[d * 12 + 11][x] = 0x1E
            for y in range(b * 12, d * 12 + 12): lines[y][a * 4] = lines[y][c * 4 + 3] = 0x1E
    was, core.W = core.W, 112; core.png([bytes(l) for l in lines], path, 6, 3); core.W = was

def check(what):
    """Stops with a sentence if the drawing is no use at all. In a worker process that would only leave the others waiting"""
    path = build_levels.path(what) if isinstance(what, int) else what; bad = [w for w in build_levels.problems(build_levels.read(path)) if w.startswith('nothing to stand on')]
    if bad: raise SystemExit(f'{path}: {bad[0]}')

def work(job):
    what, draw = job; j = judge(what)
    if draw: os.makedirs(os.path.join(ROOT, 'build/critic'), exist_ok=True); picture(j, os.path.join(ROOT, 'build/critic', f'{what:02d}.png' if isinstance(what, int) else os.path.basename(what)[:-4] + '.png'))
    return j

if __name__ == '__main__':
    asked = [int(a) if a.isdigit() else a for a in sys.argv[1:]]; jobs = [(w, bool(asked)) for w in asked or range(1, build_levels.count() + 1)]
    for what, _ in jobs: check(what)
    with mp.get_context('spawn').Pool(min(len(jobs), 6), maxtasksperchild=8) as pool:
        bad = total = 0
        for j in pool.imap(work, jobs):
            f = j['facts']; bad += bool(j['wrong']); total += f['bytes']
            print(f"{j['name']}: {'has faults' if j['wrong'] else 'passes'}   guards get to Jack {f['reached']}%, stuck {f['stuck']}%, ember held {f['held']:.0f} s, {f['bytes']} bytes" + (f", danger {f['danger']}% ({f['routes']} routes)" if 'danger' in f else ''))
            for check, words, _ in j['wrong']: print(f'    {check}: {words}')
            for check, why in j['meant'].items(): print(f'    ({check} is meant to be so: {why})')
            sys.stdout.flush()
    print(f'{total / len(jobs):.1f} bytes a level on average; 35 levels fit at {build_levels.ROOM // 35}')
    sys.exit(bad > 0)
