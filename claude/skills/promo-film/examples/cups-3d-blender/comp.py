"""Composite Blender frames + film type + viewfinder corners, and encode.

  python3 comp.py --frames DIR --probe DIR/probe-shot1.json --stills 12,37,... --outdir DIR
  python3 comp.py --frames DIR --probe ... --video OUT.mp4 [--poster 620 --poster-out brag.jpg]

DIR holds f0000.png..f0649.png (16-bit). Frames 126-199 may be missing: the QR hold is one still frame (125).
"""
import os, sys, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw

W = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, W)
import tl  # noqa: E402

FW, FH = 1080, 1920
INK = (42, 37, 33)

ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True)
ap.add_argument("--probe", required=True)
ap.add_argument("--stills")
ap.add_argument("--outdir")
ap.add_argument("--video")
ap.add_argument("--poster", type=int, default=620)
ap.add_argument("--poster-out")
ap.add_argument("--crf", default="15")
ap.add_argument("--arm", type=float, default=46)
a = ap.parse_args()

LAYERS = {}
for name in ("D1", "Q1", "D2", "D3", "T1", "T2"):
    im = np.asarray(Image.open(f"{W}/comp/layers/{name}.png")).astype(np.float32) / 255.0
    LAYERS[name] = im
BOX = json.load(open(a.probe))["160"]["box"]
QC = json.load(open(a.probe))["160"]["qr"]["c"]


def src_frame(f):
    if 126 <= f <= 199 and not os.path.exists(f"{a.frames}/f{f:04d}.png"):
        return 125
    return f


def load16(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint16).reshape(FH, FW, 3).astype(np.float32) / 65535.0


def over(img, layer, alpha, rise):
    """Straight-alpha layer over img (sRGB values 0..1), shifted up by `rise` px (sub-pixel)."""
    if alpha <= 0:
        return img
    lay = layer
    if rise:
        i = int(np.floor(rise)); fr = rise - i
        a0 = np.roll(lay, -i, axis=0); a1 = np.roll(lay, -(i + 1), axis=0)
        lay = a0 * (1 - fr) + a1 * fr
    al = lay[..., 3:4] * alpha
    return img * (1 - al) + lay[..., :3] * al


def corners_layer(alpha, scale):
    S = 4
    im = Image.new("L", (FW * S, FH * S), 0)
    d = ImageDraw.Draw(im)
    cx, cy = QC
    arm, wdt = a.arm * S, 5 * S
    for name, (sx, sy) in dict(tl=(1, 1), tr=(-1, 1), bl=(1, -1), br=(-1, -1)).items():
        x, y = BOX[name]
        x = (cx + (x - cx) * scale) * S; y = (cy + (y - cy) * scale) * S
        d.line([(x, y + sy * arm), (x, y), (x + sx * arm, y)], fill=255, width=wdt, joint="curve")
        for px, py in ((x, y + sy * arm), (x + sx * arm, y)):
            d.ellipse([px - wdt / 2, py - wdt / 2, px + wdt / 2, py + wdt / 2], fill=255)
    m = np.asarray(im.resize((FW, FH), Image.LANCZOS)).astype(np.float32)[..., None] / 255.0
    return m * alpha * 0.92


_corner_cache = {}
def composite(f, img):
    for name, al, rise in tl.text_state(f):
        img = over(img, LAYERS[name], al, rise)
    cs = tl.corners_state(f)
    if cs:
        key = (round(cs[0], 4), round(cs[1], 4))
        if key not in _corner_cache:
            _corner_cache[key] = corners_layer(*cs)
        m = _corner_cache[key]
        img = img * (1 - m) + np.array(INK, np.float32) / 255.0 * m
    return img


def to8(img, seed=76):
    """TPDF dither to 8 bit (no banding in the backdrop gradient)."""
    rng = np.random.default_rng(seed)
    n = rng.random(img.shape, np.float32) - rng.random(img.shape, np.float32)
    return np.clip(img * 255.0 + n * 0.75 + 0.5, 0, 255).astype(np.uint8)


def frame(f):
    return composite(f, load16(f"{a.frames}/f{src_frame(f):04d}.png"))


if a.stills:
    os.makedirs(a.outdir, exist_ok=True)
    for s in a.stills.split(","):
        f = int(s)
        Image.fromarray(to8(frame(f), f)).save(f"{a.outdir}/c{f:04d}.png")
    print("stills", a.stills)

if a.video:
    poster = to8(frame(a.poster), a.poster)
    if a.poster_out:
        Image.fromarray(poster).save(a.poster_out, quality=93, subsampling=0)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(tl.FPS),
           "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-c:v", "libx264", "-preset", "slow", "-crf", a.crf, "-profile:v", "high", "-tune", "film",
           "-x264-params", "keyint=60:min-keyint=30",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-movflags", "+faststart", a.video]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        for c0 in range(0, tl.N, 24):
            futs = [ex.submit(lambda f: poster if f == 0 else to8(frame(f), f), f) for f in range(c0, min(c0 + 24, tl.N))]
            for fu in futs:
                p.stdin.write(fu.result().tobytes())
    p.stdin.close(); p.wait()
    print("video", a.video, p.returncode)
