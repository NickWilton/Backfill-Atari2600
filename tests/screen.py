"""Shared helpers for the screen tests."""
import os
from model import *
from core import *
import replay

def place_of(level):
    """0 the boilerworks, 1 the Gasworks: they take turns every four levels."""
    return (level - 1) // 4 % 2
def place_now(c): return place_of(c.peek3('LEVEL') + 1)

LEVEL = build_levels.tiles(build_levels.read(os.path.join(ROOT, 'levels/13.txt')))
TOP = 41          # scanline of the first map line, counted from VSYNC

def start(level=13):
    """A game that has just begun on this level, with everybody free to move."""
    c = replay.begin(level); c.poke('hold', 0); c.frame(3); return c

def redraw(c):
    """Make the game draw every guard again. Needed after a test has moved several of them at once: one
    may rub out his old place after another was drawn there, which can't happen in play."""
    for i in range(4): c.lib.bf_cartram()[1024 + 3 * 256 + (c.symbols['OLDLOOK'] & 255) + i] = 0x7F

def place(c, jack, guards):
    """Freeze movement and put the sprites exactly here."""
    c.poke('hold', 1); jumps = any(abs(c.peek('guardY', i) - g[1]) > 3 for i, g in enumerate(guards))
    c.poke('jackX', jack[0]); c.poke('jackY', jack[1]); c.poke('jackArt', jack[2]); c.poke('jackFlip', 8 if jack[3] else 0)
    for i, (x, y, art) in enumerate(guards):
        c.poke('guardX', x, i); c.poke('guardY', y, i); c.poke('guardArt', art, i)
    if jumps: c.frame(); redraw(c)

def seen(c):
    """The 168 map lines Stella actually drew."""
    top = TOP - c.lib.bf_startline(); return c.screen()[top:top + 168]

STOKER, HOTHEAD, WATCHMAN, HEAVY = range(4)
LAST = build_levels.count()              # the last level: the ending comes after it
def kind_numbers(c, kind):
    """What the game keeps about each kind of guard: speeds in 256ths of a pixel a frame, and where his colours are."""
    run, climb, y = c.peek3('GRUN'), c.peek3('GCLIMB'), c.symbols
    return dict(RUNSP=[run, max(run, min(run + y['HOTTER'], y['HOTRUN'])), run, run - y['SLOWER']][kind], CLIMBSP=climb - [0, y['HOTCLIMB'], 0, y['HEAVYCLIMB']][kind],
                TINTLO=[y[n] & 255 for n in ('GuardCol', 'HotCol', 'WatchCol', 'HeavyCol')][kind])
def kind_of(c, i): return [c.symbols[n] & 255 for n in ('GuardCol', 'HotCol', 'WatchCol', 'HeavyCol')].index(c.peek3('TINTLO', i))

def guards_now(c):
    return [(c.peek('guardX', i), c.peek('guardY', i), c.peek('guardArt', i), c.peek('guardHas', i) > 127, kind_of(c, i))
            for i in range(c.peek('guards')) if c.peek('guardY', i) < 240]

def map_now(c):
    """The map as it should look, from the game's own tiles."""
    t = ''.join('.#=H-*~^..'[v] for v in tiles_now(c)); return [t[r * 28:r * 28 + 28] for r in range(14)]

def difference(got, want):
    for y, (a, b) in enumerate(zip(got, want)):
        if bytes(a) != bytes(b):
            x = next(i for i in range(160) if a[i] != b[i])
            return f'line {y} (row {y // 12} line {y % 12}) pixel {x}: drew ${a[x]:02X}, expected ${b[x]:02X}'

