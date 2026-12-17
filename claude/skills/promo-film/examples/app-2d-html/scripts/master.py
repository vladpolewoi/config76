"""Gain to target LUFS, then a lookahead true-peak limiter (4x oversampled detection)."""
import numpy as np, scipy.signal as sg, scipy.ndimage as nd, subprocess, re, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import soundfile_shim as sf
A = os.path.join(os.path.dirname(__file__), '..', 'audio'); SR = 48000
x, _ = sf.read(f'{A}/mix_raw.wav'); x = x.T
def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]); return I, tp
def limit(y, ceil_db=-1.3):
    c = 10 ** (ceil_db / 20); os4 = sg.resample_poly(y, 4, 1, axis=1)
    pk = np.abs(os4).max(axis=0).reshape(-1, 4).max(axis=1)[:y.shape[1]]
    g = np.minimum(1, c / np.maximum(pk, 1e-9))
    la = int(.004 * SR); g = nd.minimum_filter1d(g, 2 * la + 1)
    g = nd.uniform_filter1d(g, la)                      # smooth attack
    rel = np.exp(-1 / (.08 * SR)); out = g.copy()       # release
    for i in range(1, len(out)):
        if out[i] > out[i-1]: out[i] = min(out[i], out[i-1] * rel + (1 - rel))
    return y * out
target = -14.0; gain = 0.0
for it in range(3):
    y = limit(x * 10 ** (gain / 20)); sf.write(f'{A}/mix.wav', y.T, SR)
    I, tp = measure(f'{A}/mix.wav'); print(f'iter {it}: gain {gain:+.2f} dB -> {I} LUFS, TP {tp} dBTP')
    if abs(I - target) < .25: break
    gain += target - I
