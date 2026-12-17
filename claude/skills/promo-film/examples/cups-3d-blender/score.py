"""The score: D major, 72 BPM, 26 beats on the film's grid (beat n starts at frame (n-1)*25).
Three voices (harmonium pad, felt piano, round bass) + effects in the key, one shared room. numpy only.

  python3 score.py OUT.wav
"""
import sys, math
import numpy as np

SR = 48000
BEAT = 25 / 30                      # s
N_BEATS = 26
DUR = 650 / 30                      # 21.667 s
L = int(round(DUR * SR))
rng = np.random.default_rng(1976)


def t_beat(b):                      # beat number (1-based, may be fractional) -> seconds
    return (b - 1) * BEAT


def t_frame(f):
    return f / 30


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, r, sus=1.0):
    e = np.ones(n) * sus
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na) ** 1.5 * sus
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def place(buf, sig, t0):
    i = int(round(t0 * SR))
    if i >= buf.shape[-1]:
        return
    j = min(buf.shape[-1], i + sig.shape[-1])
    buf[..., i:j] += sig[..., :j - i]


def lowpass(x, fc):
    """One-pole-ish smooth lowpass via FFT (zero phase, gentle 12 dB/oct)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 2)
    return np.fft.irfft(X, len(x))


def highpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (f / fc) ** 2 / (1 + (f / fc) ** 2)
    return np.fft.irfft(X, len(x))


# ------------------------------------------------------------------------------------------- harmony
#  (start beat, end beat, pad voicing, bass)
CHORDS = [
    (1, 3, [57, 62, 66, 69], 50),           # D
    (3, 5, [57, 62, 66, 71], 47),           # Bm7
    (5, 7, [55, 62, 67, 71], 43),           # G
    (7, 8, [57, 62, 64, 69], 45),           # Asus4
    (8, 9, [57, 61, 64, 69], 45),           # A
    (9, 10, [59, 62, 66, 71], 47),          # Bm      (cut 200)
    (10, 11, [59, 62, 67, 71], 43),         # G
    (11, 13, [57, 62, 66, 69], 42),         # D/F#
    (13, 13.5, [57, 62, 64, 69], 45),       # Asus4
    (13.5, 14, [57, 61, 64, 69], 45),       # A
    (14, 15, [57, 62, 66, 69], 50),         # D       (cut 325)
    (15, 16, [57, 62, 66, 69], 42),         # D/F#
    (16, 18, [59, 62, 67, 71], 43),         # G       («Мы нужны друг другу»)
    (18, 20, [59, 62, 67, 71], 40),         # Em7
    (20, 21, [57, 62, 64, 69], 45),         # Asus4
    (21, 23, [55, 61, 64, 69], 45),         # A7      (cut 500, the stand)
    (23, 27, [57, 62, 64, 66, 69], 38),     # D(add9) final
]

#  melody: (beat, midi, length in beats, velocity, bell?)
MELODY = [
    (1, 69, 2.0, 0.55, False),              # A4: the film is already running
    (3, 78, 1.5, 0.85, True),               # F#5 — H1 words land
    (4.5, 76, 0.5, 0.45, False),            # E5 passing
    (6, 74, 1.0, 0.80, True),               # D5 — QR lands
    (8, 73, 1.0, 0.45, False),              # C#5 passing into the cut
    (11, 81, 1.5, 0.80, True),              # A5 — H2 words land
    (12.5, 79, 0.5, 0.40, False),           # G5 passing
    (13, 76, 1.0, 0.45, False),             # E5
    (16, 74, 2.0, 0.80, True),              # D5 — «Мы нужны друг другу», long
    (18, 71, 2.0, 0.55, False),             # B4, held
    (20, 69, 1.0, 0.45, False),             # A4
    (23, 78, 4.0, 0.85, False),             # F#5 over the final chord
]

RUN = [(519, 66), (525, 69), (531, 71), (538, 74), (544, 76)]   # plucks, D-major pentatonic, rising


# ------------------------------------------------------------------------------------------- voices
def harmonium(m, dur, a=0.12, r=0.5):
    n = int((dur + r) * SR)
    t = np.arange(n) / SR
    f0 = hz(m)
    sig = np.zeros(n)
    for det in (-0.0018, 0.0021):                       # two reeds, slightly apart
        f = f0 * (1 + det)
        ph = rng.random() * 2 * np.pi
        for k in range(1, 14):
            if f * k > 6000:
                break
            amp = (1 / k ** 1.25) * (1.0 if k % 2 else 0.75)
            sig += amp * np.sin(2 * np.pi * f * k * t + ph * k)
    sig *= 1 + 0.025 * np.sin(2 * np.pi * 4.6 * t)        # breath
    e = np.ones(n)
    na = int(a * SR); e[:na] = np.linspace(0, 1, na) ** 1.4
    nr = int(r * SR); e[-nr:] *= np.exp(-np.linspace(0, 5, nr))
    return sig * e / 6.0


def felt_piano(m, dur, vel):
    n = int((dur + 2.8) * SR)
    t = np.arange(n) / SR
    f0 = hz(m)
    B = 0.00018                                          # inharmonicity
    sig = np.zeros(n)
    for k in range(1, 12):
        fk = f0 * k * math.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        amp = vel * (1 / k ** 1.9) * (1.15 if k == 2 else 1.0)
        dec = 0.55 + 0.45 * k
        sig += amp * np.exp(-t * dec * (0.9 + 0.3 * (f0 / 440))) * np.sin(2 * np.pi * fk * t)
    # felt hammer: a soft thump of lowpassed noise
    hn = int(0.02 * SR)
    ham = rng.standard_normal(hn) * np.exp(-np.linspace(0, 6, hn)) * 0.05 * vel
    sig[:hn] += lowpass(ham, 900)
    a = int(0.006 * SR); sig[:a] *= np.linspace(0, 1, a)
    # damper at note end (soft)
    off = int(dur * SR)
    if off < n:
        sig[off:] *= np.exp(-np.arange(n - off) / SR * 2.2)
    return sig * 0.5


def bell(m, vel):
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    f0 = hz(m)
    sig = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.6), (2.0, 0.45, 2.4), (2.76, 0.35, 3.2), (5.40, 0.18, 5.0), (8.93, 0.08, 8.0)):
        sig += amp * np.exp(-t * dec) * np.sin(2 * np.pi * f0 * ratio * t)
    a = int(0.005 * SR); sig[:a] *= np.linspace(0, 1, a) ** 2
    return sig * vel * 0.62


def bass(m, dur, r=0.35):
    n = int((dur + r) * SR)
    t = np.arange(n) / SR
    f0 = hz(m)
    sig = (np.sin(2 * np.pi * f0 * t) + 0.62 * np.sin(2 * np.pi * 2 * f0 * t + 0.3)
           + 0.36 * np.sin(2 * np.pi * 3 * f0 * t + 0.7) + 0.16 * np.sin(2 * np.pi * 4 * f0 * t)
           + 0.07 * np.sin(2 * np.pi * 5 * f0 * t))
    # a soft pluck at the head, then a round sustain
    e = 0.78 + 0.22 * np.exp(-t * 5)
    a = int(0.012 * SR); e[:a] *= np.linspace(0, 1, a)
    nr = int(r * SR); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return sig * e * 0.30


def pluck(m, vel):
    """Karplus-Strong, harp-like."""
    f0 = hz(m)
    n = int(2.6 * SR)
    p = int(round(SR / f0))
    buf = lowpass(rng.standard_normal(p * 4), 3500)[:p]
    out = np.zeros(n)
    out[:p] = buf
    for i in range(p, n):
        out[i] = 0.4985 * (out[i - p] + out[i - p + 1]) if i - p + 1 < n else 0
    a = int(0.002 * SR); out[:a] *= np.linspace(0, 1, a)
    return out / (np.abs(out).max() + 1e-9) * vel * 1.0


def setdown(vel):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 28) + 0.5 * np.sin(2 * np.pi * 225 * t) * np.exp(-t * 36)
    s += lowpass(rng.standard_normal(n) * np.exp(-t * 60), 700) * 0.3
    return s * vel * 0.32


def swell(t_end, dur=BEAT, root=74):
    """Paper/air: noise rising for a beat, tuned to the chord by a few resonances, ending on the landing."""
    n = int((dur + 0.05) * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    # sweep: blend lowpassed -> brighter
    lo = lowpass(x, 700); hi = highpass(lowpass(x, 5200), 900)
    k = np.clip(t / dur, 0, 1)
    air = lo * (1 - k) + hi * k
    # tuned part: narrow resonances at chord tones (FFT shaping)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    shape = np.zeros_like(f)
    for m in (root, root + 4, root + 7, root + 12, root + 16):
        shape += np.exp(-((f - hz(m)) / (hz(m) * 0.012)) ** 2)
    tuned = np.fft.irfft(X * shape, n)
    tuned /= np.abs(tuned).max() + 1e-9
    air /= np.abs(air).max() + 1e-9
    e = (k ** 2.4)
    e[int(dur * SR):] = np.linspace(1, 0, n - int(dur * SR)) ** 2       # ends on the landing
    sig = (0.7 * air + 0.5 * tuned) * e
    return sig * 1.75, t_end - dur


def tick():
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    s = highpass(lowpass(rng.standard_normal(n) * np.exp(-t * 400), 4200), 1500) * 1.4
    s += 0.5 * np.sin(2 * np.pi * hz(93) * t) * np.exp(-t * 70)        # A6, a tiny wooden ping
    return s * 1.05


# ------------------------------------------------------------------------------------------- room
def reverb_ir(rt60=2.3, n_s=3.2, pre=0.022):
    n = int(n_s * SR)
    t = np.arange(n) / SR
    irs = []
    for ch in range(2):
        x = rng.standard_normal(n) * np.exp(-6.9 * t / rt60)
        # darker as it decays: crossfade towards a lowpassed copy
        lp = lowpass(x, 2600)
        k = np.clip(t / 1.2, 0, 1)
        x = x * (1 - k) + lp * k
        x = lowpass(x, 7000)
        early = np.zeros(n)
        for d, g in ((0.011, 0.5), (0.017, 0.38), (0.029, 0.3), (0.041, 0.22), (0.053, 0.16)):
            early[int((d + 0.003 * ch) * SR)] += g * (1 if (ch + int(d * 1000)) % 2 else -1)
        x = x * 0.9 + early * 3
        x = np.concatenate([np.zeros(int(pre * SR)), x])[:n]
        irs.append(x / np.sqrt((x ** 2).sum()))
    return np.array(irs)


def convolve(x, ir):
    n = len(x) + ir.shape[1]
    nfft = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, nfft)
    return np.array([np.fft.irfft(X * np.fft.rfft(ir[c], nfft), nfft)[:len(x)] for c in range(2)])


def pan(x, p):
    """p in -1..1, equal power."""
    a = (p + 1) * np.pi / 4
    return np.array([x * np.cos(a), x * np.sin(a)])


# ------------------------------------------------------------------------------------------- build
def build():
    T = L + int(3.5 * SR)
    pad = np.zeros(T); pno = np.zeros((2, T)); bas = np.zeros(T); fx = np.zeros((2, T))
    for (b0, b1, voicing, bn) in CHORDS:
        t0, t1 = t_beat(b0), min(t_beat(b1), DUR)
        dur = t1 - t0
        first = b0 == 1
        for m in voicing:
            s = harmonium(m, dur + 0.08, a=0.012 if first else 0.11, r=0.45 if b0 < 23 else 1.6)
            place(pad, s * (0.9 if m > 66 else 1.0), t0 - (0 if first else 0.04))
        place(bas, bass(bn, dur + 0.05, r=0.3 if b0 < 23 else 1.4), t0)
    for (b, m, ln, vel, has_bell) in MELODY:
        t0 = t_beat(b)
        p = felt_piano(m, ln * BEAT, vel)
        place(pno, pan(p, 0.12), t0)
        if has_bell:
            place(fx, pan(bell(m + 12, vel), -0.15), t0)
    for b in (2, 5, 10, 15):                        # turns: swell ends exactly on the landing
        root = {2: 71, 5: 67, 10: 66, 15: 67}[b]
        s, ts = swell(t_beat(b + 1), root=root)
        place(fx, pan(s, 0.0), ts)
    place(fx, pan(tick(), 0.1), t_frame(150))
    for k, (f, m) in enumerate(RUN):
        place(fx, pan(pluck(m, 0.75 + 0.05 * k), -0.35 + 0.17 * k), t_frame(f))
        place(fx, pan(setdown(1.0), 0.0), t_frame(f))
    # mix: music bus + effects bus 10-12 dB under, one room
    music = np.array([pad * 0.44, pad * 0.44]) + pno * 1.6 + np.array([bas, bas]) * 0.85
    fxb = fx * 0.42
    dry = music + fxb
    wet = convolve(pad * 0.20 + pno.mean(0) * 0.75 + fx.mean(0) * 0.42 * 0.55, reverb_ir())
    mix = dry + wet * 0.55
    mix = highpass_stereo(mix, 38)
    mix = mix[:, :L]
    # ending: decay to silence inside the last second
    t = np.arange(L) / SR
    fade = np.clip((DUR - 0.08 - t) / 1.6, 0, 1) ** 1.6
    mix *= fade
    a = int(0.004 * SR); mix[:, :a] *= np.linspace(0, 1, a)
    return mix, music[:, :L], fxb[:, :L]


def highpass_stereo(x, fc):
    return np.array([highpass(c, fc) for c in x])


if __name__ == "__main__":
    out = sys.argv[1]
    mix, music, fxb = build()
    def rms_db(x):
        return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
    print("music rms dB", round(rms_db(music), 1), "fx rms dB", round(rms_db(fxb), 1),
          "diff", round(rms_db(music) - rms_db(fxb), 1))
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.5
    import wave
    pcm = (np.clip(mix.T, -1, 1) * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("wrote", out, mix.shape[1] / SR, "s")
