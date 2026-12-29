"""Digging, refilling and being caught."""
from screen import *
FLOOR = ['............', '############', '............']

def dig(s, keys='F'):
    s.run('', 2); s.run(keys, 1); s.run('', s.c.symbols['DIGFRAMES'] + 2)

def background_is_whole(s):
    assert read_tables(s.c) == tables(s.level), 'the background differs from the map'

def test_digs_the_way_he_faces():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.run('L', 1); s.put(5, 0); dig(s)
    assert s.tile(4, 1) == HOLE and s.tile(6, 1) == STONE_
    s.run('R', 1); s.put(5, 0); dig(s); assert s.tile(6, 1) == HOLE

def test_down_and_fire_digs_behind():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.put(5, 0); s.run('', 2); s.run('DF', 1); s.run('', 16)
    assert s.tile(4, 1) == HOLE and s.tile(6, 1) == STONE_

def test_stands_still_while_digging():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.put(5, 0); s.run('', 1); s.run('F', 1)
    for _ in range(s.c.symbols['DIGFRAMES'] - 2): s.run('L', 1); assert s.at == (5, 0) and s.art == DIGGING

def test_the_dug_stone_disappears_from_the_picture():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.put(5, 0); dig(s)
    want = list(s.level); r = 1 + s.pad; want[r] = want[r][:6] + '.' + want[r][7:]
    assert read_tables(s.c) == tables(want)

def test_holding_fire_digs_once():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.put(5, 0); s.run('', 2); s.run('F', 20)
    s.run('LF', 1); s.put(5, 0); s.run('F', 30); assert s.tile(6, 1) == HOLE and s.tile(4, 1) == STONE_

def refused(rows, spot, why, keys='R'):
    s = Stage(rows, spot); s.run(keys, 1); s.put(*spot); dig(s); background_is_whole(s)
    assert s.c.peek('digTime') == 0, why

def test_refuses_to_dig():
    refused(['......', '######'.replace('#', '=')], (2, 0), 'bedrock')
    refused(['...H..', '######'], (2, 0), 'under a ladder')
    refused(['...-..', '######'], (2, 0), 'under a rope')
    refused(['...*..', '######'], (2, 0), 'under an ember')
    refused(['...#..', '######'], (2, 0), 'under stone')
    refused(['......', '###H##'], (2, 0), 'a ladder')
    refused(['......', '###~##'], (2, 0), 'false stone')
    refused(['.' * 28, '#' * 28], (27, 0), 'past the right edge')
    refused(['.' * 28, '#' * 28], (0, 0), 'past the left edge', 'L')
    refused(['.' * 28], (5, 0), 'the bottom of the map')

def test_cannot_dig_while_falling():
    s = Stage(['......', '......', '......', '######', '......'], (2, 0)); s.run('F', 1); s.run('', 60)
    background_is_whole(s)

def test_digs_from_a_ladder_and_a_rope():
    s = Stage(['..H...', '##H###', '..H...'], (2, 0)); s.run('R', 1); s.put(2, 0); dig(s); assert s.tile(3, 1) == HOLE
    s = Stage(['.--...', '######'], (2, 0)); s.run('R', 1); s.put(2, 0); dig(s); assert s.tile(3, 1) == HOLE

def test_hole_closes_in_stages_after_five_seconds():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.put(5, 0); s.run('', 2); s.run('F', 1)
    s.until('', lambda: s.tile(6, 1) == HOLE); reg, bit = 1, 1        # column 6
    row = 1 + s.pad; stages = []; n = 0
    while s.tile(6, 1) == HOLE:
        s.run('', 1); n += 1; t = read_tables(s.c)
        lit = tuple(bool(t[p][1][row] & 1) for p in (0, 2, 4, 6))
        if not stages or stages[-1][1] != lit: stages.append((n, lit))
        assert n < 400
    s.run('', 2); background_is_whole(s)
    assert 290 <= n <= 310, f'open for {n} frames'
    assert [l for _, l in stages][:4] == [(0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 1), (0, 1, 1, 1)], stages
    assert 40 <= n - stages[1][0] <= 65, 'the warning should last about a second'

def test_closing_hole_kills_jack():
    s = Stage(['............', '############', '============'], (5, 0)); s.run('R', 1); s.put(5, 0); dig(s)
    s.until('R', lambda: s.at == (6, 1)); s.run('LRU', 60); assert s.at == (6, 1), 'should be stuck'
    s.until('', lambda: s.c.peek('jackDead') > 0, 400)

def test_jack_escapes_sideways_before_it_closes():
    s = Stage(FLOOR, (5, 0)); s.run('R', 1); s.put(5, 0); dig(s); s.until('R', lambda: s.at[1] == 2)
    s.run('R', 400); assert s.c.peek('jackDead') == 0 and s.at[1] == 2; background_is_whole(s)

def test_neighbouring_holes_refill_separately():
    s = Stage(['.' * 28, '#' * 28, '.' * 28], (14, 0)); s.run('R', 1); s.put(14, 0); dig(s)
    s.run('L', 1); s.put(14, 0); dig(s); assert s.tile(13, 1) == s.tile(15, 1) == HOLE
    s.run('', 400); background_is_whole(s)

def test_many_holes_at_once():
    """Dig as fast as possible along a floor: twelve holes fit, a thirteenth is refused cleanly,
    no frame runs long, and everything refills."""
    s = Stage(['.' * 28, '#' * 28, '.' * 28], (26, 0)); s.run('L', 1); most = 0
    for i in range(24):                 # digs ahead of him, then is moved back a tile, over and over
        s.put(26 - i, 0); s.run('', 1); s.run('F', 1); s.run('', s.c.symbols['DIGFRAMES'] + 1)
        most = max(most, sum(s.tile(c, 1) == HOLE for c in range(28)))
    assert most == 12, most
    s.put(27, 0); s.run('', 420); background_is_whole(s)
