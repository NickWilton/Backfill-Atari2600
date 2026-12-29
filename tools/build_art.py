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
        text = 'LV07 0750 X3'
        cols = [[(GLYPH[text[c * 2]][r // 2] << 5 | GLYPH[text[c * 2 + 1]][r // 2] << 1) for r in range(9, -1, -1)] for c in range(6)]
        byte(f, 'HudTest', [b for c in cols for b in c])
        for i, n in enumerate(JACK): f.write(f'JACK_{n.upper()} = {i * 11}\n')
    with open(os.path.join(ROOT, 'build/tables.inc'), 'w') as f:
        byte(f, 'GuardPos', [guard_x(24 + i) for i in range(113)])
        byte(f, 'RowOf', [y // 12 for y in range(168)])
        byte(f, 'RowPart', [y % 12 for y in range(168)])
        at = [0xF400 + (n // 6) * 256 + 172 + 14 * (n % 6) if n < 24 else 0xF900 + 14 * (n - 24) for n in range(28)]
        byte(f, 'APatLo', [v & 255 for v in at]); byte(f, 'APatHi', [v >> 8 for v in at])   # as PFTAB in defs.asm
    with open(os.path.join(ROOT, 'build/tables2.inc'), 'w') as f:
        byte(f, 'GPatLo', [v & 255 for v in at]); byte(f, 'GPatHi', [v >> 8 for v in at])
