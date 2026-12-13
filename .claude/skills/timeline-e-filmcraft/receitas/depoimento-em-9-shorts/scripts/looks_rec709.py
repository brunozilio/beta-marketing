"""Rickson Amorim look builder (Rec.709 a6500 source, 2019). Everything here is per-pixel, so it bakes into a 65^3 .cube
per camera; glow / halation / grain are spatial and live in finish (ffmpeg) -- see finish chain in stills.py.

Chain per camera:  display 709 -> linear -> per-channel lift/gamma/gain fitted on anchors (blouse, couch, skin) so both
cameras land on the SAME targets (A is flat, blue-magenta, lifted blacks; B is contrasty and ~1 stop darker on faces)
-> skin hue pulled toward TARGET_H in Oklab (localized, chroma-weighted) -> creative look (filmic curve + Kodak 2383 print
emulation at partial strength + saturation shaping) -> display 709.
"""
import numpy as np, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# pasta de LUTs do Resolve (Windows / macOS / Linux); RESOLVE_LUT_DIR sobrepõe
PFE_CUBE = os.path.join(os.environ.get("RESOLVE_LUT_DIR") or {
    "win32": r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT",
    "darwin": "/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT"}.get(sys.platform, "/opt/resolve/LUT"),
                        "Film Looks", "Rec709 Kodak 2383 D65.cube")

# ---------------------------------------------------------------- colour maths
def to_lin(x):
    x = np.asarray(x, np.float64)
    return np.where(x < 0.081, x / 4.5, ((np.maximum(x, 0.081) + 0.099) / 1.099) ** (1 / 0.45))

def to_709(L):
    L = np.maximum(np.asarray(L, np.float64), 0)
    return np.where(L < 0.018, 4.5 * L, 1.099 * np.power(np.maximum(L, 0.018), 0.45) - 0.099)

M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
M1i, M2i = np.linalg.inv(M1), np.linalg.inv(M2)

def oklab(L):
    return np.cbrt(np.maximum(L, 0) @ M1.T) @ M2.T

def oklab_inv(o):
    return (np.power(o @ M2i.T, 3)) @ M1i.T

def lch(o):
    return o[..., 0], np.hypot(o[..., 1], o[..., 2]), np.degrees(np.arctan2(o[..., 2], o[..., 1])) % 360

def from_lch(L, C, h):
    r = np.radians(h)
    return np.stack([L, C * np.cos(r), C * np.sin(r)], -1)

# ---------------------------------------------------------------- targets (Oklab L, C, h)
T_BLOUSE = (0.245, 0.030, 305.0)
T_COUCH = (0.520, 0.000, 0.0)
T_SKIN = (0.595, 0.052, 48.0)      # natural skin 49-55 deg; A was 11-22 (magenta), B 34-43 (ruddy)
TARGET_H = 48.0

def target_lin(t):
    return oklab_inv(from_lch(np.array(t[0]), np.array(t[1]), np.array(t[2])))

Y709 = np.array([0.2126, 0.7152, 0.0722])
T_SHIRT = (0.560, 0.092, 242.0)   # turquoise shirt: keep hue, a bit less loud than B (0.10)
CAL = ["T02_70", "T05_280", "T09_40"]

