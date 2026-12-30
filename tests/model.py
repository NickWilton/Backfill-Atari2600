"""What the screen should show, worked out from the design rather than from the 6502 code."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools/harness')]
import build_levels, build_art

BRICK = {5: 1, 6: 2, 8: 3, 9: 4}        # which of the place's colours these lines have; 0 is the cream of ladders and ropes
STONE, RUNGS = {0, 2, 3, 5, 6, 8, 9}, {1, 4, 7, 10}
LIT = {'.': set(), '#': STONE, '=': STONE | RUNGS, 'H': RUNGS, '-': {1}, '*': {5, 6, 7, 8, 9}, '~': STONE - {8, 9}, '^': set()}
MAPX = 24

def line_colour(row, l, place):
    look = build_art.PLACES[place]
    if l in RUNGS: return look['lines'][0]
    if l in BRICK: return look['lines'][BRICK[l]]
    return look['caps'][0 if row < 6 else 1 if row < 10 else 2][0 if l == 0 else 1]

def background(level, place):
    out = []
    for y in range(168):
        row, l = divmod(y, 12); line = bytearray(160)
        for c, t in enumerate(level[row]):
            if l in LIT[t]: line[MAPX + 4 * c:MAPX + 4 * c + 4] = bytes([line_colour(row, l, place)]) * 4
        out.append(line)
    return out

def background_from(t, place):
    """The same picture from the game's background tables: [pattern][register][row]"""
    out = []
    for y in range(168):
        row, l = divmod(y, 12); line = bytearray(160)
        if l < 11:
            for c in range(28):
                reg, bit = (0, 0x20 >> c) if c < 6 else (1, 1 << (c - 6)) if c < 14 else (2, 0x80 >> (c - 14)) if c < 22 else (3, 1 << (c - 22))
                if t[(0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 3)[l]][reg][row] & bit: line[MAPX + 4 * c:MAPX + 4 * c + 4] = bytes([line_colour(row, l, place)]) * 4
        out.append(line)
    return out

JACK = [r for s in build_art.JACK.values() for r in build_art.rows(s)]
GUARD = [r for m in (False, True) for s in build_art.GUARD.values() for r in build_art.rows(s, m)]

def sprite(lines, x, y, shape, colours, mirror=False):
    for k in range(11):
        bits = format(shape[k], '08b')[:5]
        if mirror: bits = bits[::-1]
        for i, b in enumerate(bits):
            if b == '1': lines[y + k][MAPX + x + i] = colours[k]

def picture(level, jack, guards, place, lines=None):
    """jack = (x, y, art, mirrored); guards = [(x, y, art, carrying an ember, kind)]"""
    lines = lines or background(level, place)
    for x, y, art, *look in guards:
        ember, kind = look or (False, 0); sprite(lines, x, y, GUARD[art:art + 11], build_art.tints(place)[kind][ember])
    x, y, art, mirror = jack
    sprite(lines, x, y, JACK[art:art + 11], build_art.JACK_COL, mirror)
    return lines
