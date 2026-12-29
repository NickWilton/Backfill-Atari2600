"""Every level can be finished: recorded joystick inputs are played into the real game."""
import random
from screen import *
import replay

PART, PARTS_ = int(os.environ.get('PART', 0)), int(os.environ.get('PARTS', 1))
LEVELS = list(range(1, 25))
LATEST = 2860, 19595          # see test_guards_random

def test_recorded_solutions_finish_every_level():
    for level in LEVELS[PART::PARTS_]:
        c = replay.begin(level); c.watch(); embers = c.peek('embers'); f = 0
        assert embers == ''.join(build_levels.read(build_levels.path(level))).count('*') > 0
        for keys, n in replay.read(replay.keys_path(level)):
            c.joy(keys)
            for _ in range(n):
                lines = c.frame(); f += 1; dead = c.peek('jackDead'); where = f'level {level} frame {f}'
                if dead > 127: break
                assert lines == 262, f'{where}: {lines} scanlines'
                assert dead == 0, f'{where}: Jack was caught at {c.peek("jackX") / 4, c.peek("jackY") / 12}'
                top, bottom = c.done_at(); assert top <= LATEST[0] and bottom <= LATEST[1], f'{where}: too close to the limit: {top, bottom}'
        assert c.peek('jackDead') == c.symbols['FINISHED'], f'level {level}: not finished, {c.peek("embers")} embers left, Jack at {c.peek("jackX") / 4, c.peek("jackY") / 12}'
        loops = c.peek3('LOOPS'); c.joy(); c.frame(200)
        if level == 24: assert c.peek3('LEVEL') == 23, 'no ending'; c.frame(700); c.joy('F'); c.frame(5); c.joy(); c.frame(100)      # it waits for Fire
        assert (c.peek3('LEVEL'), c.peek3('LOOPS')) == (level % 24, loops + level // 24), f'level {level} did not lead to the next one'     # after 24 it starts over, faster
        assert c.lib.bf_wrong_port() == 0, f'level {level}: {c.lib.bf_wrong_port()} uses of the cartridge memory through the wrong address'

def test_what_was_in_memory_at_power_on_never_matters():
    seen_ = set()
    for go in range(3):                       # Stella fills memory with different junk each time
        rnd = random.Random(PART); c = replay.begin(LEVELS[PART % len(LEVELS)]); log = []
        for f in range(1200):
            if f % 14 == 0: c.joy(''.join(k for k in 'UDLRF' if rnd.random() < .35))
            c.frame(); log.append((c.peek('jackX'), c.peek('jackY'), *(c.peek(n, i) for n in ('guardX', 'guardY') for i in range(4))))
        seen_.add((tuple(log), tuple(tiles_now(c))))
    assert len(seen_) == 1

GOOD = ['.^..........................', '.^...*......................', '##H#########################', '..H.........................'] + ['..H.........................'] * 1 + ['############################'] + ['.' * 28] * 6 + ['.J.*........G...............', '=' * 28]

def test_the_build_refuses_broken_levels():
    from routes import problems
    def broken(row, new, rows=None): r = list(rows or good); r[row] = new; return ' '.join(problems(r))
    good = list(GOOD); good[5] = '#####H######################'
    for r in range(6, 13): good[r] = good[r][:5] + 'H' + good[r][6:]
    assert problems(good) == [], problems(good)
    assert 'ember' in broken(12, '.J...H======*=..............')                                    # walled in by bedrock
    assert 'exit' in broken(1, '.....*......................')
    assert 'same row' in broken(12, '.J.*.H......G....G..........')
    assert 'stand' in broken(1, '.^...*...................G..', broken_floor(good))
    assert 'floor' in broken(13, '=' * 27 + '#')
    assert 'watchman' in broken(1, '.^...*...................W..')
    above = list(good); above[4], above[5] = '..H..........G..............', '==H==H======================'; above[12] = '.J.*.H.........W............'      # nobody can be trapped up there
    assert 'watchman' in ' '.join(problems(above)); above[5] = '==H==H=========###=========='; assert problems(above) == [], problems(above)
    assert 'top row' in broken(0, '.^..####################....')
    assert 'ladder' in ' '.join(problems(with_guards(good, 4)))                                     # seven rows with nowhere to step off

def broken_floor(rows): r = list(rows); r[2] = '##H#####################....'; return r
def with_guards(rows, n):
    r = [l.replace('G', '.') for l in rows]
    for i in range(n): r[(1, 3, 4, 12)[i]] = r[(1, 3, 4, 12)[i]][:20] + 'G' + r[(1, 3, 4, 12)[i]][21:]
    return r

def test_every_level_is_sound():
    from routes import problems
    for level in LEVELS: assert problems(build_levels.read(build_levels.path(level))) == [], level

def test_guards_and_digging_grow_with_the_levels():
    """The design's table: 1-2 guards at first, 4 at the end, and every group has levels that need digging."""
    from routes import Distances
    raw = {n: build_levels.read(build_levels.path(n)) for n in LEVELS}; guards = lambda n: len(build_levels.spots(raw[n], build_levels.GUARDS))
    for first, low, high in ((1, 1, 2), (5, 2, 2), (9, 2, 3), (13, 3, 3), (17, 3, 4), (21, 4, 4)):
        assert all(low <= guards(n) <= high for n in range(first, first + 4)), [(n, guards(n)) for n in range(first, first + 4)]
    assert len({tuple(r) for r in raw.values()}) == 24, 'two levels are the same'
    assert not any('~' in r for n in range(1, 13) for r in raw[n]), 'loose plates come in at level 13'
    kinds = {n: ''.join(raw[n][r][c] for c, r in build_levels.spots(raw[n], build_levels.GUARDS)) for n in LEVELS}
    assert all(set(kinds[n]) == {'G'} for n in (1, 2, 3, 4)), 'the other Stokers come in at level 5'
    assert all(set(kinds[n]) - {'G'} for n in LEVELS if n > 4 and n != 13), kinds              # 13 is the map from the approved mockup
    assert ['R' in kinds[5], 'W' in kinds[6], 'B' in kinds[7]] == [True] * 3 and not set(kinds[5]) & set('WB') and 'B' not in kinds[6], 'one new kind at a time'
    dug = [n for n in LEVELS if any('F' in keys for keys, _ in replay.read(replay.keys_path(n)))]
    assert all(any(n in dug for n in range(first, first + 4)) for first in range(1, 25, 4)), dug
