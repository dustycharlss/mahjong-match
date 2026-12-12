# Mahjong Match — Art spec (for Squid)

Everything the game draws comes from **art/faces.json** (the single manifest) and the **art/** folder.
Drop new files in with the same names, or change the paths in the manifest. No code changes needed.

## Tiles
- **Face art size:** 100 × 125 viewBox (aspect **4:5**, portrait). Export SVG (preferred) or PNG at 400 × 500.
- **Transparent background.** The cream tile body, 3D edge and drop shadow are drawn by the game (CSS) underneath the face. Keep about 4% padding; the game already insets the face by ~4 px.
- **On-screen size:** about 48–60 CSS px wide on a 390-px phone (≈ 0.5 in). Faces must read at 48 × 60 px. Use bold shapes, thick strokes (≥ 6 units in the 100-unit box), and no fine detail or thin lines.
- **High contrast for older players:** saturated red (#c62828), blue (#1546a8), green (#137a3a), black ink, on cream (#fbf6e6). Every face in a level must be told apart at a glance. Avoid near-identical pairs (for example, two fruits that are both round and red).
- **Covered tiles:** the game darkens them with a 55% dark overlay. Faces need to stay recognisable but clearly "off" when darkened.

## Face list (37 ids, in art/faces.json)
| Suit | ids | Notes |
|---|---|---|
| Dots | dot1 … dot9 | circles in the classic counts and layouts |
| Bamboo | bam1 … bam9 | sticks; bam1 is traditionally a special picture (ours is a bamboo shoot—an original bird is welcome) |
| Characters | char1 … char9 | CJK numerals 一 二 三 四 五 六 七 八 九 over red 萬. Placeholders use system CJK fonts; please supply outlined artwork so no font is needed |
| Flowers | flower-plum, flower-orchid, flower-mum, flower-lotus | |
| Fruit | fruit-watermelon, fruit-cherry, fruit-orange, fruit-grapes, fruit-pear, fruit-strawberry | fun symbols; more can be added (just add ids to the manifest) |

Adding faces: add "id": "art/faces/<id>.svg" to faces in the manifest. The generator uses every id listed, up to about 24 per level.

## UI pieces (manifest key ui; null = built-in CSS look)
| key | piece | size / notes |
|---|---|---|
| tileFront | blank tile body with 3D edge | 4:5 plus edge; should match the CSS look: cream face, tan bottom/right edge |
| tileCovered | optional covered-tile treatment | otherwise a dark overlay |
| felt | background | portrait 1080 × 2340, calm teal/green felt, low detail, nothing flashing |
| trayBar / traySlot | 7-slot tray at the top | full-width bar about 390 × 80; slots 4:5 |
| boosterShuffle, boosterMagnet, boosterHint, boosterUndo | round booster buttons | 132 × 132 (shown at 66 px) with the label shown under them in text |
| back, menu, soundOn, soundOff | header buttons | 104 × 104 (shown at 52 px) |
| winBadge, loseBadge | art for the win and lose panels | about 600 × 300 |
| app icon | icons/icon-192.png, icon-512.png, icon-maskable-512.png | maskable: keep the art in the middle 60% |

Rules: original art only, nothing copied from other mahjong apps. No flashing or strobing.
Currently wired: faces and felt. Tray, booster and tile-body images are listed so Squid can supply them; the code hook for them is a small follow-up.
