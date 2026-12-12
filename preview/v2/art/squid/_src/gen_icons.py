
# Icons, splash and 9-slice data for the mahjong PWA (Squid). Run after gen_assets.py.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mj_common import *
from PIL import Image, ImageDraw, ImageFont

def font(size, wght=600):
    f = ImageFont.truetype(FREDOKA, size)
    try: f.set_variation_by_axes([wght, 100])
    except Exception: pass
    return f

FD = {fid: body for fid, name, g, body in FACES}
def tile_img(fid, px_scale):
    base = with_shadow(render(tsvg(BASE_SVG), TW, TH, px_scale), px_scale)
    return Image.alpha_composite(base, render(tsvg(FD[fid]), TW, TH, px_scale))

def bg_square(size, motif_scale=1.0):
    """full-bleed teal with the soft pattern, drawn in a 512 design space"""
    k = size / 512
    b = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL_A}"/><stop offset="1" stop-color="{TEAL_B}"/></linearGradient></defs>'
         f'<rect width="512" height="512" fill="url(#g)"/><g opacity="0.6">')
    for row in range(-1, 7):
        for col in range(-1, 7):
            x = col*90 + (45 if row % 2 else 0); y = row*90
            b += cloud(x, y, 1.3, '#13494C') if (row+col) % 2 == 0 else f'<path transform="translate({x},{y})" d="M0,-9 L9,0 L0,9 L-9,0 Z" fill="#13494C"/>'
    b += '</g>'
    return render(svg(b, 512, 512), 512, 512, k)

TEAL_A = '#2A8186'; TEAL_B = '#17585B'
PAT = '#16575A'
def cloud(x, y, sc=1.0, col=PAT, w=3.2):
    return (f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round">'
            f'<path d="M-22,6 A11,11 0 1 1 -4,-6 A6,6 0 1 1 -12,-2"/>'
            f'<path d="M22,6 A11,11 0 1 0 4,-6 A6,6 0 1 0 12,-2"/>'
            f'<path d="M-26,12 H26"/><circle cx="0" cy="-18" r="2.5" fill="{col}" stroke="none"/></g>')


def stack(size, spread=1.0):
    """three cream tiles: lotus (left, tilted), plum (right, tilted), red dragon in front"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    u = size / 512 * spread  # tile pixel scale relative to a 512 icon
    def place(fid, cx, cy, ang, h):
        t = tile_img(fid, h / TH)
        t = t.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(t, (round(cx - t.width/2), round(cy - t.height/2)))
    place('flower_lotus', size/2 - 118*u, size/2 + 6*u, 14, 290*u)
    place('flower_plum', size/2 + 118*u, size/2 + 6*u, -14, 290*u)
    place('dragon_red', size/2, size/2 + 18*u, 0, 330*u)
    return img

def rounded_mask(size, radius):
    m = Image.new('L', (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size-1, size-1], radius=radius, fill=255)
    return m

os.makedirs(f'{OUT}/icons', exist_ok=True)
def icon_any(size):
    bg = bg_square(size)
    st = stack(size, 1.0)
    icon = Image.alpha_composite(bg, st)
    # gold ring inset, static
    ring = render(svg(f'<rect x="14" y="14" width="484" height="484" rx="96" fill="none" stroke="{GOLD}" stroke-width="8" opacity="0.9"/>', 512, 512), 512, 512, size/512)
    icon = Image.alpha_composite(icon, ring)
    icon.putalpha(rounded_mask(size, round(size*0.22)))
    return icon

for s in (192, 512):
    save(icon_any(s), f'{OUT}/icons/icon-{s}.png')

def icon_maskable(size=512):
    bg = bg_square(size)
    st = stack(size, 0.72)   # motif shrinks into the central 80% safe circle
    return Image.alpha_composite(bg, st).convert('RGB')
save(icon_maskable(), f'{OUT}/icons/icon-maskable-512.png')

def apple(size=180):
    ic = Image.alpha_composite(bg_square(size), stack(size, 1.0)).convert('RGB')  # opaque, square; iOS rounds it
    return ic
save(apple(), f'{OUT}/icons/apple-touch-icon-180.png')

# ---------- splash 1080x1920 ----------
TITLE = 'Mahjong Match'
def splash(with_text=True):
    W, H = 1080, 1920
    bg = Image.open(f'{OUT}/ui/background/bg_full_portrait@3x.png').convert('RGBA').resize((W, H), Image.LANCZOS)
    st = stack(1000, 1.0)
    bg.alpha_composite(st, ((W-1000)//2, 560))
    if with_text:
        d = ImageDraw.Draw(bg)
        f = font(128, 600)
        # soft dark shadow then gold title, static
        d.text((W/2 + 6, 430 + 8), TITLE, font=f, fill='#0B2427', anchor='mm')
        d.text((W/2, 430), TITLE, font=f, fill=GOLD_LT, anchor='mm', stroke_width=6, stroke_fill='#3A2A1E')
    return bg.convert('RGB')
save(splash(True), f'{OUT}/icons/splash-1080x1920.png')
save(splash(False), f'{OUT}/icons/splash-1080x1920-notext.png')

manifest = {
  "name": "Mahjong Match", "short_name": "Mahjong", "display": "standalone", "orientation": "portrait",
  "background_color": "#17585B", "theme_color": "#1F6F73",
  "icons": [
    {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
json.dump(manifest, open(f'{OUT}/icons/manifest-snippet.json', 'w'), indent=2)

# ---------- icons preview ----------
pv = Image.new('RGB', (1500, 1040), (24, 40, 42)); d = ImageDraw.Draw(pv)
def lab(x, y, t): d.text((x, y), t, font=font(24, 500), fill='#F4EAD2', anchor='mm')
i512 = Image.open(f'{OUT}/icons/icon-512.png').convert('RGBA'); pv.paste(i512, (40, 60), i512); lab(296, 600, 'icon-512 (any)')
m = Image.open(f'{OUT}/icons/icon-maskable-512.png').convert('RGB'); pv.paste(m, (600, 60))
dd = ImageDraw.Draw(pv)
dd.ellipse([600+51, 60+51, 600+461, 60+461], outline='#F2C14E', width=3)
dd.rectangle([600+51, 60+51, 600+461, 60+461], outline='#4FA3E0', width=2)
lab(856, 600, 'maskable 512 (safe zone marked)')
i192 = Image.open(f'{OUT}/icons/icon-192.png').convert('RGBA'); pv.paste(i192, (1180, 60), i192); lab(1276, 280, 'icon-192')
ap = Image.open(f'{OUT}/icons/apple-touch-icon-180.png').convert('RGB'); pv.paste(ap, (1186, 330)); lab(1276, 540, 'apple-touch 180')
for k, (nm, t) in enumerate([('splash-1080x1920-notext.png', 'splash, no text'), ('splash-1080x1920.png', 'splash 1080x1920')]):
    s = Image.open(f'{OUT}/icons/{nm}').convert('RGB').resize((225, 400), Image.LANCZOS)
    pv.paste(s, (40 + k*280, 640)); lab(152 + k*280, 1000, t)
save(pv, f'{OUT}/preview/preview_icons.png')
print('icons done')
