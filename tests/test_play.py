"""Lets the game run under random joystick input and checks every single frame.
A sprite that skipped even one frame would fail this."""
import random
from screen import *

def test_no_sprite_ever_skips_a_frame():
    part = int(os.environ.get('PART', 0)); c = start((13, 20)[part % 2]); rnd = random.Random(7 + part); moved = set()
    for f in range(1500):
        if f % 20 == 0: c.joy(''.join(k for k in 'UDLR' if rnd.random() < .45))
        c.poke('jackDead', 0)                          # nobody dies in this test
        jack = (c.peek('jackX'), c.peek('jackY'), c.peek('jackArt'), c.peek('jackFlip') != 0)
        guards = guards_now(c); level = map_now(c); moved.update((i, g[:2]) for i, g in enumerate(guards))
        c.frame()
        d = difference(seen(c), picture(level, jack, guards, place_now(c)))
        assert not d, f'frame {f}, Jack {jack} guards {guards}: {d}'
    assert len(moved) > 150, 'the guards hardly moved'
