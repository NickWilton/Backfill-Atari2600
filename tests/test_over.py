"""When the last life is gone: how far he got, his score, and the best game so far."""
from screen import *
from test_game import boot, game, frames, until, waiting, press, finish, lose, on_title, is_over, text, shown, ending, points, set_score, ROUNDS
from test_places import written, strata
import replay

def lines(c): frames(c, 3); return [l for l, _ in written(c)]
def at(level): return level if isinstance(level, str) else f'L{level:02d}'          # a number: in the first round
def says(level, score, best_level, best):
    return [tuple(build_art.words(t)) for t in ('YOU MADE IT', f'TO LEVEL {at(level)}', f'SCORE {points(score)}', 'HIGH SCORE', points(best), f'LEVEL {at(best_level)}')]
def play(c, level, score, first=1):
    """A game from level `first` that ends on this level with this score. Leaves the screen after it on show."""
    c.poke3('START', level - 1); press(c, reset=True); until(c, lambda: waiting(c)); c.poke3('START', first - 1)
    set_score(c, score); c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20)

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
        c = game(9); c.poke3('START', 0); c.poke('hold', 0); c.poke3('TEXT', 4, 5); frames(c, 5); press(c, 5, **{switch: True}); until(c, lambda: on_title(c) or waiting(c)); frames(c, 200)
        play(c, 2, 100); assert lines(c) == says(2, 100, 9, 4000), switch

def test_it_says_which_round_he_got_to():
    c = game(LAST); c.poke3('START', 0); finish(c); finish(c); assert text(c)[:3] == 'M02'; c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20)
    score = int(text(c)[4:9]); assert lines(c) == says('M02', score, 'M02', score)

def in_round(c, loops, level, score):
    """As play, but in a later round"""
    c.poke3('START', level - 2); press(c, reset=True); until(c, lambda: waiting(c)); c.poke3('LOOPS', loops); finish(c); c.poke3('START', 0)
    set_score(c, score); c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20)
def test_with_the_same_score_the_better_level_is_the_best():
    """The score ends at T9999. Then it is the round that counts, and after that the level."""
    c = boot(); best = None
    for loops, level, better in ((4, 7, True), (4, 6, False), (4, 7, False), (4, 8, True), (4, 21, True), (3, 22, False), (5, 2, True), (0, 22, False), (7, 13, True), (6, 20, False)):
        in_round(c, loops, level, 229999); name = f'{ROUNDS[loops]}{level:02d}'; best = name if better else best
        said_ = lines(c); assert said_[4:] == says(1, 0, best, 229999)[4:], (name, best); until(c, lambda: on_title(c), 1200); frames(c, 30)
    in_round(c, 7, 20, 229974); assert lines(c)[4:] == says(1, 0, best, 229999)[4:], 'the score comes first'

def test_scores_with_a_letter_are_shown_and_compared_too():
    c = boot(); best = 0
    for score in (99975, 100000, 99999, 110025, 109999, 159975, 160000, 229999, 229974):
        play(c, 3, score); best = max(best, score); assert lines(c) == says(3, score, 3, best), (score, best); to_title(c); assert said(c) == {f'L03 {points(score)} X0', f'L03 {points(best)} HI'}

def test_a_new_game_begins_without_points_whatever_the_best_score_is():
    """The text screens use the memory of guards that the level doesn't have. What is left there must not look like a guard who has just been destroyed."""
    for best in ('44440', '43210', '04040'):
        c = boot(); play(c, 4, int(best)); until(c, lambda: on_title(c), 1200); frames(c, 30)
        for how in ('F', 'reset'):
            if how == 'F': c.joy('F'); frames(c, 5); c.joy()
            else: press(c, reset=True)
            until(c, lambda: waiting(c)); frames(c, 10); assert text(c) == 'L01 00000 X3', (best, how, text(c)); c.poke('hold', 0); frames(c, 5)

