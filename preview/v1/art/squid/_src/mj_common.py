
# Mahjong tile-match art generator (original art, Squid) - part 1: palette, helpers, tiles, faces
import io, math, json, os
import cairosvg
from PIL import Image, ImageFilter, ImageChops

OUT = '/workspace/assets-incoming/mahjong'
SCALES = [1, 2, 3]
FREDOKA = '/usr/share/fonts/truetype/sand-box/google/Fredoka/Fredoka-VariableFont_wdth,wght.ttf'

# ---------- palette ----------
INK='#2B2233'; CREAM='#F4EAD2'; CREAM_HI='#F6F0E0'; CREAM_LINE='#E2D2AE'
EDGE='#C9A874'; EDGE_DK='#A07E50'; EDGE_LINE='#6B5135'
BLUE='#2F6FC9'; BLUE_DK='#1F4E94'; BLUE_LT='#86B6EE'
RED='#D23A35'; RED_DK='#9C2522'; RED_LT='#F08A7A'
GREEN='#2E9A4A'; GREEN_DK='#1F6E3A'; GREEN_LT='#7DCB6A'
YELLOW='#F2B62B'; ORANGE='#EE7E22'; PINK='#EC6F9E'; PINK_LT='#F6A8C4'
PURPLE='#7B4FB8'; PURPLE_LT='#B08AE0'; NAVY='#1E2F5C'; BROWN='#8A5A33'; TAN='#C8955E'
BACK_RED='#B8322E'; BACK_ORN='#E9D3A6'
GOLD='#D9A441'; GOLD_LT='#F2C14E'; TEAL='#1F6F73'; TEAL_DK='#134B4E'

def svg(body, w, h, vb=None):
    vb = vb or f'0 0 {w} {h}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">{body}</svg>'

def render(s, w, h, scale):
    png = cairosvg.svg2png(bytestring=s.encode(), output_width=round(w*scale), output_height=round(h*scale))
    return Image.open(io.BytesIO(png)).convert('RGBA')

MAX_CHANNEL = 246  # team comfort rule: no colour channel above 246

def clamp246(img):
    """Cap every R/G/B channel at MAX_CHANNEL (alpha untouched). Source colours are all <= 246;
    this also removes the small overshoot the SVG rasteriser leaves in faint antialiased edge pixels."""
    import numpy as np
    mode = img.mode
    a = np.array(img.convert('RGBA'))
    a[..., :3] = np.minimum(a[..., :3], MAX_CHANNEL)
    out = Image.fromarray(a, 'RGBA')
    return out.convert(mode) if mode in ('RGB', 'L') else out

def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    clamp246(img).save(path, optimize=True)

def save_scaled(make, w, h, folder, name):
    """make(scale)->Image ; writes name.png, name@2x.png, name@3x.png (React Native / Expo suffix convention)"""
    for s in SCALES:
        img = make(s)
        suf = '' if s == 1 else f'@{s}x'
        save(img, f'{OUT}/{folder}/{name}{suf}.png')

# ---------- tile geometry (design units 96x120 == 48x60 pt) ----------
TW, TH = 48, 60       # pt
FACE = (2, 2, 86, 96)  # x,y,w,h in units  -> pt x1..44, y1..49
EDGE_R = (5, 8, 86, 106)
RAD = 14
def tsvg(body): return svg(body, TW, TH, '0 0 96 120')

def edge_svg():
    x,y,w,h = EDGE_R; fx,fy,fw,fh = FACE
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{RAD}" fill="{EDGE_DK}" stroke="{EDGE_LINE}" stroke-width="2.5"/>'
            f'<rect x="{x+1.5}" y="{y}" width="{w-3}" height="{h-9}" rx="{RAD-1}" fill="{EDGE}"/>'
            f'<rect x="{fx}" y="{fy+3}" width="{fw}" height="{fh}" rx="{RAD}" fill="#E8D9B6"/>')

