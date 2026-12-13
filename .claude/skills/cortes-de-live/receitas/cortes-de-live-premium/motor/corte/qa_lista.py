import json, sys, os, numpy as np, matplotlib
matplotlib.use
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
import wav
X = wav.load(); ENV = wav.envelope(X); H = wav.HOP; SR = wav.SR; PAL = wav.palavras()
plano = json.load(open(wav.D + "/cortes.json", encoding="utf8"))
alvo = []
for linha in open(sys.argv[1], encoding="utf8"):
    if linha.startswith("=="): nome = linha.split()[1]; continue
    if "RISCO" in linha:
        k, tipo, t = linha.split()[:3]; k = int(k[1:]); t = float(t)
        a, b = (plano["hook"] + plano["conteudo"])[k]
        alvo.append((nome[:2], k, tipo, t, a, b))
os.makedirs(wav.D + "/qa", exist_ok=True)
for f0 in range(0, len(alvo), 12):
    g = alvo[f0:f0 + 12]
    fig, axs = plt.subplots(6, 4, figsize=(22, 17), gridspec_kw={"height_ratios": [1, 0.8] * 3})
    for j, (n, k, tipo, t, a, b) in enumerate(g):
        r, c = (j // 4) * 2, j % 4; ax1, ax2 = axs[r][c], axs[r + 1][c]
        t0, t1 = t - 0.6, t + 0.6; i0, i1 = int(t0 * SR), int(t1 * SR)
        ax1.plot(np.arange(i0, i1) / SR, X[i0:i1], lw=0.3, color="#222")
        ea, eb = int(t0 / H), int(t1 / H)
        bx = ax1.twinx(); bx.plot(np.arange(ea, eb) * H, ENV[ea:eb], lw=0.8, color="#06c"); bx.set_ylim(-75, 0)
        ax1.axvspan(max(a, t0), min(b, t1), color="#2c2", alpha=0.18); ax1.axvline(t, color="r", lw=1.4)
        for s, e, w in PAL:
            if e > t0 and s < t1: ax1.text(max(s, t0), 0.85 * max(0.05, np.abs(X[i0:i1]).max()), w, fontsize=7)
        ax1.set_title(f"{n} #{k} {tipo} {t:.3f}", fontsize=9, color="green" if tipo == "IN" else "darkred"); ax1.set_xlim(t0, t1)
        f, ts, S = spectrogram(X[i0:i1], SR, nperseg=1024, noverlap=896)
        ax2.pcolormesh(ts + t0, f, 10 * np.log10(S + 1e-12), shading="auto", cmap="magma", vmin=-110, vmax=-40)
        ax2.axvline(t, color="cyan", lw=1.2); ax2.set_ylim(0, 10000); ax2.set_xlim(t0, t1)
        for k2 in (ax1, ax2, bx): k2.tick_params(labelsize=6)
    for j in range(len(g), 12):
        r, c = (j // 4) * 2, j % 4; axs[r][c].axis("off"); axs[r + 1][c].axis("off")
    plt.tight_layout(); out = f"{wav.D}/qa/risco_{f0 // 12:02d}.png"; plt.savefig(out, dpi=62); plt.close(); print(out)
