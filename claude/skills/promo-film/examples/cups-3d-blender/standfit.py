"""Pinhole model of the stand: find camera elevation/distance and step rise/depth so that all 18 pictures are
whole, front cups >= 220 px, back >= 130 px, the set fits y 600..1690 (plan 6, scene 4). Scale-free: the
focal length is solved from the front-cup width."""
import math
import numpy as np
RB, RT, H = 26.67, 37.275, 85.4
def r(z): return RB + (RT - RB) * z / H
A = np.linspace(0, 2 * np.pi, 180)
U = np.linspace(-0.69, 0.69, 9)
def run(e_deg, d, R, D, s0=40, S=118, front_w=236):
    e = math.radians(e_deg)
    T = np.array([0, 2.5 * D, s0 + 2.5 * R + 44])
    fwd = np.array([0, math.cos(e), -math.sin(e)]); up = np.array([0, math.sin(e), math.cos(e)])
    C = T - d * fwd
    def P(p):
        v = p - C
        z = v @ fwd
        return v[:, 0] / z, -(v @ up) / z
    rows = []
    for k in range(6):
        y, z = k * D, s0 + k * R
        rim = np.stack([39.9 * np.sin(A), y - 39.9 * np.cos(A), np.full_like(A, z + 88)], 1)
        pic = np.stack([r(15) * np.sin(U), y - r(15) * np.cos(U), np.full_like(U, z + 15)], 1)
        top = np.stack([r(73) * np.sin(U), y - r(73) * np.cos(U), np.full_like(U, z + 73)], 1)
        rx, ry = P(rim); px, py = P(pic)
        bx, by = P(np.array([[0, y - RB, z]]))
        rows.append(dict(rim=ry.min(), pb=py.max(), base=by[0], w=rx.max() - rx.min(),
                         xl=P(np.array([[-S - 39.9, y, z + 86]]))[0][0], xr=P(np.array([[S + 39.9, y, z + 86]]))[0][0]))
    F = front_w / rows[0]["w"]
    m = [(rows[k]["rim"] - rows[k + 1]["pb"]) * F for k in range(5)]
    h = (rows[0]["base"] - rows[5]["rim"]) * F
    return dict(F=F, margins=m, h=h, back=rows[5]["w"] * F, width=(rows[0]["xr"] - rows[0]["xl"]) * F,
                top=rows[5]["rim"] * F, bottom=rows[0]["base"] * F)
res = []
for e in []:
    for R in (72, 76, 80, 84, 88, 92):
        for D in (95, 100, 105, 110, 115):
            for d in range(500, 4000, 50):
                o = run(e, d, R, D)
                if min(o["margins"]) < 12 or o["back"] < 132 or o["h"] > 1090 or o["width"] > 1040:
                    continue
                res.append((round(min(o["margins"])), e, R, D, d, round(o["h"]), round(o["back"]), round(o["width"]),
                            round(o["F"] * 36 / 1920, 1)))
res.sort(key=lambda t: -t[0])
print(len(res))
for x in res[:30]:
    print(x)
print("---- relaxed: margins>=10, back>=128, width<=1060; sorted by height")
res = []
for e in []:
    for R in (72, 80, 88, 96, 104):
        for D in (90, 100, 110):
            for d in range(400, 4000, 100):
                o = run(e, d, R, D)
                if min(o["margins"]) < 10 or o["back"] < 128 or o["width"] > 1060:
                    continue
                res.append((round(o["h"]), e, R, D, d, round(min(o["margins"])), round(o["back"]), round(o["width"]), round(o["F"] * 36 / 1920, 1)))
res.sort()
for x in res[:20]:
    print(x)
print("---- refine at front 208 px")
res = []
for e in np.arange(4, 10.5, 0.5):
    for R in (76, 78, 80, 82, 84):
        for D in (95, 100, 105, 110, 115):
            for d in range(1000, 2000, 50):
                o = run(e, d, R, D, front_w=208)
                if min(o["margins"]) < 9 or o["back"] < 134 or o["width"] > 1000:
                    continue
                res.append((round(o["h"]), e, R, D, d, [round(x) for x in o["margins"]], round(o["back"]), round(o["width"]), round(o["F"] * 36 / 1920, 1)))
res.sort()
for x in res[:15]:
    print(x)
