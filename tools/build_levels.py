"""Packs levels/01.txt, 02.txt and so on into build/levels4.inc and levels5.inc, by the bank they go to, and unpack.inc.

In the drawings J is Jack and these are the guards, all on empty tiles:
G Stoker, R Hothead (red), W Watchman, B Heavy (big).

The tile above and the tile to the left say most of the time what comes next, so there is one table, shared by all levels,
with the best guess for each such pair. A level is a string of bits (src/unpack.asm reads it):
    a run: how many guesses in a row are right, 0 to 127; then the right tile, 3 bits, where the guess is wrong; and so on
    Jack's column and row, 5 bits each
    for each guard column * 4 + kind, 7 bits, and row, 5 bits; 127 after the last one if there are fewer than four"""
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

def run_bits(n):
    """n + 2 in binary without its leading 1. In front of every digit a 1, but a 0 in front of the last."""
    digits = bin(n + 2)[3:]; return ''.join('1' + d for d in digits[:-1]) + '0' + digits[-1]

RUNS = [run_bits(n) for n in range(128)]
LAST = [min(RUNS[n:], key=len) for n in range(128)]               # the last run may claim more than there is

def cells(rows):
    """(the tile above * 8 + the one to the left, the tile) for the whole map"""
    g = [[TILES.index(ch) for ch in r] for r in tiles(rows)]
    return [((g[r - 1][c] if r else 0) * 8 + (g[r][c - 1] if c else 0), g[r][c]) for r in range(ROWS) for c in range(COLS)]

def pack_map(cells, guess):
    out = []; run = 0
    for pair, tile in cells:
        if guess[pair] == tile and run < 127: run += 1
        else: out.append(RUNS[run] + format(tile, '03b')); run = 0
    return ''.join(out) + LAST[run]

def pack_people(rows):
    guards = spots(rows, GUARDS); (c, r), = spots(rows, 'J')
    return format(c, '05b') + format(r, '05b') + ''.join(format(c * 4 + GUARDS.index(rows[r][c]), '07b') + format(r, '05b') for c, r in guards) + '1' * 7 * (len(guards) < 4)

def pack(levels):
    """The guesses that make all levels together the shortest, and each level's bytes"""
    maps = [cells(rows) for rows in levels]; people = [pack_people(rows) for rows in levels]
    seen = {}
    for pair, tile in (cell for m in maps for cell in m): seen.setdefault(pair, []).append(tile)
    guess = [max(range(8), key=seen.get(pair, [0]).count) for pair in range(64)]
    def size(guess): bits = [len(pack_map(m, guess)) for m in maps]; return sum((b + len(p) + 7) // 8 for b, p in zip(bits, people)), sum(bits)
    best = size(guess); better = True
    while better:                                                   # the commonest tile is not always the cheapest guess
        better = False
        for pair in seen:
            for tile in set(seen[pair]) - {guess[pair]}:
                other = guess[:pair] + [tile] + guess[pair + 1:]; now = size(other)
                if now < best: best, guess, better = now, other, True
    strings = [pack_map(m, guess) + p for m, p in zip(maps, people)]
    return guess, [[int(s[i:i + 8].ljust(8, '0'), 2) for i in range(0, len(s), 8)] for s in strings]

def path(number): return os.path.join(ROOT, f'levels/{number:02d}.txt')
def count():
    n = 0
    while os.path.exists(path(n + 1)): n += 1
    return n
ROOM = 0x6CD                    # bank 4 between the SaveKey's code and the far calls. What doesn't fit goes to bank 5
def share(sizes, room):
    """The numbers of the levels for bank 4, which fill it as well as any can, and those that are left for bank 5"""
    fill = {0: ()}
    for number, size in enumerate(sizes, 1):
        for used in [u for u in fill if u + size <= room]: fill.setdefault(used + size, fill[used] + (number,))
    first = fill[max(fill)]; return list(first), [n for n in range(1, len(sizes) + 1) if n not in first]

if __name__ == '__main__':
    levels = [read(path(number)) for number in range(1, count() + 1)]
    for number, rows in enumerate(levels, 1):
        wrong = problems(rows)
        if wrong: raise SystemExit(f'level {number}: ' + '; '.join(wrong))
    guess, packed = pack(levels)
    def table(f, name, data):
        f.write(name + '\n')
        for i in range(0, len(data), 16): f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')
    banks = dict(zip((4, 5), share([len(data) for data in packed], ROOM)))
    for bank, numbers in banks.items():
        with open(os.path.join(ROOT, f'build/levels{bank}.inc'), 'w') as f:
            for number in numbers: table(f, f'Level{number}', packed[number - 1])
    with open(os.path.join(ROOT, 'build/unpack.inc'), 'w') as f:
        f.write(f'LEVELS = {len(levels)}\n')
        for name, half in (('LevLo', '<Level%d'), ('LevHi', '>[Level%d-%s]')):              # bank 5 is known by its other address
            f.write(name + '\n' + ''.join(f'        .byte {half % ((n, "$4000" if n in banks[5] else "0") if "s" in half else n)}\n' for n in range(1, len(levels) + 1)))
        table(f, 'Guess', guess)
