"""Passo 3 — retranscreve SO as janelas dos cortes escolhidos, sem VAD e sem initial_prompt, para ter
tempo por palavra preciso (o VAD da passada inteira desloca bordas). Grava/atualiza palavras_janelas.json,
que e o que o wav.py/cortar.py usam.
Uso: python retranscrever.py en 60-118 180-260 905-1085      (janelas em segundos da live, com folga de ~2 s)
"""
import json, os, subprocess, sys
import numpy as np
from _gpu_whisper import modelo

D = os.environ.get("PROJ", os.getcwd())
lang = sys.argv[1]
W = [tuple(float(x) for x in a.split("-")) for a in sys.argv[2:]]
m = modelo()
p = os.path.join(D, "palavras_janelas.json")
old = json.load(open(p)) if os.path.exists(p) else {}
for a, b in W:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", os.path.join(D, "src", "audio48k.wav"),
                          "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(pcm, np.float32)
    segs, _ = m.transcribe(x, language=lang, word_timestamps=True, vad_filter=False, condition_on_previous_text=False, beam_size=5)
    ws = [[round(w.start + a, 3), round(w.end + a, 3), w.word.strip()] for s in segs for w in s.words]
    old[f"{a:g}-{b:g}"] = ws
    print(f"\n### {a:g}-{b:g}\n" + " ".join(f"{s:.2f}|{t}" for s, e, t in ws))
json.dump(old, open(p, "w"))
