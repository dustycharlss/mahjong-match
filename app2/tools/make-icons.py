from PIL import Image, ImageDraw
import os
out = os.path.join(os.path.dirname(__file__), "..", "icons"); os.makedirs(out, exist_ok=True)
def icon(size, maskable=False):
    s = size; im = Image.new("RGBA", (s, s), (15, 92, 85, 255)); d = ImageDraw.Draw(im)
    if not maskable:
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.2), fill=(15, 92, 85, 255))
    sc = 0.62 if maskable else 0.74
    tw, th = s * sc * 0.8, s * sc
    x0, y0 = (s - tw) / 2 - s * 0.02, (s - th) / 2 - s * 0.02
    e = s * 0.035
    d.rounded_rectangle([x0 + e, y0 + e * 1.4, x0 + tw + e, y0 + th + e * 1.4], radius=int(s * 0.06), fill=(168, 149, 106, 255))
    d.rounded_rectangle([x0, y0, x0 + tw, y0 + th], radius=int(s * 0.06), fill=(251, 246, 230, 255), outline=(227, 214, 176, 255), width=max(1, int(s * 0.008)))
    cx, cy = x0 + tw / 2, y0 + th / 2
    for r, c in [(tw * 0.36, (198, 40, 40)), (tw * 0.23, (255, 255, 255)), (tw * 0.12, (198, 40, 40))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    return im
icon(192).save(os.path.join(out, "icon-192.png")); icon(512).save(os.path.join(out, "icon-512.png"))
icon(512, True).save(os.path.join(out, "icon-maskable-512.png")); icon(180, True).save(os.path.join(out, "apple-touch-icon.png"))
print("icons ok")
