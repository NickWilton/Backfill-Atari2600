"""The box, in thousandths of an inch. It is as big as the boxes of Atari and Activision: 5.5 by 7.5 by 15/16 inches. One sheet of card, a straight tuck end carton:
back, left spine, front, right spine, and a flap that is glued inside the back. Both lids hang on the front, so nobody sees a cut edge from there.
The picture goes all the way round and runs on past every cut, so a printer can lay it on his own cutting lines."""
import re, struct, zlib
from art import *
from label import DEFS, rivets
from howto import T, F, R, LEVELS, picture
WIDTH, HEIGHT, DEPTH = 5500, 7500, 937.5
TUCK, DUST, GLUE, SPILL = 690, 1300, 625, 250           # how far the flaps reach; SPILL is how far the colour runs past the cut
BACK, LEFT, FRONT, RIGHT, FLAP = 0, WIDTH, WIDTH + DEPTH, 2 * WIDTH + DEPTH, 2 * WIDTH + 2 * DEPTH
TOP, END = DEPTH + TUCK, DEPTH + TUCK + HEIGHT          # the upper and the lower fold
W, H = FLAP + GLUE, END + DEPTH + TUCK
GROUND, BAND = 5000, 80; DEEP = GROUND + 10 * BAND
PALE, LILAC = '#c9bfd8', '#8f8bc4'

# ---- the cutting lines ---------------------------------------------------------------------------
def die():
    """What is cut and what is folded, as two paths."""
    def lid(up):                                        # the upper side from left to right; the lower one is its mirror image
        y = (lambda d: TOP - d) if up else (lambda d: END + d); r = 300; p = []
        p.append(f'L{LEFT} {y(0)}L{LEFT + 60} {y(60)}V{y(420)}L{LEFT + 220} {y(DUST)}H{FRONT - 90}L{FRONT - 25} {y(DUST - 160)}V{y(40)}L{FRONT} {y(0)}')
        a, b = FRONT + 15, RIGHT - 15
        p.append(f'L{a} {y(40)}V{y(DEPTH)}L{a + 25} {y(DEPTH + 30)}V{y(DEPTH + TUCK - r)}Q{a + 25} {y(DEPTH + TUCK)} {a + 25 + r} {y(DEPTH + TUCK)}H{b - 25 - r}Q{b - 25} {y(DEPTH + TUCK)} {b - 25} {y(DEPTH + TUCK - r)}V{y(DEPTH + 30)}L{b} {y(DEPTH)}V{y(40)}L{RIGHT} {y(0)}')
        p.append(f'L{RIGHT + 25} {y(40)}V{y(DUST - 160)}L{RIGHT + 90} {y(DUST)}H{FLAP - 220}L{FLAP - 60} {y(420)}V{y(60)}L{FLAP} {y(0)}'); return ''.join(p)
    cut = f'M{BACK} {TOP}{lid(True)}L{W} {TOP + 200}V{END - 200}L{FLAP} {END}M{BACK} {TOP}V{END}{lid(False)}'
    for y in (TOP - DEPTH, END + DEPTH): cut += f'M{FRONT + 15} {y}H{FRONT + 265}M{RIGHT - 265} {y}H{RIGHT - 15}'    # two short cuts hold the lid shut
    fold = ''.join(f'M{x} {TOP}V{END}' for x in (LEFT, FRONT, RIGHT, FLAP)) + ''.join(f'M{LEFT} {y}H{FLAP}' for y in (TOP, END)) + ''.join(f'M{FRONT + 265} {y}H{RIGHT - 265}' for y in (TOP - DEPTH, END + DEPTH))
    return cut, fold

# ---- the picture ---------------------------------------------------------------------------------
def pipe(x, t, h, joints):
    a, b = '#1b1f49', '#232859'
    return R(x - t / 2, -300, t, h + 300, a) + R(x - t / 2 + t * .16, -300, t * .16, h + 300, b) + ''.join(R(x - t / 2 - 22, y, t + 44, 60, b) for y in joints)
def ledge(a, b, y): return strata(a, b, y, 26)
def around():
    """What goes round all four sides: the dusk, the ground and the dark below it. The places are those of the wrapped sheet, with the top fold at 0."""
    lo, hi = -SPILL, FLAP + 125
    o = R(lo, -SPILL, hi - lo, DEEP + SPILL, 'url(#dusk)') + R(lo, GROUND + 60, hi - lo, HEIGHT + SPILL - GROUND - 60, 'url(#below)')
    return o
