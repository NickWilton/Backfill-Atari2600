"""The printed instructions, a booklet of 8 pages, 5 by 7 inches. Short, like those of the 1980s: every page costs money. MANUAL.md has the details."""
import base64, os
from art import *
from label import scene, DEFS, works
W, H = 5250, 7250
SCREENS = os.environ.get('SCREENS', 'build/print')       # the picture of level 1, see export.py
def svg(o, x=0, y=0, w=W, h=H, cls='', box=None): return f'<svg class="{cls}" style="left:{x / 1000}in;top:{y / 1000}in;width:{w / 1000}in;height:{h / 1000}in" viewBox="{box or f"0 0 {w} {h}"}" xmlns="http://www.w3.org/2000/svg">{o}</svg>'
def box(html, x, y, w, cls='', h=None): return f'<div class="box {cls}" style="left:{x / 1000}in;top:{y / 1000}in;width:{w / 1000}in;{f"height:{h / 1000}in;" if h else ""}">{html}</div>'
L, WIDE = 575, 4100                                     # the text's left edge and width, bleed included
FLOOR = 6620
def footer(n, extra=''):
    """The ground runs through the whole booklet; the page number lies in a hole."""
    a = 575 if n % 2 == 0 else W - 575 - 330; b = a + 330
    return svg(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="{INK}"/>' + strata(-50, W + 50, FLOOR, 38, [(a, b, 190)]) + f'<rect x="{a}" y="{FLOOR}" width="{b - a}" height="190" fill="{INK}"/>'
               f'<text x="{(a + b) / 2}" y="{FLOOR + 146}" text-anchor="middle" font-family="Futura" font-weight="700" font-size="140" fill="{CREAM}">{n}</text>' + extra)
def page(n, title, body, extra='', dark=False): return f'<section class="page{" dark" if dark else ""}"><div class="sheet">{footer(n, extra)}{box(f"<h1>{title}</h1>", L, 520, WIDE)}{body}</div></section>'

def screen():
    """Level 1 with everything named. Places are pixels of the picture; the part shown is 720 by 530 from 120, 85."""
    k, top = 4100 / 720, 330; X, Y = lambda x: (x - 120) * k, lambda y: top + (y - 85) * k; low = Y(615)
    o = (f'<svg x="0" y="{top}" width="4100" height="{530 * k}" viewBox="120 85 720 530"><rect x="0" y="0" width="960" height="684"/><image x="0" y="0" width="960" height="684" style="image-rendering:pixelated" '
         f'href="data:image/png;base64,{base64.b64encode(open(f"{SCREENS}/level01.png", "rb").read()).decode()}"/></svg>')
    def name(text, points, at=None, above=True):
        x = X(points[0][0]); edge = top if above else low; y0 = top - 90 if above else low + 90
        way = f'M{x} {edge}' + ''.join(f'L{X(a)} {Y(b)}' for a, b in points); a, b = points[-1]
        return (f'<path d="{way}" fill="none" stroke="#fff" stroke-width="13"/><circle cx="{X(a)}" cy="{Y(b)}" r="24" fill="#fff"/><path d="M{x} {y0}V{edge}" stroke="{INK}" stroke-width="13"/>'
                f'<text x="{x if at is None else at}" y="{top - 125 if above else low + 190}" text-anchor="{"middle" if at is None else "start" if at < 2000 else "end"}" font-family="Futura" font-weight="700" font-size="122" fill="{INK}">{text}</text>')
    o += name('BRICK', [(180, 128)]) + name('LADDER', [(300, 150)]) + name('ROPE', [(480, 200)]) + name('EMBER', [(660, 104)]) + name('STOKER', [(800, 358), (780, 358)], 4100)
    o += name('JACK', [(132, 503), (162, 503)], 0, False) + name('LEVEL', [(370, 602)], None, False) + name('SCORE', [(490, 602)], None, False) + name('LIVES', [(598, 602)], None, False) + name('BEDROCK', [(745, 553)], None, False)
    h = low + 230; return f'<svg style="display:block;width:4.1in;height:{h / 1000:.3f}in" viewBox="0 0 4100 {h:.0f}" xmlns="http://www.w3.org/2000/svg">{o}</svg>'

