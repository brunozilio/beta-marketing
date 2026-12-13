"""Conferencia de audio de um mp4 (base ou final): retranscreve janelas curtas SEM initial_prompt.
Uso: python conferir_emendas.py arquivo.mp4 en 0:8.5 34.5:3 67.5:8.6      (inicio:duracao)
Sem janelas: confere os primeiros 6 s e os ultimos 6 s.
Leia o texto procurando: sobra de palavra no inicio, palavra comida no fim, tropeco repetido, bordao inteiro.
"""
import subprocess, sys
import numpy as np
from _gpu_whisper import modelo

f, lang = sys.argv[1], sys.argv[2]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
J = [tuple(float(v) for v in a.split(":")) for a in sys.argv[3:]] or [(0, 6), (max(0, dur - 6), 6)]
m = modelo()
for a, d in J:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(d), "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32), language=lang, condition_on_previous_text=False, word_timestamps=True)
    print(f"[{a:.2f}+{d:.2f}]", " ".join(f"{w.start + a:.2f}|{w.word.strip()}" for s in segs for w in s.words))
