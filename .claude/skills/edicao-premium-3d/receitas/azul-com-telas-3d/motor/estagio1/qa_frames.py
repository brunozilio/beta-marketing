"""Contact sheet per short: for every cut, the last frame before and the first frame after (from the rendered file)."""
import json, subprocess, sys, numpy as np, cv2
from pathlib import Path
from spec import SHORTS, THEMES

ROOT = Path(__file__).resolve().parent.parent   # <projeto> (scripts em <projeto>/_EDIT)
edl = {r["n"]: r for r in json.load(open("edl.json", encoding="utf-8"))}
Path("qa").mkdir(exist_ok=True)

def grab(path, idx):
    sel = "+".join(f"eq(n\\,{i})" for i in idx)
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select={sel},scale=270:480", "-fps_mode", "passthrough",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    if p.returncode: print(p.stderr.decode()[-400:])
    out = p.stdout
    return np.frombuffer(out, np.uint8).reshape(-1, 480, 270, 3)

for s in SHORTS:
    n = s["n"]
    if len(sys.argv) > 1 and str(n) not in sys.argv[1:]: continue
    r = edl[n]
    f = ROOT / "POLIDOS" / THEMES[s["theme"]] / f"{n:02d}_{r['name']}.mp4"
    if not f.exists(): continue
    acc, cuts = 0, []
    for iv in r["intervals"][:-1]:
        acc += iv["f1"] - iv["f0"]; cuts.append(acc)
    idx = sorted({0, *[c - 1 for c in cuts], *cuts, r["frames"] - 1})
    fr = grab(f, idx)
    tiles = []
    for i, im in zip(idx, fr):
        im = im.copy()
        lab = "INICIO" if i == 0 else "FIM" if i == r["frames"] - 1 else ("antes" if i + 1 in cuts else "depois")
        cv2.putText(im, f"{lab} q{i}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        tiles.append(im)
    while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]
    cv2.imwrite(f"qa/cuts_{n:02d}.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("qa/cuts_%02d.jpg" % n, len(idx), "frames")
