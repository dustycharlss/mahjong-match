# Mahjong Tile Match: art drop v2 (Squid)

All art here is original. It was generated procedurally from SVG (`_src/`) and rendered with cairosvg, then composited and packed with Pillow. No reference art was traced or copied.
Delivered 2026-12-12. This is art only: nothing in /workspace/tc or other repos was touched.

**Target (from Noodle):** a static web app / PWA (Vite, plain JS) on GitHub Pages, portrait only. It is match-3 with the 7-slot tray: three identical tiles clear, so the gameplay mock is right.
The design reference is **360x640 CSS px**, and the layout scales to fit portrait widths from 360 to 430 px.

## Folder layout
```
mahjong/
  tiles/base/    tile_base, tile_back, overlay_select, overlay_hint, overlay_blocked   (48x60 CSS px)
  tiles/faces/   face_<id>.png  36 transparent face layers, same 48x60 canvas as the base
  tiles/full/    tile_<id>.png  36 pre-composited tiles (base + face, with shadow)
  ui/background/ bg_pattern_tile (120x120 CSS px, seamless), bg_full_portrait (360x640 CSS px)
  ui/tray/       tray_bar (348x76, 7 slots baked in), tray_frame (same bar without slots, 9-slice), tray_slot (44x58)
  ui/boosters/   booster_{shuffle,magnet,hint,undo}[_disabled] (64x66), badge_1..9, badge_plus, badge_blank (26x26)
  ui/header/     btn_back, btn_menu, btn_menu_dot (48x50), level_plate (180x46)
  ui/panels/     panel_win, panel_lose (300x380, ornaments baked in, for fixed size)
                 panel_win_9slice, panel_lose_9slice (frame + ribbon only), panel_overlay_stars, panel_overlay_tray (same 300x380 canvas)
                 btn_{green,orange,blue}_blank, btn_next/retry/home/play (124x56)
  icons/         icon-192, icon-512 (purpose any), icon-maskable-512, apple-touch-icon-180, splash-1080x1920, splash-1080x1920-notext, manifest-snippet.json
  slices.json    9-slice insets per scale + CSS border-image strings
  atlas/         atlas_tiles@{1,2,3}x.png/.json, atlas_ui@{1,2,3}x.png/.json  (TexturePacker-style "frames" hash, px)
  faces.json     face ids, names and groups, plus file paths
  layout-360x640pt.json   suggested positions in CSS px for the mock screen
  fonts/         Fredoka variable TTF + OFL licence
  check/         distinctness.txt, faces_24px_grey_x3.png, nine_slice_demo.png
  preview/       preview_sheet.png, preview_icons.png, mock_gameplay/win/lose_1080x1920.png
  _src/          generator scripts: mj_common.py, gen_assets.py, gen_preview.py, gen_icons.py, gen_slices.py. Rebuild all with:
                 cd _src && python3 gen_assets.py && python3 gen_icons.py && python3 gen_slices.py && python3 gen_preview.py
```

## Scales and naming
- Every sprite comes as `name.png` (@1x), `name@2x.png` and `name@3x.png`. Pick by devicePixelRatio (DPR).
- 1 design unit = 1 CSS px at @1x. The design screen is **360x640 CSS px**, so @3x = 1080x1920.
- Lay elements out in CSS px at the design size (or scaled by a single fit factor for 360-430 px widths), and let the browser pick the @2x/@3x bitmap.

