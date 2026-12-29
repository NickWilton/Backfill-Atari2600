"""Packs levels/*.txt and writes build/levels.inc.

Each level is 157 bytes: the map at 3 bits a tile, then Jack's column and row, then four
guards the same way ($FF for none). In the drawings J is Jack and G a guard, both on empty tiles."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = '.#=H-*~^'
COLS, ROWS = 28, 14

def read(path):
    rows = [l.rstrip('\n') for l in open(path) if l.strip() and not l.startswith(';')]
    if len(rows) != ROWS: raise SystemExit(f'{path}: {len(rows)} rows, need {ROWS}')
    for i, r in enumerate(rows):
        if len(r) != COLS: raise SystemExit(f'{path} row {i}: {len(r)} columns, need {COLS}')
        bad = set(r) - set(TILES + 'JG')
        if bad: raise SystemExit(f'{path} row {i}: unknown tiles {bad}')
    if sum(r.count('J') for r in rows) != 1: raise SystemExit(f'{path}: needs exactly one J')
    if sum(r.count('G') for r in rows) > 4: raise SystemExit(f'{path}: more than four guards')
    return rows

def spots(rows, who):
    return [(c, r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == who]

def tiles(rows):
    return [r.replace('J', '.').replace('G', '.') for r in rows]

def pack(rows):
    bits = ''.join(format(TILES.index(c), '03b') for r in tiles(rows) for c in r)
    where = [n for p in spots(rows, 'J') + spots(rows, 'G') for n in p]
    return [int(bits[i:i + 8].ljust(8, '0'), 2) for i in range(0, len(bits), 8)] + (where + [255] * 10)[:10]

if __name__ == '__main__':
    data = pack(read(os.path.join(ROOT, 'levels/test.txt')))
    with open(os.path.join(ROOT, 'build/levels.inc'), 'w') as f:
        f.write('LevelTest\n')
        for i in range(0, len(data), 16):
            f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')
