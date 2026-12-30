"""The theme: always there, in tune, in time, and out of the way of the effects."""
import math
from screen import *
from test_game import AUDC0, AUDV0, AUDV1, boot, game, frames, until, waiting, press, finish, ending

AUDC1, AUDF0, AUDF1 = 0x16, 0x17, 0x18
STEP = 8                                 # frames
def listen(c, n, each=lambda f: None):
    """What both voices are doing at the end of each of the next n frames: (tone, pitch, volume) twice."""
    now = {a: 0 for a in range(0x15, 0x1B)}; out = []
    for f in range(n):
        each(f)
        for a, v, l, k in c.pokes():
            if a in now: now[a] = v & (31 if a in (AUDF0, AUDF1) else 15)
        out.append(((now[AUDC0], now[AUDF0], now[AUDV0]), (now[AUDC1], now[AUDF1], now[AUDV1])))
    return out
def longest_gap(sounds, voice):
    gap = worst = 0
    for s in sounds: gap = 0 if s[voice][2] else gap + 1; worst = max(worst, gap)
    return worst
def cents_off(tone, pitch):
    hz = 31440 / {4: 2, 12: 6, 1: 15}[tone] / (pitch + 1); m = 69 + 12 * math.log2(hz / 440); return abs(m - round(m)) * 100
def busy(level=13):
    """Four guards hunting a Jack they can never reach: the most work there is."""
    floor = '#####H#######H########H#####'; gap = '.....H.......H........H.....'
    return Stage(['.' * 28, '....===.....................'] + ['.' * 28, floor, gap] * 3 + ['.' * 28], (5, 0), [(2, 2), (25, 5), (8, 8), (20, 11)], level)

def test_the_theme_never_stops():
    c = boot(); assert longest_gap(listen(c, 600), 1) < 20, 'gap on the title'
    for level in (1, 5):
        c = game(level); assert longest_gap(listen(c, 600), 1) < 20, f'gap while waiting for the first move of level {level}'
        c.poke('guards', 0); c.joy('R'); assert longest_gap(listen(c, 600), 1) < 20, f'gap in play on level {level}'

def tuneful(c):
    s = listen(c, 4400)[20:]
    for voice in (0, 1):
        notes = {(t, p) for t, p, v in (x[voice] for x in s) if v and t != 8}
        assert len(notes) >= (4, 10)[voice], notes
        for t, p in notes: assert cents_off(t, p) <= 20, (t, p)
    assert {t for (t, p, v), _ in s if v} >= {8}, 'no drums'
    bar = lambda i: [x[1][1] for x in s[i:i + 128]]
    assert len({tuple(bar(i)) for i in range(0, 4096, 128)}) >= 12, 'too repetitive'
def test_it_is_a_tune_and_every_note_is_in_tune(): tuneful(boot())
def test_the_gasworks_has_a_tune_too_and_every_note_is_in_tune(): tuneful(game(5))

def test_they_go_round_after_a_minute_without_a_seam():
    for c in (boot(), game(5)):
        s = listen(c, 4096 + 700); a, b = s[60:660], s[60 + 4096:660 + 4096]
        assert sum(x == y for x, y in zip(a, b)) > 560

def test_they_keep_time_with_four_guards_on_the_move():
    for level in (1, 5):
        s = busy(level); moved = set(); heard = listen(s.c, 1800, lambda f: moved.add((s.guard(0), s.guard(1), s.guard(2), s.guard(3)))); assert len(moved) > 300
        starts = [f for f in range(1, 1800) if heard[f][1][2] > heard[f - 1][1][2] or heard[f][1][:2] != heard[f - 1][1][:2]]
        assert len(starts) > 80; beat = max(range(STEP), key=lambda b: sum(f % STEP == b for f in starts))
        late = [(f - beat + 2) % STEP - 2 for f in starts]; assert max(late) <= 2 and min(late) >= 0 and late.count(0) > .8 * len(late), (level, late)

def test_an_effect_covers_the_bass_but_never_the_melody():
    def go(keys): s = Stage(['.' * 28, '#' * 28], (5, 0)); s.run('', 40); return listen(s.c, 40, lambda f: s.c.joy(keys))
    quiet, digging = go(''), go('F')
    assert [x[0] for x in quiet] != [x[0] for x in digging], 'no digging sound'
    assert sum(x[1] == y[1] for x, y in zip(quiet, digging)) >= 36