def test_its_colours_and_that_nothing_else_is_on_the_screen():
    for level in (1, 5):                    # the boilerworks and the Gasworks
        c = boot(); play(c, level, 500); frames(c, 3); assert len(written(c)) == 6 and strata([v for _, v in written(c)]), 'the colours of the logo'
        shown = [y for y, r in enumerate(c.screen()) if any(r)]; assert len(shown) == 60, len(shown)
        assert all(not any(r[:56]) and not any(r[106:]) for r in c.screen())
        old = [bytes(r) for r in c.screen()]
        for _ in range(100): frames(c); assert [bytes(r) for r in c.screen()] == old, 'it should not move'

def test_fire_goes_on_to_the_title_but_not_before_the_tune_is_over():
    c = boot(); c.poke3('START', 3); press(c, reset=True); until(c, lambda: waiting(c)); c.poke3('TEXT', 1, 11); c.joy('F'); c.poke('hold', 0); c.poke('jackDead', 3)
    n = until(c, lambda: on_title(c), 400); assert n > 80, f'holding Fire skipped it after {n} frames'       # he was still digging
    frames(c, 100); assert on_title(c), 'the same press must not start a new game'
    c.joy(); frames(c, 5); c.joy('F'); frames(c, 5); c.joy(); until(c, lambda: waiting(c)); assert text(c) == 'L01 00000 X3'

def test_it_goes_on_by_itself_and_the_switches_work():
    c = boot(); play(c, 1, 0); n = until(c, lambda: on_title(c), 1200); assert 700 < n < 1100, n
    c = boot(); play(c, 6, 0); c.poke3('START', 5); frames(c, 100); c.switches(reset=True); frames(c, 4); c.switches(); until(c, lambda: waiting(c)); assert text(c) == 'L06 00000 X3'
    c = boot(); play(c, 6, 0); frames(c, 100); c.switches(select=True); frames(c, 8); c.switches(); until(c, lambda: on_title(c)); frames(c, 100); assert on_title(c)

def test_a_life_left_means_no_such_screen():
    c = game(3); lose(c, wait=False); assert waiting(c) and not is_over(c)