def face_rect(fill, line):
    fx,fy,fw,fh = FACE
    return (f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{RAD}" fill="{fill}" stroke="{EDGE_LINE}" stroke-width="2.5"/>'
            f'<rect x="{fx+5}" y="{fy+5}" width="{fw-10}" height="{fh-10}" rx="{RAD-5}" fill="none" stroke="{line}" stroke-width="2"/>')

def silhouette_svg(fill='#000'):
    x,y,w,h = EDGE_R; fx,fy,fw,fh = FACE
    return f'<rect x="{x-1.25}" y="{y-1.25}" width="{w+2.5}" height="{h+2.5}" rx="{RAD+1}" fill="{fill}"/><rect x="{fx-1.25}" y="{fy-1.25}" width="{fw+2.5}" height="{fh+2.5}" rx="{RAD+1}" fill="{fill}"/>'

def with_shadow(img, s):
    sil = render(tsvg(silhouette_svg()), TW, TH, s).split()[3]
    a = ImageChops.offset(sil, round(1.2*s), round(2.2*s)).filter(ImageFilter.GaussianBlur(1.6*s))
    a = a.point(lambda v: int(v*0.38))
    sh = Image.new('RGBA', img.size, (11,36,39,0)); sh.putalpha(a)
    return Image.alpha_composite(sh, img)

BASE_SVG = edge_svg() + face_rect(CREAM, CREAM_LINE) + '<path d="M10,8 H78" stroke="#F6F0E0" stroke-width="3" stroke-linecap="round" opacity="0.9"/>'

def back_svg():
    fx,fy,fw,fh = FACE
    b = edge_svg() + face_rect(BACK_RED, BACK_ORN)
    orn = ''
    for (cx,cy,sx,sy) in [(fx+13,fy+13,1,1),(fx+fw-13,fy+13,-1,1),(fx+13,fy+fh-13,1,-1),(fx+fw-13,fy+fh-13,-1,-1)]:
        orn += (f'<g transform="translate({cx},{cy}) scale({sx},{sy})" fill="none" stroke="{BACK_ORN}" stroke-width="3" stroke-linecap="round">'
                f'<path d="M-3,10 A8,8 0 1 1 10,-3"/><circle cx="2" cy="2" r="2.5" fill="{BACK_ORN}" stroke="none"/></g>')
    cx, cy = fx+fw/2, fy+fh/2
    orn += (f'<rect x="{cx-15}" y="{cy-15}" width="30" height="30" rx="4" transform="rotate(45 {cx} {cy})" fill="{BACK_ORN}"/>'
            f'<rect x="{cx-9}" y="{cy-9}" width="18" height="18" rx="3" transform="rotate(45 {cx} {cy})" fill="{BACK_RED}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4" fill="{BACK_ORN}"/>')
    return b + orn

def overlay_rim(col, tint_op):
    x,y,w,h = EDGE_R; fx,fy,fw,fh = FACE
    return (f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{RAD}" fill="{col}" opacity="{tint_op}"/>'
            f'<path d="M{fx+RAD},{fy} H{fx+fw-RAD} A{RAD},{RAD} 0 0 1 {fx+fw},{fy+RAD} V{fy+fh-RAD} L{x+w},{y+h-RAD} A{RAD},{RAD} 0 0 1 {x+w-RAD},{y+h} H{x+RAD} A{RAD},{RAD} 0 0 1 {x},{y+h-RAD} L{fx},{fy+fh-RAD} V{fy+RAD} A{RAD},{RAD} 0 0 1 {fx+RAD},{fy} Z" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round"/>')

BLOCKED_SVG = silhouette_svg('#0E2226').replace('fill="#0E2226"', 'fill="#0E2226" fill-opacity="0.42"', 1).replace('<rect x="2', '<rect fill-opacity="0" x="2', 1)
# simpler & exact: blocked = single union shape at 42%
def blocked_svg():
    return f'<g opacity="0.42">{silhouette_svg("#0E2226")}</g>'

# ---------- face helpers (face art area x 9..81, y 9..91; centre 45,50) ----------
CX, CY = 45, 50
SW = 'stroke="%s" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"' % INK

