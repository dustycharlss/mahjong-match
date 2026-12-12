
# Special tiles, fx frames, icons and intro cards (Squid).
from mj_ui import *

ICE_T = '#BFE4F5'; ICE_D = '#2F5F8A'; ICE_M = '#6FB6DE'; ICE_L = '#CDE8F4'; ICE_W = '#E2F0F6'
BOMB_BODY = '#3E3B58'; BOMB_HI = '#8C88B0'; BOMB_CAP = '#6C6A85'

def bomb_body():
    return (f'<path d="M62,39 C65,32 66,29 69,25" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M62,39 C65,32 66,29 69,25" fill="none" stroke="{BROWN}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<circle cx="42" cy="60" r="26" fill="{BOMB_BODY}" {SW}/>'
            f'<g transform="translate(58,43) rotate(45)"><rect x="-8" y="-6" width="16" height="11" rx="3" fill="{BOMB_CAP}" {SW}/></g>'
            f'<ellipse cx="31" cy="50" rx="6" ry="10" transform="rotate(35 31 50)" fill="{BOMB_HI}"/>'
            + starpoly(71, 19, 10.5, 8, 0.5, YELLOW, INK, 2.4)
            + f'<circle cx="71" cy="19" r="3.6" fill="{ORANGE}"/>')

def cloud_shape(cx, cy, sc=1.0):
    parts = [(-8, 2, 6.5), (0, -3, 9), (8, 2, 6.5)]
    ink = ''.join(f'<circle cx="{cx+x*sc:.1f}" cy="{cy+y*sc:.1f}" r="{(r+2.4)*sc:.1f}" fill="{INK}"/>' for x, y, r in parts)
    ink += f'<rect x="{cx-14*sc-2.4:.1f}" y="{cy+1*sc:.1f}" width="{28*sc+4.8:.1f}" height="{9*sc+2.4:.1f}" rx="{5*sc:.1f}" fill="{INK}"/>'
    fil = ''.join(f'<circle cx="{cx+x*sc:.1f}" cy="{cy+y*sc:.1f}" r="{r*sc:.1f}" fill="{CREAM_HI}"/>' for x, y, r in parts)
    fil += f'<rect x="{cx-14*sc:.1f}" y="{cy+1*sc:.1f}" width="{28*sc:.1f}" height="{9*sc:.1f}" rx="{5*sc:.1f}" fill="{CREAM_HI}"/>'
    return ink + fil

def wild_body():
    cx, cy = 45, 68
    cols = [RED, ORANGE, YELLOW, GREEN, BLUE]
    radii = [31, 25.5, 20, 14.5, 9]
    arcs = lambda r, w, c: f'<path d="M{cx-r},{cy} A{r},{r} 0 0 1 {cx+r},{cy}" fill="none" stroke="{c}" stroke-width="{w}"/>'
    b = arcs(20, 27.5 + 5, INK)
    for r, c in zip(radii, cols): b += arcs(r, 5.6, c)
    b += cloud_shape(cx - 20, cy + 2, 0.95) + cloud_shape(cx + 20, cy + 2, 0.95)
    return f'<g transform="translate(45,70) scale(0.9) translate(-45,-66)">{b}</g>'

def wild_star_body():
    return (starpoly(45, 53, 38, 5, 0.5, GOLD_LT, INK, 2.8)
            + starpoly(45, 53, 22, 5, 0.5, '#EE9C2B', INK, 2.2)
            + starpoly(16, 22, 8, 4, 0.4, CREAM_HI, INK, 2.0) + starpoly(76, 24, 7, 4, 0.4, CREAM_HI, INK, 2.0))

def key_body():
    return (f'<rect x="38.5" y="40" width="13" height="48" rx="5" fill="{INK}"/><rect x="41.5" y="42" width="7" height="44" rx="3" fill="{GOLD_LT}"/>'
            f'<rect x="44" y="60" width="20" height="14" rx="4" fill="{INK}"/><rect x="46" y="62.5" width="14" height="9" rx="2.5" fill="{GOLD_LT}"/>'
            f'<rect x="44" y="75" width="15" height="12" rx="4" fill="{INK}"/><rect x="46" y="77.5" width="9" height="7" rx="2" fill="{GOLD_LT}"/>'
            f'<circle cx="45" cy="29" r="12" fill="none" stroke="{INK}" stroke-width="14"/>'
            f'<circle cx="45" cy="29" r="12" fill="none" stroke="{GOLD_LT}" stroke-width="8"/>'
            f'<path d="M36,25 A9.5,9.5 0 0 1 43,19" fill="none" stroke="{CREAM_HI}" stroke-width="2.4" stroke-linecap="round"/>')