def front():
    o = ''; a, b = 1950, 3050; mid = 2500; deep = 640; r = 1750; cy = GROUND - 780
    for x, t, j in ((330, 170, (640, 2050, 4100)), (620, 90, (1500, 3650)), (4870, 200, (900, 2350, 4300)), (4560, 80, (1750, 3900))): o += pipe(x, t, GROUND + 60, j)
    for k, c in ((1, '#1b1f49'), (.9, '#232859'), (.8, '#1b1f49')): o += f'<circle cx="{mid}" cy="{cy}" r="{r * k}" fill="{c}"/>'
    o += rivets(mid, cy, r * .95, 36, 17, '#2d336c') + f'<circle cx="{mid}" cy="{GROUND - 150}" r="1500" fill="url(#fire)"/>'
    o += ladder(4560, 2980, GROUND, 330, step=92, thick=30)
    o += ledge(330, 1560, 2980) + ledge(3560, 4560, 2980) + ledge(4890, 5170, 2980)
    o += stoker(930, 2980, 2.75, 'Heavy', 'down', look=(1, .8)) + stoker(4010, 2980, 2.75, 'Watchman', 'run', look=(-.6, 1), flip=False)
    o += strata(-1, WIDTH + 1, GROUND, BAND, [(a, b, deep)]) + R(a, GROUND, b - a, deep, '#1a0f26') + R(a, GROUND, b - a, deep, 'url(#fire)', 'opacity=".55"')
    o += ember(3330, GROUND, 2.3) + stoker(1070, GROUND, 4.4, 'Hothead', 'run', look=(1, .5)) + stoker(mid, GROUND + deep, 4.7, 'Stoker', 'up', look=(.9, -1)) + jack(3990, GROUND, 4.5, 'run')
    o += ''.join(ember(x, y, q) for x, y, q in ((560, 6420, 2.1), (830, 6690, 1.35), (4900, 6370, 2.2), (4680, 6680, 1.35)))
    o += logo(520, 520, 4460, 1330, 'box', shadow=(20, 20, '#05061a'))
    return o + F(WIDTH / 2, 6900, 'FOR THE ATARI 2600', 150, CREAM, 'middle', 700, 'letter-spacing="24"') + F(WIDTH / 2, 7085, 'NICK WILTON  ·  2026', 105, PALE, 'middle', 500, 'letter-spacing="15"')
def spine(ident, who):
    """Reads from the top down, like a book's"""
    m = DEPTH / 2; long, tall = 2230, 610
    return (strata(-1, DEPTH + 1, GROUND, BAND) + f'<g transform="translate({m + tall / 2} 560) rotate(90)">{logo(0, 0, long, tall, ident)}</g>' + who
            + '<g transform="translate(%s 6650) rotate(90)">%s</g>' % (m, F(0, 38, 'FOR THE ATARI 2600', 106, CREAM, 'middle', 700, 'letter-spacing="9"')))
STORY = ('The old boilerworks has been closed for years, but its', 'embers are still glowing. You are Jack, a salvager with', 'a shovel and a sack. Grab every ember and climb out', 'before the Stokers catch you.')
HOW = ('Dig a hole and a Stoker falls in. Run across him before', 'the hole closes.')
FACTS = (f'{len(LEVELS)} levels', 'For one player with a joystick', 'Saves your best score on a SaveKey or AtariVox')
CREDITS = ('© 2026 Nick Wilton. MIT License. Programmed by Claude.', 'Inspired by Lode Runner.  github.com/NickWilton/Backfill-Atari2600')
LEGAL = ('Atari and Atari 2600 are trademarks of their owner.', 'This game is not made or endorsed by Atari.')
def back():
    x, wide = 500, 4500; o = strata(-SPILL, WIDTH + 1, GROUND, BAND)
    o += ''.join(T(x, 590 + 225 * i, s, 168, CREAM) for i, s in enumerate(STORY)) + ''.join(T(x, 1590 + 225 * i, s, 168, CREAM) for i, s in enumerate(HOW))
    k = 2170
    for i, (name, title) in enumerate((('level20', 'THE BOILERWORKS'), ('level32', 'THE GASWORKS'))):
        a = x + i * (wide - k); o += R(a - 16, 2084, k + 32, k * 590 / 800 + 32, LILAC) + picture(name, a, 2100, k, (80, 64, 800, 590)) + F(a + k / 2, 3890, title, 118, CREAM, 'middle', 700, 'letter-spacing="8"')
    for i, (kind, arms, look) in enumerate((('Stoker', 'down', (1, 0)), ('Hothead', 'run', (1, .5)), ('Watchman', 'down', (1, .4)), ('Heavy', 'down', (-1, 0)))):
        m = x + wide * (i + .5) / 4; o += stoker(m, GROUND, 3.0, kind, arms, look=look) + F(m, GROUND + 1010, kind.upper(), 118, KINDS[kind][0], 'middle')
    for i, s in enumerate(FACTS): o += R(x, 6330 + 200 * i - 74, 64, 64, ORANGE) + T(x + 135, 6330 + 200 * i, s, 155, CREAM)
    return o + ''.join(T(x, 7060 + 172 * i, s, 126, PALE) for i, s in enumerate(CREDITS))
