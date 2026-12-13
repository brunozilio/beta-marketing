# usage: python spec.py T02 1099.4 1101.8 out.png  -> spectrogram with 50ms grid + Scribe words
import sys, json, numpy as np
import matplotlib; matplotlib.use; import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import spectrogram
t, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
sr, x = wavfile.read(f"audio16k/{t}.wav"); x = x.astype(np.float32)
seg = x[int(a*sr):int(b*sr)]
f, tt, S = spectrogram(seg, sr, nperseg=256, noverlap=224)
fig, ax = plt.subplots(2, 1, figsize=(16, 6), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
ax[0].pcolormesh(tt + a, f, 10*np.log10(S + 1e-6), shading="auto", cmap="magma", vmin=np.percentile(10*np.log10(S+1e-6), 30))
ax[0].set_ylim(0, 6000)
hop = sr // 200
n = len(seg) // hop
e = 20*np.log10(np.sqrt((seg[:n*hop].reshape(n, hop)**2).mean(1)) + 1)
ax[1].plot(a + np.arange(n)/200, e); ax[1].set_ylim(max(e.min(), 0), e.max()+3)
d = json.load(open(f"transcripts/{t}.json", encoding="utf-8"))
for w in d["words"]:
    if w["type"] == "word" and a <= w["start"] <= b:
        ax[0].axvline(w["start"], color="cyan", lw=0.8); ax[0].text(w["start"], 5600, w["text"], color="cyan", fontsize=9, rotation=30)
for k in np.arange(np.ceil(a*20)/20, b, 0.05):
    for axx in ax: axx.axvline(k, color="white" if axx is ax[0] else "gray", lw=0.3, alpha=0.4)
ax[1].set_xticks(np.arange(np.ceil(a*10)/10, b, 0.1)); ax[1].tick_params(axis="x", labelrotation=90, labelsize=7)
plt.tight_layout(); plt.savefig(out, dpi=90)
