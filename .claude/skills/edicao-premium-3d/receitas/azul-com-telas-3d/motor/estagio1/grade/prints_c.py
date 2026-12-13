"""Option C with more contrast: C | C+10% | C+20% | C+30% (per-channel S-curve, pivot 0.5)."""
import json, numpy as np, cv2
from PIL import Image
from common import *
import look
from prints import cell, sheet, ROWS
cal = json.load(open("cal.json"))
C = look.OPTIONS["C"]
VARS = [("C · como estava", C), ("C + contraste 10%", C + [("contrast", 1.10)]), ("C + contraste 20%", C + [("contrast", 1.20)]),
        ("C + contraste 30%", C + [("contrast", 1.30)])]
rows = []
for name, setup, lab in ROWS:
    P = load(f"src/{name}.png"); m = face_mask(cst(P))
    row = []
    for t, nodes in VARS:
        X = look.apply(P, setup, nodes, cal[setup]); y = luma(X)
        row.append(cell(X, t, f"rosto {np.median(y[m]):.0%} · pretos {np.percentile(y, 1):.1%} · brancos {np.percentile(y, 99.5):.0%}"))
    rows.append(row)
sheet(rows, "prints/04_C_contraste.jpg")
# 100% face crops (4K) for the same variants
F = None
crops = []
for p, setup in (("../frames/full_FX3_9046.png", "couch_beige"), ("../frames/full_FX3_9063.png", "counter_pink")):
    full = load(p); sm = cv2.resize(full, (full.shape[1] // 4, full.shape[0] // 4), interpolation=cv2.INTER_AREA)
    ys, xs = np.nonzero(face_mask(cst(sm))); cx, cy = int(xs.mean() * 4), int(ys.mean() * 4)
    Pc = full[cy - 420:cy + 380, cx - 300:cx + 300]
    r = []
    for t, nodes in VARS:
        X = look.apply(Pc, setup, nodes, cal[setup])
        im = Image.fromarray((np.clip(X, 0, 1) * 255 + .5).astype(np.uint8)); r.append(im)
    crops.append(r)
W = sum(i.width for i in crops[0]) + 8 * 3; H = sum(r[0].height for r in crops) + 8
S = Image.new("RGB", (W, H)); y = 0
for r in crops:
    x = 0
    for i in r: S.paste(i, (x, y)); x += i.width + 8
    y += r[0].height + 8
S.save("prints/05_C_contraste_rosto100.jpg", quality=92)
print("ok")
