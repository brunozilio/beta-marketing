"""Validation stills: synced A|B pairs through each look option + the finish (glow 5%, halation, light grain), exactly the
ffmpeg chain finish.py will run on the 1080p renders. Also a 100% crop sheet for texture.
python stills.py [option ...]   (cwd = _EDIT/grade)"""
import json, os, subprocess, sys
import numpy as np, cv2
import looks as K

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stills"); os.makedirs(OUT, exist_ok=True)
FRAMES = ["T02_70", "T05_280", "T06_80", "T09_40"]
CAL = ["T02_70", "T05_280", "T09_40"]     # the frames the primaries were fitted on

FINISH = dict(mist_sigma=12, mist=0.05, glow_knee="0/0 0.50/0 0.80/1 1/1", glow_sigma=26, glow=0.12,
              hal_knee="0/0 0.62/0 0.95/1 1/1", hal_rgb=(1.0, 0.30, 0.05), hal_sigma=8, hal=0.30, grain=4)

def finish_graph(F=FINISH, grain=True):
    r, g, b = F["hal_rgb"]
    return ("format=gbrp,split=4[a][b][c][h];"
            f"[b]curves=all='{F['glow_knee']}',gblur=sigma={F['glow_sigma']}[g];"
            f"[c]gblur=sigma={F['mist_sigma']}[d];"
            f"[h]colorchannelmixer=rr=0.2126:rg=0.7152:rb=0.0722:gr=0.2126:gg=0.7152:gb=0.0722:br=0.2126:bg=0.7152:bb=0.0722,"
            f"curves=all='{F['hal_knee']}',colorchannelmixer=rr={r}:gg={g}:bb={b},gblur=sigma={F['hal_sigma']}[hl];"
            f"[a][d]blend=all_mode=screen:all_opacity={F['mist']}[ad];"
            f"[ad][g]blend=all_mode=screen:all_opacity={F['glow']}[adg];"
            f"[adg][hl]blend=all_mode=screen:all_opacity={F['hal']}"
            + (f",format=yuv444p,noise=c0s={F['grain']}:c0f=t" if grain else "") + ",format=rgb24")

def load1080(p):
    return K.load1080(p)

def finish_png(src_png, dst, grain=True):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_png, "-vf", finish_graph(grain=grain), "-frames:v", "1", dst], check=True)

def save(im, p):
    cv2.imwrite(p, cv2.cvtColor((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))

def label(im8, text):
    cv2.putText(im8, text, (24, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 8, cv2.LINE_AA)
    cv2.putText(im8, text, (24, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3, cv2.LINE_AA)
    return im8

if __name__ == "__main__":
    prm = json.load(open(os.path.join(HERE, "primaries.json")))
    opts = sys.argv[1:] or list(K.OPTIONS)
    src = {(k, c): load1080(os.path.join(HERE, "src", f"{k}_{c}.png")) for k in FRAMES for c in "AB"}
    trims = {kc: K.trim_of(im, prm[kc[1]]) for kc, im in src.items()}
    print("trims", trims)
    for name in ["0_original"] + opts:
        tiles = []
        for k in FRAMES:
            row = []
            for c in "AB":
                p_raw = os.path.join(OUT, f"_{name}_{k}_{c}.png")
                if name == "0_original":
                    save(src[(k, c)], p_raw); p_fin = p_raw
                else:
                    save(K.look(src[(k, c)], prm[c], K.OPTIONS[name], trims[(k, c)], c), p_raw)
                    p_fin = p_raw.replace(".png", "_fin.png"); finish_png(p_raw, p_fin)
                im8 = cv2.imread(p_fin)
                row.append(label(cv2.resize(im8, (960, 540), interpolation=cv2.INTER_AREA), f"{k} CAM {c}" + ("" if name == "0_original" else f"  trim {trims[(k, c)]:+.1f}")))
            tiles.append(np.hstack(row))
        grid = np.vstack(tiles)
        cv2.imwrite(os.path.join(OUT, f"{name}.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print("ok", name)