def dot(x, y, r, col):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" {SW}/>'
            f'<circle cx="{x}" cy="{y}" r="{r*0.58:.1f}" fill="{CREAM_HI}"/>'
            f'<circle cx="{x}" cy="{y}" r="{r*0.32:.1f}" fill="{col}"/>')

def stick(cx, cy, w, h, col, dk, lt, joints=1):
    x, y = cx-w/2, cy-h/2
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w/2.4:.1f}" fill="{col}"/>'
    s += f'<rect x="{x+w*0.22:.1f}" y="{y+4}" width="{w*0.2:.1f}" height="{h-8}" rx="2" fill="{lt}" opacity="0.85"/>'
    for j in range(joints):
        jy = y + h*(j+1)/(joints+1)
        s += f'<rect x="{x-1.5}" y="{jy-3}" width="{w+3}" height="6" rx="3" fill="{dk}" {SW}/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w/2.4:.1f}" fill="none" {SW}/>'
    return s

def glyph(ch, x, y, size, col, font='Noto Sans CJK SC', weight='900', extra=2.2):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" font-size="{size}" text-anchor="middle" '
            f'fill="{col}" stroke="{col}" stroke-width="{extra}" stroke-linejoin="round">{ch}</text>')

def latin(t, x, y, size, col, weight='700'):
    return glyph(t, x, y, size, col, font='Fredoka', weight=weight, extra=0.6)

def leaf(x, y, ang, sc, col, lt=None):
    s = f'<g transform="translate({x},{y}) rotate({ang}) scale({sc})"><path d="M0,0 C8,-11 22,-11 32,-3 C22,6 8,7 0,0Z" fill="{col}" {SW}/>'
    s += f'<path d="M3,-1 C12,-4 20,-4 28,-3" fill="none" stroke="{lt or GREEN_DK}" stroke-width="1.8" stroke-linecap="round"/></g>'
    return s

FACES = []  # (id, name, group, svgbody)
def face(fid, name, group):
    def deco(fn):
        FACES.append((fid, name, group, fn())); return fn
    return deco

# Dots
@face('dot_1','One Dot','dots')
def _(): return dot(CX,CY,29,BLUE).replace(f'r="{29*0.32:.1f}" fill="{BLUE}"', f'r="{29*0.32:.1f}" fill="{RED}"') + f'<circle cx="{CX}" cy="{CY}" r="{29*0.80:.1f}" fill="none" stroke="{CREAM_HI}" stroke-width="2"/>'
@face('dot_2','Two Dots','dots')
def _(): return dot(CX,29,17,GREEN)+dot(CX,71,17,GREEN)
@face('dot_3','Three Dots','dots')
def _(): return dot(24,27,13,BLUE)+dot(CX,CY,13,RED)+dot(66,73,13,GREEN)
@face('dot_4','Four Dots','dots')
def _(): return dot(27,31,15,BLUE)+dot(63,31,15,GREEN)+dot(27,69,15,GREEN)+dot(63,69,15,BLUE)
@face('dot_5','Five Dots','dots')
def _(): return dot(24,26,12,BLUE)+dot(66,26,12,GREEN)+dot(24,74,12,GREEN)+dot(66,74,12,BLUE)+dot(CX,CY,13,RED)

# Bamboo
@face('bam_1','One Bamboo','bamboo')
def _():
    return (leaf(46,32,-40,1.0,GREEN_LT)+leaf(44,54,200,0.9,GREEN_LT)+stick(40,CY,20,76,GREEN,GREEN_DK,GREEN_LT,joints=2))
@face('bam_2','Two Bamboo','bamboo')
def _(): return stick(CX,30,16,36,GREEN,GREEN_DK,GREEN_LT)+stick(CX,71,16,36,GREEN,GREEN_DK,GREEN_LT)
@face('bam_3','Three Bamboo','bamboo')
def _(): return stick(CX,30,15,36,RED,RED_DK,RED_LT)+stick(29,71,15,36,GREEN,GREEN_DK,GREEN_LT)+stick(61,71,15,36,GREEN,GREEN_DK,GREEN_LT)
@face('bam_4','Four Bamboo','bamboo')
def _(): return (stick(29,30,15,36,GREEN,GREEN_DK,GREEN_LT)+stick(61,30,15,36,BLUE,BLUE_DK,BLUE_LT)
                 +stick(29,71,15,36,BLUE,BLUE_DK,BLUE_LT)+stick(61,71,15,36,GREEN,GREEN_DK,GREEN_LT))

