"""How it works: a booklet of 16 pages that looks like the manual, for readers who have never programmed a game. All numbers in it are
real ones. Those that can change with the game are worked out here from the game's own files; the others say where they come from."""
import base64, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), p) for p in ('', 'harness')]
from art import *
from label import DEFS, works
from manual import W, H, L, WIDE, FLOOR, SCREENS, CSS as MANUALCSS, svg, box, page
from core import _PAL
import build_art, build_levels, build_sound
VIOLET, BLUEINK, PANEL, PALE = '#7d2fae', '#4350c4', '#1d1a45', '#d9d3ea'
tv = lambda c: '#' + _PAL[c >> 1]                         # a colour number of the console
HOME = build_art.PLACES[0]; YELLOW, CLAY1, CLAY2, CLAY3, CLAY4 = map(tv, HOME['lines']); CAPS = [[tv(c) for c in pair] for pair in HOME['caps']]

def T(x, y, s, size=112, fill=INK, anchor='start', weight=600, font='Avenir Next', extra=''): return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="{font}" font-weight="{weight}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'
def F(x, y, s, size=122, fill=INK, anchor='start', weight=700, extra=''): return T(x, y, s, size, fill, anchor, weight, 'Futura', extra)
def R(x, y, w, h, fill, more=''): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {more}/>'
def fig(h, o, top=0): return f'<svg class="fig" style="height:{h / 1000}in;margin-top:{top / 1000}in" viewBox="0 0 {WIDE} {h}" xmlns="http://www.w3.org/2000/svg">{o}</svg>'
def panel(h, w=WIDE, x=0, y=0, fill=PANEL): return R(x, y, w, h, fill, 'rx="50"')
def picture(name, x, y, w, view):
    """A piece of a screen, 960 by 684 pixels: view is x, y, width, height"""
    a, b, c, d = view; data = base64.b64encode(open(f'{SCREENS}/{name}.png', 'rb').read()).decode()
    return (f'<svg x="{x}" y="{y}" width="{w}" height="{w * d / c:.1f}" viewBox="{a} {b} {c} {d}">{R(0, 0, 960, 684, "#000")}'
            f'<image x="0" y="0" width="960" height="684" style="image-rendering:pixelated" href="data:image/png;base64,{data}"/></svg>')
def pixels(name, x, y, w, h, cells=5):
    """One of Jack's drawings, each pixel w by h"""
    return ''.join(R(x + c * w, y + r * h, w + .6, h + .6, tv(build_art.JACK_COL[r])) for r, line in enumerate(build_art.JACK[name].split()) for c, ch in enumerate(line) if ch == '#')
def tryit(title, text): return f'<div class="try"><h2>{title}</h2>{text}</div>'

# ---- 1: the cover --------------------------------------------------------------------------------
def chip(x, y, w, h):
    """The console's processor, standing at x, y (middle of its lower edge)"""
    n = 7; o = ''.join(R(x - w / 2 + w * (i + .5) / n - w * .035, y - h * 1.0, w * .07, h, '#aeb6c6') for i in range(n))
    return o + R(x - w / 2, y - h * .82, w, h * .64, '#23233f', 'rx="16"') + R(x - w / 2, y - h * .82, w, h * .12, '#3c3c66', 'rx="16"') + f'<circle cx="{x - w * .4}" cy="{y - h * .5}" r="{h * .07}" fill="#0d0f26"/>' + F(x + w * .03, y - h * .4, '6507', h * .32, GOLD, 'middle')
def bits(rows):
    o = ''
    for x, y, size, s, c in rows: o += F(x, y, s, size, c, 'middle')
    return o
def cover():
    f, (a, b), deep, band = 4250, (1950, 2900), 640, 95; mid = (a + b) / 2
    o = DEFS + works(W, H, f, mid, 1450) + R(-50, f, W + 100, H - f + 50, 'url(#under)') + strata(-50, W + 50, f, band, [(a, b, deep)]) + R(a, f, b - a, deep, '#140c20') + R(a, f, b - a, deep, 'url(#fire)', 'opacity=".55"')
    o += chip(mid, f + deep - 30, 760, 430) + jack(3560, f, 4.5, 'dig', flip=True) + stoker(1130, f, 4.1, 'Watchman', 'down', look=(1, .9))
    o += bits([(470, 5720, 250, '1', GOLD), (790, 5990, 190, '0', ORANGE), (640, 6280, 150, '1', RUST), (4690, 5700, 250, '0', GOLD), (4420, 5990, 190, '1', ORANGE), (4640, 6290, 150, '0', RUST)])
    o += logo(560, 640, 4130, 1230, ident='hcov', shadow=(24, 24, '#05061a'))
    o += F(W / 2, 6620, 'HOW IT WORKS', 135, CREAM, 'middle', 700, 'letter-spacing="22"') + F(W / 2, 6800, 'INSIDE A GAME FOR THE ATARI 2600', 100, '#c9bfd8', 'middle', 500, 'letter-spacing="13"')
    return f'<section class="page dark"><div class="sheet">{svg(o)}</div></section>'

