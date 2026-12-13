"""for every Cam-A shot in each render: lag between rendered audio and Cam A's own scratch audio at the same frames (ms)"""
import json, subprocess, numpy as np, glob, os
from scipy.io import wavfile
from scipy.signal import fftconvolve
FPS = 24000 / 1001; SR = 8000
cuts = json.load(open("cuts.json", encoding="utf-8"))
cam = {}
def camwav(c, f):
    k = f"{c}_{f}"
    if k not in cam:
        x = wavfile.read(f"cam8k/{k}.wav")[1].astype(np.float32); cam[k] = x
    return cam[k]
worst = {}
for i, (n, s) in enumerate(cuts.items(), 1):
    mp4 = glob.glob(f"../EXPORTS 16x9/{i:02d}_{n}*.mp4")[0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", str(SR), "rtmp.wav"], check=True)
    r = wavfile.read("rtmp.wav")[1].astype(np.float32)
    lags = []
    for g in s["segs"]:
        d = (g["zf1"] - g["zf0"]) / FPS
        if d < 2.5: continue
        a = int(g["rec"] / FPS * SR); seg = r[a:a + int((d - 0.2) * SR)]
        x = camwav(g["cam"], g["cam_file"]); b = int(g["cf0"] / FPS * SR) - SR // 4
        ref = x[max(b, 0):b + len(seg) + SR // 2]
        c = fftconvolve(ref, seg[::-1], mode="valid"); k = np.argmax(np.abs(c))
        lags.append(round((k - SR // 4) / SR * 1000))
    worst[n] = (max(map(abs, lags)), lags)
    print(f"{n:36s} max|lag|={max(map(abs, lags))}ms  {lags}", flush=True)
