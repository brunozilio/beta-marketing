"""skin (+ wall, chairs, shirt) per camera at synced instants: scene-linear Rec.709 medians, B/A in stops and ratios"""
import json, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from looks import load16, to_lin709, cst, skin_mask, Y709
HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = {  # (x0, y0, x1, y1) fractions per frame
 "T01_300": {"A": (0.555, 0.24, 0.63, 0.37), "B": (0.53, 0.20, 0.70, 0.50)},
 "T01_700": {"A": (0.56, 0.24, 0.62, 0.38), "B": (0.53, 0.22, 0.70, 0.52)},
 "T01_1100": {"A": (0.55, 0.23, 0.63, 0.37), "B": (0.50, 0.20, 0.68, 0.50)},
 "T02_400": {"A": (0.565, 0.23, 0.64, 0.37), "B": (0.54, 0.20, 0.72, 0.50)},
 "T02_620": {"A": (0.565, 0.23, 0.64, 0.37), "B": (0.55, 0.20, 0.73, 0.50)},
 "T05_250": {"A": (0.39, 0.22, 0.455, 0.36), "B": (0.30, 0.18, 0.45, 0.50)},
 "T05_600": {"A": (0.40, 0.21, 0.46, 0.36), "B": (0.32, 0.18, 0.47, 0.50)},
 "T05_900": {"A": (0.40, 0.22, 0.46, 0.36), "B": (0.29, 0.20, 0.45, 0.52)},
}
def region(img, box):
    h, w = img.shape[:2]; x0, y0, x1, y1 = box
    return img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
def skin_stats(P):
    D = cst(P); m = skin_mask(D)
    L = to_lin709(P)[m]
    Y = L @ Y709
    lo, hi = np.percentile(Y, [20, 85]); k = (Y >= lo) & (Y <= hi)       # drop stubble/shadow and speculars
    med = np.median(L[k], 0)
    return dict(n=int(m.sum()), Y=float(med @ Y709), rg=float(med[0] / med[1]), bg=float(med[2] / med[1]), rgb=med.tolist(),
                disp=float(np.median(D[m] @ Y709)))
if __name__ == "__main__":
    out = {}
    for key, boxes in SKIN.items():
        out[key] = {}
        for cam in "AB":
            img = load16(os.path.join(HERE, "src", f"{key}_{cam}.png"))
            out[key][cam] = skin_stats(region(img, boxes[cam]))
        a, b = out[key]["A"], out[key]["B"]
        print(f"{key:9s} A: Y={a['Y']:.3f} R/G={a['rg']:.3f} B/G={a['bg']:.3f} (n={a['n']:5d}, CST disp {a['disp']:.2f}) | "
              f"B: Y={b['Y']:.3f} R/G={b['rg']:.3f} B/G={b['bg']:.3f} (n={b['n']:5d}, CST disp {b['disp']:.2f}) | "
              f"B-A {np.log2(b['Y'] / a['Y']):+.2f} stop, R/G x{b['rg'] / a['rg']:.3f}, B/G x{b['bg'] / a['bg']:.3f}")
    json.dump(out, open(os.path.join(HERE, "measure_skin.json"), "w"), indent=1)
    for who, keys in (("Pastor", [k for k in SKIN if k[:3] in ("T01", "T02")]), ("Ana", [k for k in SKIN if k.startswith("T05")])):
        d = np.array([np.log2(out[k]["B"]["Y"] / out[k]["A"]["Y"]) for k in keys])
        rg = np.array([out[k]["B"]["rg"] / out[k]["A"]["rg"] for k in keys]); bg = np.array([out[k]["B"]["bg"] / out[k]["A"]["bg"] for k in keys])
        ya = np.array([out[k]["A"]["Y"] for k in keys])
        print(f"{who:7s}: skin A lin Y {np.median(ya):.3f} ({np.log2(np.median(ya)/0.18):+.2f} stop vs 18% grey) | B-A {np.median(d):+.2f} stop (spread {d.min():+.2f}..{d.max():+.2f}) R/G x{np.median(rg):.3f} B/G x{np.median(bg):.3f}")
