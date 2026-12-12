
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mj_common import OUT, FACES, FREDOKA, save
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
L = json.load(open(f'{OUT}/layout-360x640pt.json'))
def font(size, wght=600):
    f = ImageFont.truetype(FREDOKA, size)
    try: f.set_variation_by_axes([wght, 100])
    except Exception: pass
    return f
def ld(path, s):
    suf = '' if s == 1 else f'@{s}x'
    return Image.open(f'{OUT}/{path}{suf}.png').convert('RGBA')
def text(d, xy, t, size, fill, anchor='mm', wght=600, shadow=None):
    f = font(size, wght)
    if shadow: d.text((xy[0], xy[1]+max(2,size//14)), t, font=f, fill=shadow, anchor=anchor)
    d.text(xy, t, font=f, fill=fill, anchor=anchor)

def gameplay(S=3):
    img = ld('ui/background/bg_full_portrait', S)
    P = lambda v: round(v*S)
    h = L['header']
    img.alpha_composite(ld('ui/header/btn_back', S), (P(h['btn_back'][0]), P(h['btn_back'][1])))
    img.alpha_composite(ld('ui/header/level_plate', S), (P(h['level_plate'][0]), P(h['level_plate'][1])))
    img.alpha_composite(ld('ui/header/btn_menu_dot', S), (P(h['btn_menu'][0]), P(h['btn_menu'][1])))
    d = ImageDraw.Draw(img)
    text(d, (P(180), P(44)), 'Level 12', P(21), '#F2C14E')
    tx, ty = L['tray_bar'][:2]
    img.alpha_composite(ld('ui/tray/tray_bar', S), (P(tx), P(ty)))
    base = ld('tiles/base/tile_base', S); back = ld('tiles/base/tile_back', S)
    sel = ld('tiles/base/overlay_select', S); hint = ld('tiles/base/overlay_hint', S); blk = ld('tiles/base/overlay_blocked', S)
    faces = {fid: ld(f'tiles/faces/face_{fid}', S) for fid,_,_,_ in FACES}
    def tile(fid, state=None, scale=1.0):
        t = back.copy() if fid == 'BACK' else Image.alpha_composite(base, faces[fid])
        if state: t = Image.alpha_composite(t, state)
        if scale != 1.0: t = t.resize((round(t.width*scale), round(t.height*scale)), Image.LANCZOS)
        return t
    for i, fid in enumerate(['animal_bunny', 'animal_bunny', 'fruit_cherries']):
        sx, sy, sw, sh = L['tray_slots_rel'][i]
        img.alpha_composite(tile(fid, scale=0.875), (P(tx+sx), P(ty+sy+1.5)))
    rnd = random.Random(7); ids = [f[0] for f in FACES]
    pitch = L['tile_board_pitch_pt']; x0, y0 = 18, 182
    layers = [ [(c, r) for r in range(6) for c in range(7)],
               [(c, r) for r in range(5) for c in range(6)],
               [(c, r) for r in range(1, 3) for c in range(1, 4)] ]
    rects = []
    for li, cells in enumerate(layers):
        ox, oy = x0 + li*21, y0 + li*24
        rects.append([(ox + c*pitch[0], oy + r*pitch[1]) for c, r in cells])
    def covered(li, x, y):
        if li + 1 >= len(rects): return False
        return any(abs(x-a) < 43 and abs(y-b) < 48 for a, b in rects[li+1])
    top_free = [k for k in range(len(rects[2]))]
    for li in range(3):
        for k, (x, y) in enumerate(rects[li]):
            fid = rnd.choice(ids)
            if li == 0 and k in (0, 6): fid = 'BACK'
            state = blk if covered(li, x, y) else None
            if li == 2 and k == 1: state = sel
            if li == 2 and k == 5: state = hint
            img.alpha_composite(tile(fid, state), (P(x), P(y)))
    b = L['boosters']
    for cx, name, badge in zip(b['centers_x'], ['shuffle', 'magnet', 'hint', 'undo'], ['badge_3', 'badge_plus', 'badge_2', 'badge_5']):
        bx, by = cx - 32, b['centers_y'] - 33
        img.alpha_composite(ld(f'ui/boosters/booster_{name}', S), (P(bx), P(by)))
        img.alpha_composite(ld(f'ui/boosters/{badge}', S), (P(bx+44), P(by-2)))
    return img

def panel(win, S=2):
    pn = L['panel']
    img = ld('ui/panels/panel_win' if win else 'ui/panels/panel_lose', S)
    d = ImageDraw.Draw(img); P = lambda v: round(v*S)
    text(d, (P(150), P(40)), 'Well Done!' if win else 'Tray Full', P(24), '#F6F0E0', shadow='#3A2A1E')
    bx, by, bw, bh = pn['body_text_rect']
    text(d, (P(150), P(185)), 'Level 12 cleared!' if win else 'So close!', P(22), '#2B2233')
    text(d, (P(150), P(218)), 'Moves: 48' if win else 'Try again?', P(18), '#6B5135', wght=500)
    for (x, y, w, h), nm in zip(pn['button_slots'], ['home', 'next' if win else 'retry']):
        img.alpha_composite(ld(f'ui/panels/btn_{nm}', S), (P(x), P(y)))
    return img

os.makedirs(f'{OUT}/preview', exist_ok=True)
g = gameplay(3); save(g.convert('RGB'), f'{OUT}/preview/mock_gameplay_1080x1920.png')
for win in (True, False):
    m = ImageEnhance.Brightness(g.convert('RGB')).enhance(0.45).convert('RGBA')
    p3 = panel(win, 3); m.alpha_composite(p3, ((1080-p3.width)//2, 330))
    save(m.convert('RGB'), f'{OUT}/preview/mock_{"win" if win else "lose"}_1080x1920.png')

# ---- preview sheet ----
W, H = 1900, 1110
sh = Image.new('RGBA', (W, H), (24, 40, 42, 255)); d = ImageDraw.Draw(sh)
text(d, (20, 34), 'Mahjong Tile Match - original art v1  (36 faces, @2x shown)', 30, '#F2C14E', anchor='lm')
base2 = ld('tiles/base/tile_base', 2)
for i, (fid, name, grp, _) in enumerate(FACES):
    cx, cy = 20 + (i % 6)*150, 70 + (i // 6)*172
    t = Image.alpha_composite(base2, ld(f'tiles/faces/face_{fid}', 2))
    sh.alpha_composite(t, (cx + 27, cy))
    text(d, (cx + 75, cy + 134), name, 17, '#F4EAD2')
    text(d, (cx + 75, cy + 155), f'#{i:02d} {fid}', 13, '#9FC7C9', wght=400)
gs = g.resize((540, 960), Image.LANCZOS); sh.alpha_composite(gs, (930, 70))
text(d, (1200, 1050), 'Gameplay mock (1080x1920 shown at 50%)', 18, '#9FC7C9', wght=500)
for k, win in enumerate((True, False)):
    p = panel(win, 2); p = p.resize((round(p.width*0.6), round(p.height*0.6)), Image.LANCZOS)
    sh.alpha_composite(p, (1500 + k*200 - k*200, 70 + k*(p.height + 10)))
# states strip
sx, sy = 1500, 70 + 2*(round(760*0.6) + 10) + 10
text(d, (sx, sy), 'States: base / back / selected / hint / blocked', 15, '#9FC7C9', anchor='lm', wght=500)
f0 = ld('tiles/faces/face_animal_panda', 2)
st = [base2, ld('tiles/base/tile_back', 2)] + [Image.alpha_composite(Image.alpha_composite(base2, f0), ld(f'tiles/base/overlay_{o}', 2)) for o in ('select', 'hint', 'blocked')]
for k, t in enumerate(st):
    t = t.resize((72, 90), Image.LANCZOS); sh.alpha_composite(t, (sx + k*78, sy + 14))
p = f'{OUT}/preview/preview_sheet.png'
save(sh.convert('RGB'), p)
if os.path.getsize(p) > 1_400_000:
    save(sh.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT).convert('RGB'), p)
print('sheet', os.path.getsize(p), 'mock', os.path.getsize(f'{OUT}/preview/mock_gameplay_1080x1920.png'))