**CSS / DPR usage (Vite, plain JS):**
```css
/* background-image: the browser chooses by DPR */
.tile { width: 48px; height: 60px;
  background: image-set(url("tiles/full/tile_dot_1.png") 1x,
                        url("tiles/full/tile_dot_1@2x.png") 2x,
                        url("tiles/full/tile_dot_1@3x.png") 3x) center / 100% 100% no-repeat; }
```
```html
<!-- <img>: srcset with density descriptors; set width/height in CSS px -->
<img src="ui/boosters/booster_hint.png"
     srcset="ui/boosters/booster_hint.png 1x, ui/boosters/booster_hint@2x.png 2x, ui/boosters/booster_hint@3x.png 3x"
     width="64" height="66" alt="Hint">
```
```js
// canvas: choose the scale yourself and draw at CSS-px sizes (ctx.scale(dpr, dpr) on a DPR-sized canvas)
const s = Math.min(3, Math.max(1, Math.ceil(window.devicePixelRatio || 1)));
const src = 'tiles/full/tile_dot_1' + (s === 1 ? '' : '@' + s + 'x') + '.png';
```
Atlases work the same way: load `atlas/atlas_ui@Nx.png` for the chosen N and use the frame rects in `atlas_ui@Nx.json`, which are in that image's pixels. The PNGs and atlases need no conversion.

| Asset | CSS px (@1x) | @2x px | @3x px |
|---|---|---|---|
| tile (base, face, overlay, full) | 48x60 | 96x120 | 144x180 |
| tile visible face rect inside canvas | x1 y1 w43 h48 | | |
| 3D edge (bottom) | about 8 CSS px below the face | | |
| tray_bar / tray_frame | 348x76 | 696x152 | 1044x228 |
| tray slot (in tray_bar) | 42x56 at x=9+48*i, y=10 | | |
| booster button | 64x66 (circle 58, shadow below) | 128x132 | 192x198 |
| badge | 26x26 | 52x52 | 78x78 |
| btn_back/menu | 48x50 | 96x100 | 144x150 |
| level_plate | 180x46 | 360x92 | 540x138 |
| panel_win/lose (+ _9slice, overlays) | 300x380 | 600x760 | 900x1140 |
| panel buttons | 124x56 | 248x112 | 372x168 |
| bg_pattern_tile | 120x120 | 240x240 | 360x360 |
| bg_full_portrait | 360x640 | 720x1280 | 1080x1920 |

Atlas sizes: tiles 398x370 / 796x740 / 1194x1110; UI 678x680 / 1356x1360 / 2034x2040. All are at most 2048, so they are safe on old phones. Big backgrounds are kept out of the UI atlas. The 9-slice-only pieces (tray_frame, panel_*_9slice, panel_overlay_*) are standalone files, not in the atlas, so every atlas stays at most 2048 px.

## Tile layering and composite order
Draw these at the same x,y, all on the same 48x60 canvas:
1. `tile_base`: cream face, thick tan 3D edge and the soft drop shadow (baked in, falls down-right).
2. `face_<id>`: the transparent face art.
3. Optional state overlay, drawn last:
   - `overlay_select`: static gold rim + 14% gold tint, for a tapped tile.
   - `overlay_hint`: static blue rim, for the hint booster.
   - `overlay_blocked`: 42% dark-teal silhouette for tiles that are covered or can't be picked. You can instead tint the tile with rgba(14,34,38,0.42).

A face-down tile is `tile_back` on its own, with no face layer.
`tiles/full/tile_<id>` = steps 1+2 pre-baked, if you'd rather use one image per tile.

**Board stacking (mock values):**
- Pitch 46 x 56 CSS px.
- Each higher layer is offset (+21, +24) CSS px from the layer below: half a cell, lifted (-2,-4) for depth.
- Draw lower layers first, and within a layer draw top-to-bottom rows so the shadows overlap correctly.
- The mock board area is x8 y176 w344 h364 CSS px.

**Tray tiles:** draw at scale 0.875 (42x52.5 CSS px), at slot x + tray x, slot y + 1.5.

## Face list (ids to pair on)
Tiles match only when the id is identical. Each id is one distinct face; there are no "any flower matches any flower" sets.
The game is match-3 with the 7-slot tray, so deal each id in multiples of 3.

