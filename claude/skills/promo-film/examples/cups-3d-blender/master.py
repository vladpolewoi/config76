"""Master the score: integrated loudness to TARGET LUFS (ffmpeg ebur128), true-peak limiting (4x oversampled,
look-ahead) to CEIL dBTP, TPDF-dithered 16-bit WAV.   python3 master.py OUT.wav [TARGET] [CEIL]"""
import sys, os, re, subprocess, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score
SR = score.SR

def write_f32(path, x):
    data = x.T.astype("<f4").tobytes()
    with open(path, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 2, SR, SR * 8, 8, 32)
                + b"data" + struct.pack("<I", len(data)) + data)

def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1))
    return I, tp, lra

def upsample4(x):
    n = x.shape[-1]
    X = np.fft.rfft(x, axis=-1)
    Y = np.zeros(x.shape[:-1] + (2 * n + 1,), complex)
    Y[..., :X.shape[-1]] = X
    return np.fft.irfft(Y, 4 * n, axis=-1) * 4

def limit(x, ceil_db, look=0.004, rel=0.09):
    ceil = 10 ** (ceil_db / 20)
    up = upsample4(x)
    pk = np.abs(up).max(0).reshape(-1, 4).max(1)[:x.shape[1]]        # true-ish peak per sample
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    la = int(look * SR)
    # look-ahead: running minimum over the next la samples
    from numpy.lib.stride_tricks import sliding_window_view
    padd = np.concatenate([need, np.ones(la)])
    g = sliding_window_view(padd, la + 1).min(1)[:len(need)]
    # smooth release (attack instant thanks to look-ahead), then a short attack ramp
    out = np.empty_like(g); cur = 1.0; a = np.exp(-1 / (rel * SR))
    for i, v in enumerate(g):
        cur = v if v < cur else v + (cur - v) * a
        out[i] = cur
    k = np.hanning(2 * la + 1); k /= k.sum()
    out = np.minimum(out, np.convolve(out, k, mode="same"))
    return x * out

if __name__ == "__main__":
    dst = sys.argv[1]
    target = float(sys.argv[2]) if len(sys.argv) > 2 else -14.0
    ceil = float(sys.argv[3]) if len(sys.argv) > 3 else -1.8
    mix, music, fxb = score.build()
    tmp = dst + ".tmp.wav"
    x = mix / np.abs(mix).max() * 0.5
    for it in range(4):
        write_f32(tmp, x)
        I, tp, lra = measure(tmp)
        print(f"pass {it}: I {I:.2f} LUFS, TP {tp:.2f} dBTP, LRA {lra}")
        if abs(I - target) < 0.15 and tp <= ceil + 0.05:
            break
        x = x * 10 ** ((target - I) / 20)
        x = limit(x, ceil)
    rng = np.random.default_rng(7)
    d = (rng.random(x.shape) - rng.random(x.shape)) / 32768
    pcm = np.clip(np.round((x + d) * 32767), -32768, 32767).astype("<i2")
    import wave
    with wave.open(dst, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.T.tobytes())
    os.remove(tmp)
    print("final", measure(dst), dst)
