"""Four guards let loose on random maps."""
import random
from screen import *

SOLID = (STONE_, BED); HOLDS = (STONE_, BED, LADDER, PLUG)
# CPU cycles since VSYNC. The picture starts late from about 3010, and the next frame from about 19640.
LATEST = 2995, 19625
MAPS = [*range(12), 142, 148]              # the last two once made a frame run long

def guard_map(rnd):
    """Five floors with few walls, joined by ladders one or two floors tall: room to chase in."""
    rows = [[rnd.choice('.' * 24 + '#') if r % 3 != 2 else rnd.choice('#' * 14 + '==-.~') for _ in range(28)] for r in range(13)]
    for _ in range(11):
        c, top = rnd.randrange(28), rnd.choice((2, 5, 8, 11))
        for r in range(top, min(13, top + rnd.choice((3, 3, 6)))): rows[r][c] = 'H'
    return [''.join(r) for r in rows]

def test_random_play_obeys_the_rules():
    """Four guards on random maps. Jack digs everywhere on half of them and mostly climbs on the others,
    so that guards come from above and from below. Every frame: 262 lines, no two guards
    share a row, the game's work is done with time to spare, nobody is inside stone or floating, nobody waits long for a plan, and no ember is ever
    lost."""
    part = int(os.environ.get('PART', 0)); parts = int(os.environ.get('PARTS', 1)); seen_states = set(); moves = dict(G_UP=0, G_DOWN=0, G_FALL=0)
    for seed in MAPS[part::parts]:
        rnd = random.Random(seed); rows = [r.replace('.', '*', 1) if rnd.random() < .6 else r for r in guard_map(rnd)]
        rows[0] = '.' * 28
        spots = []
        for r in range(1, 13):
            free = [c for c in range(28) if rows[r][c] == '.' and (r == 12 or rows[r + 1][c] in '#=H')]
            if free: spots.append((rnd.choice(free), r))
        rnd.shuffle(spots); s = Stage(rows, spots[0], spots[1:5]); c = s.c; c.watch(); total = c.peek('embers'); taken = 0; loose = [0] * 4; planless = [0] * 4; was = [''] * 4
        c.poke('stackGuard', 0xA5)
        for f in range(1500):
            if f % 14 == 0: keys = ''.join(k for k in 'UDLRF' if rnd.random() < (.4 if seed % 2 else dict(U=.9, F=0).get(k, .3)))
            c.poke('jackDead', 0); where = f'map {seed} frame {f}'
            jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0); drawn = guards_now(c)
            s.run(keys, 1); above, below = c.done_at()
            assert above <= LATEST[0] and below <= LATEST[1], f'{where}: too close to the limit: done at {above} and {below}'
            if f % 3 == seed % 3:           # the sprites, over whatever the background tables hold
                d = difference(seen(c), picture(None, jack, drawn, background_from(read_tables(c)))); assert not d, f'{where}: {d}'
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
            spans.sort(); assert all(a[1] < b[0] for a, b in zip(spans, spans[1:])), f'{where}: two guards share a row {spans}'
            held = sum(c.peek('guardHas', i) > 127 for i in range(4))
            assert s.count(EMBER) + held == c.peek('embers'), f'{where}: {s.count(EMBER)} on the map, {held} carried, {c.peek("embers")} left to collect'
        assert c.peek('stackGuard') == 0xA5, 'the stack ran into the variables'
    assert sum(moves.values()) >= 15, f'too little happened to prove anything: {moves}'
    if parts == 1: assert len(seen_states) >= 11, seen_states
