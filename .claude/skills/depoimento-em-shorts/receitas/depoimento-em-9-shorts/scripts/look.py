"""LUT final = [exposição no domínio S-Log3] -> LUT base (CST do DaVinci ou Leica L-Log->709) -> curva (contraste / altas).
python look.py <saida.cube> <base.cube> <stops> <curva>"""
import math, sys
import numpy as np
from scipy.interpolate import PchipInterpolator

def load(p):
    rows = [l for l in open(p) if l.strip() and (l[0].isdigit() or l[0] in "-.")]
    n = round(len(rows) ** (1 / 3)); a = np.array([[float(v) for v in r.split()[:3]] for r in rows]).reshape(n, n, n, 3)
    return n, a   # a[b][g][r] (cube order: r fastest)

def sample(L, n, P):   # trilinear, P in [0,1] (r,g,b)
    x = np.clip(P, 0, 1) * (n - 1); i = np.minimum(np.floor(x).astype(int), n - 2); f = x - i
    out = np.zeros_like(P)
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = np.where(dr, f[:, 0], 1 - f[:, 0]) * np.where(dg, f[:, 1], 1 - f[:, 1]) * np.where(db, f[:, 2], 1 - f[:, 2])
                out += w[:, None] * L[i[:, 2] + db, i[:, 1] + dg, i[:, 0] + dr]
    return out

CURVES = {
    "none": None,
    "c2": [(0, 0), (0.09, 0.015), (0.17, 0.07), (0.30, 0.225), (0.45, 0.425), (0.65, 0.67), (0.85, 0.885), (1, 1)],   # contraste médio
    "c2hl": [(0, 0), (0.09, 0.015), (0.17, 0.07), (0.30, 0.225), (0.45, 0.425), (0.62, 0.62), (0.80, 0.77), (0.92, 0.86), (1, 0.92)],   # médio + altas mais baixas
    "hl": [(0, 0), (0.55, 0.55), (0.75, 0.72), (0.90, 0.84), (1, 0.92)],   # só altas mais baixas
}

def build(out, base, stops, curve, N=65):
    n, L = load(base)
    off = stops * math.log10(2) * 261.5 / 1023          # exposição em stops no S-Log3
    g = np.linspace(0, 1, N); B, G, R = np.meshgrid(g, g, g, indexing="ij")
    P = np.stack([R, G, B], -1).reshape(-1, 3) + off
    y = np.clip(sample(L, n, P), 0, 1)
    if CURVES[curve]:
        xs, ys = zip(*CURVES[curve]); y = np.clip(PchipInterpolator(xs, ys)(y), 0, 1)
    with open(out, "w") as o:
        o.write(f'TITLE "{base.split("/")[-1][:40]} {stops:+.2f} stop {curve}"\nLUT_3D_SIZE {N}\n' + "\n".join(f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in y) + "\n")
    return out

if __name__ == "__main__":
    print(build(sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]))
