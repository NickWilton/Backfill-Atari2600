"""Packs levels/*.txt at 3 bits a tile and writes build/levels.inc."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = '.#=H-*~^'
COLS, ROWS = 28, 14

def read(path):
    rows = [l.rstrip('\n') for l in open(path) if l.strip() and not l.startswith(';')]
    if len(rows) != ROWS: raise SystemExit(f'{path}: {len(rows)} rows, need {ROWS}')
    for i, r in enumerate(rows):
        if len(r) != COLS: raise SystemExit(f'{path} row {i}: {len(r)} columns, need {COLS}')
        bad = set(r) - set(TILES)
        if bad: raise SystemExit(f'{path} row {i}: unknown tiles {bad}')
    return rows

def pack(rows):
    bits = ''.join(format(TILES.index(c), '03b') for r in rows for c in r)
    return [int(bits[i:i + 8].ljust(8, '0'), 2) for i in range(0, len(bits), 8)]

if __name__ == '__main__':
    data = pack(read(os.path.join(ROOT, 'levels/test.txt')))
    with open(os.path.join(ROOT, 'build/levels.inc'), 'w') as f:
        f.write('LevelTest\n')
        for i in range(0, len(data), 16):
            f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')
