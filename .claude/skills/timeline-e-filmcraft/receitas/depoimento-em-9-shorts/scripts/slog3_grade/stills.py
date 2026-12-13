"""A|B validation stills per look option + the finish.py chain (Shannon finish: Pro-Mist 0.05 + highlight glow 0.12 +
light grain c0s 4). Prints face level (display luma), skin Oklab hue/chroma and whites (p99.5) per camera."""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K
import opts as O
from measure import SKIN, region
import skinref as S
WALL = {"Pastor": {"A": (0.78, 0.07, 0.95, 0.20), "B": (0.10, 0.02, 0.26, 0.12)}, "Ana": {"A": (0.72, 0.08, 0.95, 0.28), "B": (0.10, 0.03, 0.27, 0.30)}}
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "stills")
FIN = dict(mist_sigma=12, mist=0.05, glow_knee="0/0 0.50/0 0.80/1 1/1", glow_sigma=26, glow=0.12, grain=4)
def finish_graph(F=FIN):
    return ("format=gbrp,split=3[a][b][c];"
            f"[b]curves=all='{F['glow_knee']}',gblur=sigma={F['glow_sigma']}[g];"
            f"[c]gblur=sigma={F['mist_sigma']}[d];"
            f"[a][d]blend=all_mode=screen:all_opacity={F['mist']}[ad];"
            f"[ad][g]blend=all_mode=screen:all_opacity={F['glow']},format=yuv444p,noise=c0s={F['grain']}:c0f=t,format=rgb24")
def save(D, p):
    cv2.imwrite(p, cv2.cvtColor((np.clip(D, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
def label(im, text):
    for c, t in (((0, 0, 0), 7), ((255, 255, 255), 2)):
        cv2.putText(im, text, (18, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.1, c, t, cv2.LINE_AA)
    return im
def stats(D8, key, cam):
    D = cv2.cvtColor(D8, cv2.COLOR_BGR2RGB).astype(np.float64) / 255
    sk = region(D, SKIN[key][cam]); m = K.skin_mask(sk); px = sk[m]
    y = px @ K.Y709; lo, hi = np.percentile(y, [20, 85]); k = (y >= lo) & (y <= hi)
    l, C, h = K.lch(K.oklab(K.from_709(np.median(px[k], 0))))
    Y = D @ K.Y709
    return float(np.median(y[k])), float(h), float(C), float(np.percentile(Y, 99.5)), float(np.percentile(Y, 1))
ROWS = [("T01_700", "Pastor"), ("T05_600", "Ana"), ("T02_400", "Pastor")]
if __name__ == "__main__":
    expo = json.load(open(os.path.join(HERE, "opts_expo.json")))
    names = sys.argv[1:] or list(O.LOOKS)
    for name in names:
        fn = O.LOOKS[name]; tiles = []
        for key, who in ROWS:
            row = []
            for cam in "AB":
                P = K.load16(os.path.join(HERE, "src", f"{key}_{cam}.png"))
                e = expo[name][O.WHO[key[:3]]][cam]; O.WHO_NOW[0] = O.WHO[key[:3]]
                raw = os.path.join(OUT, f"_{name}_{key}_{cam}.png"); save(fn(P, cam, e), raw)
                fin = raw.replace(".png", "_fin.png")
                if name == "0_cst":
                    fin = raw
                else:
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", finish_graph(), "-frames:v", "1", fin], check=True)
                im = cv2.imread(fin)
                D = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float64) / 255
                f, h, C, hy = S.skin_stats(D, key, cam); Y = D @ K.Y709
                wall = region(D, WALL[O.WHO[key[:3]]][cam]).reshape(-1, 3); wl, wa, wb_ = np.median(K.oklab(K.from_709(wall)), 0)
                print(f"{name:11s} {key} {cam}: face {f:.3f}  skin ycc {hy:5.1f} okh {h:4.1f} C {C:.3f} | wall a {wa*1000:+5.1f} b {wb_*1000:+5.1f} (x1000) | whites p99.5 {np.percentile(Y, 99.5):.3f} blacks p1 {np.percentile(Y, 1):.3f} ({e:+.2f} stop)")
                row.append(label(cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA), f"{who} CAM {cam}"))
            tiles.append(np.hstack(row))
        cv2.imwrite(os.path.join(OUT, f"{name}.jpg"), np.vstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print("ok", name, flush=True)
