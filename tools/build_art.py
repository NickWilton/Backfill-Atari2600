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
# The two places, which take turns every four levels: the boilerworks and the Gasworks.
# lines: cream (ladders, ropes, joints) and four shades of brick. An ember is made of the cream and the last two.
# caps: light and dark floor tops, for the rows at the top, in the middle and at the bottom.
# glow: the lamp and the belly of a Stoker who carries an ember.
PLACES = [dict(lines=[0x2E, 0x36, 0x34, 0x32, 0x30], caps=[(0xAA, 0xA4), (0x8A, 0x84), (0x68, 0x62)], glow=(0x2E, 0x2A)),
          dict(lines=[0x0E, 0x86, 0x84, 0x9C, 0x96], caps=[(0x0E, 0x08), (0x9C, 0x96), (0x7A, 0x74)], glow=(0x9C, 0x9C))]
def tint(dome, body, feet, glow=None): return [glow[0] if glow else 0x0E] + [dome] * 3 + [glow[1] if glow else body] * 4 + [feet] * 3
# Stoker, Hothead, Watchman, Heavy: without and with an ember. The last two never pick one up: there is no room for more colours.
KINDS = [(0x5E, 0x58, 0x54), (0x48, 0x44, 0x42), (0xCC, 0xC6, 0xC4), (0x0C, 0x08, 0x04)]
def tints(place): return [(tint(*k), tint(*k, PLACES[place]['glow']) if i < 2 else None) for i, k in enumerate(KINDS)]
TINTS = tints(0)
GUARD_COL, EMBER_COL = TINTS[0]
# The game's lettering, three pixels by five: rounded like bent pipes. First what the status bar needs, then the rest
GLYPH = {'0': [2,5,5,5,2], '1': [2,6,2,2,7], '2': [6,1,2,4,7], '3': [6,1,2,1,6], '4': [5,5,7,1,1], '5': [7,4,7,1,6],
         '6': [3,4,6,5,2], '7': [7,1,1,2,2], '8': [2,5,2,5,2], '9': [2,5,3,1,6], 'V': [5,5,5,5,2],
         'X': [5,5,2,5,5], 'I': [7,2,2,2,7], ' ': [0,0,0,0,0],
         # Scores go on with letters after 99999, and the letter of the round stands before the level. None of them may look like a digit
         'A': [2,5,7,5,5], 'C': [3,4,4,4,3], 'E': [7,4,6,4,7], 'F': [7,4,6,4,4], 'H': [5,5,7,5,5], 'L': [4,4,4,4,3], 'M': [7,7,5,5,5],
         'N': [6,5,5,5,5], 'P': [6,5,6,4,4], 'Q': [7,5,5,7,3], 'R': [6,5,6,5,5], 'S': [3,4,2,1,6], 'T': [7,2,2,2,2]}
STATUS = '0123456789ACEFHLMNPQRSTX I'       # the status bar's characters, in the order of their codes: see defs.asm
LETTERS = {'B': [6,5,6,5,6], 'D': [6,5,5,5,6], 'G': [3,4,5,5,3], 'K': [5,5,6,5,5], 'U': [5,5,5,5,3], 'W': [5,5,5,7,7],
           'Y': [5,5,2,2,2], '!': [2,2,2,0,2], **GLYPH, 'O': GLYPH['0']}
METAL = [0x0E, 0x0C, 0x0A, 0x08, 0x06]      # the status bar, from the top down
def words(text):
    """Up to 12 characters, in the middle of the status bar's 48 pixels."""
    return [''.join(f'{LETTERS[ch][r]:03b}.' for ch in text).center(48, '.').replace('1', '#').replace('0', '.') for r in range(5)]
def bar_bytes(rows): return [int(row[8 * c:8 * c + 8].replace('#', '1').replace('.', '0'), 2) for c in range(6) for row in rows[::-1]]     # six columns, bottom line first
MESSAGE = words('YOU DID IT!')
# The screens of text, see text.asm: up to 12 characters a line, its colour, and the black lines above it. The colours run through the logo's.
# Small letters are the numbers put there in play. First between the two places, for each one on the way in, then when the game is over, and
# last who made it, at power-on (all Nick's words)
CROSSING = [('ENTERING THE', 'BOILERWORKS'), ('ARRIVING AT', 'THE GASWORKS')]
GAMEOVER = ['YOU MADE IT', 'TO LEVEL abc', 'SCORE efghi', 'HIGH SCORE', 'pqrst', 'LEVEL omn']
CREDITS = [('COPYRIGHT', 0xAC, 2), ('2026', 0xAA, 4), ('NICK WILTON', 0x8A, 4), ('MIT LICENSE', 0x88, 14), ('INSPIRED BY', 0x68, 14), ('LODE RUNNER', 0x66, 4),
           ('PROGRAMMED', 0x36, 14), ('BY CLAUDE', 0x2A, 4)]
