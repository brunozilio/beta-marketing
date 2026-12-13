"""fixed skin masks (from the technical CST image) per frame/camera, so every look is measured on the SAME pixels;
hue in both metrics used before: Oklab h (Rickson: natural 49-55) and YCbCr atan2(Cr,Cb) (Shannon: ~108-114 ok, 118-122 read orange)"""
import os, sys, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks as K
from measure import SKIN, region
HERE = os.path.dirname(os.path.abspath(__file__))
_m = {}
def mask(key, cam):
    if (key, cam) not in _m:
        P = K.load16(os.path.join(HERE, "src", f"{key}_{cam}.png"))
        _m[(key, cam)] = K.skin_mask(K.cst(region(P, SKIN[key][cam])))
    return _m[(key, cam)]
def skin_stats(D, key, cam):
    """D: full-frame display image (RGB 0..1). returns face luma (median of the 20-85% band), Oklab h/C, YCbCr hue"""
    px = region(D, SKIN[key][cam])[mask(key, cam)]
    y = px @ K.Y709; lo, hi = np.percentile(y, [20, 85]); k = (y >= lo) & (y <= hi)
    med = np.median(px[k], 0)
    l, C, h = K.lch(K.oklab(K.from_709(med)))
    Yp = med @ K.Y709; cb = (med[2] - Yp) / 1.8556; cr = (med[0] - Yp) / 1.5748
    return float(np.median(y[k])), float(h), float(C), float(np.degrees(np.arctan2(cr, cb)) % 360)
