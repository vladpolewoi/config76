import numpy as np, scipy.io.wavfile as w
def write(path, data, sr): w.write(path, sr, np.asarray(data, dtype=np.float32))
def read(path):
    sr, d = w.read(path); return d.astype(np.float64), sr
