"""Look options on synced A|B frames (+ the finish.py glow/halation/grain on the stills). Exposure per person x camera is
SOLVED so the face lands on its target after the look (B = A's face level: matched cuts)."""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K
from measure import SKIN, region

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stills"); os.makedirs(OUT, exist_ok=True)
# CAM B white balance (camera/lens, measured on skin + polo + walls): B is warmer and less blue than A
WB = {"A": np.array([1.0, 1.0, 1.0]), "B": np.array([1 / 1.04, 1.0, 1 / 0.93])}
COOL = np.array([0.995, 1.0, 1.005])      # both cameras a touch cooler (SEP lesson: "mais frias")
# green tint per person: the church LEDs leave neutrals magenta (G 3-8% low on the walls) and the skin reads pink/magenta
# (YCbCr hue 98-104 vs 108-114 approved on Shannon Hay; >118 read orange). Ana's corner is more magenta than the pastor's.
TINT = {"Pastor": np.array([1.0, 1.04, 1.0]), "Ana": np.array([1.0, 1.06, 1.0])}
TARGET = {"Pastor": 0.455, "Ana": 0.495}   # face median display luma BEFORE the finish (+~0.025 after glow): ~0.48 / ~0.52
PFE_OFF = -0.70
DENSE_TOE = K.curve([(0, 0), (0.05, 0.012), (0.10, 0.045), (0.18, 0.125), (0.28, 0.245), (0.40, 0.39), (0.55, 0.548), (1, 1)])

WHO_NOW = ["Pastor"]   # set by the caller (per-person tint)

def gains(cam, e, who=None):
    return WB[cam] * TINT[who or WHO_NOW[0]] * COOL * 2 ** e

def cam_lin(P, cam, e, who=None):
    """camera P -> scene linear 709 with WB (B), green tint (per person), a slight cool, and exposure e (stops)"""
    L = K.slog3_to_lin(P) @ K.M_SG3C_709.T
    return np.maximum(L * gains(cam, e, who), 0)

def cam_P(P, cam, e, who=None):
    """same correction expressed back in S-Log3 camera space (for the Leica LUT, which reads the log image)"""
    lin_cam = K.slog3_to_lin(P)
    g709 = gains(cam, e, who)
    Mcam = np.linalg.inv(K.M_SG3C_709) @ np.diag(g709) @ K.M_SG3C_709      # the 709-space gains, in camera space
    return K.lin_to_slog3(np.maximum(lin_cam @ Mcam.T, -0.005))

def look_v2(P, cam, e):
    """1 · SEP V2 (approved on & Crystal): 50% Leica + 50% Kodak 2383 (-0.7 stop), dense toe, luma shoulder"""
    D = 0.5 * K.leica(cam_P(P, cam, e)) + 0.5 * K.film2383(cam_lin(P, cam, e), PFE_OFF)
    D = K.sat_shape(DENSE_TOE(D), 0.97, 0.30, 0.085)     # the red chairs go neon in the 2383 path: compress high chroma
    return K.skin_hue_display(K.luma_shoulder(D, 0.66, 0.905))

def look_film(P, cam, e):
    """2 · Película (Rickson/Shannon family): filmic base + Kodak 2383 65%, saturation shaping, split tone, luma shoulder"""
    L = cam_lin(P, cam, e)
    D = 0.35 * K.filmic(L, contrast=1.08) + 0.65 * K.film2383(L, -0.45)
    D = K.sat_shape(D, 0.97, 0.22)
    D = K.tint(D, lift=(0.0, 0.002, 0.004), gain=(1.01, 1.0, 0.985))   # v1 teal lift turned the walls blue
    D = K.luma_shoulder(np.clip(D, 0, 1), 0.70, 0.895)
    return K.skin_hue_display(K.luma_toe(D, 0.35))

def look_cst(P, cam, e):
    """0 · só conversão técnica (DaVinci CST), para referência"""
    return K.cst(cam_P(P, cam, e))

LOOKS = {"0_cst": look_cst, "1_sep_v2": look_v2, "2_pelicula": look_film}

def skin_px(key, cam):
    P = region(K.load16(os.path.join(HERE, "src", f"{key}_{cam}.png")), SKIN[key][cam])
    m = K.skin_mask(K.cst(P))
    return P[m]

def face_level(fn, px, cam, e):
    D = fn(px, cam, e); y = D @ K.Y709
    lo, hi = np.percentile(y, [20, 85]); return float(np.median(y[(y >= lo) & (y <= hi)]))

def solve(fn, px, cam, target):
    lo, hi = -2.0, 2.0
    for _ in range(30):
        m = (lo + hi) / 2
        if face_level(fn, px, cam, m) < target: lo = m
        else: hi = m
    return round((lo + hi) / 2, 3)

KEYS = {"Pastor": ["T01_300", "T01_700", "T01_1100", "T02_400", "T02_620"], "Ana": ["T05_250", "T05_600", "T05_900"]}
WHO = {k[:3]: w for w, ks in KEYS.items() for k in ks}   # take -> person (used by stills.py)
if __name__ == "__main__":
    names = sys.argv[1:] or list(LOOKS)
    expo = {}
    for name in names:
        fn = LOOKS[name]; expo[name] = {}
        for who, keys in KEYS.items():
            WHO_NOW[0] = who
            pxA = np.concatenate([skin_px(k, "A") for k in keys]); pxB = np.concatenate([skin_px(k, "B") for k in keys])
            eA = solve(fn, pxA, "A", TARGET[who])
            eB = solve(fn, pxB, "B", face_level(fn, pxA, "A", eA))
            expo[name][who] = {"A": eA, "B": eB}
            print(f"{name:11s} {who:6s} exposure A {eA:+.2f}  B {eB:+.2f} stop  (face {face_level(fn, pxA, 'A', eA):.3f} / {face_level(fn, pxB, 'B', eB):.3f})", flush=True)
    json.dump(expo, open(os.path.join(HERE, "opts_expo.json"), "w"), indent=1)
