"""Ferramentas de waveform para cravar cortes.
  plot  <nome> <ini> <fim>     -> PNG com forma de onda + envelope dB + palavras (large-v3)
  silencios <min_s>            -> trechos sem fala >= min_s no arquivo inteiro
"""
import json, sys, wave
import numpy as np

import os
D = os.environ.get("PROJ", os.getcwd()).replace("\\", "/")
SR = 48000
HOP = 0.0025

def load():
    with wave.open(D + "/src/audio48k.wav") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x

def envelope(x, win=0.015):
    h, n = int(HOP * SR), int(win * SR)
    pad = np.pad(x, (n // 2, n // 2))
    sq = np.concatenate([[0], np.cumsum(pad.astype(np.float64) ** 2)])
    idx = np.arange(0, len(x), h)
    e = (sq[idx + n] - sq[idx]) / n
    return 10 * np.log10(e + 1e-12)

def palavras():
    j = json.load(open(D + "/palavras_janelas.json"))
    ws = sorted([w for v in j.values() for w in v])
    out = []   # janelas sobrepostas repetem palavras: fica a 1a ocorrencia
    for w in ws:
        n = w[2].lower().strip(",.?!-")
        if any(abs(w[0] - o[0]) < 0.25 and n == o[2].lower().strip(",.?!-") for o in out[-4:]):
            continue
        out.append(w)
    return out

def limiar(env, t, raio=8.0):
    a, b = int(max(0, t - raio) / HOP), int((t + raio) / HOP)
    seg = env[a:b]
    piso, fala = np.percentile(seg, 8), np.percentile(seg, 92)
    return piso, fala, piso + 0.30 * (fala - piso)

def plot(nome, ini, fim, marcas=()):
    import matplotlib
    matplotlib.use
    import matplotlib.pyplot as plt
    x = load(); env = envelope(x)
    a, b = int(ini * SR), int(fim * SR)
    t = np.arange(a, b) / SR
    ea, eb = int(ini / HOP), int(fim / HOP)
    te = np.arange(ea, eb) * HOP
    piso, fala, thr = limiar(env, (ini + fim) / 2)
    fig, ax = plt.subplots(3, 1, figsize=(18, 8), sharex=True)
    ax[0].plot(t, x[a:b], lw=0.4, color="#333")
    ax[1].plot(te, env[ea:eb], lw=0.8, color="#06c")
    ax[1].axhline(thr, color="r", lw=0.8, ls="--")
    ax[1].axhline(piso, color="#999", lw=0.6, ls=":")
    for s, e, p in palavras():
        if e >= ini and s <= fim:
            ax[0].axvspan(s, e, color="#fc6", alpha=0.25)
            ax[0].text(s, 0.9 * ax[0].get_ylim()[1], p, fontsize=8, rotation=0)
    for m in marcas:
        for k in ax:
            k.axvline(m, color="g", lw=1.2)
    ax[1].set_xticks(np.arange(np.ceil(ini * 10) / 10, fim, 0.1), minor=True)
    ax[1].grid(True, which="both", alpha=0.3)
    ax[1].set_ylim(piso - 8, fala + 8)
    from scipy.signal import spectrogram
    f, ts, S = spectrogram(x[a:b], SR, nperseg=1024, noverlap=896)
    ax[2].pcolormesh(ts + ini, f, 10 * np.log10(S + 1e-12), shading="auto", cmap="magma", vmin=-110, vmax=-40)
    ax[2].set_ylim(0, 12000)
    ax[2].grid(True, which="both", alpha=0.25)
    plt.tight_layout()
    out = f"{D}/wave/{nome}.png"
    import os; os.makedirs(D + "/wave", exist_ok=True)
    plt.savefig(out, dpi=80)
    print(out, f"piso={piso:.1f} fala={fala:.1f} limiar={thr:.1f}")

def silencios(min_s):
    x = load(); env = envelope(x)
    res, ini = [], None
    for i, v in enumerate(env):
        t = i * HOP
        thr = limiar_cache(env, t)
        if v < thr:
            ini = t if ini is None else ini
        else:
            if ini is not None and t - ini >= min_s:
                res.append((ini, t))
            ini = None
    for a, b in res:
        print(f"{a:8.2f} -> {b:8.2f}  ({b - a:.2f}s)")

_cache = {}
def limiar_cache(env, t):
    k = int(t // 4)
    if k not in _cache:
        _cache[k] = limiar(env, k * 4 + 2)[2]
    return _cache[k]

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plot":
        plot(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), [float(m) for m in sys.argv[5:]])
    elif c == "silencios":
        silencios(float(sys.argv[2]))
