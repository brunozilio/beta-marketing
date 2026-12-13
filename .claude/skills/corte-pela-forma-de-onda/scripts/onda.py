"""mostra a forma de onda (envelope 10 ms da voz tratada) em texto ao redor de um ponto: '#'>-25 '+'>-35 '-'>-45 '.'>-60 ' ' silencio
uso: python onda.py PN t1 t2 ..."""
import os, sys, json, numpy as np, soundfile as sf
if not os.path.exists("janelas.json"): sys.exit("onda.py: falta janelas.json na pasta atual. Rode de dentro da pasta do projeto.")
J = json.load(open("janelas.json")); k = sys.argv[1]; c0 = J[k]["c0"]
x, sr = sf.read(f"voz/{k}_radio.wav"); x = x.mean(1) if x.ndim > 1 else x
h = int(sr * 0.01); n = len(x) // h; E = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
ch = lambda d: '#' if d > -25 else '+' if d > -35 else '-' if d > -45 else '.' if d > -60 else ' '
for t in map(float, sys.argv[2:]):
    i = int(round((t - c0) * 100)); a = i - 80; b = i + 120
    s = "".join(ch(E[j]) for j in range(max(0, a), min(n, b)))
    s = s[:i - a] + "|" + s[i - a:]
    print(f"{t:8.2f}  {t - 0.8:.2f} [{s}] {t + 1.2:.2f}")
