"""Title, starting, lives, score, switches, going from level to level, and sound."""
from screen import *
import build_sound, replay

AUDC0, AUDV0, AUDV1 = 0x15, 0x19, 0x1A
def text(c): return ''.join(build_art.STATUS[c.peek3('TEXT', i)] for i in range(12))
def waiting(c): return c.peek('hold') & c.symbols['WAITMOVE'] != 0 and not c.peek3('LIGHT')       # and the lights are on
def frames(c, n=1):
    for _ in range(n):
        lines = c.frame(); assert lines == 262, f'a frame took {lines} scanlines'
def until(c, done, limit=400):
    for f in range(limit):
        if done(): return f
        frames(c)
    raise AssertionError(f'nothing happened in {limit} frames: {text(c)}')
def press(c, n=2, **switch): c.switches(**switch); frames(c, n); c.switches(); frames(c, 2)
def on_title(c): return c.peek3('TITLE') != 0
def boot(): c = Core(); c.to_title(); return c
def game(level=1):
    """A new game at this level, without the words before it (test_places.py looks at those)."""
    c = replay.begin(level); frames(c, 2); return c
def climb_out(c):
    """Put Jack at the top of the open exit and let him climb out."""
    c.poke('hold', 0); c.poke('embers', 0); c.poke('exitCol', 0); c.poke('exitRow', 255); c.poke('guards', 0)
    c.lib.bf_cartram()[1280] = LADDER; c.poke('jackX', 0); c.poke('jackY', 0); c.joy('U')
    until(c, lambda: c.peek('jackDead') > 127 or c.peek3('LIGHT'), 5); c.joy(); frames(c)      # into the other place: the lights go down first
def finish(c):
    last = c.peek3('LEVEL') == LAST - 1; climb_out(c)
    if last: until(c, lambda: c.peek('jackDead') == 0); frames(c, 600); c.joy('F'); frames(c, 8); c.joy()       # the ending waits for Fire
    until(c, lambda: waiting(c) and not c.peek3('LIGHT'), 600)
def is_over(c): return c.peek3('LIGHT') > 127        # the screen that says how far he got
def lose(c, wait=True):
    """Jack is caught. After his last life: on to the title, unless the caller wants to see the screen before it."""
    c.poke('hold', 0); c.poke('jackDead', 3); until(c, lambda: waiting(c) or is_over(c))
    if is_over(c) and wait: until(c, lambda: not c.peek3('SNDPOS')); c.joy('F'); until(c, lambda: on_title(c)); c.joy(); frames(c, 2)
def shown(c):
    """The status bar as drawn on the screen."""
    frames(c, 2)
    top = TOP + 168 - c.lib.bf_startline(); rows = c.screen()[top:top + 13]; out = ''
    first = next(i for i, r in enumerate(rows) if any(r))
    for i in range(12):
        look = [sum((4 >> b) for b in range(3) if rows[first + 2 * r][56 + 4 * i + b]) for r in range(5)]
        out += next(ch for ch, g in build_art.GLYPH.items() if g == look)
    return out

def test_no_junk_on_the_screen_at_power_on():
    """Memory holds anything then, and the status bar is on show once before it is first drawn."""
    for _ in range(3):
        c = Core(); m = c.lib.bf_cartram()
        for i in range(2048): m[i] = 0xAA
        for f in range(8):
            c.frame(); junk = [y for y, row in enumerate(c.screen()[185:]) if f < 3 and any(row)]
            assert not junk, f'frame {f}: something on lines {junk} below the picture'

def test_starts_on_the_title_and_fire_or_reset_begins():
    for how in ('fire', 'reset'):
        c = boot(); frames(c, 300); assert on_title(c), 'should wait on the title'
        assert len({bytes(r) for r in c.screen()}) > 15, 'the title is nearly empty'
        if how == 'fire': c.joy('F'); frames(c, 3); c.joy()
        else: press(c, reset=True)
        until(c, lambda: waiting(c)); assert not on_title(c) and text(c) == 'L01 00000 X3' == shown(c), (text(c), shown(c))

