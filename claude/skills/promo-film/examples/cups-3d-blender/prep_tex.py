"""Flatten each snapshot wrap onto white board and crop the wall texture (x 469..5291, y 86..2136)."""
import os, sys
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
W = os.path.dirname(os.path.abspath(__file__))
IDS = open(f"{W}/ids.txt").read().split()

def one(args):
    s, i = args
    im = Image.open(f"{W}/wraps/{s}/{i}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    wall = bg.convert("RGB").crop((469, 86, 5291, 2136))
    os.makedirs(f"{W}/tex/{s}", exist_ok=True); os.makedirs(f"{W}/tex/{s}-half", exist_ok=True)
    wall.save(f"{W}/tex/{s}/{i}.png", compress_level=1)
    wall.resize((wall.width // 2, wall.height // 2), Image.LANCZOS).save(f"{W}/tex/{s}-half/{i}.png", compress_level=1)
    return s, i, wall.size

if __name__ == "__main__":
    jobs = [(s, i) for s in ("colour", "oneink") for i in IDS]
    with ProcessPoolExecutor(12) as ex:
        for r in ex.map(one, jobs): pass
    print("done", len(jobs), r)
