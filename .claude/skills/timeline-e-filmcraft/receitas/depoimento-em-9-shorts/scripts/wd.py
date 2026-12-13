# usage: python wd.py T02 1095 1160  -> words with [start-end] and speaker marks
import sys, json
t, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
d = json.load(open(f"transcripts/{t}.json", encoding="utf-8"))
ws = [w for w in d["words"] if w["type"] in ("word", "audio_event") and a <= w["start"] <= b]
out, sp = [], None
for w in ws:
    if w.get("speaker_id") != sp:
        sp = w.get("speaker_id"); out.append(f"\n  <{sp.replace('speaker_','S')}>")
    out.append(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}]")
print(t, " ".join(out))