def bars(c, n=300):
    """What the title's status bar says, one after the other, as drawn on the screen, and for how many frames."""
    out = []
    for _ in range(n // 2):
        s = shown(c)
        if not out or out[-1][0] != s: out.append([s, 0])
        out[-1][1] += 2
    return out

def to_title(c): until(c, lambda: on_title(c), 1200); frames(c, 20)
def said(c): return {s for s, n in bars(c) if n > 60}

def test_the_title_shows_the_last_game_and_the_best():
    c = boot(); frames(c, 20); assert said(c) == {'L01 00000 X3', 'L01 00000 HI'}
    play(c, 7, 1250); to_title(c); assert said(c) == {'L07 01250 X0', 'L07 01250 HI'}
    play(c, 12, 900); to_title(c); assert said(c) == {'L12 00900 X0', 'L07 01250 HI'}

def test_both_have_the_letter_of_their_round():
    c = boot(); in_round(c, 1, 5, 4000); to_title(c); assert said(c) == {'M05 04000 X0', 'M05 04000 HI'}, said(c)
    in_round(c, 3, 2, 900); to_title(c); assert said(c) == {'P02 00900 X0', 'M05 04000 HI'}, said(c)
    press(c, 2, select=True); frames(c, 5); assert text(c).strip() == 'L05' == shown(c).strip(), 'a new game is always the first round'
    for wait in (20, 170):
        c = boot(); in_round(c, 2, 5, 4000); to_title(c); frames(c, wait); press(c, reset=True); until(c, lambda: waiting(c)); assert text(c) == 'L01 00000 X3' == shown(c), text(c)

def test_select_leaves_only_the_level_it_chooses():
    """The score goes at once, whichever is on show, and doesn't come back."""
    c = boot(); play(c, 7, 1250); to_title(c); level = 1
    for wait in (1, 40, 100, 126, 127, 128, 129, 170, 250, 60):
        frames(c, wait); press(c, 2, select=True); level = level + 4 if level + 4 <= LAST else 1; assert text(c) == f'L{level:02d}         ' == shown(c).ljust(12), (wait, text(c), shown(c))
    one = f'L{level:02d}'; assert level > 1; assert {s.strip() for s in said(c)} == {one}, said(c); frames(c, 600); assert text(c).strip() == one
    c.joy('F'); frames(c, 5); c.joy(); until(c, lambda: waiting(c)); assert text(c) == f'{one} 00000 X3' == shown(c)

def test_without_select_a_game_starts_on_level_1():
    """The title doesn't show another level any more, so it has to be this one: also after a game that began further on."""
    for start in ({'reset': True}, 'F'):
        for wait in (20, 170):
            c = boot(); play(c, 7, 1250, first=5); to_title(c); frames(c, wait)
            if start == 'F': c.joy('F'); frames(c, 5); c.joy()
            else: press(c, **start)
            until(c, lambda: waiting(c)); assert text(c) == 'L01 00000 X3', (start, wait)

def test_reset_starts_again_where_the_game_began():
    c = boot(); press(c, select=True); press(c, select=True); press(c, reset=True); until(c, lambda: waiting(c)); assert text(c)[:3] == 'L09'
    finish(c); assert text(c)[:3] == 'L10'; c.poke('hold', 0); frames(c, 5); press(c, reset=True); until(c, lambda: waiting(c)); assert text(c) == 'L09 00000 X3'

def test_only_games_from_level_1_can_be_the_best():
    c = boot(); play(c, 7, 1250); to_title(c)
    for turn in ('X0', 'HI'):                                              # the last score, which is better, may be on show when the next game starts
        play(c, 9, 98760, first=5); assert lines(c) == says(9, 98760, 7, 1250); to_title(c); assert said(c) == {'L09 98760 X0', 'L07 01250 HI'}
        until(c, lambda: text(c).endswith(turn), 300); play(c, 2, 100); assert lines(c) == says(2, 100, 7, 1250), turn; to_title(c)
    for switch in ('select', 'reset'):
        c = boot(); press(c, select=True); press(c, reset=True); until(c, lambda: waiting(c)); c.poke('hold', 0); c.poke3('TEXT', 4, 5); frames(c, 5)
        press(c, 5, **{switch: True}); until(c, lambda: on_title(c) or waiting(c)); play(c, 2, 100); assert lines(c) == says(2, 100, 2, 100), switch

def test_level_1_can_be_chosen_with_select_too():
    c = boot()
    for _ in range(1, LAST + 1, 4): press(c, select=True)
    assert text(c).strip() == 'L01' == shown(c).strip(); press(c, reset=True); until(c, lambda: waiting(c)); assert text(c) == 'L01 00000 X3'
    c.poke3('TEXT', 4, 5); c.poke3('TEXT', 1, 11); lose(c, wait=False); until(c, lambda: len(written(c)) == 6, 20); assert lines(c) == says(1, 4000, 1, 4000)

def test_a_new_game_from_either_side_of_the_title_keeps_the_best():
    for side in ('HI', 'X0'):
        c = boot(); play(c, 7, 1250); until(c, lambda: on_title(c), 1200); until(c, lambda: text(c).endswith(side)); play(c, 3, 10); assert lines(c) == says(3, 10, 7, 1250), side

def test_giving_up_in_the_ending_counts_as_the_last_level():
    """Not as the next round: the levels only start again, and count on, when Fire is pressed."""
    for switch in ('select', 'reset'):
        c = ending(); c.poke3('START', 0); frames(c, 700); press(c, **{switch: True}); until(c, lambda: on_title(c) or waiting(c), 1200)
        if not on_title(c): play(c, 3, 10); assert lines(c) == says(3, 10, LAST, 250), lines(c)
        else: until(c, lambda: text(c).endswith('HI'), 300); assert text(c) == f'L{LAST} 00250 HI', text(c)
