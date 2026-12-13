"""Gabriel Scarabelli (FX30 CAM A frontal + FX3 CAM B 3/4, S-Log3) and the interviewee "Entrevistada" (FX30 CAM A only, Premiere H.264 export of
the S-Log3; her "B" is a punch-in of the same file). Look options on synced frames (+ the finish.py glow/grain on the
stills). Exposure per person x camera is SOLVED so the face lands on its target after the look (B = A's face level)."""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K
from measure import SKIN, region

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stills"); os.makedirs(OUT, exist_ok=True)
# white balance per person x camera, linear Rec.709 gains (measured, measure.py / measure_anchors.py):
#  Gabriel CAM B (FX3) is bluer than CAM A: skin B/G x1.136, R/G x0.976; white wall B/G x1.052, R/G x1.017 -> R x1.01, B x0.90
#  Entrevistada's room is magenta-pink: white wall R/G 1.218, B/G 1.072, G 12.6% under (R+B)/2 (Ana's church was 3-8%).
#  Neutralise most of it (wall -> R/G ~1.04, B/G ~0.99, a warm white): R x0.855, B x0.925.
WB = {"Gabriel": {"A": np.array([1.0, 1.0, 1.0]), "B": np.array([1.01, 1.0, 0.90])},
      "Entrevistada": {"A": np.array([0.855, 1.0, 0.925]), "B": np.array([0.855, 1.0, 0.925])}}
COOL = np.array([0.995, 1.0, 1.005])      # both a touch cooler (SEP lesson: "mais frias")
TARGET = {"Gabriel": 0.49, "Entrevistada": 0.43}   # face median display luma BEFORE the finish (+~0.025 after glow)
PFE_OFF = -0.70
DENSE_TOE = K.curve([(0, 0), (0.05, 0.012), (0.10, 0.045), (0.18, 0.125), (0.28, 0.245), (0.40, 0.39), (0.55, 0.548), (1, 1)])

WHO_NOW = ["Gabriel"]   # set by the caller (per-person white balance)

def gains(cam, e, who=None):
    return WB[who or WHO_NOW[0]][cam] * COOL * 2 ** e

def cam_lin(P, cam, e, who=None):
    """camera P -> scene linear 709 with the per person x camera white balance, a slight cool, and exposure e (stops)"""
    L = K.slog3_to_lin(P) @ K.M_SG3C_709.T
    return np.maximum(L * gains(cam, e, who), 0)

def cam_P(P, cam, e, who=None):
    """same correction expressed back in S-Log3 camera space (for the Leica LUT, which reads the log image)"""
    lin_cam = K.slog3_to_lin(P)
    g709 = gains(cam, e, who)
    Mcam = np.linalg.inv(K.M_SG3C_709) @ np.diag(g709) @ K.M_SG3C_709      # the 709-space gains, in camera space
    return K.lin_to_slog3(np.maximum(lin_cam @ Mcam.T, -0.005))

def look_v2(P, cam, e):
    """1 · SEP V2 (approved on & Crystal and Ana Gusmão): 50% Leica + 50% Kodak 2383 (-0.7 stop), dense toe,
    high-chroma compression, luma shoulder, skin hue to ~29 Oklab"""
    D = 0.5 * K.leica(cam_P(P, cam, e)) + 0.5 * K.film2383(cam_lin(P, cam, e), PFE_OFF)
    D = K.sat_shape(DENSE_TOE(D), 0.97, 0.30, 0.085)
    return K.skin_hue_display(K.luma_shoulder(D, 0.66, 0.905))

def look_film(P, cam, e):
    """2 · Película (Rickson/Shannon family): filmic base + Kodak 2383 65%, saturation shaping, split tone, luma shoulder"""
    L = cam_lin(P, cam, e)
    D = 0.35 * K.filmic(L, contrast=1.08) + 0.65 * K.film2383(L, -0.45)
    D = K.sat_shape(D, 0.97, 0.22)
    D = K.tint(D, lift=(0.0, 0.002, 0.004), gain=(1.01, 1.0, 0.985))
    D = K.luma_shoulder(np.clip(D, 0, 1), 0.70, 0.895)
    return K.skin_hue_display(K.luma_toe(D, 0.35))

def look_cst(P, cam, e):
    """0 · só conversão técnica (DaVinci CST) com o balanço de branco, para referência"""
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
    lo, hi = -2.5, 2.5
    for _ in range(30):
        m = (lo + hi) / 2
        if face_level(fn, px, cam, m) < target: lo = m
        else: hi = m
    return round((lo + hi) / 2, 3)

KEYS = {"Gabriel": ["T04_150", "T04_300", "T05_200", "T05_600", "T05_1000"], "Entrevistada": ["T01_420", "T01_950", "T02_300", "T02_900", "T03_300"]}
if __name__ == "__main__":
    names = sys.argv[1:] or list(LOOKS)
    path = os.path.join(HERE, "opts_expo.json")
    expo = json.load(open(path)) if os.path.exists(path) else {}
    for name in names:
        fn = LOOKS[name]; expo[name] = {}
        for who, keys in KEYS.items():
            WHO_NOW[0] = who
            pxA = np.concatenate([skin_px(k, "A") for k in keys])
            eA = solve(fn, pxA, "A", TARGET[who])
            if all("B" in SKIN[k] for k in keys):
                pxB = np.concatenate([skin_px(k, "B") for k in keys])
                eB = solve(fn, pxB, "B", face_level(fn, pxA, "A", eA)); fB = face_level(fn, pxB, "B", eB)
            else:
                eB, fB = eA, float("nan")          # single camera: the punch-in uses A's grade
            expo[name][who] = {"A": eA, "B": eB}
            print(f"{name:11s} {who:6s} exposure A {eA:+.2f}  B {eB:+.2f} stop  (face {face_level(fn, pxA, 'A', eA):.3f} / {fB:.3f})", flush=True)
    json.dump(expo, open(path, "w"), indent=1)
