"""Verificador de BORDAS pela forma de onda (regra do usuario 26/10: corte se faz pela WAVEFORM, nunca so por timestamp).
Para cada trecho (a, b) de build_pod.SHORTS, na voz tratada (voz/PN_radio.wav, tempo da camera C):
  1. silencio sustentado: envelope (RMS 10 ms) abaixo do limiar por >= 80 ms nos dois lados da borda (vale de 1 quadro
     dentro de palavra, como a oclusao do 'p' de 'happen', NAO conta);
  2. fala retomando ate 1,2 s DEPOIS do fim (ou ANTES do inicio): mostra a fala e transcreve -> pausa no meio da frase
     ('come into ... view', 'financially ... constrained?') tem que ser decidida, nunca cortada sem querer;
  3. transcreve o trecho sozinho e mostra as palavras das pontas.
uso: python bordas.py 1 2 3 4"""
import sys, os, json, importlib.util, numpy as np, soundfile as sf
import torch
if hasattr(os, 'add_dll_directory'): os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), 'lib'))   # só no Windows
from faster_whisper import WhisperModel
HERE = os.path.abspath(os.environ.get("PROJETO", os.getcwd()))   # pasta do projeto (build_pod.py, janelas.json, voz/)
for _f in ("build_pod.py", "janelas.json"):
    if not os.path.exists(os.path.join(HERE, _f)): sys.exit(f"bordas.py: falta {_f} em {HERE}. Rode de dentro da pasta do projeto (ou defina PROJETO).")
spec = importlib.util.spec_from_file_location("bp", os.path.join(HERE, "build_pod.py")); bp = importlib.util.module_from_spec(spec)
sys.argv_bak = sys.argv; spec.loader.exec_module(bp)
J = json.load(open(os.path.join(HERE, "janelas.json")))
M = WhisperModel("large-v3", device="cuda", compute_type="float16") if torch.cuda.is_available() else WhisperModel("large-v3", device="cpu", compute_type="int8")
LIM = -45.0          # dB na voz tratada (fala ~ -10..-25, pausa ~ -80..-100)
SUST = 0.08          # silencio sustentado exigido em cada lado da borda

def env(x, sr):
    h = int(sr * 0.01); n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)

def txt(x, sr, a, b, c0):
    seg = x[max(0, int((a - c0) * sr)):max(0, int((b - c0) * sr))].astype(np.float32)
    if len(seg) < sr * 0.15: return ""
    import scipy.signal as ss
    seg16 = ss.resample_poly(seg, 1, 3)
    s, _ = M.transcribe(seg16, language="en", word_timestamps=False, beam_size=5, vad_filter=False)
    return " ".join(z.text.strip() for z in s)

for n in [int(a) for a in sys.argv[1:]]:
    S = bp.SHORTS[n]; k = S["janela"]; c0 = J[k]["c0"]
    x, sr = sf.read(os.path.join(HERE, "voz", f"{k}_radio.wav")); x = x.mean(1) if x.ndim > 1 else x
    E = env(x, sr); T = lambda t: int(round((t - c0) * 100))
    print(f"===== #{n}")
    for i, (a, b) in enumerate(S["audio"]):
        prob = []
        if E[max(0, T(a) - int(SUST * 100)):T(a)].max() > LIM: prob.append(f"INICIO {a}: sem {SUST*1000:.0f} ms de silencio antes")
        if E[T(b):T(b) + int(SUST * 100)].max() > LIM: prob.append(f"FIM {b}: sem {SUST*1000:.0f} ms de silencio depois (corte DENTRO de som)")
        if E[T(b) - int(SUST * 100):T(b)].max() > LIM and E[T(b):T(b) + 3].max() > LIM: prob.append(f"FIM {b}: cai no meio de palavra")
        dep = E[T(b) + int(SUST * 100):T(b) + 120]; ant = E[max(0, T(a) - 120):T(a) - int(SUST * 100)]
        if len(dep) and dep.max() > LIM:
            t1 = b + (np.argmax(dep > LIM) + int(SUST * 100)) / 100
            prob.append(f"FALA RETOMA {t1:.2f} ({t1 - b:.2f} s depois do fim): '{txt(x, sr, b, b + 1.6, c0)}'")
        if len(ant) and ant.max() > LIM:
            prob.append(f"FALA ANTES do inicio (ate 1,2 s): '{txt(x, sr, a - 1.6, a, c0)}'")
        dentro = txt(x, sr, a, b, c0).split()
        print(f"  trecho {i} {a:.2f}-{b:.2f}: '{' '.join(dentro[:4])} ... {' '.join(dentro[-4:])}'")
        for p in prob: print("     !!", p)