# Characters (coloured numeral + coloured wan pill + small arabic digit)
for fid,ch,dig,col in [('char_1','一','1',NAVY),('char_2','二','2',GREEN_DK),('char_3','三','3',ORANGE),('char_9','九','9',RED)]:
    FACES.append((fid, f'Character {dig}', 'characters',
        glyph(ch, CX+5, 55, 48, col) + latin(dig, 18, 31, 22, col)
        + f'<rect x="27" y="66" width="36" height="25" rx="10" fill="{col}" {SW}/>' + glyph('萬', CX, 85.5, 19, CREAM_HI, extra=0.7)))

# Winds (navy glyph + coloured letter badge; badge corner follows the direction)
WIND_POS = {'E': (68, 22), 'S': (68, 79), 'W': (22, 79), 'N': (22, 22)}
for fid,ch,let,name,col in [('wind_east','東','E','East Wind',GREEN),('wind_south','南','S','South Wind',RED),('wind_west','西','W','West Wind',BLUE),('wind_north','北','N','North Wind',PURPLE)]:
    bx, by = WIND_POS[let]
    FACES.append((fid, name, 'winds', glyph(ch, CX, 66, 46, NAVY, extra=2.4)
        + f'<circle cx="{bx}" cy="{by}" r="12" fill="{col}" {SW}/>' + latin(let, bx, by+6.5, 17, CREAM_HI)))

# Dragons
FACES.append(('dragon_red','Red Dragon','dragons', glyph('中', CX, 74, 66, RED, extra=3)))
FACES.append(('dragon_green','Green Dragon','dragons', glyph('發', CX, 72, 58, GREEN, extra=1.6)))
FACES.append(('dragon_white','White Dragon','dragons',
    f'<rect x="15" y="15" width="60" height="70" rx="8" fill="none" stroke="{BLUE}" stroke-width="8"/>'
    f'<rect x="26" y="26" width="38" height="48" rx="4" fill="none" stroke="{BLUE}" stroke-width="3.5"/>'
    f'<rect x="11" y="11" width="68" height="78" rx="11" fill="none" stroke="{INK}" stroke-width="2"/>'))

# Flowers & seasons
@face('flower_lotus','Lotus','flowers')
def _():
    s = f'<ellipse cx="{CX}" cy="80" rx="30" ry="8" fill="{GREEN}" {SW}/>'
    for a,c in [(-62,PINK),(62,PINK),(-32,PINK_LT),(32,PINK_LT),(0,PINK)]:
        s += f'<path transform="translate({CX},74) rotate({a})" d="M0,0 C-13,-12 -11,-36 0,-46 C11,-36 13,-12 0,0Z" fill="{c}" {SW}/>'
    return s + f'<circle cx="{CX}" cy="70" r="5" fill="{YELLOW}" {SW}/>'
@face('flower_plum','Plum Blossom','flowers')
def _():
    s = f'<path d="M14,86 C30,72 40,64 70,24" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/><path d="M14,86 C30,72 40,64 70,24" fill="none" stroke="{BROWN}" stroke-width="5" stroke-linecap="round"/>'
    for i in range(5):
        a = math.radians(-90 + i*72); s += f'<circle cx="{CX+15*math.cos(a):.1f}" cy="{CY+15*math.sin(a):.1f}" r="12.5" fill="{RED}" {SW}/>'
    return s + f'<circle cx="{CX}" cy="{CY}" r="8" fill="{YELLOW}" {SW}/>'
