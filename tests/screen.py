"""Shared helpers for the screen tests."""
import os
from model import *
from core import *

LEVEL = build_levels.read(os.path.join(ROOT, 'levels/test.txt'))
TOP = 43          # scanline of the first map line, counted from VSYNC

def start():
    c = Core(); c.frame(40); return c

def place(c, jack, guards):
    """Freeze movement and put the sprites exactly here."""
    c.poke('hold', 1)
    c.poke('jackX', jack[0]); c.poke('jackY', jack[1]); c.poke('jackArt', jack[2]); c.poke('jackDir', 8 if jack[3] else 0)
    for i, (x, y, art) in enumerate(guards):
        c.poke('guardX', x, i); c.poke('guardY', y, i); c.poke('guardArt', art, i)

def seen(c):
    """The 168 map lines Stella actually drew."""
    top = TOP - c.lib.bf_startline(); return c.screen()[top:top + 168]

def difference(got, want):
    for y, (a, b) in enumerate(zip(got, want)):
        if bytes(a) != bytes(b):
            x = next(i for i in range(160) if a[i] != b[i])
            return f'line {y} (row {y // 12} line {y % 12}) pixel {x}: drew ${a[x]:02X}, expected ${b[x]:02X}'
