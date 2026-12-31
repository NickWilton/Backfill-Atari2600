"""How the guards chase, fall into holes and carry embers."""
from screen import *
FLOOR = ['.' * 28, '#' * 28, '=' * 28]

def catches(rows, jack, guard, limit):
    s = Stage(rows, jack, [guard]); s.path = []
    def done(): s.path.append(s.guard()); return s.caught
    s.frames = s.until('', done, limit); return s

def test_runs_along_the_floor_slower_than_jack():
    s = catches(['.' * 28], (24, 0), (4, 0), 400)
    a = next(i for i, p in enumerate(s.path) if p[0] >= 6); b = next(i for i, p in enumerate(s.path) if p[0] >= 16)
    assert 125 <= b - a <= 145, f'ten tiles took {b - a} frames; Jack needs 100'

def test_climbs_up_to_jack():
    catches(['......', '##H###', '..H...', '..H...'], (5, 0), (0, 3), 300)

def test_climbs_down_to_jack():
    catches(['......', '##H###', '..H...', '..H...'], (5, 3), (0, 0), 300)

def test_drops_off_a_ledge():
    catches(['......', '###...', '......', '......'], (5, 3), (0, 0), 300)

def test_crosses_a_rope():
    s = catches(['..----..', '##....##', '........', '........'], (7, 0), (0, 0), 300)
    assert {p[1] for p in s.path} == {0}, 'fell off the rope'

def test_drops_from_a_rope_onto_jack():
    catches(['.-----..', '#.......', '........', '........'], (4, 3), (0, 0), 400)

def test_takes_a_detour_when_there_is_no_direct_way():
    catches(['....................', '########....H#######', '............H.......', '###H###.....H.......',
             '...H........H.......', '...H........H.......'], (16, 0), (1, 2), 1200)

def test_goes_round_a_wall_on_the_same_floor():
    catches(['..............', '..H####H......', '..H....H......', '..H..#.H......'], (6, 3), (0, 3), 900)

def trap(s, col, limit=400):
    """Jack digs at col, then waits for guard 0 to fall in."""
    s.run('', 2); s.run('F', 1); s.until('', lambda: s.guard()[1] == 1 and s.state() == 'G_TRAPPED', limit)
    assert s.guard() == (col, 1) and s.tile(col, 1) == PLUG

def test_stuck_in_a_hole_for_three_seconds():
    s = Stage(FLOOR, (10, 0), [(2, 0)]); s.run('L', 1); s.put(10, 0); trap(s, 9)
    n = s.until('', lambda: s.guard()[1] < 1, 300); assert 175 <= n <= 190, n
    s.until('', lambda: s.caught, 60)
    s = Stage(FLOOR, (10, 0), [(2, 0)]); s.run('L', 1); s.put(10, 0); trap(s, 9); s.put(24, 0)
    s.until('', lambda: s.guard() == (12, 0), 400); s.run('', 150); assert s.tile(9, 1) == STONE_, 'the hole should still refill'

def test_jack_can_cross_a_trapped_guards_head():
    s = Stage(FLOOR, (10, 0), [(2, 0)]); s.run('L', 1); s.put(10, 0); trap(s, 9)
    s.until('L', lambda: s.at[0] <= 5, 80); assert s.at[1] == 0 and not s.caught

def test_guards_can_cross_a_trapped_guards_head():
    s = Stage(FLOOR, (10, 0), [(6, 0), (0, -3)]); s.put_guard(1, 0, -3, 'G_TRAPPED', 0xFE); s.run('L', 1); s.put(10, 0); trap(s, 9)
    s.put_guard(1, 5, 0); s.until('', lambda: s.caught, 160); assert s.guard(1)[1] == 0

def test_a_closing_hole_destroys_the_guard_who_returns_at_the_top():
    s = Stage(FLOOR, (4, 0), [(19, 0)]); s.run('R', 1); s.put(4, 0); trap(s, 5)
    s.until('', lambda: s.state() == 'G_GONE', 250); assert s.tile(5, 1) == STONE_
    s.until('', lambda: s.state() != 'G_GONE', 300); assert s.guard()[1] + s.pad < 0.3, s.guard()
    s.until('', lambda: s.caught, 900)

