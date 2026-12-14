
# Shared helpers for the expansion scripts (Squid). Imports the palette and tile geometry from mj_common.
import os, io, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from mj_common import *

def sx(s): return '' if s == 1 else f'@{s}x'

def font(size, wght=600):
    f = ImageFont.truetype(FREDOKA, max(1, round(size)))
    try: f.set_variation_by_axes([wght, 100])
    except Exception: pass
    return f

class Reg:
    """sprite registry: every sprite is written as name.png / name@2x.png / name@3x.png and kept in memory for atlases"""
    def __init__(self): self.items = {}; self.folder = {}
    def add(self, group, name, make, folder):
        d = {}
        for s in SCALES:
            img = make(s); d[s] = img
            save(img, f'{OUT}/{folder}/{name}{sx(s)}.png')
        self.items.setdefault(group, {})[name] = d
        self.folder[name] = folder
        return d
    def img(self, group, name, s): return self.items[group][name][s]

def pack(items, maxw, pad):
    items = sorted(items, key=lambda kv: (-kv[1].height, kv[0]))
    x = y = rowh = 0; pos = {}; W = 0
    for name, img in items:
        if x + img.width > maxw: x = 0; y += rowh + pad; rowh = 0
        pos[name] = (x, y); x += img.width + pad; rowh = max(rowh, img.height); W = max(W, x)
    return pos, W - pad, y + rowh

def write_atlas(reg, entries, fname, maxw1x):
    """entries: [(group, name)]. writes atlas/<fname>@Nx.png + .json, asserts <= 2048 px"""
    info = {}
    for s in SCALES:
        items = [(n, reg.items[g][n][s]) for g, n in entries]
        pos, W, H = pack(items, maxw1x * s, 2 * s)
        assert W <= 2048 and H <= 2048, (fname, s, W, H)
        sheet = Image.new('RGBA', (W, H), (0, 0, 0, 0)); frames = {}
        for n, img in items:
            sheet.alpha_composite(img, pos[n])
            frames[n] = {'frame': {'x': pos[n][0], 'y': pos[n][1], 'w': img.width, 'h': img.height},
                         'sourceSize': {'w': img.width, 'h': img.height}, 'rotated': False, 'trimmed': False,
                         'file': f'{reg.folder[n]}/{n}{sx(s)}.png'}
        fn = f'{fname}@{s}x'
        save(sheet, f'{OUT}/atlas/{fn}.png')
        json.dump({'frames': frames, 'meta': {'image': f'{fn}.png', 'scale': s, 'size': {'w': W, 'h': H}, 'format': 'RGBA8888',
                   'note': 'frame sizes in px; divide by scale for CSS px'}}, open(f'{OUT}/atlas/{fn}.json', 'w'), indent=1)
        info[fn] = (W, H)
    return info

def cloud(x, y, sc=1.0, col='#16575A', w=3.2):
    return (f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round">'
            f'<path d="M-22,6 A11,11 0 1 1 -4,-6 A6,6 0 1 1 -12,-2"/>'
            f'<path d="M22,6 A11,11 0 1 0 4,-6 A6,6 0 1 0 12,-2"/>'
            f'<path d="M-26,12 H26"/><circle cx="0" cy="-18" r="2.5" fill="{col}" stroke="none"/></g>')

def starpoly(cx, cy, r, n=5, ratio=0.48, fill=GOLD_LT, stroke=INK, sw=2.6, rot=-90):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180 / n); rr = r if i % 2 == 0 else r * ratio
        pts.append(f'{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'

SILVER = '#C9D3D6'
def padlock(cx, cy, sc=1.0, open_=False, body=GOLD_LT):
    sh = 'M-8,-9 V-20 A8,8 0 0 1 8,-20 V-15' if open_ else 'M-8,-9 V-16 A8,8 0 0 1 8,-16 V-9'
    return (f'<g transform="translate({cx},{cy}) scale({sc})">'
            f'<path d="{sh}" fill="none" stroke="{INK}" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{sh}" fill="none" stroke="{SILVER}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="-13" y="-9" width="26" height="22" rx="5" fill="{body}" {SW}/>'
            f'<rect x="-9" y="-6" width="18" height="3" rx="1.5" fill="{CREAM_HI}" opacity="0.75"/>'
            f'<circle cx="0" cy="3.5" r="3" fill="{INK}"/><rect x="-1.3" y="4" width="2.6" height="6" rx="1" fill="{INK}"/></g>')

ICON_DK = '#3A2414'; BADGE = '#D7372F'
BTN_COLS = {'green': ('#3E9B4F', '#2A6E37', '#5DB86C'), 'orange': ('#E07A2B', '#A9561A', '#F0A05C'), 'blue': ('#2F6FC9', '#1F4E94', '#5E95E0')}
BTN_W, BTN_H = 124, 56
def btn_svg(col, label=None):
    c, dk, lt = BTN_COLS[col]
    b = (f'<rect x="2" y="7" width="{BTN_W-4}" height="{BTN_H-9}" rx="16" fill="{dk}" stroke="{INK}" stroke-width="2.5"/>'
         f'<rect x="2" y="2" width="{BTN_W-4}" height="{BTN_H-12}" rx="16" fill="{c}" stroke="{INK}" stroke-width="2.5"/>'
         f'<rect x="12" y="7" width="{BTN_W-24}" height="9" rx="4.5" fill="{lt}" opacity="0.8"/>')
    if label:
        b += latin(label, BTN_W/2, 33.5, 22, '#0B2427').replace('<text', '<text opacity="0.35"', 1).replace('y="33.5"', 'y="35"')
        b += latin(label, BTN_W/2, 33, 22, CREAM_HI, '600')
    return svg(b, BTN_W, BTN_H)

def gold_stroke(d, w=6):
    return (f'<path d="{d}" fill="none" stroke="{ICON_DK}" stroke-width="{w+4}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{GOLD_LT}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def lum(rgb):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def contrast(a, b):
    la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)
