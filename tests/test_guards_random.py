"""Four guards let loose on random maps."""
import random
from screen import *

SOLID = (STONE_, BED); HOLDS = (STONE_, BED, LADDER, PLUG)
# CPU cycles since VSYNC. The picture starts late from about 2875, and the next frame from about 19607.
LATEST = 2860, 19595
MAPS = [*range(24), 142, 148]              # the last two once made a frame run long

def guard_map(rnd):
    """Five floors with few walls, joined by ladders one or two floors tall: room to chase in."""
    rows = [[rnd.choice('.' * 24 + '#') if r % 3 != 2 else rnd.choice('#' * 14 + '==-.~') for _ in range(28)] for r in range(13)]
    for _ in range(11):
        c, top = rnd.randrange(28), rnd.choice((2, 5, 8, 11))
        for r in range(top, min(13, top + rnd.choice((3, 3, 6)))): rows[r][c] = 'H'
    return [''.join(r) for r in rows]

def test_random_play_obeys_the_rules():
    """Four guards of every kind on random maps. Jack digs everywhere on half of them and mostly climbs on the others,
    so that guards come from above and from below. Every frame: 262 lines, no two guards
    share a row, the game's work is done with time to spare, nobody is inside stone or floating, nobody waits long for a plan, and no ember is ever
    lost."""
    part = int(os.environ.get('PART', 0)); parts = int(os.environ.get('PARTS', 1)); seen_states = set(); moves = dict(G_UP=0, G_DOWN=0, G_FALL=0)
    for seed in MAPS[part::parts]:
        rnd = random.Random(seed); rows = [r.replace('.', '*', 1) if rnd.random() < .6 else r for r in guard_map(rnd)]
        if seed % 3 != 1: rows = [''.join('*' if ch == '.' and rnd.random() < .25 else ch for ch in r) for r in rows]      # plenty to pick up while holes close and he falls
        rows[0] = '.' * 28
        spots = []
        for r in range(1, 13):
            free = [c for c in range(28) if rows[r][c] == '.' and (r == 12 or rows[r + 1][c] in '#=H')]
            if free: spots.append((rnd.choice(free), r))
        rnd.shuffle(spots); kinds = [seed % 4, STOKER, STOKER, 0 if seed % 4 == WATCHMAN else seed // 4 % 4]; s = Stage(rows, spots[0], [(*at, k) for at, k in zip(spots[1:5], kinds)]); c = s.c; c.watch(); total = c.peek('embers'); taken = 0; loose = [0] * 4; planless = [0] * 4; was = [''] * 4
        c.poke('stackGuard', 0xA5); order = []
        for f in range(1500):
            if f % 14 == 0: keys = ''.join(k for k in 'UDLRF' if rnd.random() < (.4 if seed % 2 else dict(U=.9, F=0).get(k, .3)))
            c.poke('jackDead', 0); where = f'map {seed} frame {f}'
            jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0); drawn = guards_now(c)
            s.run(keys, 1); above, below = c.done_at()
            assert above <= LATEST[0] and below <= LATEST[1], f'{where}: too close to the limit: done at {above} and {below}'
            if f % 3 == seed % 3:           # the sprites, over whatever the background tables hold
                d = difference(seen(c), picture(None, jack, drawn, place_now(c), background_from(read_tables(c), place_now(c)))); assert not d, f'{where}: {d}'
            spans = []
            for i in range(4):
                st = s.state(i); seen_states.add(st)
                if st != was[i] and st in moves: moves[st] += 1
                was[i] = st; planless[i] = planless[i] + 1 if st == 'G_READY' and c.peek('guardPlan', i) == 255 else 0
                assert planless[i] < 40, f'{where}: guard {i} has no plan after {planless[i]} frames'
                if st == 'G_GONE': continue
                x, y = c.peek('guardX', i), c.peek('guardY', i); spans.append((y // 12, (y + 11) // 12))
                col, row = (x + 2) // 4, (y + 6) // 12; here = tile(c, col, row)
                assert here not in SOLID, f'{where}: guard {i} ({st}) inside stone at {col},{row}'
                below = tile(c, col, row + 1) if row < 13 else BED
                free = st in ('G_ARRIVED', 'G_READY') and here not in (LADDER, ROPE, HOLE) and below not in HOLDS + (HOLE,)
                loose[i] = loose[i] + 1 if free else 0
                assert loose[i] < 60, f'{where}: guard {i} floating at {col},{row}'
            now = [i for y, i in sorted((c.peek('guardY', i), i) for i in range(4) if s.state(i) != 'G_GONE')]; both = set(now) & set(order)
            assert [i for i in now if i in both] == [i for i in order if i in both], f'{where}: guards have passed each other'
            order = [i for i in now]      # one who comes back does so at the top
            spans.sort(); assert all(a[1] < b[0] for a, b in zip(spans, spans[1:])), f'{where}: two guards share a row {spans}'
            held = sum(c.peek('guardHas', i) > 127 for i in range(4))
            assert s.count(EMBER) + held == c.peek('embers'), f'{where}: {s.count(EMBER)} on the map, {held} carried, {c.peek("embers")} left to collect'
        assert c.peek('stackGuard') == 0xA5, 'the stack ran into the variables'
    assert sum(moves.values()) >= 15, f'too little happened to prove anything: {moves}'
    if parts == 1: assert len(seen_states) >= 11, seen_states

def test_the_busiest_moments_never_make_a_frame_run_long():
    """Jack falls down a shaft full of embers, or climbs and digs beside one, while twelve holes close around him and four guards hunt.
    Every tenth frame is also tried with all of it at once: two holes due, one to close and one to fill, everybody moving, and Fire just
    pressed. Once in 200,000 frames of play that came about, and the frame ran long."""
    part = int(os.environ.get('PART', 0)); parts = int(os.environ.get('PARTS', 1)); worst = {}
    for run in range(part, 8, parts):
        rnd = random.Random(run); gap = '.' * 14 + '*' + '.' * 6 + 'H' + '.' * 6; floor = '#' * 14 + '*' + '#' * 6 + 'H' + '#' * 6
        s = Stage([gap, gap, floor] * 4 + [gap.replace('H', '.')], (14, 0), [(6 + 5 * i, 1 + 3 * i, (run + i) % 4 if i == 1 else STOKER) for i in range(4)]); c = s.c; c.watch(); m = c.lib.bf_cartram(); y = c.symbols
        if run > 3:                                                  # the fastest they get, in round 8
            c.poke3('GRUN', 107); c.poke3('GCLIMB', 255)
            for i in range(4):
                for n, v in kind_numbers(c, s.kinds[i]).items(): c.poke3(n, v, i)
        c.mute = run % 2 == 1; c.switches()                          # half of it with all the sound effects instead of the theme
        at = lambda col, row: 1024 + 256 * (1 + row // 7) + (row % 7) * 28 + col
        page0 = lambda n, i: 1024 + (y[n] & 255) + i
        holes = [(col, row) for row in (2, 5, 8, 11) for col in rnd.sample([1, 4, 9, 12, 16, 18, 24, 26], 3)]; got = 0
        for i, (col, row) in enumerate(holes): m[page0('HOLEC', i)], m[page0('HOLER', i)], m[page0('HOLET', i)] = col, row, 2 + 2 * i
        for f in range(1500):
            if f % 90 == 0:
                s.put(14 if f % 180 else 21, 0); c.poke('jackY', 0)
                for r in range(1, 12): m[at(14, r)] = EMBER
            c.poke('embers', 40); c.poke('jackDead', 0); c.poke3('SNDPOS', c.peek3('SNDPOS'))
            for i, (col, row) in enumerate(holes[:11] if not c.peek('digTime') else ()):          # a slot must stay free while he digs, as in play
                if m[page0('HOLET', i)] == 0: m[page0('HOLEC', i)], m[page0('HOLER', i)] = col, row; m[page0('HOLET', i)] = rnd.randrange(4, 28); m[at(col, row)] = HOLE
            if f % 10 == 0:
                here = c.save(); due = [i for i in range((c.peek('frame') + 1) % 2, 12, 2) if m[page0('HOLET', i)] > 1][:2]
                for keys in ('DF', 'F', 'D', ''):
                    for left in (9, 25):
                        for i, n in zip(due, (2, left)): m[page0('HOLET', i)] = n
                        for i in range(4): c.poke3('STEPACC', 255, i)
                        for n, v in dict(climbAcc=255, runAcc=255, fireOld=0).items(): c.poke(n, v)
                        c.joy(keys); lines = c.frame(); above, below = c.done_at(); c.restore(here)
                        assert lines == 262 and below <= LATEST[1], f'run {run} frame {f}, all at once with {keys!r}: {lines} lines, done at {above} and {below}'
            before = c.peek('embers'); c.joy(rnd.choice(('L', 'R', 'D', '', 'F')) if f % 180 < 90 else rnd.choice(('U', 'D', 'R', 'F', 'DF'))); lines = c.frame(); above, below = c.done_at(); got += c.peek('embers') < before
            assert lines == 262 and above <= LATEST[0] and below <= LATEST[1], f'run {run} frame {f}: {lines} lines, done at {above} and {below}'
        assert got > 40, f'only {got} embers picked up'
        assert c.lib.bf_wrong_port() == 0, f'run {run}: {c.lib.bf_wrong_port()} uses of the cartridge memory through the wrong address'
