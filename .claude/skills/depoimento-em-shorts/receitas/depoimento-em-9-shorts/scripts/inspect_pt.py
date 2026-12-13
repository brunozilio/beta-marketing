"""print words + silence regions around a time: python inspect_pt.py T04 907.4 [win]"""
import sys, numpy as np
from wordtools import words
from build_cuts import rms
from energy_cut import regions
t, c = sys.argv[1], float(sys.argv[2]); w = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
ws = words(t); r = rms(t)
sp = np.percentile(r[int((c - 8) * 100):int((c + 8) * 100)], 80)
print(" ".join(f"[{x['start']:.2f}-{x['end']:.2f} {x['speaker_id'][-1]}]{x['text']}" for x in ws if c - w <= x["start"] <= c + w))
print("sil@0.06:", [(round(a, 2), round(b, 2)) for a, b in regions(r, int((c - w) * 100), int((c + w) * 100), 0.06 * sp)])
seg = r[int((c - w) * 100):int((c + w) * 100)] / sp
print("min-energy 10ms frames:", sorted([(round(c - w + k / 100, 2), round(float(v), 3)) for k, v in enumerate(seg)], key=lambda x: x[1])[:8])