def upper():
    """The lid: read from the front, its lower edge is the fold"""
    tall = 430; y = (DEPTH - tall) / 2; s = tall / 232
    return logo((WIDTH - 1750) / 2, y, 1750, tall, 'lid') + stoker(1180, y + tall, s, 'Stoker', 'run', look=(1, 0)) + jack(WIDTH - 1180, y + tall, tall / 262, 'run')
def lower():
    return (F(300, 455, 'BACKFILL', 200, CREAM, 'start', 700, 'letter-spacing="14"') + F(300, 650, 'FOR THE ATARI 2600', 126, PALE, 'start', 500, 'letter-spacing="10"')
            + ''.join(T(WIDTH - 300, 435 + 190 * i, s, 126, PALE, 'end') for i, s in enumerate(LEGAL)))
def art():
    o = (DEFS[:-7] + f'<linearGradient id="below" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a1c38"/><stop offset=".75" stop-color="{INK}"/></linearGradient></defs>')
    o += R(-SPILL, -SPILL, W + 2 * SPILL, H + 2 * SPILL, '#fff')
    o += f'<g transform="translate(0 {TOP})">{around()}'
    o += f'<svg x="{-SPILL}" y="{-SPILL}" width="{WIDTH + SPILL}" height="{HEIGHT + 2 * SPILL}" viewBox="{-SPILL} {-SPILL} {WIDTH + SPILL} {HEIGHT + 2 * SPILL}">{back()}</svg>'
    o += f'<g transform="translate({LEFT} 0)">{spine("lft", stoker(DEPTH / 2, GROUND, 2.9, "Stoker", "down", look=(1, 0)))}</g>'
    o += f'<g transform="translate({RIGHT} 0)">{spine("rgt", stoker(DEPTH / 2, GROUND, 2.9, "Watchman", "down", look=(-1, 0)))}{strata(DEPTH, DEPTH + 125, GROUND, BAND)}</g>'
    o += f'<svg x="{FRONT}" y="{-SPILL}" width="{WIDTH}" height="{HEIGHT + 2 * SPILL}" viewBox="0 {-SPILL} {WIDTH} {HEIGHT + 2 * SPILL}">{front()}</svg></g>'
    for y, h in ((-SPILL, TOP + SPILL), (END, H - END + SPILL)): o += R(LEFT - SPILL, y, FLAP - LEFT + 2 * SPILL, h, INK)
    return o + f'<g transform="translate({FRONT} {TOP - DEPTH})">{upper()}</g><g transform="translate({FRONT} {END})">{lower()}</g>'
def lines():
    cut, fold = die(); m = TOP + HEIGHT / 2
    return (f'<path d="{fold}" fill="none" stroke="#00a0e0" stroke-width="14" stroke-dasharray="90 60"/><path d="{cut}" fill="none" stroke="#e5007d" stroke-width="14"/>'
            f'<g transform="translate({FLAP + GLUE / 2 + 40} {m}) rotate(90)">{F(0, 0, "GLUE. NO INK HERE", 130, "#888", "middle")}</g>')
