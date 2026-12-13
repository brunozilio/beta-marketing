"""Ana Gusmão / Pastor look builder. Source: Sony FX3 (CAM A, wide, manual lens) + FX3A (CAM B, tight,
70-200 GM), both XAVC HS 4:2:2 10-bit S-Log3 / S-Gamut3.Cine, church interior (white/grey walls, red chairs).

Input convention = what Resolve (and ffmpeg with in_range=tv:out_range=pc, in_color_matrix=bt709) feeds a LUT:
P = (code - 64) / 876 per channel. Decoded here with the TRUE S-Log3 curve (code = 64 + 876 P)."""
import os, sys, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# pasta de LUTs do Resolve (Windows / macOS / Linux); RESOLVE_LUT_DIR sobrepõe
LUTDIR = os.environ.get("RESOLVE_LUT_DIR") or {
    "win32": r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT",
    "darwin": "/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT"}.get(sys.platform, "/opt/resolve/LUT")
# o CST do Resolve (S-Log3/SG3C -> Rec.709, tone mapped) exportado como cubo fica ao lado deste arquivo; CST_CUBE sobrepõe
CST_CUBE = os.environ.get("CST_CUBE", os.path.join(HERE, "cst_slog3_sg3c_to_709.cube"))
PFE_CUBE = os.path.join(LUTDIR, "Film Looks", "Rec709 Kodak 2383 D65.cube")
LEICA_CUBE = os.path.join(LUTDIR, "Leica", "Leica L-Log to Rec.709 Gamma 2.4.cube")
Y709 = np.array([0.2126, 0.7152, 0.0722])

# ------------------------------------------------------------------ S-Log3 / gamut
def slog3_to_lin(P):
    c = 64.0 + 876.0 * np.asarray(P, np.float64)
    return np.where(c >= 171.2102946929, (10 ** ((c - 420) / 261.5)) * 0.19 - 0.01, (c - 95) * 0.01125 / (171.2102946929 - 95))

def lin_to_slog3(L):
    L = np.asarray(L, np.float64)
    c = np.where(L >= 0.01125, 420 + np.log10(np.maximum(L + 0.01, 1e-9) / 0.19) * 261.5, L * (171.2102946929 - 95) / 0.01125 + 95)
    return (c - 64.0) / 876.0

def _rgb2xyz(p, w=(0.3127, 0.3290)):
    P = np.array([[x / y, 1, (1 - x - y) / y] for x, y in p]).T
    W = np.array([w[0] / w[1], 1, (1 - w[0] - w[1]) / w[1]])
    return P * np.linalg.solve(P, W)

SG3C = _rgb2xyz([(0.766, 0.275), (0.225, 0.800), (0.089, -0.087)])
R709 = _rgb2xyz([(0.64, 0.33), (0.30, 0.60), (0.15, 0.06)])
M_SG3C_709 = np.linalg.solve(R709, SG3C)            # S-Gamut3.Cine linear -> Rec.709 linear

def to_lin709(P):
    """camera P -> scene linear, Rec.709 primaries"""
    return slog3_to_lin(P) @ M_SG3C_709.T

def to_709(L):
    L = np.maximum(np.asarray(L, np.float64), 0)
    return np.where(L < 0.018, 4.5 * L, 1.099 * np.power(np.maximum(L, 0.018), 0.45) - 0.099)

def from_709(D):
    D = np.asarray(D, np.float64)
    return np.where(D < 0.081, D / 4.5, ((np.maximum(D, 0.081) + 0.099) / 1.099) ** (1 / 0.45))

# ------------------------------------------------------------------ cubes
_cubes = {}
def cube(path):
    if path not in _cubes:
        if not os.path.exists(path):
            raise SystemExit(f"Falta o cubo {path}. CST: exporte do Resolve o Color Space Transform S-Log3/S-Gamut3.Cine -> "
                             f"Rec.709 (tone mapping) como .cube nesta pasta ou aponte CST_CUBE; LUTs do Resolve: aponte RESOLVE_LUT_DIR.")
        rows = [l.split() for l in open(path) if l.strip() and l.strip()[0] in "0123456789-."]
        n = round(len(rows) ** (1 / 3))
        _cubes[path] = (n, np.array(rows, np.float64)[:, :3].reshape(n, n, n, 3))   # [b][g][r]
    return _cubes[path]

def sample(path, x):
    """trilinear lookup, x in [0,1] (..., 3) rgb"""
    n, T = cube(path)
    x = np.clip(np.asarray(x, np.float64), 0, 1) * (n - 1)
    i0 = np.minimum(np.floor(x).astype(int), n - 2); f = x - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]; fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    out = 0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                out = out + w * T[b0 + db, g0 + dg, r0 + dr]
    return out

def cst(P):
    """DaVinci's S-Log3/SG3C -> Rec.709 CST (tone mapped), baked from Resolve"""
    return sample(CST_CUBE, P)

# ------------------------------------------------------------------ io
def load16(p, size=None):
    import cv2
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float64) / 65535.0
    if size:
        im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    return im

