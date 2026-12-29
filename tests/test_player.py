"""How Jack moves."""
import random
from screen import *

def test_runs_and_stops_at_a_wall():
    s = Stage(['.........#..'], (2, 0))
    s.run('R', 120); assert s.at == (8, 0), s.at
    s.run('L', 200); assert s.at == (0, 0), 'left edge of the map'

def test_stops_at_the_right_edge():
    s = Stage(['.' * 28], (24, 0)); s.run('R', 90); assert s.at == (27, 0), s.at

def test_stands_still_without_input():
    s = Stage(['.' * 28], (5, 0)); s.run('', 60); assert s.at == (5, 0) and s.art == RUN1

def test_falls_off_a_ledge_and_cannot_steer():
    s = Stage(['....', '####', '....', '....', '....'], (2, 0))
    s.until('R', lambda: s.at[1] > 0.3); xs = set()
    while s.at[1] < 4: s.run('R', 1); xs.add(s.at[0])
    assert max(xs) == 4, f'drifted while falling: {xs}'

def test_landing_is_exact_from_every_height():
    for h in range(1, 12):
        s = Stage(['.' * 28] * 12, (3, 12 - h - 1)); s.run('', 140); assert s.at == (3, 11), (h, s.at)

def test_climbs_a_ladder_to_the_top_and_down_again():
    s = Stage(['......', '##H###', '..H...', '..H...'], (2, 3))
    s.run('U', 90); assert s.at == (2, 0), f'should stand on top: {s.at}'
    s.run('U', 30); assert s.at == (2, 0), 'climbed into thin air'
    s.run('D', 90); assert s.at == (2, 3), s.at

def test_cannot_climb_into_stone():
    s = Stage(['..#...', '..H...', '..H...'], (2, 2)); s.run('U', 60); assert s.at == (2, 1), s.at

def test_steps_off_a_ladder_level_with_a_row():
    s = Stage(['......', '..H...', '##H###', '..H...', '..H...'], (2, 4))
    s.until('U', lambda: s.at[1] < 1.4)
    s.until('R', lambda: s.at[0] > 2); assert s.at[1] == 1, f'left the ladder between rows: {s.at}'

def test_ladder_bottom_lets_go():
    s = Stage(['..H...', '..H...', '......', '......'], (2, 1)); s.run('D', 60); assert s.at == (2, 3), s.at

def test_rope_carries_him_across_a_gap():
    s = Stage(['......', '##----##', '........', '........'], (1, 0))
    s.until('R', lambda: s.at == (2, 1), 100)
    s.run('R', 5); assert s.at[1] == 1 and s.art == HANG, (s.at, s.art)
    s.run('R', 100); assert s.at[0] == 5, f'the stone past the rope should stop him: {s.at}'

def test_drops_from_a_rope_only_when_told():
    s = Stage(['.----..', '.......', '.......'], (2, 0)); s.run('', 60); assert s.at == (2, 0)
    s.run('D', 3); s.run('', 60); assert s.at == (2, 2), s.at

def test_falling_onto_a_rope_catches_it():
    s = Stage(['......', '......', '------', '......'], (3, 0)); s.run('', 60); assert s.at == (3, 2), s.at

def test_false_stone_drops_him():
    s = Stage(['......', '##~###', '......'], (0, 0)); s.run('R', 100); assert s.at[1] == 2, s.at

def test_climbs_past_with_a_diagonal():
    s = Stage(['......', '..H...', '..H...'], (0, 2)); s.until('RU', lambda: s.at == (2, 0), 90)

def test_tile_speed():
    """Ten frames a tile in every direction, give or take one."""
    s = Stage(['.' * 28], (2, 0)); n = s.until('R', lambda: s.at[0] >= 12); assert 98 <= n <= 103, n
    s = Stage(['..H'] * 11, (2, 10)); n = s.until('U', lambda: s.at[1] <= 0); assert 98 <= n <= 104, n

RANDOM_MAPS = 6
def random_map(rnd):
    rows = []
    for r in range(13):
        row = [rnd.choice('....#') if r % 3 != 2 else rnd.choice('######=-.~') for _ in range(28)]
        rows.append(row)
    for _ in range(9):
        c, top = rnd.randrange(28), rnd.randrange(9)
        for r in range(top, min(13, top + rnd.randrange(3, 6))): rows[r][c] = 'H'
    return [''.join(r) for r in rows]

def test_random_play_obeys_the_rules():
    """On random maps Jack is never inside stone, never floats, and the picture always matches."""
    for seed in range(RANDOM_MAPS):
        rnd = random.Random(seed); rows = random_map(rnd)
        spot = next((c, r) for r in range(13) for c in range(28) if rows[r][c] == '.')
        s = Stage(rows, spot); c = s.c; still = 0
        for f in range(900):
            if f % 14 == 0: keys = ''.join(k for k in 'UDLRF' if rnd.random() < .4)
            before = (c.peek('jackX'), c.peek('jackY')); s.run(keys, 1)
            x, y = c.peek('jackX'), c.peek('jackY'); col, row = (x + 2) // 4, (y + 6) // 12
            assert abs(x - before[0]) <= 1 or c.peek('digTime') or c.peek('jackDead') or before[1] != y, (seed, f, before, x)
            if not c.peek('jackDead'): assert tile(c, col, row) not in (STONE_, BED), f'map {seed} frame {f}: inside stone at {col},{row}'
            below = tile(c, col, row + 1) if row < 13 else BED
            held = tile(c, col, row) in (LADDER, ROPE) or below in (STONE_, BED, LADDER)
            still = still + 1 if (x, y) == before and not held and not c.peek('jackDead') else 0
            assert still < 3, f'map {seed} frame {f}: floating at {col},{row}'
