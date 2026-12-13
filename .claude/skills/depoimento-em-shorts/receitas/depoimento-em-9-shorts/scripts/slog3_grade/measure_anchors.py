import numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from looks import load16, to_lin709, Y709
HERE = os.path.dirname(os.path.abspath(__file__))
ANCH = {   # region boxes per camera (same for all instants of a person: they sit still)
 "Pastor": {"wall":  {"A": (0.78, 0.07, 0.95, 0.20), "B": (0.10, 0.02, 0.26, 0.12)},
            "chair": {"A": (0.02, 0.43, 0.10, 0.55), "B": (0.03, 0.58, 0.22, 0.80)},
            "polo":  {"A": (0.52, 0.46, 0.64, 0.62), "B": (0.66, 0.66, 0.84, 0.86)}},
 "Ana":    {"wall":  {"A": (0.72, 0.08, 0.95, 0.28), "B": (0.10, 0.03, 0.27, 0.30)},
            "chair": {"A": (0.62, 0.48, 0.70, 0.55), "B": (0.62, 0.52, 0.95, 0.80)}},
}
KEYS = {"Pastor": ["T01_300", "T01_700", "T01_1100", "T02_400", "T02_620"], "Ana": ["T05_250", "T05_600", "T05_900"]}
def reg(img, box):
    h, w = img.shape[:2]; x0, y0, x1, y1 = box
    return img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3)
res = {}
for who, anc in ANCH.items():
    res[who] = {}
    for name, boxes in anc.items():
        vals = {"A": [], "B": []}
        for k in KEYS[who]:
            for cam in "AB":
                L = to_lin709(reg(load16(os.path.join(HERE, "src", f"{k}_{cam}.png")), boxes[cam]))
                Y = L @ Y709; lo, hi = np.percentile(Y, [15, 85]); m = (Y >= lo) & (Y <= hi)
                vals[cam].append(np.median(L[m], 0))
        a, b = np.median(vals["A"], 0), np.median(vals["B"], 0)
        res[who][name] = {"A": a.tolist(), "B": b.tolist()}
        print(f"{who:6s} {name:5s} A Y={a@Y709:.3f} R/G={a[0]/a[1]:.3f} B/G={a[2]/a[1]:.3f} | B Y={b@Y709:.3f} R/G={b[0]/b[1]:.3f} B/G={b[2]/b[1]:.3f} | "
              f"B-A {np.log2((b@Y709)/(a@Y709)):+.2f} stop, R/G x{(b[0]/b[1])/(a[0]/a[1]):.3f}, B/G x{(b[2]/b[1])/(a[2]/a[1]):.3f}")
json.dump(res, open(os.path.join(HERE, "measure_anchors.json"), "w"), indent=1)
