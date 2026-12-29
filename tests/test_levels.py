"""Every level can be finished: recorded joystick inputs are played into the real game."""
import random
from screen import *
import replay

PART, PARTS_ = int(os.environ.get('PART', 0)), int(os.environ.get('PARTS', 1))
LEVELS = [1, 2, 3, 4, 13]
LATEST = 2860, 19595          # see test_guards_random

def test_recorded_solutions_finish_every_level():
    for level in LEVELS[PART::PARTS_]:
        c = replay.begin(level); c.watch(); embers = c.peek('embers'); f = 0
        assert embers == ''.join(build_levels.read(build_levels.path(level))).count('*') > 0
        for keys, n in replay.read(replay.keys_path(level)):
            c.joy(keys)
            for _ in range(n):
                lines = c.frame(); f += 1; dead = c.peek('jackDead'); where = f'level {level} frame {f}'
                if dead > 127: break
                assert lines == 262, f'{where}: {lines} scanlines'
                assert dead == 0, f'{where}: Jack was caught at {c.peek("jackX") / 4, c.peek("jackY") / 12}'
                top, bottom = c.done_at(); assert top <= LATEST[0] and bottom <= LATEST[1], f'{where}: too close to the limit: {top, bottom}'
        assert c.peek('jackDead') == c.symbols['FINISHED'], f'level {level}: not finished, {c.peek("embers")} embers left, Jack at {c.peek("jackX") / 4, c.peek("jackY") / 12}'
        c.joy(); c.frame(200); assert c.peek3('LEVEL') == level, f'level {level} did not lead to the next one'

def test_what_was_in_memory_at_power_on_never_matters():
    seen_ = set()
    for go in range(3):                       # Stella fills memory with different junk each time
        rnd = random.Random(PART); c = replay.begin(LEVELS[PART % len(LEVELS)]); log = []
        for f in range(1200):
            if f % 14 == 0: c.joy(''.join(k for k in 'UDLRF' if rnd.random() < .35))
            c.frame(); log.append((c.peek('jackX'), c.peek('jackY'), *(c.peek(n, i) for n in ('guardX', 'guardY') for i in range(4))))
        seen_.add((tuple(log), tuple(tiles_now(c))))
    assert len(seen_) == 1
