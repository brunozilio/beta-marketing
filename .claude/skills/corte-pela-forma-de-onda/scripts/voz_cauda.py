"""remonta F<n>/voz.wav com CAUDA em cada emenda: o fim de cada trecho segue +CAUDA s (fade-out) por cima do inicio do proximo
(nunca come o fim da palavra; quadros iguais). uso: python voz_cauda.py 1 2"""
import json, os, sys, subprocess, numpy as np
from fractions import Fraction
HERE = os.path.abspath(os.environ.get("PROJETO", os.getcwd())); FPS = Fraction(24000, 1001); SR = 48000; CAUDA = 0.10; ENTRA = 0.015
if not os.path.exists(os.path.join(HERE, "build_fire.py")): sys.exit(f"voz_cauda.py: falta build_fire.py (SHORTS e J do projeto) em {HERE}. Rode de dentro da pasta do projeto (ou defina PROJETO).")
sys.path.insert(0, HERE)
import build_fire as B
for n in [int(x) for x in sys.argv[1:]]:
    S = B.SHORTS[n]; W = B.J[S["janela"]]; c0 = W["c0"]; outd = os.path.join(HERE, S["nome"])
    E = json.load(open(os.path.join(outd, "edl.json"))); tre = E["trechos"]
    vz = os.path.join(HERE, "voz", f"{S['janela']}_radio.wav")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vz, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    tot = sum(int(round(float(Fraction(nq) / FPS) * SR)) for _, nq in tre) + int(round(float(Fraction(E["cartao"]) / FPS) * SR)) + SR
    out = np.zeros(tot, np.float32); pos = 0
    for i, (a, nq) in enumerate(tre):
        L = int(round(float(Fraction(nq) / FPS) * SR)); i0 = int(round((a - c0) * SR))
        c = int(CAUDA * SR) if i < len(tre) - 1 else int(0.02 * SR)
        seg = x[i0:i0 + L + c].copy(); seg = np.pad(seg, (0, max(0, L + c - len(seg))))
        e = int(ENTRA * SR); seg[:e] *= np.linspace(0, 1, e)
        seg[L:] *= np.linspace(1, 0, len(seg) - L) ** 2                # cauda morre por cima do proximo trecho (que comeca em silencio)
        out[pos:pos + len(seg)] += seg; pos += L
    N = pos + int(round(float(Fraction(E["cartao"]) / FPS) * SR)); out = out[:N]
    wav = os.path.join(outd, "voz.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=out.tobytes(), check=True)
    print("voz", n, wav, round(N / SR, 3), "s")
