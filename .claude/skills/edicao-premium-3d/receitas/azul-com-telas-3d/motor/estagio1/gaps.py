"""distribution of real (energy) pauses between consecutive kept words, by punctuation"""
import numpy as np, cut
from spec import SHORTS
G = {"sentence": [], "comma": [], "none": []}
for sh in SHORTS:
    C = cut.Clip(sh["clip"])
    for i, j in sh["pieces"]:
        idx = [k for k in range(i, j + 1) if C.ws[k]["type"] == "word"]
        for a, b in zip(idx, idx[1:]):
            off, _ = C.offset(a, []); on, _ = C.onset(b, [])
            G[cut.kind(C.ws[a]["text"])].append(on - off)
for k, v in G.items():
    v = np.array(v); print(f"{k:9s} n={len(v):4d}  " + "  ".join(f"p{p}={np.percentile(v, p):.2f}" for p in (10, 25, 50, 75, 90, 97)) + f"  >0.30: {np.mean(v>0.30):.0%}  >0.45: {np.mean(v>0.45):.0%}")
