"""16-bit grading frames in the recipe convention P = (code10 - 64) / 876 (what looks.py decodes).
Gabriel (FX30/FX3 originals, flagged full range): ffmpeg in_range=tv gives P directly.
Entrevistada (Premiere H.264 8-bit export, tv-flagged; measured: code8 = 16 + 219*code10/1023): in_range=tv gives
P_full = code10/1023 (= what Resolve feeds the LUT) -> P = (1023*P_full - 64)/876."""
import json, os, subprocess, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "src"); os.makedirs(SRC, exist_ok=True)
EDIT = os.path.dirname(HERE)
P = json.load(open(os.path.join(EDIT, "project.json"), encoding="utf-8")); ROOT = P["root"]
sync = json.load(open(os.path.join(EDIT, "sync.json")))
def cid(p): return os.path.splitext(os.path.basename(p))[0]
KEYS = ["T04_150", "T04_300", "T05_200", "T05_600", "T05_1000", "T01_420", "T01_950", "T02_300", "T02_900", "T03_300"]
def grab(path, t, out, export):
    tmp = out + ".tmp.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf",
                    "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb48le", tmp], check=True)
    im = cv2.imread(tmp, cv2.IMREAD_UNCHANGED).astype(np.float64) / 65535
    if export:
        im = np.clip((1023.0 * im - 64.0) / 876.0, 0, 1)
    cv2.imwrite(out, (im * 65535 + 0.5).astype(np.uint16)); os.remove(tmp)
for key in KEYS:
    take, t = key.split("_"); t = float(t); v = P["takes"][take]
    for cam in "AB":
        f = v[cam] if cam == "A" else v["B"][0]
        if cam == "B" and f == v["A"]:
            continue                                  # Entrevistada: single camera (B = punch-in of A)
        off = sync[take][f"{cam}_{cid(f)}"]["zoom_minus_cam_sec"]
        grab(os.path.join(ROOT, f), t - off, os.path.join(SRC, f"{key}_{cam}.png"), export=f.endswith(".mp4"))
        print("ok", key, cam, f"cam_t={t - off:.3f}", flush=True)
