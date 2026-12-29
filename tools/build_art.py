"""Turns the drawings, colours and position tables into build/*.inc. With the word "pal": into build/pal, in PAL's colours."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JACK = {
 'Run0':  '.##.. .###. .##.. .#... ####. .##.# .##.. .###. ##.#. #..#. #....',
 'Run1':  '.##.. .###. .##.. .#... .##.. ###.. .##.. .##.. .##.. .##.. .###.',
 'Run2':  '.##.. .###. .##.. .#... .###. #.##. .##.. .##.. .#.#. ##.#. ...##',
 'Climb': '#.##. #.##. #.##. .###. .#### .##.# .##.. .##.. .#.#. ##.#. ...#.',
 'Hang':  '#...# #...# #.#.# ##### .###. ..#.. .###. .###. .#.#. .#..# ##...',
 'Dig':   '.##.. .###. .##.. .#... .##.. .#### .##.# .##.# .##.# .#.#. ##.##'}
GUARD = {
 'Step0': '..#.. .###. ##### ##..# ##### .###. ##### ##### .###. .#.#. ##.##',
 'Step1': '..#.. .###. ##### ##..# ##### .###. ##### ##### .###. ..#.. .###.'}
JACK_COL = [0xAE] * 3 + [0x0E] * 5 + [0xBE] * 3
def tint(dome, body, feet, ember=False): return [0x2E if ember else 0x0E] + [dome] * 3 + [0x2A if ember else body] * 4 + [feet] * 3   # his boiler glows when he carries an ember
# Stoker, Hothead, Watchman, Heavy: without and with an ember. The last two never pick one up: there is no room for more colours.
TINTS = [(tint(0x5E, 0x58, 0x54), tint(0x5E, 0x58, 0x54, True)), (tint(0x48, 0x44, 0x42), tint(0x48, 0x44, 0x42, True)),
         (tint(0xCC, 0xC6, 0xC4), None), (tint(0x0C, 0x08, 0x04), None)]
GUARD_COL, EMBER_COL = TINTS[0]
GLYPH = {'0': [7,5,5,5,7], '1': [2,6,2,2,7], '2': [7,1,7,4,7], '3': [7,1,3,1,7], '4': [5,5,7,1,1], '5': [7,4,7,1,7],
         '6': [7,4,7,5,7], '7': [7,1,2,2,2], '8': [7,5,7,5,7], '9': [7,5,7,1,7], 'L': [4,4,4,4,7], 'V': [5,5,5,5,2],
         'X': [5,5,2,5,5], 'H': [5,5,7,5,5], 'I': [7,2,2,2,7], ' ': [0,0,0,0,0]}
# What the status bar says after level 24
LETTERS = {'Y': [5,5,2,2,2], 'O': [7,5,5,5,7], 'U': [5,5,5,5,7], 'D': [6,5,5,5,6], 'T': [7,2,2,2,2], '!': [2,2,2,0,2], **GLYPH}
MESSAGE = [('..' + ''.join(f'{LETTERS[ch][r]:03b}.' for ch in 'YOU DID IT!') + '..').replace('1', '#').replace('0', '.') for r in range(5)]
LOGO = {
 'B': '####. ##.## ##.## ##.## ####. ##.## ##.## ##.## ##.## ####.',
 'A': '.###. ##.## ##.## ##.## ##### ##.## ##.## ##.## ##.## ##.##',
 'C': '.#### ##... ##... ##... ##... ##... ##... ##... ##... .####',
 'K': '##.## ##.## ##.## ####. ###.. ####. ##.## ##.## ##.## ##.##',
 'F': '##### ##... ##... ##... ####. ##... ##... ##... ##... ##...',
 'I': '####. .##.. .##.. .##.. .##.. .##.. .##.. .##.. .##.. ####.',
 'L': '##... ##... ##... ##... ##... ##... ##... ##... ##... #####'}
LOGO_COL = [0xAC, 0xAA, 0xA8, 0x8A, 0x88, 0x68, 0x66, 0x36, 0x2A, 0x2E]    # teal strata down to the embers
# The title: a slice of the boilerworks in the game's own rows of twelve lines. Left half, the right one is its mirror image.
# Jack and the first Stoker belong to the top row, with a hole in the middle (the last column); the others walk the open rows.
SCENE = ['H###############',
         'H....*......*...',
         '#######H########',
         '..*....H....*...',
         '###########H####',
         '....*...*..H....',
         '================']
SCENE_CAPS = [(0xAA, 0xA4), None, (0x8A, 0x84), None, (0x68, 0x62), None, (0x68, 0x62)]
# The background, for defs.asm: line highlights and clay, the status bar, and the light and dark brick caps by depth
BACK = dict(CREAM=0x2E, CLAY1=0x36, CLAY2=0x34, CLAY3=0x32, CLAY4=0x30, HUDCOL=0x0C,
            TEAL=0xAA, TEALDARK=0xA4, BLUE=0x8A, BLUEDARK=0x84, VIOLET=0x68, VIOLETDARK=0x62)
# PAL consoles number their colours differently. For each colour of ours the PAL one that looks most like it, by Stella's
# palettes, but always keeping light, middle and dark shades of the same thing apart.
PAL = {0x00: 0x00, 0x04: 0x06, 0x08: 0x0A, 0x0C: 0x0C, 0x0E: 0x0E, 0x2A: 0x28, 0x2E: 0x2A, 0x30: 0x40, 0x32: 0x42, 0x34: 0x44, 0x36: 0x46,
       0x42: 0x62, 0x44: 0x64, 0x48: 0x66, 0x54: 0x84, 0x58: 0x86, 0x5E: 0x8A, 0x62: 0xA2, 0x66: 0xA4, 0x68: 0xA6, 0x84: 0xD2, 0x88: 0xD4, 0x8A: 0xD6,
       0xA4: 0x92, 0xA8: 0x96, 0xAA: 0x98, 0xAC: 0x9A, 0xAE: 0x9A, 0xBE: 0x7C, 0xC4: 0x52, 0xC6: 0x56, 0xCC: 0x5A}
STROBES = [30, 35, 40, 45, 50, 55, 60, 65]   # CPU cycle at which each kernel variant moves the guard sprite
STROBE_TO_X = lambda c: 3 * c - 68 + 5       # where a sprite strobed at that cycle appears

def rows(s, mirror=False):
    out = []
    for r in s.split():
        if mirror: r = r[::-1]
        out.append(int(r.ljust(8, '.').replace('#', '1').replace('.', '0'), 2))
    assert len(out) == 11
    return out

def guard_x(x):
    """Variant number and HMP1 value that put the guard sprite at pixel x."""
    best = min(range(len(STROBES)), key=lambda i: abs(x - STROBE_TO_X(STROBES[i]) + 0.1))
    move = x - STROBE_TO_X(STROBES[best])            # right is positive
    assert -7 <= move <= 8, (x, move)
    return ((-move) & 15) << 4 | best

def byte(f, name, data):
    f.write(name + '\n')
    for i in range(0, len(data), 16):
        f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')

if __name__ == '__main__':
    pal = sys.argv[1:] == ['pal']; tv = lambda colours: [PAL[c] for c in colours] if pal else colours
    OUT = os.path.join(ROOT, 'build/pal' if pal else 'build'); os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'colors.inc'), 'w') as f:
        for name, c in BACK.items(): f.write(f'{name} = ${tv([c])[0]:02X}\n')
    with open(os.path.join(OUT, 'art.inc'), 'w') as f:
        # Order must match JackArt, GuardArt, JackCol, GuardCol, EmberCol in defs.asm
        byte(f, 'ArtRom', [b for s in JACK.values() for b in rows(s)]
             + [b for m in (False, True) for s in GUARD.values() for b in rows(s, m)] + tv(JACK_COL + GUARD_COL + EMBER_COL))
    with open(os.path.join(OUT, 'kinds.inc'), 'w') as f: byte(f, 'KindCols', tv([v for pair in TINTS[1:] for t in pair if t for v in t]))   # HotCol, HotEmber, WatchCol, HeavyCol
    with open(os.path.join(OUT, 'art.inc'), 'a') as f:
        for i, n in enumerate(JACK): f.write(f'JACK_{n.upper()} = {i * 11}\n')
    with open(os.path.join(OUT, 'tables.inc'), 'w') as f:
        byte(f, 'GuardPos', [guard_x(24 + i) for i in range(113)])
        byte(f, 'RowOf', [y // 12 for y in range(168)])
        byte(f, 'RowPart', [y % 12 for y in range(168)])
        at = [0xF400 + (n // 6) * 256 + 172 + 14 * (n % 6) if n < 24 else 0xF900 + 14 * (n - 24) for n in range(28)]
        byte(f, 'APatLo', [v & 255 for v in at]); byte(f, 'APatHi', [v >> 8 for v in at])   # as PFTAB in defs.asm
    with open(os.path.join(OUT, 'tables2.inc'), 'w') as f:
        byte(f, 'GPatLo', [v & 255 for v in at]); byte(f, 'GPatHi', [v >> 8 for v in at])
    with open(os.path.join(OUT, 'front.inc'), 'w') as f:            # bank 6; the logo must start a page
        for c in range(6):
            strip = [''.join(LOGO[ch].split()[r] + '.' for ch in 'BACKFILL')[c * 8:c * 8 + 8] for r in range(10)]
            byte(f, 'Logo' if c == 0 else f'Logo{c}', [int(strip[l // 3].replace('#', '1').replace('.', '0'), 2) for l in range(29, -1, -1)])
        byte(f, 'LogoCol', tv([LOGO_COL[l // 3] for l in range(29, -1, -1)]))
        # Lines 0-10 of a row; line 11 is always blank. Tiles light the same patterns there as in the game (TileLines in levels.asm)
        pattern = [0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 3]; lit = {'.': 0, '#': 0x55, '=': 0x7F, 'H': 0x2A, '*': 0x70}
        colour = lambda cap: [cap[0], 0x2E, cap[1], cap[1], 0x2E, 0x36, 0x34, 0x2E, 0x32, 0x30, 0x2E]
        half = lambda row, reg: [sum((lit[row[8 * reg + c]] >> p & 1) << (c if reg else 7 - c) for c in range(8)) for p in pattern]      # PF1, then PF2
        cols, pf = [tv(colour(cap or (0, 0))) for cap in SCENE_CAPS], [[half(r, reg) for r in SCENE] for reg in (0, 1)]
        byte(f, 'TopCol', cols[0]); byte(f, 'TopPF1', pf[0][0]); byte(f, 'TopPF2', pf[1][0])
    with open(os.path.join(OUT, 'glyphs.inc'), 'w') as f:
        glyphs = [GLYPH[ch][::-1] for ch in '0123456789LX HI']
        byte(f, 'Times5', [5 * i for i in range(15)])
        byte(f, 'GlyphL', [v << 5 for g in glyphs for v in g]); byte(f, 'GlyphR', [v << 1 for g in glyphs for v in g])
    with open(os.path.join(OUT, 'ending.inc'), 'w') as f:           # bank 5: six columns, bottom line first
        byte(f, 'Message', [int(row[8 * c:8 * c + 8].replace('#', '1').replace('.', '0'), 2) for c in range(6) for row in MESSAGE[::-1]])
    flat = lambda rows: [v for r in rows for v in r]
    with open(os.path.join(OUT, 'scene.inc'), 'w') as f:            # bank 3
        byte(f, 'SceneCol', flat(cols[1:])); byte(f, 'ScenePF1', flat(pf[0][1:])); byte(f, 'ScenePF2', flat(pf[1][1:]))
        byte(f, 'SceneTint', tv([v for pair in TINTS[1:] for t in pair if t for v in t])); byte(f, 'SceneNone', [0] * 11)      # Hothead, with an ember, Watchman, Heavy
