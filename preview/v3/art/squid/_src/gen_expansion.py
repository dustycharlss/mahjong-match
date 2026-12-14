
# Orchestrates the expansion art: specials, map, daily, combo, coins, skins, backgrounds. Run after gen_assets.py and gen_icons.py.
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mj_ui import *
import part_special, part_world, part_skins

R = Reg()
faces, icons = part_special.build(R)
part_world.build(R)
part_skins.build(R)

# ---------------- atlases (each must stay <= 2048 px) ----------------
os.makedirs(f'{OUT}/atlas', exist_ok=True)
def names(*groups, skip=()):
    return [(g, n) for g in groups for n in R.items[g] if n not in skip]
atl = {}
atl.update(write_atlas(R, names('special', 'icons'), 'atlas_special', 680))
atl.update(write_atlas(R, names('map', 'daily', 'combo', 'coins', 'thumbs', skip=('map_path_tile', 'daily_bg_full_portrait', 'daily_bg_tile')) + [('cards', 'btn_gotit')], 'atlas_expansion', 680))
atl.update(write_atlas(R, names('skin_jade', 'skin_ivorynavy'), 'atlas_skins', 600))
print('ATLAS', atl)

# ---------------- specials.json ----------------
def f(n, folder, s=''): return f'{folder}/{n}{s}.png'
sp = {'note': 'All special tiles share the 48x60 CSS px tile canvas. Composite order: tile_base (or a skin base), face, then overlays. ids are stable.',
      'tile_canvas_px_1x': [TW, TH], 'scales': ['', '@2x', '@3x'], 'atlas': 'atlas/atlas_special@Nx.json',
      'faces': [], 'overlays': [], 'back_variants': [], 'fx_frames': [], 'icons': [], 'cards': []}
role = {'special_bomb': 'clears the tiles around it when matched', 'special_wild': 'matches any tile (rainbow art)', 'special_wild_star': 'alt art for the wild tile (star)',
        'special_key': 'unlocks a locked tile', 'special_slot_plus': 'adds one tray slot'}
icon_for = {'special_bomb': 'bomb', 'special_wild': 'wild', 'special_wild_star': 'wild', 'special_key': 'key', 'special_slot_plus': 'slot_plus'}
card_for = {'special_bomb': 'bomb', 'special_wild': 'wild', 'special_wild_star': 'wild', 'special_key': 'key', 'special_slot_plus': 'slot'}
for sid, name, body in faces:
    sp['faces'].append({'id': sid, 'name': name, 'role': role[sid], 'face': f(f'face_{sid}', 'tiles/special'), 'full': f(f'tile_{sid}', 'tiles/special'),
                        'icon': f(f'icon_{icon_for[sid]}', 'ui/special'), 'card': f(f'card_{card_for[sid]}', 'ui/cards')})
for oid, name, desc, st in [('overlay_ice', 'Frozen (intact)', 'sits on top of any tile; face stays readable beneath', 'ice_full'),
                            ('overlay_ice_cracked', 'Frozen (cracked, 1 hit left)', 'replace overlay_ice with this after the first hit', 'ice_cracked'),
                            ('overlay_lock', 'Locked', 'padlock corner badge plus a faint grey tint; face stays readable', 'locked'),
                            ('overlay_lock_open', 'Unlocked (end state)', 'open padlock, no tint; show briefly before removing the lock', 'unlocked')]:
    sp['overlays'].append({'id': oid, 'name': name, 'state': st, 'use': desc, 'file': f(oid, 'tiles/special'),
                           'icon': f('icon_ice' if 'ice' in oid else 'icon_lock', 'ui/special'),
                           'card': f('card_ice' if 'ice' in oid else 'card_lock', 'ui/cards')})
sp['back_variants'] = [{'id': 'tile_back', 'name': 'Face-down (existing)', 'file': 'tiles/base/tile_back.png'},
                       {'id': 'tile_back_hidden', 'name': 'Hidden until uncovered (? mark)', 'file': 'tiles/special/tile_back_hidden.png', 'card': 'ui/cards/card_hidden.png'}]
sp['fx_frames'] = [{'id': 'fx_bomb_burst', 'canvas_px_1x': [96, 96], 'anchor': 'centre on the bomb tile centre (24,30) in tile px; so draw at tile x-24, y-18', 'phase': 'peak'},
                   {'id': 'fx_bomb_dust', 'canvas_px_1x': [96, 96], 'anchor': 'same as fx_bomb_burst', 'phase': 'end'},
                   {'id': 'fx_ice_shatter', 'canvas_px_1x': [96, 96], 'anchor': 'same as fx_bomb_burst', 'phase': 'end (after overlay_ice_cracked)'}]
for n, _ in icons: sp['icons'].append({'id': f'icon_{n}', 'file': f'ui/special/icon_{n}.png', 'size_px_1x': [32, 32]})
for cid, title, copy in part_special.CARDS:
    sp['cards'].append({'id': f'card_{cid}', 'composited': f'ui/cards/card_{cid}.png', 'bigtile_part': f'ui/cards/card_bigtile_{cid}.png', 'size_px_1x': [300, 380],
                        'suggested_title': title, 'suggested_copy': copy})
