
# Mocks and the expansion preview sheet (Squid). Run after gen_expansion.py and gen_slices.py.
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mj_ui import *
import part_world, part_skins
from PIL import ImageEnhance

LAY = json.load(open(f'{OUT}/layout-360x640pt.json'))
def ld(path, s=3): return Image.open(f'{OUT}/{path}{sx(s)}.png').convert('RGBA')
def text(d, xy, t, size, fill, anchor='mm', wght=600, shadow=None, stroke=0, sfill=INK):
    f = font(size, wght)
    if shadow: d.text((xy[0], xy[1] + max(2, size // 14)), t, font=f, fill=shadow, anchor=anchor)
    d.text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)
def nine(img, ins, tw, th):
    l, t, r, b = ins; w, h = img.size
    out = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    xs = [0, l, w - r, w]; ys = [0, t, h - b, h]; xd = [0, l, tw - r, tw]; yd = [0, t, th - b, th]
    for j in range(3):
        for i in range(3):
            part = img.crop((xs[i], ys[j], xs[i+1], ys[j+1])); dw, dh = xd[i+1] - xd[i], yd[j+1] - yd[j]
            if part.width == 0 or part.height == 0 or dw <= 0 or dh <= 0: continue
            if part.size != (dw, dh): part = part.resize((dw, dh), Image.NEAREST)
            out.paste(part, (xd[i], yd[j]))
    return out
S = 3
P = lambda v: round(v * S)

def header(img, title):
    h = LAY['header']
    img.alpha_composite(ld('ui/header/btn_back'), (P(h['btn_back'][0]), P(h['btn_back'][1])))
    img.alpha_composite(ld('ui/header/level_plate'), (P(h['level_plate'][0]), P(h['level_plate'][1])))
    text(ImageDraw.Draw(img), (P(180), P(44)), title, P(21), GOLD_LT)

def coin_counter(img, x, y, amount='1,250'):
    pill = ld('ui/coins/coin_pill'); img.alpha_composite(pill, (P(x + 4), P(y)))
    img.alpha_composite(ld('ui/coins/coin_small'), (P(x), P(y + 5))); img.alpha_composite(ld('ui/coins/btn_plus'), (P(x + 88), P(y)))
    text(ImageDraw.Draw(img), (P(x + 52), P(y + 19)), amount, P(18), GOLD_LT)

# ---------------- map mock ----------------
def map_mock():
    img = ld('ui/map/map_path_tile'); d = ImageDraw.Draw(img)
    for name, cx, by in [('tree', 52, 205), ('bush', 316, 175), ('flowers_pink', 60, 330), ('pond', 296, 438), ('rock', 36, 520), ('flowers_yellow', 300, 590), ('bush', 60, 596), ('tree', 318, 330)]:
        p = ld(f'ui/map/props/prop_{name}'); img.alpha_composite(p, (round(cx * S - p.width / 2), round(by * S - p.height)))
    header(img, 'Journey'); coin_counter(img, 10, 74)
    levels = {9: ('done', 3), 10: ('done', 2), 11: ('done', 3), 12: ('current', None), 13: ('locked', None), 14: ('locked', None), 15: ('locked', None)}
    for n, (kind, st) in levels.items():
        y = 360 - 80 * (n - 12); x = part_world.path_x(y)
        nm = {'done': f'node_completed_s{st}', 'current': 'node_current', 'locked': 'node_locked'}[kind]
        node = ld(f'ui/map/{nm}'); img.alpha_composite(node, (P(x - 36), P(y - 50)))
        d = ImageDraw.Draw(img)
        if kind == 'current':
            text(d, (P(x), P(y)), str(n), P(24), INK, wght=700)
            mk = ld('ui/map/marker_here'); img.alpha_composite(mk, (P(x - 18), P(y - 79)))
        elif kind == 'done': text(d, (P(x), P(y)), str(n), P(22), CREAM_HI, wght=700, stroke=max(1, S), sfill='#143F22')
    return img

# ---------------- gameplay mock with specials ----------------
def gameplay_mock():
    img = ld('ui/background/bg_full_portrait'); d = ImageDraw.Draw(img)
    header(img, 'Level 24')
    img.alpha_composite(ld('ui/header/btn_menu_dot'), (P(300), P(22)))
    tx, ty = LAY['tray_bar'][:2]; img.alpha_composite(ld('ui/tray/tray_bar'), (P(tx), P(ty)))
    base = ld('tiles/base/tile_base'); back = ld('tiles/base/tile_back'); sel = ld('tiles/base/overlay_select'); blk = ld('tiles/base/overlay_blocked')
    face = lambda fid: ld(f'tiles/faces/face_{fid}')
    sp = lambda n: ld(f'tiles/special/{n}')
    def tile(fid=None, ov=None, special=None, hidden=False, state=None, scale=1.0):
        if hidden: t = sp('tile_back_hidden')
        elif fid == 'BACK': t = back.copy()
        elif special: t = sp(f'tile_{special}')
        else: t = Image.alpha_composite(base, face(fid))
        if ov: t = Image.alpha_composite(t, sp(ov))
        if state: t = Image.alpha_composite(t, state)
        if scale != 1.0: t = t.resize((round(t.width * scale), round(t.height * scale)), Image.LANCZOS)
        return t
    for i, (fid, sk) in enumerate([('animal_panda', None), ('animal_panda', None), (None, 'special_wild')]):
        sx_, sy_, _, _ = LAY['tray_slots_rel'][i]
        img.alpha_composite(tile(fid, special=sk, scale=0.875), (P(tx + sx_), P(ty + sy_ + 1.5)))
    rnd = random.Random(11); ids = [f[0] for f in FACES]
    pitch = LAY['tile_board_pitch_pt']; x0, y0 = 18, 182
    layers = [[(c, r) for r in range(6) for c in range(7)], [(c, r) for r in range(5) for c in range(6)], [(c, r) for r in range(1, 3) for c in range(1, 4)]]
    rects = [[(x0 + li * 21 + c * pitch[0], y0 + li * 24 + r * pitch[1]) for c, r in cells] for li, cells in enumerate(layers)]
    covered = lambda li, x, y: li + 1 < len(rects) and any(abs(x - a) < 43 and abs(y - b) < 48 for a, b in rects[li + 1])
    over = {  # (layer, index) -> kwargs
      (2, 0): dict(special='special_bomb'), (2, 1): dict(special='special_wild'), (2, 2): dict(special='special_key'),
      (2, 3): dict(fid='flower_lotus', ov='overlay_ice'), (2, 4): dict(fid='animal_cat', ov='overlay_lock'), (2, 5): dict(special='special_slot_plus'),
      (1, 8): dict(hidden=True), (1, 15): dict(fid='fruit_cherries', ov='overlay_ice_cracked'), (1, 21): dict(special='special_wild_star'),
      (0, 0): dict(fid='BACK'), (0, 6): dict(fid='BACK'), (0, 17): dict(hidden=True), (0, 22): dict(fid='dot_5', ov='overlay_lock'), (0, 31): dict(fid='char_9', ov='overlay_ice'),
    }
    for li in range(3):
        for k, (x, y) in enumerate(rects[li]):
            kw = over.get((li, k), dict(fid=rnd.choice(ids)))
            kw = dict(kw); kw['state'] = blk if covered(li, x, y) else None
            img.alpha_composite(tile(**kw), (P(x), P(y)))
    b = LAY['boosters']
    for cx, name, badge in zip(b['centers_x'], ['shuffle', 'magnet', 'hint', 'undo'], ['badge_3', 'badge_plus', 'badge_2', 'badge_5']):
        img.alpha_composite(ld(f'ui/boosters/booster_{name}'), (P(cx - 32), P(b['centers_y'] - 33))); img.alpha_composite(ld(f'ui/boosters/{badge}'), (P(cx - 32 + 44), P(b['centers_y'] - 35)))
    # combo popup + a bomb-clear end frame
    img.alpha_composite(ld('ui/combo/combo_popup_x2_example'), (P(78), P(168)))
    return img

# ---------------- daily mock ----------------
def daily_mock():
    img = ld('ui/daily/daily_bg_full_portrait'); d = ImageDraw.Draw(img)
    img.alpha_composite(ld('ui/header/btn_back'), (P(12), P(22))); coin_counter(img, 228, 28)
    img.alpha_composite(ld('ui/daily/daily_header'), (P(10), P(84)))
    text(d, (P(180), P(84 + 32)), 'Daily Puzzle', P(26), CREAM_HI, wght=700, shadow='#3A2A1E')
    big = ld('ui/daily/daily_day_badge_large'); img.alpha_composite(big, (P(180 - 56), P(190)))
    text(d, (P(180), P(190 + 84)), '12', P(46), INK, wght=700)
    text(d, (P(180), P(190 + 118 + 24)), 'Saturday, December 12', P(18), CREAM_HI, wght=500)
    text(d, (P(180), P(360)), 'A fresh board every day.', P(18), '#C8DCDD', wght=500)
    states = ['done', 'done', 'done', 'normal', 'done', 'done', 'today']; nums = [6, 7, 8, 9, 10, 11, 12]; wk = 'SMTWTFS'
    for i, (st, n) in enumerate(zip(states, nums)):
        nm = {'normal': 'daily_day_badge', 'done': 'daily_day_badge_done', 'today': 'daily_day_badge_today'}[st]
        im = ld(f'ui/daily/{nm}'); sc = 0.86
        im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        x = 11 + i * 49.5; y = 392
        img.alpha_composite(im, (P(x), P(y)))
        text(d, (P(x + 28 * sc), P(y + 38 * sc)), str(n), P(15), INK, wght=700)
        text(d, (P(x + 28 * sc), P(y + 70)), wk[i], P(13), '#C8DCDD', wght=500)
    # play button (9-slice, live text) and reward
    btn = ld('ui/panels/btn_green_blank'); bw, bh = P(240), P(56)
    img.alpha_composite(nine(btn, [22 * S, 18 * S, 22 * S, 22 * S], bw, bh), (P(60), P(500)))
    text(d, (P(180), P(500 + 27)), "Play Today's Puzzle", P(20), CREAM_HI, wght=600, shadow='#0B2427')
    img.alpha_composite(ld('ui/coins/coin_large'), (P(118), P(572))); text(d, (P(190), P(596)), 'Reward: 50', P(20), GOLD_LT, anchor='lm', wght=600)
    img.alpha_composite(ld('ui/daily/check_done_small'), (P(300), P(582)))
    return img

os.makedirs(f'{OUT}/preview', exist_ok=True)
M = {'map': map_mock(), 'gameplay_specials': gameplay_mock(), 'daily': daily_mock()}
for k, im in M.items():
    save(im.convert('RGB'), f'{OUT}/preview/mock_{k}_1080x1920.png')
    print(k, os.path.getsize(f'{OUT}/preview/mock_{k}_1080x1920.png'))

# ---------------- preview sheet ----------------
W = 2000
sheet = Image.new('RGBA', (W, 5200), (24, 40, 42, 255)); dr = ImageDraw.Draw(sheet)
cur = [20]
def section(title):
    cur[0] += 10; text(dr, (20, cur[0] + 14), title, 26, GOLD_LT, anchor='lm', wght=600); cur[0] += 40
def flow(items, gap=16, bg=None):
    x = 20; y = cur[0]; rowh = 0
    for img, label in items:
        if x + img.width > W - 20: x = 20; y += rowh + 8; rowh = 0
        if bg: sheet.alpha_composite(Image.new('RGBA', img.size, bg), (x, y))
        sheet.alpha_composite(img, (x, y))
        lw = max(img.width, 70)
        text(dr, (x + img.width // 2, y + img.height + 11), label, 12, '#CFE3E3', wght=400)
        x += max(img.width, 70) + gap; rowh = max(rowh, img.height + 24)
    cur[0] = y + rowh + 6
def L2(path): return ld(path, 2)
def sc(img, f): return img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
text(dr, (20, 30), 'Mahjong Tile Match - expansion v3 (specials, map, daily, combo, coins, skins, backgrounds)', 28, CREAM_HI, anchor='lm')
cur[0] = 60
base2 = L2('tiles/base/tile_base')
lotus = Image.alpha_composite(base2, L2('tiles/faces/face_flower_lotus')); cat = Image.alpha_composite(base2, L2('tiles/faces/face_animal_cat')); c3 = Image.alpha_composite(base2, L2('tiles/faces/face_char_3'))
section('1. Special tiles (@2x), overlays and fx frames')
flow([(L2('tiles/special/tile_special_bomb'), 'bomb'), (L2('tiles/special/tile_special_wild'), 'wild (rainbow)'), (L2('tiles/special/tile_special_wild_star'), 'wild (star alt)'),
      (L2('tiles/special/tile_special_key'), 'key'), (L2('tiles/special/tile_special_slot_plus'), 'extra slot +1'), (L2('tiles/special/tile_back_hidden'), 'hidden back'), (L2('tiles/base/tile_back'), 'back (existing)'),
      (Image.alpha_composite(lotus, L2('tiles/special/overlay_ice')), 'overlay_ice'), (Image.alpha_composite(lotus, L2('tiles/special/overlay_ice_cracked')), 'ice_cracked'),
      (Image.alpha_composite(cat, L2('tiles/special/overlay_lock')), 'overlay_lock'), (Image.alpha_composite(cat, L2('tiles/special/overlay_lock_open')), 'lock_open'),
      (Image.alpha_composite(c3, L2('tiles/special/overlay_ice')), 'ice on char_3'),
      (sc(L2('tiles/special/fx_bomb_burst'), 0.6), 'fx burst'), (sc(L2('tiles/special/fx_bomb_dust'), 0.6), 'fx dust'), (sc(L2('tiles/special/fx_ice_shatter'), 0.6), 'fx shatter')])
section('2. Icons (32 px, shown at 2x) and intro cards')
flow([(L2(f'ui/special/icon_{n}'), n) for n in ['bomb', 'wild', 'key', 'lock', 'ice', 'slot_plus']])
flow([(sc(L2(f'ui/cards/card_{c}'), 0.36), c) for c in ['bomb', 'wild', 'ice', 'lock', 'key', 'slot', 'hidden']], gap=10)
section('3. Map pieces, coins, combo, daily')
flow([(sc(L2(f'ui/map/{n}'), 0.9), n.replace('node_', '')) for n in ['node_locked', 'node_current', 'node_completed_blank', 'node_completed_s0', 'node_completed_s1', 'node_completed_s2', 'node_completed_s3']]
     + [(L2('ui/map/marker_here'), 'marker'), (L2('ui/map/star_full'), 'star'), (L2('ui/map/star_empty'), 'slot'), (L2('ui/coins/coin_large'), 'coin L'), (L2('ui/coins/coin_small'), 'coin S'),
        (L2('ui/coins/coin_counter_example'), 'coin counter')])
flow([(L2(f'ui/map/props/prop_{n}'), n) for n in part_world.PROPS] + [(sc(L2('ui/map/map_path_tile'), 0.5), 'map tile (loops)'), (L2('ui/combo/combo_popup_x2_example'), 'combo x2 baked')])
flow([(sc(L2(f'ui/combo/combo_plate_x{n}'), 0.8), f'plate x{n}') for n in range(2, 6)] + [(sc(L2(f'ui/combo/combo_badge_x{n}'), 0.8), f'badge x{n}') for n in range(2, 6)])
flow([(sc(L2('ui/daily/daily_header'), 0.6), 'daily header'), (L2('ui/daily/daily_day_badge'), 'day'), (L2('ui/daily/daily_day_badge_today'), 'today'), (L2('ui/daily/daily_day_badge_done'), 'done'),
      (sc(L2('ui/daily/daily_icon'), 0.8), 'home icon'), (sc(L2('ui/daily/daily_icon_dot'), 0.8), 'icon+dot'), (sc(L2('ui/daily/daily_icon_done'), 0.8), 'icon done'), (L2('ui/daily/check_done'), 'check'),
      (sc(L2('ui/daily/daily_bg_full_portrait'), 0.3), 'daily bg'), (L2('ui/daily/daily_bg_tile'), 'daily tile')])
section('4. Unlockables: tile skins on the same faces, backgrounds, shop thumbnails')
faces_show = ['dragon_red', 'flower_lotus', 'bam_3', 'char_3', 'wind_east', 'animal_panda']
for sid, name in [('classic', 'Classic cream'), ('jade', 'Jade'), ('ivorynavy', 'Ivory & Navy')]:
    pre = '' if sid == 'classic' else f'{sid}_'
    folder = 'tiles/base' if sid == 'classic' else f'tiles/skins/{sid}'
    bs = L2(f'{folder}/{pre}tile_base'); bk = L2(f'{folder}/{pre}tile_back'); ed = L2(f'{folder}/{pre}tile_edge') if sid != 'classic' else None
    ovs = {o: L2(f'{folder}/{pre}overlay_{o}') for o in ['select', 'hint', 'blocked']}
    dragon = Image.alpha_composite(bs, L2('tiles/faces/face_dragon_red'))
    items = [(bs, f'{name} base'), (bk, 'back')] + ([(ed, 'edge')] if ed else []) + [(Image.alpha_composite(dragon, ovs[o]), o) for o in ovs]
    items += [(Image.alpha_composite(bs, L2(f'tiles/faces/face_{f}')), f) for f in faces_show[1:]] + [(Image.alpha_composite(bs, L2('tiles/special/face_special_bomb')), 'bomb'), (Image.alpha_composite(bs, L2('tiles/special/face_special_key')), 'key')]
    flow(items, gap=8)
flow([(L2('ui/background/bg_pattern_tile'), 'teal tile'), (L2('ui/background/themes/bg_coral_tile'), 'coral tile'), (L2('ui/background/themes/bg_indigo_tile'), 'indigo tile'),
      (sc(L2('ui/background/bg_full_portrait'), 0.28), 'teal'), (sc(L2('ui/background/themes/bg_coral_full_portrait'), 0.28), 'coral'), (sc(L2('ui/background/themes/bg_indigo_full_portrait'), 0.28), 'indigo')]
     + [(L2(f'ui/shop/{n}'), n.replace('thumb_', '')) for n in ['thumb_skin_classic', 'thumb_skin_jade', 'thumb_skin_ivorynavy', 'thumb_bg_teal', 'thumb_bg_coral', 'thumb_bg_indigo', 'thumb_ring_selected', 'thumb_locked_overlay']]
     + [(L2(f'ui/shop/swatch_{n}'), n) for n in ['classic', 'jade', 'ivorynavy', 'bg_teal', 'bg_coral', 'bg_indigo']])
section('5. Mock screens (1080x1920 at 28%): map, gameplay with specials + combo popup, daily')
flow([(M[k].resize((302, 538), Image.LANCZOS), k) for k in ['map', 'gameplay_specials', 'daily']], gap=24)
sheet = sheet.crop((0, 0, W, cur[0] + 10))
path = f'{OUT}/preview/preview_expansion.png'
save(sheet.convert('RGB'), path)
if os.path.getsize(path) > 1_400_000:
    save(sheet.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT).convert('RGB'), path)
print('sheet', sheet.size, os.path.getsize(path))
