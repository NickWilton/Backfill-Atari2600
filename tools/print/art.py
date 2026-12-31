"""The drawings for the printed things: everything is drawn here, in thousandths of an inch, as SVG."""
INK, NIGHT, CREAM = '#0d0f26', '#171a3d', '#fff3dc'
# the game's logo from the top down: teal strata down to the embers (a little stronger than on the screen, for paper)
STRATA = ['#7fdcf2', '#5fc3dd', '#4a9fc6', '#5b78dc', '#4350c4', '#a052d0', '#7d2fae', '#d0602c', '#ee9d3c', '#ffd45c']
GOLD, ORANGE, RUST = '#ffd45c', '#ee8a35', '#b8421d'
KINDS = {'Stoker': ('#f2a0ea', '#c659b3', '#8a2f7f'), 'Hothead': ('#ff8b7c', '#d43d3a', '#8e1a1e'),
         'Watchman': ('#9cf09a', '#46a648', '#1f6a2a'), 'Heavy': ('#f1f2f5', '#a7abb5', '#63676f')}

# ---- lettering: the outline of each letter, in a box 760 high, and its width. Real outlines, no mask: Preview draws masks wrong
LETTERS = {
 'B': ('M0 0H146A114 114 0 0 1 260 114V302A114 114 0 0 1 237.5 370A114 114 0 0 1 260 438V646A114 114 0 0 1 146 760H0Z'
       'M92 92V324H146A22 22 0 0 0 168 302V114A22 22 0 0 0 146 92ZM92 416V668H146A22 22 0 0 0 168 646V438A22 22 0 0 0 146 416Z', 260),
 'A': ('M0 760V122A122 122 0 0 1 122 0H138A122 122 0 0 1 260 122V760H168V486H92V760ZM92 394H168V122A30 30 0 0 0 138 92H122A30 30 0 0 0 92 122Z', 260),
 'C': ('M250 0H122A122 122 0 0 0 0 122V638A122 122 0 0 0 122 760H250V668H122A30 30 0 0 1 92 638V122A30 30 0 0 1 122 92H250Z', 250),
 'K': ('M0 0H92V324H130A38 38 0 0 0 168 286V0H260V286A130 130 0 0 1 229.2 370A130 130 0 0 1 260 454V760H168V454A38 38 0 0 0 130 416H92V760H0Z', 260),
 'F': ('M0 0H240V92H92V324H210V416H92V760H0Z', 240), 'I': ('M0 0H92V760H0Z', 92), 'L': ('M0 0H92V668H226V760H0Z', 226)}
def logo(x, y, width, height=None, ident='logo', shadow=None):
    gap = 48; total = sum(LETTERS[c][1] for c in 'BACKFILL') + 7 * gap; k = width / total; ky = height / 760 if height else k; at, out = 0, ''
    for n, c in enumerate('BACKFILL'):
        d, w = LETTERS[c]; bands = ''.join(f'<rect x="-2" y="{76 * i}" width="{w + 4}" height="{76 if i == 9 else 77}" fill="{q}"/>' for i, q in enumerate(STRATA))
        if shadow: out += f'<path transform="translate({at + shadow[0]} {shadow[1]})" d="{d}" fill="{shadow[2]}" fill-rule="evenodd"/>'
        out += f'<g transform="translate({at} 0)"><clipPath id="{ident}{n}"><path d="{d}" clip-rule="evenodd"/></clipPath><g clip-path="url(#{ident}{n})">{bands}</g></g>'; at += w + gap
    return f'<g transform="translate({x} {y}) scale({k} {ky})">{out}</g>'

# ---- the strata, dropping into holes
def strata(x0, x1, y, band, holes=(), colours=STRATA, r=0, grain=False):
    """Stripes from x0 to x1 with the top at y. holes: (left, right, depth) of the opening."""
    out = ''; n = len(colours)
    for i, c in enumerate(colours):
        d = band * (i + .5); p = f'M{x0} {y + d}'
        for a, b, deep in holes: p += f'H{a - d}V{y + deep + d}H{b + d}V{y + d}'
        out += f'<path d="{p}H{x1}" fill="none" stroke="{c}" stroke-width="{band + 1.5}" stroke-linejoin="{"round" if r else "miter"}"/>'
    return out

def ladder(x, y0, y1, width=150, colour=GOLD, step=46, thick=15):
    return ''.join(f'<rect x="{x}" y="{y}" width="{width}" height="{thick}" fill="{colour}"/>' for y in range(int(y0), int(y1), step))

