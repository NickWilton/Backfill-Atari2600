"""Title, starting, lives, score, switches, going from level to level, and sound."""
from screen import *

AUDC0, AUDV0, AUDV1 = 0x15, 0x19, 0x1A
def text(c): return ''.join('0123456789LX '[c.peek3('TEXT', i)] for i in range(12))
def waiting(c): return c.peek('hold') & c.symbols['WAITMOVE'] != 0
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
def boot(): c = Core(); c.frame(10); return c
def game(level=1):
    c = boot(); c.poke3('START', level - 1); press(c, reset=True); until(c, lambda: waiting(c)); return c
def finish(c):
    """Put Jack at the top of the open exit and let him climb out."""
    c.poke('hold', 0); c.poke('embers', 0); c.poke('exitCol', 0); c.poke('exitRow', 255); c.poke('guards', 0)
    c.lib.bf_cartram()[1280] = LADDER; c.poke('jackX', 0); c.poke('jackY', 0); c.joy('U')
    until(c, lambda: c.peek('jackDead') > 127, 5); c.joy(); frames(c); until(c, lambda: waiting(c))
def lose(c):
    c.poke('hold', 0); c.poke('jackDead', 3); until(c, lambda: waiting(c) or on_title(c))
def shown(c):
    """The status bar as drawn on the screen."""
    frames(c, 2)
    top = TOP + 168 - c.lib.bf_startline(); rows = c.screen()[top:top + 13]; out = ''
    first = next(i for i, r in enumerate(rows) if any(r))
    for i in range(12):
        look = [sum((4 >> b) for b in range(3) if rows[first + 2 * r][56 + 4 * i + b]) for r in range(5)]
        out += next(ch for ch, g in build_art.GLYPH.items() if g == look)
    return out

def test_starts_on_the_title_and_fire_or_reset_begins():
    for how in ('fire', 'reset'):
        c = boot(); frames(c, 300); assert on_title(c), 'should wait on the title'
        assert len({bytes(r) for r in c.screen()}) > 15, 'the title is nearly empty'
        if how == 'fire': c.joy('F'); frames(c, 3); c.joy()
        else: press(c, reset=True)
        until(c, lambda: waiting(c)); assert not on_title(c) and text(c) == 'L01 00000 X3' == shown(c), (text(c), shown(c))

def test_select_picks_the_starting_level():
    c = boot(); seen_ = []
    for _ in range(7): seen_.append(text(c)[:3]); press(c, 5, select=True)
    assert seen_ == ['L01', 'L05', 'L09', 'L13', 'L17', 'L21', 'L01'], seen_
    press(c, reset=True); until(c, lambda: waiting(c)); assert text(c)[:3] == 'L05' == shown(c)[:3]

def test_nothing_moves_until_the_first_input():
    c = game(13); at = [c.peek('guardX', i) for i in range(3)] + [c.peek('jackX')]; frames(c, 200)
    assert waiting(c) and [c.peek('guardX', i) for i in range(3)] + [c.peek('jackX')] == at
    c.joy('R'); frames(c, 60); assert not waiting(c) and c.peek('jackX') > at[3] and [c.peek('guardX', i) for i in range(3)] != at[:3]

def test_an_ember_scores_50():
    s = Stage(['.' * 28, '#' * 28], (3, 0)); c = s.c; m = c.lib.bf_cartram(); m[1024 + 512 + 4 * 28 + 5] = EMBER; c.poke('embers', 2); s.run('', 6)
    before = text(c); s.run('R', 40); assert before[4:9] == '00000' and text(c)[4:9] == '00050' == shown(c)[4:9], (before, text(c), shown(c))

def test_a_destroyed_guard_scores_100_and_a_trapped_one_nothing():
    s = Stage(['.' * 28, '#' * 28], (3, 0)); c = s.c; c.poke('guardState', c.symbols['G_TRAPPED']); s.run('', 8); assert text(c)[4:9] == '00000'
    c.poke('guardState', c.symbols['G_GONE']); s.run('', 16); assert text(c)[4:9] == '00100' == shown(c)[4:9], text(c)

def test_score_carries_and_stops_at_99999():
    s = Stage(['.' * 28, '#' * 28], (3, 0)); c = s.c
    for before, after in (('09950', '10050'), ('99950', '99999')):
        for i, d in enumerate(before): c.poke3('TEXT', int(d), 4 + i)
        c.poke('guardState', 0); s.run('', 6); c.poke('guardState', c.symbols['G_GONE']); s.run('', 8); assert text(c)[4:9] == after, text(c)

def test_finishing_a_level_scores_500_and_goes_on():
    c = game(1); finish(c); assert text(c) == 'L02 00500 X3' == shown(c), (text(c), shown(c))

def test_an_extra_life_every_four_levels_up_to_nine():
    c = game(1); lives = []
    for _ in range(8): finish(c); lives.append(text(c)[11])
    assert ''.join(lives) == '33344445', lives
    c.poke3('TEXT', 9, 11)
    for _ in range(4): finish(c)
    assert text(c)[:3] == 'L13' and text(c)[11] == '9'

def test_after_level_24_it_starts_again_with_faster_guards():
    c = game(21); speed = c.peek3('GRUN')
    for _ in range(4): finish(c)
    assert text(c)[:3] == 'L01' and c.peek3('GRUN') > speed

def test_losing_a_life_restarts_the_level():
    c = game(13); c.poke('hold', 0); c.poke('embers', 5); lose(c)
    assert text(c) == 'L13 00000 X2' == shown(c) and map_now(c) == LEVEL and c.peek('embers') == 13

def test_the_last_life_ends_the_game_on_the_title_with_the_score_showing():
    c = game(1); finish(c)
    for _ in range(3): assert not on_title(c); lose(c)
    assert on_title(c); frames(c, 3); assert text(c)[4:] == '00500 X0' and shown(c) == text(c), (text(c), shown(c))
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
    def trapped(c): c.poke('guardState', c.symbols['G_TRAPPED'])
    def destroyed(c): c.poke('guardState', c.symbols['G_GONE'])
    def caught(c): c.poke('jackDead', 59)
    for event in (dig, ember, trapped, destroyed, caught):
        c = Stage(['*' + '.' * 26 + '*', '#' * 28], (5, 0)).c; c.frame(150); assert loud(c, 20) == 0, f'{event.__name__}: not quiet before'
        event(c); assert loud(c, 12) >= 4, f'{event.__name__}: silent'
        if event is not caught: c.joy(); c.frame(60); assert loud(c, 20) == 0, f'{event.__name__}: never ends'

def test_footsteps_and_a_pulse_that_quickens_before_a_hole_closes():
    s = Stage(['.' * 28, '#' * 28], (5, 0)); s.run('', 100); beats = lambda n: loud(s.c, n, AUDV1)
    s.c.joy('R'); assert beats(60) >= 6, 'no footsteps'
    s.c.joy(); s.run('', 5); calm = beats(150); s.put(20, 0); s.run('F', 20); s.run('', 215); quick = beats(75) * 2
    assert 0 < calm < 40 and quick > calm * 1.8, (calm, quick)

def test_level_start_and_level_clear_have_tunes():
    c = game(1); assert loud(c, 60) > 30
    c.poke('hold', 0); c.poke('embers', 0); c.poke('exitCol', 0); c.poke('exitRow', 255); c.poke('guards', 0)
    c.lib.bf_cartram()[1280] = LADDER; c.poke('jackX', 0); c.poke('jackY', 0); c.joy('U'); frames(c, 4); c.joy(); assert loud(c, 60) > 30
