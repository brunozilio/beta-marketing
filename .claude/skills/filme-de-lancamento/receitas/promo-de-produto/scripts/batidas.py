# Mapa de uma trilha: python batidas.py <trilha.wav> --bpm 88 [--ini 0 --fim 0]
# Mostra o nível por compasso, os ataques e as entradas fortes. Corte música sempre em número inteiro de batidas.
import argparse
import subprocess

import numpy as np

SR = 22050
a = argparse.ArgumentParser()
a.add_argument("arquivo")
a.add_argument("--bpm", type=float, required=True)
a.add_argument("--ini", type=float, default=0)
a.add_argument("--fim", type=float, default=0)
o = a.parse_args()
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", o.arquivo, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, dtype=np.float32)
b = 60 / o.bpm
c = 4 * b
print(f"duração {len(x) / SR:.2f} s, batida {b:.4f} s, compasso {c:.4f} s")
print("compasso | início | RMS dB")
for i in range(int(len(x) / SR / c)):
    s = x[int(i * c * SR):int((i + 1) * c * SR)]
    print(f"{i:3d} {i * c:7.2f} {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f}")
ini, fim = o.ini, o.fim or len(x) / SR
h = int(.01 * SR)
y = x[int(ini * SR):int(fim * SR)]
e = np.array([np.sqrt((y[i:i + h] ** 2).mean()) for i in range(0, len(y) - h, h)])
fx = np.maximum(0, np.diff(np.log(e + 1e-4)))
t = ini + np.arange(len(fx)) * h / SR
lim = np.percentile(fx, 97)
at = [i for i in range(4, len(fx) - 4) if fx[i] == fx[i - 4:i + 5].max() and fx[i] > lim]
print("ataques:", " ".join(f"{t[i]:.3f}" for i in at))
fortes = []
for i in at:
    d = 20 * np.log10((e[i + 1:i + 12].mean() + 1e-6) / (e[max(0, i - 8):i].mean() + 1e-6))
    if d > 8:
        fortes.append((round(float(t[i]), 3), round(float(d), 1)))
print("entradas fortes (tempo, dB):", fortes)
