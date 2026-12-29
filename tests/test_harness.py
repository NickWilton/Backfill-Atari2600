"""The test harness itself."""
import time
from screen import *

def test_a_held_direction_stays_held():
    """Stella clears every held button once, half a second of real time after it starts."""
    c = start(); c.poke('guards', 0); c.joy('R'); t = time.time(); f = 0
    while time.time() - t < 1.2:
        if c.peek('jackX') >= 100: c.poke('jackX', 4)
        before = c.peek('jackX'); c.frame(10); f += 10
        assert c.peek('jackX') != before, f'the joystick let go after {f} frames'

def test_the_game_really_advances_every_frame():
    c = start(); c.poke('guards', 0)          # nobody to catch Jack and restart the level
    for _ in range(600):
        was = c.peek('frame'); c.frame(); assert c.peek('frame') == (was + 1) & 255
