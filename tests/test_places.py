"""The boilerworks and the Gasworks: two looks and two tunes, taking turns every four levels."""
from screen import *
import build_sound, replay
from test_game import boot, game, frames, until, press, finish, climb_out, lose, on_title, ending
from test_music import listen, longest_gap, pace, STEP

def once(notes): return [a for a, b in zip(notes, [None] + notes) if a != b]
def tune(c, n=200):
    """Which place's tune is playing, by its notes: a list, normally of one."""
    heard = once([m[:2] for _, m in listen(c, n)])[1:-1]; assert len(heard) > 4, heard; found = []
    for i, t in enumerate(build_sound.TUNES):
        whole = once([build_sound.PITCH[w] for b in t['song'].split() * 2 for w in t['melody'][b.split('/')[0]].split() if w != '.'])
        if any(whole[k:k + len(heard)] == heard for k in range(len(whole))): found.append(i)
    return found
def waiting(c): return c.peek('hold') & c.symbols['WAITMOVE'] != 0          # loaded, but it may still be dark
def fresh(c): return c.peek3('HALF') & 16 == 0 and c.peek3('STEPNO') < 24          # it has just started from the top

def test_the_places_take_turns_every_four_levels():
    for level in range(1, LAST + 1):
        c = replay.begin(level); c.poke('hold', 1); c.frame(3); jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0)
        d = difference(seen(c), picture(map_now(c), jack, guards_now(c), (0, 0, 0, 0, 1, 1, 1, 1)[(level - 1) % 8])); assert not d, f'level {level}: {d}'

