
# Map, daily puzzle, combo popup and coin art (Squid).
from mj_ui import *

GROUND = '#1F6F73'; SAND = '#DCCB9E'; SAND_DK = '#B9A672'; PATH_LINE = '#0F3F42'
MAP_W, MAP_H = 360, 640
def path_x(y): return 180 + 70 * math.sin(2 * math.pi * y / MAP_H)

def bush_svg(x, y, sc=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({sc})">'
            f'<ellipse cx="0" cy="10" rx="22" ry="6" fill="#0B2427" opacity="0.25"/>'
            f'<circle cx="-10" cy="2" r="10" fill="#2F8F5B" stroke="#1E6B45" stroke-width="2"/><circle cx="10" cy="3" r="10" fill="#2F8F5B" stroke="#1E6B45" stroke-width="2"/>'
            f'<circle cx="0" cy="-5" r="12" fill="#3AA06A" stroke="#1E6B45" stroke-width="2"/><circle cx="-4" cy="-8" r="3" fill="#7DCB6A" opacity="0.7"/></g>')
def flower_svg(x, y, col, sc=1.0):
    pet = ''.join(f'<circle cx="{4.2*math.cos(math.radians(a)):.1f}" cy="{4.2*math.sin(math.radians(a)):.1f}" r="3" fill="{col}"/>' for a in range(0, 360, 72))
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sc})">{pet}<circle r="2.4" fill="{YELLOW if col != YELLOW else ORANGE}"/></g>'
def tuft_svg(x, y):
    return f'<path d="M{x:.1f},{y:.1f} l-3,-8 l3,4 l3,-8 l3,8" fill="none" stroke="#2D8C87" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'

