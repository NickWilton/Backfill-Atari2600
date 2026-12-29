"""Lets the game run under random joystick input and checks every single frame.
A sprite that skipped even one frame would fail this."""
import random
from screen import *

def test_no_sprite_ever_skips_a_frame():
    c = start(); rnd = random.Random(7)
    for f in range(4000):
        if f % 20 == 0: c.joy(''.join(k for k in 'UDLR' if rnd.random() < .45))
        jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0)
        guards = [(c.peek('guardX', i), c.peek('guardY', i), c.peek('guardArt', i)) for i in range(3)]
        c.frame()
        d = difference(seen(c), picture(LEVEL, jack, guards))
        assert not d, f'frame {f}, Jack {jack} guards {guards}: {d}'
