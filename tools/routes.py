"""How far it is from tile to tile, and whether a drawn level makes sense."""
import heapq

COLS, ROWS, TILE = 28, 14, 10                     # ten frames to cross a tile
NAMES = '.#=H-*~^'
GUARDS = 'GRWB'
STONE, BED, LADDER, ROPE, EMBER, FALSE, EXIT = range(1, 8)

class Distances:
    """Frames from every tile to a target, digging allowed. Optimistic about digging sideways."""
    def __init__(self, rows):
        self.rows = rows; self.known = {}
    def into(self, exit_open):
        back = [[] for _ in range(COLS * ROWS)]
        t = lambda c, r: BED if not 0 <= c < COLS or r >= ROWS else 0 if r < 0 else (LADDER if exit_open else 0) if self.rows[r][c] == '^' else NAMES.index(self.rows[r][c])
        wall = lambda v: v in (STONE, BED); clear = lambda v: v in (0, EMBER, FALSE, EXIT)      # he can dig below these. An ember he takes first
        for r in range(ROWS):
            for c in range(COLS):
                here, below = t(c, r), t(c, r + 1)
                if here == BED: continue
                held = here in (LADDER, ROPE) or below in (STONE, BED, LADDER)
                def go(c2, r2, cost):
                    if 0 <= c2 < COLS and 0 <= r2 < ROWS: back[r2 * COLS + c2].append((r * COLS + c, cost))
                if here == STONE:                                  # inside a brick somebody dug out
                    go(c, r + 1, TILE if not wall(below) else 40 if below == STONE else 9999)
                    for d in (-1, 1):                              # next door: open, or a brick that he can have dug out from above
                        v = t(c + d, r); go(c + d, r, 40 if not wall(v) or v == STONE and (clear(t(c + d, r - 1)) or t(c + d, r - 1) == STONE) else 9999)
                    continue
                if not held: go(c, r + 1, TILE); continue
                for d in (-1, 1):
                    if not wall(t(c + d, r)):
                        go(c + d, r, TILE)
                        if t(c + d, r + 1) == STONE and clear(t(c + d, r)): go(c + d, r + 1, 34)
                if here == LADDER and not wall(t(c, r - 1)): go(c, r - 1, TILE)
                if not wall(below): go(c, r + 1, TILE)
                elif below == STONE and clear(here): go(c, r + 1, 60)
        return back
    def to(self, target, exit_open=False):
        key = target, exit_open
        if key not in self.known:
            if exit_open not in self.known: self.known[exit_open] = self.into(exit_open)
            back = self.known[exit_open]; far = [1e9] * (COLS * ROWS); far[target] = 0; q = [(0, target)]
            while q:
                d, n = heapq.heappop(q)
                if d > far[n]: continue
                for m, cost in back[n]:
                    if d + cost < far[m]: far[m] = d + cost; heapq.heappush(q, (d + cost, m))
            self.known[key] = far
        return self.known[key]

LONGEST = 6                                       # ladder rows without a side step, with three guards or more

def problems(rows):
    """What is wrong with a level as drawn, in words. An empty list means it can be built."""
    bad = []; plain = [''.join('.' if ch in 'J' + GUARDS else ch for ch in r) for r in rows]
    spots = lambda ch, m=rows: [(r, c) for r in range(ROWS) for c in range(COLS) if m[r][c] in ch]
    at = lambda r, c: '=' if not 0 <= c < COLS or r >= ROWS else '.' if r < 0 else plain[r][c]
    if plain[13] != '=' * COLS: bad.append('the floor must be bedrock')
    if sum(ch in '.^' for ch in plain[0]) < 20: bad.append('the top row must be mostly empty, for guards to come back')
    guards, jack = spots(GUARDS), spots('J')[0]
    if len({r for r, _ in guards}) < len(guards): bad.append('two guards start on the same row')
    for r, c in guards + [jack]:
        if at(r + 1, c) not in '#=H': bad.append(f'nothing to stand on at row {r} column {c}')
    if any(r < 2 for r, _ in spots('W')): bad.append('a watchman near the top keeps the others from coming back')
    for r, c in guards:                               # a watchman never leaves his row, so guards above him can't come down
        if any(r < w for w, _ in spots('W')) and '#' not in plain[r + 1]: bad.append(f'the guard at row {r} is shut in above a watchman, with no brick to trap him in')
    top = [(r, c) for r, c in spots('^', plain) if r == 0]
    if len(top) != 1: return bad + ['needs one exit that reaches the top row']
    dist = Distances(plain); goal = top[0][0] * COLS + top[0][1]
    for r, c in spots('*', plain):
        if dist.to(r * COLS + c)[jack[0] * COLS + jack[1]] >= 9999: bad.append(f'the ember at row {r} column {c} cannot be reached')
        if dist.to(goal, True)[r * COLS + c] >= 9999: bad.append(f'no way from the ember at row {r} column {c} to the exit')
    if len(guards) > 2:
        for c in range(COLS):
            run = 0
            for r in range(ROWS):
                side = any(at(r, d) not in '#=' and (at(r, d) in 'H-' or at(r + 1, d) in '#=H') for d in (c - 1, c + 1))
                run = 0 if at(r, c) != 'H' or side else run + 1
                if run == LONGEST + 1: bad.append(f'the ladder at column {c} is too long without a side step near row {r}')
    return bad
