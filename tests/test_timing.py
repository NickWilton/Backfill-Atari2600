"""When each write to the video chip lands, on every map scanline, for guards all over the screen."""
from screen import *

# Allowed colour clocks for the background writes. Pixel p of a line is drawn at clock 68 + p.
BLOCK = lambda b: 68 + 4 * b
WINDOWS = {('PF1', 0): (0, BLOCK(6)), ('PF2', 0): (0, BLOCK(12)),
           ('PF2', 1): (BLOCK(20) - 6, BLOCK(20)), ('PF1', 1): (BLOCK(12), BLOCK(28))}

def check(c, label):
    late = []
    by = {}
    for a, v, l, k in c.pokes():
        if TOP <= l < TOP + 168 and a in (PF1, PF2): by.setdefault(l, []).append(('PF1' if a == PF1 else 'PF2', k))
    for l in range(TOP, TOP + 168):
        row, n = divmod(l - TOP, 12); w = by.get(l, [])
        if n == 11: continue                    # blank line: background is black
        count = {}
        for name, k in w:
            i = count.get(name, 0) + (1 if n == 0 else 0); count[name] = count.get(name, 0) + 1
            lo, hi = WINDOWS[name, i]
            if not lo <= k <= hi: late.append(f'{label}: row {row} line {n} {name} write {i} at clock {k}, allowed {lo}-{hi}')
        assert count == ({'PF1': 1, 'PF2': 1} if n == 0 else {'PF1': 2, 'PF2': 2}), f'{label}: row {row} line {n} writes {count}'
    assert not late, '\n'.join(late[:5])

def test_background_writes_land_on_time():
    c = start()
    for x in range(0, 109, 3):
        for y in (0, 5, 12):
            g = [(x, y, 0), (108 - x, y + 48, 11), (x, y + 132 if y < 12 else 156, 22)]
            place(c, (x, 156 - 2 * y, 11, x % 2 == 1), g); c.frame(2); check(c, f'guards {g}')

def test_guard_sprite_only_moves_in_the_blank_line():
    c = start()
    for x in range(0, 109, 9):
        place(c, (0, 0, 11, False), [(x, 24, 0), (x, 60, 0), (x, 96, 0)]); c.frame(2)
        lines = [l - TOP for a, v, l, k in c.pokes() if a == RESP1 and TOP - 1 <= l < TOP + 168]
        assert lines == [23, 59, 95], lines