def ember(x, y, s=1, blue=False):
    """A glowing brick of coal, middle of its lower edge at x, y."""
    a, b, c = ('#ffffff', '#6aa7ff', '#2d46d8') if blue else (GOLD, ORANGE, RUST)
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-62 0L-70 -44L-44 -84L-8 -78L24 -92L60 -66L70 -26L58 0Z" fill="{c}"/>'
            f'<path d="M-46 -8L-52 -42L-34 -68L-6 -62L22 -74L46 -54L52 -26L42 -8Z" fill="{b}"/><path d="M-26 -18L-30 -40L-14 -52L4 -46L20 -54L30 -36L24 -18Z" fill="{a}"/></g>')

# ---- the Stokers: 200 wide, 232 high, standing on x (middle), y
def stoker(x, y, s=1, kind='Stoker', arms='down', look=(1, 0), glow=None, flip=False, eye=GOLD):
    light, mid, dark = KINDS[kind]; ex, ey = 100 + 16 * look[0], 104 + 6 * look[1]
    wide = {'Heavy': 14, 'Hothead': -6}.get(kind, 0)
    if arms == 'up': limb = f'<path d="M34 146L4 112L10 62M166 146L196 112L190 62"/>'; claws = [(10, 58, 0), (190, 58, 0)]
    elif arms == 'run': limb = f'<path d="M34 146L2 160L-22 136M166 146L200 156L222 128"/>'; claws = [(-24, 132, -40), (224, 124, 40)]
    else: limb = f'<path d="M34 146L8 168L12 196M166 146L192 168L188 196"/>'; claws = [(12, 200, 180), (188, 200, 180)]
    claw = ''.join(f'<path transform="translate({a} {b}) rotate({r})" d="M-15 -26V-10A15 15 0 0 0 15 -10V-26" fill="none" stroke="{dark}" stroke-width="10"/>' for a, b, r in claws)
    legs = (f'<path d="M66 190L50 214M134 190L150 206" stroke="{dark}" stroke-width="26" fill="none"/><path d="M26 232V222A10 10 0 0 1 36 212H64V232ZM138 222L160 194L180 206L166 232Z" fill="{dark}"/>' if arms == 'run' else
            f'<path d="M56 188H86V216H56ZM114 188H144V216H114Z" fill="{dark}"/><path d="M42 232V224A14 14 0 0 1 56 210H88V232ZM112 232V210H144A14 14 0 0 1 158 224V232Z" fill="{dark}"/>')
    belly = f'<rect x="62" y="142" width="76" height="40" rx="7" fill="{glow or INK}"/>' + ''.join(f'<rect x="{62 + q}" y="142" width="7" height="40" fill="{dark}"/>' for q in (16, 34, 52))
    i = f'k{abs(hash((x, y, s, kind))) % 10**8}'
    return (f'<g transform="translate({x} {y}) scale({-s if flip else s} {s}) translate(-100 -232)"><g fill="none" stroke="{dark}" stroke-width="15" stroke-linejoin="round" stroke-linecap="round">{limb}</g>{claw}{legs}'
            f'<rect x="84" y="20" width="32" height="16" rx="3" fill="{dark}"/><path d="M84 20A16 17 0 0 1 116 20Z" fill="{glow or "#fff8e4"}" stroke="{dark}" stroke-width="3"/>'
            f'<clipPath id="{i}"><path d="M36 96A64 64 0 0 1 164 96V122H36Z"/><rect x="{26 - wide}" y="122" width="{148 + 2 * wide}" height="76" rx="20"/></clipPath>'
            f'<g clip-path="url(#{i})"><rect x="0" y="0" width="200" height="110" fill="{light}"/><rect x="0" y="122" width="200" height="90" fill="{mid}"/>'
            f'<path d="M132 20H220V110H150Q150 60 118 32Z" fill="{mid}" opacity=".55"/><path d="M150 122H220V210H140Q152 170 150 122Z" fill="{dark}" opacity=".6"/>'
            f'<path d="M{34 - wide} 134H{46 - wide}V184H{34 - wide}Z" fill="{light}" opacity=".9"/><path d="M58 82A44 44 0 0 1 78 52" stroke="#fff" stroke-width="9" stroke-linecap="round" fill="none" opacity=".7"/></g>'
            f'<rect x="28" y="88" width="144" height="32" rx="8" fill="{INK}"/><circle cx="{ex}" cy="{ey}" r="12.5" fill="{eye}"/><circle cx="{ex + 3 * look[0]}" cy="{ey + 3 * look[1]}" r="5" fill="{INK}"/>{belly}</g>')

