"""Face level/colour after the plain DaVinci CST, every sampled frame. Also the raw log code of the face."""
import glob, os, json, numpy as np
from common import *

os.makedirs("cst_preview", exist_ok=True)
res = {}
for p in sorted(glob.glob("src/*.png")):
    name = os.path.basename(p)[:-4]
    P = load(p)
    D = cst(P)
    m = face_mask(D)
    s = stats(D, m)
    if s is None:
        print(name, "NO FACE"); continue
    s["log_code"] = float(np.median(code(P)[m] @ Y709))
    res[name] = s
    print(f"{name}: face Y={s['y']:.3f}  log code={s['log_code']:.0f}  R/G={s['rg']:.3f} B/G={s['bg']:.3f} hue={s['hue']:.0f}  n={s['n']}")
    if name.endswith("0.35"):
        save(f"cst_preview/{name}.jpg", D)
json.dump(res, open("measure_cst.json", "w"), indent=1)