@face('flower_chrys','Chrysanthemum','flowers')
def _():
    s = ''
    for i in range(14): s += f'<ellipse cx="{CX}" cy="{CY-19}" rx="5.5" ry="15" transform="rotate({i*360/14:.1f} {CX} {CY})" fill="{YELLOW}" {SW}/>'
    for i in range(10): s += f'<ellipse cx="{CX}" cy="{CY-10}" rx="4" ry="9" transform="rotate({i*36+18} {CX} {CY})" fill="{ORANGE}" {SW}/>'
    return s + f'<circle cx="{CX}" cy="{CY}" r="6" fill="{BROWN}" {SW}/>'
@face('flower_orchid','Orchid','flowers')
def _():
    s = (f'<path d="M20,90 C24,70 30,62 44,56" fill="none" stroke="{GREEN}" stroke-width="5" stroke-linecap="round"/>'
         f'<path d="M72,90 C66,74 60,66 48,60" fill="none" stroke="{GREEN}" stroke-width="5" stroke-linecap="round"/>')
    for a in [-70,0,70]:
        s += f'<path transform="translate({CX},44) rotate({a})" d="M0,0 C-11,-8 -9,-28 0,-32 C9,-28 11,-8 0,0Z" fill="{PURPLE}" {SW}/>'
    for a in [-125,125]:
        s += f'<path transform="translate({CX},44) rotate({a})" d="M0,0 C-8,-6 -7,-20 0,-24 C7,-20 8,-6 0,0Z" fill="{PURPLE_LT}" {SW}/>'
    return s + f'<ellipse cx="{CX}" cy="52" rx="8" ry="10" fill="{PURPLE_LT}" {SW}/><circle cx="{CX}" cy="45" r="4" fill="{YELLOW}" {SW}/>'
@face('season_spring','Spring Sprout','seasons')
def _():
    return (f'<path d="M14,88 C20,70 70,70 76,88 Z" fill="{BROWN}" {SW}/>'
            f'<path d="M{CX},76 C{CX},60 {CX-2},48 {CX},38" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/><path d="M{CX},76 C{CX},60 {CX-2},48 {CX},38" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round"/>'
            + leaf(CX,46,-150,1.15,GREEN_LT) + leaf(CX,40,-30,1.15,GREEN_LT))
@face('season_summer','Summer Sun','seasons')
def _():
    s=''
    for i in range(8):
        s += f'<path transform="rotate({i*45} {CX} {CY})" d="M{CX-8},{CY-22} L{CX},{CY-38} L{CX+8},{CY-22} Z" fill="{YELLOW}" {SW}/>'
    return s + f'<circle cx="{CX}" cy="{CY}" r="20" fill="{ORANGE}" {SW}/><circle cx="{CX-6}" cy="{CY-6}" r="6" fill="{YELLOW}" opacity="0.8"/>'
@face('season_autumn','Autumn Leaf','seasons')
def _():
    R = [(0,-36),(7,-20),(16,-25),(13,-9),(31,-17),(26,-4),(36,2),(18,10),(21,20),(5,15),(3,22)]
    pts = R + [(-x,y) for x,y in reversed(R)]
    d = 'M' + ' L'.join(f'{CX+x},{CY-2+y}' for x,y in pts) + ' Z'
    return (f'<path d="M{CX},{CY+18} L{CX+3},{CY+38}" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M{CX},{CY+18} L{CX+3},{CY+38}" stroke="{BROWN}" stroke-width="3.5" stroke-linecap="round"/>'
            f'<path d="{d}" fill="{RED}" {SW}/><path d="M{CX},{CY+18} L{CX},{CY-26} M{CX},{CY+6} L{CX+22},{CY-12} M{CX},{CY+6} L{CX-22},{CY-12}" stroke="{RED_DK}" stroke-width="2.2" stroke-linecap="round"/>')
@face('season_winter','Winter Snowflake','seasons')
def _():
    arm = f'M{CX},{CY} L{CX},{CY-34} M{CX},{CY-22} L{CX-9},{CY-31} M{CX},{CY-22} L{CX+9},{CY-31} M{CX},{CY-11} L{CX-7},{CY-17} M{CX},{CY-11} L{CX+7},{CY-17}'
    s=''
    for w,c in [(9.5,INK),(5,BLUE)]:
        for i in range(6): s += f'<path transform="rotate({i*60} {CX} {CY})" d="{arm}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    return s + f'<circle cx="{CX}" cy="{CY}" r="6" fill="{BLUE_LT}" {SW}/>'

