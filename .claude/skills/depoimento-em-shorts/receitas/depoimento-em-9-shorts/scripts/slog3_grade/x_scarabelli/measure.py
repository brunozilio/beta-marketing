"""skin (+ wall, chairs, shirt) per camera at synced instants: scene-linear Rec.709 medians, B/A in stops and ratios"""
import json, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from looks import load16, to_lin709, cst, skin_mask, Y709
HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = {  # (x0, y0, x1, y1) fractions per frame (squeezed source frames; forehead + upper cheeks, no beard)
 "T01_420": {"A": (0.29, 0.21, 0.35, 0.37)},
 "T01_950": {"A": (0.30, 0.21, 0.37, 0.37)},
 "T02_300": {"A": (0.30, 0.22, 0.37, 0.37)},
 "T02_900": {"A": (0.27, 0.22, 0.35, 0.38)},
 "T03_300": {"A": (0.29, 0.22, 0.37, 0.38)},
 "T04_150": {"A": (0.235, 0.18, 0.32, 0.38), "B": (0.25, 0.20, 0.39, 0.52)},
 "T04_300": {"A": (0.24, 0.17, 0.345, 0.38), "B": (0.25, 0.18, 0.42, 0.55)},
 "T05_200": {"A": (0.235, 0.20, 0.33, 0.39), "B": (0.22, 0.18, 0.39, 0.53)},
 "T05_600": {"A": (0.24, 0.18, 0.345, 0.38), "B": (0.235, 0.18, 0.41, 0.53)},
 "T05_1000": {"A": (0.22, 0.20, 0.32, 0.38), "B": (0.19, 0.20, 0.36, 0.53)},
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
        for cam in boxes:
            img = load16(os.path.join(HERE, "src", f"{key}_{cam}.png"))
            out[key][cam] = skin_stats(region(img, boxes[cam]))
        line = " | ".join(f"{cam}: Y={v['Y']:.3f} R/G={v['rg']:.3f} B/G={v['bg']:.3f} (n={v['n']:5d}, CST disp {v['disp']:.2f})" for cam, v in out[key].items())
        if "B" in out[key]:
            a, b = out[key]["A"], out[key]["B"]
            line += f" | B-A {np.log2(b['Y'] / a['Y']):+.2f} stop, R/G x{b['rg'] / a['rg']:.3f}, B/G x{b['bg'] / a['bg']:.3f}"
        print(f"{key:9s} {line}")
    json.dump(out, open(os.path.join(HERE, "measure_skin.json"), "w"), indent=1)
    for who, keys in (("Entrevistada", [k for k in SKIN if k[:3] in ("T01", "T02", "T03")]), ("Gabriel", [k for k in SKIN if k[:3] in ("T04", "T05")])):
        ya = np.array([out[k]["A"]["Y"] for k in keys]); ca = np.array([out[k]["A"]["disp"] for k in keys])
        msg = f"{who:7s}: skin A lin Y {np.median(ya):.3f} ({np.log2(np.median(ya)/0.18):+.2f} stop vs 18% grey), CST disp {np.median(ca):.2f}"
        if all("B" in out[k] for k in keys):
            d = np.array([np.log2(out[k]["B"]["Y"] / out[k]["A"]["Y"]) for k in keys])
            rg = np.array([out[k]["B"]["rg"] / out[k]["A"]["rg"] for k in keys]); bg = np.array([out[k]["B"]["bg"] / out[k]["A"]["bg"] for k in keys])
            msg += f" | B-A {np.median(d):+.2f} stop (spread {d.min():+.2f}..{d.max():+.2f}) R/G x{np.median(rg):.3f} B/G x{np.median(bg):.3f}"
        print(msg)
