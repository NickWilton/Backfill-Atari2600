"""Starting a level the way a player does, and playing recorded joystick inputs into it.

A recording (levels/01.keys) is a list like "R24 U10 .5 DF1": stick and Fire, then for how many frames.
A full stop means hands off."""
import os
from core import Core, ROOT

def keys_path(level): return os.path.join(ROOT, f'levels/{level:02d}.keys')

def begin(level):
    """The level, loaded and waiting for the first move. Always takes the same number of frames."""
    c = Core(); c.frame(10); c.poke3('START', level - 1); c.switches(reset=True); c.frame(2); c.switches()
    for _ in range(200):
        c.frame()
        if c.peek('hold') & c.symbols['WAITMOVE']: return c
    raise RuntimeError(f'level {level} never started')

def out(c):
    """Has Jack climbed out? If the next level is in the other place, this one goes dark first."""
    return c.peek('jackDead') == c.symbols['FINISHED'] or c.peek('hold') & c.symbols['LIGHTS'] != 0

def read(path):
    words = ' '.join(l for l in open(path) if not l.startswith(';')).split()
    return [(w.rstrip('0123456789').replace('.', ''), int(w.lstrip('UDLRF.'))) for w in words]

def write(path, inputs, note):
    joined = []
    for keys, n in inputs:
        if joined and joined[-1][0] == keys: joined[-1][1] += n
        else: joined.append([keys, n])
    words = [f"{k or '.'}{n}" for k, n in joined]
    with open(path, 'w') as f:
        f.write(f'; {note}\n')
        for i in range(0, len(words), 16): f.write(' '.join(words[i:i + 16]) + '\n')