def panel(n):
    w, h, f = 1290, 1350, 830; hole = (560, 900) if n < 3 else None
    o = DEFS.replace('id="', f'id="p{n}').replace('url(#', f'url(#p{n}') + f'<rect width="{w}" height="{h}" fill="#1d1a45"/>' + strata(-30, w + 30, f, 30, [(560, 900, 235)] if hole else [])
    if hole: o += f'<rect x="560" y="{f}" width="340" height="235" fill="#140c20"/>'
    if n == 1: o += jack(330, f, 1.55, 'dig') + stoker(1130, f, 1.25, 'Stoker', 'run', look=(-1, 0), flip=True)
    if n == 2: o += stoker(730, f + 235, 1.42, 'Stoker', 'up', look=(-.9, -1)) + jack(270, f, 1.55, 'run')
    if n == 3: o += jack(330, f, 1.55, 'run') + f'<text x="790" y="500" text-anchor="middle" font-family="Futura" font-weight="700" font-size="250" fill="{GOLD}">50</text>' + ''.join(f'<path transform="translate(790 {f - 60}) rotate({q})" d="M-9 -60L0 -150L9 -60Z" fill="{ORANGE}"/>' for q in (-70, -42, -14, 14, 42, 70))
    return f'<svg class="panel" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{o}</svg>'

def stick():
    c, t = 1640, 800
    a = lambda q, x, y: f'<path transform="translate({x} {y}) rotate({q})" d="M0 -88L78 10H32V78H-32V10H-78Z" fill="#7d2fae"/>'
    txt = lambda x, y, s, anchor='middle', size=112, w=700, fill=INK: f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Avenir Next" font-weight="{w}" font-size="{size}" fill="{fill}">{s}</text>'
    o = f'<g transform="translate({c + 650} {t})"><rect x="-430" y="-430" width="860" height="860" rx="110" fill="#23233f"/><rect x="-395" y="-395" width="790" height="790" rx="90" fill="#34345a"/><circle r="265" fill="#1a1a30"/><circle r="205" fill="#2b2b4d"/><circle r="130" fill="#14142a"/><circle r="92" fill="#3c3c66"/><circle cx="-24" cy="-28" r="30" fill="#6b6b9c"/><circle cx="-292" cy="-292" r="82" fill="#8e1a1e"/><circle cx="-292" cy="-300" r="68" fill="#e04a3f"/></g>'
    o += a(0, c + 650, 235) + a(180, c + 650, t + 565) + a(-90, c + 85, t) + a(90, c + 1215, t)
    o += txt(c + 650, 95, 'Climb up') + txt(c + 650, t + 780, 'Climb down, drop from rope') + txt(c - 60, t - 12, 'Run left', 'end') + txt(c + 1360, t - 12, 'Run right', 'start')
    o += f'<path d="M{c - 40} 350H{c + 60}L{c + 265} 480" stroke="#e04a3f" stroke-width="16" fill="none"/>' + txt(c - 80, 330, 'Button: dig in front', 'end', 112, 700, '#b0302a') + txt(c - 80, 450, 'Down + button: dig behind', 'end', 112, 700, '#b0302a')
    return f'<svg class="stick" viewBox="0 0 4100 1640" xmlns="http://www.w3.org/2000/svg">{o}</svg>'

def card(kind, text, arms, look=(1, 0)):
    c = KINDS[kind]
    return f'<div class="card" style="--c:{c[2]}"><svg viewBox="0 0 300 260" xmlns="http://www.w3.org/2000/svg">{stoker(150, 252, 1.02, kind, arms, look)}</svg><div><h2>{kind.upper()}</h2><p>{text}</p></div></div>'

def cover():
    f = 4250; o = scene(W, H, f, (1950, 2900), 95, 640, 4.35, 1085, 3830) + ember(3200, f, 2.2) + ''.join(ember(x, y, q) for x, y, q in ((480, 5650, 2), (720, 5930, 1.3), (4620, 5600, 2.1), (4420, 5950, 1.3)))
    o += logo(560, 640, 4130, 1230, ident='cov', shadow=(24, 24, '#05061a'))
    o += f'<text x="{W / 2}" y="6620" text-anchor="middle" font-family="Futura" font-weight="700" font-size="135" letter-spacing="22" fill="{CREAM}">GAME INSTRUCTIONS</text><text x="{W / 2}" y="6800" text-anchor="middle" font-family="Futura" font-weight="500" font-size="100" letter-spacing="13" fill="#c9bfd8">FOR THE ATARI 2600</text>'
    return f'<section class="page dark"><div class="sheet">{svg(o)}</div></section>'