def map_tile_svg():
    rng = random.Random(21)
    def wrap(fn, y):
        return ''.join(fn(yy) for yy in (y - MAP_H, y, y + MAP_H) if -50 < yy < MAP_H + 50)
    b = [f'<rect width="{MAP_W}" height="{MAP_H}" fill="{GROUND}"/>']
    n = 0
    while n < 14:
        x = rng.uniform(0, 360); y = rng.uniform(0, 640); r = rng.uniform(30, 55)
        if abs(x - path_x(y)) > 60 + r * 0.3:
            b.append(wrap(lambda yy: f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{r:.1f}" fill="#1B6569"/>', y)); n += 1
    pts = ' L'.join(f'{path_x(y):.1f},{y}' for y in range(-40, 681, 8))
    for w, c in [(46, PATH_LINE), (38, SAND)]:
        b.append(f'<path d="M{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
    b.append(f'<path d="M{pts}" fill="none" stroke="{SAND_DK}" stroke-width="4" stroke-dasharray="3 12" stroke-linecap="round" opacity="0.8"/>')
    for y in range(0, 640, 19):
        off = rng.uniform(-13, 13); px = path_x(y) + off
        b.append(wrap(lambda yy: f'<ellipse cx="{px:.1f}" cy="{yy:.1f}" rx="3.2" ry="2.2" fill="#EBDDB6" stroke="{SAND_DK}" stroke-width="1"/>', y))
    items = []
    while len(items) < 34:
        x = rng.uniform(8, 352); y = rng.uniform(0, 640)
        if abs(x - path_x(y)) < 54: continue
        items.append((rng.choice(['bush', 'pink', 'yellow', 'tuft', 'tuft', 'white']), x, y, rng.uniform(0.85, 1.2)))
    for kind, x, y, sc in items:
        if kind == 'bush': fn = lambda yy: bush_svg(x, yy, sc)
        elif kind == 'tuft': fn = lambda yy: tuft_svg(x, yy)
        else:
            col = {'pink': PINK, 'yellow': YELLOW, 'white': CREAM_HI}[kind]
            fn = lambda yy: flower_svg(x, yy, col, sc)
        b.append(wrap(fn, y))
    return svg(''.join(b), MAP_W, MAP_H)

# ---- nodes ----
NW, NH, NCX, NCY = 72, 80, 36, 50
def node_svg(kind, stars=None):
    b = f'<circle cx="{NCX}" cy="{NCY+3}" r="24" fill="#0B2427" opacity="0.3"/>'
    if kind == 'locked':
        b += (f'<circle cx="{NCX}" cy="{NCY}" r="24" fill="#6B7C82" stroke="{INK}" stroke-width="2.8"/><circle cx="{NCX}" cy="{NCY}" r="19" fill="none" stroke="#8A9AA0" stroke-width="2"/>'
              + padlock(NCX, NCY + 1, 0.85))
    elif kind == 'current':
        b = (f'<circle cx="{NCX}" cy="{NCY}" r="31" fill="none" stroke="#F2C66A" stroke-width="5" opacity="0.35"/>' + b +
             f'<circle cx="{NCX}" cy="{NCY}" r="25" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/><circle cx="{NCX}" cy="{NCY}" r="20" fill="none" stroke="#C9861A" stroke-width="2.5"/>')
    else:
        b += (f'<circle cx="{NCX}" cy="{NCY}" r="24" fill="#237A3B" stroke="{INK}" stroke-width="2.8"/><circle cx="{NCX}" cy="{NCY}" r="19" fill="none" stroke="#3E9B4F" stroke-width="2"/>')
        if stars is not None:
            for i, (x, y, r) in enumerate([(14, 24, 9), (36, 14, 11), (58, 24, 9)]):
                b += starpoly(x, y, r, 5, 0.48, GOLD_LT if i < stars else '#1B5E62', ICON_DK, 2.4)
    return svg(b, NW, NH)

def marker_svg():
    return svg(f'<path d="M18,46 C6,30 4,24 4,17 A14,14 0 0 1 32,17 C32,24 30,30 18,46 Z" fill="{RED}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
               f'<circle cx="18" cy="17" r="6.5" fill="{CREAM_HI}" stroke="{INK}" stroke-width="2"/>', 36, 48)
def star_svg(full):
    return svg(starpoly(10, 10.5, 9, 5, 0.48, GOLD_LT if full else '#1B5E62', ICON_DK, 2.2), 20, 20)

def shadow_ell(cx, cy, rx, ry): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#0B2427" opacity="0.25"/>'
PROPS = {
 'bush': (56, 40, lambda: bush_svg(28, 22, 1.0)),
 'tree': (56, 76, lambda: (shadow_ell(28, 70, 20, 5) + f'<rect x="23" y="40" width="10" height="30" rx="3" fill="{BROWN}" stroke="{INK}" stroke-width="2.4"/>'
          f'<circle cx="17" cy="32" r="14" fill="#2F8F5B" stroke="#1E6B45" stroke-width="2.4"/><circle cx="39" cy="32" r="14" fill="#2F8F5B" stroke="#1E6B45" stroke-width="2.4"/>'
          f'<circle cx="28" cy="20" r="16" fill="#3AA06A" stroke="#1E6B45" stroke-width="2.4"/><circle cx="22" cy="15" r="4" fill="#7DCB6A" opacity="0.7"/>')),
 'flowers_pink': (40, 36, lambda: (shadow_ell(20, 31, 15, 4) + ''.join(f'<path d="M{x},32 L{x},{y+4}" stroke="#1E6B45" stroke-width="3" stroke-linecap="round"/>' + flower_svg(x, y, PINK, 1.5) for x, y in [(10, 16), (20, 9), (30, 17)]))),
 'flowers_yellow': (40, 36, lambda: (shadow_ell(20, 31, 15, 4) + ''.join(f'<path d="M{x},32 L{x},{y+4}" stroke="#1E6B45" stroke-width="3" stroke-linecap="round"/>' + flower_svg(x, y, YELLOW, 1.5) for x, y in [(10, 17), (20, 9), (30, 16)]))),
 'rock': (44, 30, lambda: (shadow_ell(22, 25, 18, 4) + f'<path d="M4,24 L8,12 L18,5 L32,6 L40,15 L40,24 Z" fill="#8FA3A6" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
          f'<path d="M8,12 L18,5 L24,14 L14,22 Z" fill="#A9BABC"/><path d="M24,14 L32,6 L40,15 L38,22 Z" fill="#76898C"/>')),
 'pond': (76, 46, lambda: (f'<ellipse cx="38" cy="26" rx="34" ry="17" fill="#0B2427" opacity="0.25"/><ellipse cx="38" cy="23" rx="33" ry="17" fill="#4F9FC8" stroke="{INK}" stroke-width="2.6"/>'
          f'<ellipse cx="38" cy="23" rx="24" ry="11" fill="#6FB6DE"/><path d="M24,22 q6,-4 12,0 M42,26 q6,-4 12,0" fill="none" stroke="#CDE8F4" stroke-width="2.2" stroke-linecap="round"/>'
          f'<path d="M64,18 L64,6 M69,20 L71,8" stroke="#1E6B45" stroke-width="3" stroke-linecap="round"/>')),
}

# ---- daily ----
def day_badge_svg(kind):
    band = {'normal': RED, 'today': ORANGE, 'done': GREEN_DK}[kind]
    b = (f'<rect x="5" y="9" width="46" height="52" rx="9" fill="#0B2427" opacity="0.28"/>'
         f'<rect x="4" y="6" width="48" height="52" rx="9" fill="{CREAM}" stroke="{INK}" stroke-width="2.6"/>'
         f'<path d="M4,15 A9,9 0 0 1 13,6 H43 A9,9 0 0 1 52,15 V24 H4 Z" fill="{band}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
         f'<rect x="14" y="1" width="6" height="12" rx="3" fill="{EDGE}" stroke="{INK}" stroke-width="2"/><rect x="36" y="1" width="6" height="12" rx="3" fill="{EDGE}" stroke="{INK}" stroke-width="2"/>')
    if kind == 'today': b += f'<rect x="1.5" y="3" width="53" height="58" rx="11" fill="none" stroke="{GOLD_LT}" stroke-width="3.5"/>'
    if kind == 'done':
        b += f'<circle cx="43" cy="50" r="11" fill="{GREEN}" stroke="{INK}" stroke-width="2.4"/><path d="M37.5,50 L41.5,54 L48.5,45.5" fill="none" stroke="{CREAM_HI}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(b, 56, 64)
def check_svg(size):
    return svg(f'<circle cx="16" cy="17" r="14" fill="#0B2427" opacity="0.28"/><circle cx="16" cy="16" r="14" fill="{GREEN}" stroke="{INK}" stroke-width="2.4"/>'
               f'<path d="M9.5,16.5 L14,21 L22.5,11" fill="none" stroke="{CREAM_HI}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>', 32, 34) if size == 'l' else \
           svg(f'<circle cx="10" cy="10.5" r="9" fill="{GREEN}" stroke="{INK}" stroke-width="1.8"/><path d="M5.5,10.5 L9,14 L14.5,7" fill="none" stroke="{CREAM_HI}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>', 20, 21)
def daily_icon_svg(extra=''):
    ic = (f'<rect x="17" y="19" width="30" height="27" rx="5" fill="{GOLD_LT}" stroke="{ICON_DK}" stroke-width="2.5"/>'
          f'<path d="M17,24 A5,5 0 0 1 22,19 H42 A5,5 0 0 1 47,24 V28 H17 Z" fill="#C9861A" stroke="{ICON_DK}" stroke-width="2.5" stroke-linejoin="round"/>'
          f'<rect x="23" y="14" width="4" height="8" rx="2" fill="{CREAM_HI}" stroke="{ICON_DK}" stroke-width="1.8"/><rect x="37" y="14" width="4" height="8" rx="2" fill="{CREAM_HI}" stroke="{ICON_DK}" stroke-width="1.8"/>'
          + starpoly(32, 37.5, 6.5, 5, 0.48, CREAM_HI, ICON_DK, 1.6))
    b = (f'<circle cx="32" cy="34" r="29" fill="#0B2427" opacity="0.30"/><circle cx="32" cy="32" r="29" fill="{GOLD}" stroke="{ICON_DK}" stroke-width="2"/>'
         f'<circle cx="32" cy="32" r="24.5" fill="#4A2E1E"/><path d="M12,28 A20,20 0 0 1 52,28 A24,14 0 0 0 12,28 Z" fill="#6A4428"/>' + ic + extra)
    return svg(b, 64, 66)
def daily_header_svg():
    W, H = 340, 72
    return svg(f'<rect x="6" y="14" width="{W-12}" height="46" rx="14" fill="#0B2427" opacity="0.28" transform="translate(0,5)"/>'
               f'<path d="M2,22 L28,22 L28,62 L2,62 L13,42 Z" fill="#B9822A" stroke="#3A2A1E" stroke-width="2.5" stroke-linejoin="round"/>'
               f'<path d="M{W-2},22 L{W-28},22 L{W-28},62 L{W-2},62 L{W-13},42 Z" fill="#B9822A" stroke="#3A2A1E" stroke-width="2.5" stroke-linejoin="round"/>'
               f'<rect x="18" y="8" width="{W-36}" height="48" rx="13" fill="#E2A93B" stroke="#3A2A1E" stroke-width="3"/>'
               f'<rect x="28" y="14" width="{W-56}" height="9" rx="4.5" fill="#F6F0E0" opacity="0.2"/>', W, H)

DAILY_GRID = '#13494C'
def daily_bg_full_svg():
    b = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A8186"/><stop offset="1" stop-color="#17585B"/></linearGradient>'
         '<radialGradient id="v" cx="0.5" cy="0.45" r="0.75"><stop offset="0.6" stop-color="#0B2427" stop-opacity="0"/><stop offset="1" stop-color="#0B2427" stop-opacity="0.35"/></radialGradient></defs>'
         f'<rect width="360" height="640" fill="url(#g)"/><g opacity="0.55">')
    for r in range(0, 17):
        for c in range(0, 10):
            b += f'<rect x="{c*40+6}" y="{r*40+6}" width="28" height="28" rx="7" fill="{DAILY_GRID}"/>'
    return svg(b + '</g><rect width="360" height="640" fill="url(#v)"/>', 360, 640)
def daily_bg_tile_svg():
    b = f'<rect width="120" height="120" fill="{TEAL}"/>'
    for r in range(3):
        for c in range(3): b += f'<rect x="{c*40+6}" y="{r*40+6}" width="28" height="28" rx="7" fill="#1A6468"/>'
    return svg(b, 120, 120)

# ---- combo ----
COMBO = {2: ('#1F6E3A', '#2E9A4A'), 3: ('#1F4E94', '#2F6FC9'), 4: ('#5E3A94', '#7B4FB8'), 5: ('#A9461A', '#E07A2B')}
def combo_plate_svg(col):
    return svg(f'<rect x="2" y="6" width="176" height="46" rx="23" fill="#0B2427" opacity="0.3"/>'
               f'<rect x="2" y="2" width="176" height="46" rx="23" fill="{col}" stroke="{GOLD}" stroke-width="3"/>'
               f'<rect x="14" y="8" width="152" height="9" rx="4.5" fill="#F6F0E0" opacity="0.15"/>', 180, 56)
def combo_badge_svg(col):
    return svg(f'<circle cx="26" cy="28" r="24" fill="#0B2427" opacity="0.3"/><circle cx="26" cy="26" r="24" fill="{col}" stroke="{GOLD}" stroke-width="3.2"/>'
               f'<circle cx="26" cy="26" r="19" fill="none" stroke="#F6F0E0" stroke-width="1.6" opacity="0.35"/>', 52, 52)

# ---- coins ----
def coin_body():
    return (f'<circle cx="24" cy="26" r="22" fill="#0B2427" opacity="0.28"/><circle cx="24" cy="24" r="22" fill="{GOLD}" stroke="{ICON_DK}" stroke-width="3"/>'
            f'<circle cx="24" cy="24" r="17" fill="{GOLD_LT}" stroke="#C9861A" stroke-width="2"/>'
            f'<circle cx="24" cy="24" r="8" fill="none" stroke="#C9861A" stroke-width="4"/><circle cx="24" cy="24" r="2.6" fill="#C9861A"/>'
            f'<path d="M11,18 A15,15 0 0 1 20,10" fill="none" stroke="{CREAM_HI}" stroke-width="2.6" stroke-linecap="round" opacity="0.8"/>')
def coin_pill_svg():
    return svg(f'<rect x="2" y="5" width="112" height="32" rx="16" fill="#0B2427" opacity="0.3"/><rect x="2" y="2" width="112" height="32" rx="16" fill="{TEAL_DK}" stroke="{GOLD}" stroke-width="2.5"/>'
               f'<rect x="8" y="6" width="100" height="6" rx="3" fill="#F6F0E0" opacity="0.1"/>', 116, 40)
def btn_plus_svg():
    return svg(f'<circle cx="17" cy="19" r="15" fill="#0B2427" opacity="0.3"/><circle cx="17" cy="17" r="15" fill="#3E9B4F" stroke="{INK}" stroke-width="2.5"/>'
               f'<path d="M17,9.5 V24.5 M9.5,17 H24.5" stroke="{CREAM_HI}" stroke-width="4" stroke-linecap="round"/>', 34, 36)

def build(R):
    R.add('map', 'map_path_tile', lambda s: render(map_tile_svg(), MAP_W, MAP_H, s), 'ui/map')
    for kind, stars in [('locked', None), ('current', None), ('completed_blank', None)]:
        k = 'done' if kind.startswith('completed') else kind
        R.add('map', f'node_{kind}', (lambda k, st: lambda s: render(node_svg(k, st), NW, NH, s))(k, stars), 'ui/map')
    for n in range(4):
        R.add('map', f'node_completed_s{n}', (lambda n: lambda s: render(node_svg('done', n), NW, NH, s))(n), 'ui/map')
    R.add('map', 'marker_here', lambda s: render(marker_svg(), 36, 48, s), 'ui/map')
    R.add('map', 'star_full', lambda s: render(star_svg(True), 20, 20, s), 'ui/map')
    R.add('map', 'star_empty', lambda s: render(star_svg(False), 20, 20, s), 'ui/map')
    for n, (w, h, fn) in PROPS.items():
        R.add('map', f'prop_{n}', (lambda w, h, fn: lambda s: render(svg(fn(), w, h), w, h, s))(w, h, fn), 'ui/map/props')
    # daily
    R.add('daily', 'daily_bg_full_portrait', lambda s: render(daily_bg_full_svg(), 360, 640, s), 'ui/daily')
    R.add('daily', 'daily_bg_tile', lambda s: render(daily_bg_tile_svg(), 120, 120, s), 'ui/daily')
    R.add('daily', 'daily_header', lambda s: render(daily_header_svg(), 340, 72, s), 'ui/daily')
    for k in ('normal', 'today', 'done'):
        R.add('daily', f'daily_day_badge{"" if k == "normal" else "_" + k}', (lambda k: lambda s: render(day_badge_svg(k), 56, 64, s))(k), 'ui/daily')
    R.add('daily', 'daily_day_badge_large', lambda s: render(day_badge_svg('today'), 112, 128, s), 'ui/daily')
    R.add('daily', 'daily_icon', lambda s: render(daily_icon_svg(), 64, 66, s), 'ui/daily')
    R.add('daily', 'daily_icon_dot', lambda s: render(daily_icon_svg(f'<circle cx="52" cy="11" r="7.5" fill="{BADGE}" stroke="{CREAM_HI}" stroke-width="2.2"/>'), 64, 66, s), 'ui/daily')
    R.add('daily', 'daily_icon_done', lambda s: render(daily_icon_svg(f'<circle cx="51" cy="12" r="9" fill="{GREEN}" stroke="{CREAM_HI}" stroke-width="2.2"/><path d="M46.5,12 L50,15.5 L56,8.5" fill="none" stroke="{CREAM_HI}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'), 64, 66, s), 'ui/daily')
    R.add('daily', 'check_done', lambda s: render(check_svg('l'), 32, 34, s), 'ui/daily')
    R.add('daily', 'check_done_small', lambda s: render(check_svg('s'), 20, 21, s), 'ui/daily')
    # combo
    for n, (dk, lt) in COMBO.items():
        R.add('combo', f'combo_plate_x{n}', (lambda dk: lambda s: render(combo_plate_svg(dk), 180, 56, s))(dk), 'ui/combo')
        R.add('combo', f'combo_badge_x{n}', (lambda lt: lambda s: render(combo_badge_svg(lt), 52, 52, s))(lt), 'ui/combo')
    def combo_example(s):
        W, H = 204, 60; img = Image.new('RGBA', (round(W*s), round(H*s)), (0, 0, 0, 0)); P = lambda v: round(v*s)
        img.alpha_composite(R.img('combo', 'combo_plate_x2', s), (P(24), P(2))); img.alpha_composite(R.img('combo', 'combo_badge_x2', s), (P(0), P(4)))
        d = ImageDraw.Draw(img)
        d.text((P(26), P(30)), 'x2', font=font(24*s, 700), fill=CREAM_HI, anchor='mm', stroke_width=max(1, round(2.4*s)), stroke_fill=INK)
        d.text((P(24+90+14), P(28)), 'Combo!', font=font(26*s, 700), fill=CREAM_HI, anchor='mm', stroke_width=max(1, round(2.4*s)), stroke_fill=INK)
        return img
    R.add('combo', 'combo_popup_x2_example', combo_example, 'ui/combo')
    # coins
    R.add('coins', 'coin_large', lambda s: render(svg(coin_body(), 48, 48), 48, 48, s), 'ui/coins')
    R.add('coins', 'coin_small', lambda s: render(svg(coin_body(), 24, 24, '0 0 48 48'), 24, 24, s), 'ui/coins')
    R.add('coins', 'coin_pill', lambda s: render(coin_pill_svg(), 116, 40, s), 'ui/coins')
    R.add('coins', 'btn_plus', lambda s: render(btn_plus_svg(), 34, 36, s), 'ui/coins')
    def pill_example(s):
        P = lambda v: round(v*s); img = Image.new('RGBA', (P(124), P(40)), (0, 0, 0, 0))
        img.alpha_composite(R.img('coins', 'coin_pill', s), (P(4), P(0))); img.alpha_composite(R.img('coins', 'coin_small', s), (P(0), P(5)))
        img.alpha_composite(R.img('coins', 'btn_plus', s), (P(88), P(0)))
        ImageDraw.Draw(img).text((P(52), P(19)), '1,250', font=font(18*s, 600), fill=GOLD_LT, anchor='mm')
        return img
    R.add('coins', 'coin_counter_example', pill_example, 'ui/coins')
