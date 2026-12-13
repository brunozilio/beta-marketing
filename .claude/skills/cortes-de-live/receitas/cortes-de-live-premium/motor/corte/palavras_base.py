"""Passo 6 — tempo por palavra de cada BASE (tempo do short, nao da live), para o roteiro do motor.
Uso: python palavras_base.py en "Uncle Sam, 401k, IRA, Roth, IUL"  [prefixo]
Gera ed/<nome>.words.json e ed/<nome>.words.txt (ini fim palavra).
O initial_prompt ajuda a grafia de termos; NAO use initial_prompt na conferencia de emendas (alucina).
"""
import json, os, sys
from _gpu_whisper import modelo

D = os.environ.get("PROJ", os.getcwd())
lang, prompt = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
filtro = sys.argv[3] if len(sys.argv) > 3 else ""
m = modelo()
os.makedirs(os.path.join(D, "ed"), exist_ok=True)
for f in sorted(os.listdir(os.path.join(D, "cortes"))):
    if not f.endswith("_BASE.mp4") or not f.startswith(filtro):
        continue
    n = f[:-len("_BASE.mp4")]
    segs, _ = m.transcribe(os.path.join(D, "cortes", f), language=lang, word_timestamps=True,
                           condition_on_previous_text=False, initial_prompt=prompt)
    ws = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
    json.dump(ws, open(os.path.join(D, "ed", f"{n}.words.json"), "w"))
    open(os.path.join(D, "ed", f"{n}.words.txt"), "w", encoding="utf8").write("\n".join(f"{a:.2f} {b:.2f} {t}" for a, b, t in ws))
    print(n, len(ws), "palavras")
