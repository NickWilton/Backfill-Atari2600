"""Turns the sprite drawings and position tables into build/art.inc and build/tables.inc."""
import os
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
GUARD_COL = [0x0E] + [0x5E] * 3 + [0x58] * 4 + [0x54] * 3
EMBER_COL = [0x2E] + [0x5E] * 3 + [0x2A] * 4 + [0x54] * 3        # his boiler glows when he carries an ember
GLYPH = {'0': [7,5,5,5,7], '1': [2,6,2,2,7], '2': [7,1,7,4,7], '3': [7,1,3,1,7], '4': [5,5,7,1,1], '5': [7,4,7,1,7],
         '6': [7,4,7,5,7], '7': [7,1,2,2,2], '8': [7,5,7,5,7], '9': [7,5,7,1,7], 'L': [4,4,4,4,7], 'V': [5,5,5,5,2],
         'X': [5,5,2,5,5], ' ': [0,0,0,0,0]}
LOGO = {
 'B': '####. ##.## ##.## ##.## ####. ##.## ##.## ##.## ##.## ####.',
 'A': '.###. ##.## ##.## ##.## ##### ##.## ##.## ##.## ##.## ##.##',
 'C': '.#### ##... ##... ##... ##... ##... ##... ##... ##... .####',
 'K': '##.## ##.## ##.## ####. ###.. ####. ##.## ##.## ##.## ##.##',
 'F': '##### ##... ##... ##... ####. ##... ##... ##... ##... ##...',
 'I': '####. .##.. .##.. .##.. .##.. .##.. .##.. .##.. .##.. ####.',
 'L': '##... ##... ##... ##... ##... ##... ##... ##... ##... #####'}
LOGO_COL = [0xAC, 0xAA, 0xA8, 0x8A, 0x88, 0x68, 0x66, 0x36, 0x2A, 0x2E]    # teal strata down to the embers
CAPS = [(0xAA, 0xA4), (0x8A, 0x84), (0x8A, 0x84), (0x68, 0x62), (0x68, 0x62)]
# A tune is notes of (AUDC, AUDV, AUDF, ticks). In order of importance: a later sound cuts off an earlier one.
SOUNDS = {
 'STEP':   [(8, 2, 3, 1)],
 'PULSE':  [(6, 4, 14, 1), (6, 2, 16, 2)],
 'DIG':    [(8, 6, 6, 1), (8, 6, 12, 1), (8, 4, 20, 2)],
 'TRAP':   [(12, 6, 12, 1), (12, 6, 16, 1), (12, 5, 21, 1), (12, 4, 27, 2)],
 'EMBER':  [(4, 7, 19, 1), (4, 7, 14, 1), (4, 7, 9, 2), (4, 3, 9, 1)],
 'CRUSH':  [(8, 9, 18, 2), (8, 8, 25, 2), (8, 6, 31, 2), (8, 3, 31, 2)],
 'EXIT':   [(12, 7, 9, 2), (12, 7, 7, 2), (4, 7, 19, 2), (4, 7, 14, 2), (4, 7, 11, 2), (4, 7, 9, 4), (4, 3, 9, 2)],
 'CAUGHT': [(12, 8, 5, 2), (12, 8, 7, 1), (12, 8, 9, 2), (12, 7, 12, 2), (12, 6, 17, 3), (12, 5, 24, 4), (12, 3, 31, 4)],
 'START':  [(12, 7, 11, 5), (12, 0, 0, 1), (12, 7, 11, 2), (12, 7, 9, 3), (12, 7, 7, 3), (12, 7, 9, 3), (12, 7, 11, 3), (12, 7, 5, 6), (12, 3, 5, 3)],
 'START2': [(12, 5, 23, 6), (12, 0, 0, 2), (12, 5, 23, 3), (12, 0, 0, 1), (12, 5, 29, 6), (12, 0, 0, 2), (12, 5, 23, 6), (12, 2, 23, 3)],
 'CLEAR':  [(12, 7, 14, 3), (12, 7, 11, 3), (12, 7, 9, 3), (12, 7, 5, 5), (12, 7, 9, 2), (12, 7, 5, 2), (4, 7, 14, 7), (4, 3, 14, 4)],
 'OVER':   [(12, 7, 7, 6), (12, 7, 9, 6), (12, 7, 11, 6), (12, 7, 14, 6), (12, 7, 15, 8), (12, 4, 15, 5), (12, 2, 15, 5)]}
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
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    with open(os.path.join(ROOT, 'build/art.inc'), 'w') as f:
        # Order must match JackArt, GuardArt, JackCol, GuardCol, EmberCol in defs.asm
        byte(f, 'ArtRom', [b for s in JACK.values() for b in rows(s)]
             + [b for m in (False, True) for s in GUARD.values() for b in rows(s, m)] + JACK_COL + GUARD_COL + EMBER_COL)
        for i, n in enumerate(JACK): f.write(f'JACK_{n.upper()} = {i * 11}\n')
    with open(os.path.join(ROOT, 'build/tables.inc'), 'w') as f:
        byte(f, 'GuardPos', [guard_x(24 + i) for i in range(113)])
        byte(f, 'RowOf', [y // 12 for y in range(168)])
        byte(f, 'RowPart', [y % 12 for y in range(168)])
        at = [0xF400 + (n // 6) * 256 + 172 + 14 * (n % 6) if n < 24 else 0xF900 + 14 * (n - 24) for n in range(28)]
        byte(f, 'APatLo', [v & 255 for v in at]); byte(f, 'APatHi', [v >> 8 for v in at])   # as PFTAB in defs.asm
    with open(os.path.join(ROOT, 'build/tables2.inc'), 'w') as f:
        byte(f, 'GPatLo', [v & 255 for v in at]); byte(f, 'GPatHi', [v >> 8 for v in at])
    with open(os.path.join(ROOT, 'build/front.inc'), 'w') as f:            # bank 6; the logo must start a page
        for c in range(6):
            strip = [''.join(LOGO[ch].split()[r] + '.' for ch in 'BACKFILL')[c * 8:c * 8 + 8] for r in range(10)]
            byte(f, 'Logo' if c == 0 else f'Logo{c}', [int(strip[l // 3].replace('#', '1').replace('.', '0'), 2) for l in range(29, -1, -1)])
        byte(f, 'LogoCol', [LOGO_COL[l // 3] for l in range(29, -1, -1)])
        course = lambda cap: [cap[0], 0, cap[1], cap[1], 0, 0x36, 0x34, 0, 0x32, 0x30, 0, 0]
        byte(f, 'StrataCol', [course(CAPS[l // 12])[l % 12] for l in range(59, -1, -1)])
        byte(f, 'StrataPF2', [[0xFF, 0xFF, 0x7F, 0xFF, 0xFF][l // 12] for l in range(59, -1, -1)])
        glyphs = [GLYPH[ch][::-1] for ch in '0123456789LX ']
        byte(f, 'Times5', [5 * i for i in range(13)])
        byte(f, 'GlyphL', [v << 5 for g in glyphs for v in g]); byte(f, 'GlyphR', [v << 1 for g in glyphs for v in g])
        cv, fr = [0, 0], [0, 0]
        for name, notes in SOUNDS.items():
            f.write(f'SND_{name} = {len(cv) - 1}\n')
            for c, v, q, n in notes: cv.append(c << 4 | v); fr.append((n - 1) << 5 | q)
            cv.append(0); fr.append(0)
        byte(f, 'NoteCV', cv); byte(f, 'NoteF', fr)
