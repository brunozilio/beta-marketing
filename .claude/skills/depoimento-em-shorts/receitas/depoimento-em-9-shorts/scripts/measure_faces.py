# Reference copy from a past couple interview (paths/boxes are project-specific: copy into <root>/_EDIT/grade/v2 and adapt BOX/M).
"""pele (testa/bochechas) por pessoa e câmera em instantes sincronizados: python v2/measure.py <lutA> <lutB>"""
import sys, cv2, numpy as np, json, os, subprocess
E = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # <root>/_EDIT (this file lives in _EDIT/grade/v2/)
P = json.load(open(os.path.join(E, "project.json"), encoding="utf-8")); root = P["root"]; sync = json.load(open(os.path.join(E, "sync.json")))
BOX = {"T02": {"A": {"N": (0.295, 0.20, 0.375, 0.32), "C": (0.60, 0.29, 0.67, 0.45)}, "B": {"N": (0.27, 0.15, 0.39, 0.36), "C": (0.665, 0.34, 0.78, 0.52)}},
       "T03": {"A": {"N": (0.30, 0.19, 0.39, 0.33), "C": (0.545, 0.31, 0.625, 0.46)}, "B": {"N": (0.28, 0.13, 0.41, 0.36), "C": (0.60, 0.33, 0.73, 0.54)}},
       "T04": {"A": {"N": (0.30, 0.20, 0.39, 0.33), "C": (0.565, 0.30, 0.645, 0.45)}, "B": {"N": (0.29, 0.14, 0.41, 0.36), "C": (0.615, 0.31, 0.72, 0.52)}},
       "T06": {"A": {"N": (0.27, 0.17, 0.35, 0.32), "C": (0.58, 0.29, 0.66, 0.44)}, "B": {"N": (0.23, 0.14, 0.36, 0.36), "C": (0.615, 0.32, 0.72, 0.52)}}}
M = {"T02": [640, 660, 680], "T03": [500, 520, 540], "T04": [280, 300, 320], "T06": [140, 150, 160]}
def grab(path, t, lut, out):
    vf = (f"lut3d=file={lut}:interp=tetrahedral," if lut else "") + "scale=2560:1080:flags=lanczos,crop=1920:1080"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", vf, "-strict", "unofficial", "-pix_fmt", "rgb48le", out], check=True)
    return cv2.imread(out, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
def skin(img, box):
    h, w = img.shape[:2]; x0, y0, x1, y1 = box; r = img[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]
    b = (np.clip(r, 0, 1) * 255).astype(np.uint8); ycc = cv2.cvtColor(b, cv2.COLOR_BGR2YCrCb)
    m = (ycc[..., 1] >= 133) & (ycc[..., 1] <= 180) & (ycc[..., 2] >= 80) & (ycc[..., 2] <= 130)
    Y = 0.0722 * r[..., 0] + 0.7152 * r[..., 1] + 0.2126 * r[..., 2]
    return float(np.median(Y[m])) if m.sum() > 200 else None
def run(lutA, lutB):
    res = {}
    for t, ms in M.items():
        a = os.path.join(root, P["takes"][t]["A"]); b = os.path.join(root, P["takes"][t]["B"][0]); bid = os.path.splitext(os.path.basename(b))[0]
        off = sync[t]["B_" + bid]["zoom_minus_cam_sec"]
        for m in ms:
            ia = grab(a, m, lutA, os.path.join(E, "grade/v2/mA.png")); ib = grab(b, m - off, lutB, os.path.join(E, "grade/v2/mB.png"))
            for who in "NC":
                va, vb = skin(ia, BOX[t]["A"][who]), skin(ib, BOX[t]["B"][who])
                if va and vb: res.setdefault(who, []).append((va, vb))
    for who, name in (("N", ""), ("C", "Crystal")):
        r = np.array(res[who]); print(f"   {name:8s} pele A={np.median(r[:,0]):.3f} B={np.median(r[:,1]):.3f}  B/A={np.median(r[:,1])/np.median(r[:,0]):.2f}")
if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
