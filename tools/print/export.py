"""make print: writes the box, the labels, the manual and the booklet on how the game works as files for the printer, into print/. Needs Google Chrome, qpdf, and the fonts of a Mac."""
import os, re, struct, subprocess, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT, TMP = ROOT + '/print', ROOT + '/build/print'
for d in (OUT, TMP): os.makedirs(d, exist_ok=True)
SHOT = '''import sys; sys.path[:0] = ['tests', 'tools/harness', 'tools']
from core import png
from test_game import game, frames
n = int(sys.argv[1]); c = game(n); frames(c, 40); png(c.screen(), sys.argv[2])'''
# a level after so many frames of its recording. In level 20 all four Stokers have booked their rows by then: BOOKED in howto.py says which
LATER = '''import sys; sys.path[:0] = ['tools/harness']
import replay; from core import png
level, left = int(sys.argv[1]), int(sys.argv[2]); c = replay.begin(level)
for keys, n in replay.read(replay.keys_path(level)):
    c.joy(keys); c.frame(min(n, left)); left -= min(n, left)
    if not left: break
print([(c.peek('guardLo', i), c.peek('guardHi', i)) for i in range(4)]); png(c.screen(), sys.argv[3])'''
shots = [subprocess.Popen([sys.executable, '-c', *a], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for a in ((SHOT, '1', f'{TMP}/level01.png'), (LATER, '20', '300', f'{TMP}/level20.png'), (LATER, '32', '800', f'{TMP}/level32.png'))]
said = [s.communicate()[0] for s in shots]; assert not any(s.returncode for s in shots)
os.environ['SCREENS'] = TMP
from label import main_label, end_label, svg
import box, howto, manual
assert str([b[:2] for b in howto.BOOKED]) in said[1], 'the picture on page 8 of the booklet has changed: ' + said[1]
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
BOOKS = ('backfill-manual', manual), ('backfill-how-it-works', howto)
for name, book, bleed in [(n + '-print' * b, m, b) for n, m in BOOKS for b in (False, True)]:
    t = f'{TMP}/{name}.html'; open(t, 'w').write(book.html(bleed)); jobs.append(subprocess.Popen([HERE + '/pdf.sh', t, f'{OUT}/{name}.pdf']))
# the box: in the screen's colours for the picture of it, and in those of ink for the printer
def sheet(name, o, pw):
    ph = round(pw * box.SIZE[1] / box.SIZE[0]); open(f'{TMP}/{name}.svg', 'w').write(box.sheet(o).replace('<svg ', f'<svg width="{pw}" height="{ph}" ', 1))
    return subprocess.Popen([HERE + '/shoot.sh', f'{TMP}/{name}.svg', f'{TMP}/{name}.png', str(pw), str(ph)])
jobs += [sheet('box', box.art(), 4200), sheet('box-paper', box.paper(box.art()), 8400)]      # 8400 dots are 14 inches: 600 dpi
for j in jobs: assert j.wait() == 0
for n in ('main', 'end'): dpi(f'{OUT}/backfill-label-{n}.png')
for name, _ in BOOKS: boxes(f'{OUT}/{name}-print.pdf', 378, 522, 9)
boxes(f'{OUT}/backfill-label-main.pdf', 216, 261, 9); boxes(f'{OUT}/backfill-label-end.pdf', 216, 58.5, 9)
quiet = lambda *a: subprocess.run(a, check=True, stdout=subprocess.DEVNULL)
quiet('sips', '-s', 'format', 'tiff', '--matchTo', '/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc', f'{TMP}/box-paper.png', '--out', f'{TMP}/box-paper.tif')
box.picture_pdf(f'{TMP}/box-paper.tif', f'{OUT}/backfill-box.pdf'); os.remove(f'{TMP}/box-paper.tif'); box.die_pdf(f'{OUT}/backfill-box-die.pdf')
open(f'{TMP}/folded.html', 'w').write(box.folded('box.png')); run(HERE + '/shoot.sh', f'{TMP}/folded.html', f'{TMP}/folded.png', '1600', '1040')
quiet('sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '90', f'{TMP}/folded.png', '--out', f'{ROOT}/docs/images/box.jpg')