def back():
    f = 5150; o = DEFS.replace('id="', 'id="b').replace('url(#', 'url(#b') + f'<rect width="{W}" height="{H}" fill="#201e50"/><rect y="{f}" width="{W}" height="{H - f}" fill="{INK}"/>' + strata(-50, W + 50, f, 95, [(1950, 2900, 640)]) + f'<rect x="1950" y="{f}" width="950" height="640" fill="#140c20"/>'
    o += jack(3750, f, 3.4, 'dig', flip=True) + ember(2230, f + 640, 2.2) + ember(2560, f + 640, 2.7) + logo(1475, 640, 2300, 640, 'bk')
    t = box('''<p><b>© 2026 Nick Wilton. MIT License.</b></p><p>Inspired by Lode Runner.<br>Programmed by Claude.</p><p>github.com/NickWilton/Backfill-Atari2600</p>
<p class="small">Atari and Atari 2600 are trademarks of their owner.<br>This game is not made or endorsed by Atari.</p>''', 825, 1700, 3600, 'credits')
    return f'<section class="page dark"><div class="sheet">{svg(o)}{t}</div></section>'

pages = [cover()]
pages.append(page(2, 'THE STORY', box('''<p>The old boilerworks has been closed for years, but its embers are still glowing. You are Jack, a salvager with a shovel and a sack. Grab every ember and climb out before the Stokers catch you.</p>
<h2>OBJECT OF THE GAME</h2><p>Collect all the embers on the screen. When you pick up the last one, an exit ladder appears. Climb it off the top of the screen to reach the next level. There are 35 levels.</p>
<p>You start with three lives. You lose a life when a Stoker catches you, or when a hole closes on you.</p>''', L, 1400, WIDE), jack(1650, FLOOR, 4.6, 'run') + stoker(3750, FLOOR, 4.0, 'Watchman', 'run', look=(-1, 0)) + ember(2760, FLOOR, 2.2)))
pages.append(page(3, 'GETTING STARTED', box('''<ol><li>Turn the console off and insert the cartridge.</li><li>Plug a joystick into the left controller port.</li><li>Set both difficulty switches to B.</li><li>Turn the console on.</li><li>Press the fire button to skip the credits. Press it again to start.</li></ol><p>The action begins when you move the joystick.</p>
<h2>CONSOLE SWITCHES</h2><table><tr><th>Game Reset</th><td>Starts a new game.</td></tr><tr><th>Game Select</th><td>Chooses the starting level: 1, 5, 9, 13, 17, 21, 25, 29 or 33. During a game, returns to the title.</td></tr>
<tr><th>Left Difficulty</th><td>B: normal<br>A: fast Stokers</td></tr><tr><th>Right Difficulty</th><td>B: music on<br>A: music off</td></tr><tr><th>TV Type</th><td>Colour: play<br>B/W: pause</td></tr></table>''', L, 1400, WIDE)))
pages.append(page(4, 'CONTROLS', box(stick() + f'''<h2 style="margin-top:.16in">DIGGING</h2>
<div class="panels"><figure>{panel(1)}<figcaption>Dig a hole.</figcaption></figure><figure>{panel(2)}<figcaption>A Stoker falls in.</figcaption></figure><figure>{panel(3)}<figcaption>The hole closes.</figcaption></figure></div>
<p>Holes close after five seconds. You can walk over a trapped Stoker. If the hole closes on him, a new Stoker enters at the top of the screen.</p><p>You cannot dig below an ember, a ladder or a rope.</p>''', L, 1330, WIDE)))
pages.append(page(5, 'THE SCREEN', box(screen() + '''<p style="margin-top:.14in"><b>Bedrock</b> cannot be dug.</p><p><b>Loose plates</b> look like brick, but are slightly thinner. Everyone falls through them.</p><p>Jack can fall any distance without harm.</p>''', L, 1330, WIDE)))
pages.append(page(6, 'THE STOKERS', box(card('Stoker', 'Slower than Jack.', 'down') + card('Hothead', 'Fast on the flat. Slow on ladders.', 'run') + card('Watchman', 'Patrols one floor. Charges when you step on it.', 'down', (1, .4)) + card('Heavy', 'Slow. Climbs out of a hole in one second.', 'down', (-1, 0))
    + '<p style="margin-top:.02in">Stokers and Hotheads pick up embers, and then their bellies glow. Trap one and he drops the ember.</p>', L, 1400, WIDE)))