| # | id | name | group |
|---|---|---|---|
| 0 | `dot_1` | One Dot | dots |
| 1 | `dot_2` | Two Dots | dots |
| 2 | `dot_3` | Three Dots | dots |
| 3 | `dot_4` | Four Dots | dots |
| 4 | `dot_5` | Five Dots | dots |
| 5 | `bam_1` | One Bamboo | bamboo |
| 6 | `bam_2` | Two Bamboo | bamboo |
| 7 | `bam_3` | Three Bamboo | bamboo |
| 8 | `bam_4` | Four Bamboo | bamboo |
| 9 | `char_1` | Character 1 | characters |
| 10 | `char_2` | Character 2 | characters |
| 11 | `char_3` | Character 3 | characters |
| 12 | `char_9` | Character 9 | characters |
| 13 | `wind_east` | East Wind | winds |
| 14 | `wind_south` | South Wind | winds |
| 15 | `wind_west` | West Wind | winds |
| 16 | `wind_north` | North Wind | winds |
| 17 | `dragon_red` | Red Dragon | dragons |
| 18 | `dragon_green` | Green Dragon | dragons |
| 19 | `dragon_white` | White Dragon | dragons |
| 20 | `flower_lotus` | Lotus | flowers |
| 21 | `flower_plum` | Plum Blossom | flowers |
| 22 | `flower_chrys` | Chrysanthemum | flowers |
| 23 | `flower_orchid` | Orchid | flowers |
| 24 | `season_spring` | Spring Sprout | seasons |
| 25 | `season_summer` | Summer Sun | seasons |
| 26 | `season_autumn` | Autumn Leaf | seasons |
| 27 | `season_winter` | Winter Snowflake | seasons |
| 28 | `fruit_watermelon` | Watermelon | fruit |
| 29 | `fruit_cherries` | Cherries | fruit |
| 30 | `fruit_strawberry` | Strawberry | fruit |
| 31 | `fruit_grapes` | Grapes | fruit |
| 32 | `animal_bunny` | Bunny | animals |
| 33 | `animal_cat` | Cat | animals |
| 34 | `animal_fish` | Fish | animals |
| 35 | `animal_panda` | Panda | animals |

**Accessibility touches:**
- Winds carry a big Latin letter (E/S/W/N) in a coloured badge, and the badge sits in a different corner per wind.
- Characters carry an Arabic digit plus a coloured 萬 pill.
- So the in-laws don't need to read Chinese.

## Distinctness check
```
Pairwise mean absolute greyscale difference (0-255) of each composited face, downscaled to 24x27 px.
faces: 36  pairs: 630  min: 17.5  median: 48.6

Closest 15 pairs (greyscale diff | colour diff):
  17.5 |   22.0  char_2 vs char_3
  20.4 |   19.7  char_3 vs char_9
  20.7 |   27.5  char_2 vs char_9
  22.8 |   25.4  char_1 vs char_3
  26.2 |   27.2  char_1 vs char_9
  26.5 |   38.2  dragon_green vs fruit_strawberry
  27.0 |   28.6  dot_3 vs dot_5
  27.0 |   27.7  dragon_red vs season_autumn
  27.2 |   36.9  fruit_watermelon vs animal_fish
  27.8 |   27.0  wind_east vs wind_south
  27.9 |   26.1  wind_south vs wind_west
  28.0 |   41.4  dragon_red vs dragon_green
  28.1 |   38.5  dragon_green vs flower_plum
  28.5 |   29.8  season_autumn vs fruit_strawberry
  28.6 |   34.2  dragon_green vs animal_bunny
```
- The median pair differs by about 49 grey levels.
- The closest pairs are the Character tiles. They still differ by glyph shape (一 二 三 九), digit, and colour: navy, dark green, orange, red.
- If playtesting shows they get confused, drop to 2 Character faces or swap them for more symbols.
- See `check/faces_24px_grey_x3.png` for the 24 px greyscale strip.