def slot_body():
    b = (f'<circle cx="45" cy="34" r="22" fill="{GREEN}" {SW}/>' + latin('+1', 45, 43.5, 28, CREAM_HI, '700')
         + f'<rect x="10" y="64" width="70" height="26" rx="7" fill="{TRAY}" stroke="{GOLD}" stroke-width="2.6"/>')
    for i in range(7):
        c = GREEN_LT if i == 6 else SLOT
        b += f'<rect x="{14.5+i*9.0:.1f}" y="69" width="7" height="16" rx="2.2" fill="{c}"/>'
    return b

TRAY = '#7A2226'; SLOT = '#4E1417'

def ice_body(cracked=False):
    fx, fy, fw, fh = FACE
    op = 0.17 if cracked else 0.26
    b = f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{RAD}" fill="{ICE_T}" opacity="{op}"/>'
    b += f'<rect x="{fx+2.5}" y="{fy+2.5}" width="{fw-5}" height="{fh-5}" rx="{RAD-2.5}" fill="none" stroke="{ICE_M}" stroke-width="5" opacity="0.9"/>'
    b += f'<rect x="{fx+0.5}" y="{fy+0.5}" width="{fw-1}" height="{fh-1}" rx="{RAD-0.5}" fill="none" stroke="{ICE_D}" stroke-width="1.8"/>'
    b += f'<g fill="{ICE_W}" opacity="{0.3 if cracked else 0.45}"><path d="M6,6 H28 L6,32 Z"/><path d="M84,92 H64 L84,68 Z"/></g>'
    b += f'<g stroke="{ICE_W}" stroke-width="3" stroke-linecap="round" opacity="0.6"><path d="M14,44 L21,37"/><path d="M71,62 L78,55"/></g>'
    ic = [(12, 24, 17), (34, 46, 12), (58, 70, 15), (72, 84, 10)]
    if cracked: ic = [ic[0], ic[2], ic[3]]
    for x1, x2, h in ic:
        b += f'<path d="M{x1},3 L{x2},3 L{(x1+x2)/2:.0f},{3+h} Z" fill="{ICE_L}" stroke="{ICE_D}" stroke-width="1.6" stroke-linejoin="round"/>'
    if cracked:
        for d in ['M80,6 L67,21 L72,33 L58,47 L61,58', 'M10,92 L24,79 L19,69 L31,58']:
            b += f'<path d="{d}" fill="none" stroke="{ICE_W}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>'
            b += f'<path d="{d}" fill="none" stroke="{ICE_D}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        b += f'<path d="M34,5 L38,10 L33,14" fill="none" stroke="{ICE_D}" stroke-width="1.8" stroke-linecap="round"/>'
    return b

def lock_body(open_=False):
    fx, fy, fw, fh = FACE
    tint = '' if open_ else f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{RAD}" fill="#5E7480" opacity="0.16"/>'
    return tint + padlock(65, 71, 1.15, open_)

def hidden_mark():
    return f'<circle cx="45" cy="50" r="17" fill="{BACK_ORN}" {SW}/>' + latin('?', 45, 59.5, 28, BACK_RED, '700')

def fx_burst():
    cx = cy = 48
    return (f'<g opacity="0.88">' + starpoly(cx, cy, 46, 14, 0.68, ORANGE, INK, 2.2) + starpoly(cx, cy, 31, 14, 0.7, YELLOW, YELLOW, 1)
            + f'<circle cx="{cx}" cy="{cy}" r="13" fill="#F2D9A0"/></g>')
def fx_dust():
    b = '<g opacity="0.72">'
    for k in range(8):
        a = math.radians(k * 45 + 10); x = 48 + 31 * math.cos(a); y = 48 + 31 * math.sin(a)
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{10 + (k % 2) * 2}" fill="#C9C1D4" stroke="#6E6784" stroke-width="2.2"/>'
    return b + '</g>'
