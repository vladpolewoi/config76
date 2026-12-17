"""Reference76 brag soundtrack: 120 BPM, A minor, 22.0 s. Music + SFX on one grid, one room.
Writes work/audio/mix_raw.wav (float, 48 kHz stereo) and per-bus stats."""
import numpy as np, scipy.signal as sg, soundfile_shim as sf, sys, os

SR = 48000; DUR = 22.0; N = int(SR * DUR); BEAT = 0.5
OUT = os.path.join(os.path.dirname(__file__), '..', 'audio')
rng = np.random.default_rng(76)
mf = lambda m: 440.0 * 2 ** ((m - 69) / 12)
BUSES = ['pad', 'pluck', 'bass', 'kick', 'hat', 'clap', 'sfx', 'bell']
bus = {b: np.zeros((2, N)) for b in BUSES}
SEND = {'pad': .20, 'pluck': .28, 'bass': 0, 'kick': 0, 'hat': .06, 'clap': .22, 'sfx': .30, 'bell': .45}

def place(b, sig, t0, pan=0.0, g=1.0):
    if sig.ndim == 1:
        a = (pan + 1) * np.pi / 4
        sig = np.vstack([sig * np.cos(a), sig * np.sin(a)]) * np.sqrt(2)
    i0 = int(round(t0 * SR)); n = sig.shape[1]
    s0 = max(0, -i0); i0c = max(0, i0); i1 = min(N, i0 + n)
    if i1 > i0c: bus[b][:, i0c:i1] += g * sig[:, s0:s0 + (i1 - i0c)]

def T(d): return np.arange(int(d * SR)) / SR
def sos_f(kind, f, order=2): return sg.butter(order, f, kind, fs=SR, output='sos')
def filt(x, kind, f, order=2): return sg.sosfilt(sos_f(kind, f, order), x)
def sweep(x, kind, f_of_t, order=2, hop=256):
    """time-varying butterworth, chunked with state carry"""
    y = np.zeros_like(x); zi = None; prev = None
    for i in range(0, len(x), hop):
        f = f_of_t(i / SR)
        sos = sos_f(kind, f, order)
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        y[i:i + hop], zi = sg.sosfilt(sos, x[i:i + hop], zi=zi)
    return y

# ---------------- harmony ----------------
V = {'Am9': [57, 60, 64, 67, 71], 'Fmaj9': [53, 57, 60, 64, 67], 'Cmaj7': [55, 60, 64, 67, 71], 'G6': [55, 59, 62, 64, 67]}
ROOT = {'Am9': 45, 'Fmaj9': 41, 'Cmaj7': 48, 'G6': 43}
ARP = {'Am9': [69, 72, 76, 79, 81, 79, 76, 72], 'Fmaj9': [69, 72, 76, 77, 79, 77, 76, 72],
       'Cmaj7': [67, 72, 76, 79, 83, 79, 76, 72], 'G6': [67, 71, 74, 76, 79, 76, 74, 71]}
CH = [(0, 4, 'Am9'), (4, 7, 'Fmaj9'), (7, 9, 'Cmaj7'), (9, 11, 'G6'), (11, 13, 'Am9'), (13, 15, 'Fmaj9'),
      (15, 17, 'Cmaj7'), (17, 19, 'G6'), (19, 22, 'Am9')]
def chord_at(t):
    for a, b, c in CH:
        if a <= t < b: return c
    return 'Am9'

# ---------------- instruments ----------------
def cutoff(t):  # pad brightness over the piece
    if t < 4: return 700 + 1500 * (t / 4) ** 2
    if t < 19: return 2300
    return 2300 - 900 * min(1, (t - 19) / 3)

def pad(notes, t0, t1, att=.10, rel=.35):
    d = t1 - t0 + rel; t = T(d); out = np.zeros((2, len(t)))
    env = np.minimum(1, t / att) * np.clip((d - t) / rel, 0, 1)
    co = np.array([cutoff(t0 + x) for x in t[::480]]); co = np.interp(t, t[::480], co)
    for m in notes:
        for det, pan in ((-9, -.6), (0, 0), (9, .6)):
            f = mf(m) * 2 ** (det / 1200); ph = rng.uniform(0, 2 * np.pi); s = np.zeros_like(t)
            for h in range(1, 40):
                if f * h > 6000: break
                s += (1 / h) * np.exp(-((f * h) / co) ** 2) * np.sin(2 * np.pi * f * h * t + ph * h)
            a = (pan + 1) * np.pi / 4
            out[0] += s * np.cos(a); out[1] += s * np.sin(a)
    return out * env * 0.05

