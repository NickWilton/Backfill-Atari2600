"""Packs levels/01.txt to 24.txt into build/levels1.inc and build/levels2.inc, twelve each.

Each level is 157 bytes: the map at 3 bits a tile, then Jack's column and row, then four guards:
column * 4 + kind, and row ($FF for none). In the drawings J is Jack and these are the guards, all on empty tiles:
G Stoker, R Hothead (red), W Watchman, B Heavy (big)."""
import os, sys
from routes import problems, GUARDS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = '.#=H-*~^'
COLS, ROWS = 28, 14

def read(path):
    rows = [l.rstrip('\n') for l in open(path) if l.strip() and not l.startswith(';')]
    if len(rows) != ROWS: raise SystemExit(f'{path}: {len(rows)} rows, need {ROWS}')
    for i, r in enumerate(rows):
        if len(r) != COLS: raise SystemExit(f'{path} row {i}: {len(r)} columns, need {COLS}')
        bad = set(r) - set(TILES + 'J' + GUARDS)
        if bad: raise SystemExit(f'{path} row {i}: unknown tiles {bad}')
    if sum(r.count('J') for r in rows) != 1: raise SystemExit(f'{path}: needs exactly one J')
    if len(spots(rows, GUARDS)) > 4: raise SystemExit(f'{path}: more than four guards')
    return rows

def spots(rows, who):
    return [(c, r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch in who]

def tiles(rows):
    return [''.join('.' if ch in 'J' + GUARDS else ch for ch in r) for r in rows]

def pack(rows):
    bits = ''.join(format(TILES.index(c), '03b') for r in tiles(rows) for c in r)
    where = [n for p in spots(rows, 'J') for n in p] + [n for c, r in spots(rows, GUARDS) for n in (c * 4 + GUARDS.index(rows[r][c]), r)]
    return [int(bits[i:i + 8].ljust(8, '0'), 2) for i in range(0, len(bits), 8)] + (where + [255] * 10)[:10]

def path(number): return os.path.join(ROOT, f'levels/{number:02d}.txt')

if __name__ == '__main__':
    for part in (0, 1):
        with open(os.path.join(ROOT, f'build/levels{part + 1}.inc'), 'w') as f:
            for number in range(part * 12 + 1, part * 12 + 13):
                rows = read(path(number)); wrong = problems(rows)
                if wrong: raise SystemExit(f'level {number}: ' + '; '.join(wrong))
                data = pack(rows)
                f.write(f'Level{number}\n')
                for i in range(0, len(data), 16):
                    f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')