sp['card_parts'] = {'frame_9slice': 'ui/cards/card_9slice.png', 'art_plate': 'ui/cards/card_art_plate.png', 'button_got_it': 'ui/cards/btn_gotit.png', 'blank_button': 'ui/panels/btn_green_blank.png'}
sp['skins'] = [{'id': 'classic', 'folder': 'tiles/base', 'name': 'Classic cream'}] + [{'id': sid, 'name': k['name'], 'folder': f'tiles/skins/{sid}',
               'pieces': [f'{sid}_tile_base', f'{sid}_tile_back', f'{sid}_tile_edge', f'{sid}_overlay_select', f'{sid}_overlay_hint', f'{sid}_overlay_blocked'],
               'thumb': f'ui/shop/thumb_skin_{sid}.png', 'swatch': f'ui/shop/swatch_{sid}.png'} for sid, k in part_skins.SKINS.items()]
sp['backgrounds'] = [{'id': 'teal', 'name': 'Teal (default)', 'tile': 'ui/background/bg_pattern_tile.png', 'full': 'ui/background/bg_full_portrait.png', 'thumb': 'ui/shop/thumb_bg_teal.png', 'swatch': 'ui/shop/swatch_bg_teal.png'}] + \
    [{'id': t, 'name': c['name'], 'tile': f'ui/background/themes/bg_{t}_tile.png', 'full': f'ui/background/themes/bg_{t}_full_portrait.png', 'thumb': f'ui/shop/thumb_bg_{t}.png', 'swatch': f'ui/shop/swatch_bg_{t}.png'} for t, c in part_skins.BGS.items()]
sp['map'] = {'tile': 'ui/map/map_path_tile.png', 'nodes': ['node_locked', 'node_current', 'node_completed_blank', 'node_completed_s0', 'node_completed_s1', 'node_completed_s2', 'node_completed_s3'],
             'parts': ['marker_here', 'star_full', 'star_empty'], 'props': [f'prop_{n}' for n in part_world.PROPS]}
sp['daily'] = {'ids': [n for n in R.items['daily']]}
sp['combo'] = {'ids': [n for n in R.items['combo']]}
sp['coins'] = {'ids': [n for n in R.items['coins']]}
json.dump(sp, open(f'{OUT}/specials.json', 'w'), indent=1)

# ---------------- layout-expansion ----------------
L = {'screen_css_px': [360, 640], 'scales': {'@1x': 1, '@2x': 2, '@3x': 3},
 'map': {'tile_px_1x': [360, 640], 'repeat': 'vertical, seamless', 'path_centre_x': 'x(y) = 180 + 70 * sin(2*pi*y / 640), y measured in the tile (and screen) CSS px; repeats every 640',
         'node_canvas_px_1x': [72, 80], 'node_circle_centre_in_canvas': [36, 50], 'node_circle_radius': 24, 'node_spacing_y': 80,
         'place_node': 'draw the node canvas at (x(y) - 36, y - 50) for the node centre y', 'marker_canvas_px_1x': [36, 48], 'marker_tip_in_canvas': [18, 46],
         'place_marker': 'with (nodeX, nodeY) = node circle centre: draw the marker canvas at (nodeX - 18, nodeY - 79), so the tip sits 8px above the circle',
         'number_text': {'font': 'Fredoka 700', 'size_px': 22, 'colour_current': '#2B2233', 'colour_completed': '#F6F0E0', 'centre': 'node centre'},
         'stars_in_canvas': [[14, 24, 9], [36, 14, 11], [58, 24, 9]], 'props_note': 'place props at least 54px from the path centre line'},
 'card': {'size_px_1x': [300, 380], 'title_centre': [150, 40], 'art_plate': [62, 80, 176, 136], 'big_tile': [102, 88, 96, 120], 'copy_rect': [28, 224, 244, 56],
          'copy_font': 'Fredoka 500, 19px, #2B2233, centred, line height 25', 'title_font': 'Fredoka 600 24px #F6F0E0 with 2px #3A2A1E shadow', 'button': [88, 304, 124, 56], 'button_label': 'Got it'},
 'coins': {'pill_px_1x': [116, 40], 'coin_small_px': [24, 24], 'coin_small_at': [-4, 5], 'plus_btn_px': [34, 36], 'plus_btn_at': [84, 0], 'text_centre': [48, 19],
           'text_font': 'Fredoka 600 18px #F2C14E', 'example_canvas_px': [124, 40]},
 'combo': {'plate_px_1x': [180, 56], 'badge_px_1x': [52, 52], 'badge_at_in_popup': [0, 4], 'plate_at_in_popup': [24, 2], 'popup_canvas_px': [204, 60],
           'badge_text': 'x2..x5, Fredoka 700 24px #F6F0E0 with 2.4px #2B2233 outline, centre (26,30)', 'label_text': 'Combo!, Fredoka 700 26px, same style, centre (128,28)'},
 'daily': {'header_px_1x': [340, 72], 'header_text_centre': [170, 32], 'day_badge_px_1x': [56, 64], 'day_number_centre': [28, 42], 'daily_icon_px_1x': [64, 66]},
 'thumbs': {'skin_thumb_px': [56, 64], 'bg_thumb_px': [56, 80], 'swatch_px': [24, 24]}}
