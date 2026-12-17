"""Film type layers (RU, plan section 7, word for word) as RGBA PNGs at 1080x1920.

Rendered at 3x with Alegreya / Alegreya Sans (HarfBuzz shaping via raqm) and downsampled, so the type is smooth
and unhinted. Each block is one layer; T's second line is its own layer (T2) so a public cut can drop it.
"""
import os, json
from PIL import Image, ImageDraw, ImageFont

W = os.path.dirname(os.path.abspath(__file__))
OUT = f"{W}/comp/layers"
SS = 3
FW, FH = 1080, 1920
INK = (42, 37, 33)          # the film's voice: warm neutral dark, not a pastor's ink
SOFT = (104, 96, 88)        # second lines
SAFE = (72, 1008)

TEXT = {
    "D1": ("15 марта 2026", "Александр Гырбу сказал:"),
    "Q1": ("Не верите?", "QR откроет запись на этих самых словах."),
    "D2": ("7 июля 2024", "Дмитрий Севастьян сказал:"),
    "D3": ("29 марта 2026", "Николай Возиян сказал:"),
    "T1": ("18 фраз наших пасторов",),
    "T2": ("К 20 декабря. Пока — сюрприз.",),
}


def font(kind, px):
    if kind == "serif":
        f = ImageFont.truetype(f"{W}/fonts/Alegreya-VF.ttf", px * SS, layout_engine=ImageFont.Layout.RAQM)
        f.set_variation_by_axes([460])
        return f
    if kind == "sans":
        return ImageFont.truetype(f"{W}/fonts/AlegreyaSans-Medium.ttf", px * SS, layout_engine=ImageFont.Layout.RAQM)
    if kind == "sansr":
        return ImageFont.truetype(f"{W}/fonts/AlegreyaSans-Regular.ttf", px * SS, layout_engine=ImageFont.Layout.RAQM)
    raise ValueError(kind)


def line_img(text, kind, px, color, track=0.0):
    """One line, tightly cropped to its ink box horizontally, with the font's ascent/descent vertically.
    Returns (RGBA image at SS, baseline y within it)."""
    f = font(kind, px)
    asc, desc = f.getmetrics()
    if track:
        widths = [f.getlength(c) for c in text]
        total = sum(widths) + track * px * SS * (len(text) - 1)
    else:
        total = f.getlength(text)
    pad = 4 * SS
    im = Image.new("L", (int(total + 2 * pad), asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, w in zip(text, widths):
            d.text((x, pad + asc), c, font=f, fill=255, anchor="ls")
            x += w + track * px * SS
    else:
        d.text((pad, pad + asc), text, font=f, fill=255, anchor="ls")
    rgba = Image.new("RGBA", im.size, (*color, 0)); rgba.putalpha(im)
    return rgba, pad + asc, total


# style per block: list of (kind, px, color, tracking, baseline y on the 1080x1920 frame)
STYLE = {
    "D": [("sans", 56, SOFT, 0.045, 330), ("serif", 74, INK, 0.0, 438)],
    "Q1": [("serif", 74, INK, 0.0, 322), ("sansr", 50, SOFT, 0.01, 402)],
    "T1": [("serif", 74, INK, 0.0, 352)],
    "T2": [("sans", 50, SOFT, 0.02, 432)],
}


def block(name):
    st = STYLE["D"] if name.startswith("D") else STYLE[name]
    canvas = Image.new("RGBA", (FW * SS, FH * SS), (0, 0, 0, 0))
    boxes = []
    for text, (kind, px, color, track, base) in zip(TEXT[name], st):
        im, by, w = line_img(text, kind, px, color, track)
        x = (FW * SS - im.width) // 2
        y = base * SS - by
        canvas.alpha_composite(im, (x, y))
        bb = im.getbbox()
        boxes.append([round((x + bb[0]) / SS), round((y + bb[1]) / SS), round((x + bb[2]) / SS), round((y + bb[3]) / SS)])
    out = canvas.resize((FW, FH), Image.LANCZOS)
    return out, boxes


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    for name in TEXT:
        im, boxes = block(name)
        im.save(f"{OUT}/{name}.png")
        meta[name] = boxes
        ok = all(SAFE[0] <= b[0] and b[2] <= SAFE[1] and 180 <= b[1] and b[3] <= 1690 for b in boxes)
        print(name, boxes, "inside safe area" if ok else "OUTSIDE SAFE AREA")
    json.dump(meta, open(f"{OUT}/boxes.json", "w"), indent=1)
