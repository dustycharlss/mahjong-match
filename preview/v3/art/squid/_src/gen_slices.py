
# 9-slice data + stretch checks (Squid). Run after gen_assets.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mj_common import *
from PIL import Image
import numpy as np

# insets in CSS px (@1x): [left, top, right, bottom]
SLICES = {
  'panel_win_9slice':  {'file': 'ui/panels/panel_win_9slice',  'size_1x': [300, 380], 'inset': [44, 76, 44, 36], 'overlay': 'ui/panels/panel_overlay_stars'},
  'panel_lose_9slice': {'file': 'ui/panels/panel_lose_9slice', 'size_1x': [300, 380], 'inset': [44, 76, 44, 36], 'overlay': 'ui/panels/panel_overlay_tray'},
  'tray_frame':        {'file': 'ui/tray/tray_frame',          'size_1x': [348, 76],  'inset': [26, 24, 26, 26], 'overlay': 'ui/tray/tray_slot (x7, placed by layout)'},
  'level_plate':       {'file': 'ui/header/level_plate',       'size_1x': [180, 46],  'inset': [24, 22, 24, 24]},
  'btn_green_blank':   {'file': 'ui/panels/btn_green_blank',   'size_1x': [124, 56],  'inset': [22, 18, 22, 22]},
  'btn_orange_blank':  {'file': 'ui/panels/btn_orange_blank',  'size_1x': [124, 56],  'inset': [22, 18, 22, 22]},
  'btn_blue_blank':    {'file': 'ui/panels/btn_blue_blank',    'size_1x': [124, 56],  'inset': [22, 18, 22, 22]},
  'card_9slice':       {'file': 'ui/cards/card_9slice',       'size_1x': [300, 380], 'inset': [44, 76, 44, 36], 'overlay': 'ui/cards/card_art_plate + card_bigtile_<id> + live text + btn_gotit'},
  'coin_pill':         {'file': 'ui/coins/coin_pill',          'size_1x': [116, 40],  'inset': [20, 20, 20, 20], 'overlay': 'coin_small (left) + btn_plus (right) + live text; stretch horizontally only', 'horizontal_only': True},
  'combo_plate_x2':    {'file': 'ui/combo/combo_plate_x2',     'size_1x': [180, 56],  'inset': [28, 28, 28, 28], 'overlay': 'combo_badge_x2 on the left + live text; stretch horizontally only', 'horizontal_only': True},
  'combo_plate_x3':    {'file': 'ui/combo/combo_plate_x3',     'size_1x': [180, 56],  'inset': [28, 28, 28, 28], 'horizontal_only': True},
  'combo_plate_x4':    {'file': 'ui/combo/combo_plate_x4',     'size_1x': [180, 56],  'inset': [28, 28, 28, 28], 'horizontal_only': True},
  'combo_plate_x5':    {'file': 'ui/combo/combo_plate_x5',     'size_1x': [180, 56],  'inset': [28, 28, 28, 28], 'horizontal_only': True},
  'daily_header':      {'file': 'ui/daily/daily_header',       'size_1x': [340, 72],  'inset': [40, 36, 40, 36], 'overlay': 'live text; stretch horizontally only', 'horizontal_only': True},
}
def suf(s): return '' if s == 1 else f'@{s}x'

def nine(img, inset, tw, th):
    l, t, r, b = inset; w, h = img.size
    out = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    xs_src = [0, l, w-r, w]; ys_src = [0, t, h-b, h]
    xs_dst = [0, l, tw-r, tw]; ys_dst = [0, t, th-b, th]
    for j in range(3):
        for i in range(3):
            part = img.crop((xs_src[i], ys_src[j], xs_src[i+1], ys_src[j+1]))
            dw, dh = xs_dst[i+1]-xs_dst[i], ys_dst[j+1]-ys_dst[j]
            if part.width == 0 or part.height == 0 or dw <= 0 or dh <= 0: continue
            if part.size != (dw, dh): part = part.resize((dw, dh), Image.NEAREST)
            out.paste(part, (xs_dst[i], ys_dst[j]))
    return out

