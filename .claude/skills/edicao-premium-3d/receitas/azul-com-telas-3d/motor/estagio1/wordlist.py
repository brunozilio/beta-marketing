"""Word list with indices per clip: wordlists/<clip>.txt  (idx start end speaker text)."""
import json
from pathlib import Path
Path("wordlists").mkdir(exist_ok=True)
for p in sorted(Path("transcripts").glob("FX3_*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    ws = [w for w in d["words"] if w["type"] != "spacing"]
    lines = [f"{i:4d} {w['start']:8.3f} {w['end']:8.3f} {w.get('speaker_id', '?')[-1]} {w['text'] if w['type'] == 'word' else '<' + w['text'] + '>'}"
             for i, w in enumerate(ws)]
    (Path("wordlists") / (p.stem + ".txt")).write_text("\n".join(lines), encoding="utf-8")
print("ok")