def test_a_returning_guard_is_drawn_straight_away():
    """Even when he looks exactly as he did when he was last drawn."""
    s = Stage(FLOOR, (27, 0), [(2, 0)]); c = s.c; s.until('', lambda: s.guard()[0] == 4, 100); s.run('', 1); art = c.peek('guardArt')
    s.put_guard(0, 4, 0, 'G_GONE', 5); c.poke('guardY', 0xF0); c.poke('guardLo', 15); c.poke('guardHi', 15)
    s.until('', lambda: s.state() != 'G_GONE', 300); c.poke('hold', 1); s.run('', 1)
    jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0); drawn = guards_now(c); s.run('', 1)
    assert drawn and drawn[0][2] == art, 'he should look the same for this test to mean anything'
    d = difference(seen(c), picture(None, jack, drawn, place_now(c), background_from(read_tables(c), place_now(c)))); assert not d, d

def test_a_returning_guard_comes_in_on_the_other_side_from_jack():
    for jack in (0, 7, 13, 14, 20, 27):
        s = Stage(FLOOR, (jack, 0), [(2, 0)]); c = s.c; seen_at = set()
        for go in range(24):
            s.put(jack, 0); s.put_guard(0, 2, 0, 'G_GONE', 1 + go % 5); c.poke('guardY', 0xF0); c.poke('guardLo', 15); c.poke('guardHi', 15); c.poke('runAcc', go * 11)
            s.until('', lambda: s.state() != 'G_GONE', 60); seen_at.add(int(s.guard()[0]))
        assert all((col > 13) != (jack > 13) and abs(col - jack) >= 10 for col in seen_at), f'Jack in column {jack}, guard back in {sorted(seen_at)}'
        assert len(seen_at) >= 4, f'always the same places: {sorted(seen_at)}'

def test_returning_waits_until_the_top_row_is_free():
    rows = ['.' * 28, '=' * 27 + '.'] + ['.' * 28] * 9 + ['#' * 28, '=' * 28]
    s = Stage(rows, (4, 10), [(14, 10), (10, 0)]); s.put_guard(1, 10, 0, 'G_TRAPPED', 0xFE)
    s.put_guard(0, 14, 5, 'G_GONE', 5); s.c.poke('guardY', 255); s.c.poke('guardLo', 15); s.c.poke('guardHi', 15)
    s.run('', 250); assert s.state() == 'G_GONE', 'came back into an occupied row'
    s.put_guard(1, 2, 5, 'G_GONE', 0xFE); s.c.poke('guardY', 255, 1); s.c.poke('guardLo', 15, 1); s.c.poke('guardHi', 15, 1)
    s.until('', lambda: s.state() != 'G_GONE', 300)

def test_picks_up_one_ember_and_drops_it_when_trapped():
    s = Stage(['..********' + '.' * 18, '#' * 28, '=' * 28], (16, 0), [(0, 0)]); s.run('L', 1); s.put(16, 0); s.run('', 2)
    s.until('', lambda: s.c.peek('guardHas') > 127, 200); assert s.count(EMBER) == 7
    s.until('', lambda: s.guard()[0] >= 10, 200); assert s.count(EMBER) == 7, 'carried two'
    trap(s, 15); assert s.count(EMBER) == 8 and s.tile(15, 0) == EMBER and s.c.peek('guardHas') < 128
    want = map_now(s.c); want[1 + s.pad] = '#' * 28; s.run('', 330)
    s.put_guard(0, 27, 0, 'G_TRAPPED', 0xFE); assert read_tables(s.c) == tables(map_now(s.c)), 'the picture lost track of an ember'

def test_a_destroyed_guard_keeps_an_ember_he_could_not_drop():
    s = Stage(FLOOR, (4, 0), [(19, 0)]); s.run('R', 1); s.put(4, 0); trap(s, 5); s.carry(0, 200)
    s.until('', lambda: s.state() == 'G_GONE', 250); s.until('', lambda: s.state() != 'G_GONE', 300); assert s.c.peek('guardHas') > 127