json.dump(L, open(f'{OUT}/layout-expansion-360x640.json', 'w'), indent=1)

# ---------------- checks ----------------
def L24(img):
    return np.asarray(img.convert('L').resize((24, 27), Image.LANCZOS), dtype=np.float32)
def P2(path, s=2): return Image.open(f'{OUT}/{path}{sx(s)}.png').convert('RGBA')
ids = [fid for fid, n, g, b in FACES]
sp_ids = [sid for sid, n, b in faces]
face_img = {fid: P2(f'tiles/faces/face_{fid}') for fid in ids}
face_img.update({sid: P2(f'tiles/special/face_{sid}') for sid in sp_ids})
skin_base = {'classic': P2('tiles/base/tile_base')}
skin_fill = {'classic': hexrgb(CREAM)}
for sid, k in part_skins.SKINS.items():
    skin_base[sid] = P2(f'tiles/skins/{sid}/{sid}_tile_base'); skin_fill[sid] = hexrgb(k['face'])
out = ['Expansion checks (generated by _src/gen_expansion.py)\n']
for sk, base in skin_base.items():
    G = {}; ratios = {}
    for fid, fi in face_img.items():
        G[fid] = L24(Image.alpha_composite(base, fi).crop((4, 4, 86, 96)))
        a = np.asarray(fi).astype(float); m = a[..., 3] > 200
        px = a[..., :3][m]
        lf = lum(skin_fill[sk])
        L_ = np.array([lum(tuple(p)) for p in px[::7]])
        cr = (np.maximum(L_, lf) + 0.05) / (np.minimum(L_, lf) + 0.05)
        ratios[fid] = float((cr >= 1.5).mean())
    pairs = sorted((float(np.mean(np.abs(G[a] - G[b]))), a, b) for a, b in itertools.combinations(G, 2))
    worst = sorted(ratios.items(), key=lambda kv: kv[1])[:3]
    txt = [f'Skin: {sk}   faces: {len(G)} (36 base + {len(sp_ids)} special)   pairs: {len(pairs)}',
           f'min pair diff: {pairs[0][0]:.1f}   median: {pairs[len(pairs)//2][0]:.1f}   (24x27 px greyscale, mean abs diff 0-255; base-only baseline min was 17.5)',
           f'face fill {"#%02X%02X%02X" % skin_fill[sk]}   ink outline contrast vs fill: {contrast(hexrgb(INK), skin_fill[sk]):.1f}:1',
           f'share of face-art pixels with contrast >= 1.5:1 against the fill (lower = more outline-dependent): min {worst[0][1]:.2f} ({worst[0][0]}), next {worst[1][0]} {worst[1][1]:.2f}, {worst[2][0]} {worst[2][1]:.2f}',
           'Closest 8 pairs:'] + [f'  {d:5.1f}  {a} vs {b}' for d, a, b in pairs[:8]]
    open(f'{OUT}/check/distinctness_{sk}.txt', 'w').write('\n'.join(txt) + '\n')
    out += txt + ['']
    print(sk, 'min pair', round(pairs[0][0], 1), pairs[0][1:], 'worst contrast', worst[0])
# overlay readability: correlation of greyscale face (24px) with and without overlay on classic base
base = skin_base['classic']
for ov in ['overlay_ice', 'overlay_ice_cracked', 'overlay_lock']:
    ovi = P2(f'tiles/special/{ov}')
    cors = {}; G2 = {}
    for fid in ids + sp_ids:
        plain = L24(Image.alpha_composite(base, face_img[fid]).crop((4, 4, 86, 96)))
        over = L24(Image.alpha_composite(Image.alpha_composite(base, face_img[fid]), ovi).crop((4, 4, 86, 96)))
        G2[fid] = over
        cors[fid] = float(np.corrcoef(plain.ravel(), over.ravel())[0, 1])
    pr = sorted((float(np.mean(np.abs(G2[a] - G2[b]))), a, b) for a, b in itertools.combinations(G2, 2))
    wc = min(cors.items(), key=lambda kv: kv[1])
    t = f'{ov}: min correlation with the plain face {wc[1]:.3f} ({wc[0]}), min pair diff among covered faces {pr[0][0]:.1f} ({pr[0][1]} vs {pr[0][2]})'
    out.append(t); print(t)
open(f'{OUT}/check/expansion_checks.txt', 'w').write('\n'.join(out) + '\n')
print('expansion done')
