"""sheet.py OUT.png W IMG... : side-by-side contact strip, each image scaled to width W (handles 16-bit PNG)."""
import sys, numpy as np
from PIL import Image, ImageDraw
out, w, paths = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = []
for p in paths:
    im = Image.open(p)
    if im.mode in ("I;16", "I;16B", "I") or (im.mode == "RGB" and False):
        im = im.point(lambda v: v / 257).convert("L")
    if im.mode not in ("RGB", "RGBA", "L"):
        a = np.asarray(im).astype(np.float32)
        im = Image.fromarray((a / 257).clip(0, 255).astype(np.uint8))
    im = im.convert("RGB")
    ims.append(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS))
H = max(i.height for i in ims)
sheet = Image.new("RGB", (w * len(ims) + 8 * (len(ims) - 1), H + 26), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for k, (im, p) in enumerate(zip(ims, paths)):
    sheet.paste(im, (k * (w + 8), 26)); d.text((k * (w + 8) + 4, 6), p.split("/")[-1], fill=(230, 230, 230))
sheet.save(out)
