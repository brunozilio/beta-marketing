"""transcripts/*.json -> transcript_all.txt: one line per phrase (break at pause >= 0.45 s or speaker change)."""
import json
from pathlib import Path

out = []
for p in sorted(Path("transcripts").glob("FX3_*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    ws = [w for w in d["words"] if w["type"] != "spacing"]
    out.append(f"\n===== {p.stem}  lang={d.get('language_code')}  ({len(ws)} tokens)")
    line, t0, spk, last_end = [], None, None, None
    def flush():
        if line:
            out.append(f"[{t0:7.2f}] {spk[-1] if spk else '?'}: " + " ".join(line))
    for w in ws:
        txt = w["text"] if w["type"] == "word" else f"<{w['text']}>"
        s = w.get("speaker_id")
        gap = (w["start"] - last_end) if last_end is not None else 0
        if line and (gap >= 0.45 or s != spk):
            flush(); line = []
        if not line:
            t0, spk = w["start"], s
        line.append((f"‹{gap:.1f}› " if 0.25 <= gap < 0.45 and line else "") + txt)
        last_end = w["end"]
    flush()
Path("transcript_all.txt").write_text("\n".join(out), encoding="utf-8")
print(len(out), "lines")