def fx_shatter():
    rng = random.Random(5); b = ''
    for k in range(11):
        a = math.radians(k * 360 / 11 + rng.uniform(-8, 8)); d = rng.uniform(20, 40); s = rng.uniform(7, 12)
        cx = 48 + d * math.cos(a); cy = 48 + d * math.sin(a); r0 = rng.uniform(0, 360)
        pts = []
        for j in range(3):
            aa = math.radians(r0 + j * 120 + rng.uniform(-18, 18)); rr = s * rng.uniform(0.8, 1.25)
            pts.append(f'{cx+rr*math.cos(aa):.1f},{cy+rr*math.sin(aa):.1f}')
        b += f'<polygon points="{" ".join(pts)}" fill="{ICE_L}" stroke="{ICE_D}" stroke-width="2" stroke-linejoin="round"/>'
    return f'<g opacity="0.92">{b}</g>'

def ice_icon_body():
    return (f'<rect x="18" y="22" width="54" height="58" rx="12" fill="{ICE_T}" {SW}/>'
            f'<path d="M24,30 H44 L24,56 Z" fill="{ICE_W}" opacity="0.8"/><path d="M66,72 H50 L66,52 Z" fill="{ICE_W}" opacity="0.8"/>'
            f'<path d="M30,12 L34,24 M45,8 L45,24 M60,12 L56,24" stroke="{ICE_D}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M30,12 L34,24 M45,8 L45,24 M60,12 L56,24" stroke="{ICE_L}" stroke-width="2" stroke-linecap="round"/>')

def icon_svg(inner, sc=0.31):
    return svg(f'<circle cx="16" cy="16" r="15" fill="{CREAM}" stroke="{EDGE_LINE}" stroke-width="1.6"/>'
               f'<g transform="translate(16,16.6) scale({sc}) translate(-45,-50)">{inner}</g>', 32, 32)

CARD_W, CARD_H = 300, 380
def card_frame_svg():
    rib, rib_dk = '#2F8F93', '#1F6F73'
    return (f'<rect x="8" y="34" width="{CARD_W-16}" height="{CARD_H-40}" rx="24" fill="#0B2427" opacity="0.30" transform="translate(0,5)"/>'
            f'<rect x="8" y="34" width="{CARD_W-16}" height="{CARD_H-40}" rx="24" fill="{CREAM}" stroke="#3A2A1E" stroke-width="3"/>'
            f'<rect x="16" y="42" width="{CARD_W-32}" height="{CARD_H-56}" rx="18" fill="none" stroke="{CREAM_LINE}" stroke-width="2.5"/>'
            f'<path d="M14,28 L38,28 L38,70 L14,70 L24,49 Z" fill="{rib_dk}" stroke="#3A2A1E" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M{CARD_W-14},28 L{CARD_W-38},28 L{CARD_W-38},70 L{CARD_W-14},70 L{CARD_W-24},49 Z" fill="{rib_dk}" stroke="#3A2A1E" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="30" y="14" width="{CARD_W-60}" height="50" rx="10" fill="{rib}" stroke="#3A2A1E" stroke-width="3"/>'
            f'<rect x="38" y="19" width="{CARD_W-76}" height="8" rx="4" fill="#F6F0E0" opacity="0.18"/>')

CARDS = [  # id, title, copy (editable live text), tile layers
 ('bomb', 'Bomb', 'Match it to blow up the tiles around it.'),
 ('wild', 'Wild Tile', 'It counts as any tile in a set of three.'),
 ('ice', 'Frozen Tile', 'Clear a set next to it twice to break the ice.'),
 ('lock', 'Locked Tile', 'Pick up the key tile to unlock it.'),
 ('key', 'Key Tile', 'Match the key to open a locked tile.'),
 ('slot', 'Extra Slot', 'Match it to add one more tray slot.'),
 ('hidden', 'Hidden Tile', 'It flips face up once nothing covers it.'),
]

