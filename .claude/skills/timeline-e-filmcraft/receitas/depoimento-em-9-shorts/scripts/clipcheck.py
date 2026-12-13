"""Clip check for every real cut (not a seamless angle switch).
OUT: speech energy between the cut and the next word's onset (Scribe start - 0.2 s) means the cut sits in a stop
     closure INSIDE the last word ('crítica' in AG3: silence 191.88-191.95, final 'ca' 191.96-192.07).
     Also the cut frame itself must be quiet.
IN:  the 80 ms before the cut must be quiet, else the first word's onset is clipped."""
import json, os, numpy as np, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_cuts import rms
from wordtools import words
F = 24000 / 1001
c = json.load(open("cuts.json", encoding="utf-8"))
bad = 0
for n, s in c.items():
    segs = s["segs"]
    for k, g in enumerate(segs):
        r = rms(g["take"]); a, b = g["zf0"] / F, g["zf1"] / F
        sp = np.percentile(r[int(a * 100):int(b * 100)], 80)
        nxt = segs[k + 1] if k + 1 < len(segs) else None
        prv = segs[k - 1] if k else None
        ws = words(g["take"])
        if not (nxt and nxt["take"] == g["take"] and nxt["zf0"] == g["zf1"]):
            nw = next((w for w in ws if w["start"] > b - 0.02), None)
            lim = min(b + 0.30, (nw["start"] - 0.20) if nw else b + 0.30)
            at = r[int(b * 100) - 1:int(b * 100) + 2].max() / sp
            gap = r[int(b * 100):int(lim * 100)].max() / sp if lim > b + 0.02 else 0
            if at > 0.15 or gap > 0.30:
                bad += 1
                print(f"{n[:4]} OUT@{(g['rec'] + g['zf1'] - g['zf0']) / F:6.2f}s src {b:.3f} at={at:.2f} before-next={gap:.2f} next={nw['text'] if nw else None}@{nw['start'] if nw else 0:.2f} | …{g['text'][-40:]}")
        if not (prv and prv["take"] == g["take"] and prv["zf1"] == g["zf0"]):
            # energy in the 40 ms before the cut that is NOT the previous word's tail = the first word's onset is clipped
            pw = max((w for w in ws if w["end"] <= a + 0.02), key=lambda w: w["end"], default=None)
            pre = r[int((a - 0.04) * 100):int(a * 100) + 1].max() / sp
            if pre > 0.30 and (pw is None or pw["end"] < a - 0.12):
                bad += 1
                print(f"{n[:4]} IN @{g['rec'] / F:6.2f}s src {a:.3f} pre={pre:.2f} | {g['text'][:40]}…")
print("CLIP-SUSPECTS", bad)