SCREENS = [[(t, PLACES[place]['glow'][1], gap) for t, gap in zip(CROSSING[place], (51, 13))] for place in (0, 1)] + [list(zip(GAMEOVER, (0xAC, 0xAA, 0x8A, 0x68, 0x36, 0x2A), (13, 6, 6, 20, 6, 6)))] + [CREDITS]
CODES = STATUS                       # as in the status bar's TEXT
CODES += ''.join(sorted({ch for s in SCREENS for t, *_ in s for ch in t if not ch.islower()} - set(CODES)))
def text_tables(f, tv):
    glyphs = [LETTERS[ch][::-1] for ch in CODES + ' ' * (len(CODES) % 2)]
    byte(f, 'Font', [glyphs[2 * g][r] << 5 | glyphs[2 * g + 1][r] << 1 for g in range(len(glyphs) // 2) for r in range(5)])       # two characters in one
    lines = [l for s in SCREENS for l in s]; first = [sum(len(s) for s in SCREENS[:i]) for i in range(len(SCREENS) + 1)]
    byte(f, 'TextFirst', first)
    byte(f, 'Strings', [128 + ord(ch) - ord('a') if ch.islower() else CODES.index(ch.replace('O', '0')) for t, *_ in lines for ch in (' ' * ((12 - len(t)) // 2) + t).ljust(12)])
    byte(f, 'LineGap', [gap for *_, gap in lines])
    odd = lambda i: len(lines[i][0]) % 2                       # half a character further right
    colours = sorted({c for _, c, _ in lines}); assert len(colours) <= 16; byte(f, 'LineCol', tv(colours))
    byte(f, 'LineMove', [(0, 0xE0, 0x20)[odd(i) - (0 if i in first else odd(i - 1))] | colours.index(lines[i][1]) for i in range(len(lines))])      # and which of LineCol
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
# For defs.asm: what glows in each place
BACK = dict(LAMP0=PLACES[0]['glow'][0], BELLY0=PLACES[0]['glow'][1], LAMP1=PLACES[1]['glow'][0], BELLY1=PLACES[1]['glow'][1])
def look(place):
    """What the loader copies: the five line colours, then the light and the dark floor tops from the bottom row up."""
    top, middle, bottom = PLACES[place]['caps']; rows = [bottom] * 4 + [middle] * 4 + [top] * 6
    return PLACES[place]['lines'] + [light for light, _ in rows] + [dark for _, dark in rows]
# PAL consoles number their colours differently. For each colour of ours the PAL one that looks most like it, by Stella's
# palettes, but always keeping light, middle and dark shades of the same thing apart.
PAL = {0x00: 0x00, 0x04: 0x06, 0x06: 0x08, 0x08: 0x0A, 0x0A: 0x0A, 0x0C: 0x0C, 0x0E: 0x0E, 0x2A: 0x28, 0x2E: 0x2A, 0x30: 0x40, 0x32: 0x42, 0x34: 0x44, 0x36: 0x46,
       0x42: 0x62, 0x44: 0x64, 0x48: 0x66, 0x54: 0x84, 0x58: 0x86, 0x5E: 0x8A, 0x62: 0xA2, 0x66: 0xA4, 0x68: 0xA6, 0x74: 0xC4, 0x7A: 0xC8,
       0x80: 0xC0, 0x82: 0xD0, 0x84: 0xD2, 0x86: 0xD4, 0x88: 0xD4, 0x8A: 0xD6, 0x96: 0xB6, 0x9C: 0xBA,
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
    with open(os.path.join(OUT, 'art.inc'), 'a') as f:
        byte(f, 'Looks', tv(look(0) + look(1))); f.write(f'LOOKSIZE = {len(look(0))}\n')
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
            byte(f, 'Logo' if c == 0 else f'Logo{c}', [int(r.replace('#', '1').replace('.', '0'), 2) for r in strip[::-1]])
        byte(f, 'LogoRow', [255] + [r for r in range(10) for _ in range(3)])          # which row a line shows, counted from the bottom
        byte(f, 'LogoCol', tv([LOGO_COL[l // 3] for l in range(29, -1, -1)]))
        # Lines 0-10 of a row; line 11 is always blank. Tiles light the same patterns there as in the game (TileLines in levels.asm)
        pattern = [0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 3]; lit = {'.': 0, '#': 0x55, '=': 0x7F, 'H': 0x2A, '*': 0x60}
        colour = lambda cap: [cap[0], 0x2E, cap[1], cap[1], 0x2E, 0x36, 0x34, 0x2E, 0x32, 0x30, 0x2E]
        half = lambda row, reg: [sum((lit[row[8 * reg + c]] >> p & 1) << (c if reg else 7 - c) for c in range(8)) for p in pattern]      # PF1, then PF2
        cols, pf = [tv(colour(cap or (0, 0))) for cap in SCENE_CAPS], [[half(r, reg) for r in SCENE] for reg in (0, 1)]
        byte(f, 'TopCol', cols[0]); byte(f, 'TopPF1', pf[0][0]); byte(f, 'TopPF2', pf[1][0])
    with open(os.path.join(OUT, 'bar.inc'), 'w') as f:              # bank 6
        byte(f, 'BarCol', tv([c for c in METAL[::-1] for _ in '12']))
    with open(os.path.join(OUT, 'glyphs.inc'), 'w') as f:
        glyphs = [GLYPH[ch][::-1] for ch in STATUS]
        byte(f, 'GlyphL', [v << 5 for g in glyphs for v in g])
    with open(os.path.join(OUT, 'ending.inc'), 'w') as f:           # bank 5
        byte(f, 'Message', bar_bytes(MESSAGE))
    with open(os.path.join(OUT, 'text.inc'), 'w') as f:             # bank 5
        text_tables(f, tv)
    flat = lambda rows: [v for r in rows for v in r]
    with open(os.path.join(OUT, 'scene.inc'), 'w') as f:            # bank 3
        byte(f, 'SceneCol', flat(cols[1:])); byte(f, 'ScenePF1', flat(pf[0][1:])); byte(f, 'ScenePF2', flat(pf[1][1:]))
        byte(f, 'SceneTint', tv([v for pair in TINTS[1:] for t in pair if t for v in t])); byte(f, 'SceneNone', [0] * 11)      # Hothead, with an ember, Watchman, Heavy