# ---- 2: the machine ------------------------------------------------------------------------------
MEMORY = ['ONE BYTE HOLDS ONE LETTER. THIS ', 'BOX HAS 128 OF THEM. THAT IS ALL', 'THE MEMORY THERE IS. NO ROOM FOR', 'A GAME, YOU SAY? KEEP READING...']
assert [len(l) for l in MEMORY] == [32] * 4
def memory():
    w, h = WIDE / 32, 205
    return fig(4 * h, ''.join(R(c * w + 5, r * h + 5, w - 10, h - 10, STRATA[2 * r + 1], 'rx="12"') + F(c * w + w / 2, r * h + 143, ch, 112, INK if r != 1 else '#fff', 'middle') for r, l in enumerate(MEMORY) for c, ch in enumerate(l)))
def machine(): return page(2, 'MEET THE MACHINE', box(f'''<p>The Atari 2600 went on sale in 1977. It was built for simple games, like table tennis and tank battles. This is everything it can remember at once:</p>{memory()}
<p class="after">A phone with 8 gigabytes has 67 million times as much. If the Atari’s memory were one square millimetre, the phone’s would cover a quarter of a tennis court.</p>
<h2>WHAT ELSE IS IN THE BOX?</h2><table><tr><th>Processor</th><td>1.19 million ticks a second. A phone does billions.</td></tr><tr><th>Sound</th><td>Two notes at a time.</td></tr><tr><th>Picture memory</th><td>None. This is going to be a problem.</td></tr>
<tr><th>Cartridge</th><td>16 kilobytes for the whole game, and 2&nbsp;kilobytes of extra memory.</td></tr></table>
<p class="after">Backfill runs on this machine without any help from a newer chip. This booklet shows you how.</p>''', L, 1330, WIDE))

# ---- 3: the loop ---------------------------------------------------------------------------------
def loop():
    o = ''; x0, y0, x1, y1 = 1330, 330, 2770, 1370
    for i, c in enumerate(STRATA): d = 24 * i; o += f'<rect x="{x0 + d}" y="{y0 + d}" width="{x1 - x0 - 2 * d}" height="{y1 - y0 - 2 * d}" rx="{330 - d}" fill="{"#1d1a45" if i == 9 else "none"}" stroke="{c}" stroke-width="25"/>'
    o += jack(2030, 1100, 1.75, 'run')
    arrow = lambda x, y, q: f'<path transform="translate({x} {y}) rotate({q})" d="M-85 -105L85 0L-85 105Z" fill="{INK}"/>'
    o += arrow(2050, y0 + 108, 0) + arrow(2050, y1 - 108, 180) + arrow(x1 - 108, 850, 90) + arrow(x0 + 108, 850, -90)
    for n, x, y in ((1, x0 + 120, y0 + 120), (2, x1 - 120, y0 + 120), (3, x1 - 120, y1 - 120), (4, x0 + 120, y1 - 120)): o += f'<circle cx="{x}" cy="{y}" r="150" fill="{INK}"/><circle cx="{x}" cy="{y}" r="126" fill="{VIOLET}"/>' + F(x, y + 62, n, 170, '#fff', 'middle')
    for name, lines, x, y, a in (('LOOK', ('Where is the', 'joystick?'), 1190, 380, 'end'), ('MOVE', ('Jack, the Stokers,', 'the holes, the tune'), 2910, 380, 'start'), ('THINK', ('Where should each', 'Stoker go next?'), 2910, 1160, 'start'), ('DRAW', ('Send the picture', 'to the TV.'), 1190, 1160, 'end')):
        o += F(x, y, name, 150, RUST, a) + ''.join(T(x, y + 145 + 135 * i, s, 116, INK, a, 500) for i, s in enumerate(lines))
    return fig(1560, o)
def frames(): return page(3, 'SIXTY A SECOND', box(f'''<p>A game is a flip book. Show 60 pictures a second, each one a little different, and your eyes see things move.</p>
<p>To make each picture, the program does the same jobs again and again. This is called the <b>game loop</b>. Every game has one, from Pac-Man to Minecraft.</p>{loop()}
<p>One trip round the loop makes one <b>frame</b>. It has to take as long as the TV takes to show one picture, a sixtieth of a second. If the program is late, the picture jumps.</p>
<p>In that time the Atari’s processor ticks 19,912 times. One core of a phone gets about 50 million.</p><p>It gets worse. Drawing the picture uses up more than two thirds of those ticks. The next page shows you why.</p>''', L, 1330, WIDE))

# ---- 4: the beam ---------------------------------------------------------------------------------
def tvset():
    """Level 1, drawn as far as the beam has got"""
    w, h = 3000, 2090; x, y = 550, 0; sx, sy, sw = x + 130, y + 130, 2260; k = sw / 800; sh = 610 * k; bx, by = 505, 311         # the beam, in pixels of the picture
    X, Y = lambda a: sx + (a - 80) * k, lambda b: sy + (b - 25) * k
    o = R(x, y, w, h - 130, '#23233f', 'rx="130"') + R(x + 45, y + 45, w - 90, h - 220, '#34345a', 'rx="100"') + R(x + 420, h - 135, 220, 95, '#23233f') + R(x + w - 640, h - 135, 220, 95, '#23233f') + R(sx - 40, sy - 40, sw + 80, sh + 80, '#14142a', 'rx="80"')
    o += picture('level01', sx, sy, sw, (80, 25, 800, 610)) + R(sx - 1, Y(by + 3), sw + 2, sy + sh - Y(by + 3) + 1, '#000') + R(X(bx), Y(by - 3), sx + sw - X(bx), 6 * k + 2, '#000')
    o += f'<path d="M{sx} {Y(by) + 5}H{X(bx)}" stroke="#fff" stroke-width="16" opacity=".55"/>' + ''.join(f'<circle cx="{X(bx)}" cy="{Y(by)}" r="{r}" fill="#fff" opacity="{q}"/>' for r, q in ((125, .13), (80, .25), (42, 1)))
    o += T(sx + sw / 2, Y(485), 'The beam hasn’t got here yet,', 124, '#8f8fc4', 'middle') + T(sx + sw / 2, Y(485) + 155, 'so there is nothing to see.', 124, '#8f8fc4', 'middle')
    for i in range(2): o += f'<circle cx="{x + w - 270}" cy="{480 + 470 * i}" r="150" fill="#1a1a30"/><circle cx="{x + w - 270}" cy="{480 + 470 * i}" r="112" fill="#8d8db8"/>' + R(x + w - 284, 372 + 470 * i, 28, 118, '#1a1a30', f'transform="rotate({(35, -70)[i]} {x + w - 270} {480 + 470 * i})"')
    o += ''.join(R(x + w - 410, 1290 + 75 * i, 280, 30, '#1a1a30', 'rx="15"') for i in range(6))
    return fig(h - 30, o, 60)
