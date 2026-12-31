"""The two labels for the cartridge, in thousandths of an inch: 3 by 3.625 and 3 by 0.8125 inches with an eighth of an inch all round that is cut off."""
import math
from art import *
FONT = "font-family=\"Futura\" font-weight=\"700\""
def rivets(cx, cy, r, n, size, colour): return ''.join(f'<circle cx="{cx + r * math.cos(i * 2 * math.pi / n):.1f}" cy="{cy + r * math.sin(i * 2 * math.pi / n):.1f}" r="{size}" fill="{colour}"/>' for i in range(n))
def gauge(x, y, r, turn, c1, c2, needle=ORANGE):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c1}"/><circle cx="{x}" cy="{y}" r="{r * .78}" fill="{c2}"/>' + ''.join(f'<rect x="{x - 4}" y="{y - r * .72}" width="8" height="{r * .16}" fill="{c1}" transform="rotate({q} {x} {y})"/>' for q in range(-120, 121, 30))
            + f'<path d="M{x - 7} {y}L{x} {y - r * .62}L{x + 7} {y}Z" fill="{needle}" transform="rotate({turn} {x} {y})"/><circle cx="{x}" cy="{y}" r="{r * .11}" fill="{c1}"/>')
def works(w, h, floor, cx, r):
    """The boilerworks behind it all, dark on dark."""
    a, b, c = '#1b1f49', '#232859', '#2d336c'
    o = f'<rect x="-50" y="-50" width="{w + 100}" height="{h + 100}" fill="{INK}"/><rect x="-50" y="-50" width="{w + 100}" height="{floor + 60}" fill="url(#dusk)"/>'
    for x, t in ((230, 90), (400, 50), (w - 300, 110), (w - 480, 46)): o += f'<rect x="{x - t / 2}" y="-50" width="{t}" height="{floor + 60}" fill="{a}"/><rect x="{x - t / 2 + t * .16}" y="-50" width="{t * .16}" height="{floor + 60}" fill="{b}"/>' + ''.join(f'<rect x="{x - t / 2 - 14}" y="{y}" width="{t + 28}" height="34" fill="{b}"/>' for y in range(380 + (x * 7) % 260, floor, 560))
    o += f'<circle cx="{cx}" cy="{floor - r * .42}" r="{r}" fill="{a}"/><circle cx="{cx}" cy="{floor - r * .42}" r="{r * .9}" fill="{b}"/><circle cx="{cx}" cy="{floor - r * .42}" r="{r * .8}" fill="{a}"/>' + rivets(cx, floor - r * .42, r * .95, 30, 11, c)
    return o + f'<circle cx="{cx}" cy="{floor - r * .1}" r="{r * .72}" fill="url(#fire)"/>'
DEFS = (f'<defs><linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".6" stop-color="#1a1840"/><stop offset="1" stop-color="#43204f"/></linearGradient>'
        f'<radialGradient id="fire"><stop offset="0" stop-color="#ffb04a" stop-opacity=".95"/><stop offset=".45" stop-color="#e8622f" stop-opacity=".6"/><stop offset="1" stop-color="#c23a3a" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="under" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#5a1f35"/><stop offset="1" stop-color="{INK}"/></radialGradient></defs>')
def scene(w, h, floor, hole, band, deep, s, foe, jackx, below=True):
    a, b = hole; mid = (a + b) / 2
    o = DEFS + works(w, h, floor, mid, 1000 * s / 3.0)
    if below: o += f'<rect x="-50" y="{floor}" width="{w + 100}" height="{h - floor + 50}" fill="url(#under)"/>'
    o += strata(-50, w + 50, floor, band, [(a, b, deep)]) + f'<rect x="{a}" y="{floor}" width="{b - a}" height="{deep}" fill="#1a0f26"/><rect x="{a}" y="{floor}" width="{b - a}" height="{deep}" fill="url(#fire)" opacity=".55"/>'
    o += stoker(foe, floor, s, 'Hothead', 'run', look=(1, .5)) + stoker(mid, floor + deep, s * 1.06, 'Stoker', 'up', look=(.9, -1)) + jack(jackx, floor, s * 1.02, 'run')
    return o
def main_label(guides=False):
    w, h, floor = 3000, 3625, 2075
    o = scene(w, h, floor, (1095, 1655), 58, 385, 2.6, 588, 2215)
    o += ember(1845, floor, 1.35)
    for x, y, q in ((315, 2880, 1.2), (425, 3020, .75), (2560, 2850, 1.25), (2690, 2985, .8)): o += ember(x, y, q)
    o += logo(262, 268, 2476, 700, shadow=(16, 16, '#05061a'))
    o += f'<text x="1500" y="3268" text-anchor="middle" {FONT} font-size="74" letter-spacing="12" fill="{CREAM}">FOR THE ATARI 2600</text><text x="1500" y="3356" text-anchor="middle" font-family="Futura" font-weight="500" font-size="54" letter-spacing="8" fill="#c9bfd8">NICK WILTON  ·  2026</text>'
    if guides: o += f'<path d="M0 0H3000V3625H0ZM125 125V3500H2875V125Z" fill="#fff" opacity=".45" fill-rule="evenodd"/><rect x="125" y="125" width="2750" height="3375" fill="none" stroke="#f0f" stroke-width="6"/>'
    return w, h, o
def end_label(guides=False):
    w, h = 3000, 812.5; top, tall = 226, 360; band = tall / 10
    o = f'<rect x="-50" y="-50" width="{w + 100}" height="{h + 100}" fill="#201e50"/>'
    o += strata(-50, 410, top, band) + strata(2650, 3050, top, band) + logo(850, top, 1250, tall, 'end')
    o += stoker(630, top + tall, tall / 232, 'Stoker', 'down', look=(1, 0)) + jack(2290, top + tall, tall / 262, 'run')
    if guides: o += f'<path d="M0 0H3000V812.5H0ZM125 125V687.5H2875V125Z" fill="#fff" opacity=".45" fill-rule="evenodd"/><rect x="125" y="125" width="2750" height="562.5" fill="none" stroke="#f0f" stroke-width="6"/>'
    return w, h, o
def svg(label, pw, ph): w, h, o = label; return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{pw}" height="{ph}" preserveAspectRatio="xMidYMid slice">{o}</svg>'
if __name__ == '__main__':
    open('main.svg', 'w').write(svg(main_label(True), 900, 1087)); open('end.svg', 'w').write(svg(end_label(True), 1200, 325))      # with the cut line
