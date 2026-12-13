import numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from looks import load16, to_lin709, Y709
HERE = os.path.dirname(os.path.abspath(__file__))
ANCH = {   # region boxes per camera (same for all instants of a person: they sit still)
 "Entrevistada": {"wall":   {"A": (0.52, 0.08, 0.68, 0.40)},
            "blouse": {"A": (0.28, 0.64, 0.38, 0.85)}},
 "Gabriel":   {"wallL":  {"A": (0.02, 0.25, 0.10, 0.45), "B": (0.01, 0.20, 0.08, 0.60)},
            "shirt":  {"A": (0.255, 0.66, 0.31, 0.85), "B": (0.25, 0.90, 0.36, 0.99)}},
}
KEYS = {"Entrevistada": ["T01_420", "T01_950", "T02_300", "T02_900", "T03_300"], "Gabriel": ["T04_150", "T04_300", "T05_200", "T05_600", "T05_1000"]}
def reg(img, box):
    h, w = img.shape[:2]; x0, y0, x1, y1 = box
    return img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3)
res = {}
for who, anc in ANCH.items():
    res[who] = {}
    for name, boxes in anc.items():
        vals = {c: [] for c in boxes}
        for k in KEYS[who]:
            for cam in boxes:
                L = to_lin709(reg(load16(os.path.join(HERE, "src", f"{k}_{cam}.png")), boxes[cam]))
                Y = L @ Y709; lo, hi = np.percentile(Y, [15, 85]); m = (Y >= lo) & (Y <= hi)
                vals[cam].append(np.median(L[m], 0))
        a = np.median(vals["A"], 0)
        if "B" not in vals:
            res[who][name] = {"A": a.tolist()}
            print(f"{who:6s} {name:6s} A Y={a@Y709:.3f} R/G={a[0]/a[1]:.3f} B/G={a[2]/a[1]:.3f}  G vs (R+B)/2 {a[1]/((a[0]+a[2])/2):.3f}")
            continue
        b = np.median(vals["B"], 0)
        res[who][name] = {"A": a.tolist(), "B": b.tolist()}
        print(f"{who:6s} {name:5s} A Y={a@Y709:.3f} R/G={a[0]/a[1]:.3f} B/G={a[2]/a[1]:.3f} | B Y={b@Y709:.3f} R/G={b[0]/b[1]:.3f} B/G={b[2]/b[1]:.3f} | "
              f"B-A {np.log2((b@Y709)/(a@Y709)):+.2f} stop, R/G x{(b[0]/b[1])/(a[0]/a[1]):.3f}, B/G x{(b[2]/b[1])/(a[2]/a[1]):.3f}")
json.dump(res, open(os.path.join(HERE, "measure_anchors.json"), "w"), indent=1)
