"""Client shorts (FX3 S-Log3/S-Gamut3.Cine, XAVC HS flagged FULL range, shot vertical).
Convention: P = code/1023 (what Resolve feeds a LUT for this footage; frames extracted with in_range=pc:out_range=pc).
The true S-Log3 curve is defined on 10-bit code, so scene linear = slog3_to_lin(code) with code = 1023*P."""
import os, sys, numpy as np, cv2

def _raiz_projeto():
    """pasta que contém o .claude (raiz do projeto), procurando a partir deste arquivo e da pasta atual"""
    for d in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        while True:
            if os.path.isdir(os.path.join(d, ".claude")): return d
            p = os.path.dirname(d)
            if p == d: break
            d = p
    return os.getcwd()

# looks.py vem da skill depoimento-em-shorts (slog3_grade); LOOKS_DIR sobrepõe
sys.path.insert(0, os.environ.get("LOOKS_DIR") or os.path.join(_raiz_projeto(), ".claude", "skills", "depoimento-em-shorts",
                                                               "receitas", "depoimento-em-9-shorts", "scripts", "slog3_grade"))
ACERVO = os.environ.get("ACERVO") or os.path.join(_raiz_projeto(), "acervo")
import looks as LK   # cubes, trilinear sample, Oklab, curves (reference copy)

LUTDIR = LK.LUTDIR
CST = LK.CST_CUBE
K2383 = os.path.join(LUTDIR, "Film Looks", "Rec709 Kodak 2383 D65.cube")
F3513 = os.path.join(LUTDIR, "Film Looks", "Rec709 Fujifilm 3513DI D65.cube")
LEICA = LK.LEICA_CUBE
# LUTs La Crème na pasta de ativos (acervo/luts/look/)
CREAM = os.path.join(ACERVO, "luts", "look", "La Creme - Rec709 Cream [33].cube")
MINT = os.path.join(ACERVO, "luts", "look", "La Creme - Rec709 Mint [33].cube")
SONY_CINE709 = os.path.join(LUTDIR, "Sony", "SLog3SGamut3.CineToCine+709.cube")
Y709 = LK.Y709

def load(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float64) / 65535.0
    return im

def save(p, D, q=93):
    cv2.imwrite(p, (np.clip(D, 0, 1) * 255 + 0.5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])

def code(P):
    return 1023.0 * np.asarray(P, np.float64)

def slog3_lin(P):
    """P (full) -> scene linear, S-Gamut3.Cine"""
    c = code(P)
    return np.where(c >= 171.2102946929, (10 ** ((c - 420) / 261.5)) * 0.19 - 0.01, (c - 95) * 0.01125 / (171.2102946929 - 95))

def lin_slog3(L):
    L = np.asarray(L, np.float64)
    c = np.where(L >= 0.01125, 420 + np.log10(np.maximum(L + 0.01, 1e-9) / 0.19) * 261.5, L * (171.2102946929 - 95) / 0.01125 + 95)
    return c / 1023.0

def expose(P, stops=0.0, wb=(1, 1, 1)):
    """exposure + white balance in scene linear (camera gamut), back to S-Log3 full P"""
    if not stops and tuple(wb) == (1, 1, 1):
        return P
    L = slog3_lin(P) * (2 ** stops) * np.array(wb)
    return lin_slog3(L)

def cst(P):
    return LK.sample(CST, P)

def lin709(P):
    """scene linear, Rec.709 primaries (for print-film paths)"""
    return slog3_lin(P) @ LK.M_SG3C_709.T

def mix(a, b, w):
    return a * (1 - w) + b * w

def luma(D):
    return D @ Y709

_fm = None
def face_mask(D):
    """skin of the face (cheeks/forehead, no eyes/lips/brows) from MediaPipe face mesh on the display image"""
    global _fm
    import mediapipe as mp
    if _fm is None:
        _fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=False, max_num_faces=1)
    H, W = D.shape[:2]
    r = _fm.process((np.clip(D, 0, 1) * 255).astype(np.uint8))
    m = np.zeros((H, W), np.uint8)
    if not r.multi_face_landmarks:
        return m.astype(bool)
    L = r.multi_face_landmarks[0].landmark
    pt = lambda ids: np.array([[L[i].x * W, L[i].y * H] for i in ids], np.int32)
    # cheeks + forehead polygons (landmark ids of the canonical mesh)
    cheekL = [117, 118, 101, 36, 205, 187, 123, 116]
    cheekR = [346, 347, 330, 266, 425, 411, 352, 345]
    fore = [109, 10, 338, 297, 299, 9, 69, 67]
    for poly in (cheekL, cheekR, fore):
        cv2.fillPoly(m, [pt(poly)], 1)
    return m.astype(bool)

def stats(D, m):
    """median luma, R/G, B/G and YCbCr hue of masked pixels"""
    px = D[m]
    if len(px) < 50:
        return None
    y = np.median(px @ Y709)
    rg = np.median(px[:, 0]) / max(np.median(px[:, 1]), 1e-6)
    bg = np.median(px[:, 2]) / max(np.median(px[:, 1]), 1e-6)
    cb = np.median((px[:, 2] - px @ Y709) / 1.8556); cr = np.median((px[:, 0] - px @ Y709) / 1.5748)
    hue = (np.degrees(np.arctan2(cr, cb)) + 360) % 360
    return dict(y=y, rg=rg, bg=bg, hue=hue, n=len(px))