pages.append(page(7, 'SCORING', box('''<table class="points"><tr><th>Ember</th><td>25</td></tr><tr><th>Stoker destroyed</th><td>50</td></tr><tr><th>Level completed</th><td>250</td></tr></table>
<p>You earn an extra life every four levels. After level 35 the game starts over with faster Stokers.</p>
<h2>SAVING YOUR BEST SCORE</h2><p>Plug a SaveKey or AtariVox into the right controller port before you turn the console on. Only games that start on level 1 count.</p>
<h2>HINTS</h2><ul><li>Study the level before you move.</li><li>Take a ladder to escape a Hothead.</li><li>Climb a short ladder and a Watchman walks past below you.</li><li>To dig through two layers of brick, make the top hole two bricks wide.</li></ul>''', L, 1400, WIDE)))
pages.append(back())
CSS = '''@page{size:%sin %sin;margin:0}*{box-sizing:border-box;margin:0;padding:0}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:"Avenir Next";font-weight:500;font-size:10.2pt;line-height:1.42;color:#0d0f26;background:#fff}
.page{position:relative;overflow:hidden;width:%sin;height:%sin;break-after:page;background:#fff}.page:last-child{break-after:auto}.sheet{position:absolute;left:-%sin;top:-%sin;width:5.25in;height:7.25in}
.sheet>svg,.box{position:absolute}.box p{margin-bottom:.085in}h1{font-family:"Futura";font-stretch:condensed;font-weight:800;font-size:34pt;line-height:.98;color:#4350c4;letter-spacing:-.2pt}
h2{font-family:"Futura";font-weight:700;font-size:11.5pt;line-height:1.2;color:#b8421d;margin:.13in 0 .035in}.lead{font-size:12.4pt;line-height:1.36;font-weight:600;margin-bottom:.12in!important}
ul{list-style:square;padding-left:.17in}li::marker{color:#7d2fae}ol{padding-left:.24in;margin-bottom:.1in}li{margin-bottom:.045in}ol li::marker{font-family:"Futura";font-weight:700;color:#7d2fae}
table{border-collapse:collapse;width:100%%}th{text-align:left;font-weight:700;vertical-align:top}table th,table td{padding:.042in .05in .042in 0;border-top:1.2pt solid #d9d3ea;vertical-align:top}table th{width:1.18in;color:#4350c4}
.stick{width:4.1in;height:1.64in;display:block}.panels{display:flex;gap:.115in;margin:.04in 0 .13in}.panels figure{flex:1}.panel{width:100%%;display:block;border-radius:.05in}figcaption{font-size:9pt;font-weight:600;line-height:1.3;margin-top:.05in}
.card{display:flex;gap:.16in;align-items:center;margin-bottom:.13in;border-left:.07in solid var(--c);padding-left:.12in}.card svg{width:1.18in;flex:none}.card h2{margin:0;color:var(--c);font-size:15pt}.card p{margin:0}
.points th{width:auto!important;color:#0d0f26!important;font-size:11pt}.points td{text-align:right;font-family:"Futura";font-weight:700;font-size:15pt;color:#7d2fae;padding-top:.02in;padding-bottom:.02in}.points{margin-bottom:.1in}.credits{color:#fff3dc;font-size:10pt;text-align:center}.credits p{margin-bottom:.15in}.credits .small{font-size:8pt;color:#cfc8e6}'''
def html(bleed):
    w, h, off = (5.25, 7.25, 0) if bleed else (5, 7, .125)
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Backfill: game instructions</title><style>{CSS % (w, h, w, h, off, off)}</style><body>{"".join(pages)}</body></html>'
