"""Runs every test file at once, each with a time limit. The biggest ones are split into parts."""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = 4
ONE = '''import sys, importlib, traceback
sys.path.insert(0, sys.argv[1]); m = importlib.import_module(sys.argv[2]); bad = 0
for n in [n for n in dir(m) if n.startswith('test_')]:
    try: getattr(m, n)(); print('PASS', sys.argv[2], n)
    except AssertionError as e: bad += 1; print('FAIL', sys.argv[2], n, '-', str(e)[:600])
    except Exception: bad += 1; print('ERROR', sys.argv[2], n); traceback.print_exc(file=sys.stdout)
sys.exit(bad > 0)'''
want = sys.argv[1:]
jobs = []
for f in sorted(os.listdir(HERE)):
    if f.startswith('test_') and f.endswith('.py') and (not want or f[:-3] in want):
        parts = PARTS if f in ('test_sprites.py', 'test_guards_random.py', 'test_play.py', 'test_levels.py') else 1
        for p in range(parts): jobs.append((f[:-3], p, parts))
t = time.time(); running = []
for name, p, parts in jobs:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PART=str(p), PARTS=str(parts))
    running.append((name, p, parts, subprocess.Popen([sys.executable, '-c', ONE, HERE, name], env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)))
bad = 0
for name, p, parts, job in running:
    try: out = job.communicate(timeout=max(1, 240 - (time.time() - t)))[0]
    except subprocess.TimeoutExpired: job.kill(); out = f'FAIL {name} ran out of time\n'
    if job.returncode: bad += 1
    out = '\n'.join(l for l in out.splitlines() if l != 'File open/read error')   # Stella looking for a settings file
    print(out.rstrip() + (f'   [part {p + 1} of {parts}]' if parts > 1 else ''))
print(f"{'FAILED' if bad else 'ALL PASSED'} in {time.time() - t:.0f}s"); sys.exit(bad > 0)
