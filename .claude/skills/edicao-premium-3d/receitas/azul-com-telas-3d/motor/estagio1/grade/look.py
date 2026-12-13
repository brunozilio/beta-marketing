"""Look builder. base = exposure (scene linear) -> DaVinci CST S-Log3/SG3C -> Rec.709.
Creative LUTs are mixed like Resolve serial nodes at partial Key Output Gain: X = (1-w)*X + w*LUT(X).
Print-film LUTs (2383 / 3513) are fed Cineon from scene-linear 709, calibrated so the face keeps the base level
(the blend changes contrast/colour, not exposure). Leica L-Log->709 is fed the S-Log3 signal (+offset, calibrated)."""
import numpy as np
from common import *

STOPS = {"couch_beige": -0.9, "couch_pink": -0.8, "counter_pink": -0.4}
SETUP_OF = {c: "couch_beige" for c in ["9046", "9047", "9048", "9049", "9050", "9051", "9052", "9053"]}
SETUP_OF["9054"] = "couch_pink"
SETUP_OF.update({c: "counter_pink" for c in ["9055", "9056", "9057", "9058", "9059", "9060", "9061", "9062", "9063"]})

def base(P, setup):
    return cst(expose(P, STOPS[setup]))

def film(P, setup, cube, fstops):
    L = lin709(expose(P, STOPS[setup]))
    return LK.sample(cube, LK.cineon(np.maximum(L, 0) * 2 ** fstops))

def leica(P, setup, offs):
    return LK.sample(LEICA, np.clip(expose(P, STOPS[setup] + offs), 0, 1))

def rec709_lut(D, cube):
    return LK.sample(cube, np.clip(D, 0, 1))

# calibration (filled by calibrate()): extra stops for each film/leica path per setup so the face matches the base
CAL = {}

def calibrate(P, m, setup):
    """solve the exposure offset of each creative path so its face median luma = base face luma"""
    b = np.median(luma(base(P[m], setup)))
    out = {}
    for key, fn in (("2383", lambda s: film(P[m], setup, K2383, s)), ("3513", lambda s: film(P[m], setup, F3513, s)),
                    ("leica", lambda s: leica(P[m], setup, s))):
        lo, hi = -3.0, 3.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if np.median(luma(fn(mid))) < b: lo = mid
            else: hi = mid
        out[key] = round((lo + hi) / 2, 3)
    return out

OPTIONS = {
    # name: list of serial nodes (kind, strength)
    "A": [("2383", 0.20)],
    "B": [("2383", 0.20), ("cream", 0.20)],
    "C": [("3513", 0.20), ("cream", 0.20)],
    "D": [("leica", 0.20), ("2383", 0.20)],
}
LABEL = {"A": "A · Kodak 2383 20%", "B": "B · Kodak 2383 20% + La Crème 20%",
         "C": "C · Fuji 3513 20% + La Crème 20%", "D": "D · Leica 20% + Kodak 2383 20%"}

def contrast(D, c, pivot=0.5):
    """Resolve-like S-curve contrast per channel: logistic slope x c around the pivot (0->0, 1->1, no hard clip)"""
    D = np.clip(D, 1e-5, 1 - 1e-5)
    lp = np.log(pivot / (1 - pivot))
    L = lp + (np.log(D / (1 - D)) - lp) * c
    return 1 / (1 + np.exp(-L))

def apply(P, setup, nodes, cal):
    X = base(P, setup)
    for kind, w in nodes:
        if kind == "2383":
            # print emulation of the CURRENT image: go back to linear from the display image is lossy, so the film
            # node is computed from the source signal and mixed in (same as a parallel node fed by the CST input)
            Y = film(P, setup, K2383, cal["2383"])
        elif kind == "3513":
            Y = film(P, setup, F3513, cal["3513"])
        elif kind == "leica":
            Y = leica(P, setup, cal["leica"])
        elif kind == "cream":
            Y = rec709_lut(X, CREAM)
        elif kind == "mint":
            Y = rec709_lut(X, MINT)
        elif kind == "contrast":
            X = contrast(X, w); continue
        X = mix(X, Y, w)
    return np.clip(X, 0, 1)
