"""Passo 1 — prepara a live e transcreve tudo com tempo por palavra.
Uso (na pasta do projeto, com src/live.mp4 ja copiado/baixado):
    python transcrever_live.py en "Nome Proprio, 401k, Roth, IUL"
Gera:
    src/audio48k.wav            audio mono 48 kHz (base do waveform)
    live.transcricao.json       segmentos + palavras
    palavras.json               [[ini, fim, palavra], ...] da live inteira
    transcricao_segmentos.txt   [ini-fim] frase   <- E ISTO que se le para escolher os cortes
    pausas.txt                  silencios >= 1 s entre palavras (candidatos a room tone da pausa)
"""
import json, os, subprocess, sys
from _gpu_whisper import modelo

D = os.environ.get("PROJ", os.getcwd())
lang = sys.argv[1] if len(sys.argv) > 1 else "en"
prompt = sys.argv[2] if len(sys.argv) > 2 else None
src = os.path.join(D, "src", "live.mp4")
wav = os.path.join(D, "src", "audio48k.wav")
if not os.path.exists(wav):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", wav], check=True)
m = modelo()
segs, _ = m.transcribe(wav, language=lang, word_timestamps=True, vad_filter=True,
                       condition_on_previous_text=False, initial_prompt=prompt, beam_size=5)
out, pal = [], []
for s in segs:
    ws = [{"p": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2)} for w in s.words]
    out.append({"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(), "palavras": ws})
    pal += [[w["ini"], w["fim"], w["p"]] for w in ws]
json.dump(out, open(os.path.join(D, "live.transcricao.json"), "w", encoding="utf8"), ensure_ascii=False)
json.dump(pal, open(os.path.join(D, "palavras.json"), "w", encoding="utf8"), ensure_ascii=False)
open(os.path.join(D, "transcricao_segmentos.txt"), "w", encoding="utf8").write(
    "\n".join(f"[{s['ini']:8.2f}-{s['fim']:8.2f}] {s['texto']}" for s in out))
lin = [f"{a[1]:.2f}->{b[0]:.2f} ({b[0] - a[1]:.2f}s) apos '{a[2]}'" for a, b in zip(pal, pal[1:]) if b[0] - a[1] >= 1.0]
open(os.path.join(D, "pausas.txt"), "w", encoding="utf8").write("\n".join(lin))
print(f"{len(out)} segmentos, {len(pal)} palavras, {len(lin)} pausas >= 1 s")
