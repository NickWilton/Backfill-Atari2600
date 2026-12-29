"""Shared helpers for the screen tests."""
import os
from model import *
from core import *

LEVEL = build_levels.tiles(build_levels.read(os.path.join(ROOT, 'levels/test.txt')))
TOP = 43          # scanline of the first map line, counted from VSYNC

def start():
    c = Core(); c.frame(40); return c

def place(c, jack, guards):
    """Freeze movement and put the sprites exactly here."""
    c.poke('hold', 1)
    c.poke('jackX', jack[0]); c.poke('jackY', jack[1]); c.poke('jackArt', jack[2]); c.poke('jackFlip', 8 if jack[3] else 0)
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

# ---- building situations for the rules tests ---------------------------------
EMPTY, STONE_, BED, LADDER, ROPE, EMBER, FALSE, EXIT, HOLE = range(9)
PATTERN = [0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 3]              # background pattern used by lines 0-10

def _slot(col):
    if col < 6: return 0, 0x20 >> col
    if col < 14: return 1, 1 << (col - 6)
    if col < 22: return 2, 0x80 >> (col - 14)
    return 3, 1 << (col - 22)

def tables(level):
    """The background bytes a level should produce: [pattern][register][row]"""
    t = [[[0] * 14 for _ in range(4)] for _ in range(7)]
    for r, line in enumerate(level):
        for c, ch in enumerate(line):
            reg, bit = _slot(c)
            for l in range(11):
                if l in LIT[ch]: t[PATTERN[l]][reg][r] |= bit
    return t

def _table_at(p, reg):
    n = p * 4 + reg
    return (n // 6) * 256 + 172 + 14 * (n % 6) if n < 24 else 1024 + 14 * (n - 24)

def read_tables(c):
    m = c.cartram()
    return [[[m[_table_at(p, q) + 13 - r] for r in range(14)] for q in range(4)] for p in range(7)]

def tile(c, col, row):
    return c.cartram()[1024 + 256 * (1 + row // 7) + (row % 7) * 28 + col]

class Stage:
    """A running game with a custom map and Jack on a chosen tile. Short maps are padded with
    empty rows above and a bedrock floor below."""
    def __init__(self, rows, jack, guards=()):
        rows = [r.ljust(28, '.') for r in rows]
        self.pad = 13 - len(rows)
        self.level = ['.' * 28] * self.pad + rows + ['=' * 28]
        c = self.c = start(); m = c.lib.bf_cartram()
        for r in range(14):
            for col in range(28): m[1024 + 256 * (1 + r // 7) + (r % 7) * 28 + col] = build_levels.TILES.index(self.level[r][col])
        for p, regs in enumerate(tables(self.level)):
            for q, vals in enumerate(regs):
                for r, v in enumerate(vals): m[_table_at(p, q) + 13 - r] = v
        c.poke('guards', len(guards))
        for i, (gc, gr) in enumerate(guards):
            c.poke('guardX', gc * 4, i); c.poke('guardY', (gr + self.pad) * 12, i)
        self.put(*jack); self.run('', 3)

    def put(self, col, row):
        self.c.poke('jackX', col * 4); self.c.poke('jackY', (row + self.pad) * 12)

    def run(self, keys, frames):
        self.c.joy(keys)
        for _ in range(frames): assert self.c.frame() == 262, 'the frame ran long'
        return self.at

    def until(self, keys, done, limit=600):
        """Hold keys until done() is true; returns the number of frames."""
        for f in range(limit):
            if done(): return f
            self.run(keys, 1)
        raise AssertionError(f'nothing happened in {limit} frames; Jack is at {self.at}')

    @property
    def at(self):
        """Jack's tile, with fractions while he is between tiles."""
        c = self.c; return c.peek('jackX') / 4, c.peek('jackY') / 12 - self.pad
    art = property(lambda s: s.c.peek('jackArt') // 11)
    def tile(self, col, row): return tile(self.c, col, row + self.pad)
RUN0, RUN1, RUN2, CLIMB, HANG, DIGGING = range(6)