def pluck(m, d=.9, bright=1.0):
    t = T(d); f = mf(m); s = np.zeros_like(t)
    for h in range(1, 14):
        if f * h > 12000: break
        s += h ** -1.3 * np.exp(-t * (4.5 + 2.6 * h ** 1.35 / bright)) * np.sin(2 * np.pi * f * h * t)
    return s * np.minimum(1, t / .003) * np.clip((d - t) / .05, 0, 1)

def kick():
    t = T(.55); f = 44 + 105 * np.exp(-t * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 6.5) * np.minimum(1, t / .001)
    click = filt(rng.standard_normal(len(t)), 'lowpass', 3500) * np.exp(-t * 500) * .25
    return np.tanh(1.6 * (s + click)) / np.tanh(1.6)

def bass(m, d=.21):
    t = T(d + .04); f = mf(m)
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)
    env = np.minimum(1, t / .006) * (0.75 + .25 * np.exp(-t * 12)) * np.clip((d + .04 - t) / .04, 0, 1)
    return np.tanh(1.4 * s * env) * .8

def hat(open_=False):
    t = T(.18 if open_ else .06); n = filt(rng.standard_normal(len(t)), 'highpass', 7000, 4)
    return n * np.exp(-t * (16 if open_ else 70))

def clap():
    t = T(.35); n = filt(rng.standard_normal(len(t)), 'bandpass', [900, 2600])
    return n * np.exp(-t * 20) * np.minimum(1, t / .002) + .35 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 32)

def bell(m, d=2.4, idx=2.2):
    t = T(d); f = mf(m); I = idx * np.exp(-t * 3.2)
    s = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 1.9)
    return s * np.minimum(1, t / .002)

def click(bright=3000):
    t = T(.03); n = filt(rng.standard_normal(len(t)), 'bandpass', [bright * .6, bright * 1.6])
    return n * np.exp(-t * 700)

def whoosh(d=.45):
    t = T(d); out = []
    for ch in range(2):
        n = rng.standard_normal(len(t))
        y = sweep(n, 'bandpass', lambda x: [max(200, 3800 - 3000 * x / d) * .7, max(300, 3800 - 3000 * x / d) * 1.4])
        out.append(y)
    env = (t / d) ** 2.2 * np.clip((d - t) / .03, 0, 1)
    return np.array(out) * env

def riser(d):
    t = T(d); out = []
    for ch in range(2):
        n = rng.standard_normal(len(t))
        out.append(sweep(n, 'lowpass', lambda x: 250 + 6500 * (x / d) ** 2))
    return np.array(out) * (t / d) ** 2.4 * np.clip((d - t) / .012, 0, 1)

def thump(d=.6):
    t = T(d); f = 38 + 55 * np.exp(-t * 18); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 5) * np.minimum(1, t / .002)

# ---------------- arrangement ----------------
for a, b, c in CH:
    att = .6 if a == 0 else .08
    place('pad', pad(V[c], a, b if b < 22 else 22.6, att=att, rel=.3 if b < 22 else .1), a)

# arpeggio: quarters in the hook, eighths from the reveal, stops for the gate's four plucks
for k in range(int(19 / .25)):
    t = k * .25
    if t < 4 and k % 2: continue
    if 12.25 <= t < 12.75: continue
    c = chord_at(t); pat = ARP[c]; note = pat[k % 8]
    vel = (.8 if k % 2 == 0 else .55) * (.55 if t < 4 else 1)
    place('pluck', pluck(note, bright=.8 if t < 4 else 1.0), t, pan=.25 if k % 4 < 2 else -.25, g=vel)

# gate: four kept claims = A C E A on 16ths
for i, (t, m) in enumerate(zip([12.25, 12.375, 12.5, 12.625], [81, 84, 88, 93])):
    place('pluck', pluck(m, d=1.0, bright=1.6), t, pan=-.3 + .2 * i, g=1.05)

kicks = [4 + i * BEAT for i in range(30)] + [19.0]   # 4.0 .. 18.5, then the outro downbeat
for t in kicks: place('kick', kick(), t)
for t, g in ((0.0, .45), (1.0, .55), (2.0, .45), (3.0, .5), (3.5, .55)):   # soft half-time pulse under the hook
    place('kick', filt(kick(), 'lowpass', 900), t, g=g)
for i in range(30):                                   # offbeat bass 4.25 .. 18.75
    t = 4.25 + i * BEAT; c = chord_at(t)
    place('bass', bass(ROOT[c] - 12 if ROOT[c] > 44 else ROOT[c]), t)
place('bass', bass(33, d=2.6) * np.exp(-T(2.64) * 1.2), 19.0, g=.9)   # outro sub A1

for i in range(int(4 / .25), int(19 / .25)):          # hats
    t = i * .25
    if i % 2: place('hat', hat(open_=(i % 4 == 3)), t, pan=.15, g=1.0)
    elif 11 <= t < 15: place('hat', hat(), t, pan=-.15, g=.45)