## Colours (hex)
| Use | Hex |
|---|---|
| Tile face cream / highlight / inner line | #F4EAD2 / #F6F0E0 / #E2D2AE |
| Tile edge / edge dark / outline | #C9A874 / #A07E50 / #6B5135 |
| Tile back red / ornament | #B8322E / #E9D3A6 |
| Face ink outline | #2B2233 |
| Blue / red / green / dark green | #2F6FC9 / #D23A35 / #2E9A4A / #1F6E3A |
| Yellow / orange / pink / purple / navy / brown | #F2B62B / #EE7E22 / #EC6F9E / #7B4FB8 / #1E2F5C / #8A5A33 |
| Select rim / hint rim / blocked tint | #F2C230 / #4FA3E0 / #0E2226 @42% |
| Background teal (tile base) / pattern | #1F6F73 / #16575A |
| Full bg gradient top / bottom | #2A8186 / #17585B |
| Header plate / gold trim / gold text and icons | #134B4E / #D9A441 / #F2C14E |
| Tray body / slot / rim | #7A2226 / #4E1417 / #D9A441 (+ static soft rim #F2C66A @30%) |
| Booster body / icon outline / badge red | #4A2E1E / #3A2414 / #D7372F |
| Buttons green / orange / blue | #3E9B4F / #E07A2B / #2F6FC9 |
| Panel card / panel title text / body text | #F4EAD2 / #F6F0E0 on ribbon / #2B2233 |

The brightest channel in any PNG is 246: light pink #F6A8C4 and cream highlight #F6F0E0, and every save goes through clamp246() in _src/mj_common.py, which caps channels at 246 (the SVG rasteriser can leave a small overshoot in faint edge pixels). Nothing is pure white, and there are no glows beyond the static tray rim.

## Font
**Fredoka** (Google Fonts, SIL Open Font License 1.1). The variable TTF is in `fonts/` with OFL-Fredoka.txt. Self-host it:
```css
@font-face { font-family: "Fredoka"; src: url("fonts/Fredoka-VariableFont_wdth,wght.ttf") format("truetype"); font-weight: 300 700; font-display: swap; }
```

| Text | Settings |
|---|---|
| Level header | weight 600, 21 CSS px, #F2C14E, centred at (180,44) CSS px |
| Panel title | weight 600, 24 CSS px, #F6F0E0, with a 2 px #3A2A1E drop shadow, centred at (150,40) in the panel |
| Panel body | weight 600, 22 CSS px, #2B2233 |
| Panel sub-line | weight 500, 18 CSS px, #6B5135 |
| Button labels | weight 600, 22 CSS px, #F6F0E0 |
| Badge numbers | weight 700, 16 CSS px, #F6F0E0 |

- Labelled buttons (Next/Retry/Home/Play) and badges 1-9 are baked for convenience.
- Use the `*_blank` button and badge plus live text for anything else: other languages, counts over 9.
- CJK on the tiles is baked art, drawn with Noto Sans CJK, which is also OFL.

## Comfort and performance
- No animation frames are supplied, and nothing should flash or pulse. If you animate select, use a single soft scale (about 1.05) or a slide, never blinking.
- All PNGs are RGBA and optimised. Total drop is about 7.4 MB including previews and icons; the shipped @3x atlases are about 0.5 MB.


## 9-slice (stretchable UI)
The panels, tray, level plate and buttons keep their corners and edges inside fixed insets, with a plain, stretchable middle. I checked every stretch zone at every scale: it is uniform along the stretch direction (`_src/gen_slices.py`), and `check/nine_slice_demo.png` shows each piece original vs stretched.