def test_each_place_has_its_own_tune():
    for level in (1, 4, 5, 8, 9, 16, 17, 24, LAST): assert tune(replay.begin(level)) == [(level - 1) // 4 % 2], level

def test_the_tune_changes_when_he_climbs_into_the_other_place():
    c = game(4); finish(c); assert c.peek3('LEVEL') == 4 and fresh(c) and tune(c) == [1]
    c = game(8); finish(c); assert c.peek3('LEVEL') == 8 and fresh(c) and tune(c) == [0]
    c = game(5); finish(c); assert tune(c) == [1], 'still the Gasworks'

def test_a_lost_life_starts_the_same_tune_again():
    for level in (1, 5): c = game(level); lose(c); assert waiting(c) and tune(c) == [place_of(level)], level

def test_the_title_always_has_the_first_tune():
    c = boot(); assert tune(c) == [0]
    c = game(5); c.poke('hold', 0); frames(c, 300); press(c, select=True); until(c, lambda: on_title(c)); assert fresh(c) and tune(c) == [0], 'after Select'
    c = game(5)
    while not on_title(c): lose(c)
    assert tune(c) == [0], 'after the last life'

def test_reset_from_one_place_to_the_other():
    c = game(5); c.poke('hold', 0); frames(c, 100); c.poke3('START', 0); press(c, reset=True); until(c, lambda: waiting(c)); assert c.peek3('LEVEL') == 0 and fresh(c) and tune(c) == [0]
    c.poke('hold', 0); frames(c, 100); c.poke3('START', 4); press(c, reset=True); until(c, lambda: waiting(c)); assert c.peek3('LEVEL') == 4 and fresh(c) and tune(c) == [1]

def test_the_ending_goes_back_to_the_first_tune():
    c = game(LAST); climb_out(c); until(c, lambda: c.peek('jackDead') == 0); assert tune(c) == [0]

def test_both_tunes_shift_up_a_gear_when_the_exit_opens():
    for level in (1, 5):
        c = game(level); c.joy('R'); frames(c, 10); c.joy(); c.poke('guards', 0); assert pace(c) == {STEP}; c.poke('embers', 0); frames(c, 60); assert pace(c) == {6}, level

def test_the_glow_changes_back():
    """The colours of Stokers with an ember are kept from level to level, so both ways need a look."""
    c = game(4); finish(c); want = [build_art.tints(1), build_art.tints(0)]
    for t in want:
        at = lambda name: [c.peek3(name, i) for i in range(11)]
        assert at('EmberCol') == t[0][1] and [c.peek3('HotCol', 11 + i) for i in range(11)] == t[1][1], c.peek3('LEVEL') + 1
        if t is want[0]:
            for _ in range(4): finish(c)

# ---- the crossing: the old place goes dark, a few words, and the new one lights up from the bottom ----
def written(c):
    """The rows of small text on the screen above the status bar, as pictures, with their colours."""
    rows = c.screen(); top = TOP - c.lib.bf_startline(); out = []; y = top
    while y < top + 168:
        if any(rows[y]):
            block = rows[y:y + 10]; out.append((tuple(''.join('#' if v else '.' for v in r[56:104]) for r in block[::2]), max(v for r in block for v in r))); y += 10
        else: y += 1
    return out
def strata(colours):
    """Lines of text run through the logo's colours, from the top of it to the bottom: each line its own."""
    at = [build_art.LOGO_COL.index(v) for v in colours]; return len(at) > 1 and at == sorted(set(at)) and at[0] == 0
def words_of(place): return [tuple(build_art.words(l)) for l in build_art.CROSSING[place]]
def crossing(level):
    """Finishes this level and films everything up to the first frame in which the next one can start."""
    c = game(level); climb_out(c); film = []; bars = set()
    for f in range(600):
        rows = c.screen(); bars.add(next((y for y in range(TOP - c.lib.bf_startline() + 168, len(rows)) if any(rows[y])), None))
        if c.peek('jackDead') < 128 or c.peek3('LEVEL') == level:          # (the tune in between has always used that byte too: nothing else needs it)
            if f and before: assert c.peek('stackGuard') == 0xA5, f'the stack ran into the variables in frame {f}'
            c.poke('stackGuard', 0xA5); before = True
        else: before = False
        film.append((c.peek3('LIGHT'), waiting(c), [bytes(r) for r in seen(c)], written(c) if f % 2 == 0 and not waiting(c) and c.peek3('LEVEL') == level else None)); frames(c)
        if waiting(c) and not c.peek3('LIGHT'): break
    assert len(bars - {None}) == 1, f'the status bar moves: {bars}'
    assert c.lib.bf_wrong_port() == 0, 'cartridge memory used through the wrong address'
    return c, film

def test_a_crossing_dims_the_old_place_says_where_he_is_going_and_lights_the_new_one():
    for level in (4, 8):
        place = place_of(level + 1); c, film = crossing(level); assert 200 < len(film) < 330, f'{len(film)} frames'
        light = [sum(v & 14 for r in rows for v in r) for _, w, rows, _ in film if not w][:30]
        assert light[0] > 4 * max(1, light[24]) and all(b <= a for a, b in zip(light, light[1:])), f'the old place should go dark step by step: {light}'
        said = [t for *_, t in film if t and len(t) == 2]; assert len(said) > 40 and all([l for l, _ in t] == words_of(place) for t in said), 'the words'
        assert {v for l, v in said[-1]} == {build_art.PLACES[place]['glow'][1]}, 'their colour'
        up = [rows for l, w, rows, _ in film if w]; assert 30 < len(up) < 70, f'{len(up)} frames of lighting up'
        lit = [min((y // 12 for y in range(168) if y % 12 in (0, 2, 3) and max(rows[y][24:136])), default=14) for rows in up]      # sprites are in there too, but they don't move
        c.frame(2); c.poke('hold', 1); c.frame(3); jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0)
        d = difference(seen(c), picture(map_now(c), jack, guards_now(c), place)); assert not d, f'level {level + 1} at the end: {d}'
        floors = [sum(any(rows[12 * r][x] for x in range(24, 136)) and bytes(rows[12 * r]).count(rows[12 * r][30]) > 0 for r in range(14)) for rows in up]
        assert floors[0] <= 5 and floors[-1] >= floors[0], floors
        low, high = [next((f for f, rows in enumerate(up) if sum(v > 0 for v in rows[12 * r][24:136]) >= 12), None) for r in (13, max(r for r in range(9) if sum(ch in '#=' for ch in map_now(c)[r]) >= 6))]
        assert low is not None and high is not None and low < high, f'from the bottom up: {low, high}'

def test_only_a_crossing_and_a_new_game_have_words():
    for level in (1, 5, 7):
        c = game(level); climb_out(c)
        for _ in range(400):
            assert not c.peek3('LIGHT') and (c.peek3('LEVEL') < level or len([t for t in written(c) if t[0] in words_of(0) + words_of(1)]) == 0); frames(c)
            if waiting(c): break
        assert waiting(c)
    c = game(5); lose(c); assert waiting(c) and not c.peek3('LIGHT'), 'not after a lost life'

def opening(c, begin):
    """Starts a game and films it until the level can start: (frames with the words, frames of lighting up)."""
    begin(c); words = 0; lit = 0
    for f in range(600):
        t = [] if waiting(c) or on_title(c) else written(c); words += [l for l, _ in t] == words_of(place_of(c.peek3('LEVEL') + 1)); lit += waiting(c)
        if waiting(c) and not c.peek3('LIGHT'): return words, lit
        assert c.peek('jackDead') > 127 or not lit or waiting(c), 'started before the lights were on'
        frames(c)
    raise AssertionError('the level never started')
def by_fire(n): return lambda c: (c.joy('F'), frames(c, n), c.joy())
def by_reset(n): return lambda c: press(c, n, reset=True)

def test_a_new_game_says_where_he_is_and_lights_up():
    for level in (1, 5, 21):
        for how in (by_fire(3), by_reset(3)):
            c = boot(); frames(c, 100); c.poke3('START', level - 1); words, lit = opening(c, how); assert 90 < words < 130 and 30 < lit < 70, (level, words, lit)
            assert c.peek3('LEVEL') == level - 1 and tune(c) == [place_of(level)]
            c.poke('hold', 1); c.frame(3); jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0)
            d = difference(seen(c), picture(map_now(c), jack, guards_now(c), place_of(level))); assert not d, f'level {level}: {d}'

def test_the_button_that_starts_the_game_does_not_skip_the_words():
    """It is still down when they come up. Only a new press counts."""
    for how in (by_fire(45), by_reset(45)): c = boot(); frames(c, 100); words, _ = opening(c, how); assert words > 60, words
    c = boot(); frames(c, 100); by_fire(12)(c); until(c, lambda: len(written(c)) == 2); frames(c, 20)
    c.joy('F'); frames(c, 3); c.joy(); m = until(c, lambda: waiting(c)); assert m < 60, m; until(c, lambda: not c.peek3('LIGHT')); frames(c, 20); assert waiting(c) and not c.peek('digTime'), 'and it does nothing else'

def test_a_new_game_after_the_ending_or_in_the_middle_of_one():
    c = game(2); c.poke('hold', 0); frames(c, 50); words, lit = opening(c, by_reset(3)); assert words > 90 and lit and c.peek3('LEVEL') == 1
    c = game(LAST); climb_out(c); until(c, lambda: c.peek('jackDead') == 0); frames(c, 600); words, lit = opening(c, by_fire(8)); assert words > 90 and lit and (c.peek3('LEVEL'), c.peek3('LOOPS')) == (0, 1)

def test_nothing_starts_before_the_lights_are_on():
    c = game(4); climb_out(c); until(c, lambda: waiting(c)); assert c.peek3('LIGHT'); at = c.peek('jackX'), c.peek('jackY'); c.joy('LF')
    while c.peek3('LIGHT'): frames(c); assert waiting(c) and (c.peek('jackX'), c.peek('jackY')) == at
    frames(c, 3); assert not waiting(c), 'and then at once'

def test_fire_skips_the_words_and_does_nothing_else():
    c = game(4); climb_out(c); n = until(c, lambda: waiting(c), 500); c = game(4); climb_out(c)
    until(c, lambda: c.peek3('LEVEL') == 4 and len(written(c)) == 2); frames(c, 40); c.joy('F'); frames(c, 3); c.joy(); m = until(c, lambda: waiting(c), 500); assert m < 60 < n, (m, n)
    until(c, lambda: not c.peek3('LIGHT')); frames(c, 20); assert waiting(c) and not c.peek('digTime'), 'the level still waits'

def test_reset_while_the_lights_come_on():
    c = game(4); climb_out(c); until(c, lambda: waiting(c)); frames(c, 10); assert c.peek3('LIGHT'); c.poke3('START', 0); press(c, reset=True); until(c, lambda: waiting(c) and c.peek3('LEVEL') == 0 and not c.peek3('LIGHT'), 500)
    c.poke('hold', 1); c.frame(3); jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0); assert not c.peek3('LIGHT')
    d = difference(seen(c), picture(map_now(c), jack, guards_now(c), 0)); assert not d, d

def test_pause_and_select_during_a_crossing():
    for when in (lambda c: c.peek3('LIGHT') < 65, lambda c: waiting(c) and c.peek3('LIGHT') < 30):       # going dark, and lighting up
        c = game(4); climb_out(c); until(c, lambda: when(c), 400); c.switches(pause=True); frames(c, 3); at = c.peek3('LIGHT'); picture_ = seen(c)
        frames(c, 50); assert c.peek3('LIGHT') == at and [bytes(r) for r in seen(c)] == [bytes(r) for r in picture_], 'paused'
        c.switches(); until(c, lambda: waiting(c) and not c.peek3('LIGHT'), 500); assert c.peek3('LEVEL') == 4
        c = game(4); climb_out(c); until(c, lambda: when(c), 400); press(c, select=True); until(c, lambda: on_title(c)); frames(c, 100); assert on_title(c) and tune(c) == [0]
        press(c, reset=True); until(c, lambda: waiting(c) and not c.peek3('LIGHT'), 500); assert c.peek3('LEVEL') == 0, 'and a new game starts as always'

def test_the_previews_still_fit():
    """make play LEVEL=, CROSSING= and ENDING= build cartridges of their own, with a little more code in some banks."""
    import subprocess, tempfile
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for flags in (['-DFIRSTLEVEL=5'], ['-DFIRSTLEVEL=4', '-DCROSSING=1'], ['-DENDING=1']):
        with tempfile.TemporaryDirectory() as there:
            rom = os.path.join(there, 'preview.bin')
            done = subprocess.run(['dasm', 'src/backfill.asm', '-Isrc', '-Ibuild', '-f3', *flags, '-o' + rom, '-s' + rom[:-3] + 'sym'], cwd=root, capture_output=True, text=True)
            assert 'Complete. (0)' in done.stdout and os.path.getsize(rom) == 16384, f'{flags}: ' + next((l for l in done.stdout.splitlines() if 'error' in l and 'Mnemonic' not in l), 'no ROM')
            c = Core(rom); c.frame(10); level = {5: 5, 4: 4}.get(int(flags[0][-1]) if 'LEVEL' in flags[0] else 0)
            if level: c.joy('F'); frames(c, 5); c.joy(); until(c, lambda: waiting(c) and not c.peek3('LIGHT'), 600); assert c.peek3('LEVEL') == level - 1, 'the title forgot which level to start on'
            assert c.peek3('START') > 0, 'trying out a level is no best score'
