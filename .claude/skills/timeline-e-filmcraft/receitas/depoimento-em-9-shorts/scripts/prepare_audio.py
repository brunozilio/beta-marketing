"""Step 1: extract the audio every later step needs (run with cwd = _EDIT).
audio16k/T.wav = master audio 16 kHz mono (transcription + cut engine)
zoom8k/T.wav   = master audio 8 kHz (sync reference)
cam8k/A_<id>.wav, cam8k/B_<id>.wav = each camera's scratch audio 8 kHz (sync + lip-sync check)
Also prints per-camera speech SNR so you can pick the cleanest camera as master when there is no recorder."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
from proj import TAKES, FOOTAGE, EDIT, cid, as_list

for d in ("audio16k", "zoom8k", "cam8k"):
    (EDIT / d).mkdir(exist_ok=True)

def ff(src, dst, sr):
    if (EDIT / dst).exists() and "--force" not in sys.argv:
        return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(FOOTAGE / src), "-map", "0:a:0", "-ac", "1", "-ar", str(sr), str(EDIT / dst)], check=True)

jobs = []
for t, v in TAKES.items():
    jobs += [(v["master"], f"audio16k/{t}.wav", 16000), (v["master"], f"zoom8k/{t}.wav", 8000)]
    jobs += [(a, f"cam8k/A_{cid(a)}.wav", 8000) for a in as_list(v["A"])]
    jobs += [(b, f"cam8k/B_{cid(b)}.wav", 8000) for b in as_list(v["B"])]
with ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda j: ff(*j), jobs))

def snr(p):
    x = wavfile.read(p)[1].astype(np.float32)
    n = len(x) // 80
    db = 10 * np.log10((x[:n * 80].reshape(n, 80) ** 2).mean(1) + 1e-6)
    return np.percentile(db, 95) - np.percentile(db, 10)

for t, v in TAKES.items():
    cams = [f"A_{cid(a)}" for a in as_list(v["A"])] + [f"B_{cid(b)}" for b in as_list(v["B"])]
    print(t, v["who"], " ".join(f"{c}: SNR {snr(EDIT / 'cam8k' / (c + '.wav')):.1f} dB" for c in cams))
print("ok")