def test_jack_cannot_dig_under_a_guard():
    s = Stage(FLOOR, (5, 0), [(6, 0)]); s.put_guard(0, 6, 0, 'G_TRAPPED', 0xFE); s.run('R', 1); s.put(5, 0)
    s.run('', 2); s.run('F', 20); assert s.tile(6, 1) == STONE_

TWO_FLOORS = ['.' * 28, '###H' + '#' * 24, '...H' + '.' * 24, '...H..#....#...#' + '.' * 12]
def test_waits_at_the_top_of_a_ladder_until_the_lower_floor_is_free():
    s = Stage(TWO_FLOORS, (13, 3), [(8, 3), (25, 0)])
    for _ in range(700): s.run('', 1); assert s.guard(1)[1] == 0, f'started down a ladder he cannot finish: {s.guard(1)}'
    assert 7 <= s.guard(0)[0] <= 10 and s.guard(0)[1] == 3, s.guard(0)
    s.put_guard(0, 8, 3, 'G_GONE', 0xFE); s.c.poke('guardY', 0xF0); s.c.poke('guardLo', 15); s.c.poke('guardHi', 15)
    s.until('', lambda: s.guard(1)[1] == 3, 400)

def test_never_stops_halfway_up_a_ladder():
    rows = ['.' * 28] + ['##H' + '#' * 25] + ['..H' + '.' * 25] * 4 + ['#' * 28]
    s = Stage(rows, (12, 0), [(2, 5)]); s.until('', lambda: s.guard()[1] < 5, 60); n = s.until('', lambda: s.guard()[1] == 0, 100)
    assert 60 <= n <= 72, f'five rows took {n} frames'
    s = Stage(rows, (12, 5), [(2, 0)]); s.until('', lambda: s.guard()[1] > 0, 60); n = s.until('', lambda: s.guard()[1] == 5, 100)
    assert 60 <= n <= 72, f'five rows down took {n} frames'

def test_does_not_climb_through_another_guards_row():
    rows = ['.' * 28, '###H' + '#' * 24, '...H' + '.' * 24, '...H' + '.' * 24, '#H##' + '#' * 24, '.H..' + '.' * 24, '#' * 28]
    for middle in ((12, 3), (3, 2)):
        s = Stage(rows, (20, 0), [middle, (1, 5)])
        for f in range(400):
            s.c.poke('guardState', s.c.symbols['G_TRAPPED']); s.c.poke('guardPlan', 0xFE); s.run('', 1)
            assert s.guard(1)[1] >= middle[1] + 1, f'frame {f}: climbed to {s.guard(1)}, past the guard at {middle}'

def test_a_full_height_ladder_never_makes_a_frame_run_long():
    """The slowest thing a guard can work out, while Jack climbs too and holes are open."""
    rows = ['.H' + '.' * 26, '.H#####' + '.' * 21] + ['.H' + '.' * 26] * 10 + ['.H' + '#' * 26]
    for jack, guard, parked in (((5, 11), (1, 0), (8, 13)), ((5, 0), (1, 11), (8, 13))):
        s = Stage(rows, jack, [guard, parked]); far = 0
        for f in range(900):
            s.c.poke('guardState', s.c.symbols['G_TRAPPED'], 1); s.c.poke('guardPlan', 0xFE, 1)
            s.c.poke('jackDead', 0); s.run('UF' if f % 40 < 20 else 'DLF', 1); far = max(far, abs(s.guard()[1] - guard[1]))
        assert far >= 11, f'never found the time to climb it: got {far} rows'

def test_prowls_above_jack_when_there_is_no_way_down():
    s = Stage(['.' * 28, '=' * 28, '.' * 28], (20, 2), [(3, 0)]); s.run('', 300); cols, still = walked(s)
    assert 16.9 <= min(cols) and max(cols) <= 23.1, f'strayed from Jack: {min(cols)}-{max(cols)}'
    assert max(cols) - min(cols) >= 3, f'hardly moved: {min(cols)}-{max(cols)}'
    assert still <= 20, f'stood still for {still} frames'

def walked(s, i=0, frames=400):
    """Where guard i goes, and the longest time he stands still."""
    cols = [s.guard(i)[0]]; still = longest = 0
    for _ in range(frames): s.run('', 1); cols.append(s.guard(i)[0]); still = still + 1 if cols[-1] == cols[-2] else 0; longest = max(longest, still)
    return cols, longest

