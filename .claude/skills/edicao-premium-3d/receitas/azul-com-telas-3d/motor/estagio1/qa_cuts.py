"""Energy check at every cut edge (source coordinates) + spectrograms of the tight ones.
KEPT edge = last 20 ms before an OUT / first 20 ms after an IN (must not be mid-word).
REMOVED side = 60 ms after an OUT / before an IN in the source (speech there = something was clipped or a word sits right at the edge)."""
import json, os, numpy as np, matplotlib
matplotlib.use
import matplotlib.pyplot as plt
import audio_tools as A

FPS, SR = A.FPS, A.SR
edl = json.load(open("edl.json", encoding="utf-8"))
os.makedirs("qa", exist_ok=True)
rows, tight = [], []

def lvl(clip, t0, t1):
    e = A.env(clip); fl, sp = A.levels(clip)
    a, b = max(A.t2k(t0), 0), max(A.t2k(t1), A.t2k(t0) + 1)
    return float(e[a:b].max() - sp)

for r in edl:
    c = r["clip"]
    for k, iv in enumerate(r["intervals"]):
        for side, f in (("IN", iv["f0"]), ("OUT", iv["f1"])):
            t = f / FPS
            if side == "IN":
                kept, rem = lvl(c, t, t + 0.02), lvl(c, t - 0.06, t)
                word = iv["text"].split()[0]
            else:
                kept, rem = lvl(c, t - 0.02, t), lvl(c, t, t + 0.06)
                word = iv["text"].split()[-1]
            bad = kept > -24 or rem > -24
            rows.append((r["n"], side, t, word, kept, rem, bad))
            if bad or kept > -30 or rem > -30:
                tight.append((r["n"], r["name"], c, side, t, word, kept, rem))

nb = sum(1 for x in rows if x[6])
print(f"{len(rows)} cut edges checked, {nb} with speech-level energy within 20 ms (kept) / 60 ms (removed side):")
for n, side, t, word, kept, rem, bad in rows:
    if bad: print(f"  #{n:02d} {side:3s} {t:8.3f}s '{word}': kept edge {kept:+.0f} dB, removed side {rem:+.0f} dB (re speech level)")

def spec_png(n, name, clip, side, t, word, kept, rem):
    x = A.audio(clip); a, b = int((t - 0.5) * SR), int((t + 0.5) * SR)
    seg = x[max(a, 0):b]
    fig, ax = plt.subplots(2, 1, figsize=(9, 4.2), sharex=True, gridspec_kw=dict(height_ratios=[1, 2]))
    tt = np.arange(len(seg)) / SR + (t - 0.5)
    ax[0].plot(tt, seg, lw=0.4, color="k"); ax[0].axvline(t, color="r")
    ax[1].specgram(seg + 1e-7, NFFT=1024, Fs=SR, noverlap=896, cmap="magma", vmin=-140, xextent=(t - 0.5, t + 0.5))
    ax[1].set_ylim(0, 9000); ax[1].axvline(t, color="c", lw=1.5)
    for w in A.words(clip):
        if w["end"] > t - 0.5 and w["start"] < t + 0.5:
            ax[1].text(max(w["start"], t - 0.5), 8300, w["text"], color="w", fontsize=8)
            ax[1].axvspan(w["start"], w["end"], ymin=0.9, ymax=0.93, color="w", alpha=0.6)
    keep = "kept ->" if side == "IN" else "<- kept"
    ax[0].set_title(f"#{n:02d} {side} {t:.3f}s '{word}' ({keep}) kept {kept:+.0f} dB / removed {rem:+.0f} dB", fontsize=9)
    fig.tight_layout(); fig.savefig(f"qa/spec_{n:02d}_{side}_{t:.2f}.png", dpi=80); plt.close(fig)

for x in tight: spec_png(*x)
print(f"{len(tight)} spectrograms in qa/")
