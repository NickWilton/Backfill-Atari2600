"""The best score on a SaveKey in the right controller port: 24LC256 memory, 32 KB."""
import random
from screen import *
from test_game import boot, game, frames, until, waiting, press, on_title, text, points
from test_places import written
from test_over import lines, says, play, in_round

EMPTY_KEY = b'\xFF' * 32768
def on_key(key=EMPTY_KEY):
    c = Core(key=key); c.to_title(); return c
def place_on(c): return c.symbols['KEYADDR']
def best(c):
    """(score, level) of the best game"""
    d = [c.cartram()[1024 + (c.symbols['BEST'] & 255) + i] for i in range(8)]; assert max(d[:2] + d[4:]) < 10, d
    level = d[0] * 10 + d[1]; letter = build_art.STATUS[d[2]]; return d[3] * 10000 + int(''.join(map(str, d[4:]))), level if letter == 'L' else f'{letter}{level:02d}'
NONE = (0, 1)
def to_title(c): until(c, lambda: on_title(c), 1200); frames(c, 30)
def saved(level=9, score=4321):
    """A key after a game that ended there."""
    c = on_key(); play(c, level, score); to_title(c); return c.key()

def test_stella_sees_that_the_game_can_use_one(): c = Core(); assert c.lib.bf_detected()