def test_paces_at_the_near_end_of_his_floor_when_jack_is_beyond_it():
    for jack, low, high in ((25, 4, 11), (1, 4, 11)):
        s = Stage(['...=' + '.' * 8 + '=' + '.' * 15, '=' * 28, '.' * 28], (jack, 2), [(8, 0)]); s.run('', 200); cols, still = walked(s)
        assert low <= min(cols) and max(cols) <= high and max(cols) - min(cols) >= 3, f'Jack at {jack}: walked {min(cols)}-{max(cols)}'
        assert (max(cols) >= high - 1) if jack > 12 else (min(cols) <= low + 1), f'Jack at {jack}: kept away from him, {min(cols)}-{max(cols)}'
        assert still <= 20, f'Jack at {jack}: stood still for {still} frames'

def test_no_guard_is_left_standing_with_somewhere_to_go():
    """The second and the fourth guard once stood for seconds in busy levels: nobody ever looked at their plans."""
    import replay
    for level in (11, 18, 19, 20):
        c = replay.begin(level); stood = [0] * 4; was = [None] * 4
        for f, keys in enumerate([k for k, n in replay.read(replay.keys_path(level)) for _ in range(n)][:1300]):
            c.poke('jackDead', 0); c.joy(keys); c.frame()
            for i in range(c.peek('guards')):
                x, row, plan = c.peek('guardX', i), c.peek('guardLo', i), c.peek('guardPlan', i); col = x // 4; to = plan & 31; step = col + (1 if to > col else -1)
                free = c.peek('guardState', i) == c.symbols['G_READY'] and plan != 255 and to != col and tile(c, step, row) == EMPTY and tile(c, step, row + 1) in (STONE_, BED)
                stood[i] = stood[i] + 1 if free and x == was[i] else 0; was[i] = x
                assert stood[i] < 12, f'level {level} frame {f}: guard {i} at {col},{row} has been standing for {stood[i]} frames and wants to go to {to}'

def test_an_ember_jack_takes_as_it_is_dropped_leaves_the_screen():
    """He runs over a hole while the guard in it lets go of his ember, in every possible frame."""
    taken = 0
    for wait in range(20, 42):
        s = Stage(FLOOR, (5, 0), [(20, 0)]); c = s.c; s.run('R', 1); s.put(5, 0); s.run('', 2); s.run('F', 14); assert s.tile(6, 1) == HOLE
        s.put(2, 0); s.run('R', wait); s.put_guard(0, 6, 0); s.carry(0); c.poke('embers', 5); c.poke3('OLDEMB', 5); s.run('R', 40); taken += c.peek('embers') < 5
        assert read_tables(c) == tables(map_now(c)), f'wait {wait}: the picture shows an ember that is not there'
    assert taken > 3

def test_the_list_of_picture_changes_never_overflows():
    """Two guards pick up embers in the same frame, at every point of a dig."""
    most = 0
    for wait in range(14):
        s = Stage(['.' * 28, '#' * 28, '..*' + '.' * 25, '#' * 28, '....*' + '.' * 23, '#' * 28], (20, 0), [(2, 2), (4, 4)]); c = s.c; s.run('R', 1); s.put(20, 0); s.run('', 2)
        for i, at in enumerate(((2, 2), (4, 4))): s.put_guard(i, *at, 'G_TRAPPED', 0xFE)
        for f in range(30):
            if f == wait:
                for i, at in enumerate(((2, 2), (4, 4))): s.put_guard(i, *at); c.poke3('STEPACC', 0x10, i)      # both willing to pick it up
            s.run('F' if f < 3 else '', 1); most = max(most, c.peek('edits')); assert most <= 6, f'wait {wait} frame {f}: {most} changes, there is room for 6'
        assert read_tables(c) == tables(map_now(c)), f'wait {wait}: the picture is wrong'
    assert most == 3, 'never a step of the dig and an ember, which is two changes, in the same frame'

def test_looks_around_while_he_cannot_move():
    s = Stage(['#####' + '.' * 23, '###H#' + '.' * 23, '###H' + '#' * 24] + TWO_FLOORS[2:], (13, 4), [(8, 4), (3, 1)])
    s.run('', 200); art = []
    for _ in range(200): s.run('', 1); art.append(s.c.peek('guardArt', 1))
    assert s.guard(1)[1] == 1 and {0, 22} <= set(art), (s.guard(1), set(art))

