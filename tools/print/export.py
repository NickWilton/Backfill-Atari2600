"""make print: writes the labels and the manual as files for the printer, into print/. Needs Google Chrome, qpdf, and the fonts of a Mac."""
import os, re, struct, subprocess, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT, TMP = ROOT + '/print', ROOT + '/build/print'
for d in (OUT, TMP): os.makedirs(d, exist_ok=True)
SHOT = '''import sys; sys.path[:0] = ['tests', 'tools/harness', 'tools']
from core import png
from test_game import game, frames
n = int(sys.argv[1]); c = game(n); frames(c, 40); png(c.screen(), sys.argv[2])'''
for s in [subprocess.Popen([sys.executable, '-c', SHOT, str(n), f'{TMP}/level{n:02d}.png'], cwd=ROOT, stdout=subprocess.DEVNULL) for n in (1,)]: assert s.wait() == 0
os.environ['SCREENS'] = TMP
from label import main_label, end_label, svg
import manual
def run(*a): subprocess.run(a, check=True)
def dpi(path, d=600):
    b = open(path, 'rb').read(); n = round(d / .0254); c = b'pHYs' + struct.pack('>IIB', n, n, 1); b = re.sub(rb'\x00\x00\x00\x09pHYs.{13}', b'', b, flags=re.S)
    open(path, 'wb').write(b[:33] + struct.pack('>I', 9) + c + struct.pack('>I', zlib.crc32(c)) + b[33:])
def boxes(path, w, h, cut):
    """Tells the printer where the page is cut."""
    q = path + '.qdf'; run('qpdf', '--qdf', '--object-streams=disable', path, q); b = open(q, 'rb').read()
    def exact(m):                # the page is a quarter of an inch too big all round, or it is right already
        low = float(m[2]) - h - 18 if float(m[1]) > w + 1 else 0; left = 18 if low else 0; r = lambda d: f'[ {left + d:g} {low + d:g} {left + w - d:g} {low + h - d:g} ]'
        return f'/BleedBox {r(0)}\n  /CropBox {r(0)}\n  /MediaBox {r(0)}\n  /TrimBox {r(cut)}'.encode()
    b, n = re.subn(rb'/MediaBox \[\s+0\s+0\s+([\d.]+)\s+([\d.]+)\s+\]', exact, b); assert n; open(q, 'wb').write(b)
    fixed = subprocess.run(['fix-qdf', q], stdout=subprocess.PIPE, check=True).stdout; open(q, 'wb').write(fixed); run('qpdf', q, path); os.remove(q)
jobs = []
for name, label, pw, ph in (('main', main_label(), 1800, 2175), ('end', end_label(), 1800, 488)):
    s = f'{TMP}/{name}.svg'; open(s, 'w').write(svg(label, pw, ph)); jobs.append(subprocess.Popen([HERE + '/shoot.sh', s, f'{OUT}/backfill-label-{name}.png', str(pw), str(ph)]))
    # the PDF: on a page that is a quarter of an inch bigger all round, so that Chrome's rounding never shows. The drawings run on past their edges
    w, h, o = label; t = f'{TMP}/{name}.html'; pw, ph = w / 1000 + .5, h / 1000 + .5
    open(t, 'w').write(f'<!doctype html><title>Backfill: {name} label</title><style>@page{{size:{pw}in {ph}in;margin:0}}*{{margin:0}}html{{-webkit-print-color-adjust:exact}}body{{height:{ph - .02}in;overflow:hidden}}svg{{display:block;width:{pw}in;height:{ph}in}}</style>'
                       f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-250 -250 {w + 500} {h + 500}">{o}</svg>')
    jobs.append(subprocess.Popen([HERE + '/pdf.sh', t, f'{OUT}/backfill-label-{name}.pdf']))
for name, bleed in (('backfill-manual', False), ('backfill-manual-print', True)):
    t = f'{TMP}/{name}.html'; open(t, 'w').write(manual.html(bleed)); jobs.append(subprocess.Popen([HERE + '/pdf.sh', t, f'{OUT}/{name}.pdf']))
for j in jobs: assert j.wait() == 0
for n in ('main', 'end'): dpi(f'{OUT}/backfill-label-{n}.png')
boxes(f'{OUT}/backfill-manual-print.pdf', 378, 522, 9); boxes(f'{OUT}/backfill-label-main.pdf', 216, 261, 9); boxes(f'{OUT}/backfill-label-end.pdf', 216, 58.5, 9)