def test_the_score_goes_to_our_own_page():
    """Page $07D, asked for in the registry of the community (pull request 64). $3000-$3FFF is for trying things out: anybody may write there."""
    assert place_on(Core()) == 0x7D * 64
    key = saved(); assert {i // 64 for i in range(32768) if key[i] != 0xFF} == {0x7D}

def test_the_best_score_is_there_again_after_power_off():
    key = saved(9, 4321); c = on_key(key); assert best(c) == (4321, 9)
    play(c, 3, 50); assert lines(c) == says(3, 50, 9, 4321)
    to_title(c); assert c.key() == key, 'a worse game changed the key'

def test_the_round_is_saved_too():
    c = on_key(); in_round(c, 3, 9, 54320); to_title(c); c = on_key(c.key()); assert best(c) == (54320, 'P09')
    play(c, 3, 50); assert lines(c) == says(3, 50, 'P09', 54320)

def test_scores_with_a_letter_are_saved_too():
    c = on_key(); best_ = 0
    for score in (99975, 100000, 99950, 123475, 220025, 229999):
        play(c, 12, score); to_title(c); best_ = max(best_, score); c = on_key(c.key()); assert best(c) == (best_, 12), score
        seen_ = set()
        for _ in range(300): frames(c); seen_.add(text(c))
        assert seen_ == {'L01 00000 X3', f'L12 {points(best_)} HI'}, seen_

def test_the_title_shows_it_at_power_on():
    c = on_key(saved(9, 4321)); seen_ = set()
    for _ in range(300): frames(c); seen_.add(text(c))
    assert seen_ == {'L01 00000 X3', 'L09 04321 HI'}, seen_

def test_a_better_score_replaces_it():
    c = on_key(saved(9, 4321)); play(c, 12, 98760); to_title(c)
    c = on_key(c.key()); assert best(c) == (98760, 12)

def test_a_game_from_a_later_level_is_not_saved():
    key = saved(9, 4321); c = on_key(key); play(c, 12, 98760, first=5); to_title(c); frames(c, 300); assert c.key() == key and best(c) == (4321, 9)

def test_a_game_that_was_given_up_counts_too():
    for switch in ('select', 'reset'):
        c = on_key(); c.poke3('START', 8); press(c, reset=True); until(c, lambda: waiting(c)); c.poke3('START', 0); c.poke('hold', 0); c.poke3('TEXT', 4, 5); frames(c, 5)
        press(c, 5, **{switch: True}); until(c, lambda: on_title(c) or waiting(c)); assert best(on_key(c.key())) == (4000, 9), switch

def test_only_its_own_nine_bytes_change_and_only_once():
    old = bytes(random.Random(1).randrange(256) for _ in range(32768)); c = on_key(old); at = place_on(c)
    frames(c, 300); assert c.key() == old, 'nothing to save at power-on'
    play(c, 9, 4321); new = c.key(); assert new[at:at + 8] == bytes([0, 9, build_art.STATUS.index('L'), 0, 4, 3, 2, 1])
    assert new[:at] == old[:at] and new[at + 9:] == old[at + 9:], 'it wrote somewhere else'
    assert at % 64 <= 55, 'a write must not cross into another page of 64 bytes'
    c.lib.bf_eeprom()[at] = 77; to_title(c); frames(c, 200); assert c.key()[at] == 77, 'it saved the same score again'

def test_nonsense_on_the_key_is_no_score():
    """A new key, one that somebody else has used, and what a 2600+ may answer."""
    r = random.Random(2); at = place_on(boot()); good = saved()
    for junk in [b'\0' * 32768, EMPTY_KEY] + [bytes(r.randrange(256) for _ in range(32768)) for _ in range(20)] + [bytes([v]) * 32768 for v in range(1, 255, 9)]:
        assert best(on_key(junk)) == NONE, junk[at:at + 9].hex()
    for i in range(9):                                                     # one digit or one bit wrong
        for bit in (1, 8, 128):
            bad = bytearray(good); bad[at + i] ^= bit; assert best(on_key(bad)) == NONE, (i, bit)

def test_scores_from_before_do_not_count():
    """Until 2026-12-31 there were other points for everything, and the characters had other numbers."""
    for seed in (0x5A, 0xA5):
        key = bytearray(saved(9, 4321)); at = place_on(boot()); key[at + 8] = (seed + sum(key[at:at + 8])) & 255; assert best(on_key(key)) == NONE

def test_only_the_first_digit_can_be_a_letter():
    at = place_on(boot()); good = saved(9, 4321)
    for i, code, fine in ((3, 22, True), (3, 23, False), (3, 200, False), (4, 10, False), (5, 10, False), (7, 10, False), (7, 9, True)):
        key = bytearray(good); key[at + 8] = (key[at + 8] + code - key[at + i]) & 255; key[at + i] = code; assert (best(on_key(key)) != NONE) == fine, (i, code)

def test_without_a_key_nothing_is_different():
    c = boot(); play(c, 9, 4321); assert lines(c) == says(9, 4321, 9, 4321); to_title(c); assert best(c) == (4321, 9)

def test_a_joystick_in_the_right_port_does_no_harm():
    """Held to the left it pulls the data line low, which looks like a key that says yes to everything."""
    for keys in ('L', 'R', 'LR', 'UDLR'):
        c = Core(); c.lib.bf_right(*(int(k in keys) for k in 'UDLR')); c.frame(10); assert best(c) == NONE, keys
        play(c, 9, 4321); assert lines(c) == says(9, 4321, 9, 4321), keys; to_title(c)

def test_the_port_is_left_alone_afterwards():
    """All lines inputs again, or Jack's joystick or an AtariVox would suffer; and the frames keep their length (play and frames check that)."""
    c = on_key(); assert c.lib.bf_peek(0x281) == 0; play(c, 9, 4321); assert c.lib.bf_peek(0x281) == 0
    to_title(c); c.poke3('START', 0); press(c, reset=True); until(c, lambda: waiting(c)); x = c.peek('jackX'); c.joy('R'); frames(c, 30); assert c.peek('jackX') > x
    assert c.lib.bf_wrong_port() == 0

def test_saving_leaves_the_variables_alone():
    """It happens deeper in the program than anything else between levels. The stack may only grow into `spare`, which is set again before every use."""
    c = on_key(); c.poke3('START', 8); press(c, reset=True); until(c, lambda: waiting(c)); c.poke3('START', 0); c.poke3('TEXT', 4, 5); c.poke3('TEXT', 1, 11); c.poke('hold', 0); c.poke('jackDead', 3)
    save = c.symbols['KeySend'] & 0x1FFF; done = c.symbols['KeyDone'] & 0x1FFF; low = 255; began = False
    for _ in range(60000):
        c.lib.bf_step(); pc = c.lib.bf_pc() & 0x1FFF; began |= pc == save; low = min(low, c.lib.bf_sp())
        if began and pc == done: break
    assert began and pc == done and low + 1 >= c.symbols['spare'], hex(low)
