
import sys, json, math, os, itertools, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mj_common import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np

def font(size, wght=600):
    f = ImageFont.truetype(FREDOKA, size)
    try: f.set_variation_by_axes([wght, 100])
    except Exception: pass
    return f

# ======================= TILES =======================
SP = {}  # sprite registry: name -> {scale: Image}   (for atlases)
def reg(group, name, make, w, h, folder):
    SP.setdefault(group, {})[name] = {}
    for s in SCALES:
        img = make(s); SP[group][name][s] = img
        suf = '' if s == 1 else f'@{s}x'
        save(img, f'{OUT}/{folder}/{name}{suf}.png')

reg('tiles','tile_base', lambda s: with_shadow(render(tsvg(BASE_SVG),TW,TH,s), s), TW,TH,'tiles/base')
reg('tiles','tile_back', lambda s: with_shadow(render(tsvg(back_svg()),TW,TH,s), s), TW,TH,'tiles/base')
reg('tiles','overlay_select', lambda s: render(tsvg(overlay_rim('#F2C230',0.14)),TW,TH,s), TW,TH,'tiles/base')
reg('tiles','overlay_hint', lambda s: render(tsvg(overlay_rim('#4FA3E0',0.14)),TW,TH,s), TW,TH,'tiles/base')
reg('tiles','overlay_blocked', lambda s: render(tsvg(blocked_svg()),TW,TH,s), TW,TH,'tiles/base')
for fid,name,g,body in FACES:
    reg('tiles', f'face_{fid}', (lambda b: (lambda s: render(tsvg(b),TW,TH,s)))(body), TW,TH,'tiles/faces')
for fid,name,g,body in FACES:
    for s in SCALES:
        img = Image.alpha_composite(SP['tiles']['tile_base'][s], SP['tiles'][f'face_{fid}'][s])
        save(img, f'{OUT}/tiles/full/tile_{fid}{"" if s==1 else f"@{s}x"}.png')

# ======================= UI =======================
TEAL_A='#2A8186'; TEAL_B='#17585B'; PAT='#16575A'; TRAY='#7A2226'; TRAY_HI='#8E2C2F'; SLOT='#4E1417'
BTN_BROWN='#4A2E1E'; BTN_BROWN_HI='#6A4428'; ICON_DK='#3A2414'; BADGE='#D7372F'

def cloud(x, y, sc=1.0, col=PAT, w=3.2):
    return (f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round">'
            f'<path d="M-22,6 A11,11 0 1 1 -4,-6 A6,6 0 1 1 -12,-2"/>'
            f'<path d="M22,6 A11,11 0 1 0 4,-6 A6,6 0 1 0 12,-2"/>'
            f'<path d="M-26,12 H26"/><circle cx="0" cy="-18" r="2.5" fill="{col}" stroke="none"/></g>')

def bg_tile_svg():
    T=120; b=f'<rect width="{T}" height="{T}" fill="{TEAL}"/>'
    for (mx,my) in [(30,30),(90,90)]:
        for dx in (-T,0,T):
            for dy in (-T,0,T): b += cloud(mx+dx, my+dy)
    for (mx,my) in [(90,30),(30,90)]:
        for dx in (-T,0,T):
            for dy in (-T,0,T): b += f'<path transform="translate({mx+dx},{my+dy})" d="M0,-7 L7,0 L0,7 L-7,0 Z" fill="{PAT}"/>'
    return svg(b, T, T)
reg('ui','bg_pattern_tile', lambda s: render(bg_tile_svg(),120,120,s),120,120,'ui/background')

def bg_full_svg():
    W,H=360,640
    b = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL_A}"/><stop offset="1" stop-color="{TEAL_B}"/></linearGradient>'
         f'<radialGradient id="v" cx="0.5" cy="0.45" r="0.75"><stop offset="0.6" stop-color="#0B2427" stop-opacity="0"/><stop offset="1" stop-color="#0B2427" stop-opacity="0.35"/></radialGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#g)"/><g opacity="0.55">')
    for row in range(0, 12):
        for col in range(0, 7):
            x = col*60 + (30 if row%2 else 0); y = row*60 + 10
            b += cloud(x, y, 1.0, '#13494C') if (row+col)%2==0 else f'<path transform="translate({x},{y})" d="M0,-7 L7,0 L0,7 L-7,0 Z" fill="#13494C"/>'
    b += f'</g><rect width="{W}" height="{H}" fill="url(#v)"/>'
    return svg(b, W, H)