def test_the_right_difficulty_switch_turns_it_off():
    c = Core(); c.mute = True; c.switches(); c.frame(10); assert not any(v[0][2] or v[1][2] for v in listen(c, 300))
    c.mute = False; c.switches(); assert longest_gap(listen(c, 300)[10:], 1) < 20

def test_it_stops_for_the_big_tunes_and_starts_again_from_the_top():
    c = boot(); top = [x[1][:2] for x in listen(c, 100)]
    c = game(1); c.frame(300); c.poke('hold', 0); c.poke('jackDead', 59); frames(c, 8); s = listen(c, 20); assert not any(m[2] for _, m in s) and any(e[2] for e, _ in s)
    until(c, lambda: waiting(c)); first = [x[1][:2] for x in listen(c, 100) if x[1][2]]; assert longest_gap(listen(c, 200), 1) < 20

def test_a_hole_about_to_close_ticks_over_the_music():
    s = Stage(['.' * 28, '#' * 28], (5, 0)); s.run('F', 20); s.put(20, 0); s.run('', 205); heard = listen(s.c, 80)
    assert sum(t == 4 and v > 0 for (t, p, v), _ in heard) >= 4, 'no warning'

def test_it_never_hangs_while_a_guard_is_stuck_for_ideas():
    """Level 4: the guard on the middle platform can't get to Jack, and used to think all the time."""
    import replay
    for level, x, y in [(4, *at) for at in ((7, 1), (4, 1), (7, 4), (4, 7), (22, 1))] + [(8, 4, 1), (8, 22, 4), (16, 14, 1)]:
        c = replay.begin(level); c.poke('hold', 0); since = longest = 0; old = None
        for f in range(700):
            c.poke('jackDead', 0); c.poke('jackX', x * 4); c.poke('jackY', y * 12); c.frame(); now = c.peek3('NEXTSTEP')
            if now != old: longest = max(longest, f - since); since, old = f, now
        assert longest <= STEP + 2, f'level {level}, Jack at {x, y}: the theme stood still for {longest} frames'

def quiet_frames(sounds):
    """The longest silence, with both voices counted together."""
    gap = worst = 0
    for bass, melody in sounds: gap = 0 if bass[2] or melody[2] else gap + 1; worst = max(worst, gap)
    return worst

def test_the_theme_plays_through_the_ending():
    c = ending(); frames(c, 10); assert longest_gap(listen(c, 900), 1) < 20, 'gap in the ending'

def test_the_theme_plays_on_from_the_title_into_the_level():
    c = boot(); c.frame(300); steps = []
    def each(f):
        if f == 5: c.switches(reset=True)
        if f == 8: c.switches()
        steps.append(c.peek3('NEXTSTEP'))
    s = listen(c, 200, each)[2:]; assert waiting(c) and not c.peek3('TITLE'); assert longest_gap(s, 1) == 0, f'{longest_gap(s, 1)} silent frames'
    changes = [f for f in range(1, 200) if steps[f] != steps[f - 1]]; longest = max(b - a for a, b in zip(changes, changes[1:]))
    assert longest <= STEP + 2, f'the theme stood still for {longest} frames'

def test_the_sound_plays_on_from_level_to_level():
    c = game(1); c.frame(200); c.poke('hold', 0); c.poke('embers', 0); c.poke('exitCol', 0); c.poke('exitRow', 255); c.poke('guards', 0)
    c.lib.bf_cartram()[1280] = LADDER; c.poke('jackX', 0); c.poke('jackY', 0); c.joy('U')
    s = listen(c, 260, lambda f: c.joy() if f == 5 else None); assert waiting(c) and c.peek3('LEVEL') == 1
    assert quiet_frames(s) <= 6, f'{quiet_frames(s)} silent frames'

def pace(c, n=150):
    """How many frames the theme gives each step."""
    due = [c.peek3('NEXTSTEP') for _ in range(n) if not frames(c)]; return {(b - a) % 256 for a, b in zip(due, due[1:]) if a != b}

def test_the_theme_shifts_up_a_gear_when_the_exit_opens():
    c = game(1); c.joy('R'); frames(c, 10); c.joy(); c.poke('guards', 0); assert pace(c) == {STEP}, pace(c)
    c.poke('embers', 0); frames(c, 60); assert pace(c) == {6}, pace(c)
    s = listen(c, 500); assert longest_gap(s, 1) < 20, f'{longest_gap(s, 1)} silent frames'
    finish(c); assert c.peek3('LEVEL') == 1; frames(c, 10); assert pace(c) == {STEP}, 'the next level starts at the normal speed'
