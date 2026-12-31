"""Cartridge type, frame length and status bar."""
import random
from screen import *

def test_cartridge_is_plain_e7():
    c = Core()
    assert c.cart == 'CartridgeE7', c.cart
    assert os.path.getsize(os.path.join(ROOT, 'build/backfill.bin')) == 16384

def test_every_frame_is_262_scanlines():
    c = start(); rnd = random.Random(1)
    for f in range(3000):
        if f % 12 == 0: c.joy(''.join(k for k in 'UDLRF' if rnd.random() < .4))
        n = c.frame()
        assert n == 262, f'frame {f} took {n} scanlines'

def test_layout_is_38_blank_184_visible_40_blank():
    c = start(); c.frame(3)
    assert [(v & 2, l) for a, v, l, k in c.pokes() if a == 0x01] == [(0, 38), (2, 222)], 'the black lines under the status bar belong to the game logic'

def test_status_bar():
    c = start(); s = c.screen(); top = TOP + 168 - c.lib.bf_startline()
    want = []
    for r in range(5):
        line = bytearray(160)
        for i, ch in enumerate('L13 00000 X3'):
            for b in range(3):
                if build_art.GLYPH[ch][r] & (4 >> b): line[56 + 4 * i + b] = build_art.METAL[r]
        want += [bytes(line)] * 2
    got = [bytes(r) for r in s[top - 1:top + 23]]
    at = [i for i in range(len(got) - 9) if got[i:i + 10] == want]
    assert len(at) == 1, 'status bar text not found where it should be'
    assert all(not any(r) for i, r in enumerate(got) if not at[0] <= i < at[0] + 10), 'stray pixels around the status bar'

def test_the_status_bar_shines_like_metal_wherever_it_is():
    from test_game import boot, frames, climb_out, until; from test_places import written
    assert build_art.METAL == [0x0E, 0x0C, 0x0A, 0x08, 0x06]
    def metal(c, what):
        rows = c.screen(); last = max(y for y, r in enumerate(rows) if any(r)); got = [set(rows[y]) - {0} for y in range(last - 9, last + 1)]
        assert got == [{v} for v in build_art.METAL for _ in '12'], f'{what}: {got}'; return last
    c = start(4); at = metal(c, 'in play'); climb_out(c); until(c, lambda: len(written(c)) == 2, 300); frames(c); assert metal(c, 'on the way') == at, 'it moves'
    c = boot(); frames(c, 30); assert metal(c, 'on the title') == at

def test_no_two_letters_look_the_same():
    looks = [tuple(g) for g in build_art.LETTERS.values()]; assert len(set(looks)) == len(looks) - 1, 'only the letter O and the number 0 do'
    assert all(build_art.LETTERS[ch] == g for ch, g in build_art.GLYPH.items()), 'one lettering everywhere'

def test_no_letter_in_a_score_looks_like_a_digit():
    """S1234 is a much better score than 51234. H and 4 are the closest, with one stroke that only the H has."""
    apart = lambda a, b: sum(bin(x ^ y).count('1') for x, y in zip(build_art.GLYPH[a], build_art.GLYPH[b])); score = build_art.STATUS[:23]
    assert not set(score) & set('BDGIO') and all(apart(a, b) >= (3 if a + b != '4H' else 2) for a in score[:10] for b in score[10:])
    assert all(apart(a, b) >= 2 for i, a in enumerate(score) for b in score[:i])

def test_loader_marks_where_guards_can_step_off_a_ladder():
    c = start(); raw = tiles_now(c, 255)
    for r in range(14):
        for col in range(28): assert (raw[r * 28 + col] & 16 > 0) == step_off(LEVEL, col, r), (col, r, hex(raw[r * 28 + col]))
    assert map_now(c) == LEVEL

def test_guards_who_look_the_same_are_not_drawn_again():
    """That time is what the guards think with."""
    s = Stage(['.' * 28, '#' * 28] * 5, (14, 8), [(3, 0), (9, 2), (15, 4), (21, 6)]); c = s.c; L = c.lib
    paint = c.symbols['Paint'] & 0x1FFF
    for _ in range(6): c.poke('jackDead', 50); c.frame()          # nobody moves while Jack is caught
    c.poke('jackDead', 50)
    for _ in range(20000):
        L.bf_step()
        if L.bf_pc() & 0x1FFF == paint: break
    began = L.bf_cycle()
    for _ in range(2000):
        L.bf_step(); at = L.bf_pc() & 0x1FFF
        if at >= (c.symbols['main'] & 0x1FFF): break
    assert L.bf_cycle() - began < 1000, f'drawing took {L.bf_cycle() - began} cycles'
