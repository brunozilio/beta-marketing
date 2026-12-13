# Reference copy for a couple interview (paths/boxes are project-specific: copy into <root>/_EDIT/grade/v2 and adapt BOX/M).
"""Looks v2 (entrevista de casal): exposição por câmera no log + base (Leica ou Kodak 2383 via Cineon) + curva densa + separação de cor.
python v2/looks.py  -> gera v2/L_<variante>_<cam>.cube"""
import sys, math, numpy as np
sys.path.insert(0, ".")
from look import load, sample
from scipy.interpolate import PchipInterpolator
N = 65
PER_STOP = math.log10(2) * 261.5 / 1023
LEICA = load("leica_llog_to_709.cube"); K2383 = load("v2/kodak2383_d65.cube")

def slog3_to_lin(x):
    c = x * 1023
    return np.where(c >= 171.2102946929, (10 ** ((c - 420) / 261.5)) * 0.19 - 0.01, (c - 95) * 0.01125 / (171.2102946929 - 95))
def lin_to_cineon(l):
    return (685 + 300 * np.log10(np.maximum(l, 0) * (1 - 0.0108) + 0.0108)) / 1023
def rgb2xyz(p, w=(0.3127, 0.3290)):
    P = np.array([[x / y, 1, (1 - x - y) / y] for x, y in p]).T
    W = np.array([w[0] / w[1], 1, (1 - w[0] - w[1]) / w[1]])
    return P * np.linalg.solve(P, W)
SG3C = rgb2xyz([(0.766, 0.275), (0.225, 0.800), (0.089, -0.087)]); R709 = rgb2xyz([(0.64, 0.33), (0.30, 0.60), (0.15, 0.06)])
M = np.linalg.solve(R709, SG3C)          # S-Gamut3.Cine linear -> Rec.709 linear

def curve(pts):
    xs, ys = zip(*pts); f = PchipInterpolator(xs, ys); return lambda v: np.clip(f(np.clip(v, 0, 1)), 0, 1)
HL = curve([(0, 0), (0.55, 0.55), (0.75, 0.72), (0.90, 0.84), (1, 0.92)])                       # look aprovado (altas baixas)
DENSE = curve([(0, 0), (0.05, 0.008), (0.10, 0.035), (0.18, 0.115), (0.28, 0.24), (0.40, 0.385),
               (0.55, 0.545), (0.75, 0.72), (0.90, 0.84), (1, 0.92)])                             # + pretos densos

GAINS = {"A": (1.0, 1.0, 1.0), "B": (1.04, 1.0, 0.92)}   # balanço de branco da FX3 (fechada) casado com a FX30: pele medida nas duas câmeras
def lin_to_slog3(l):
    return np.where(l >= 0.01125, (420 + np.log10((l + 0.01) / 0.19) * 261.5) / 1023, (l * (171.2102946929 - 95) / 0.01125 + 95) / 1023)
def wb(P, g):
    if g == (1.0, 1.0, 1.0): return P
    return lin_to_slog3(np.maximum(slog3_to_lin(P) * np.array(g), -0.005))
def leica(P, stops, g=(1.0, 1.0, 1.0)):
    return np.clip(sample(LEICA[1], LEICA[0], wb(P, g) + stops * PER_STOP), 0, 1)
def pfe(P, stops, g=(1.0, 1.0, 1.0)):
    lin = (slog3_to_lin(np.clip(P, 0, 1)) * np.array(g)) @ M.T * (2 ** stops)
    return np.clip(sample(K2383[1], K2383[0], np.clip(lin_to_cineon(lin), 0, 1)), 0, 1)
def luma(y): return y @ np.array([0.2126, 0.7152, 0.0722])
def split_tone(y, sh=(-0.018, 0.004, 0.022), hi=(0.020, 0.004, -0.018), sat=0.90):
    Y = luma(y)[:, None]
    ws = np.clip(1 - Y / 0.45, 0, 1) ** 1.6; wh = np.clip((Y - 0.5) / 0.5, 0, 1) ** 1.4
    y = y + ws * np.array(sh) + wh * np.array(hi)
    # saturação um pouco menor fora da pele (pele: R>G>B e matiz laranja)
    r, g, b = y[:, 0], y[:, 1], y[:, 2]
    skin = ((r > g) & (g > b) & ((r - b) > 0.02)).astype(float)[:, None]
    s = sat + (1 - sat) * skin
    return np.clip(Y + (y - Y) * s, 0, 1)

TOE = curve([(0, 0), (0.06, 0.018), (0.12, 0.075), (0.25, 0.215), (0.50, 0.49), (0.80, 0.80), (1, 1)])   # só desce o preto do 2383
PFE_OFF = -0.70                            # 2383 recebe ~0,7 stop a menos para o meio-tom bater com o Leica
VARIANTS = {
    "V1": lambda P, e: DENSE(leica(P, e)),
    "V2": lambda P, e, g=(1.0, 1.0, 1.0): DENSE(0.5 * leica(P, e, g) + 0.5 * pfe(P, e + PFE_OFF, g)),
    "V3": lambda P, e: split_tone(DENSE(leica(P, e)), sh=(-0.030, 0.006, 0.035), hi=(0.030, 0.008, -0.025), sat=0.88),
    "V4": lambda P, e: TOE(pfe(P, e + PFE_OFF)),
}
EXPO = {"A": -0.25, "B": -0.40}           # B só ~0,15 stop abaixo da A (pele medida no log)

def build(v, cam):
    g = np.linspace(0, 1, N); B, G, R = np.meshgrid(g, g, g, indexing="ij")
    P = np.stack([R, G, B], -1).reshape(-1, 3)
    y = VARIANTS[v](P, EXPO[cam], GAINS[cam]) if v == "V2" else VARIANTS[v](P, EXPO[cam])
    out = f"v2/L_{v}_{cam}.cube"
    with open(out, "w") as o:
        o.write(f'TITLE "Looks v2 {v} CAM {cam} ({EXPO[cam]:+.2f} stop)"\nLUT_3D_SIZE {N}\n' + "\n".join(f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in y) + "\n")
    return out

if __name__ == "__main__":
    for v in (sys.argv[1:] or VARIANTS):
        for cam in "AB":
            print(build(v, cam))