for s in SCALES:
    save(render(bg_full_svg(),360,640,s), f'{OUT}/ui/background/bg_full_portrait{"" if s==1 else f"@{s}x"}.png')

TRAY_W, TRAY_H = 348, 76
SLOT_W, SLOT_H, SLOT_X0, SLOT_PITCH, SLOT_Y = 42, 56, 9, 48, 10
def tray_svg():
    b = (f'<rect x="4" y="4" width="{TRAY_W-8}" height="{TRAY_H-8}" rx="18" fill="none" stroke="#F2C66A" stroke-width="7" opacity="0.30"/>'
         f'<rect x="4" y="4" width="{TRAY_W-8}" height="{TRAY_H-8}" rx="18" fill="{TRAY}" stroke="{GOLD}" stroke-width="3"/>'
         f'<rect x="8" y="7" width="{TRAY_W-16}" height="14" rx="7" fill="{TRAY_HI}"/>')
    for i in range(7):
        x = SLOT_X0 + i*SLOT_PITCH
        b += f'<rect x="{x}" y="{SLOT_Y}" width="{SLOT_W}" height="{SLOT_H}" rx="8" fill="{SLOT}" stroke="#3A0E10" stroke-width="1.5"/>'
    return svg(b, TRAY_W, TRAY_H)
reg('ui','tray_bar', lambda s: render(tray_svg(),TRAY_W,TRAY_H,s),TRAY_W,TRAY_H,'ui/tray')
def tray_frame_svg():
    return svg(f'<rect x="4" y="4" width="{TRAY_W-8}" height="{TRAY_H-8}" rx="18" fill="none" stroke="#F2C66A" stroke-width="7" opacity="0.30"/>'
         f'<rect x="4" y="4" width="{TRAY_W-8}" height="{TRAY_H-8}" rx="18" fill="{TRAY}" stroke="{GOLD}" stroke-width="3"/>'
         f'<rect x="8" y="7" width="{TRAY_W-16}" height="14" rx="7" fill="{TRAY_HI}"/>', TRAY_W, TRAY_H)
reg('ui','tray_frame', lambda s: render(tray_frame_svg(),TRAY_W,TRAY_H,s),TRAY_W,TRAY_H,'ui/tray')
reg('ui','tray_slot', lambda s: render(svg(f'<rect x="1" y="1" width="{SLOT_W}" height="{SLOT_H}" rx="8" fill="{SLOT}" stroke="#3A0E10" stroke-width="1.5"/>',SLOT_W+2,SLOT_H+2),SLOT_W+2,SLOT_H+2,s),SLOT_W+2,SLOT_H+2,'ui/tray')