def test_standing_next_to_a_guard_is_safe_and_touching_is_not():
    for dx, dy, want in ((4, 0, False), (3, 0, False), (2, 0, True), (0, 12, False), (0, 8, False), (0, 7, True), (-2, 0, True), (-3, 0, False)):
        s = Stage(FLOOR, (10, 0), [(20, 0)]); s.put_guard(0, 20, 0, 'G_TRAPPED', 0xFE)
        s.c.poke('guardX', 40 + dx); s.c.poke('guardY', s.pad * 12 + dy); s.run('', 1); assert s.caught == want, (dx, dy)

def test_a_blocked_detour_mostly_waits_but_not_for_ever():
    rows = ['.......#.....', '##H##########', '..H..........', '..H..........', '#############']
    s = Stage(rows, (9, 0), [(2, 2), (6, 3)]); still = 0; last = None; seen_rows = set()
    for f in range(1024):
        s.c.poke('guardPlan', 0xFE, 1); s.c.poke('guardState', s.c.symbols['G_TRAPPED'], 1); s.run('', 1)
        still += s.guard(0) == last; last = s.guard(0); seen_rows.add(last[1])
    assert still > 600, f'stood still for only {still} of 1024 frames'
    assert len(seen_rows) > 1, 'waited for ever'

def test_a_stuck_guard_does_not_stop_the_others_thinking():
    s = Stage(FLOOR, (10, 0), [(6, 0), (0, -3)])       # guard 1 can't come down: the floor below is taken
    s.until('', lambda: s.caught, 80); assert s.guard(1) == (0, -3)

# ---- embers, the exit and restarting -----------------------------------------
def test_jack_collects_embers():
    s = Stage(['..*.*...'], (0, 0)); assert s.c.peek('embers') == 2; s.until('R', lambda: s.at == (3, 0)); s.run('', 2)
    assert s.c.peek('embers') == 1 and s.tile(2, 0) == EMPTY and read_tables(s.c) == tables(map_now(s.c))

EXIT_ROWS = ['........^...'] * 12 + ['.....*..H...']
def test_the_last_ember_reveals_the_exit_and_climbing_out_ends_the_level():
    s = Stage(EXIT_ROWS, (3, 12)); s.run('U', 30); assert s.count(LADDER) == 1
    s.until('R', lambda: s.at == (8, 12)); s.run('', 20); assert s.count(LADDER) == 13 and s.count(EXIT) == 0
    assert read_tables(s.c) == tables(map_now(s.c))
    s.until('U', lambda: s.c.peek3('LEVEL') == 13, 350); assert not s.caught      # on to level 14

def exit_or_caught(embers, rows=EXIT_ROWS):
    s = Stage(rows, (3, 12), [(20, 12)]); s.put_guard(0, 20, 12, 'G_TRAPPED', 0xFE)
    if not embers: s.until('R', lambda: s.at == (8, 12)); s.run('', 20)
    return s

def test_reaching_the_exit_beats_being_touched_in_the_same_frame():
    s = exit_or_caught(0); s.put(8, 0); s.put_guard(0, 8, 0, 'G_TRAPPED', 0xFE); s.run('U', 1); assert not s.caught
    s.until('', lambda: s.c.peek3('LEVEL') == 13, 200)

def test_being_touched_beats_collecting_the_last_ember_in_the_same_frame():
    s = exit_or_caught(1); s.put(5, 12); s.put_guard(0, 5, 12, 'G_TRAPPED', 0xFE); s.run('', 1); assert s.caught
    s.run('', 5); assert s.count(LADDER) == 1, 'the exit opened for a caught Jack'

def test_being_caught_restarts_the_level_without_a_screen_roll():
    s = Stage(FLOOR, (10, 0), [(12, 0)]); s.until('', lambda: s.caught, 100); s.run('R', 100); c = s.c
    assert map_now(c) == LEVEL and c.peek('jackDead') == 0 and c.peek('guards') == 3 and c.peek('embers') == ''.join(LEVEL).count('*')


