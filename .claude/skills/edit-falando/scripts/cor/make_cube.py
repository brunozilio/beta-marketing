"""cst/cst_<stops>.cube: CST do DaVinci (S-Log3/S-Gamut3.Cine -> Rec.709) com exposição em stops assada no domínio log.
Uso: python cst/make_cube.py -1.0 -0.75 ...   (mesma conta do PB Valley, grade.cube_for)"""
import math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_cst = None

def cube_for(stops):
    global _cst
    stops = round(stops * 20) / 20
    path = os.path.join(HERE, f"cst_{stops:+.2f}.cube")
    if os.path.exists(path):
        return path
    if _cst is None:
        lines = [l for l in open(os.path.join(HERE, "SLog3SGamut3Cine_to_Rec709_DaVinciCST.cube")) if l.strip() and l[0] in "0123456789-."]
        _cst = np.array([[float(v) for v in l.split()] for l in lines]).reshape(64, 64, 64, 3)
    N, L = 64, _cst
    off = stops * math.log10(2) * 261.5 / 1023
    g = np.linspace(0, 1, N)
    B, G, R = np.meshgrid(g, g, g, indexing="ij")
    P = np.stack([R, G, B], -1).reshape(-1, 3) + off
    x = np.clip(P, 0, 1) * (N - 1); i = np.minimum(np.floor(x).astype(int), N - 2); f = x - i
    out = np.zeros_like(P)
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = np.where(dr, f[:, 0], 1 - f[:, 0]) * np.where(dg, f[:, 1], 1 - f[:, 1]) * np.where(db, f[:, 2], 1 - f[:, 2])
                out += w[:, None] * L[i[:, 2] + db, i[:, 1] + dg, i[:, 0] + dr]
    with open(path, "w") as o:
        o.write(f"LUT_3D_SIZE {N}\n" + "\n".join(f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in out) + "\n")
    return path

if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(cube_for(float(a)))
