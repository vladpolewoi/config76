# No-VAD Whisper for reels whose speech the VAD dropped (Reference76 run 11: №92, №94). Usage, in the FOREGROUND:
#   uv run -q --python 3.12 --with faster-whisper python -I novad.py es:<file.mp4> en:<file.mp4>
# Writes <file>.novad.txt beside each input. Language is forced; no VAD, so music-only reels may hallucinate.
import os, sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=16)
for arg in sys.argv[1:]:
    lang, p = arg.split(":", 1)
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",p,"-vn","-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    segs, info = m.transcribe(a, beam_size=5, vad_filter=False, language=lang)
    lines = [f"{s.start:5.1f}s {s.text.strip()}" for s in segs]
    out = os.path.splitext(p)[0] + ".novad.txt"
    open(out, "w").write(f"[{lang} forced, no VAD]\n" + "\n".join(lines) + "\n")
    print(f"{os.path.basename(os.path.dirname(os.path.dirname(p)))}: {len(lines)} segments -> {out}", flush=True)