# ---- building situations for the rules tests ---------------------------------
EMPTY, STONE_, BED, LADDER, ROPE, EMBER, FALSE, EXIT, HOLE, PLUG = range(10)      # PLUG: a hole with a guard in it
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
    return c.lib.bf_cartram()[1024 + 256 * (1 + row // 7) + (row % 7) * 28 + col] & 15

def tiles_now(c, mask=15):
    m = c.cartram(); return bytes(v & mask for v in m[1280:1476] + m[1536:1732])

def step_off(level, col, row):
    """Can somebody on this ladder tile step sideways onto something? The loader marks these tiles."""
    at = lambda c, r: '=' if not 0 <= c < 28 or r > 13 else level[r][c]
    return level[row][col] in 'H^' and any(at(c, row) not in '#=' and (at(c, row) in 'H-' or at(c, row + 1) in '#=H') for c in (col - 1, col + 1))

class Stage:
    """A running game with a custom map and Jack on a chosen tile. Short maps are padded with
    empty rows above and a bedrock floor below."""
    def __init__(self, rows, jack, guards=(), level=13):
        rows = [r.ljust(28, '.') for r in rows]
        self.pad = 13 - len(rows)
        self.level = ['.' * 28] * self.pad + rows + ['=' * 28]
        c = self.c = start(level); m = c.lib.bf_cartram()
        for r in range(14):
            for col in range(28): m[1024 + 256 * (1 + r // 7) + (r % 7) * 28 + col] = build_levels.TILES.index(self.level[r][col]) + 16 * step_off(self.level, col, r)
        for p, regs in enumerate(tables(self.level)):
            for q, vals in enumerate(regs):
                for r, v in enumerate(vals): m[_table_at(p, q) + 13 - r] = v
        c.poke('guards', len(guards))
        self.kinds = [STOKER] * 4
        for i, (gc, gr, *kind) in enumerate(guards): self.kinds[i] = kind[0] if kind else STOKER; self.put_guard(i, gc, gr)
        c.poke('embers', self.count(EMBER)); c.poke3('OLDEMB', self.count(EMBER))      # not collected: never there
        ex = [(r, col) for r in range(14) for col in range(28) if self.level[r][col] == '^']
        c.poke('exitRow', max(ex)[0] if ex else 255); c.poke('exitCol', max(ex)[1] if ex else 255)
        self.put(*jack); c.frame(3)            # moving every sprite at once may cost a long frame
        for i in range(168): m[256 + i] = 0    # guards of the level that was loaded before this one
        redraw(c)

    def put(self, col, row):
        self.c.poke('jackX', col * 4); self.c.poke('jackY', (row + self.pad) * 12)

    def put_guard(self, i, col, row, state='G_ARRIVED', time=0xFF):
        c = self.c; r = row + self.pad
        for n, v in dict(guardX=col * 4, guardY=r * 12, guardLo=r, guardHi=r, guardState=c.symbols[state], guardPlan=time, guardHas=0, guardArt=0).items(): c.poke(n, v, i)
        for n, v in dict(kind_numbers(c, self.kinds[i]), STEPACC=0).items(): c.poke3(n, v, i)         # the level that was loaded may have had fewer guards
        self.heat(i, 0); self.home(i, row if self.kinds[i] == WATCHMAN else None)

    def home(self, i, row):
        """The floor a watchman keeps to."""
        self.c.lib.bf_cartram()[1024 + (self.c.symbols['HOME'] & 255) + i] = 255 if row is None else row + self.pad

    def heat(self, i, ticks=None):
        """How long until guard i has to put his ember down, or may take another, in steps of 64 frames."""
        m = self.c.lib.bf_cartram(); at = 1024 + (self.c.symbols['HOT'] & 255) + i
        if ticks is not None: m[at] = ticks
        return m[at]
    def carry(self, i, ticks=8): self.c.poke('guardHas', 0x80, i); self.heat(i, ticks)

    def guard(self, i=0):
        c = self.c; return c.peek('guardX', i) / 4, c.peek('guardY', i) / 12 - self.pad
    def state(self, i=0):
        return next(n for n in ('G_ARRIVED', 'G_READY', 'G_UP', 'G_DOWN', 'G_LEFT', 'G_RIGHT', 'G_FALL', 'G_TRAPPED', 'G_CLIMBOUT', 'G_WANTOUT', 'G_ATTOP', 'G_GONE') if self.c.symbols[n] == self.c.peek('guardState', i))
    def count(self, kind):
        return tiles_now(self.c).count(kind)
    caught = property(lambda s: 0 < s.c.peek('jackDead') < 128)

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
