"""The critic of the levels (tools/critic.py): it has to find the faults that Nick and the measurements found in the levels of 1.1, which are kept in
tests/levels, and to leave alone what works."""
import random
from screen import *
import critic, standoffs

def drawing(name): return build_levels.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'levels', name + '.txt'))
def places(name): return {(kind, *w) for kind, _, where in standoffs.locked(drawing(name)) for w in where}

def test_finds_guards_who_are_locked_in():
    assert places('twin_stacks') == {('G', 7, 11, 16), ('G', 12, 0, 27)}, 'one on the roof of the box, and the other below him'
    assert ('R', 10, 12, 15) in places('hopper') and ('G', 10, 12, 15) in places('hopper'), 'the bottom of the funnel'
    assert {('G', 7, 16, 20), ('R', 10, 18, 22)} <= places('loose_floor'), 'between the loose plates, and on the island'
    assert ('B', 9, 11, 16) in places('old_workings'), 'below the shaft'
    assert {(k, r) for k, r, _, _ in places('deep_seam')} == {('G', 1), ('R', 4), ('B', 7), ('G', 12)}, 'nobody ever leaves his floor'

    assert places('pipeworks') == {('R', 1, 18, 25), ('G', 4, 17, 27)}, 'both above a Watchman, who never lets them down'

def test_guards_who_can_always_move_on_are_not_locked_in():
    for name in ('two_deep', 'safe', 'quick_fill', 'twin_stacks_bridge', 'four_guards'): assert places(name) == set(), name

def test_the_proof_agrees_with_the_game():
    """Where it says for ever, he stays, whatever Jack does. (Jack does not dig.)"""
    s = Stage(build_levels.tiles(drawing('twin_stacks'))[:13], (7, 12), [(13, 7), (20, 12)]); c = s.c; rnd = random.Random(4)
    for k in range(20):
        col, row = rnd.choice(((4, 1), (23, 1), (4, 7), (23, 7), (0, 12), (27, 12), (13, 9)))
        for f in range(200): c.poke('jackX', col * 4); c.poke('jackY', row * 12); c.frame(); c.poke('jackDead', 0); assert c.peek('guardY') == 7 * 12

def test_the_tour_sees_whether_guards_hunt():
    bad, good = (critic.tour(drawing(n)) for n in ('twin_stacks', 'twin_stacks_bridge'))
    assert bad['reached'] < 40 and bad['stuck'] > 60, bad; assert good['reached'] >= 60 and good['stuck'] < 40, good

def test_how_alike_two_drawings_are():
    assert critic.alike(drawing('safe'), drawing('safe')) == 100; assert critic.alike(drawing('safe'), drawing('quick_fill')) > 50
    assert critic.alike(drawing('two_deep'), drawing('four_guards')) < 40

def test_a_symmetrical_level_is_no_fault():
    """Nick, 2026-12-31: they can look good. Only levels that look like each other are a fault."""
    rows = drawing('safe'); half = build_levels.COLS // 2; same = sum(r[c] == r[-1 - c] for r in build_levels.tiles(rows)[:13] for c in range(half)); assert same * 100 // (13 * half) > 90
    assert not [w for w in critic.judge(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'levels/safe.txt'))['wrong'] if w[0] == 'sameness']

def test_finds_floors_where_a_guard_can_corner_him():
    """Nobody can dig there, and the guard comes by the only way off."""
    rows = drawing('slow_in_front'); assert critic.cornered(rows) == [(12, 0, 27)]
    assert critic.cornered(build_levels.read(build_levels.path(27))) == [], 'a second ladder'
    assert critic.cornered([r.replace('R', '.').replace('B', 'W') for r in rows]) == [], 'a Watchman never comes down'
    assert critic.cornered(rows[:12] + [rows[12].replace('J...H', 'J=..H')] + rows[13:]) == [(12, 0, 18), (12, 20, 27)], 'a wall: one part has no way off at all'

def test_finds_places_that_jack_cannot_get_back_from():
    pit = ['^...........................'] * 2 + ['H###########################'] + ['H...........................'] * 2 + ['H####=...=##################', 'H....=...=..................',
           'H....=.*.=..................', 'H....=====..................'] + ['H...........................'] * 3 + ['H..J.........G..............', '=' * 28]
    assert critic.dead_ends(pit) == [(7, 6), (7, 7), (7, 8)], 'a pit of bedrock'
    pit[8] = 'H....=###=..................'; assert critic.dead_ends(pit) == [], 'he can dig his way out'
    assert critic.dead_ends(drawing('four_guards')) == []

def test_an_ember_under_a_ladder_cannot_be_dug_out():
    """Jack can only dig where nothing is above the brick."""
    from routes import problems
    chute = ['^...........................'] * 2 + ['H###########################'] + ['H...........................'] * 5 + ['H..H........................', 'H##########H################', 'H.=*=......H................',
             'H.=.=......H................', 'H......J...H..G.............', '=' * 28]
    assert 'ember at row 10 column 3' in ' '.join(problems(chute)); chute[8] = 'H...........................'; assert problems(chute) == [], problems(chute)

def test_finds_floors_where_an_ember_would_be_lost():
    """A Stoker puts his ember down when it gets too hot. Jack has to be able to go there."""
    rows = ['^...........................'] * 2 + ['H======.====================', 'H.....=.=...................', 'H.....=.=.........G.........', 'H.....=.=====H=======H======'] + ['H............H.......H......'] * 6 + ['H..J..*......H.......H......', '=' * 28]
    assert critic.lost(rows) == []
    rows[6:12] = ['H..........=.........H......'] * 6; rows[5] = 'H.....=.=============H======'; rows[12] = 'H..J..*....=.........H......'
    assert (12, 15) in critic.lost(rows) and (4, 15) in critic.lost(rows), 'the right half is shut off by a wall'
    rows[4] = rows[4].replace('G', 'W'); assert critic.lost(rows) == [], 'a Watchman takes no embers'
    for name in ('four_guards', 'twin_stacks_bridge', 'two_deep'): assert critic.lost(drawing(name)) == [], name

