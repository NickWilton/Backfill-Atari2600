"""At power-on: who made it, before the title. And that it doesn't matter what is in memory then."""
import random
from screen import *
from test_game import frames, until, waiting, press, on_title, text, lose
from test_places import written, strata
import replay

def switched_on(fill=None):
    """The console, just switched on. fill: what each byte of memory holds, instead of anything at all."""
    c = Core()
    if fill:
        for m, n in ((c.lib.bf_ram(), 128), (c.lib.bf_cartram(), 2048)):
            for i in range(n): m[i] = fill(i)
    return c
def credits_on(c):
    n = next((f for f in range(20) if c.frame() and len(written(c)) == len(build_art.CREDITS)), None); assert n is not None, 'no credits'; return n

def test_the_credits_come_before_the_title():
    c = switched_on(); credits_on(c); lines = written(c)
    assert [l for l, _ in lines] == [tuple(build_art.words(t)) for t, *_ in build_art.CREDITS]
    assert ' '.join(t for t, *_ in build_art.CREDITS) == 'COPYRIGHT 2026 NICK WILTON MIT LICENSE INSPIRED BY LODE RUNNER PROGRAMMED BY CLAUDE'
    assert [v for _, v in lines] == [v for _, v, _ in build_art.CREDITS] and strata([v for _, v in lines])
    c.frame(2); old = [bytes(r) for r in c.screen()]; shown = [y for y, r in enumerate(old) if any(r)]; assert len(shown) == 10 * len(lines), 'something else is on the screen'
    above, below = shown[0], len(old) - 1 - shown[-1]; assert abs(above - below) < 20, f'not in the middle: {above} lines above, {below} below'
    n = 0
    while not on_title(c): assert [bytes(r) for r in c.screen()] == old or n > 200, 'they should not move'; frames(c); n += 1; assert n < 600
    assert 280 < n < 480, f'on show for {n} frames'; frames(c, 2); assert text(c) == 'L01 00000 X3'; frames(c, 200); assert on_title(c); assert c.lib.bf_wrong_port() == 0

def test_fire_and_select_go_on_to_the_title_and_do_nothing_else():
    for button in ('fire', 'select'):
        c = switched_on(); credits_on(c); frames(c, 30)
        if button == 'fire': c.joy('F')
        else: c.switches(**{button: True})
        n = until(c, lambda: on_title(c), 30); frames(c, 60); assert on_title(c) and text(c)[:3] == 'L01', f'{button} did something on the title too'
        c.joy(); c.switches(); frames(c, 60); assert on_title(c) and text(c)[:3] == 'L01', button
        c.joy('F'); frames(c, 5); c.joy(); until(c, lambda: waiting(c), 600); assert text(c) == 'L01 00000 X3', button

def test_reset_begins_a_game_at_once_as_everywhere():
    c = switched_on(); credits_on(c); frames(c, 30); press(c, reset=True); until(c, lambda: waiting(c), 400); assert text(c) == 'L01 00000 X3'

def test_a_button_held_since_before_power_on_does_not_skip_them():
    c = switched_on(); c.joy('F'); credits_on(c); frames(c, 60); assert len(written(c)) == len(build_art.CREDITS)

def test_after_a_game_there_are_no_credits():
    c = replay.begin(1); c.poke3('TEXT', 1, 11); lose(c, wait=False); seen_ = set()
    for _ in range(1200):
        if on_title(c): break
        seen_.add(len(written(c))); frames(c)
    assert on_title(c) and len(build_art.CREDITS) not in seen_, seen_

def test_it_does_not_matter_what_is_in_memory_at_power_on():
    """A real console's memory holds anything. The same buttons have to give the same pictures and the same sound, whatever that is:
    credits, title, a level with four guards, a lost game, how far he got, and the title again."""
    level = next(n for n in range(build_levels.count(), 0, -1) if len(build_levels.spots(build_levels.read(build_levels.path(n)), 'GRWB')) == 4)
    def film(fill):
        c = switched_on(fill); out = []
        def go(n, joy='', reset=False):
            c.joy(joy); c.switches(reset=reset)
            for _ in range(n): out.append((c.lib.bf_frame(), hash(b''.join(c.screen())), tuple(c.peek3(n) for n in ('SNDPOS', 'STEPNO', 'LEVEL')) if len(out) > 3 else ()))
        go(90); go(4, 'F'); go(200); c.poke3('START', level - 1); go(3, reset=True); go(400)
        for joy, n in (('L', 40), ('U', 60), ('R', 90), ('RF', 20), ('D', 60), ('', 900)): go(n, joy)
        c.poke3('TEXT', 1, 11); c.poke('jackDead', 3); go(500); go(4, 'F'); go(300); return out
    r = random.Random(1); noise = [r.randrange(256) for _ in range(2048)]; first = film(lambda i: 0)
    for name, fill in (('ones', lambda i: 255), ('stripes', lambda i: 0xAA if i & 1 else 0x55), ('noise', lambda i: noise[i])):
        other = film(fill); at = next((f for f, (a, b) in enumerate(zip(first, other)) if a != b), None); assert at is None, f'memory full of {name}: frame {at} is different: {first[at]} {other[at]}'