def gold_stroke(d, w=6, extra=''):
    return (f'<path d="{d}" fill="none" stroke="{ICON_DK}" stroke-width="{w+4}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
            f'<path d="{d}" fill="none" stroke="{GOLD_LT}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
def gold_fill(d):
    return f'<path d="{d}" fill="{GOLD_LT}" stroke="{ICON_DK}" stroke-width="2.5" stroke-linejoin="round"/>'
ICONS = {
 'shuffle': gold_stroke('M16,24 C28,24 34,40 46,40') + gold_stroke('M16,40 C28,40 34,24 46,24') + gold_fill('M44,17 L52,24 L44,31 Z') + gold_fill('M44,33 L52,40 L44,47 Z'),
 'magnet': gold_stroke('M22,18 V32 A10,10 0 0 0 42,32 V18', 9) + f'<rect x="16.5" y="12" width="11" height="8" rx="2" fill="{CREAM_HI}" stroke="{ICON_DK}" stroke-width="2.5"/><rect x="36.5" y="12" width="11" height="8" rx="2" fill="{CREAM_HI}" stroke="{ICON_DK}" stroke-width="2.5"/>',
 'hint': (f'<circle cx="32" cy="27" r="12" fill="{GOLD_LT}" stroke="{ICON_DK}" stroke-width="2.5"/><path d="M27,34 L27,41 H37 L37,34" fill="{GOLD_LT}" stroke="{ICON_DK}" stroke-width="2.5" stroke-linejoin="round"/>'
          f'<rect x="26" y="41" width="12" height="7" rx="3" fill="#C9A874" stroke="{ICON_DK}" stroke-width="2.5"/><path d="M28,24 A5,5 0 0 1 33,20" fill="none" stroke="{CREAM_HI}" stroke-width="2.5" stroke-linecap="round"/>'
          + gold_stroke('M12,26 H15 M49,26 H52 M17,13 L19,15 M47,13 L45,15', 2.5)),
 'undo': gold_stroke('M24,24 H38 A10,10 0 0 1 38,44 H26', 6) + gold_fill('M25,15 L14,24 L25,33 Z'),
}
def booster_svg(icon, disabled=False):
    ring, body, hi = (GOLD, BTN_BROWN, BTN_BROWN_HI) if not disabled else ('#8A8A8A', '#4A4A4A', '#5E5E5E')
    ic = ICONS[icon]
    if disabled: ic = ic.replace(GOLD_LT, '#A8A8A8').replace(CREAM_HI, '#C8C8C8').replace('#C9A874', '#8E8E8E')
    b = (f'<circle cx="32" cy="34" r="29" fill="#0B2427" opacity="0.30"/><circle cx="32" cy="32" r="29" fill="{ring}" stroke="{ICON_DK}" stroke-width="2"/>'
         f'<circle cx="32" cy="32" r="24.5" fill="{body}"/><path d="M12,28 A20,20 0 0 1 52,28 A24,14 0 0 0 12,28 Z" fill="{hi}"/>' + ic)
    return svg(b, 64, 66)
for ic in ICONS:
    reg('ui', f'booster_{ic}', (lambda i: (lambda s: render(booster_svg(i),64,66,s)))(ic), 64,66,'ui/boosters')
    reg('ui', f'booster_{ic}_disabled', (lambda i: (lambda s: render(booster_svg(i,True),64,66,s)))(ic), 64,66,'ui/boosters')
def badge_svg(content):
    b = f'<circle cx="13" cy="13" r="11.5" fill="{BADGE}" stroke="{CREAM_HI}" stroke-width="2.5"/>' + content
    return svg(b, 26, 26)
reg('ui','badge_blank', lambda s: render(badge_svg(''),26,26,s),26,26,'ui/boosters')
reg('ui','badge_plus', lambda s: render(badge_svg(f'<path d="M13,7.5 V18.5 M7.5,13 H18.5" stroke="{CREAM_HI}" stroke-width="3.6" stroke-linecap="round"/>'),26,26,s),26,26,'ui/boosters')
for n in range(1,10):
    reg('ui', f'badge_{n}', (lambda n: (lambda s: render(badge_svg(latin(str(n),13,19,16,CREAM_HI)),26,26,s)))(n),26,26,'ui/boosters')

def round_btn(inner):
    return svg(f'<circle cx="24" cy="25.5" r="22" fill="#0B2427" opacity="0.3"/><circle cx="24" cy="24" r="22" fill="{TEAL_DK}" stroke="{GOLD}" stroke-width="2.5"/><circle cx="24" cy="24" r="18" fill="none" stroke="#2A7C80" stroke-width="1.5"/>' + inner, 48, 50)
BACK_I = gold_stroke('M29,14 L19,24 L29,34', 5)
MENU_I = gold_stroke('M15,17 H33 M15,24 H33 M15,31 H33', 4)
DOT = f'<circle cx="40" cy="8" r="6.5" fill="{BADGE}" stroke="{CREAM_HI}" stroke-width="2"/>'
reg('ui','btn_back', lambda s: render(round_btn(BACK_I),48,50,s),48,50,'ui/header')
reg('ui','btn_menu', lambda s: render(round_btn(MENU_I),48,50,s),48,50,'ui/header')
reg('ui','btn_menu_dot', lambda s: render(round_btn(MENU_I+DOT),48,50,s),48,50,'ui/header')
PLATE_W, PLATE_H = 180, 46
reg('ui','level_plate', lambda s: render(svg(f'<rect x="2" y="4" width="{PLATE_W-4}" height="{PLATE_H-6}" rx="20" fill="#0B2427" opacity="0.3"/><rect x="2" y="2" width="{PLATE_W-4}" height="{PLATE_H-6}" rx="20" fill="{TEAL_DK}" stroke="{GOLD}" stroke-width="2.5"/><rect x="7" y="7" width="{PLATE_W-14}" height="{PLATE_H-16}" rx="15" fill="none" stroke="#2A7C80" stroke-width="1.5"/>',PLATE_W,PLATE_H),PLATE_W,PLATE_H,s),PLATE_W,PLATE_H,'ui/header')

# Buttons 124x56
BTN_W, BTN_H = 124, 56
BTN_COLS = {'green':('#3E9B4F','#2A6E37','#5DB86C'), 'orange':('#E07A2B','#A9561A','#F0A05C'), 'blue':('#2F6FC9','#1F4E94','#5E95E0')}
def btn_svg(col, label=None):
    c, dk, lt = BTN_COLS[col]
    b = (f'<rect x="2" y="7" width="{BTN_W-4}" height="{BTN_H-9}" rx="16" fill="{dk}" stroke="{INK}" stroke-width="2.5"/>'
         f'<rect x="2" y="2" width="{BTN_W-4}" height="{BTN_H-12}" rx="16" fill="{c}" stroke="{INK}" stroke-width="2.5"/>'
         f'<rect x="12" y="7" width="{BTN_W-24}" height="9" rx="4.5" fill="{lt}" opacity="0.8"/>')
    if label:
        b += latin(label, BTN_W/2, 33.5, 22, '#0B2427').replace('<text', '<text opacity="0.35"', 1).replace(f'y="33.5"', 'y="35"')
        b += latin(label, BTN_W/2, 33, 22, CREAM_HI, '600')
    return svg(b, BTN_W, BTN_H)
for col in BTN_COLS:
    reg('ui', f'btn_{col}_blank', (lambda c: (lambda s: render(btn_svg(c),BTN_W,BTN_H,s)))(col), BTN_W,BTN_H,'ui/panels')
for lab,col in [('Next','green'),('Retry','orange'),('Home','blue'),('Play','green')]:
    reg('ui', f'btn_{lab.lower()}', (lambda c,l: (lambda s: render(btn_svg(c,l),BTN_W,BTN_H,s)))(col,lab), BTN_W,BTN_H,'ui/panels')

PANEL_W, PANEL_H = 300, 380
def star(cx, cy, r, fill=GOLD_LT):
    pts=[]
    for i in range(10):
        a = math.radians(-90 + i*36); rr = r if i%2==0 else r*0.48
        pts.append(f'{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{ICON_DK}" stroke-width="2.5" stroke-linejoin="round"/>'
def panel_frame_svg(win=True):
    rib, rib_dk = ('#E2A93B','#B9822A') if win else ('#5F7D8C','#435A66')
    return (f'<rect x="8" y="34" width="{PANEL_W-16}" height="{PANEL_H-40}" rx="24" fill="#0B2427" opacity="0.30" transform="translate(0,5)"/>'
         f'<rect x="8" y="34" width="{PANEL_W-16}" height="{PANEL_H-40}" rx="24" fill="{CREAM}" stroke="#3A2A1E" stroke-width="3"/>'
         f'<rect x="16" y="42" width="{PANEL_W-32}" height="{PANEL_H-56}" rx="18" fill="none" stroke="{CREAM_LINE}" stroke-width="2.5"/>'
         f'<path d="M14,28 L38,28 L38,70 L14,70 L24,49 Z" fill="{rib_dk}" stroke="#3A2A1E" stroke-width="2.5" stroke-linejoin="round"/>'
         f'<path d="M{PANEL_W-14},28 L{PANEL_W-38},28 L{PANEL_W-38},70 L{PANEL_W-14},70 L{PANEL_W-24},49 Z" fill="{rib_dk}" stroke="#3A2A1E" stroke-width="2.5" stroke-linejoin="round"/>'
         f'<rect x="30" y="14" width="{PANEL_W-60}" height="50" rx="10" fill="{rib}" stroke="#3A2A1E" stroke-width="3"/>'
         f'<rect x="38" y="19" width="{PANEL_W-76}" height="8" rx="4" fill="#F6F0E0" opacity="0.18"/>')
def panel_stars_svg():
    return star(96,110,22) + star(150,100,30) + star(204,110,22)
def panel_tray_svg():
    b = f'<rect x="70" y="92" width="160" height="40" rx="10" fill="{TRAY}" stroke="{GOLD}" stroke-width="2.5"/>'
    for i in range(7):
        b += f'<rect x="{78+i*21.4:.1f}" y="98" width="17" height="28" rx="4" fill="{CREAM}" stroke="{EDGE_LINE}" stroke-width="1.5"/><rect x="{78+i*21.4:.1f}" y="121" width="17" height="5" rx="2" fill="{EDGE}"/>'
    return b
def panel_svg(win=True):
    return panel_frame_svg(win) + (panel_stars_svg() if win else panel_tray_svg())
reg('ui','panel_win', lambda s: render(svg(panel_svg(True),PANEL_W,PANEL_H),PANEL_W,PANEL_H,s),PANEL_W,PANEL_H,'ui/panels')
reg('ui','panel_lose', lambda s: render(svg(panel_svg(False),PANEL_W,PANEL_H),PANEL_W,PANEL_H,s),PANEL_W,PANEL_H,'ui/panels')
# 9-slice versions: frame + ribbon only; ornaments as separate overlays on the same 300x380 canvas
reg('ui','panel_win_9slice', lambda s: render(svg(panel_frame_svg(True),PANEL_W,PANEL_H),PANEL_W,PANEL_H,s),PANEL_W,PANEL_H,'ui/panels')
reg('ui','panel_lose_9slice', lambda s: render(svg(panel_frame_svg(False),PANEL_W,PANEL_H),PANEL_W,PANEL_H,s),PANEL_W,PANEL_H,'ui/panels')
reg('ui','panel_overlay_stars', lambda s: render(svg(panel_stars_svg(),PANEL_W,PANEL_H),PANEL_W,PANEL_H,s),PANEL_W,PANEL_H,'ui/panels')
reg('ui','panel_overlay_tray', lambda s: render(svg(panel_tray_svg(),PANEL_W,PANEL_H),PANEL_W,PANEL_H,s),PANEL_W,PANEL_H,'ui/panels')

# ======================= ATLASES =======================
def pack(items, maxw, pad):
    items = sorted(items, key=lambda kv: (-kv[1].height, kv[0]))
    x=y=rowh=0; pos={}; W=0
    for name,img in items:
        if x + img.width > maxw: x=0; y+=rowh+pad; rowh=0
        pos[name]=(x,y); x+=img.width+pad; rowh=max(rowh,img.height); W=max(W,x)
    return pos, W-pad, y+rowh
os.makedirs(f'{OUT}/atlas', exist_ok=True)
atlas_info = {}
ATLAS_SKIP = {'panel_win_9slice', 'panel_lose_9slice', 'panel_overlay_stars', 'panel_overlay_tray', 'tray_frame'}  # 9-slice pieces stay standalone files (keeps atlases <= 2048 px)
for group, maxw in [('tiles', 400), ('ui', 680)]:
    for s in SCALES:
        items = [(n, d[s]) for n,d in SP[group].items() if n not in ATLAS_SKIP]
        pad = 2*s
        pos, W, H = pack(items, maxw*s, pad)
        sheet = Image.new('RGBA', (W, H), (0,0,0,0))
        frames = {}
        for n,img in items:
            sheet.alpha_composite(img, pos[n])
            frames[n] = {'frame': {'x':pos[n][0],'y':pos[n][1],'w':img.width,'h':img.height}, 'sourceSize': {'w':img.width,'h':img.height}, 'rotated': False, 'trimmed': False}
        fn = f'atlas_{group}@{s}x'
        save(sheet, f'{OUT}/atlas/{fn}.png')
        json.dump({'frames': frames, 'meta': {'image': f'{fn}.png', 'scale': s, 'size': {'w':W,'h':H}, 'format':'RGBA8888', 'note':'frame sizes in px; divide by scale for pt'}}, open(f'{OUT}/atlas/{fn}.json','w'), indent=1)
        atlas_info[fn] = (W,H)

# ======================= LAYOUT + FACE LIST =======================
FACE_LIST = [{'index': i, 'id': fid, 'name': name, 'group': g, 'face': f'tiles/faces/face_{fid}.png', 'full': f'tiles/full/tile_{fid}.png'} for i,(fid,name,g,b) in enumerate(FACES)]
json.dump({'faces': FACE_LIST, 'match_rule': 'tiles match only when id is identical (one id per face, no mixed-face sets)'}, open(f'{OUT}/faces.json','w'), indent=1)

LAYOUT = {
  'screen_pt': [360, 640], 'scales': {'@1x': 1, '@2x': 2, '@3x': 3},
  'tile_pt': [TW, TH], 'tile_face_rect_pt': [1, 1, 43, 48], 'tile_board_pitch_pt': [46, 56], 'tile_layer_offset_pt': [23, 28], 'tile_layer_lift_pt': [-2, -4],
  'header': {'btn_back': [12, 22, 48, 50], 'level_plate': [90, 24, PLATE_W, PLATE_H], 'level_text_center': [180, 44], 'btn_menu': [300, 22, 48, 50]},
  'tray_bar': [6, 88, TRAY_W, TRAY_H], 'tray_slots_rel': [[SLOT_X0 + i*SLOT_PITCH, SLOT_Y, SLOT_W, SLOT_H] for i in range(7)], 'tray_tile_scale': 0.875,
  'board_area': [8, 176, 344, 364],
  'boosters': {'centers_y': 588, 'centers_x': [54, 138, 222, 306], 'size': [64, 66], 'badge_offset_from_btn_topleft': [44, -2], 'badge_size': [26, 26]},
  'panel': {'size': [PANEL_W, PANEL_H], 'pos_centered': [30, 120], 'title_text_center': [150, 46], 'body_text_rect': [36, 150, 228, 100], 'button_slots': [[22, 292, 124, 56], [154, 292, 124, 56]]},
}
json.dump(LAYOUT, open(f'{OUT}/layout-360x640pt.json','w'), indent=1)

# ======================= DISTINCTNESS CHECK =======================
def grey24(fid):
    t = Image.alpha_composite(SP['tiles']['tile_base'][2], SP['tiles'][f'face_{fid}'][2]).crop((4, 4, 86, 96))
    return np.asarray(t.convert('L').resize((24, 27), Image.LANCZOS), dtype=np.float32)
G = {fid: grey24(fid) for fid,_,_,_ in FACES}
pairs = []
for a,b in itertools.combinations(G, 2):
    pairs.append((float(np.mean(np.abs(G[a]-G[b]))), a, b))
pairs.sort()
# colour signature distance too (mean RGB at 24px)
def rgb24(fid):
    t = Image.alpha_composite(SP['tiles']['tile_base'][2], SP['tiles'][f'face_{fid}'][2]).crop((4,4,86,96))
    return np.asarray(t.convert('RGB').resize((24,27), Image.LANCZOS), dtype=np.float32)
C = {fid: rgb24(fid) for fid in G}
os.makedirs(f'{OUT}/check', exist_ok=True)
strip = Image.new('L', (len(G)*28+4, 31), 40)
for i,fid in enumerate(G): strip.paste(Image.fromarray(G[fid].astype('uint8')), (4+i*28, 2))
save(strip.resize((strip.width*3, strip.height*3), Image.NEAREST), f'{OUT}/check/faces_24px_grey_x3.png')
with open(f'{OUT}/check/distinctness.txt','w') as f:
    f.write('Pairwise mean absolute greyscale difference (0-255) of each composited face, downscaled to 24x27 px.\n')
    f.write(f'faces: {len(G)}  pairs: {len(pairs)}  min: {pairs[0][0]:.1f}  median: {pairs[len(pairs)//2][0]:.1f}\n\nClosest 15 pairs (greyscale diff | colour diff):\n')
    for d,a,b in pairs[:15]:
        f.write(f'{d:6.1f} | {float(np.mean(np.abs(C[a]-C[b]))):6.1f}  {a} vs {b}\n')
print('CHECK', pairs[0][0], [(round(d,1),a,b) for d,a,b in pairs[:8]])
print('ATLAS', atlas_info)
import pickle