def test_a_ladder_that_ends_under_stone_is_climbed_only_to_its_last_rung():
    for roof in '#=':
        for col in (10, 12):              # Jack straight above, and to one side
            s = Stage(['.' * 28, roof * 28] + ['..........H.................'] * 3 + ['#' * 28], (col, 0), [(10, 4)])
            for _ in range(400):
                s.run('', 1); x, y = s.guard(); assert y >= 2, f'climbed into the roof, to row {y}'

# ---- the other kinds of Stoker ---------------------------------------------------------------------
LONG = ['.' * 28, '#' * 28, '=' * 28]
def crossing(kind, jack=24):
    """Frames he needs for ten tiles along a floor."""
    s = Stage(LONG, (jack, 0), [(2, 0, kind)]); s.until('', lambda: s.guard()[0] >= 6, 400); return s.until('', lambda: s.guard()[0] >= 16, 400)
def climbing(kind):
    rows = ['.' * 28] + ['##H' + '#' * 25] + ['..H' + '.' * 25] * 4 + ['#' * 28]
    s = Stage(rows, (12, 0), [(2, 5, kind)]); s.until('', lambda: s.guard()[1] < 5, 100); return s.until('', lambda: s.guard()[1] == 0, 400)
def stuck(kind):
    """Frames from landing in a hole to standing on top of it."""
    s = Stage(FLOOR, (10, 0), [(2, 0, kind)]); s.run('L', 1); s.put(10, 0); trap(s, 9, 600); return s.until('', lambda: s.guard()[1] == 0, 300)

def test_a_hothead_nearly_keeps_up_with_jack_but_climbs_slowly():
    assert 102 <= crossing(HOTHEAD) <= 108 and climbing(HOTHEAD) >= 115, (crossing(HOTHEAD), climbing(HOTHEAD))
    assert 125 <= crossing(STOKER) <= 145 and climbing(STOKER) <= 72, 'the ordinary Stoker has changed'

def test_a_heavy_is_slow_but_out_of_a_hole_in_exactly_one_second():
    assert crossing(HEAVY) >= 165 and climbing(HEAVY) >= 85, (crossing(HEAVY), climbing(HEAVY))
    assert stuck(HEAVY) in (59, 60) and stuck(HOTHEAD) >= 190, (stuck(HEAVY), stuck(HOTHEAD))

WATCH = ['.' * 28, '###H####################H###', '...H....................H...', '###H####################H###', '...H....................H...', '#' * 28]
def test_a_watchman_walks_his_own_floor_while_jack_is_elsewhere():
    for jack in ((12, 0), (12, 4)):
        s = Stage(WATCH, jack, [(8, 2, WATCHMAN)]); cols = []
        for _ in range(1300): s.run('', 1); assert s.guard()[1] == 2, f'left his floor: {s.guard()}'; cols.append(s.guard()[0])
        assert min(cols) == 0 and max(cols) == 27, f'should walk from end to end: {min(cols)}-{max(cols)}'

def test_a_watchman_stays_out_of_gaps_he_could_fall_into():
    s = Stage(['.' * 28, '=' * 28, '.' * 28, '....########....########....', '.' * 28], (0, 0), [(6, 2, WATCHMAN)]); cols = []
    for _ in range(700): s.run('', 1); assert s.guard()[1] == 2; cols.append(s.guard()[0])
    assert (min(cols), max(cols)) == (4, 11), (min(cols), max(cols))

def test_a_watchman_charges_when_jack_steps_onto_his_floor_and_calms_down_after():
    s = Stage(WATCH, (26, 0), [(2, 2, WATCHMAN)]); s.run('', 30); s.put(26, 2); s.until('', lambda: s.guard()[0] >= 8, 400)
    n = s.until('', lambda: s.guard()[0] >= 18, 400); assert 76 <= n <= 86, f'ten tiles took {n} frames'
    s.put(26, 0); s.run('', 60); at = s.guard()
    for _ in range(500): s.run('', 1); assert s.guard()[1] == 2, 'followed Jack off his floor'
    speeds = {abs(b - a) for a, b in [(s.guard()[0], (s.run('', 60), s.guard()[0])[1]) for _ in range(6)]}; assert max(speeds) <= 5, f'still running: {speeds}'

