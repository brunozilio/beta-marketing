"""Per-shot exposure matching: for every V1 (active) and V2 (other angle) item of every timeline, sample 3 frames of the
source, measure the skin (looks.crude_skin, raw linear) and turn it into a trim in 0.1 stop steps (looks.trim_of).
Camera A was on manual exposure under changing daylight (T05: -0.9 stop over 5 min), B held its level; without this the
faces pulse at every A/B cut. Writes grade/shot_trims.json. python grade/shot_trims.py  (cwd = _EDIT)"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K

FPS = 24000 / 1001
EDIT = os.getcwd()
P = json.load(open("project.json", encoding="utf-8"))
ROOT = P["root"]
sync = json.load(open("sync.json"))
cuts = json.load(open("cuts.json", encoding="utf-8"))
prm = json.load(open(os.path.join(EDIT, "grade", "primaries.json")))
L = lambda x: x if isinstance(x, list) else [x]

def cid(f):
    return "".join(ch for ch in f.split("/")[0] if ch.isalnum()) + "_" + f.split("/")[1][:-4]

PATH = {cid(f): f for v in P["takes"].values() for c in "AB" for f in L(v[c])}

def other_angle(g):   # same rule as davinci_build.other_angle
    wantc = "B" if g["cam"] == "A" else "A"
    for f in L(P["takes"][g["take"]][wantc]):
        s = sync[g["take"]][wantc + "_" + cid(f)]
        off = int(round(s["zoom_minus_cam_sec"] * FPS)); ln = int(s["cam_len"] * FPS)
        cf0, cf1 = g["zf0"] - off, g["zf1"] - off
        if cf0 >= 1 and cf1 <= ln - 1:
            return wantc, cid(f), cf0, cf1
    return None

def frame(path, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", os.path.join(ROOT, path), "-frames:v", "1",
                        "-vf", "scale=1920:1080:in_range=tv:out_range=pc,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(1080, 1920, 3).astype(np.float64) / 255

def measure(item):
    cam, f, cf0, cf1 = item
    ts = [(cf0 + (cf1 - cf0) * q) / FPS for q in (0.2, 0.5, 0.8)]
    vals = [K.crude_skin(frame(PATH[f], t)) for t in ts]
    y = float(np.median(vals))
    return dict(cam=cam, file=f, skin=y, trim=float(np.clip(np.round(np.log2(prm[cam]["ref"] / y) * 10) / 10, -1.2, 1.2)))

jobs = []
for idx, (nm, s) in enumerate(cuts.items(), 1):
    tl = f"{idx:02d}_{nm}"
    for k, g in enumerate(s["segs"]):
        jobs.append((tl, "v1", k, (g["cam"], g["cam_file"], g["cf0"], g["cf1"])))
        oa = other_angle(g)
        if oa:
            jobs.append((tl, "v2", k, oa))
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(lambda j: measure(j[3]), jobs))
out = {}
for (tl, tr, k, _), r in zip(jobs, res):
    out.setdefault(tl, {"v1": {}, "v2": {}})[tr][str(k)] = r
json.dump(out, open(os.path.join(EDIT, "grade", "shot_trims.json"), "w"), indent=1)
allt = [(r["cam"], r["trim"]) for r in res]
for cam in "AB":
    t = [x for c, x in allt if c == cam]
    print(cam, "items", len(t), "trim range", min(t), max(t), "distinct", sorted(set(t)))
