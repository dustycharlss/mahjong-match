
# Tile skins, extra backgrounds, thumbnails and swatches (Squid).
from mj_ui import *

SKINS = {
 'jade': dict(name='Jade', face='#D9EEDC', line='#B7D8C0', hi='#F0F7EE', edge='#3FA77E', edge_dk='#237A5A', edge_line='#124634', under='#B9D9C4',
              back='#1F7A5A', orn='#E4D9A8', select='#F2C230', hint='#4FA3E0'),
 'ivorynavy': dict(name='Ivory & Navy', face='#EFECE2', line='#D2CDBB', hi='#F6F0E0', edge='#3A5BA8', edge_dk='#233B78', edge_line='#101A3A', under='#C3CADC',
                   back='#1E2F5C', orn='#E9E1C8', select='#F2C230', hint='#6FD0E8'),
}
def sk_edge(k):
    x, y, w, h = EDGE_R; fx, fy, fw, fh = FACE
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{RAD}" fill="{k["edge_dk"]}" stroke="{k["edge_line"]}" stroke-width="2.5"/>'
            f'<rect x="{x+1.5}" y="{y}" width="{w-3}" height="{h-9}" rx="{RAD-1}" fill="{k["edge"]}"/>'
            f'<rect x="{fx}" y="{fy+3}" width="{fw}" height="{fh}" rx="{RAD}" fill="{k["under"]}"/>')
def sk_face(k, fill, line):
    fx, fy, fw, fh = FACE
    return (f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{RAD}" fill="{fill}" stroke="{k["edge_line"]}" stroke-width="2.5"/>'
            f'<rect x="{fx+5}" y="{fy+5}" width="{fw-10}" height="{fh-10}" rx="{RAD-5}" fill="none" stroke="{line}" stroke-width="2"/>')
def sk_base(k): return sk_edge(k) + sk_face(k, k['face'], k['line']) + f'<path d="M10,8 H78" stroke="{k["hi"]}" stroke-width="3" stroke-linecap="round" opacity="0.9"/>'
def sk_back(k):
    fx, fy, fw, fh = FACE
    b = sk_edge(k) + sk_face(k, k['back'], k['orn']); orn = ''
    for (cx, cy, sx_, sy_) in [(fx+13, fy+13, 1, 1), (fx+fw-13, fy+13, -1, 1), (fx+13, fy+fh-13, 1, -1), (fx+fw-13, fy+fh-13, -1, -1)]:
        orn += (f'<g transform="translate({cx},{cy}) scale({sx_},{sy_})" fill="none" stroke="{k["orn"]}" stroke-width="3" stroke-linecap="round">'
                f'<path d="M-3,10 A8,8 0 1 1 10,-3"/><circle cx="2" cy="2" r="2.5" fill="{k["orn"]}" stroke="none"/></g>')
    cx, cy = fx + fw / 2, fy + fh / 2
    orn += (f'<rect x="{cx-15}" y="{cy-15}" width="30" height="30" rx="4" transform="rotate(45 {cx} {cy})" fill="{k["orn"]}"/>'
            f'<rect x="{cx-9}" y="{cy-9}" width="18" height="18" rx="3" transform="rotate(45 {cx} {cy})" fill="{k["back"]}"/><circle cx="{cx}" cy="{cy}" r="4" fill="{k["orn"]}"/>')
    return b + orn

BGS = {
 'coral': dict(name='Sunset Coral', top='#DE9078', mid='#C8696B', bot='#8F4A66', pat='#C1706A', tbase='#CB7F6F', tpat='#BB6E62'),
 'indigo': dict(name='Night Indigo', top='#2F3472', mid='#262A62', bot='#161942', pat='#2A2F6C', tbase='#272B63', tpat='#30357A'),
}
def bg_tile_svg(t):
    T = 120; c = BGS[t]; b = f'<rect width="{T}" height="{T}" fill="{c["tbase"]}"/>'
    for (mx, my) in [(30, 30), (90, 90)]:
        for dx in (-T, 0, T):
            for dy in (-T, 0, T): b += cloud(mx + dx, my + dy, 1.0, c['tpat'])
    for (mx, my) in [(90, 30), (30, 90)]:
        for dx in (-T, 0, T):
            for dy in (-T, 0, T): b += f'<path transform="translate({mx+dx},{my+dy})" d="M0,-7 L7,0 L0,7 L-7,0 Z" fill="{c["tpat"]}"/>'
    return svg(b, T, T)
def bg_full_svg(t):
    c = BGS[t]; W, H = 360, 640
    b = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["top"]}"/><stop offset="0.55" stop-color="{c["mid"]}"/><stop offset="1" stop-color="{c["bot"]}"/></linearGradient>'
         f'<radialGradient id="v" cx="0.5" cy="0.45" r="0.75"><stop offset="0.6" stop-color="#0B0B22" stop-opacity="0"/><stop offset="1" stop-color="#0B0B22" stop-opacity="0.3"/></radialGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#g)"/>')
    if t == 'coral': b += '<circle cx="180" cy="620" r="170" fill="#F0B089" opacity="0.2"/>'
    b += '<g opacity="0.5">'
    for row in range(0, 12):
        for col in range(0, 7):
            x = col * 60 + (30 if row % 2 else 0); y = row * 60 + 10
            b += cloud(x, y, 1.0, c['pat']) if (row + col) % 2 == 0 else f'<path transform="translate({x},{y})" d="M0,-7 L7,0 L0,7 L-7,0 Z" fill="{c["pat"]}"/>'
    b += '</g>'
    if t == 'indigo':
        rng = random.Random(3)
        for _ in range(46):
            x = rng.uniform(6, 354); y = rng.uniform(6, 634); r = rng.choice([1.6, 2.2, 2.8])
            b += f'<path transform="translate({x:.1f},{y:.1f})" d="M0,-{r*1.6:.1f} L{r:.1f},0 L0,{r*1.6:.1f} L-{r:.1f},0 Z" fill="#6A70B8" opacity="0.7"/>'
        b += '<circle cx="296" cy="96" r="24" fill="#C9C6E0" opacity="0.42"/><circle cx="306" cy="88" r="21" fill="#2B2F68" opacity="0.9"/>'
    return svg(b + f'<rect width="{W}" height="{H}" fill="url(#v)"/>', W, H)