def crude_skin(img):
    """raw linear skin luminance of a 1080p display-RGB frame (YCrCb mask in the faces' band); the per-shot exposure trim
    and the fit's normalisation both use this, so they agree"""
    import cv2
    reg = img[150:550, 700:1700]
    ycc = cv2.cvtColor((np.clip(reg, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    m = (ycc[..., 1] > 140) & (ycc[..., 1] < 180) & (ycc[..., 2] > 80) & (ycc[..., 2] < 125) & (ycc[..., 0] > 70) & (ycc[..., 0] < 235)
    return float(np.median(to_lin(reg[m]) @ Y709))

def darkest(img, q=0.5):
    L = to_lin(img.reshape(-1, 3)); Y = L @ Y709
    return L[Y <= np.percentile(Y, q)].mean(0)

def regions(meas, key, cam):
    d = meas[key][cam]
    out = {r: to_lin(np.array(d[r]["rgb"])) for r in ["R", "Bi", "couch", "shirt", "blouse"]}
    if key == "T09_40" and cam == "B":
        out.pop("couch")               # that box sits in window light on B
    return out

def fit_camera(meas, cam, frames, lam=0.15, flare_ref=None):
    """frames: {key: 1080p display image} of the calibration frames for this camera.
    1) exposure normalisation per frame: n_k = ref / crude_skin (ref = geometric mean) -> the per-shot trim in production
    2) flare (veiling glare, CAM A looks into the windows: lifted, bluish blacks that scale with exposure) removed AFTER
       normalisation, so it is a constant: f = darkest_A - darkest_B (normalised)
    3) 3x3 matrix (linear) mapping the anchors onto the targets; couch neutral weighted; ridge toward the couch WB
    4) exposure gain so the average skin lands on the target"""
    sk = {k: crude_skin(frames[k]) for k in CAL}
    ref = float(np.exp(np.mean(np.log(list(sk.values())))))
    n = {k: ref / sk[k] for k in CAL}
    dk = np.mean([darkest(frames[k]) * n[k] for k in CAL], 0)
    f = np.zeros(3) if flare_ref is None else np.maximum(dk - flare_ref, 0) * 0.92
    tgt = {"R": target_lin(T_SKIN), "Bi": target_lin(T_SKIN), "couch": target_lin(T_COUCH), "shirt": target_lin(T_SHIRT), "blouse": target_lin(T_BLOUSE)}
    w = {"R": 2.0, "Bi": 2.0, "couch": 3.0, "shirt": 0.7, "blouse": 0.5}
    X, Y, W, skins = [], [], [], []
    for k in CAL:
        reg = {r: np.maximum(v * n[k] - f, 1e-5) for r, v in regions(meas, k, cam).items()}
        s = tgt["R"] @ Y709 / (0.5 * (reg["R"] + reg["Bi"]) @ Y709)   # colour fit is exposure-free
        skins.append(0.5 * (reg["R"] + reg["Bi"]))
        for r, v in reg.items():
            X.append(v * s); Y.append(tgt[r]); W.append(w[r] / max(tgt[r] @ Y709, 1e-3))
    X, Y, W = np.array(X), np.array(Y), np.array(W)
    cn = np.mean([np.maximum(regions(meas, k, cam)["couch"] * n[k] - f, 1e-5) for k in CAL if "couch" in regions(meas, k, cam)], 0)
    D = np.diag((cn @ Y709) / cn)
    M = np.zeros((3, 3))
    for c in range(3):
        A = X * np.sqrt(W)[:, None]; y = Y[:, c] * np.sqrt(W)
        M[c] = np.linalg.solve(A.T @ A + lam * np.eye(3), A.T @ y + lam * D[c])
    e = (tgt["R"] @ Y709) / np.mean([M @ v @ Y709 for v in skins])
    return dict(ref=ref, f=f.tolist(), M=M.tolist(), e=float(e), darkest=dk.tolist())

def trim_of(img, prm):
    """exposure trim (stops, 0.1 steps) that brings this shot's skin to the camera reference"""
    return float(np.clip(np.round(np.log2(prm["ref"] / crude_skin(img)) * 10) / 10, -1.2, 1.2))

BANDS = {   # per-camera Oklab band tweaks after the matrix: (centre h, half-width, hue target or None, chroma x)
    "A": [(285.0, 32.0, 315.0, 0.62),      # blouse: A renders it blue-violet and louder than B (h 273-295, C .04-.06)
          (240.0, 22.0, None, 1.06)],      # turquoise shirt: A a bit duller than B
    "B": [(240.0, 22.0, None, 0.88)],      # turquoise shirt: B louder (C .10)
}

def bands(L, cam):
    o = oklab(L); l, C, h = lch(o)
    for (c0, wd, ht, cm) in BANDS.get(cam, []):
        d = np.abs(((h - c0 + 180) % 360) - 180)
        w = np.clip(1 - (d / wd) ** 2, 0, 1) * np.clip((C - 0.008) / 0.012, 0, 1)
        if ht is not None:
            h = h + w * (((ht - h + 180) % 360) - 180)
        C = C * (1 + w * (cm - 1))
    return oklab_inv(from_lch(l, C, h))

def apply_primary(L, prm, trim=0.0, cam=None):
    M = np.array(prm["M"])
    x = np.maximum(L * 2 ** trim - np.array(prm["f"]), 0)
    y = prm["e"] * (x @ M.T)
    return bands(y, cam) if cam else y

# ---------------------------------------------------------------- skin hue pull (Oklab, localized)
def skin_pull(L, amount=1.0, target=TARGET_H, center=40.0, width=22.0):
    """small residual pull of skin hues toward target (the matrix already lands skin near it). Weighted by chroma so
    neutrals, lips (C ~0.075: they went orange with a wide pull), the turquoise shirt and the grass don't move"""
    o = oklab(L); l, C, h = lch(o)
    d = ((target - h + 180) % 360) - 180
    dc = ((h - center + 180) % 360) - 180
    w = np.clip(1 - (np.abs(dc) / width) ** 2, 0, 1)
    w *= np.clip((C - 0.012) / 0.02, 0, 1) * np.clip((0.068 - C) / 0.012, 0, 1)
    return oklab_inv(from_lch(l, C, h + amount * w * d))

# ---------------------------------------------------------------- creative look
_pfe = None
def pfe_cube():
    global _pfe
    if _pfe is None:
        rows = [l.split() for l in open(PFE_CUBE) if l.strip() and l.strip()[0] in "0123456789-."]
        n = round(len(rows) ** (1 / 3))
        _pfe = (n, np.array(rows, np.float64).reshape(n, n, n, 3))   # [b][g][r] order in .cube (r fastest)
    return _pfe

def trilinear(cube, x):
    n, T = cube
    x = np.clip(x, 0, 1) * (n - 1)
    i0 = np.floor(x).astype(int); i0 = np.minimum(i0, n - 2); f = x - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]; fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    c = 0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                c = c + w * T[b0 + db, g0 + dg, r0 + dr]
    return c

def cineon(L):
    return (685 + 300 * np.log10(np.maximum(L, 0) * (1 - 0.0108) + 0.0108)) / 1023

def film(L, stops=0.0):
    return trilinear(pfe_cube(), cineon(L * 2 ** stops))

def filmic(L, black=0.0035, contrast=1.08, pivot=0.18):
    """clean display rendering: log-space contrast around 18% grey + soft toe; only a guard roll-off near 1.0 per channel
    (the real highlight shoulder is luma_shoulder, which keeps hue and saturation)"""
    x = np.log2(np.maximum(L, 1e-6) / pivot) * contrast
    y = pivot * np.power(2.0, x)
    y = np.maximum(y - black, 0) / (1 - black)
    d = to_709(y)
    k, top = 0.90, 0.995
    over = np.maximum(d - k, 0)
    return np.where(d > k, k + (top - k) * (1 - np.exp(-over / (top - k))), d)

SHOULDER = {"A": (0.72, 0.885), "B": (0.62, 0.86)}
TOE = {"A": 0.45, "B": 0.0}   # A's frontal view lights the blouse/jeans more (and had flare): a little more density below ~35%

def luma_toe(D, a, end=0.35):
    if not a:
        return D
    y = np.maximum(D @ Y709, 1e-6)
    y2 = np.where(y < end, y * (1 - a * (1 - y / end) ** 2), y)
    return D * (y2 / y)[..., None]   # (knee, top) on display luma; B holds more window, so it rolls off earlier

def luma_shoulder(D, knee, top):
    """compress the top on LUMA and scale RGB by the ratio, so bright colours keep hue and saturation (Shannon Hay lesson:
    a per-channel roll-off bleached the sweater and read as MORE blown)"""
    y = np.maximum(D @ Y709, 1e-6)
    over = np.maximum(y - knee, 0)
    y2 = np.where(y > knee, knee + (top - knee) * (1 - np.exp(-over / (top - knee))), y)
    return D * (y2 / y)[..., None]

def sat_shape(D, amount=1.0, hi_sat_comp=0.18, green_shift=0.0):
    """Oklab: gentle global saturation, compress very saturated colours (the turquoise shirt), optional green->olive"""
    L = to_lin(D)
    o = oklab(L); l, C, h = lch(o)
    C2 = C * amount
    C2 = np.where(C2 > 0.08, 0.08 + (C2 - 0.08) * (1 - hi_sat_comp), C2)
    if green_shift:
        g = np.clip(1 - np.abs(((h - 135 + 180) % 360) - 180) / 35, 0, 1)
        h = h - green_shift * g
    return to_709(np.clip(oklab_inv(from_lch(l, C2, h)), 0, None))

def tint(D, lift=(0, 0, 0), gain=(1, 1, 1)):
    """display-space split tone: lift adds to shadows, gain multiplies highlights"""
    D = np.clip(D, 0, 1)
    sh = (1 - D) ** 2
    return np.clip(D + sh * np.array(lift) + D * D * (np.array(gain) - 1), 0, 1)

OPTIONS = {
    # name: dict(film_mix, film_stops, contrast, sat, hi_comp, lift, gain, green, skin_amount)
    "1_limpo":    dict(film_mix=0.30, film_stops=-0.45, contrast=1.05, sat=1.00, hi=0.20, lift=(0.000, 0.003, 0.006), gain=(1.00, 1.00, 0.99), green=6.0, skin=0.85),
    "2_pelicula": dict(film_mix=0.65, film_stops=-0.45, contrast=1.08, sat=0.96, hi=0.25, lift=(-0.002, 0.006, 0.012), gain=(1.02, 1.00, 0.95), green=10.0, skin=0.85),
    "3_frio":     dict(film_mix=0.45, film_stops=-0.45, contrast=1.07, sat=0.93, hi=0.25, lift=(-0.004, 0.005, 0.015), gain=(0.98, 1.00, 1.02), green=12.0, skin=0.85),
}

def look(D_src, prm, opt, trim=0.0, cam=None):
    """D_src: display RGB (..., 3) in [0, 1] from the camera. prm: fitted primaries for that camera. trim: per-shot exposure (stops)"""
    L = to_lin(D_src)
    L = apply_primary(L, prm, trim, cam)
    L = skin_pull(L, opt["skin"])
    base = filmic(L, contrast=opt["contrast"])
    f = film(L, opt["film_stops"])
    D = (1 - opt["film_mix"]) * base + opt["film_mix"] * f
    D = sat_shape(D, opt["sat"], opt["hi"], opt["green"])
    D = tint(D, opt["lift"], opt["gain"])
    D = luma_shoulder(np.clip(D, 0, 1), *SHOULDER[cam or "A"])
    D = luma_toe(D, TOE[cam or "A"])
    return np.clip(D, 0, 1)

def write_cube(path, fn, n=65):
    g = np.linspace(0, 1, n)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = fn(rgb).reshape(-1, 3)
    with open(path, "w") as fh:
        fh.write(f'TITLE "{os.path.basename(path)}"\nLUT_3D_SIZE {n}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for v in out:
            fh.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")

def load1080(p):
    import cv2
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA).astype(np.float64) / 255

if __name__ == "__main__":
    meas = json.load(open(os.path.join(HERE, "measure_src.json")))
    fr = {cam: {k: load1080(os.path.join(HERE, "src", f"{k}_{cam}.png")) for k in CAL} for cam in "AB"}
    prmB = fit_camera(meas, "B", fr["B"])
    prmA = fit_camera(meas, "A", fr["A"], flare_ref=np.array(prmB["darkest"]))
    prm = {"A": prmA, "B": prmB}
    json.dump(prm, open(os.path.join(HERE, "primaries.json"), "w"), indent=1)
    for cam in "AB":
        print(cam, "ref=%.4f e=%.3f f=%s darkest=%s" % (prm[cam]["ref"], prm[cam]["e"], np.round(prm[cam]["f"], 4), np.round(prm[cam]["darkest"], 4)), np.round(np.array(prm[cam]["M"]), 3).tolist())