def beam(): return page(4, 'RACING THE BEAM', box(f'''<p>An old TV paints its picture with a beam. The beam starts at the top left, sweeps across, jumps back and starts the next line. After 262 lines it begins again.</p>{tvset()}
<p class="after">A newer computer keeps the whole picture in memory, and the screen copies it from there. Backfill’s picture has 29,440 dots. The Atari has 128 bytes. It doesn’t fit.</p>
<p>So the program never has a picture. It tells the TV which colour to paint <b>right now</b>, while the beam is moving, and changes its mind just in time for the next bit.</p>
<p>Imagine telling a painter over the phone what to paint. The painter never stops moving the brush.</p>''', L, 1330, WIDE))

# ---- 5: one line. The times are those in src/kernel.asm, macro bgline ------------------------------
JOBS = [(0, 7, 'Brick colour', '#d0602c'), (7, 14, 'Stoker’s shape', '#c659b3'), (14, 21, 'Map, far left', '#4a9fc6'), (21, 28, 'Map, left', '#4a9fc6'), (30, 37, 'Jack’s shape', '#3fae8b'),
        (41, 48, 'Map, right', '#4a9fc6'), (48, 55, 'Map, far right', '#4a9fc6'), (62, 69, 'Jack’s colour', '#3fae8b'), (69, 76, 'Stoker’s colour', '#c659b3')]