def test_jack_cannot_outrun_a_charging_watchman_but_has_time_to_get_off_his_floor():
    def ran(kind):
        """How many tiles Jack runs, with a head start of three, before he is caught. 22 is the end of the floor."""
        s = Stage(LONG, (5, 0), [(2, 0, kind)]); s.until('R', lambda: s.caught or s.at[0] >= 27, 400); return s.at[0] - 5
    assert 9 <= ran(WATCHMAN) <= 16 and ran(HOTHEAD) == 22, (ran(WATCHMAN), ran(HOTHEAD))

def test_a_watchman_away_from_his_floor_hunts_until_he_is_back_on_it():
    s = Stage(WATCH, (12, 0), [(8, 4, WATCHMAN)]); s.home(0, 2); s.until('', lambda: s.guard()[1] == 2, 900); s.run('', 200)
    for _ in range(600): s.run('', 1); assert s.guard()[1] == 2, 'should be back on watch'

def test_only_stokers_and_hotheads_pick_up_embers():
    for kind in range(4):
        s = Stage(['..********' + '.' * 18, '#' * 28, '=' * 28], (16, 0), [(0, 0, kind)]); took = False
        for _ in range(400):
            s.run('', 1); took |= s.c.peek('guardHas') > 127
            if s.caught: break
        assert s.guard()[0] > 9 and took == (kind in (STOKER, HOTHEAD)), (kind, took, s.guard())

def test_each_kind_has_his_own_colours_with_and_without_an_ember():
    for ember, level in ((0, 1), (0x80, 1), (0, 5), (0x80, 5)):          # the boilerworks and the Gasworks, where embers burn blue
        tints = build_art.tints(place_of(level)); looks = [tuple(t) for pair in tints for t in pair if t]; assert len(looks) == len(set(looks)) == 6
        kinds = [k for k in range(4) if tints[k][ember > 0]]; s = Stage((['.' * 28, '=' * 28] * 5), (0, 0), [(4 + 5 * i, 2 * i, k) for i, k in enumerate(kinds)], level); c = s.c
        for i in range(len(kinds)): c.poke('guardHas', ember, i); s.heat(i, 200)
        redraw(c); c.poke('hold', 1); s.run('', 3); jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0)
        d = difference(seen(c), picture(None, jack, guards_now(c), place_now(c), background_from(read_tables(c), place_now(c)))); assert not d, d

def test_every_level_starts_with_the_guards_as_drawn():
    import replay
    fields = ('RUNSP', 'CLIMBSP', 'TINTLO')
    for level in range(1, LAST + 1):
        rows = build_levels.read(build_levels.path(level)); want = [build_levels.GUARDS.index(rows[r][col]) for col, r in build_levels.spots(rows, build_levels.GUARDS)]
        c = replay.begin(level); got = [tuple(c.peek3(n, i) for n in fields) for i in range(c.peek('guards'))]; homes = [c.cartram()[1024 + (c.symbols['HOME'] & 255) + i] for i in range(len(want))]
        assert got == [tuple(kind_numbers(c, k)[n] for n in fields) for k in want], f'level {level}: {got}'
        assert homes == [r if k == WATCHMAN else 255 for k, (_, r) in zip(want, build_levels.spots(rows, build_levels.GUARDS))], f'level {level}: {homes}'

# ---- embers are too hot to hold for long ----------------------------------------
AWAY = ['......................=.....', '......................=.....', '......................=.....']          # Jack behind a wall, the guard to himself
def test_an_ember_gets_too_hot_to_hold():
    for kind in (STOKER, HOTHEAD):
        s = Stage(AWAY[:2] + ['.*.*.*.*.*.*.*.*.*.*..=.....'], (26, 2), [(8, 2, kind)]); held = lambda: s.c.peek('guardHas') > 127; n = s.count(EMBER)
        for go in range(3):
            s.until('', held, 1500); assert s.count(EMBER) == n - 1; t = s.until('', lambda: not held(), 700); assert 7 * 64 <= t <= 9 * 64, f'held it for {t} frames'
            x, y = s.guard(); assert x == int(x) and s.tile(int(x), 2) == EMBER and s.count(EMBER) == n, 'it should lie where he stands'
            s.run('', 2); assert read_tables(s.c) == tables(map_now(s.c)), 'the picture lost track of an ember'
            for f in range(3 * 64): s.run('', 1); assert not held(), f'took another one after {f} frames'