for i in range(4, 8): place('hat', hat(), i * .25 * 2 + .25, pan=.1, g=.45)   # light ticks in the hook (2.25..3.75)
for t in np.arange(7.5, 19, 1.0): place('clap', clap(), t)

# ---- sfx (same key, same grid, same room) ----
place('sfx', thump(), 1.0, g=.5)                       # verdict stamp: sub thump + muted Am stab
for m, p in ((57, -.2), (60, 0), (64, .2)): place('sfx', filt(pluck(m, d=.5, bright=.5), 'lowpass', 1800), 1.0, pan=p, g=.55)
place('sfx', click(1800) * .6, 1.0)
for i in range(8):   # eight claims, none kept: muted low plucks on 16ths
    place('sfx', filt(pluck([45, 52][i % 2], d=.25, bright=.4), 'lowpass', 700), 1.25 + i * .0625, pan=-.2 + .05 * i, g=.42)
place('sfx', riser(2.0), 2.0, g=.33)                    # riser into the reveal
for m in (81, 88): place('bell', bell(m), 4.0, g=.55)    # the mark lands
for tc in (7.0, 11.0, 15.0, 19.0): place('sfx', whoosh(), tc - .45, g=.9)
place('bell', bell(88, d=1.2, idx=1.4), 7.75, pan=.2, g=.55)   # saved tick: E6 → A6
place('bell', bell(93, d=1.4, idx=1.4), 8.0, pan=.2, g=.55)
place('sfx', click(2500), 8.5, pan=.3, g=1.2)            # tap on the note
for k in range(9): place('sfx', click(3200), 8.75 + k * .125, pan=.25, g=.6 * (.75 + .25 * rng.random()))
place('sfx', click(1400), 10.125, pan=.25, g=1.4)         # Done
for k in range(3): place('sfx', click(3200), 11.25 + k * .125, pan=-.2, g=.6 * (.75 + .25 * rng.random()))
place('sfx', click(2000), 11.625, pan=-.2, g=1.0)          # return
for t in (11.75, 12.0, 13.125): place('sfx', click(4200), t, pan=-.1, g=.4)
for m in (84, 91): place('bell', bell(m, d=1.8), 15.75, pan=.15, g=.32)   # verdict settles (Cmaj7)
for m in (81, 88): place('bell', bell(m, d=2.8), 19.0, g=.5)               # outro

# ---------------- mix ----------------
# delay on plucks: dotted eighth (0.375 s = 3 sixteenths), ping-pong, darker each repeat
pl = bus['pluck'].copy(); dl = int(.375 * SR)
for k in range(1, 4):
    rep = np.zeros_like(pl); rep[:, k * dl:] = pl[:, :-k * dl]
    rep = filt(rep, 'lowpass', 3200 - 600 * k)
    if k % 2: rep = rep[::-1]
    bus['pluck'] += rep * (.32 ** k)

# sidechain from the kick
tt = np.arange(N) / SR; ka = np.array(kicks); idx = np.searchsorted(ka, tt, side='right') - 1
since = np.where(idx >= 0, tt - ka[np.clip(idx, 0, None)], 9)
duck = 1 - .38 * np.exp(-since / .11)
for b in ('pad', 'bass', 'pluck'): bus[b] *= duck

LEVEL = {'pad': .72, 'pluck': .30, 'bass': .36, 'kick': .40, 'hat': .07, 'clap': .22, 'sfx': .42, 'bell': .16}
# room: synthetic stereo IR, RT60 ~1.7 s, darkened
ir_t = T(2.2); irs = []
for ch in range(2):
    n = rng.standard_normal(len(ir_t)) * 10 ** (-3 * ir_t / 1.7)
    n = filt(n, 'lowpass', 4500); n[:int(.018 * SR)] = 0; irs.append(n / np.sqrt(np.sum(n ** 2)))
send = sum(bus[b] * LEVEL[b] * SEND[b] for b in BUSES)
wet = np.array([sg.fftconvolve(send[c], irs[c])[:N] for c in range(2)])
dry = sum(bus[b] * LEVEL[b] for b in BUSES)
mix = dry + .55 * wet
mix = filt(mix, 'highpass', 32)
fade = np.clip((DUR - tt) / .35, 0, 1); mix *= fade
mix = np.tanh(1.1 * mix) / 1.1

def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for b in BUSES: print(f'{b:6s} rms {db(bus[b] * LEVEL[b]):6.1f} dB')
print('mix rms', round(db(mix), 1), 'peak', round(20 * np.log10(np.abs(mix).max()), 1))
os.makedirs(OUT, exist_ok=True)
sf.write(os.path.join(OUT, 'mix_raw.wav'), mix.T, SR)
for b in BUSES: sf.write(os.path.join(OUT, f'stem_{b}.wav'), (bus[b] * LEVEL[b]).T, SR)