def sheet(o): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-SPILL} {-SPILL} {W + 2 * SPILL} {H + 2 * SPILL}">{o}</svg>'
SIZE = (W + 2 * SPILL) / 1000, (H + 2 * SPILL) / 1000

# ---- on paper ------------------------------------------------------------------------------------
# Ink turns bright purple and pink into grey. These are the strongest inks that come near: the colour on the screen, and what the inks (cyan, magenta, yellow) look like
PAPER = {'#a052d0': '#8a4d8e', '#7d2fae': '#61327e', '#4350c4': '#2b5293', '#5b78dc': '#5376ad', '#7fdcf2': '#80cde8', '#f2a0ea': '#dd8fb3', '#c659b3': '#b7508f', '#9cf09a': '#8bc583', '#7fe8c0': '#7bc3aa', '#6fd3f5': '#61c4e4'}
def paper(o):
    for a, b in PAPER.items(): o = o.replace(a, b)
    return o
def pdf(path, content, extra='', data=b''):
    """A PDF of one page as big as the sheet, written by hand: Chrome only knows the colours of screens"""
    w, h = (round(s * 72, 2) for s in SIZE); c = SPILL * .072; content = content.encode()
    parts = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Kids[3 0 R]/Count 1>>',
             f'<</Type/Page/Parent 2 0 R/MediaBox[0 0 {w} {h}]/BleedBox[0 0 {w} {h}]/TrimBox[{c} {c} {w - c:g} {h - c:g}]/Contents 4 0 R/Resources<<{extra}>>>>'.encode(),
             b'<</Length %d>>stream\n%s\nendstream' % (len(content), content), b'<</Title(Backfill: box)>>'] + ([data] if data else [])
    o, at = b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n', []
    for n, p in enumerate(parts): at.append(len(o)); o += b'%d 0 obj\n%s\nendobj\n' % (n + 1, p)
    x = len(o); o += b'xref\n0 %d\n0000000000 65535 f \n' % (len(parts) + 1) + b''.join(b'%010d 00000 n \n' % a for a in at)
    open(path, 'wb').write(o + b'trailer<</Size %d/Root 1 0 R/Info 5 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (len(parts) + 1, x))
def picture_pdf(tiff, path, most=300):
    """The picture in four inks, out of the TIFF that sips made. Gives back the most ink in one place, in per cent"""
    b = open(tiff, 'rb').read(); e = '<' if b[:2] == b'II' else '>'; at = struct.unpack(e + 'I', b[4:8])[0]; t = {}
    for i in range(struct.unpack(e + 'H', b[at:at + 2])[0]):
        tag, kind, n = struct.unpack(e + 'HHI', b[at + 2 + 12 * i:at + 10 + 12 * i]); v = b[at + 10 + 12 * i:at + 14 + 12 * i]; k = {3: 'H', 4: 'I'}.get(kind)
        if k: size = struct.calcsize(k) * n; t[tag] = struct.unpack(e + k * n, v[:size] if size <= 4 else b[struct.unpack(e + 'I', v)[0]:][:size])
    w, h = t[256][0], t[257][0]; assert t[259] == (1,) and t[262] == (5,) and t[258] == (8,) * 4, 'not a plain TIFF in four inks'
    d = b''.join(b[a:a + n] for a, n in zip(t[273], t[279])); assert len(d) == w * h * 4
    ink = max(sum(q) for q in set(struct.iter_unpack('4B', d))) / 2.55; assert ink <= most, f'too much ink: {ink:.0f}%'
    z = zlib.compress(d, 9); pw, ph = (s * 72 for s in SIZE)
    pdf(path, f'q {pw:.3f} 0 0 {ph:.3f} 0 0 cm /I Do Q', '/XObject<</I 6 0 R>>', b'<</Type/XObject/Subtype/Image/Width %d/Height %d/ColorSpace/DeviceCMYK/BitsPerComponent 8/Filter/FlateDecode/Length %d>>stream\n%s\nendstream' % (w, h, len(z), z)); return ink
def die_pdf(path):
    """The cutting lines on a page of the same size: cut, fold and glue are colours of their own, as printers want them"""
    def ops(d):
        o, x, y = '', 0, 0; P = lambda x, y: f'{(x + SPILL) * .072:.3f} {(H + SPILL - y) * .072:.3f}'
        for c, a in re.findall(r'([MLHVQZ])([^MLHVQZ]*)', d):
            n = [float(v) for v in a.split()]
            if c == 'H': n = [n[0], y]
            if c == 'V': n = [x, n[0]]
            if c == 'Q': a, b, u, v = n; o += f'{P(x + (a - x) * 2 / 3, y + (b - y) * 2 / 3)} {P(u + (a - u) * 2 / 3, v + (b - v) * 2 / 3)} {P(u, v)} c\n'; x, y = u, v; continue
            x, y = n; o += f'{P(x, y)} {"m" if c == "M" else "l"}\n'
        return o
    cut, fold = die(); flap = f'M{FLAP + 125} {TOP + 40}L{W} {TOP + 200}L{W} {END - 200}L{FLAP + 125} {END - 40}'
    hatch = ''.join(f'M{FLAP} {y}L{W} {y - GLUE}' for y in range(int(TOP), int(END + GLUE), 150))
    spot = lambda n, c: f'/{n}[/Separation/{n}/DeviceCMYK<</FunctionType 2/Domain[0 1]/C0[0 0 0 0]/C1[{c}]/N 1>>]'
    pdf(path, f'/G gs 1 w\nq {ops(flap)}h W n /Glue CS 1 SCN {ops(hatch)}S Q\n/Fold CS 1 SCN [6 4] 0 d {ops(fold)}S\n/Cut CS 1 SCN [] 0 d {ops(cut)}S', f'/ExtGState<</G<</OP true/op true/OPM 1>>>>/ColorSpace<<{spot("Cut", "0 1 0 0")}{spot("Fold", "1 0 0 0")}{spot("Glue", "0 0 0 .4")}>>')
def folded(picture, k=116, views=((470, 500, 30), (1140, 500, 154))):
    """Two of the boxes as they stand on a shelf. k is how many dots make an inch"""
    sides = {'front': (FRONT, TOP, WIDTH, HEIGHT, 'translateZ(%gpx)', DEPTH), 'rear': (BACK, TOP, WIDTH, HEIGHT, 'rotateY(180deg) translateZ(%gpx)', DEPTH), 'left': (LEFT, TOP, DEPTH, HEIGHT, 'rotateY(-90deg) translateZ(%gpx)', WIDTH),
             'right': (RIGHT, TOP, DEPTH, HEIGHT, 'rotateY(90deg) translateZ(%gpx)', WIDTH), 'lid': (FRONT, TOP - DEPTH, WIDTH, DEPTH, 'rotateX(90deg) translateZ(%gpx)', HEIGHT), 'under': (FRONT, END, WIDTH, DEPTH, 'rotateX(-90deg) translateZ(%gpx)', HEIGHT)}
    px = lambda v: v * k / 1000; css = f'.b{{position:absolute;transform-style:preserve-3d;width:0;height:0}}.b div{{position:absolute;background:url({picture});background-size:{SIZE[0] * k}px {SIZE[1] * k}px;backface-visibility:hidden}}'
    for n, (x, y, w, h, turn, deep) in sides.items():
        css += f'.{n}{{left:{-px(w) / 2}px;top:{-px(h) / 2}px;width:{px(w)}px;height:{px(h)}px;background-position:{-px(x + SPILL)}px {-px(y + SPILL)}px!important;transform:{turn % (px(deep) / 2)}}}'
    css += '.left,.right{filter:brightness(.8)}.lid{filter:brightness(1.25)}'; faces = ''.join(f'<div class="{n}"></div>' for n in sides)
    def one(x, y, turn, tip=-13): return f'<div class="b" style="left:{x}px;top:{y}px;transform:rotateX({tip}deg) rotateY({turn}deg)">{faces}</div>'
    shade = lambda x, w: f'<i style="position:absolute;left:{x - w / 2}px;top:900px;width:{w}px;height:90px;border-radius:50%;background:radial-gradient(closest-side,rgba(13,15,38,.55),rgba(13,15,38,0))"></i>'
    return (f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}body{{width:1600px;height:1040px;overflow:hidden;position:relative;background:linear-gradient(#fff3dc,#f3dfbd)}}.s{{position:absolute;inset:0;perspective:4600px;perspective-origin:50% 42%}}{css}</style>'
            f'{"".join(shade(v[0], 880) for v in views)}<div class="s">{"".join(one(*v) for v in views)}</div>')
