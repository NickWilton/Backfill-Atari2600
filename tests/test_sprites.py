"""Every sprite position, compared pixel by pixel with what the design says should be there."""
from screen import *

PART, PARTS = int(os.environ.get('PART', 0)), int(os.environ.get('PARTS', 1))

def compare(c, jack, guards):
    place(c, jack, guards); c.frame(2)
    d = difference(seen(c), picture(LEVEL, jack, guards, place_now(c)))
    assert not d, f'Jack {jack} guards {guards}: {d}'

def stokers():
    """The level with three Stokers, whoever its own guards are."""
    c = start(); assert c.peek('guards') == 3
    for i in range(3):
        for n, v in kind_numbers(c, STOKER).items(): c.poke3(n, v, i)
    return c

def test_every_position():
    """Jack visits all 109 x 157 positions, facing both ways. Meanwhile the guards sweep
    every x and every y, including partway between rows."""
    c = stokers(); n = 0
    for y in range(157):
        for x in range(109):
            n += 1
            if n % PARTS != PART: continue
            gx = (x * 7 + y) % 109; gy = (x + y * 5) % 49          # each guard has its own third of the map
            g = [(gx, gy, 0), ((gx * 3 + 5) % 109, 60 + (gy * 3) % 37, 11), ((gx * 5 + 9) % 109, 108 + (gy * 7) % 49, 33)]
            compare(c, (x, y, 11 * (n % 6), n // 6 % 2 == 1), g)

def test_every_guard_position():
    c = stokers(); n = 0
    for y in range(157):
        for x in range(109):
            n += 1
            if n % PARTS != PART: continue
            others = [r * 12 for r in range(14) if abs(r * 12 - y) >= 24][:2]
            compare(c, (108 - x, 156 - y, 11, False), [(x, y, 11 * (n % 4)), (108 - x, others[0], 0), (x // 2, others[1], 22)])
