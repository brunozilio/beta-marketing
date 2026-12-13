"""Folhas de conferencia: cada borda de corte (entrada/saida) num quadro de 1,2 s com
forma de onda, envelope e espectrograma. Verde = trecho que FICA. Linha vermelha = corte."""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
import wav

X = wav.load(); ENV = wav.envelope(X); H = wav.HOP; SR = wav.SR
PAL = wav.palavras()
plano = json.load(open(wav.D + "/cortes.json", encoding="utf8"))
os.makedirs(wav.D + "/qa", exist_ok=True)
filtro = sys.argv[1] if len(sys.argv) > 1 else ""

for nome, p in plano.items():
    if filtro and not nome.startswith(filtro):
        continue
    pecas = p["hook"] + p["conteudo"]
    bordas = []
    for k, (a, b) in enumerate(pecas):
        bordas.append((k, "IN", a, a, b)); bordas.append((k, "OUT", b, a, b))
    for f0 in range(0, len(bordas), 12):
        grupo = bordas[f0:f0 + 12]
        fig, axs = plt.subplots(6, 4, figsize=(22, 17), gridspec_kw={"height_ratios": [1, 0.8] * 3})
        for j, (k, tipo, t, a, b) in enumerate(grupo):
            r, c = (j // 4) * 2, j % 4
            ax1, ax2 = axs[r][c], axs[r + 1][c]
            t0, t1 = t - 0.6, t + 0.6
            i0, i1 = int(t0 * SR), int(t1 * SR)
            tt = np.arange(i0, i1) / SR
            ax1.plot(tt, X[i0:i1], lw=0.3, color="#222")
            ea, eb = int(t0 / H), int(t1 / H)
            ax1b = ax1.twinx(); ax1b.plot(np.arange(ea, eb) * H, ENV[ea:eb], lw=0.8, color="#06c")
            ax1b.set_ylim(-75, 0); ax1b.tick_params(labelsize=6)
            ax1.axvspan(max(a, t0), min(b, t1), color="#2c2", alpha=0.18)
            ax1.axvline(t, color="r", lw=1.4)
            for s, e, w in PAL:
                if e > t0 and s < t1:
                    ax1.text(max(s, t0), 0.85 * max(0.05, np.abs(X[i0:i1]).max()), w, fontsize=7)
            ax1.set_title(f"#{k} {tipo} {t:.3f}", fontsize=9, color="green" if tipo == "IN" else "darkred")
            ax1.tick_params(labelsize=6); ax1.set_xlim(t0, t1)
            f, ts, S = spectrogram(X[i0:i1], SR, nperseg=1024, noverlap=896)
            ax2.pcolormesh(ts + t0, f, 10 * np.log10(S + 1e-12), shading="auto", cmap="magma", vmin=-110, vmax=-40)
            ax2.axvline(t, color="cyan", lw=1.2); ax2.set_ylim(0, 10000); ax2.set_xlim(t0, t1)
            ax2.tick_params(labelsize=6)
        for j in range(len(grupo), 12):
            r, c = (j // 4) * 2, j % 4
            axs[r][c].axis("off"); axs[r + 1][c].axis("off")
        plt.tight_layout()
        out = f"{wav.D}/qa/{nome}_{f0 // 12:02d}.png"
        plt.savefig(out, dpi=62); plt.close()
        print(out)
