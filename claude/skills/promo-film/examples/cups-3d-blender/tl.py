"""Timeline for the brag film: every motion is a pure function of the frame number (30 fps, 25 frames/beat).

Shots: 1 = H1 frames 0-199, 2 = H2 200-324, 3 = H3 325-499, 4 = the stand 500-649.
"""
import math

FPS, BEAT, N = 30, 25, 650
ART, TEXT, QR = -56.5, 38.5, 136.2          # yaw, degrees: which u faces the lens (u = yaw_rad * 31.9725 mm)
CREEP = 4.0                                 # degrees of creep into ART over the first beat of each hero

SHOTS = {1: (0, 199), 2: (200, 324), 3: (325, 499), 4: (500, 649)}
HERO = {1: "girbu-sestry", 2: "sevastian-shag", 3: "vozian-pastyri"}

# The stand, front -> back, columns left / centre / right (plan 6, scene 4).
STAND = [
    ("sevastian-shag", "vozian-pastyri", "girbu-sestry"),
    ("sevastian-pokayanie", "vozian-sluzhenie", "girbu-transformare"),
    ("sevastian-molchanie", "vozian-cerkov", "girbu-blagodarnost"),
    ("sevastian-ispytaniya", "vozian-poklonenie", "girbu-lico"),
    ("sevastian-dary", "vozian-shtil", "girbu-ropot"),
    ("sevastian-sud", "vozian-semya", "girbu-sovet"),
]
LAND = [None, 519, 525, 531, 538, 544]      # landing frame per row (row 0 = heroes, already there)
FROM = [0, -1, +1, -1, +1, -1]              # row 2 from the left, 3 right, 4 left, 5 right, 6 left
SLIDE = 18                                  # frames per slide


def shot_of(f):
    for k, (a, b) in SHOTS.items():
        if a <= f <= b:
            return k
    raise ValueError(f)


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smoother(t):
    t = clamp(t)
    return t * t * t * (t * (6 * t - 15) + 10)


def ease_out(t, p=3.0):
    t = clamp(t)
    return 1 - (1 - t) ** p


def hermite5(t, v0n, d):
    """Quintic: p(0)=0, p'(0)=v0n, p''(0)=0, p(1)=d, p'(1)=0, p''(1)=0 (t in 0..1, v0n = v0 * T)."""
    t = clamp(t)
    h1 = t - 6 * t ** 3 + 8 * t ** 4 - 3 * t ** 5
    h5 = 10 * t ** 3 - 15 * t ** 4 + 6 * t ** 5
    return h1 * v0n + h5 * d


def hero_yaw(f, f0):
    """Creep into ART over [f0, f0+25), turn ART -> TEXT over [f0+25, f0+50], hold."""
    v = CREEP / BEAT
    if f < f0 + BEAT:
        return ART - CREEP + v * (f - f0)
    t = (f - f0 - BEAT) / BEAT
    return ART + hermite5(t, v * BEAT, TEXT - ART)


def yaw(f):
    s = shot_of(f)
    f0 = SHOTS[s][0]
    if s == 1:
        if f < 100:
            return hero_yaw(f, 0)
        return TEXT + (QR - TEXT) * smoother((f - 100) / BEAT)
    if s in (2, 3):
        return hero_yaw(f, f0)
    return ART


# Camera for the hero shots: a scale (1 = A-frame), the target height on the cup axis (mm) and where on screen
# the target sits (px from top). B-frame = QR close-up.
# ty: target's depth (mm, negative = towards the lens; B aims at the QR's surface point), elev in degrees.
A_CAM = dict(scale=1.0, zt=44.0, ty=0.0, ys=1132.0, elev=8.5)
B_CAM = dict(scale=1.41, zt=28.0, ty=-30.15, ys=1402.0, elev=3.0)


def hero_cam(f):
    s = shot_of(f)
    if s == 1:
        push = 0.03 / 100                   # per frame, A-frame push in scene 1
        if f <= 100:
            return dict(A_CAM, scale=1.0 + push * f)
        a = dict(A_CAM, scale=1.0 + push * 100)
        t = (f - 100) / BEAT
        if t >= 1:
            return dict(B_CAM)
        k = hermite5(t, push * BEAT / (B_CAM["scale"] - a["scale"]), 1.0)
        return {key: a[key] + (B_CAM[key] - a[key]) * k for key in a}
    if s == 2:
        return dict(A_CAM, scale=1.0 + 0.03 * (f - 200) / 125)
    if s == 3:
        return dict(A_CAM, scale=1.03 + 0.035 * (f - 325) / 175)
    raise ValueError(f)


def row_offset(row, f):
    """Sideways offset (fraction of the travel, signed) of a stand row at frame f; 0 = in place."""
    if row == 0:
        return 0.0
    land = LAND[row]
    t = (f - (land - SLIDE)) / SLIDE
    return FROM[row] * (1 - ease_out(t, 2.6))


def stand_drift(f):
    """0 at the cut (500) -> 1 at the end (649), linear: the camera's slow drift back and up."""
    return clamp((f - 500) / 149)


# Film text: (block, alpha, rise px) for frame f. One block at a time.
def text_state(f):
    def fin(a, b):
        return smoother((f - a) / (b - a))
    out = []
    if f <= 106:
        a = 1.0 if f <= 100 else 1 - fin(100, 106)
        if a > 0:
            out.append(("D1", a, 0.0))
    if 107 <= f <= 199:
        a = fin(107, 113)
        out.append(("Q1", a, 10 * (1 - ease_out((f - 107) / 8))))
    if 200 <= f <= 324:
        out.append(("D2", 1.0, 0.0))
    if 325 <= f <= 499:
        out.append(("D3", 1.0, 0.0))
    if f >= 538:
        out.append(("T1", fin(538, 547), 10 * (1 - ease_out((f - 538) / 11))))
    if f >= 541:
        out.append(("T2", fin(541, 549), 10 * (1 - ease_out((f - 541) / 10))))
    return out


def corners_state(f):
    """Viewfinder corners: (alpha, scale) — close from 1.25x to 1.0x over frames 150-156, then stay."""
    if not (150 <= f <= 199):
        return None
    t = (f - 150) / 6
    return clamp(t / 0.5), 1.0 + 0.25 * (1 - ease_out(t, 3))