| Piece | file @1x | inset L,T,R,B @1x | @2x | @3x |
|---|---|---|---|---|
| `panel_win_9slice` | `ui/panels/panel_win_9slice.png` | 44, 76, 44, 36 | 88, 152, 88, 72 | 132, 228, 132, 108 |
| `panel_lose_9slice` | `ui/panels/panel_lose_9slice.png` | 44, 76, 44, 36 | 88, 152, 88, 72 | 132, 228, 132, 108 |
| `tray_frame` | `ui/tray/tray_frame.png` | 26, 24, 26, 26 | 52, 48, 52, 52 | 78, 72, 78, 78 |
| `level_plate` | `ui/header/level_plate.png` | 24, 22, 24, 24 | 48, 44, 48, 48 | 72, 66, 72, 72 |
| `btn_green_blank` | `ui/panels/btn_green_blank.png` | 22, 18, 22, 22 | 44, 36, 44, 44 | 66, 54, 66, 66 |
| `btn_orange_blank` | `ui/panels/btn_orange_blank.png` | 22, 18, 22, 22 | 44, 36, 44, 44 | 66, 54, 66, 66 |
| `btn_blue_blank` | `ui/panels/btn_blue_blank.png` | 22, 18, 22, 22 | 44, 36, 44, 44 | 66, 54, 66, 66 |

- Insets are [left, top, right, bottom].
- The @1x insets are also the CSS px border widths. The @2x/@3x values are source pixels of that image.
- `slices.json` has the same data plus ready CSS strings.

**CSS border-image** (slice values are source-image px, so they change per scale; the border widths stay in CSS px):
```css
/* panel_win_9slice */
/* @1x */ border-image: url("ui/panels/panel_win_9slice.png") 76 44 36 44 fill / 76px 44px 36px 44px stretch;
/* @2x */ border-image: url("ui/panels/panel_win_9slice@2x.png") 152 88 72 88 fill / 76px 44px 36px 44px stretch;
/* @3x */ border-image: url("ui/panels/panel_win_9slice@3x.png") 228 132 108 132 fill / 76px 44px 36px 44px stretch;
/* panel_lose_9slice */
/* @1x */ border-image: url("ui/panels/panel_lose_9slice.png") 76 44 36 44 fill / 76px 44px 36px 44px stretch;
/* @2x */ border-image: url("ui/panels/panel_lose_9slice@2x.png") 152 88 72 88 fill / 76px 44px 36px 44px stretch;
/* @3x */ border-image: url("ui/panels/panel_lose_9slice@3x.png") 228 132 108 132 fill / 76px 44px 36px 44px stretch;
/* tray_frame */
/* @1x */ border-image: url("ui/tray/tray_frame.png") 24 26 26 26 fill / 24px 26px 26px 26px stretch;
/* @2x */ border-image: url("ui/tray/tray_frame@2x.png") 48 52 52 52 fill / 24px 26px 26px 26px stretch;
/* @3x */ border-image: url("ui/tray/tray_frame@3x.png") 72 78 78 78 fill / 24px 26px 26px 26px stretch;
/* level_plate */
/* @1x */ border-image: url("ui/header/level_plate.png") 22 24 24 24 fill / 22px 24px 24px 24px stretch;
/* @2x */ border-image: url("ui/header/level_plate@2x.png") 44 48 48 48 fill / 22px 24px 24px 24px stretch;
/* @3x */ border-image: url("ui/header/level_plate@3x.png") 66 72 72 72 fill / 22px 24px 24px 24px stretch;
/* btn_green_blank */
/* @1x */ border-image: url("ui/panels/btn_green_blank.png") 18 22 22 22 fill / 18px 22px 22px 22px stretch;
/* @2x */ border-image: url("ui/panels/btn_green_blank@2x.png") 36 44 44 44 fill / 18px 22px 22px 22px stretch;
/* @3x */ border-image: url("ui/panels/btn_green_blank@3x.png") 54 66 66 66 fill / 18px 22px 22px 22px stretch;
/* btn_orange_blank */
/* @1x */ border-image: url("ui/panels/btn_orange_blank.png") 18 22 22 22 fill / 18px 22px 22px 22px stretch;
/* @2x */ border-image: url("ui/panels/btn_orange_blank@2x.png") 36 44 44 44 fill / 18px 22px 22px 22px stretch;
/* @3x */ border-image: url("ui/panels/btn_orange_blank@3x.png") 54 66 66 66 fill / 18px 22px 22px 22px stretch;
/* btn_blue_blank */
/* @1x */ border-image: url("ui/panels/btn_blue_blank.png") 18 22 22 22 fill / 18px 22px 22px 22px stretch;
/* @2x */ border-image: url("ui/panels/btn_blue_blank@2x.png") 36 44 44 44 fill / 18px 22px 22px 22px stretch;
/* @3x */ border-image: url("ui/panels/btn_blue_blank@3x.png") 54 66 66 66 fill / 18px 22px 22px 22px stretch;
```
The element also needs a real border for the image to show, e.g. border: 76px 44px 36px 44px solid transparent; (match the widths above).
With DPR switching, use one rule per scale, e.g. `@media (min-resolution: 2dppx)` and `(min-resolution: 3dppx)`. Or skip border-image and draw the 9 parts on a canvas.

