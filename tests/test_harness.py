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

def test_cartridge_memory_used_through_the_wrong_address_is_noticed():
    """Reading has its own addresses ($1900) and so does writing ($1800). Mixing them up spoils data on a real cartridge."""
    c = start(); L = c.lib; c.frame(60); assert L.bf_wrong_port() == 0
    L.bf_peek(0x1900); L.bf_poke(0x18FF, 1); assert L.bf_wrong_port() == 0
    L.bf_peek(0x18FF); L.bf_poke(0x18FF, 1); assert L.bf_wrong_port() == 0      # what an indexed store does
    L.bf_poke(0x19FF, 1); assert L.bf_wrong_port() == 1
    L.bf_peek(0x18FF); assert L.bf_wrong_port() == 2
    L.bf_poke(0x18FE, 1); assert L.bf_wrong_port() == 2
