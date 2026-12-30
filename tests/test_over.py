"""When the last life is gone: how far he got, his score, and the best game so far."""
from screen import *
from test_game import boot, game, frames, until, waiting, press, finish, lose, on_title, is_over, text
from test_places import written
import replay

def lines(c): frames(c, 3); return [l for l, _ in written(c)]
def says(level, score, best_level, best):
    return [tuple(build_art.words(t)) for t in ('YOU MADE IT', f'TO LEVEL {level:02d}', f'SCORE {score:05d}', 'HIGH SCORE', f'{best:05d}', f'LEVEL {best_level:02d}')]
def play(c, level, score):
    """A game that ends on this level with this score. Leaves the screen after it on show."""
    c.poke3('START', level - 1); press(c, reset=True); until(c, lambda: waiting(c))
    for i, d in enumerate(f'{score:05d}'): c.poke3('TEXT', int(d), 4 + i)
    c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20)

def test_it_says_how_far_he_got_and_the_best_so_far():
    c = boot(); play(c, 7, 1250); assert lines(c) == says(7, 1250, 7, 1250)
    c.joy('F'); until(c, lambda: on_title(c)); c.joy(); frames(c, 30)
    play(c, 12, 900); assert lines(c) == says(12, 900, 7, 1250), 'a worse game on a later level'
    until(c, lambda: on_title(c), 1200); frames(c, 200)                        # the title shows the best score now, and swaps the two in memory
    for level, score, best in ((3, 0, (7, 1250)), (22, 98760, (22, 98760)), (5, 98750, (22, 98760))):
        play(c, level, score); assert lines(c) == says(level, score, *best), (level, score); until(c, lambda: on_title(c), 1200); frames(c, 130)
    assert c.lib.bf_wrong_port() == 0

def test_a_game_that_was_given_up_can_be_the_best_too():
    for switch in ('select', 'reset'):
        c = game(9); c.poke('hold', 0); c.poke3('TEXT', 4, 5); frames(c, 5); press(c, 5, **{switch: True}); until(c, lambda: on_title(c) or waiting(c)); frames(c, 200)
        play(c, 2, 100); assert lines(c) == says(2, 100, 9, 4000), switch

def test_levels_count_on_after_level_24():
    c = game(24); finish(c); finish(c); assert text(c)[:3] == 'L02'; c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20)
    score = int(text(c)[4:9]); assert lines(c) == says(26, score, 26, score)
    c = game(20); c.poke3('LOOPS', 9); c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20); assert lines(c)[1] == says(99, 0, 99, 0)[1], 'two digits are all there is room for'

def test_its_colours_and_that_nothing_else_is_on_the_screen():
    for level, place in ((1, 0), (5, 1)):
        c = boot(); play(c, level, 500); frames(c, 3); glow = build_art.PLACES[place]['glow'][1]
        assert [v for _, v in written(c)] == [build_art.BACK["HUDCOL"]] * 3 + [glow] * 3
        shown = [y for y, r in enumerate(c.screen()) if any(r)]; assert len(shown) == 60, len(shown)
        assert all(not any(r[:56]) and not any(r[106:]) for r in c.screen())
        old = [bytes(r) for r in c.screen()]
        for _ in range(100): frames(c); assert [bytes(r) for r in c.screen()] == old, 'it should not move'

def test_fire_goes_on_to_the_title_but_not_before_the_tune_is_over():
    c = boot(); c.poke3('START', 3); press(c, reset=True); until(c, lambda: waiting(c)); c.poke3('TEXT', 1, 11); c.joy('F'); c.poke('hold', 0); c.poke('jackDead', 3)
    n = until(c, lambda: on_title(c), 400); assert n > 80, f'holding Fire skipped it after {n} frames'       # he was still digging
    frames(c, 100); assert on_title(c), 'the same press must not start a new game'
    c.joy(); frames(c, 5); c.joy('F'); frames(c, 5); c.joy(); until(c, lambda: waiting(c)); assert text(c) == 'L04 00000 X3'

def test_it_goes_on_by_itself_and_the_switches_work():
    c = boot(); play(c, 1, 0); n = until(c, lambda: on_title(c), 1200); assert 700 < n < 1100, n
    c = boot(); play(c, 6, 0); c.poke3('START', 5); frames(c, 100); c.switches(reset=True); frames(c, 4); c.switches(); until(c, lambda: waiting(c)); assert text(c) == 'L06 00000 X3'
    c = boot(); play(c, 6, 0); frames(c, 100); c.switches(select=True); frames(c, 8); c.switches(); until(c, lambda: on_title(c)); frames(c, 100); assert on_title(c)

def test_a_life_left_means_no_such_screen():
    c = game(3); lose(c, wait=False); assert waiting(c) and not is_over(c)