def test_sees_whether_digging_is_needed():
    """Without digging he can't get into the vault, or at the embers in the box. The Lattice only needs ladders."""
    assert critic.needs_digging(drawing('quick_fill')) and critic.needs_digging(drawing('twin_stacks_bridge'))
    walk = ['^...........................'] * 2 + ['H###########################'] + ['H...........................'] * 9 + ['H..J..*......G..............', '=' * 28]
    assert not critic.needs_digging(walk); walk[11], walk[12] = 'H..=..#=....................', 'H..=J.=*=....G..............'
    assert critic.needs_digging(walk), 'the ember is walled in'

def test_knows_how_much_room_a_level_takes():
    small = ['^...........................'] * 2 + ['H###########################'] + ['H...........................'] * 9 + ['H..J..*......G..............', '=' * 28]
    assert 0 < critic.room(small) < critic.room(drawing('pipeworks')) < 100

def test_embers_side_by_side_are_found():
    """A tile is one dot of the background wide, so two embers without a gap look like one long bar (Nick)."""
    assert critic.joined(drawing('twin_stacks_bridge')) == [(9, 13)], 'in the box'
    assert critic.joined(drawing('four_guards')) == []

def test_embers_against_a_wall_are_found():
    """For the same reason an ember right beside brick looks like more brick."""
    assert critic.at_wall(drawing('twin_stacks_bridge')) == [(4, 3), (4, 24)]
    assert critic.at_wall(drawing('four_guards')) == []
    rows = ['.' * 28] * 14; rows[5] = '...=*.....*=....*.=.........'; assert critic.at_wall(rows) == [(5, 4), (5, 10)], 'bedrock is no different'

def test_ropes_over_a_floor_are_found():
    """Nobody can dig below a rope: over the box of Level 4 they left one tile to dig in (Nick)."""
    assert critic.over_floor(drawing('twin_stacks_bridge')) == [(7, 11), (7, 12), (7, 14), (7, 15), (7, 16)]
    rows = list(drawing('twin_stacks_bridge')); rows[7] = '..#.*..H.--..G..---.H..*.#..'; assert critic.over_floor(rows) == [(7, 16)]

def test_careful_routes_are_kept_as_long_as_the_drawing_is_the_same():
    """They used to be forgotten when anything in the game changed, and then only the fastest and most dangerous route counted."""
    here = critic.stamp(1); path = build_levels.path; text = open(path(1)).read()
    with __import__('tempfile').TemporaryDirectory() as there:
        other = os.path.join(there, '01.txt'); build_levels.path = lambda n: other
        try:
            open(other, 'w').write('; another heading\n' + text); assert critic.stamp(1) == here
            open(other, 'w').write(text.replace('*', '.', 1)); assert critic.stamp(1) != here
        finally: build_levels.path = path

def test_an_unfair_start_is_found():
    rows = [r.replace('J', '.') for r in drawing('four_guards')]; rows[12] = rows[12].replace('*....B', '*..J.B'.replace('J', 'J'))
    assert critic.fair_start(rows) < 180; assert critic.fair_start(drawing('four_guards')) == 180

def test_exceptions_are_written_in_the_level_and_need_a_reason():
    text = ['; 26: Pressure Drop.', '; ok standoffs: two guards are locked in with the embers']
    assert critic.exceptions(text) == {'standoffs': 'two guards are locked in with the embers'}
    try: critic.exceptions(['; ok standoffs:']); assert False, 'no reason given'
    except SystemExit: pass

def test_the_curve_rises():
    bands = [critic.band(n) for n in range(1, 36)]; assert bands[0][0] == 0 and bands[-1][1] == 60
    assert all(a[0] <= b[0] and a[1] <= b[1] for a, b in zip(bands, bands[1:]))

def test_a_broken_drawing_is_refused_in_words():
    """Instead of a crash, or of waiting for ever for a worker who has given up."""
    import subprocess, tempfile
    good = drawing('four_guards'); row = next(r for r in range(14) if 'G' in good[r])
    for change, words in ((lambda r: r[:-1], '27 columns'), (lambda r: r, 'nothing to stand on')):
        rows = list(good)
        if words == '27 columns': rows[12] = change(rows[12])
        else: rows[row], rows[row + 1] = rows[row].replace('G', '.'), rows[row + 1]; rows[3] = 'G' + '.' * 27; rows[4] = '.' * 28
        with tempfile.TemporaryDirectory() as there:
            path = os.path.join(there, 'sketch.txt'); open(path, 'w').write('; a sketch\n' + '\n'.join(rows) + '\n')
            try: done = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/critic.py'), path], capture_output=True, text=True, timeout=20)
            except subprocess.TimeoutExpired: assert False, f'{words}: it hangs'
            assert done.returncode == 1 and words in done.stdout + done.stderr and 'Traceback' not in done.stderr, (words, done.stderr[-300:])

def test_a_recording_in_which_he_is_caught_is_no_solution():
    """If it goes on for long enough he loses all his lives, Fire starts a new game, and the lights that come on look as if he had got out."""
    try: found = critic.danger(5, [('R', 12), ('', 600), ('F', 10)] * 12)
    except RuntimeError as e: assert 'caught' in str(e), e; return
    assert False, f'it counts as a solution, with {found}% danger'