def test_select_picks_the_starting_level():
    c = boot(); seen_ = []
    firsts = [f'L{n:02d}' for n in range(1, LAST + 1, 4)]
    for _ in range(len(firsts) + 1): seen_.append(text(c)[:3]); press(c, 5, select=True)
    assert seen_ == firsts + ['L01'], seen_
    press(c, reset=True); until(c, lambda: waiting(c)); assert text(c)[:3] == 'L05' == shown(c)[:3]

def test_nothing_moves_until_the_first_input():
    c = game(13); at = [c.peek('guardX', i) for i in range(3)] + [c.peek('jackX')]; frames(c, 200)
    assert waiting(c) and [c.peek('guardX', i) for i in range(3)] + [c.peek('jackX')] == at
    c.joy('R'); frames(c, 60); assert not waiting(c) and c.peek('jackX') > at[3] and [c.peek('guardX', i) for i in range(3)] != at[:3]

def far_guard(c, state):
    """A guard at the other end of Jack's floor, in this state"""
    c.poke('guardX', 100); c.poke('guardY', c.peek('jackY')); c.poke('guards', 1); c.poke('guardState', c.symbols[state])

MOST = 229999                                       # T9999
def points(score):
    """How the game writes a score: after 99999 the first digit goes on with letters."""
    return build_art.STATUS[score // 10000] + f'{score % 10000:04d}'
def set_score(c, score):
    for i, ch in enumerate(points(score)): c.poke3('TEXT', build_art.STATUS.index(ch), 4 + i)

def test_an_ember_scores_25():
    s = Stage(['.' * 28, '#' * 28], (3, 0)); c = s.c; m = c.lib.bf_cartram(); m[1024 + 512 + 4 * 28 + 5] = EMBER; c.poke('embers', 2); s.run('', 6)
    before = text(c); s.run('R', 40); assert before[4:9] == '00000' and text(c)[4:9] == '00025' == shown(c)[4:9], (before, text(c), shown(c))

def test_a_destroyed_guard_scores_50_and_a_trapped_one_nothing():
    s = Stage(['.' * 28, '#' * 28], (3, 0)); c = s.c; far_guard(c, 'G_TRAPPED'); s.run('', 8); assert text(c)[4:9] == '00000'
    far_guard(c, 'G_GONE'); s.run('', 16); assert text(c)[4:9] == '00050' == shown(c)[4:9], text(c)

def test_after_99999_the_score_goes_on_with_letters():
    """A0000 is 100000 (Nick). The letters that look like digits are left out: B, D, G, I, O. After H come the letters of the rounds."""
    assert [points(n * 10000)[0] for n in range(9, 23)] == list('9ACEFHLMNPQRST') and points(100000) == 'A0000' and points(MOST) == 'T9999'
def test_score_carries_and_stops_at_T9999():
    for before in (75, 950, 9950, 99925, 99950, 109975, 119999, *range(129950, 220000, 10000), 229925, 229949, 229950, 229999):
        s = Stage(['.' * 28, '#' * 28], (3, 0)); c = s.c; set_score(c, before); far_guard(c, 'G_GONE'); s.run('', 30)          # (the bar is drawn in six steps, one every four frames)
        assert text(c)[4:9] == points(min(before + 50, MOST)) == shown(c)[4:9] and text(c)[3] == ' ', (before, text(c), shown(c))
    for before in (75, 9975, 9985, 99975, 109950, 159980, 229970, 229975, 229999):
        s = Stage(['....*...*', '#' * 28], (3, 0)); c = s.c; set_score(c, before); s.run('R', 12); s.run('', 24); assert text(c)[4:9] == points(min(before + 25, MOST)) == shown(c)[4:9], (before, text(c), shown(c))
    for before in (750, 755, 19750, 99745, 99750, 149800, 229745, 229750, 229999):
        c = game(1); set_score(c, before); climb_out(c); until(c, lambda: waiting(c) and c.peek3('LEVEL') == 1, 900); assert text(c) == f'L02 {points(min(before + 250, MOST))} X3' == shown(c), (before, text(c))

def test_finishing_a_level_scores_250_and_goes_on():
    c = game(1); finish(c); assert text(c) == 'L02 00250 X3' == shown(c), (text(c), shown(c))

ROUNDS = 'LMNPQRST'
def test_each_round_has_its_letter_and_its_speed():
    """L01 in the first round, M01 in the second, and so on to T01. The Stokers do 75, 80, 84, 88, 92, 96, 100 and 104% of Jack's speed (Nick)."""
    jack = 103
    for loops, percent in enumerate((75, 80, 84, 88, 92, 96, 100, 104)):
        for hard in (False, True):
            c = game(1); c.poke3('LOOPS', loops); c.switches(hard=hard); finish(c); assert text(c)[:3] == f'{ROUNDS[loops]}02' == shown(c)[:3], (loops, text(c), shown(c))
            if not hard: run = c.peek3('GRUN'); assert run == round(jack * percent / 100), (loops, run)
            else: assert c.peek3('GRUN') == round(jack * (75, 80, 84, 88, 92, 96, 100, 104, 104)[loops + 1] / 100), f'round {loops + 1} with the switch on A: as fast as the next'
            speeds = [kind_numbers(c, k)['RUNSP'] for k in range(4)]; assert speeds[HOTHEAD] >= speeds[STOKER] > speeds[HEAVY], (loops, speeds)
        c = game(6); c.poke3('LOOPS', loops); finish(c)
        assert all(c.peek3('RUNSP', i) == kind_numbers(c, kind_of(c, i))['RUNSP'] for i in range(c.peek('guards'))), loops

def test_after_the_eighth_round_everything_stays_as_it_is():
    c = game(LAST); c.poke3('LOOPS', 6); finish(c); assert text(c)[:3] == 'T01' and c.peek3('LOOPS') == 7
    c.poke3('LEVEL', LAST - 1); finish(c); assert text(c)[:3] == 'T01' == shown(c)[:3] and c.peek3('LOOPS') == 7 and c.peek3('GRUN') == 107, (text(c), c.peek3('LOOPS'))

def test_an_extra_life_every_four_levels_up_to_nine():
    c = game(1); lives = []
    for _ in range(8): finish(c); lives.append(text(c)[11])
    assert ''.join(lives) == '33344445', lives
    c.poke3('TEXT', 9, 11)
    for _ in range(4): finish(c)
    assert text(c)[:3] == 'L13' and text(c)[11] == '9'

def test_after_the_last_level_it_starts_again_with_faster_guards():
    c = game(LAST - 3); speed = c.peek3('GRUN')
    for _ in range(4): finish(c)
    assert text(c)[:3] == 'M01' and c.peek3('GRUN') > speed

def test_losing_a_life_restarts_the_level():
    c = game(13); c.poke('hold', 0); c.poke('embers', 5); lose(c)
    assert text(c) == 'L13 00000 X2' == shown(c) and map_now(c) == LEVEL and c.peek('embers') == ''.join(LEVEL).count('*')

def test_the_last_life_ends_the_game_on_the_title_with_the_score_showing():
    c = game(1); finish(c)
    for _ in range(3): assert not on_title(c); lose(c)
    assert on_title(c); frames(c, 3); assert text(c)[4:] == '00250 X0' and shown(c) == text(c), (text(c), shown(c))
    press(c, reset=True); until(c, lambda: waiting(c)); assert text(c) == 'L01 00000 X3'

def test_the_colour_switch_pauses_everything_in_silence():
    c = game(13); c.joy('R'); frames(c, 30); c.switches(pause=True); frames(c, 4); at = [c.peek('guardX', i) for i in range(3)] + [c.peek('jackX')]
    for _ in range(100): assert all(v == 0 for a, v, l, k in c.pokes() if a in (AUDV0, AUDV1))
    assert [c.peek('guardX', i) for i in range(3)] + [c.peek('jackX')] == at
    c.switches(); frames(c, 40); assert c.peek('jackX') != at[3]

def test_reset_and_select_during_a_game():
    c = game(5); finish(c); c.poke('hold', 0); frames(c, 5); press(c, 30, reset=True); until(c, lambda: waiting(c)); assert text(c) == 'L05 00000 X3', text(c)
    c.poke('hold', 0); frames(c, 5); press(c, 30, select=True); until(c, lambda: on_title(c)); frames(c, 60); assert on_title(c) and text(c)[:3] == 'L05'

def test_left_difficulty_sets_the_guards_speed():
    runs = []
    for hard in (False, True):
        c = boot(); c.switches(reset=True, hard=hard); frames(c, 2); c.switches(hard=hard); until(c, lambda: waiting(c)); runs.append((c.peek3('GRUN'), c.peek3('GCLIMB')))
    assert runs[0] == (77, 230) and runs[1][0] > 77 and runs[1][1] > 230 and runs[1][0] < 103, runs

def loud(c, n, voice=AUDV0):
    """How many of the next n frames make a sound."""
    count = 0; level = 0
    for _ in range(n):
        for a, v, l, k in c.pokes():
            if a == voice: level = v & 15
        count += level > 0
    return count

def test_every_event_makes_a_sound_that_ends():
    def dig(c): c.joy('F')
    def ember(c): c.poke('embers', c.peek('embers') - 1)
    def trapped(c): far_guard(c, 'G_TRAPPED')
    def destroyed(c): far_guard(c, 'G_GONE')
    def caught(c): c.poke('jackDead', 59)
    for event in (dig, ember, trapped, destroyed, caught):
        c = Stage(['*' + '.' * 26 + '*', '#' * 28], (5, 0)).c; c.mute = True; c.switches(); c.frame(150); assert loud(c, 20) == 0, f'{event.__name__}: not quiet before'
        event(c); assert loud(c, 12) >= 4, f'{event.__name__}: silent'
        if event is not caught: c.joy(); c.frame(60); assert loud(c, 20) == 0, f'{event.__name__}: never ends'

def test_footsteps_and_a_pulse_that_quickens_before_a_hole_closes():
    s = Stage(['.' * 28, '#' * 28], (5, 0)); s.c.mute = True; s.c.switches(); s.run('', 100); beats = lambda n: loud(s.c, n, AUDV1)
    s.c.joy('R'); assert beats(60) >= 6, 'no footsteps'
    s.c.joy(); s.run('', 5); calm = beats(150); s.put(20, 0); s.run('F', 20); s.run('', 215); quick = beats(75) * 2
    assert 0 < calm < 40 and quick > calm * 1.8, (calm, quick)

def test_level_start_and_level_clear_have_tunes():
    c = boot(); c.mute = True; press(c, reset=True); assert loud(c, 60) > 30       # with the words before the first level. With music on, the theme starts instead
    until(c, lambda: waiting(c))
    c.poke('hold', 0); c.poke('embers', 0); c.poke('exitCol', 0); c.poke('exitRow', 255); c.poke('guards', 0)
    c.lib.bf_cartram()[1280] = LADDER; c.poke('jackX', 0); c.poke('jackY', 0); c.joy('U'); frames(c, 4); c.joy(); assert loud(c, 60) > 30

def seen(rows, art, tint):
    """Where a complete sprite is on the screen, every line of it in its own colour: [(x, y, which drawing)]."""
    out = []
    for y in range(len(rows) - 11):
        if tint[1] not in rows[y + 1] or tint[-1] not in rows[y + 10]: continue
        for x in range(8, 150):
            if tint[1] not in rows[y + 1][x:x + 5]: continue
            for name, shape in art.items():
                if all([v == tint[r] for v in rows[y + r][x:x + 5]] == [ch == '#' for ch in line] for r, line in enumerate(shape)): out.append((x, y, name))
    return out
GUARDS = {(n, way): [l[::way] for l in s.split()] for n, s in build_art.GUARD.items() for way in (1, -1)}      # 1 looks right
JACKS = {n: s.split() for n, s in build_art.JACK.items()}

def test_the_title_shows_jack_beside_a_stoker_the_bricks_close_over():
    c = boot(); robot = set(); poses = set()
    for _ in range(256):
        frames(c); rows = c.screen(); floor = 11 + seen(rows, JACKS, build_art.JACK_COL)[0][1]
        (x, y, pose), = seen(rows, JACKS, build_art.JACK_COL); poses.add(pose); assert 60 < x < 72, x           # the hole is in the middle, 76 to 83
        robot.add(sum(v in build_art.GUARD_COL for r in rows[floor:floor + 14] for v in r[74:86]))
    assert max(robot) > 30 and 0 in robot, robot; assert poses == {'Dig', 'Run1', 'Hang'}, poses                 # digs, watches, cheers

def test_the_title_shows_the_other_kinds_of_stoker_on_their_rounds():
    c = boot(); height = {}; walked = {}
    for kind in (HOTHEAD, WATCHMAN, HEAVY):
        places = []
        for _ in range(900):
            frames(c); rows = c.screen(); looks = [t for t in build_art.TINTS[kind] if t]
            (x, y, (_, way)), = [at for t in looks for at in seen(rows[60:], GUARDS, t)]; places.append((x, way)); height.setdefault(kind, y); assert height[kind] == y
        steps = [b[0] - a[0] for a, b in zip(places, places[1:])]; walked[kind] = sum(map(abs, steps)); ends = min(places)[0], max(places)[0]
        assert set(steps) == {-1, 0, 1} and all(b[1] == (step or a[1]) or b[0] in ends for step, a, b in zip(steps, places, places[1:])), 'looks the way he walks'
        assert min(x for x, _ in places) < 26 and max(x for x, _ in places) > 130, 'from one end of his floor to the other'
    assert height[HOTHEAD] < height[WATCHMAN] < height[HEAVY] and walked[HOTHEAD] > walked[WATCHMAN] > walked[HEAVY] > 100, (height, walked)

def landing(fall, rows=None):
    """Which sound Jack makes after falling this many rows, and how many frames after he lands."""
    s = Stage(rows or ['.' * 28] * 11 + ['#' * 28], (5, 10)); c = s.c; c.mute = True; c.switches(); s.run('', 60); s.put(5, 10 - fall)
    down = s.until('', lambda: s.at[1] == 10, 300) if not rows else 0
    for f in range(12):
        if c.peek3('SNDPOS'): break
        s.run('', 1)
    names = {c.symbols[n]: n for n in ('SND_THUD1', 'SND_THUD2', 'SND_THUD3')}; at = c.peek3('SNDPOS')
    return next((names[v] for v in names if v <= at < v + 4), None), f

def test_a_long_fall_ends_in_a_thud_deeper_the_longer_it_was():
    heard = [landing(n) for n in (1, 2, 3, 4, 5, 7, 8, 10)]
    assert [n for n, _ in heard] == [None, None, 'SND_THUD1', 'SND_THUD1', 'SND_THUD2', 'SND_THUD2', 'SND_THUD3', 'SND_THUD3'], heard
    assert all(f <= 4 for n, f in heard if n), f'too long after he lands: {heard}'
    low = [max(p for t, v, p, _ in build_sound.SOUNDS[n] if t == 6) for n in ('THUD1', 'THUD2', 'THUD3')]; assert low == sorted(set(low)), low

def test_no_thud_from_a_ladder_a_rope_or_the_start_of_a_level():
    s = Stage(['.....H' + '.' * 22] * 10 + ['.' * 28, '#' * 28], (5, 0)); c = s.c; c.mute = True; c.switches(); heard = set()
    def quiet(keys, n):
        for _ in range(n): s.run(keys, 1); heard.add(c.peek3('SNDPOS'))
    quiet('D', 105); assert s.at[1] >= 9
    s = Stage(['.' * 28] * 5 + ['----------' + '.' * 18, '.' * 28, '#' * 28], (5, 6)); c = s.c; c.mute = True; c.switches(); s.run('', 60); s.put(5, 0); quiet('', 80); assert s.at[1] == 5, 'should have caught the rope'
    c = game(3); c.mute = True
    for _ in range(60): frames(c); heard.add(c.peek3('SNDPOS'))
    thuds = range(c.symbols['SND_THUD1'], c.symbols['SND_THUD3'] + 4); assert not heard & set(thuds), heard

def test_jack_waves_until_the_first_move():
    c = game(1); at = c.peek('jackX'), c.peek('jackY'); arts = []
    for _ in range(96): frames(c); arts.append(c.peek('jackArt'))
    stand, up = c.symbols['ART_STAND'], c.symbols['ART_HANG']; turns = sum(a != b for a, b in zip(arts, arts[1:]))
    assert set(arts) == {stand, up} and 5 <= turns <= 13 and (c.peek('jackX'), c.peek('jackY')) == at, (set(arts), turns)
    for keys in ('R', 'F'):
        c = game(1); frames(c, 20); c.joy(keys); frames(c, 3); c.joy(); frames(c, 30); seen_ = set()
        for _ in range(60): frames(c); seen_.add(c.peek('jackArt'))
        assert up not in seen_, f'still waving after {keys}'

def ending():
    """The last level finished, its tune over, and the ending on the screen."""
    c = game(LAST); climb_out(c); until(c, lambda: c.peek('jackDead') == 0); frames(c, 2); assert c.peek3('LEVEL') == LAST - 1, 'no ending'; return c
def bar(c):
    top = TOP + 168 - c.lib.bf_startline(); rows = [[v > 0 for v in r[56:104]] for r in c.screen()[top:top + 13]]; first = next(i for i, r in enumerate(rows) if any(r)); return rows[first:first + 10:2]

def test_after_level_24_the_boiler_goes_out_and_the_stokers_stop_floor_by_floor():
    c = ending(); stopped = {}; was = {}; poses = set(); crushes = 0; noisy = False; tints = {k: tuple(build_art.TINTS[k][0]) for k in (HOTHEAD, WATCHMAN, HEAVY)}; cold = tints[HEAVY]
    for f in range(900):
        rows = c.screen(); (x, y, pose), = seen(rows, JACKS, build_art.JACK_COL); poses.add(pose); floor = y + 11
        assert all(rows[floor + 1 + l][74:86] in (bytes([rows[floor + 1 + l][40]]) * 12, bytes(12)) for l in range(11)), 'the last hole is closed'
        looks = {*tints.values(), tuple(build_art.TINTS[HOTHEAD][1])} if f < 60 else {cold} if f > 800 else set()
        if looks: assert len([at for t in looks for at in seen(rows[floor + 12:], GUARDS, t)]) == 3, f'frame {f}: a Stoker on every floor'
        for i, k in enumerate((HOTHEAD, WATCHMAN, HEAVY)):
            at = c.peek('scPhase', i)
            if was.get(k) != at: stopped[k] = f; was[k] = at
        now = c.symbols['SND_CRUSH'] <= c.peek3('SNDPOS') < c.symbols['SND_EXIT']; crushes += now and not noisy; noisy = now
        lit = {v for r in rows[floor + 13:floor + 13 + 72] for v in r if v > 15}
        if f < 60: assert len(lit) > 8, f'frame {f}: too dark already'
        if f > 800: assert not lit, f'frame {f}: should be cold and grey: {lit}'
        frames(c)
    assert poses == {'Run1', 'Hang'}, poses; assert 60 < stopped[HEAVY] < stopped[WATCHMAN] < stopped[HOTHEAD] < 600, stopped; assert crushes == 3, 'each one grinds to a halt'

def test_the_ending_says_well_done_and_shows_the_score():
    c = ending(); frames(c, 600); looks = {}
    for _ in range(300): frames(c); looks[str(bar(c))] = looks.get(str(bar(c)), 0) + 1; assert text(c) == f'L{LAST} 00250 X3'
    message = [[ch == '#' for ch in row] for row in build_art.MESSAGE]
    c.poke3('DIRTY', 6); frames(c, 20); score = str(bar(c)); assert looks.get(str(message), 0) > 90 and looks.get(score, 0) > 90, {k == score: n for k, n in looks.items()}

def test_the_ending_waits_for_fire_and_then_the_game_goes_on_faster():
    c = ending(); c.joy('F'); frames(c, 30); c.joy(); frames(c, 1000); assert c.peek3('LEVEL') == LAST - 1 and not waiting(c), 'one early press must not end it'
    c.joy('F'); frames(c, 8); c.joy(); until(c, lambda: waiting(c)); frames(c, 30); assert waiting(c), 'the level should wait for the first move'
    assert text(c) == 'M01 00250 X4' == shown(c) and c.peek3('LOOPS') == 1, text(c)

def test_holding_fire_in_the_ending_does_not_dig_in_the_next_level():
    c = ending(); frames(c, 700); c.joy('F'); until(c, lambda: c.peek3('LEVEL') == 0 and waiting(c))
    for _ in range(60): frames(c); assert c.peek('digTime') == 0

def test_reset_and_select_work_in_the_ending():
    c = ending(); frames(c, 100); press(c, reset=True); until(c, lambda: waiting(c)); assert text(c) == f'L{LAST} 00000 X3' and c.peek3('LOOPS') == 0, text(c)
    c = ending(); c.poke3('START', 0); frames(c, 700); press(c, select=True); until(c, lambda: on_title(c)); frames(c, 200); assert on_title(c) and text(c)[:3] == f'L{LAST}'
    assert len([at for t in [t for k in range(1, 4) for t in build_art.TINTS[k] if t] for at in seen(c.screen()[60:], GUARDS, t)]) == 3, 'the title is lit again'

def test_the_title_takes_turns_between_the_last_score_and_the_best():
    def title(c): return {text(c)[4:] for _ in range(300) if not frames(c)}
    def over(c):
        while not on_title(c): lose(c)
        frames(c, 3)
    assert title(boot()) == {'00000 X3', '00000 HI'}
    c = game(1); finish(c); over(c); assert shown(c) == text(c) == 'L02 00250 X0'.replace('L02', text(c)[:3]); assert title(c) == {'00250 X0', '00250 HI'}
    for score in ('00250', '00000', '00250'):                                        # a worse game keeps the best score, whichever is showing when it starts
        until(c, lambda: text(c)[4:9] == score, 300); frames(c, 4); assert shown(c) == text(c)
        press(c, reset=True); until(c, lambda: waiting(c)); assert text(c) == 'L01 00000 X3'; over(c); assert title(c) == {'00000 X0', '00250 HI'}, title(c)
    press(c, reset=True); until(c, lambda: waiting(c)); finish(c); finish(c); c.poke('hold', 0); frames(c, 5); press(c, 30, select=True); until(c, lambda: on_title(c))
    assert title(c) == {'00500 X3', '00500 HI'}, title(c)
    press(c, reset=True); until(c, lambda: waiting(c)); finish(c); finish(c); finish(c); c.poke('hold', 0); frames(c, 5); press(c, 30, reset=True); until(c, lambda: waiting(c)); over(c)
    assert title(c) == {'00000 X0', '00750 HI'}, title(c)
