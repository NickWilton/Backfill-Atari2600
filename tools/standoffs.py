"""Proves from a drawing where guards can lock each other in for ever.

Only one guard fits on a row and nobody jumps, so the order in which they stand, from top to bottom, never changes (test_guards_random watches
that). All a guard ever does is go from one stretch of floor to another, and he needs every row on the way to himself. So the whole level is a small
number of states, which stretch each guard is on, and all of them can be tried. The moves are those of src/rows.asm and src/think.asm.
Jack's holes and guards who come back at the top after being destroyed are left out: they only help."""
import build_levels
COLS, ROWS = 28, 14
LIMIT = 200000                                    # states; no level so far has a thousand

def stretches(rows):
    """[(row, first column, last column)] and, for each, where else he can get from it: {number: {(number, top row, bottom row of the move)}}"""
    plain = build_levels.tiles(rows)
    at = lambda r, c: '=' if not 0 <= c < COLS or r >= ROWS else '.' if r < 0 or plain[r][c] == '^' else plain[r][c]
    solid = lambda r, c: at(r, c) in '#='; held = lambda r, c: at(r, c) in 'H-' or at(r + 1, c) in '#=H'
    aside = lambda r, c: any(not solid(r, d) and held(r, d) for d in (c - 1, c + 1))              # a rung where he can step off
    seg, out = {}, []
    for r in range(ROWS - 1):
        for c in range(COLS):
            if solid(r, c) or not held(r, c): continue
            if (r, c - 1) in seg: seg[r, c] = seg[r, c - 1]; out[-1] = (r, out[-1][1], c)
            else: seg[r, c] = len(out); out.append((r, c, c))
    def land(r, c):
        while not held(r, c): r += 1
        return r
    ways = {n: set() for n in range(len(out))}
    for (r, c), n in seg.items():
        for d in (c - 1, c + 1):                                                                  # off a ledge
            if not solid(r, d) and not held(r, d): q = land(r, d); ways[n].add((seg[q, d], r, q))
        if at(r + 1, c) == 'H':
            q = r + 1
            while not aside(q, c) and at(q + 1, c) == 'H': q += 1
            ways[n].add((seg[q, c], r, q))
        elif not solid(r + 1, c): q = land(r + 1, c); ways[n].add((seg[q, c], r, q))               # lets go of a ladder or a rope
        if at(r, c) == 'H' and r and not solid(r - 1, c):
            q = r - 1
            while at(q, c) == 'H' and not aside(q, c) and q and not solid(q - 1, c): q -= 1
            if (q, c) in seg: ways[n].add((seg[q, c], q, r))
    return out, seg, ways

def locked(rows):
    """[(kind, his row and column at the start, [stretches (row, first, last column) that he may never leave again])]"""
    segs, seg, ways = stretches(rows); people = sorted((r, c, rows[r][c]) for c, r in build_levels.spots(rows, build_levels.GUARDS))
    walkers = [i for i, p in enumerate(people) if p[2] != 'W']                                    # a Watchman keeps to his floor on purpose
    start = tuple(seg[r, c] for r, c, _ in people); moves = {}; todo = [start]; back = {}
    while todo:
        s = todo.pop()
        if s in moves: continue
        moves[s] = set()
        for i in walkers:
            for to, top, bottom in ways[s[i]]:
                if to != s[i] and not any(top <= segs[n][0] <= bottom for j, n in enumerate(s) if j != i):
                    q = s[:i] + (to,) + s[i + 1:]; moves[s].add(i); back.setdefault(q, []).append(s); todo.append(q)
        if len(moves) > LIMIT: raise RuntimeError('too many states')
    found = []
    for i in walkers:
        free = {s for s in moves if i in moves[s]}; todo = list(free)                              # he can move, now or after the others have
        while todo:
            for p in back.get(todo.pop(), ()):
                if p not in free: free.add(p); todo.append(p)
        where = sorted({segs[s[i]] for s in moves if s not in free})
        if where: found.append((people[i][2], people[i][:2], where))
    return found
