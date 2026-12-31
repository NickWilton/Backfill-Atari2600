"""Every level can be finished: recorded joystick inputs are played into the real game."""
import random
from screen import *
import replay

PART, PARTS_ = int(os.environ.get('PART', 0)), int(os.environ.get('PARTS', 1))
LEVELS = list(range(1, build_levels.count() + 1)); LAST = LEVELS[-1]
LATEST = 2860, 19595          # see test_guards_random

def test_recorded_solutions_finish_every_level():
    for level in LEVELS[PART::PARTS_]:
        c = replay.begin(level); c.watch(); embers = c.peek('embers'); f = 0
        assert embers == ''.join(build_levels.read(build_levels.path(level))).count('*') > 0
        for keys, n in replay.read(replay.keys_path(level)):
            c.joy(keys)
            for _ in range(n):
                lines = c.frame(); f += 1; dead = c.peek('jackDead'); where = f'level {level} frame {f}'
                if dead > 127 or replay.out(c): break
                assert lines == 262, f'{where}: {lines} scanlines'
                assert dead == 0, f'{where}: Jack was caught at {c.peek("jackX") / 4, c.peek("jackY") / 12}'
                top, bottom = c.done_at(); assert top <= LATEST[0] and bottom <= LATEST[1], f'{where}: too close to the limit: {top, bottom}'
        assert replay.out(c), f'level {level}: not finished, {c.peek("embers")} embers left, Jack at {c.peek("jackX") / 4, c.peek("jackY") / 12}'
        loops = c.peek3('LOOPS'); c.joy(); c.frame(200)
        if level == LAST: assert c.peek3('LEVEL') == LAST - 1, 'no ending'; c.frame(700); c.joy('F'); c.frame(5); c.joy(); c.frame(100)      # it waits for Fire
        assert (c.peek3('LEVEL'), c.peek3('LOOPS')) == (level % LAST, loops + level // LAST), f'level {level} did not lead to the next one'     # after the last it starts over, faster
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

def test_the_packer_knows_how_much_room_there_is():
    """What the assembler says is free in bank 4, and what the levels take, is all there is. 35 levels have to fit."""
    import re, subprocess
    out = subprocess.run(['dasm', 'src/backfill.asm', '-Isrc', '-Ibuild', '-f3', '-o' + os.devnull], capture_output=True, text=True, cwd=build_levels.ROOT).stdout
    free = int(re.search(r'bank 4 free: \$([0-9a-f]+)', out)[1], 16); taken = sum(map(len, build_levels.pack([build_levels.read(build_levels.path(n)) for n in range(1, LAST + 1)])[1]))
    assert free + taken == build_levels.ROOM and taken / LAST * 35 <= build_levels.ROOM, (free, taken)

def test_every_level_unpacks_exactly_as_drawn():
    for level in LEVELS[PART::PARTS_]:
        rows = build_levels.read(build_levels.path(level)); plain = build_levels.tiles(rows); c = replay.begin(level)
        assert map_now(c) == plain, f'level {level}: the map is different'
        assert read_tables(c) == tables(plain), f'level {level}: the picture is different'
        (col, row), = build_levels.spots(rows, 'J'); assert (c.peek('jackX'), c.peek('jackY')) == (col * 4, row * 12), f'level {level}: Jack is somewhere else'
        assert [(c.peek('guardX', i) // 4, c.peek('guardY', i) // 12) for i in range(c.peek('guards'))] == build_levels.spots(rows, build_levels.GUARDS), f'level {level}: the guards are somewhere else'
        assert c.peek('embers') == ''.join(plain).count('*'), f'level {level}: {c.peek("embers")} embers'

def test_the_frame_in_which_he_climbs_out_is_no_longer_than_the_others():
    """The points for the level are added in it, or the lights begin to go down. Tried at each of the four turns of the guards, from the last rungs."""
    for level in LEVELS[PART::PARTS_]:
        c = replay.begin(level); last = None; long = []
        for keys, n in replay.read(replay.keys_path(level)):
            c.joy(keys)
            for _ in range(n):
                if last is None and 0 < c.peek('jackY') < 10 and not c.peek('embers'): last = c.save()
                c.frame()
                if replay.out(c): break
            if replay.out(c): break
        for wait in range(4):
            c.restore(last)
            for f in range(40):
                c.joy('U' if f >= wait else ''); lines = c.frame()
                if lines != 262: long.append((wait, lines))
                if replay.out(c): break
            assert replay.out(c), f'level {level}: he did not get out'
        assert not long, f'level {level}: (frames waited, scanlines) {long}'

def test_loading_a_level_never_runs_late():
    """The work of each black frame is cut to fit. The music adds up to 1,100 cycles to it, so this looks at several moments of it.
    The words before the first level are black frames too, and the level is loaded after them.
    The heaviest, old level 18, has 2,338 cycles to spare at the worst of 84 moments spread over the whole tune."""
    for level in LEVELS[PART::PARTS_]:
        for wait in (17, 108, 199):
            c = Core(); c.frame(wait); c.poke3('START', level - 1); c.switches(reset=True); c.frame(2); c.switches(); c.lib.bf_watch(c.symbols['BlackFrame'], c.symbols['bottom'])
            for f in range(200):
                lines = c.frame(); done = max(c.lib.bf_arrived(0), c.lib.bf_arrived(1)); where = f'level {level}, black frame {f}'
                assert lines == 262, f'{where}: {lines} scanlines'
                assert done <= LATEST[1] - 1800, f'{where}: too close to the limit: done at {done}'
                if c.peek('hold') & c.symbols['WAITMOVE']: break
            assert c.peek('embers') and 100 < f < 180, f'{where}: the level is not there'

def test_every_level_is_sound():
    from routes import problems
    for level in LEVELS: assert problems(build_levels.read(build_levels.path(level))) == [], level

def test_guards_and_digging_grow_with_the_levels():
    """The table in the levels design: 1-2 guards at first, 3-4 from level 17 on, and every group has levels that need digging.
    Level 32 has one Watchman to a floor, three in all: a fourth guard could neither pass them nor belong to a floor of his own."""
    from routes import Distances
    raw = {n: build_levels.read(build_levels.path(n)) for n in LEVELS}; guards = lambda n: len(build_levels.spots(raw[n], build_levels.GUARDS))
    for first, low, high in ((1, 1, 2), (5, 2, 2), (9, 2, 3), (13, 3, 3), (17, 3, 4), (21, 3, 4), (25, 3, 4), (29, 4, 4), (33, 4, 4)):
        if first > LAST: break
        assert all(low <= guards(n) <= high or (n, guards(n)) == (32, 3) for n in range(first, min(first + 4, LAST + 1))), [(n, guards(n)) for n in range(first, min(first + 4, LAST + 1))]
    assert len({tuple(r) for r in raw.values()}) == LAST, 'two levels are the same'
    assert not any('~' in r for n in range(1, 13) for r in raw[n]), 'loose plates come in at level 13'
    kinds = {n: ''.join(raw[n][r][c] for c, r in build_levels.spots(raw[n], build_levels.GUARDS)) for n in LEVELS}
    assert all(set(kinds[n]) == {'G'} for n in (1, 2, 3, 4)), 'the other Stokers come in at level 5'
    assert all(set(kinds[n]) - {'G'} for n in LEVELS if n > 4 and n != 13), kinds              # 13 is the map from the approved mockup
    assert ['R' in kinds[5], 'W' in kinds[6], 'B' in kinds[7]] == [True] * 3 and not set(kinds[5]) & set('WB') and 'B' not in kinds[6], 'one new kind at a time'
    dug = [n for n in LEVELS if any('F' in keys for keys, _ in replay.read(replay.keys_path(n)))]
    assert all(any(n in dug for n in range(first, first + 4)) for first in range(1, 25, 4)), dug