def thumb_tile_svg(base_body, face_body):
    return svg(f'<rect x="1" y="1" width="54" height="62" rx="12" fill="{TEAL_DK}" stroke="{GOLD}" stroke-width="2.5"/>'
               f'<g transform="translate(8.8,8) scale(0.4)">{base_body}{face_body}</g>', 56, 64)
def swatch_svg(a, b_):
    return svg(f'<circle cx="12" cy="12" r="10.5" fill="{a}"/><path d="M12,1.5 A10.5,10.5 0 0 1 12,22.5 Z" fill="{b_}"/><circle cx="12" cy="12" r="10.5" fill="none" stroke="{INK}" stroke-width="2"/>', 24, 24)

def build(R):
    for sid, k in SKINS.items():
        f = f'tiles/skins/{sid}'; g = f'skin_{sid}'
        R.add(g, f'{sid}_tile_base', (lambda k: lambda s: with_shadow(render(tsvg(sk_base(k)), TW, TH, s), s))(k), f)
        R.add(g, f'{sid}_tile_back', (lambda k: lambda s: with_shadow(render(tsvg(sk_back(k)), TW, TH, s), s))(k), f)
        R.add(g, f'{sid}_tile_edge', (lambda k: lambda s: with_shadow(render(tsvg(sk_edge(k)), TW, TH, s), s))(k), f)
        R.add(g, f'{sid}_overlay_select', (lambda k: lambda s: render(tsvg(overlay_rim(k['select'], 0.14)), TW, TH, s))(k), f)
        R.add(g, f'{sid}_overlay_hint', (lambda k: lambda s: render(tsvg(overlay_rim(k['hint'], 0.14)), TW, TH, s))(k), f)
        R.add(g, f'{sid}_overlay_blocked', lambda s: render(tsvg(blocked_svg()), TW, TH, s), f)
    for t in BGS:
        R.add('bg_' + t, f'bg_{t}_tile', (lambda t: lambda s: render(bg_tile_svg(t), 120, 120, s))(t), 'ui/background/themes')
        R.add('bg_' + t, f'bg_{t}_full_portrait', (lambda t: lambda s: render(bg_full_svg(t), 360, 640, s))(t), 'ui/background/themes')
    # thumbnails
    face = [b for fid, n, g_, b in FACES if fid == 'dragon_red'][0]
    R.add('thumbs', 'thumb_skin_classic', lambda s: render(thumb_tile_svg(BASE_SVG, face), 56, 64, s), 'ui/shop')
    for sid, k in SKINS.items():
        R.add('thumbs', f'thumb_skin_{sid}', (lambda k: lambda s: render(thumb_tile_svg(sk_base(k), face), 56, 64, s))(k), 'ui/shop')
    def bg_thumb(prefix):
        def mk(s):
            big = Image.open(f'{prefix}@3x.png').convert('RGBA')
            w, h = round(56 * s), round(80 * s)
            im = big.resize((w, h), Image.LANCZOS)
            m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=round(12 * s), fill=255)
            out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
            ring = render(svg(f'<rect x="1.25" y="1.25" width="53.5" height="77.5" rx="11" fill="none" stroke="{GOLD}" stroke-width="2.5"/>', 56, 80), 56, 80, s)
            return Image.alpha_composite(out, ring)
        return mk
    R.add('thumbs', 'thumb_bg_teal', bg_thumb(f'{OUT}/ui/background/bg_full_portrait'), 'ui/shop')
    for t in BGS:
        R.add('thumbs', f'thumb_bg_{t}', bg_thumb(f'{OUT}/ui/background/themes/bg_{t}_full_portrait'), 'ui/shop')
    R.add('thumbs', 'thumb_ring_selected', lambda s: render(svg(f'<rect x="2" y="2" width="52" height="60" rx="13" fill="none" stroke="{GOLD_LT}" stroke-width="4"/>', 56, 64), 56, 64, s), 'ui/shop')
    R.add('thumbs', 'thumb_locked_overlay', lambda s: render(svg('<rect x="1" y="1" width="54" height="62" rx="12" fill="#0B2427" opacity="0.55"/>' + padlock(28, 36, 1.0), 56, 64), 56, 64, s), 'ui/shop')
    sw = [('classic', CREAM, EDGE)] + [(sid, k['face'], k['edge']) for sid, k in SKINS.items()] + \
         [('bg_teal', TEAL_A_, TEAL_B_)] + [('bg_' + t, c['top'], c['bot']) for t, c in BGS.items()]
    for n, a, b_ in sw:
        R.add('thumbs', f'swatch_{n}', (lambda a, b_: lambda s: render(swatch_svg(a, b_), 24, 24, s))(a, b_), 'ui/shop')
TEAL_A_ = '#2A8186'; TEAL_B_ = '#17585B'