def test_he_puts_it_down_on_free_floor_only():
    s = Stage(['.' * 22 + '=.....', '-' * 22 + '=.....'], (26, 1), [(8, 1)]); s.carry(0, 1); s.run('', 400); assert s.heat(0) == 0 and s.c.peek('guardHas') > 127 and s.count(EMBER) == 0, 'not on a rope'
    s = Stage(['.' * 22 + '=.....', '-' * 10 + '..' + '-' * 10 + '=.....', '#' * 22 + '=.....'], (26, 1), [(3, 1)]); s.carry(0, 0); s.until('', lambda: s.count(EMBER), 900); assert s.tile(10, 1) == EMBER or s.tile(11, 1) == EMBER
    s = Stage(AWAY[:2] + ['*' * 22 + '=.....'], (26, 2), [(8, 2)]); s.carry(0, 0); s.run('', 300); assert s.count(EMBER) == 22 and s.c.peek('guardHas') > 127, 'not on another ember'

def test_every_guard_has_his_own_clock_and_a_new_level_starts_cold():
    s = Stage(['.' * 22 + '=.....', '=' * 22 + '=.....'] * 3 + AWAY, (26, 8), [(4, 0), (10, 2), (16, 4)])
    for i, t in enumerate((2, 6, 4)): s.carry(i, t)
    order = []
    for f in range(8 * 64):
        s.run('', 1); order += [i for i in range(3) if s.c.peek('guardHas', i) < 128 and i not in order]
    assert order == [0, 2, 1], order
    s.c.poke('jackDead', 2); s.until('', lambda: s.c.peek('hold')); assert [s.heat(i) for i in range(4)] == [0] * 4

def test_a_trapped_guard_cannot_take_his_ember_back_at_once():
    s = Stage(FLOOR, (10, 0), [(2, 0)]); s.run('L', 1); s.put(10, 0); s.carry(0); trap(s, 9); assert s.count(EMBER) == 1 and s.c.peek('guardHas') < 128 and s.heat(0) >= 3

# ---- guards in each other's way --------------------------------------------------
CELLAR = ['............................', '..==================H.......', '....................H.......', '....................H.......', '....................H.......', '..===H=====.........H.......',
          '.....H..............H.......', '.....H..............H.......', '========================H===', '........................H...', '........................H...', '........................H...']

def test_guards_do_not_block_each_other_for_ever():
    """The lower guard's way up to Jack passes the upper guard's floor, and the upper one can only get off it onto the lower one's. There is a cellar to step aside into.
    The upper one has to be at his ladder when the lower one steps aside: he used to stroll away just then, and it took them up to two minutes."""
    s = Stage(CELLAR, (4, 0), [(8, 4), (12, 7)]); took = []
    for moment in range(0, 256, 32):
        s.c.poke('frame', moment); s.put(4, 0); s.put_guard(0, 8, 4); s.put_guard(1, 12, 7); s.c.poke('jackDead', 0)
        took.append(s.until('', lambda: any(s.guard(i)[1] <= 0 for i in range(2)), 30 * 60))
    assert sum(took) / len(took) < 18 * 60, took

def test_a_guard_does_not_dither_on_his_way_to_a_long_ladder():
    """There isn't always time to look all the way up it. That has to wait for the next frame, and doesn't mean that somebody is in the way.
    He has just come down the short ladder, which leads nowhere."""
    s = Stage(CELLAR, (4, 0), [(8, 7), (24, 11)])
    for moment in range(0, 256, 32):
        s.c.poke('frame', moment); s.put(4, 0); s.put_guard(0, 8, 7); s.put_guard(1, 24, 11); s.c.poke('jackDead', 0); s.c.poke('guardHas', 5 + 0x40 + 0x20)
        took = s.until('', lambda: s.guard()[1] <= 0, 600); assert took <= 300, f'from moment {moment} it takes him {took} frames; without turning back it is 288'