def skin_mask(D):
    """YCrCb skin mask on a display (709) image in [0,1]"""
    import cv2
    ycc = cv2.cvtColor((np.clip(D, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    return (ycc[..., 1] >= 136) & (ycc[..., 1] <= 175) & (ycc[..., 2] >= 85) & (ycc[..., 2] <= 125) & (ycc[..., 0] > 45) & (ycc[..., 0] < 240)

# ------------------------------------------------------------------ creative building blocks (V2 / Rickson / Shannon)
from scipy.interpolate import PchipInterpolator

def curve(pts):
    xs, ys = zip(*pts); f = PchipInterpolator(xs, ys)
    return lambda v: np.clip(f(np.clip(v, 0, 1)), 0, 1)

def cineon(L):
    return (685 + 300 * np.log10(np.maximum(L, 0) * (1 - 0.0108) + 0.0108)) / 1023

def film2383(L709, stops):
    return sample(PFE_CUBE, cineon(np.maximum(L709, 0) * 2 ** stops))

def leica(P):
    return sample(LEICA_CUBE, P)

def filmic(L, black=0.0035, contrast=1.08, pivot=0.18):
    """log-space contrast around 18% grey + soft toe; only a guard roll-off near 1.0 per channel"""
    x = np.log2(np.maximum(L, 1e-6) / pivot) * contrast
    y = np.maximum(pivot * np.power(2.0, x) - black, 0) / (1 - black)
    d = to_709(y)
    k, top = 0.90, 0.995
    return np.where(d > k, k + (top - k) * (1 - np.exp(-np.maximum(d - k, 0) / (top - k))), d)

def luma_shoulder(D, knee, top):
    """compress the top on LUMA and scale RGB by the ratio (hue/saturation hold; never per channel: Shannon Hay)"""
    y = np.maximum(D @ Y709, 1e-6)
    y2 = np.where(y > knee, knee + (top - knee) * (1 - np.exp(-np.maximum(y - knee, 0) / (top - knee))), y)
    return D * (y2 / y)[..., None]

def luma_toe(D, a, end=0.30):
    if not a:
        return D
    y = np.maximum(D @ Y709, 1e-6)
    y2 = np.where(y < end, y * (1 - a * (1 - y / end) ** 2), y)
    return D * (y2 / y)[..., None]

# Oklab (skin hue checks and saturation shaping)
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
_M1i, _M2i = np.linalg.inv(_M1), np.linalg.inv(_M2)

def oklab(L):
    return np.cbrt(np.maximum(L, 0) @ _M1.T) @ _M2.T

def oklab_inv(o):
    return np.power(o @ _M2i.T, 3) @ _M1i.T

def lch(o):
    return o[..., 0], np.hypot(o[..., 1], o[..., 2]), np.degrees(np.arctan2(o[..., 2], o[..., 1])) % 360

def from_lch(l, C, h):
    r = np.radians(h)
    return np.stack([l, C * np.cos(r), C * np.sin(r)], -1)

def sat_shape(D, amount=1.0, hi_comp=0.2, knee=0.08):
    L = from_709(np.clip(D, 0, 1)); l, C, h = lch(oklab(L))
    C2 = C * amount
    C2 = np.where(C2 > knee, knee + (C2 - knee) * (1 - hi_comp), C2)
    return to_709(np.clip(oklab_inv(from_lch(l, C2, h)), 0, None))

def skin_pull(L, target=50.0, center=45.0, width=24.0, amount=1.0, cmax=0.075):
    """nudge skin hues toward `target` (Oklab deg); chroma-limited so lips/red chairs don't move (Rickson: lips went orange)"""
    o = oklab(L); l, C, h = lch(o)
    d = ((target - h + 180) % 360) - 180
    dc = ((h - center + 180) % 360) - 180
    w = np.clip(1 - (np.abs(dc) / width) ** 2, 0, 1) * np.clip((C - 0.012) / 0.02, 0, 1) * np.clip((cmax - C) / 0.012, 0, 1)
    return oklab_inv(from_lch(l, C, h + amount * w * d))

def tint(D, lift=(0, 0, 0), gain=(1, 1, 1)):
    D = np.clip(D, 0, 1)
    return np.clip(D + (1 - D) ** 2 * np.array(lift) + D * D * (np.array(gain) - 1), 0, 1)

def skin_hue_display(D, target=29.0, center=18.0, width=22.0, amount=0.85, c_lo=0.012, c_hi=0.075):
    """after the look: rotate skin hues (Oklab) toward `target` on the display image. The 2383/Leica print paths push
    skin to magenta-red (YCbCr hue ~102 here); ~29 deg Oklab = ~109-110 YCbCr (Shannon Hay approved 108-114, >118 orange).
    Chroma-limited so the red chairs (C > 0.1) and lips don't move."""
    L = from_709(np.clip(D, 0, 1)); o = oklab(L); l, C, h = lch(o)
    dc = ((h - center + 180) % 360) - 180
    w = np.clip(1 - (np.abs(dc) / width) ** 2, 0, 1) * np.clip((C - c_lo) / 0.012, 0, 1) * np.clip((c_hi - C) / 0.015, 0, 1)
    d = ((target - h + 180) % 360) - 180
    return np.clip(to_709(np.maximum(oklab_inv(from_lch(l, C, h + amount * w * d)), 0)), 0, 1)