# ---- Jack: about 200 wide, 270 high, his feet on x, y; he looks to the right
BLUE, BLUE2, COAT, COAT2, MINT, MINT2, SKIN, BOOT = '#6fd3f5', '#3a94c8', '#fbf8ef', '#cdd3e2', '#7fe8c0', '#3fae8b', '#f0b98d', '#3a2a35'
def shovel(x, y, turn, length=190):
    return (f'<g transform="translate({x} {y}) rotate({turn})"><rect x="-5" y="{-length}" width="10" height="{length}" rx="4" fill="#c98a4b"/><path d="M-20 {-length}H20V{-length + 12}H-20Z" fill="#8d5a2c"/>'
            f'<path d="M-25 -6H25V38Q25 62 0 76Q-25 62 -25 38Z" fill="#aeb6c6"/><path d="M0 -6H25V38Q25 62 0 76Z" fill="#7f889c"/></g>')
def head(x, y, turn=0):
    return (f'<g transform="translate({x} {y}) rotate({turn})"><circle cx="6" cy="2" r="25" fill="{SKIN}"/><path d="M28 0L38 8L28 13Z" fill="{SKIN}"/><ellipse cx="19" cy="-1" rx="3.6" ry="5.5" fill="{INK}"/>'
            f'<path d="M14 15Q20 19 26 15" stroke="#9c5a3c" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M-46 -30Q-26 -34 -10 -38Q24 -44 40 -14L12 -13Q-4 -4 2 16Q4 28 14 36L-24 40Q-34 4 -46 -30Z" fill="{BLUE}"/><path d="M-46 -30Q-30 -8 -20 40L-24 40Q-34 4 -46 -30ZM2 16Q4 28 14 36L-2 38Q-14 8 0 -8Q-2 4 2 16Z" fill="{BLUE2}"/></g>')
def sack(x, y, s=1, blue=False):
    a, b = ('#bfe0ff', '#5a8cff') if blue else (GOLD, ORANGE)
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-14 -46L14 -46L10 -30Q48 -14 44 22Q40 48 0 48Q-40 48 -44 22Q-48 -14 -10 -30Z" fill="#8a5a3a"/><path d="M10 -30Q48 -14 44 22Q40 48 0 48Q30 20 10 -30Z" fill="#623a28"/>'
            f'<path d="M-24 22L-28 4L-12 -8L6 -2L18 8L14 26L-6 32Z" fill="{b}"/><path d="M-14 18L-16 6L-6 0L6 6L6 18L-4 24Z" fill="{a}"/></g>')
def limb(points, colour, w): return f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def boot(x, y, turn): return f'<path transform="translate({x} {y}) rotate({turn})" d="M-13 -16H13V-2Q32 0 34 14H-13Z" fill="{BOOT}"/>'
def jack(x, y, s=1, pose='run', flip=False, turn_head=0):
    if pose == 'run':
        body = (limb('96,128 62,142 44,118', COAT2, 20) + limb('92,186 62,212 22,206', MINT2, 25) + boot(16, 206, 78) + sack(36, 88, .95)
                + limb('112,120 94,176', COAT, 56) + f'<path d="M126 146L112 204L66 194L76 168Z" fill="{COAT2}"/>' + limb('98,188 140,204 128,244', MINT, 27) + boot(128, 252, 0)
                + head(126, 72, turn_head) + shovel(246, 160, -72, 176) + limb('116,122 138,154 168,132', COAT, 21) + f'<circle cx="172" cy="129" r="12" fill="{SKIN}"/>'); w = 100
    elif pose == 'dig':
        body = (sack(46, 118, .9) + limb('92,188 76,218 72,246', MINT2, 27) + boot(74, 252, 0) + limb('100,188 124,216 122,246', MINT, 27) + boot(122, 252, 0)
                + limb('106,122 92,178', COAT, 56) + f'<path d="M122 150L118 206L64 206L68 164Z" fill="{COAT2}"/>' + shovel(188, 216, -20, 168) + head(126, 74, 14)
                + limb('112,120 146,142 164,152', COAT, 21) + f'<circle cx="166" cy="153" r="12" fill="{SKIN}"/>' + limb('100,124 122,128 142,96', COAT2, 20) + f'<circle cx="143" cy="92" r="12" fill="{SKIN}"/>'); w = 100
    elif pose == 'climb':
        body = (limb('88,120 58,96 56,62', COAT2, 20) + f'<circle cx="56" cy="56" r="12" fill="{SKIN}"/>' + limb('90,186 66,206 70,238', MINT2, 26) + boot(66, 246, 0)
                + limb('102,120 100,178', COAT, 56) + f'<path d="M128 150V204H72V160Z" fill="{COAT2}"/>' + limb('112,186 136,196 134,214', MINT, 26) + boot(132, 222, 0) + sack(100, 146, .92) + head(104, 74, -14)
                + limb('118,120 148,98 146,34', COAT, 21) + f'<circle cx="146" cy="28" r="12" fill="{SKIN}"/>'); w = 100
    return f'<g transform="translate({x} {y}) scale({-s if flip else s} {s}) translate({-w} -266)">{body}</g>'