assert sum(b - a for a, b, *_ in JOBS) == 63
def line():
    k = WIDE / 76; o = ''; left = 68 / 3 * k                                                     # the beam comes into view after 68 dots, three of them to a tick
    o += R(left, 0, WIDE - left, 210, '#000') + ''.join(R(left + (i * 4 + 24) * k / 3, 60, 4 * k / 3 + 1, 90, CAPS[1][1]) for i in range(28) if i not in (4, 8, 9, 13, 17, 22))
    o += T(left - 60, 95, 'The beam is on', 104, INK, 'end', 500) + T(left - 60, 215, 'its way back.', 104, INK, 'end', 500)
    o += R(0, 270, WIDE, 330, '#ece8f5') + ''.join(R(a * k + 3, 270, (b - a) * k - 6, 330, c, 'rx="14"') + F((a + b) / 2 * k, 490, n, 165, '#fff', 'middle') for n, (a, b, _, c) in enumerate(JOBS, 1))
    o += ''.join(R(i * k - 3, 600, 6, 60 if i % 10 else 95, INK) for i in range(1, 76)) + ''.join(T(i * k, 805, i, 104, INK, 'middle') for i in range(10, 71, 10))
    for n, (_, _, s, c) in enumerate(JOBS): x, y = (n % 3) * 1390, 1010 + 165 * (n // 3); o += R(x, y - 98, 125, 125, c, 'rx="14"') + F(x + 62, y, n + 1, 104, '#fff', 'middle') + T(x + 165, y, s, 114, INK, 'start', 600)
    return fig(1400, o)
def ticks(): return page(5, '76 TICKS', box(f'''<p>The beam needs 76 ticks for one line. To change anything, the program fetches a number (4 ticks) and sends it to the TV chip (3 ticks). On most lines of the map it has to do that nine times:</p>{line()}
<p>That makes 63 ticks. Counting the line takes 2 more. In the 11 that are left (the pale gaps) the program waits, because too early is as bad as too late.</p>
<p>Number 6 is the scary one. Too early, and it spoils the left half of the map. Too late, and the right half is wrong. The gap is less than two millionths of a second long. Backfill has to hit it more than 9,000 times a second.</p>
<h2>WHAT THE CODE LOOKS LIKE</h2><table class="code"><tr><th>lda SHAPE0,y</th><td>Fetch the next slice of Jack</td><td>4 ticks</td></tr><tr><th>sta GRP0</th><td>Send it to the TV chip</td><td>3 ticks</td></tr></table>
<p>This language is called <b>assembly</b>. Each line is one small step for the processor.</p>''', L, 1330, WIDE))

# ---- 6: twelve lines -----------------------------------------------------------------------------
def stripes():
    a, b = CAPS[0]; colour = [a, YELLOW, b, b, YELLOW, CLAY1, CLAY2, YELLOW, CLAY3, CLAY4, YELLOW, None]         # lines 0 to 11: src/kernel.asm, rowTop
    lit = {'BRICK': (0, 2, 3, 5, 6, 8, 9), 'LADDER': (1, 4, 7, 10), 'ROPE': (1,), 'EMBER': (7, 8, 9), 'BEDROCK': range(11)}
    lh, w, x0, top = 90, 700, 390, 190; o = R(x0, top, WIDE - x0, 12 * lh, '#000')
    for i, c in enumerate(colour): o += T(100, top + i * lh + 78, i + 1, 92, INK, 'end', 700) + (R(150, top + i * lh + 8, 170, lh - 16, c, 'rx="10"') if c else T(235, top + i * lh + 74, 'black', 84, INK, 'middle', 500))
    for n, (name, lines) in enumerate(lit.items()):
        x = x0 + 40 + n * (w + 32); o += F(x + w / 2, 120, name, 118, INK, 'middle') + ''.join(R(x, top + i * lh, w, lh + .6 if i + 1 in lines and colour[i + 1] == colour[i] else lh, colour[i]) for i in lines)
    return fig(top + 12 * lh + 20, o)
def bricks(): return page(6, 'MADE OF STRIPES', box(f'''<p>There’s no time to change the background colour in the middle of a line. So every line of the map has just one colour, all the way across.</p>
<p>But the lines can take turns. Each row of the map is 12 lines high, and every line has its own job:</p>{stripes()}
<p class="after">Look at the yellow lines. Ladders and ropes use those, and bricks use the ones in between. That’s how a yellow ladder can stand next to a blue and orange wall: they are never on the same line.</p>
<p>An ember borrows one yellow line and the two dark ones below it, so it looks like a coal with a glowing top.</p>
<p>The last line is always black. While the beam crosses it, the program gets the next robot ready. You’ll meet him on page 8.</p>
<p>Put enough of these squares together and you get a map, 28 squares wide and 14 high.</p>''', L, 1330, WIDE))

# ---- 7: Jack in numbers ---------------------------------------------------------------------------
def numbers():
    w, h, x0, y0 = 215, 122, 0, 175; art = build_art.JACK['Run0'].split(); o = R(x0, y0, 8 * w, 11 * h, PANEL)
    for c in range(8): o += F(x0 + c * w + w / 2, 125, 128 >> c, 108, VIOLET, 'middle')
    o += pixels('Run0', x0, y0, w, h) + ''.join(R(x0 + c * w - 3, y0, 6, 11 * h, '#4a4780') for c in range(1, 8)) + ''.join(R(x0, y0 + r * h - 3, 8 * w, 6, '#4a4780') for r in range(1, 11))
    for r, l in enumerate(art):
        on = [128 >> c for c, ch in enumerate(l) if ch == '#']; y = y0 + r * h + 95
        o += (T(8 * w + 90, y, ' + '.join(map(str, on)), 100, '#6b6b9c', 'start', 500) if len(on) > 1 else '') + F(3010, y, sum(on), 112, INK, 'end')
    o += panel(11 * h, WIDE - 3160, 3160, y0)
    for i, n in enumerate(('Run0', 'Run1', 'Run2')): y = y0 + 65 + i * 425; o += pixels(n, 3530, y, 66, 33) + F(3330, y + 240, i + 1, 170, GOLD, 'middle')
    return fig(y0 + 11 * h + 20, o)
def sprites(): return page(7, 'JACK IN NUMBERS', box(f'''<p>Jack is a <b>sprite</b>, a small picture that moves over the background. But a computer can’t store pictures. It can only store numbers. So every line of Jack becomes a number:</p>{numbers()}
<p class="after">Each column is worth twice as much as the one to its right. Add up the filled squares of a line, and you have its number. This is called <b>binary</b>.</p>
<p>Eleven numbers make one Jack. To make him run, the game shows three drawings in turn: 1, 2, 3, 2, and round again.</p>'''
+ tryit('TRY IT', '<p>Take squared paper and mark a box 8 squares wide and 11 high. Colour in a robot. Add up every line and write down the 11 numbers. Give them to a friend, and see if your robot comes out the same.</p>'), L, 1330, WIDE))

# ---- 8: one robot per row. The picture is level 20, 300 frames into its recording ------------------
BOOKED = [(1, 4, '#c659b3', 'Falling. He has booked', 'all four rows.'), (7, 10, '#d43d3a', 'Falling too, from', 'one floor to the next.'), (11, 11, '#5b78dc', 'Stuck in a hole.', ''), (12, 12, '#46a648', 'Close behind Jack.', '')]
def rows():
    w = 2790; v = (138, 80, 684, 480); k = w / v[2]; o = picture('level20', 0, 0, w, v)
    for a, b, c, s, t in BOOKED:
        y, h = (54 + 36 * a - v[1]) * k, 36 * (b - a + 1) * k; o += R(0, y + 5, w, h - 10, c, 'opacity=".27"') + R(w, y + 5, 60, h - 10, c)
        mid = y + h / 2; o += T(w + 120, mid + (-28 if t else 38), s, 108, INK) + (T(w + 120, mid + 104, t, 108, INK) if t else '')
    return fig(round(w * v[3] / v[2]), o)
def onerow(): return page(8, 'ONE PER ROW', box(f'''<p>The TV chip in the 2600 has just two sprites. Jack gets one. That leaves one for up to four Stokers.</p>
<p>The trick is to use it again. When the beam has passed the top robot, the program moves the sprite sideways, and further down it becomes the next robot.</p>
<p>What if two robots are side by side? Many games show them in turn, one in this frame and one in the next. That’s why the ghosts flicker in Pac-Man on the 2600.</p>
<p>Backfill has a rule instead: <b>never two robots on the same row.</b> Before a Stoker climbs or falls, he books every row he needs. If one is taken, he waits.</p>{rows()}
<p class="after">The rule had a surprise in it. The Stokers can’t bunch up, so they spread out and come at you from different floors.</p>''', L, 1330, WIDE))

# ---- 9: how a Stoker chooses: Option in src/think.asm ----------------------------------------------
def score(ladder, me, jack): return abs(ladder - me), abs(ladder - jack)
def ladders(where, me, him):
    k, up, down = WIDE / 28, 480, 990; mid = lambda c: (c + .5) * k; o = panel(1470) + strata(0, WIDE, up, 13) + strata(0, WIDE, down, 13); best = min(where, key=lambda c: sum(score(c, me, him)))
    for c in where:
        a, b = score(c, me, him); x = mid(c); o += R(x - 85, up - 2, 170, 136, PANEL) + ladder(x - 75, up + 4, down, 150) + F(x, 1250, f'{a} + {b} = {a + b}', 150 if c == best else 118, GOLD if c == best else '#b9b6e0', 'middle') + T(x, 1390, f'column {c}', 98, '#b9b6e0', 'middle', 500)
    return fig(1480, o + stoker(mid(me), down, 1.4, 'Stoker', 'run', look=(1, -1)) + jack(mid(him), up, 1.45, 'run'))
def brains(): return page(9, 'STOKER BRAINS', box(f'''<p>A Stoker isn’t clever. He just does sums, and he does them fast.</p>
<ol><li>Is Jack on my row, and is the way clear? Get him.</li><li>If not, look along the row for ways up or down.</li><li>Give each way that leads towards Jack a score: the steps to get there, plus the columns from there to Jack.</li><li>Take the way with the lowest score.</li></ol>{ladders((6, 15, 24), 10, 19)}
<p class="after">He never plans beyond his own row, so you can fool him. And he can’t see holes. To a Stoker they look like solid floor. That’s on purpose. It would be a dull game if he walked round them.</p>'''
+ tryit('YOU BE THE STOKER', f'''<p>You are in column 10. Jack is upstairs in column 22. There are ladders in columns 8 and 17. Which one do you take?</p><p class="answer">Column 17: {score(17, 10, 22)[0]} + {score(17, 10, 22)[1]} = {sum(score(17, 10, 22))}. Column 8 is nearer to you, but {score(8, 10, 22)[0]} + {score(8, 10, 22)[1]} = {sum(score(8, 10, 22))}.</p>'''), L, 1330, WIDE))
assert sum(score(17, 10, 22)) < sum(score(8, 10, 22)) and abs(8 - 10) < abs(17 - 10)

# ---- 10: speed. Numbers of the first round, from src/front.asm, defs.asm and player.asm --------------
SPEEDS = [('Watchman, charging', 128, '#46a648'), ('Jack', 103, '#3a94c8'), ('Hothead', 77 + 20, '#d43d3a'), ('Stoker', 77, '#c659b3'), ('Heavy', 77 - 24, '#8b8f99')]
def speeds():
    o = ''; k = 2350 / (1024 / SPEEDS[-1][1])
    for i, (name, v, c) in enumerate(SPEEDS): y, n = i * 172, 1024 / v; o += T(1210, y + 112, name, 114, INK, 'end') + R(1270, y + 18, n * k, 128, c, 'rx="14"') + F(1270 + n * k + 50, y + 122, f'{n:.1f}'.replace('.0', ''), 124, INK)
    return fig(172 * len(SPEEDS), o)
def meter():
    a, o, w = 0, '', WIDE / 10
    for i in range(10):
        a += 103; over = a > 255; a &= 255; o += R(i * w + 14, 0, w - 28, 290, GOLD if over else PANEL, 'rx="26"') + F(i * w + w / 2, 200, a, 168, INK if over else '#fff', 'middle') + (F(i * w + w / 2, 440, 'MOVE', 108, RUST, 'middle') if over else '')
    return fig(470, o)
def speed(): return page(10, 'WHO IS FASTER?', box(f'''<p>The four kinds of Stoker share most of their program. What sets them apart is mainly numbers. This is how many frames each one takes to cross a square. A short bar is a fast robot:</p>{speeds()}
<p class="after">A Hothead is almost as fast as Jack. But on a ladder he’s so slow that even a Heavy gets to the top first.</p>
<h2>HOW TO MOVE LESS THAN A DOT</h2><p>Jack moves 0.4 dots in each frame. But a dot is the smallest thing on the screen. You can’t move 0.4 of one. So the program saves up.</p>
<p>A byte counts to 255 and then starts again from 0, like the counter in an old car. In every frame the program adds 103 to it. Whenever it starts again, Jack moves one dot.</p>{meter()}
<p>Ten frames, four moves: that’s one square, with 6 left over for the next. To make Jack faster, you change one number.</p>''', L, 1330, WIDE))

# ---- 11: a hole. src/player.asm TryDig, src/holes.asm ------------------------------------------------
def hole():
    """The map as numbers, and a brick coming back"""
    o = ''; w, h = 215, 190; rowsof = lambda mid: [[0, 0, 5, 0, 0, 3, 0], [1, 1, 1, 1, mid, 3, 1]]; ink = {0: '#6b6aa3', 1: '#ee9d3c', 3: GOLD, 5: '#ff8b7c', 8: '#fff'}
    for x, mid, name in ((0, 1, 'BEFORE'), (WIDE - 7 * w, 8, 'AFTER')):
        o += F(x, 105, name, 118, INK) + panel(2 * h + 30, 7 * w, x, 150)
        for r, l in enumerate(rowsof(mid)):
            for c, v in enumerate(l): o += (R(x + c * w + 18, 165 + r * h + 14, w - 36, h - 28, VIOLET, 'rx="20"') if v == 8 else '') + F(x + c * w + w / 2, 165 + r * h + 145, v, 145, ink[v], 'middle')
    o += f'<path d="M{WIDE / 2 - 260} 330H{WIDE / 2 + 90}V240L{WIDE / 2 + 270} 375L{WIDE / 2 + 90} 510V420H{WIDE / 2 - 260}Z" fill="{RUST}"/>'
    a, b = CAPS[1]; lines = {0: a, 2: b, 3: b, 5: CLAY1, 6: CLAY2, 8: CLAY3, 9: CLAY4}; back = [(150, ()), (24, (8, 9)), (16, (5, 6, 8, 9)), (8, (2, 3, 5, 6, 8, 9)), (0, tuple(lines))]; lh, tw, top = 35, 233, 760; pw = 756; step = (WIDE - pw) / 4
    for i, (n, on) in enumerate(back):
        x = i * step; o += R(x, top, pw, 12 * lh + 60, '#000', 'rx="30"') + ''.join(R(x + (pw - 3 * tw) / 2 + q * tw, top + 30 + l * lh, tw + .6, lh + .6, c) for q in range(3) for l, c in lines.items() if q != 1 or l in on) + F(x + pw / 2, top + 12 * lh + 195, n, 145, VIOLET, 'middle')
    return fig(top + 12 * lh + 220, o)
def digging(): return page(11, 'DIGGING A HOLE', box(f'''<p>For the game, the map is a list of 392 numbers, one for each square. 0 is nothing, 1 is a brick, 3 is a ladder, 5 is an ember. When you press the button, this happens:</p>
<ol><li>Look at the square below and in front of Jack. Is it a 1?</li><li>Is there an ember on top of it, or a ladder? Then stop.</li><li>Change the 1 into an 8. That means hole.</li><li>Rub out the lines of the brick on the screen.</li><li>Start a countdown at 150.</li></ol>{hole()}
<p class="after">The countdown loses one every second frame, so a hole lasts five seconds. At 24 the brick starts to grow back from the bottom. At 0 the 8 turns into a 1 again.</p>
<p>Then the game asks one last question: who’s in there? If it’s a Stoker, you get 50 points. If it’s Jack, you lose a life.</p>''', L, 1330, WIDE))

# ---- 12: packed levels ------------------------------------------------------------------------------
LEVELS = [build_levels.read(build_levels.path(n)) for n in range(1, build_levels.count() + 1)]; GUESS, PACKED = build_levels.pack(LEVELS); TAKEN = sum(map(len, PACKED))
WRONG = [[i for i, (pair, tile) in enumerate(build_levels.cells(l)) if GUESS[pair] & 7 != tile] for l in LEVELS]; RIGHT = 100 - round(100 * sum(map(len, WRONG)) / (392 * len(LEVELS)))
def guesses():
    k, h = WIDE / 28, 92; ch = ''.join(build_levels.tiles(LEVELS[0])); o = R(0, 0, WIDE, 14 * h, PANEL)
    look = {'#': '#4a4480', '=': '#4a4480', 'H': '#4a4480', '-': '#4a4480', '*': '#4a4480', '^': '#4a4480', '.': None}
    for i, t in enumerate(ch):
        x, y = i % 28 * k, i // 28 * h
        if i in WRONG[0]: o += R(x + 6, y + 5, k - 12, h - 10, GOLD, 'rx="12"')
        elif look[t]: o += R(x + 6, y + 5, k - 12, h - 10, look[t], 'rx="12"')
    return fig(14 * h, o)
def code42():
    n = 14; w, h = WIDE / n, 150; return fig(h * -(-len(PACKED[0]) // n) + 10, ''.join(F(i % n * w + w / 2, i // n * h + 118, f'{b:02X}', 124, VIOLET, 'middle') for i, b in enumerate(PACKED[0])))
def packing(): return page(12, 'GUESS WHAT?', box(f'''<p>C_N Y_U R_AD TH_S? Of course. You know what usually comes next, so some of it can be left out. That’s how {len(LEVELS)} levels fit into one small cartridge.</p>
<p>For every square, the game looks at the one above and the one on the left, and guesses. Next to a brick there’s usually another brick. {RIGHT} guesses out of 100 are right. The cartridge only stores where they’re <b>wrong</b>.</p>{guesses()}
<p class="after">This is level 1. The game can guess {392 - len(WRONG[0])} of its 392 squares. Only the {len(WRONG[0])} yellow ones need storing. Here is the whole level, with Jack and his Stoker:</p>{code42()}
<p>That’s {len(PACKED[0])} bytes, in <b>hexadecimal</b>: programmers count 0 to 9, then A to F. All {len(LEVELS)} levels take {TAKEN:,} bytes. A photo from a phone takes about 3 million.</p>''', L, 1330, WIDE))

# ---- 13: music. The first bar of the first theme, from tools/build_sound.py --------------------------
def bar():
    tune, bass = (build_sound.MELODY['am'].split(), build_sound.BASS['am'].split()); assert len(tune) == len(bass) == 16 and build_sound.SONG.startswith('am/am')
    w, x0 = (WIDE - 640) / 16, 640; o = ''; name = lambda s: s.rstrip('0123456789!')
    for r, (label, notes) in enumerate((('TUNE', tune), ('BASS,', bass))):
        y = r * 290; o += F(0, y + (165 if r == 0 else 118), label, 118, INK) + (F(0, y + 250, 'DRUMS', 118, INK) if r else '')
        for i, s in enumerate(notes):
            drum = s[0] in 'hs'; c = '#ece8f5' if s == '.' else '#3a94c8' if r == 0 else '#d0602c' if drum else VIOLET; x = x0 + i * w; o += R(x + 7, y + 10, w - 14, 260, c, 'rx="22"')
            if s != '.': o += F(x + w / 2, y + 185, {'hat': 'ts', 'snare': 'k'}.get(name(s), name(s)), 128, '#fff', 'middle')
    return fig(580, o)
def notes():
    """What the piano has and what the console has, from 360 to 545 Hz"""
    import math
    lo, hi = math.log(362), math.log(541); X = lambda f: 60 + (math.log(f) - lo) / (hi - lo) * (WIDE - 120); o = T(0, 100, 'Piano', 112, INK) + R(0, 420, WIDE, 14, INK) + T(0, 740, 'Atari 2600', 112, INK)
    piano = [440 * 2 ** (n / 12) for n in range(-3, 4)]; names = ['F♯', 'G', 'G♯', 'A', 'A♯', 'B', 'C']; atari = sorted({round(build_sound_hz(c, f), 1) for c, f in [(12, q) for q in range(9, 14)] + [(4, q) for q in range(29, 33)]})
    near = lambda f: min(abs(1200 * math.log2(f / g)) for g in (atari if f in piano else piano)) < 20
    for f, n in zip(piano, names): o += R(X(f) - 9, 325, 18, 102, INK) + F(X(f), 300, n, 118, '#46a648' if near(f) else INK, 'middle')
    for f in atari: o += R(X(f) - 9, 427, 18, 102, '#46a648' if near(f) else '#d43d3a') + f'<circle cx="{X(f):.0f}" cy="545" r="42" fill="{"#46a648" if near(f) else "#d43d3a"}"/>'
    return fig(770, o)
def build_sound_hz(tone, pitch): return 31440 / {12: 6, 4: 2}[tone] / (pitch + 1)
def music(): return page(13, 'TWO NOTES', box(f'''<p>The 2600 can make two sounds at a time. That’s all. No guitar, no drum kit, no recordings.</p>
<p>So one voice plays the tune. The other one plays the bass, the drums and all the thuds and clanks of the game. When Jack lands after a long fall, the bass player stops for a moment. You don’t notice, because of the thud.</p>{bar()}
<p class="after">These are the first two seconds of the boilerworks tune. Each box lasts 8 frames; “ts” and “k” are the drums. Pick up the last ember, and a box lasts only 6. Hurry!</p>
<h2>OUT OF TUNE</h2><p>The 2600 makes its notes by dividing one big number by whole numbers. Most of the answers fall in the cracks between the keys of a piano:</p>{notes()}
<p class="after">Green notes are near enough to sound right. So the tunes were written with those.</p>''', L, 1330, WIDE))

# ---- 14: bugs ---------------------------------------------------------------------------------------
def order():
    o = ''; full = 2700; x0 = 760
    for r, (name, jobs) in enumerate((('BEFORE', [('MOVE', 900, '#3a94c8'), ('THINK, THINK, THINK', 1800, '#c659b3')]), ('AFTER', [('MOVE', 900, '#3a94c8'), ('MUSIC', 620, '#46a648'), ('THINK', 1180, '#c659b3')]))):
        y = r * 330 + 10; x = x0; o += F(0, y + 175, name, 124, INK) + R(x0, y, full, 260, '#ece8f5')
        for s, w, c in jobs: o += R(x + 5, y, w - 10, 260, c, 'rx="22"') + F(x + w / 2, y + 170, s, 118, '#fff', 'middle'); x += w
        if r == 0: o += R(x0 + full + 45, y, 570, 260, 'none', f'rx="22" stroke="#46a648" stroke-width="14" stroke-dasharray="46 30"') + F(x0 + full + 330, y + 170, 'MUSIC', 118, '#46a648', 'middle')
    return fig(690, o + R(x0 + full + 12, 0, 16, 620, RUST) + T(x0 + full + 60, 520, 'End of', 104, RUST) + T(x0 + full + 60, 630, 'the frame', 104, RUST))
def tests():
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tests'); return sum(open(os.path.join(folder, f)).read().count('\ndef test_') for f in os.listdir(folder) if f.endswith('.py'))
def bugs(): return page(14, 'CATCHING BUGS', box(f'''<p>A bug is a mistake in a program. Every game has had some. This one is from Backfill.</p>
<h2>THE CASE OF THE STUCK TUNE</h2><p>On level 4 the music kept getting stuck on one note, sometimes for two seconds. The other levels seemed fine.</p>
<p>The culprit was a Stoker on a small platform in the middle. He couldn’t get to Jack, so he thought about it. And thought about it. And the program let Stokers think <b>before</b> it played the music. In some frames there was no time left for the next note.</p>{order()}
<p>The cure was to swap two jobs. Music first, thinking after. In a test, the tune had got stuck 120 times in 16 lives. After the swap: not once.</p>
<h2>THE PLAYER THAT NEVER GETS BORED</h2><p>When you mend one thing, you can easily break another. So the computer checks everything again after every change. Backfill has {tests()} tests. One of them plays all {len(LEVELS)} levels to the end. Another counts the lines of the TV picture. If a single frame is late, it complains.</p>''', L, 1330, WIDE))

# ---- 15: your turn ------------------------------------------------------------------------------------
def snippet():
    part = [l[:15] for l in LEVELS[0][4:9]]; w, h = 118, 122; o = panel(5 * h + 70, 15 * w + 90); ink = {'#': '#ee9d3c', 'H': GOLD, '*': '#ff8b7c', '.': '#6b6aa3', '-': CREAM}
    for r, l in enumerate(part):
        for c, ch in enumerate(l): o += F(45 + c * w + w / 2, 35 + r * h + 106, ch, 118, ink.get(ch, '#fff'), 'middle')
    for i, (ch, s) in enumerate((('#', 'a brick'), ('H', 'a ladder'), ('-', 'a rope'), ('*', 'an ember'), ('.', 'nothing'))): o += F(2110, 35 + i * h + 106, ch, 124, RUST, 'middle') + T(2230, 35 + i * h + 102, s, 112, INK)
    return fig(5 * h + 80, o + stoker(3550, 5 * h + 70, 2.05, 'Hothead', 'up', look=(-1, 0)))
def yourturn(): return page(15, 'YOUR TURN', box(f'''<p>Everybody who makes games began with something small. Here are three ways to start, all free.</p>
<h2>CHANGE THIS GAME</h2><p>Everything is at <b>github.com/NickWilton/Backfill-Atari2600</b>. The README says how to build it. The levels are plain text:</p>{snippet()}
<p class="after">Draw your own. Or find <b>HOLETICKS = 150</b> in <b>src/holes.asm</b> and make it 75. Now holes close twice as fast.</p>
<h2>MAKE YOUR OWN 2600 GAME</h2><p>Go to <b>8bitworkshop.com</b>. Type on one side, and the game runs on the other. Start with batari Basic, the easier language.</p>
<h2>NEVER PROGRAMMED BEFORE?</h2><p>Try <b>scratch.mit.edu</b>. You build programs out of blocks, and you can have your own sprite running about in minutes.</p>
<h2>THREE TIPS</h2><ul><li>Get one thing moving before you plan the rest.</li><li>Change one thing at a time. Then you know what broke it.</li><li>Watch a friend play. Don’t help.</li></ul>''', L, 1330, WIDE))

def back():
    f = 5150; o = DEFS.replace('id="', 'id="hb').replace('url(#', 'url(#hb') + R(0, 0, W, H, '#201e50') + R(0, f, W, H - f, INK) + strata(-50, W + 50, f, 95, [(1950, 2900, 640)]) + R(1950, f, 950, 640, '#140c20')
    o += stoker(2425, f + 640, 4.0, 'Stoker', 'up', look=(-.9, -1)) + jack(1080, f, 3.4, 'run') + logo(1475, 640, 2300, 640, 'hbk')
    t = box('''<p><b>© 2026 Nick Wilton. MIT License.</b></p><p>Inspired by Lode Runner.<br>Directed and play-tested by Nick Wilton.<br>Game program and booklet by Claude, an AI.</p><p>github.com/NickWilton/Backfill-Atari2600</p>
<p class="small">Atari and Atari 2600 are trademarks of their owner.<br>This game is not made or endorsed by Atari.</p>''', 725, 1700, 3800, 'credits')
    return f'<section class="page dark"><div class="sheet">{svg(o)}{t}</div></section>'

pages = [cover(), machine(), frames(), beam(), ticks(), bricks(), sprites(), onerow(), brains(), speed(), digging(), packing(), music(), bugs(), yourturn(), back()]; assert len(pages) % 4 == 0        # it is folded from sheets of four
CSS = MANUALCSS + '''.fig{display:block;width:4.1in;margin-bottom:.09in}.after{margin-top:.1in}.box p{margin-bottom:.075in}h2{margin-top:.11in}ol{margin-bottom:.08in}li{margin-bottom:.03in}table th{width:1.3in}
.try{background:#fff3dc;border-left:.07in solid #ee8a35;padding:.08in .12in .06in;margin-top:.1in}.try h2{margin-top:0}.try p{margin-bottom:.03in}.answer{transform:rotate(180deg);font-size:8.4pt;color:#6b5a48}
.code th{font-family:"Futura";width:1.35in;color:#7d2fae}.code td:last-child{text-align:right;white-space:nowrap}.code{margin-bottom:.08in}'''
def html(bleed):
    w, h, off = (5.25, 7.25, 0) if bleed else (5, 7, .125)
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Backfill: how it works</title><style>{CSS % (w, h, w, h, off, off)}</style><body>{"".join(pages)}</body></html>'
