"""The PAL version, for consoles sold in Europe and Australia: the same game at the same speed, with PAL's colour numbers."""
from screen import *
import build_art, replay

NTSC, PAL = (os.path.join(ROOT, 'build', n) for n in ('backfill.bin', 'backfill-pal60.bin'))

def test_only_colours_differ():
    a, b = open(NTSC, 'rb').read(), open(PAL, 'rb').read(); assert len(a) == len(b) == 16384
    changed = [(x, y) for x, y in zip(a, b) if x != y]
    assert len(changed) > 100 and all(build_art.PAL[x] == y for x, y in changed), changed

def film(rom, level):
    """What a player sees and what the game remembers, frame by frame, at the start of a recorded solution. Level 0 is the credits, level -1 the title."""
    os.environ['BF_ROM'] = rom; out = []
    try: c = replay.begin(level) if level > 0 else Core()
    finally: del os.environ['BF_ROM']
    if level < 0: c.to_title()
    c.watch(); keys = iter(k for k, n in replay.read(replay.keys_path(max(level, 1))) for _ in range(n))
    for f in range(240):
        c.joy(next(keys) if level > 0 else ''); lines = c.frame()
        if level or f > 10: out.append((lines, c.done_at(), C.string_at(c.lib.bf_ram(), c.symbols['varsEnd'] - 0x80), C.string_at(c.lib.bf_screen(), W * c.lib.bf_height())))
    return out

def test_it_plays_exactly_like_the_ntsc_version():
    swap = bytes(build_art.PAL.get(v, 1) for v in range(256)); used = set()          # 1 is no colour of the game's
    for level in (0, -1, 1, 6, 12, 24):
        for f, (a, b) in enumerate(zip(film(NTSC, level), film(PAL, level))):
            assert a[:2] == b[:2] and a[0] == 262, f'level {level} frame {f}: {a[:2]} and {b[:2]}'
            assert a[2] == b[2], f'level {level} frame {f}: the games drift apart'
            assert a[3].translate(swap) == b[3], f'level {level} frame {f}: a colour is wrong'
            used |= set(a[3])
    assert len(used) > 15, used
