"""px.py IMG x,y[,w] ... : mean 8-bit sRGB values (from 16-bit PNG via ffmpeg) of boxes around points."""
import sys, subprocess, numpy as np
def load16(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint16).reshape(1920, 1080, 3).astype(np.float32) / 257.0
if __name__ == "__main__":
    a = load16(sys.argv[1])
    for s in sys.argv[2:]:
        v = [int(t) for t in s.split(",")]
        x, y, w = v[0], v[1], (v[2] if len(v) > 2 else 6)
        print(s, np.round(a[y - w:y + w, x - w:x + w].reshape(-1, 3).mean(0), 1))
