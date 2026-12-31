"""How hard are the levels? A clumsy player tries each one many times in the real game.

    python3 tools/rate.py            all levels     python3 tools/rate.py 5 6 7

The player walks towards the nearest ember, digs when a guard comes close, runs away when that is not
possible, reacts late and sometimes does something silly. Printed: how much of the level it collects
per life, how long it survives, and from the recorded solution the time and the digs needed."""
import multiprocessing as mp, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'harness')]
import build_levels, replay
from routes import Distances, COLS, ROWS
from solve import facts, tiles
LIVES, LONGEST = 16, 3000

def play(c, dist, exit_top, rnd):
    """One life. Returns the share of the embers collected, the frames it lasted, and if it got out."""
    total = c.peek('embers'); f = 0; keys = ''; target = None; sulk = 0
    while f < LONGEST:
        now = facts(c, 0)
        if now is None: return 1 - left / total, f, False
        if now['done']: return 1, f, True
        left = now['embers']; at = now['at']; row, col = divmod(at, COLS); t = tiles(c)
        near = [g % COLS - col for g, _ in now['guards'] if g >= 0 and g // COLS == row and 0 < abs(g % COLS - col) <= 5]
        goals = [(dist.to(e), e) for e in list(now['loot']) + [g for g, has in now['guards'] if has and g >= 0]] or [(dist.to(exit_top, True), exit_top)]
        if target not in [e for _, e in goals] or rnd.random() < .02: target = min(goals, key=lambda d: d[0][at])[1]
        far = next(d for d, e in goals if e == target)
        steps = {k: n for k, n in dict(L=at - 1, R=at + 1, U=at - COLS, D=at + COLS).items() if 0 <= n < COLS * ROWS and (k not in 'LR' or n // COLS == row) and t[n] not in (1, 2)}
        def dug(d): b = at + COLS + d; return row < 12 and 0 <= col + d < COLS and t[b] == 1 and t[at + d] == 0 and t[at + COLS] in (1, 2, 3)
        keys = min(steps, key=lambda k: far[steps[k]], default='')
        if near:
            d = 1 if min(near, key=abs) > 0 else -1; flip = c.peek('jackFlip') != 0      # set when he faces left
            if dug(d) and rnd.random() < .8: keys = 'F' if flip == (d < 0) else 'DF'
            elif rnd.random() < .7: keys = max(steps, key=lambda k: {'L': d, 'R': -d}.get(k, .5), default='')
        elif keys and far[steps[keys]] > far[at] - 5:                                      # the way on is through a brick
            for d in (-1, 1):
                if dug(d) and far[at + COLS + d] < far[at]:
                    keys = 'F' if (c.peek('jackFlip') != 0) == (d < 0) else 'DF'
        if rnd.random() < .06: keys = rnd.choice('LRUD')
        if 'F' in keys: c.joy(keys); c.frame(3); c.joy(); c.frame(11); f += 14
        else: n = 10 if rnd.random() < .8 else 20; c.joy(keys); c.frame(n); f += n
    return 1 - left / total, f, False

def rate(job):
    level, seed = job; rows = build_levels.tiles(build_levels.read(build_levels.path(level))); dist = Distances(rows)
    exit_top = next(c for c in range(COLS) if rows[0][c] == '^'); out = []
    for i in range(LIVES // 4):
        c = replay.begin(level); out.append(play(c, dist, exit_top, random.Random(seed * 100 + i)))
    return level, out

if __name__ == '__main__':
    levels = list(map(int, sys.argv[1:])) or range(1, build_levels.count() + 1); all_ = {l: [] for l in levels}
    with mp.get_context('spawn').Pool(int(os.environ.get('JOBS', 9))) as pool:
        for level, out in pool.imap_unordered(rate, [(l, s) for l in levels for s in range(4)]): all_[level] += out
    print('level guards embers  collected  survives  finished  solution  digs')
    for l in levels:
        o = all_[l]; raw = build_levels.read(build_levels.path(l)); known = os.path.exists(replay.keys_path(l))
        keys = replay.read(replay.keys_path(l)) if known else []
        print(f"{l:5} {''.join(raw[r][c] for c, r in build_levels.spots(raw, build_levels.GUARDS)):>6} {sum(r.count('*') for r in raw):6} {sum(x for x, _, _ in o) / len(o):9.0%} {sum(f for _, f, _ in o) / len(o) / 60:7.0f} s {sum(d for *_, d in o):6}/{len(o)} {sum(n for _, n in keys) / 60:7.0f} s {sum('F' in k for k, _ in keys):5}")