out = {'note': 'Insets are [left, top, right, bottom]. px_by_scale are source-image pixels for that scale (use as border-image-slice). css_border_width_px are the drawn border widths in CSS px (same at every DPR). fill = keep the middle.', 'slices': {}}
report = []
for name, d in SLICES.items():
    l, t, r, b = d['inset']
    e = {'file_1x': d['file'] + '.png', 'files': {f'@{s}x': d['file'] + suf(s) + '.png' for s in SCALES},
         'inset_css_px': d['inset'], 'px_by_scale': {f'@{s}x': [v*s for v in d['inset']] for s in SCALES},
         'css_border_image': {f'@{s}x': f'border-image: url("{d["file"] + suf(s)}.png") {t*s} {r*s} {b*s} {l*s} fill / {t}px {r}px {b}px {l}px stretch;' for s in SCALES}}
    if 'overlay' in d: e['overlay'] = d['overlay']
    e['stretch'] = 'horizontal only (keep height fixed)' if d.get('horizontal_only') else 'both directions'
    out['slices'][name] = e
    # stretch check: the stretched middle columns/rows must be uniform along the stretch axis
    for s in SCALES:
        img = np.asarray(Image.open(f'{OUT}/{d["file"]}{suf(s)}.png').convert('RGBA')).astype(int)
        h, w = img.shape[:2]
        mid = img[t*s:h-b*s, l*s:w-r*s]
        dx = (int(np.abs(np.diff(mid, axis=1)).max()) if np.diff(mid, axis=1).size else 0) if mid.shape[1] > 1 and mid.size else 0
        band_top = img[0:t*s, l*s:w-r*s]; band_bot = img[h-b*s:h, l*s:w-r*s]
        dxt = max((int(np.abs(np.diff(band_top, axis=1)).max()) if np.diff(band_top, axis=1).size else 0), (int(np.abs(np.diff(band_bot, axis=1)).max()) if np.diff(band_bot, axis=1).size else 0))
        side_l = img[t*s:h-b*s, 0:l*s]; side_r = img[t*s:h-b*s, w-r*s:w]
        dys = max((int(np.abs(np.diff(side_l, axis=0)).max()) if np.diff(side_l, axis=0).size else 0), (int(np.abs(np.diff(side_r, axis=0)).max()) if np.diff(side_r, axis=0).size else 0))
        report.append((name, s, int(dx), int(dxt), int(dys)))
json.dump(out, open(f'{OUT}/slices.json', 'w'), indent=1)
for x in report: print('slice-uniformity', x)

# demo sheet: original vs stretched wider/taller
tiles = []
for name, d in SLICES.items():
    img = Image.open(f'{OUT}/{d["file"]}@2x.png').convert('RGBA')
    ins = [v*2 for v in d['inset']]
    w, h = img.size
    st = nine(img, ins, round(w*1.25) if name != 'level_plate' else w+80, h + (60 if name.startswith('panel') or name.startswith('card') else 0))
    tiles.append((name, img, st))
Wd = max(a.width + b.width + 60 for _, a, b in tiles) + 20
Ht = sum(max(a.height, b.height) + 44 for _, a, b in tiles) + 20
sheet = Image.new('RGBA', (Wd, Ht), (24, 40, 42, 255))
from PIL import ImageDraw
dr = ImageDraw.Draw(sheet)
y = 20
for name, img, st in tiles:
    sheet.alpha_composite(img, (20, y)); sheet.alpha_composite(st, (40 + img.width, y))
    dr.text((20, y + max(img.height, st.height) + 6), f'{name}: original | 9-sliced larger', fill='#F4EAD2')
    y += max(img.height, st.height) + 44
save(sheet.convert('RGB'), f'{OUT}/check/nine_slice_demo.png')
