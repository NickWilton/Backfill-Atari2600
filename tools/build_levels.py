"""Packs levels/01.txt, 02.txt and so on into build/levels.inc and unpack.inc.

In the drawings J is Jack and these are the guards, all on empty tiles:
G Stoker, R Hothead (red), W Watchman, B Heavy (big).

The tile above and the tile to the left say most of the time what comes next, so there is one table, shared by all levels,
with the two best guesses for each such pair: the best one, and 8 * the second. A level is a string of bits (src/unpack.asm reads it):
    a run: how many guesses in a row are right, 0 to 127; then, where the guess is wrong, 1 if the second one is right, or 0 and the tile, 3 bits;
    and so on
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
        if guess[pair] & 7 == tile and run < 127: run += 1
        else: out.append(RUNS[run] + ('1' if tile == guess[pair] >> 3 else '0' + format(tile, '03b'))); run = 0
    return ''.join(out) + LAST[run]

BUSY = 16                       # a row takes one frame to unpack, and a wrong guess takes 110 cycles or more
def too_busy(cells, guess):
    """How many wrong guesses there are too many in its rows"""
    return sum(max(0, sum(guess[pair] & 7 != tile for pair, tile in cells[i:i + COLS]) - BUSY) for i in range(0, len(cells), COLS))

def pack_people(rows):
    guards = spots(rows, GUARDS); (c, r), = spots(rows, 'J')
    return format(c, '05b') + format(r, '05b') + ''.join(format(c * 4 + GUARDS.index(rows[r][c]), '07b') + format(r, '05b') for c, r in guards) + '1' * 7 * (len(guards) < 4)

def pack(levels):
    """The guesses that make all levels together the shortest without a row that takes too long to unpack, and each level's bytes"""
    maps = [cells(rows) for rows in levels]; people = [pack_people(rows) for rows in levels]; seen = [[0] * 8 for _ in range(64)]
    for pair, tile in (cell for m in maps for cell in m): seen[pair][tile] += 1
    both = lambda pair, first: first | max((t for t in range(8) if t != first), key=lambda t: seen[pair][t]) << 3
    guess = [both(pair, max(range(8), key=lambda t: seen[pair][t])) for pair in range(64)]
    def size(guess):
        bits = [len(pack_map(m, guess)) for m in maps]
        return sum(too_busy(m, guess) for m in maps), sum((b + len(p) + 7) // 8 for b, p in zip(bits, people)), sum(bits)
    best = size(guess); better = True
    while better:                                                   # the commonest tile is not always the cheapest guess
        better = False
        for pair in range(64):
            for tile in range(8):
                if not seen[pair][tile] or tile == guess[pair] & 7: continue
                other = guess[:pair] + [both(pair, tile)] + guess[pair + 1:]; now = size(other)
                if now < best: best, guess, better = now, other, True
    strings = [pack_map(m, guess) + p for m, p in zip(maps, people)]
    return guess, [[int(s[i:i + 8].ljust(8, '0'), 2) for i in range(0, len(s), 8)] for s in strings]

def path(number): return os.path.join(ROOT, f'levels/{number:02d}.txt')
def count():
    n = 0
    while os.path.exists(path(n + 1)): n += 1
    return n
ROOM = 0x6CD                    # bank 4 between the SaveKey's code and the far calls

if __name__ == '__main__':
    levels = [read(path(number)) for number in range(1, count() + 1)]
    for number, rows in enumerate(levels, 1):
        wrong = problems(rows)
        if wrong: raise SystemExit(f'level {number}: ' + '; '.join(wrong))
    guess, packed = pack(levels); taken = sum(map(len, packed))
    if taken > ROOM: raise SystemExit(f'the levels take {taken} bytes, and there is room for {ROOM}')
    def table(f, name, data):
        f.write(name + '\n')
        for i in range(0, len(data), 16): f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')
    with open(os.path.join(ROOT, 'build/levels.inc'), 'w') as f:
        f.write('Levels\n')
        for number, data in enumerate(packed, 1): table(f, f'Level{number}', data)
    with open(os.path.join(ROOT, 'build/unpack.inc'), 'w') as f:
        f.write(f'LEVELS = {len(levels)}\n')
        table(f, 'LevSize', [len(data) for data in packed])
        table(f, 'Guess', guess)
