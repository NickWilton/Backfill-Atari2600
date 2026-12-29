"""Cartridge type, frame length and status bar."""
import random
from screen import *

def test_cartridge_is_plain_e7():
    c = Core()
    assert c.cart == 'CartridgeE7', c.cart
    assert os.path.getsize(os.path.join(ROOT, 'build/backfill.a26')) == 16384

def test_every_frame_is_262_scanlines():
    c = start(); rnd = random.Random(1)
    for f in range(3000):
        if f % 12 == 0: c.joy(''.join(k for k in 'UDLRF' if rnd.random() < .4))
        n = c.frame()
        assert n == 262, f'frame {f} took {n} scanlines'

def test_layout_is_40_blank_184_visible_38_blank():
    c = start(); c.frame(3)
    assert [(v & 2, l) for a, v, l, k in c.pokes() if a == 0x01] == [(0, 40), (2, 224)], 'the 8 black lines under the status bar belong to the game logic'

def test_status_bar():
    c = start(); s = c.screen(); top = 43 + 168 - c.lib.bf_startline()
    want = []
    for r in range(5):
        line = bytearray(160)
        for i, ch in enumerate('LV07 0750 X3'):
            for b in range(3):
                if build_art.GLYPH[ch][r] & (4 >> b): line[56 + 4 * i + b] = 0x0C
        want += [bytes(line)] * 2
    got = [bytes(r) for r in s[top - 1:top + 23]]
    at = [i for i in range(len(got) - 9) if got[i:i + 10] == want]
    assert len(at) == 1, 'status bar text not found where it should be'
    assert all(not any(r) for i, r in enumerate(got) if not at[0] <= i < at[0] + 10), 'stray pixels around the status bar'
