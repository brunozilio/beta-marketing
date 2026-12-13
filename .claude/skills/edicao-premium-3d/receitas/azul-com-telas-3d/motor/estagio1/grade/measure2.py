"""Exposure needed per setup to land the face on a target, and neutral references (R/G, B/G) after the CST."""
import glob, os, json, numpy as np
from common import *

SETUPS = {
    "couch_beige": ["9046", "9047", "9048", "9049", "9050", "9051", "9052", "9053"],
    "couch_pink": ["9054"],
    "counter_pink": ["9055", "9056", "9057", "9058", "9059", "9060", "9061", "9062", "9063"],
}
# neutral boxes (x0, y0, x1, y1) on the 1080x1920 frame
NEUTRAL = {
    "couch_beige": {"mic": (640, 800, 740, 960), "mount": (620, 1010, 760, 1100), "couch_L": (0, 1050, 90, 1400), "fur_R": (930, 1000, 1080, 1300)},
    "couch_pink": {"mic": (640, 800, 740, 960), "couch_L": (0, 1050, 90, 1400)},
    "counter_pink": {"post_L": (0, 1000, 50, 1500), "sill_L": (0, 1550, 90, 1680), "pin": (790, 1050, 825, 1085)},
}
TARGET = 0.62
out = {}
for setup, clips in SETUPS.items():
    fr = [p for c in clips for p in sorted(glob.glob(f"src/FX3_{c}_*.png"))]
    Ps = [load(p) for p in fr]
    masks = [face_mask(cst(P)) for P in Ps]
    rows = []
    for st in np.arange(-1.2, 0.21, 0.1):
        ys = [np.median(luma(cst(expose(P[m], st)))) for P, m in zip(Ps, masks) if m.sum() > 50]
        rows.append((round(st, 2), float(np.median(ys))))
    best = min(rows, key=lambda r: abs(r[1] - TARGET))
    print(f"\n== {setup}: face luma by stops: " + "  ".join(f"{s:+.1f}:{y:.3f}" for s, y in rows))
    print(f"   -> {best[0]:+.1f} stop gives face {best[1]:.3f}")
    # neutrals after CST (first frame of a representative clip)
    for name, (x0, y0, x1, y1) in NEUTRAL[setup].items():
        vals = []
        for P in Ps:
            D = cst(P)[y0:y1, x0:x1].reshape(-1, 3)
            vals.append(np.median(D, 0))
        v = np.median(np.array(vals), 0)
        print(f"   neutral {name:8s}: RGB={v.round(3)}  R/G={v[0]/v[1]:.3f}  B/G={v[2]/v[1]:.3f}")
    # face colour at the solved exposure
    st = best[0]
    ss = [stats(cst(expose(P, st)), m) for P, m in zip(Ps, masks) if m.sum() > 50]
    print(f"   face at {st:+.1f}: R/G={np.median([s['rg'] for s in ss]):.3f} B/G={np.median([s['bg'] for s in ss]):.3f} hue={np.median([s['hue'] for s in ss]):.1f}")
    out[setup] = dict(stops=st, rows=rows)
json.dump(out, open("exposure.json", "w"), indent=1)