# Fruit
@face('fruit_watermelon','Watermelon','fruit')
def _():
    c = (CX, 34)
    def half(r, col, extra=''):
        return f'<path d="M{c[0]-r},{c[1]} A{r},{r} 0 0 0 {c[0]+r},{c[1]} Z" fill="{col}" {extra}/>'
    s = half(36, GREEN, SW) + half(31, '#BFE39A') + half(27, RED) + f'<path d="M{c[0]-36},{c[1]} A36,36 0 0 0 {c[0]+36},{c[1]} Z" fill="none" {SW}/>'
    for x,y,a in [(-14,8,-20),(0,12,0),(14,8,20),(-7,20,-10),(7,20,10)]:
        s += f'<ellipse cx="{c[0]+x}" cy="{c[1]+y}" rx="2.6" ry="4.2" transform="rotate({a} {c[0]+x} {c[1]+y})" fill="{INK}"/>'
    return s
@face('fruit_cherries','Cherries','fruit')
def _():
    st = f'M34,64 C36,46 44,32 52,20 M58,60 C58,44 55,32 52,20'
    return (f'<path d="{st}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="{st}" fill="none" stroke="{GREEN_DK}" stroke-width="3.5" stroke-linecap="round"/>'
            + leaf(52,21,-20,0.9,GREEN_LT) +
            f'<circle cx="32" cy="70" r="15" fill="{RED}" {SW}/><circle cx="60" cy="66" r="15" fill="{RED}" {SW}/>'
            f'<circle cx="27" cy="65" r="4" fill="{RED_LT}"/><circle cx="55" cy="61" r="4" fill="{RED_LT}"/>')
@face('fruit_strawberry','Strawberry','fruit')
def _():
    s = f'<path d="M{CX},90 C22,74 16,44 30,34 C38,29 52,29 60,34 C74,44 68,74 {CX},90 Z" fill="{RED}" {SW}/>'
    for x,y in [(34,48),(46,44),(58,48),(30,62),(42,58),(54,58),(62,63),(38,72),(50,72),(45,82)]:
        s += f'<ellipse cx="{x}" cy="{y}" rx="2" ry="3" fill="{YELLOW}"/>'
    for a in [-70,-35,0,35,70]:
        s += f'<path transform="translate({CX},33) rotate({a})" d="M0,0 C-5,-4 -4,-14 0,-16 C4,-14 5,-4 0,0Z" fill="{GREEN}" {SW}/>'
    return s + f'<path d="M{CX},22 L{CX+3},12" stroke="{GREEN_DK}" stroke-width="4" stroke-linecap="round"/>'
@face('fruit_grapes','Grapes','fruit')
def _():
    s = f'<path d="M{CX},26 L{CX+3},14" stroke="{BROWN}" stroke-width="5" stroke-linecap="round"/>' + leaf(CX+2,22,-25,0.9,GREEN_LT)
    rows = [(4,34),(3,50),(2,66),(1,82)]
    for n,y in rows:
        for i in range(n):
            x = CX + (i-(n-1)/2)*16
            s += f'<circle cx="{x}" cy="{y}" r="9" fill="{PURPLE}" {SW}/><circle cx="{x-3}" cy="{y-3}" r="2.5" fill="{PURPLE_LT}"/>'
    return s