def build(R):
    BASE = {s: Image.open(f'{OUT}/tiles/base/tile_base{sx(s)}.png').convert('RGBA') for s in SCALES}
    rt = lambda body: (lambda s: render(tsvg(body), TW, TH, s))
    faces = [('special_bomb', 'Bomb', bomb_body()), ('special_wild', 'Wild (rainbow)', wild_body()),
             ('special_wild_star', 'Wild (star, alt art)', wild_star_body()), ('special_key', 'Key', key_body()),
             ('special_slot_plus', 'Extra Slot +1', slot_body())]
    for sid, name, body in faces:
        R.add('special', f'face_{sid}', rt(body), 'tiles/special')
    for sid, name, body in faces:
        R.add('special', f'tile_{sid}', (lambda sid: lambda s: Image.alpha_composite(BASE[s], R.img('special', f'face_{sid}', s)))(sid), 'tiles/special')
    R.add('special', 'overlay_ice', rt(ice_body(False)), 'tiles/special')
    R.add('special', 'overlay_ice_cracked', rt(ice_body(True)), 'tiles/special')
    R.add('special', 'overlay_lock', rt(lock_body(False)), 'tiles/special')
    R.add('special', 'overlay_lock_open', rt(lock_body(True)), 'tiles/special')
    R.add('special', 'tile_back_hidden', lambda s: with_shadow(render(tsvg(back_svg() + hidden_mark()), TW, TH, s), s), 'tiles/special')
    fxr = lambda body: (lambda s: render(svg(body, 96, 96), 96, 96, s))
    R.add('special', 'fx_bomb_burst', fxr(fx_burst()), 'tiles/special')
    R.add('special', 'fx_bomb_dust', fxr(fx_dust()), 'tiles/special')
    R.add('special', 'fx_ice_shatter', fxr(fx_shatter()), 'tiles/special')
    # icons 32x32
    icons = [('bomb', bomb_body()), ('wild', wild_body()), ('key', key_body()), ('lock', padlock(45, 60, 1.8)), ('ice', ice_icon_body()), ('slot_plus', slot_body())]
    for n, body in icons:
        R.add('icons', f'icon_{n}', (lambda b: lambda s: render(icon_svg(b), 32, 32, s))(body), 'ui/special')
    # ---- cards ----
    R.add('cards', 'card_9slice', lambda s: render(svg(card_frame_svg(), CARD_W, CARD_H), CARD_W, CARD_H, s), 'ui/cards')
    R.add('cards', 'card_art_plate', lambda s: render(svg('<rect x="2" y="2" width="172" height="132" rx="18" fill="#E9DDBF" stroke="#D2C29A" stroke-width="2.5"/>', 176, 136), 176, 136, s), 'ui/cards')
    R.add('cards', 'btn_gotit', lambda s: render(btn_svg('green', 'Got it'), BTN_W, BTN_H, s), 'ui/cards')
    def big(layers, s, back=False):
        k = 2 * s
        base = with_shadow(render(tsvg(layers[0]), TW, TH, k), k)
        for body in layers[1:]: base = Image.alpha_composite(base, render(tsvg(body), TW, TH, k))
        return base
    BIG = {
      'bomb': [BASE_SVG, bomb_body()], 'wild': [BASE_SVG, wild_body()],
      'ice': [BASE_SVG, FD_LOTUS, ice_body(False)], 'lock': [BASE_SVG, FD_CHERRY, lock_body(False)],
      'key': [BASE_SVG, key_body()], 'slot': [BASE_SVG, slot_body()],
      'hidden': [back_svg() + hidden_mark()],
    }
    for cid, title, copy in CARDS:
        R.add('cards', f'card_bigtile_{cid}', (lambda cid: lambda s: big(BIG[cid], s))(cid), 'ui/cards')
    def compose(cid, title, copy, s):
        frame = R.img('cards', 'card_9slice', s).copy()
        P = lambda v: round(v * s)
        frame.alpha_composite(R.img('cards', 'card_art_plate', s), (P(62), P(80)))
        frame.alpha_composite(R.img('cards', f'card_bigtile_{cid}', s), (P(102), P(88)))
        d = ImageDraw.Draw(frame)
        f = font(24 * s, 600); d.text((P(150), P(41.5)), title, font=f, fill='#3A2A1E', anchor='mm')
        d.text((P(150), P(39.5)), title, font=f, fill=CREAM_HI, anchor='mm')
        f2 = font(19 * s, 500); words = copy.split(); lines = []; cur = ''
        for w in words:
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=f2) <= P(244): cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
        for i, ln in enumerate(lines[:2]): d.text((P(150), P(238 + i * 25)), ln, font=f2, fill=INK, anchor='mm')
        frame.alpha_composite(R.img('cards', 'btn_gotit', s), (P(88), P(304)))
        return frame
    for cid, title, copy in CARDS:
        R.add('cards_full', f'card_{cid}', (lambda a, b, c: lambda s: compose(a, b, c, s))(cid, title, copy), 'ui/cards')
    return faces, icons

# lotus / cherries faces used under the ice and lock examples
FD_LOTUS = [b for fid, n, g, b in FACES if fid == 'flower_lotus'][0]
FD_CHERRY = [b for fid, n, g, b in FACES if fid == 'fruit_cherries'][0]