**Overlays (central ornaments moved out of the stretch zones):**
- `panel_win` and `panel_lose` still have their ornaments baked in (stars, mini tray). Use them at the fixed 300x380 size.
- For stretching, use `panel_win_9slice` / `panel_lose_9slice`, which are the frame and ribbon only. The ribbon sits inside the top inset (76), and its middle is plain, so it stretches cleanly.
- Then draw `panel_overlay_stars` or `panel_overlay_tray` on top. They share the 300x380 canvas, so at the native size, overlay at (0,0) recreates the original panel (max pixel difference 1).
- When the panel is resized, place the overlay unscaled and centred horizontally: x = (newWidth - 300) / 2, y = 0.
- `tray_bar` has the 7 slots baked in. For stretching, use `tray_frame` (no slots) and place 7 `tray_slot` images on top, spaced evenly.
- Buttons: stretch the `btn_*_blank` versions and draw the label as live text (Fredoka 600, 22 px, #F6F0E0). The labelled `btn_next/retry/home/play` have baked text, so use them at their native size only.
- The level plate has no ornament, so it stretches as is.

## App icons and splash (`icons/`)
| File | Size | Notes |
|---|---|---|
| `icon-192.png` | 192x192 | purpose any; rounded-square teal tile with a gold ring, transparent corners |
| `icon-512.png` | 512x512 | purpose any; same art |
| `icon-maskable-512.png` | 512x512 | full-bleed teal, opaque; all motif pixels are within 193 px of the centre, inside the 204.8 px safe radius (central 80% circle) |
| `apple-touch-icon-180.png` | 180x180 | opaque RGB, no alpha, square (iOS rounds the corners) |
| `splash-1080x1920.png` | 1080x1920 | teal pattern background, tile stack, title "Mahjong Match" |
| `splash-1080x1920-notext.png` | 1080x1920 | same, without the title, for drawing your own title or localisation |

- The motif is three cream tiles: lotus and plum blossom tilted behind, red dragon in front.
- The title is Fredoka 600 at 128 px, gold #F2C14E with a #3A2A1E outline and a soft dark shadow. It is centred at (540, 430).
- To change the title, edit `TITLE` in `_src/gen_icons.py` and rerun it, or use the no-text splash and draw the title in HTML/CSS.
- Every icon goes through clamp246.
- Preview: `preview/preview_icons.png`.

**Manifest snippet** (also in `icons/manifest-snippet.json`; adjust paths to your Vite public dir):
```json
{
  "name": "Mahjong Match",
  "short_name": "Mahjong",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#17585B",
  "theme_color": "#1F6F73",
  "icons": [
    {
      "src": "icons/icon-192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "icons/icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "icons/icon-maskable-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "maskable"
    }
  ]
}
```
```html
<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" sizes="180x180" href="icons/apple-touch-icon-180.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
```
For an iOS launch screen, use `splash-1080x1920.png` via `apple-touch-startup-image`, or show it as an in-app loading screen.