# Animals
@face('animal_bunny','Bunny','animals')
def _():
    s=''
    for ex in [34,56]:
        s += f'<ellipse cx="{ex}" cy="32" rx="8" ry="20" fill="{TAN}" {SW}/><ellipse cx="{ex}" cy="34" rx="3.5" ry="13" fill="{PINK_LT}"/>'
    return s + (f'<circle cx="{CX}" cy="64" r="22" fill="{TAN}" {SW}/>'
                f'<circle cx="37" cy="60" r="3.6" fill="{INK}"/><circle cx="53" cy="60" r="3.6" fill="{INK}"/>'
                f'<ellipse cx="{CX}" cy="69" rx="4" ry="3" fill="{PINK}"/><path d="M{CX},72 Q{CX-5},78 {CX-8},75 M{CX},72 Q{CX+5},78 {CX+8},75" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
                f'<circle cx="31" cy="70" r="4" fill="{PINK_LT}" opacity="0.8"/><circle cx="59" cy="70" r="4" fill="{PINK_LT}" opacity="0.8"/>')
@face('animal_cat','Cat','animals')
def _():
    return (f'<path d="M20,46 L22,16 L40,32 Z" fill="{ORANGE}" {SW}/><path d="M70,46 L68,16 L50,32 Z" fill="{ORANGE}" {SW}/>'
            f'<ellipse cx="{CX}" cy="56" rx="29" ry="26" fill="{ORANGE}" {SW}/>'
            f'<path d="M{CX},31 V40 M{CX-8},32 L{CX-6},40 M{CX+8},32 L{CX+6},40" stroke="#B5561A" stroke-width="3" stroke-linecap="round"/>'
            f'<ellipse cx="34" cy="54" rx="4.5" ry="6" fill="{INK}"/><ellipse cx="56" cy="54" rx="4.5" ry="6" fill="{INK}"/>'
            f'<circle cx="35.5" cy="52" r="1.6" fill="{CREAM_HI}"/><circle cx="57.5" cy="52" r="1.6" fill="{CREAM_HI}"/>'
            f'<path d="M{CX-4},63 L{CX+4},63 L{CX},67 Z" fill="{PINK}" {SW}/>'
            f'<path d="M14,62 L30,64 M14,70 L30,68 M76,62 L60,64 M76,70 L60,68" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>')
@face('animal_fish','Fish','animals')
def _():
    return (f'<path d="M58,{CY} L80,{CY-16} L80,{CY+16} Z" fill="{ORANGE}" {SW}/>'
            f'<path d="M30,{CY-14} Q40,{CY-30} 52,{CY-14} Z" fill="{ORANGE}" {SW}/>'
            f'<ellipse cx="40" cy="{CY}" rx="27" ry="17" fill="{BLUE}" {SW}/>'
            f'<path d="M40,{CY-15} Q46,{CY} 40,{CY+15} M50,{CY-12} Q55,{CY} 50,{CY+12}" fill="none" stroke="{BLUE_LT}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="25" cy="{CY-3}" r="5.5" fill="{CREAM_HI}" {SW}/><circle cx="24" cy="{CY-3}" r="2.5" fill="{INK}"/>'
            f'<circle cx="22" cy="24" r="4" fill="none" stroke="{BLUE}" stroke-width="2.5"/><circle cx="14" cy="16" r="2.6" fill="none" stroke="{BLUE}" stroke-width="2"/>'
            f'<path d="M32,{CY+18} Q38,{CY+28} 46,{CY+16}" fill="{ORANGE}" {SW}/>')
@face('animal_panda','Panda','animals')
def _():
    return (f'<circle cx="24" cy="32" r="11" fill="{INK}"/><circle cx="66" cy="32" r="11" fill="{INK}"/>'
            f'<circle cx="{CX}" cy="56" r="28" fill="{CREAM_HI}" {SW}/>'
            f'<ellipse cx="34" cy="52" rx="8" ry="11" transform="rotate(-30 34 52)" fill="{INK}"/><ellipse cx="56" cy="52" rx="8" ry="11" transform="rotate(30 56 52)" fill="{INK}"/>'
            f'<circle cx="35" cy="51" r="3" fill="{CREAM_HI}"/><circle cx="55" cy="51" r="3" fill="{CREAM_HI}"/>'
            f'<ellipse cx="{CX}" cy="66" rx="5.5" ry="4" fill="{INK}"/><path d="M{CX},69 Q{CX-6},76 {CX-10},72 M{CX},69 Q{CX+6},76 {CX+10},72" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
