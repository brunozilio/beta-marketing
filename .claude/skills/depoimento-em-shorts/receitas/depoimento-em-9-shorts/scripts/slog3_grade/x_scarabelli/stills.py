"""Validation prints per look option, framed like the timeline: desqueeze 1.3333 (16:9 fill) at 1080p, then the finish.py
chain (Pro-Mist 0.05 + highlight glow 0.12 + grain c0s 4). Gabriel: CAM A | CAM B at the same instant. Entrevistada: CAM A | her
punch-in (1.5x on the face; her CAM B was never delivered). Prints face level, skin hue and whites per tile."""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K
import opts as O
from measure import SKIN, region
import skinref as S
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "stills"); os.makedirs(OUT, exist_ok=True)
FIN = dict(mist_sigma=12, mist=0.05, glow_knee="0/0 0.50/0 0.80/1 1/1", glow_sigma=26, glow=0.12, grain=4)
DSQ = 1.3333
PUNCH = dict(zoom=1.5, fx=0.40, fy=0.33)   # Entrevistada's punch-in: face centre lands at (fx, fy) of the frame
WALL = {"Gabriel": {"A": (0.02, 0.25, 0.10, 0.45), "B": (0.01, 0.20, 0.08, 0.60)}, "Entrevistada": {"A": (0.52, 0.08, 0.68, 0.40)}}

def finish_graph(F=FIN):
    return ("format=gbrp,split=3[a][b][c];"
            f"[b]curves=all='{F['glow_knee']}',gblur=sigma={F['glow_sigma']}[g];"
            f"[c]gblur=sigma={F['mist_sigma']}[d];"
            f"[a][d]blend=all_mode=screen:all_opacity={F['mist']}[ad];"
            f"[ad][g]blend=all_mode=screen:all_opacity={F['glow']},format=yuv444p,noise=c0s={F['grain']}:c0f=t,format=rgb24")

def frame_1080(D):
    """squeezed UHD display image -> timeline frame: desqueeze + 16:9 centre crop at 1920x1080"""
    W = int(round(1080 * 16 / 9 * DSQ))                    # 2560
    big = cv2.resize(D.astype(np.float32), (W, 1080), interpolation=cv2.INTER_AREA)
    x0 = (W - 1920) // 2
    return big[:, x0:x0 + 1920], big, x0

def punch_1080(big, face_xy):
    """punch-in on the desqueezed image: window 1920/z x 1080/z placed so the face sits at (fx, fy)"""
    z = PUNCH["zoom"]; w, h = int(1920 / z), int(1080 / z)
    cx, cy = face_xy
    x0 = int(np.clip(cx - PUNCH["fx"] * w, 0, big.shape[1] - w)); y0 = int(np.clip(cy - PUNCH["fy"] * h, 0, 1080 - h))
    return cv2.resize(big[y0:y0 + h, x0:x0 + w], (1920, 1080), interpolation=cv2.INTER_CUBIC), (x0, y0, w, h)

def finish(img, tag):
    raw = os.path.join(OUT, f"_{tag}.png"); fin = raw.replace(".png", "_fin.png")
    cv2.imwrite(raw, cv2.cvtColor((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", finish_graph(), "-frames:v", "1", fin], check=True)
    return cv2.imread(fin)

def label(im, text):
    for c, t in (((0, 0, 0), 7), ((255, 255, 255), 2)):
        cv2.putText(im, text, (18, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.1, c, t, cv2.LINE_AA)
    return im

ROWS = [("T05_600", "Gabriel"), ("T04_300", "Gabriel"), ("T01_420", "Entrevistada"), ("T02_300", "Entrevistada")]
if __name__ == "__main__":
    expo = json.load(open(os.path.join(HERE, "opts_expo.json")))
    names = sys.argv[1:] or list(O.LOOKS)
    for name in names:
        fn = O.LOOKS[name]; tiles = []
        for key, who in ROWS:
            O.WHO_NOW[0] = who; row = []
            cams = ["A", "B"] if "B" in SKIN[key] else ["A", "punch"]
            for cam in cams:
                src_cam = "A" if cam == "punch" else cam
                P = K.load16(os.path.join(HERE, "src", f"{key}_{src_cam}.png"))
                e = expo[name][who][src_cam]
                D = np.clip(fn(P, src_cam, e), 0, 1)
                # stats on the full graded frame (skin boxes are in squeezed source coordinates) after the finish
                tag = f"{name}_{key}_{cam}"
                f, h, C, hy = S.skin_stats(D, key, src_cam)
                Y = D @ K.Y709; wall = region(D, WALL[who][src_cam]).reshape(-1, 3)
                wl, wa, wb_ = np.median(K.oklab(K.from_709(wall)), 0)
                frm, big, x0 = frame_1080(D)
                if cam == "punch":
                    bx = SKIN[key]["A"]; cx = (bx[0] + bx[2]) / 2 * big.shape[1]; cy = (bx[1] + bx[3]) / 2 * 1080
                    frm, win = punch_1080(big, (cx, cy))
                im = finish(frm, tag)
                Df = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float64) / 255; Yf = Df @ K.Y709
                print(f"{name:11s} {key:8s} {cam:5s}: face {f:.3f} (pre-finish)  skin ycc {hy:5.1f} okh {h:4.1f} C {C:.3f} | "
                      f"wall a {wa*1000:+5.1f} b {wb_*1000:+5.1f} (x1000) | frame whites p99.5 {np.percentile(Yf, 99.5):.3f} "
                      f"blacks p1 {np.percentile(Yf, 1):.3f} ({e:+.2f} stop)", flush=True)
                row.append(label(cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA), f"{who} {'PUNCH-IN' if cam == 'punch' else 'CAM ' + cam}"))
            tiles.append(np.hstack(row))
        cv2.imwrite(os.path.join(OUT, f"{name}.jpg"), np.vstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print("ok", name, flush=True)
