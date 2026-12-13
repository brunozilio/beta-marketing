#!/usr/bin/env python3
# Promo MAGI-2: renderiza o filme quadro a quadro (1080x1080, 25 fps), no padrão do manifesto "wiive".
import sys, os, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
W = H = 1080
FPS = 25
DUR = 54.40
URL_PRODUTO = os.environ.get("URL_PRODUTO", "exemplo.com.br")   # endereço do produto no fecho
NF = int(round(DUR * FPS))
FONT_DIR = f"{ROOT}/fonts/Satoshi_Complete/Fonts/OTF"
F_REG = f"{FONT_DIR}/Satoshi-Regular.otf"
F_MED = f"{FONT_DIR}/Satoshi-Medium.otf"
F_BOLD = f"{FONT_DIR}/Satoshi-Bold.otf"
F_BLACK = f"{FONT_DIR}/Satoshi-Black.otf"
F_SCRIPT = f"{ROOT}/fonts/GreatVibes.ttf"

CREAM = np.array([0.937, 0.910, 0.824], np.float32)      # #EFE8D2 texto
FLASH = np.array([0.898, 0.855, 0.718], np.float32)      # #E5DAB7 flash
CARD = np.array([0.067, 0.075, 0.078], np.float32)       # #111314 cartão
DARKTXT = np.array([0.08, 0.08, 0.08], np.float32)
TEAL = np.array([0.31, 0.64, 0.65], np.float32)

ASTRO = "s08" if os.path.exists(f"{ROOT}/clips/s08.mp4") else "s15"
BW = {"s01", "s02", "s03", "s04", "s05"}

# ----------------------------------------------------------------- utilidades
def ease_out(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def ease_io(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def fr(t): return int(round(t * FPS))

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIGNETTE = (1 - 0.30 * np.clip(_r / 1.42, 0, 1) ** 2.2)[..., None]
_br = np.sqrt(((xx - W * 1.05) / W) ** 2 + ((yy - H * 1.05) / H) ** 2)
CARD_GRAD = (0.035 * np.clip(1 - _br / 0.9, 0, 1) ** 2)[..., None]

# ------------------------------------------------------------------ clipes
class Clip:
    def __init__(self, name):
        self.cap = cv2.VideoCapture(f"{ROOT}/clips/{name}.mp4")
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.pos = -1; self.cache = {}
    def get(self, idx):
        idx = int(min(max(0, idx), self.n - 1))
        if idx in self.cache: return self.cache[idx]
        if idx != self.pos + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, f = self.cap.read()
        if not ok:
            f = self.cache.get(self.pos)
        self.pos = idx
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        if len(self.cache) > 6: self.cache.pop(next(iter(self.cache)))
        self.cache[idx] = f
        return f

CLIPS = {}
def clip(name):
    if name not in CLIPS: CLIPS[name] = Clip(name)
    return CLIPS[name]

def place(src, z=1.0, cx=0.5, cy=0.5, dx=0.0, dy=0.0, out_w=W, out_h=H, blur_x=0):
    sh, sw = src.shape[:2]
    s = max(out_w / sw, out_h / sh) * z
    tx = out_w / 2 - s * cx * sw + dx
    ty = out_h / 2 - s * cy * sh + dy
    M = np.float32([[s, 0, tx], [0, s, ty]])
    img = cv2.warpAffine(src, M, (out_w, out_h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if blur_x:
        k = int(blur_x) | 1
        img = cv2.blur(img, (k, 1))
    return img

# --------------------------------------------------------------- color grade
def grade(img, bw=False):
    if bw:
        l = img[..., 0] * 0.3 + img[..., 1] * 0.59 + img[..., 2] * 0.11
        l = np.clip((l - 0.04) / 0.92, 0, 1)
        l = l * l * (3 - 2 * l) * 0.55 + l * 0.45          # S suave
        sh = np.array([0.035, 0.038, 0.042], np.float32)
        out = sh + (CREAM * 1.02 - sh) * l[..., None]
        return out
    x = np.clip(img, 0, 1)
    x = x * x * (3 - 2 * x) * 0.35 + x * 0.65                # contraste
    l = (x[..., 0] * 0.3 + x[..., 1] * 0.59 + x[..., 2] * 0.11)[..., None]
    x = l + (x - l) * 0.88                                    # saturação
    x = x + (1 - l) * np.array([-0.012, 0.004, 0.012], np.float32) * 1.4   # sombras frias
    x = x + l * np.array([0.020, 0.008, -0.025], np.float32)               # altas quentes
    x = 0.030 + x * (0.965 - 0.030)                          # preto levantado, branco creme
    x = x * np.array([1.0, 0.985, 0.94], np.float32)
    return np.clip(x, 0, 1)

def halation(img, amt=0.28):
    l = img.max(axis=2)
    hl = np.clip(l - 0.72, 0, 1)
    small = cv2.resize(hl, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(small, (0, 0), 6)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + g[..., None] * np.array([1.0, 0.55, 0.35], np.float32) * amt

def grain(img, f, amt=0.050):
    rng = np.random.default_rng(1000 + f)
    n = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    n = cv2.GaussianBlur(n, (0, 0), 0.6)
    l = img.mean(axis=2, keepdims=True)
    wgt = 0.55 + 0.45 * (1 - np.abs(2 * l - 1))
    return img + n[..., None] * amt * wgt

# ------------------------------------------------------------------- texto
@functools.lru_cache(maxsize=64)
def font(path, size): return ImageFont.truetype(path, size)

def render_word(word, path, size, track):
    f = font(path, size)
    adv = [f.getlength(word[:i]) for i in range(len(word) + 1)]
    wpx = int(adv[-1] + track * (len(word) - 1)) + 1
    asc, desc = f.getmetrics()
    pad = int(size * 0.6)
    im = Image.new("L", (wpx + pad * 2, asc + desc + pad * 2), 0)
    d = ImageDraw.Draw(im)
    for i, ch in enumerate(word):
        d.text((pad + adv[i] + track * i, pad + asc), ch, font=f, fill=255, anchor="ls")
    return np.asarray(im, np.float32) / 255.0, pad, wpx, asc

def layout(lines, size=58, align="center", x=0.5, y=0.5, maxw=0.86, lead=1.08):
    """lines: [[(texto, peso, t_on), ...], ...] -> lista de palavras posicionadas."""
    while True:
        track = -0.035 * size
        rows = []
        for ln in lines:
            items = []; cur = 0
            sp = font(F_REG, size).getlength(" ") * 0.92
            for (txt, wgt, ton) in ln:
                path = {"r": F_REG, "m": F_MED, "b": F_BOLD, "k": F_BLACK}[wgt]
                a, pad, wpx, asc = render_word(txt, path, size, track)
                items.append([a, pad, cur, asc, ton, txt]); cur += wpx + sp
            rows.append((items, cur - sp))
        widest = max(r[1] for r in rows)
        if widest <= maxw * W or size <= 26: break
        size = int(size * 0.94)
    out = []
    nlines = len(rows)
    for li, (items, lw) in enumerate(rows):
        base_y = y * H + (li - (nlines - 1) / 2) * size * lead + size * 0.36
        if align == "center": x0 = x * W - lw / 2
        elif align == "left": x0 = x * W
        else: x0 = x * W - lw
        for (a, pad, cx, asc, ton, txt) in items:
            out.append(dict(a=a, x=int(round(x0 + cx - pad)), y=int(round(base_y - asc - pad)), t=ton, txt=txt))
    return out

def paste_alpha(canvas, a, x, y, gain=1.0):
    h, w = a.shape
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    canvas[y0:y1, x0:x1] = np.maximum(canvas[y0:y1, x0:x1], a[y0 - y:y1 - y, x0 - x:x1 - x] * gain)

def blur_small(a, sigma, scale=4):
    s = cv2.resize(a, (W // scale, H // scale), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sigma / scale)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)

def composite_text(img, words, t, color=CREAM, bloom=True, drop=None, base_glow=0.22, flash_inv=False):
    """Cada palavra acende no lugar com bloom forte que assenta em ~5 quadros."""
    sharp = np.zeros((H, W), np.float32)
    glow = np.zeros((H, W), np.float32)
    dropped = set()
    if drop:
        for (td, idxs) in drop:
            if t >= td: dropped |= set(idxs)
    for i, wd in enumerate(words):
        if t < wd["t"] or i in dropped: continue
        age = t - wd["t"]
        k = math.exp(-age / 0.10) * 1.6 if bloom else 0
        a = wd["a"]
        if age < 0.045 and bloom:     # primeiro quadro: macio e mais claro
            a = cv2.GaussianBlur(a, (0, 0), 2.2) * 1.15
        paste_alpha(sharp, a, wd["x"], wd["y"])
        if k > 0.02:
            tmp = np.zeros((H, W), np.float32); paste_alpha(tmp, wd["a"], wd["x"], wd["y"])
            glow += tmp * k
    sharp = np.clip(sharp, 0, 1)
    if flash_inv:
        return img * (1 - sharp[..., None]) + DARKTXT * sharp[..., None]
    out = img * (1 - sharp[..., None] * 0.97) + color * sharp[..., None]
    soft = blur_small(sharp, 7) * base_glow
    g = soft
    if glow.max() > 0:
        g = g + blur_small(glow, 12) * 0.55 + blur_small(glow, 34) * 0.45
    out = out + color * g[..., None]
    return out

def composite_typed(img, text, x, y, size, t0, step, t, path=F_REG, tint=None, color=CREAM, glow_ramp=None):
    """Datilografia: cada letra nasce em t0+i*step; a nova vem translúcida (e tingida, se tint)."""
    f = font(path, size); track = -0.035 * size
    adv = [f.getlength(text[:i]) for i in range(len(text) + 1)]
    total = adv[-1] + track * (len(text) - 1)
    x0 = x * W - total / 2
    asc, desc = f.getmetrics()
    pad = int(size * 0.6)
    canvas = Image.new("L", (W, H), 0); d = ImageDraw.Draw(canvas)
    tcanvas = Image.new("L", (W, H), 0); dt = ImageDraw.Draw(tcanvas)
    for i, ch in enumerate(text):
        ton = t0 + i * step
        if t < ton: break
        age = t - ton
        pos = (x0 + adv[i] + track * i, y * H + size * 0.36)
        if age < step * 0.99 and tint is not None:
            dt.text(pos, ch, font=f, fill=150, anchor="ls")
        elif age < step * 0.99:
            d.text(pos, ch, font=f, fill=140, anchor="ls")
        else:
            d.text(pos, ch, font=f, fill=255, anchor="ls")
    a = np.asarray(canvas, np.float32) / 255; at = np.asarray(tcanvas, np.float32) / 255
    out = img * (1 - a[..., None] * 0.97) + color * a[..., None]
    if tint is not None:
        out = out * (1 - at[..., None] * 0.6) + tint * at[..., None] * 0.6
    g = blur_small(np.clip(a + at, 0, 1), 7) * 0.22
    if glow_ramp: g = g + blur_small(a, 14) * glow_ramp
    return out + color * g[..., None]

# ------------------------------------------------------------ fundos/efeitos
_ghost = None
def ghost_script(f):
    global _ghost
    if _ghost is None:
        im = Image.new("L", (2600, 1600), 0); d = ImageDraw.Draw(im)
        d.text((80, 1250), "magi", font=font(F_SCRIPT, 1350), fill=255, anchor="ls")
        a = np.asarray(im, np.float32) / 255
        _ghost = cv2.GaussianBlur(a, (0, 0), 9)
    dx = -int(260 + f * 0.7) % 900
    sub = _ghost[200:200 + H, 300 + dx // 3:300 + dx // 3 + W]
    if sub.shape != (H, W): sub = cv2.resize(sub, (W, H))
    return sub

def card(f, ghost=True, ghost_amt=0.034):
    img = np.empty((H, W, 3), np.float32); img[:] = CARD
    img += CARD_GRAD
    if ghost: img += ghost_script(f)[..., None] * ghost_amt
    return img

def light_leak(img, p):
    if p <= 0: return img
    r = np.sqrt(((xx - W * 1.12) / W) ** 2 + ((yy - H * 1.12) / H) ** 2)
    rad = 0.35 + 0.75 * p
    m = np.clip(1 - r / rad, 0, 1) ** 1.6 * (p ** 1.3) * 0.95
    return img + m[..., None] * np.array([0.95, 0.85, 0.66], np.float32)

def flash_frame(): img = np.empty((H, W, 3), np.float32); img[:] = FLASH; return img

def corner_squares(img, box, s=14, col=0.92):
    x0, y0, x1, y1 = [int(v) for v in box]
    for (cx, cy) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
        img[max(0, cy - s // 2):cy + s // 2, max(0, cx - s // 2):cx + s // 2] = col
    return img

# ------------------------------------------------------------------- linha do tempo
# Palavras: tempos absolutos tirados da VO (vo_words.json) com o início de cada fala.
import json
VO = json.load(open(f"{ROOT}/audio/vo_words.json"))
VSTART = [0.30, 3.25, 8.95, 13.05, 16.40, 18.05, 19.75, 27.25, 32.30, 37.50, 43.30, 48.60]
def wt(line, idx, lead=0.05): return VSTART[line] + VO[f"p{line:02d}"]["words"][idx]["s"] - lead

TXT = {}
def T(key, lines, **kw):
    TXT[key] = (lines, kw)

# frases (texto, peso, tempo)
T("fazer", [[("Fazer", "r", 0), ("cinema", "r", 0), ("sempre", "r", wt(0, 2)), ("custou", "r", wt(0, 3)), ("caro.", "b", wt(0, 4))]])
T("equipes", [[("Equipes", "r", wt(1, 0)), ("enormes.", "b", wt(1, 1))]])
T("meses", [[("Meses", "r", wt(1, 2)), ("de", "r", wt(1, 3)), ("filmagem.", "b", wt(1, 4))]])
T("orc_big", [[("orçamento", "r", wt(1, 5)), ("de", "r", wt(1, 6))]], align="left", x=0.10, y=0.33)
T("orc_small", [[("orçamento de", "r", 0)], [("estúdio.", "b", wt(1, 7))]], size=30, align="left", x=0.27, y=0.215)
T("ia", [[("Aí", "r", wt(2, 0)), ("veio", "r", wt(2, 1))], [("a", "r", wt(2, 2)), ("IA.", "b", wt(2, 3))]], align="left", x=0.765, y=0.60)
T("imagem", [[("A", "r", wt(2, 4)), ("imagem", "r", wt(2, 5)), ("ficou", "r", wt(2, 6)), ("incrível...", "b", wt(2, 7))]])
T("preco", [[("e", "r", wt(3, 0)), ("o", "r", wt(3, 1)), ("preço", "b", wt(3, 2)), ("continuou", "r", wt(3, 3))]])
T("decinema", [[("de", "r", wt(3, 4)), ("cinema.", "b", wt(3, 5))]])
T("ateagora", [[("Até", "r", wt(4, 0)), ("agora.", "r", wt(4, 1))]])
T("30s", [[("Até", "r", wt(6, 0)), ("30", "b", wt(6, 1)), ("segundos,", "b", wt(6, 2))]])
T("1080", [[("em", "r", 21.32), ("1080p,", "b", wt(6, 4))]])
T("som", [[("com", "r", wt(6, 5)), ("som", "b", wt(6, 6)), ("nativo:", "b", wt(6, 7))]])
T("dialogo", [[("diálogo,", "r", 24.10)]])
T("efeito", [[("efeito", "r", 25.04)]])
T("trilha", [[("e", "r", 25.76), ("trilha.", "b", wt(6, 11))]])
T("10img", [[("10", "b", wt(7, 0)), ("imagens", "r", wt(7, 1)), ("de", "r", wt(7, 2)), ("referência", "r", wt(7, 3))]])
T("5vid", [[("5", "b", wt(7, 4)), ("vídeos", "r", wt(7, 5))]])
T("5aud", [[("5", "b", wt(7, 6)), ("áudios.", "r", wt(7, 7))]])
T("quadro", [[("Primeiro", "r", wt(8, 0)), ("e", "r", 32.62), ("último", "r", 32.80), ("quadro.", "b", 32.98)]], y=0.84)
T("aspect", [[("do", "r", wt(8, 4)), ("vertical", "r", wt(8, 5)), ("ao", "r", wt(8, 6)), ("21:9.", "b", wt(8, 7))]])
T("qualidade", [[("A", "r", wt(9, 0)), ("qualidade", "r", wt(9, 1)), ("do", "r", wt(9, 2)), ("Seedance", "b", wt(9, 3)), ("2.5", "b", wt(9, 4))]])
T("quarto", [[("por", "r", wt(9, 6)), ("menos", "r", wt(9, 7)), ("de", "r", wt(9, 8)), ("um", "b", wt(9, 9)), ("quarto", "b", wt(9, 10)), ("do", "r", wt(9, 11)), ("preço.", "r", wt(9, 12))]])
T("imagine", [[("Imagine", "r", wt(10, 0)), ("cada", "r", wt(10, 1)), ("ideia", "r", wt(10, 2))]])
T("engavetou", [[("que", "r", wt(10, 3)), ("você", "r", wt(10, 4)), ("engavetou.", "b", wt(10, 5))]])
T("logo", [[("MAGI-2", "k", wt(11, 0))]], size=76, y=0.44)

_lay = {}
def L(key):
    if key not in _lay:
        lines, kw = TXT[key]; _lay[key] = layout(lines, **kw)
    return _lay[key]

# Planos: (t0, t1, função(f, t, p) -> imagem linear, flag_bw)
SHOTS = []
def S(t0, t1, fn, bw=False, weave=False): SHOTS.append((t0, t1, fn, bw, weave))

def play(name, src0, speed=1.0, z0=1.0, z1=1.04, cx=0.5, cy=0.5, bright=1.0, rev=False, blur_x=0, dur=None):
    def fn(f, t, p, t0, t1):
        c = clip(name)
        st = (t - t0) * speed
        idx = (src0 - st) * FPS if rev else (src0 + st) * FPS
        img = c.get(idx)
        img = place(img, z0 + (z1 - z0) * p, cx, cy, blur_x=blur_x)
        return img * bright
    return fn

def freeze(name, src):
    def fn(f, t, p, t0, t1):
        return place(clip(name).get(src * FPS), 1.0)
    return fn

def cardfn(ghost=True, leak=None):
    def fn(f, t, p, t0, t1):
        img = card(f, ghost)
        if leak and t >= leak[0]:
            img = light_leak(img, (t - leak[0]) / (leak[1] - leak[0]))
        return img
    return fn

def flashfn():
    return lambda f, t, p, t0, t1: flash_frame()

def blackfn():
    return lambda f, t, p, t0, t1: np.zeros((H, W, 3), np.float32) + 0.012

def negative(name, src, z=1.18):
    def fn(f, t, p, t0, t1):
        img = place(clip(name).get(src * FPS), z, cy=0.70)
        l = img.mean(axis=2, keepdims=True)
        return FLASH * 0.25 + (1 - l) * FLASH * 0.85
    return fn

def burst(items, frames_each, corners=False):
    def fn(f, t, p, t0, t1):
        k = int((f - fr(t0)) // frames_each); k = min(k, len(items) - 1)
        name, src = items[k]
        img = place(clip(name).get(src * FPS + (f - fr(t0)) % frames_each), 1.06)
        if name in BW: img = grade(img, True)
        else: img = grade(img)
        if corners: img = corner_squares(img, (70, 70, W - 70, H - 70))
        return img
    return fn

def shrink(name, src, scale=0.46):
    def fn(f, t, p, t0, t1):
        img = place(clip(name).get((src + (t - t0)) * FPS), 1.0)
        img = grade(img, name in BW)
        small = cv2.resize(img, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
        out = np.zeros((H, W, 3), np.float32) + 0.02
        y0 = (H - small.shape[0]) // 2; x0 = (W - small.shape[1]) // 2
        out[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
        b = int(W * 0.31)
        return corner_squares(out, (W / 2 - b, H / 2 - b, W / 2 + b, H / 2 + b))
    return fn

def aspect_anim(name, src, ta, tb):
    def fn(f, t, p, t0, t1):
        q = ease_io((t - ta) / (tb - ta))
        h0 = 0.86 * H; w0 = h0 * 9 / 16
        w1 = 0.96 * W; h1 = w1 * 9 / 21
        ww = w0 + (w1 - w0) * q; hh = h0 + (h1 - h0) * q
        src_img = clip(name).get((src + (t - t0)) * FPS)
        win = place(src_img, 1.02, out_w=int(ww), out_h=int(hh))
        win = grade(win)
        out = np.zeros((H, W, 3), np.float32) + 0.03
        x0 = int((W - win.shape[1]) / 2); y0 = int((H - win.shape[0]) / 2)
        out[y0:y0 + win.shape[0], x0:x0 + win.shape[1]] = win
        return corner_squares(out, (x0 - 12, y0 - 12, x0 + win.shape[1] + 12, y0 + win.shape[0] + 12), s=12)
    return fn

def dancer(ta, tb, tc):
    """Primeiro e último quadro (MAGI-2 first+last): congela o wide, rampa de velocidade com motion blur, chega no close a 1x e congela."""
    def src_at(c, t):
        q = (t - ta) / (tb - ta)
        q = min(1, max(0, q))
        # rampa: ease-in-out forte no meio, chegada suave (≈1x) no fim
        w = (FPS * (tb - ta)) / (c.n - 3)          # inclinação = 1x nas pontas
        e = q * q * (3 - 2 * q) * (1 - w) + q * w
        return 1 + e * (c.n - 3)
    def fn(f, t, p, t0, t1):
        c = clip("s22")
        if t < ta: idx = 0
        elif t < tb: idx = src_at(c, t)
        else: idx = c.n - 2
        if ta <= t < tb:
            span = src_at(c, t + 1 / FPS) - idx
            if span > 2.0:   # motion blur: média dos quadros que a rampa atravessa
                ks = np.linspace(idx - span * 0.5, idx + span * 0.5, 5)
                img = sum(c.get(k) for k in ks) / len(ks)
            else:
                img = c.get(idx)
        else:
            img = c.get(idx)
        img = place(img, 1.0)
        img = grade(img)
        if t < ta:
            img = corner_squares(img * 0.94, (64, 64, W - 64, H - 64))
        return img
    return fn

def giant(t0g, t1g):
    big = None
    def fn(f, t, p, t0, t1):
        nonlocal big
        if big is None:
            a, pad, wpx, asc = render_word("MAGI-2", F_MED, 640, -0.035 * 640)
            big = (a, pad, wpx, asc)
        a, pad, wpx, asc = big
        q = ease_out((t - t0g) / (t1g - t0g))
        x_start = W * 0.14; x_end = W - wpx - W * 0.10
        x = x_start + (x_end - x_start) * q
        img = card(f, ghost=False)
        layer = np.zeros((H, W), np.float32)
        paste_alpha(layer, a, int(x - pad), int(H * 0.5 + 640 * 0.36 - asc - pad))
        blurred = cv2.GaussianBlur(layer, (0, 0), 11)
        m = np.clip((np.abs(xx - W / 2) / (W / 2) - 0.25) / 0.75, 0, 1)
        lay = layer * (1 - m) + blurred * m
        out = img * (1 - lay[..., None]) + CREAM * lay[..., None]
        out += CREAM * (blur_small(lay, 18) * 0.35 + blur_small(lay, 50) * 0.25)[..., None]
        return out
    return fn

def ending(t_bg):
    def fn(f, t, p, t0, t1):
        img = card(f, ghost=False)
        if t >= t_bg:
            q = ease_io((t - t_bg) / 2.0)
            c = clip("s18")
            bg = place(c.get((t - t_bg) * FPS + 10), 1.12, cy=0.42)
            bg = grade(bg)
            # revela de cima para baixo, como as nuvens do fim da referência
            m = np.clip((1 - yy / H) * 1.6 - (1 - q) * 1.2, 0, 1)[..., None] * (0.35 + 0.65 * q)
            img = img * (1 - m) + bg * m * 1.25
        return img
    return fn

# ---- montagem (tempos em segundos)
S(0.00, 0.08, blackfn())
S(0.08, 0.76, cardfn())
S(0.76, 0.80, flashfn())
S(0.80, 1.00, play("s03", 2.0), bw=True, weave=True)
S(1.00, 1.08, play("s03", 2.2, bright=2.3), bw=True)
S(1.08, 1.52, play("s01", 0.3), bw=True, weave=True)
S(1.52, 2.56, play("s04", 0.6, z0=1.30, z1=1.34, cy=0.70), bw=True, weave=True)
S(2.56, 2.80, play("s04", 1.64, z0=1.52, z1=1.54, cy=0.70), bw=True, weave=True)
S(2.80, 2.84, negative("s04", 1.9, z=1.55))
S(2.84, 3.00, blackfn())
S(3.00, 3.08, flashfn())
S(3.08, 3.16, play("s01", 1.2, z0=1.15, z1=1.15, blur_x=90), bw=True)
S(3.16, 4.80, play("s01", 1.4, z0=1.02, z1=1.08), bw=True, weave=True)
S(4.80, 4.84, flashfn())
S(4.84, 5.08, play("s02", 0.8, z0=1.25, z1=1.27, cy=0.30), bw=True, weave=True)
S(5.08, 6.40, play("s03", 2.6, z0=1.04, z1=1.10), bw=True, weave=True)
S(6.40, 6.44, flashfn())
S(6.44, 7.40, play("s05", 0.4, z0=1.0, z1=1.04, cx=0.55), bw=True, weave=True)
S(7.40, 8.70, shrink("s05", 1.36))
S(8.70, 8.78, flashfn())
S(8.78, 9.96, play("s07", 0.3, z0=1.0, z1=1.05, cx=0.47))
S(9.96, 10.60, burst([("s10", 0.4), ("s15", 1.0), ("s13", 2.0), ("s22", 2.4), ("s21", 2.2)], 3))
S(10.60, 12.94, play(ASTRO, 0.4, z0=1.0, z1=1.06))
S(12.94, 12.98, flashfn())
S(12.98, 14.40, play("s06", 0.3, z0=1.02, z1=1.08))
S(14.40, 15.70, play("s04", 3.0, z0=1.30, z1=1.36, cy=0.70), bw=True, weave=True)
S(15.70, 15.74, flashfn())
S(15.74, 17.92, cardfn(leak=(17.42, 17.92)))
S(17.92, 18.00, blackfn())
S(18.00, 18.04, flashfn())
S(18.04, 19.62, giant(18.04, 19.62))
S(19.62, 19.70, flashfn())
S(19.70, 21.32, play("s09", 0.3, z0=1.0, z1=1.05, cx=0.48))
S(21.32, 22.48, play("s10", 0.2, z0=1.0, z1=1.07))
S(22.48, 22.52, flashfn())
S(22.52, 24.08, cardfn(leak=(23.62, 24.08)))
S(24.08, 25.04, play("s11", 0.7, z0=1.0, z1=1.04, cx=0.52))
S(25.04, 25.76, play("s19", 0.36, z0=1.02, z1=1.08, cx=0.47))
S(25.76, 27.20, play("s13", 1.4, z0=1.0, z1=1.06))
S(27.20, 27.24, flashfn())
S(27.24, 28.04, burst([("s01", 2.0), ("s09", 1.0), ("s22", 0.1), ("s15", 2.0), ("s07", 2.0), ("s11", 1.5), ("s13", 0.5), ("s16", 3.0), ("s17", 1.0), ("s04", 1.0)], 2, corners=True))
S(28.04, 29.20, play("s09", 3.6, z0=1.0, z1=1.04, cx=0.5))
S(29.20, 29.80, burst([("s09", 4.6), ("s13", 3.0), ("s11", 2.6), ("s01", 3.5), (ASTRO, 2.5)], 3, corners=True))
S(29.80, 30.58, play(ASTRO, 3.0, z0=1.05, z1=1.09))
S(30.58, 31.98, cardfn(leak=(31.52, 31.98)))
S(31.98, 32.02, flashfn())
S(32.02, 33.10, dancer(32.30, 33.10, 33.10))
S(33.10, 36.86, aspect_anim("s15", 0.0, 34.20, 36.40))
S(36.86, 36.90, flashfn())
S(36.90, 39.96, cardfn(leak=(39.46, 39.96)))
S(39.96, 42.90, play("s06", 3.9, speed=0.95, z0=1.04, z1=1.10, rev=True))
S(42.90, 42.94, flashfn())
S(42.94, 45.70, play("s16", 0.1, z0=1.0, z1=1.06))
S(45.70, 48.40, play("s17", 0.2, z0=1.0, z1=1.07))
S(48.40, 49.70, cardfn(ghost=False))
S(49.70, DUR, ending(49.90))

# Texto sobre os planos: (t0, t1, chave, opções)
TEXTS = [
    (1.08, 2.80, "fazer", dict(drop=[(2.56, [0, 1]), (2.68, [2, 3])])),
    (3.16, 4.80, "equipes", {}),
    (4.84, 6.40, "meses", {}),
    (6.44, 7.40, "orc_big", {}),
    (7.40, 8.70, "orc_small", dict(bloom=False)),
    (8.78, 9.96, "ia", {}),
    (10.60, 12.94, "imagem", dict(drop=[(12.62, [0, 1, 2])])),
    (12.98, 14.40, "preco", {}),
    (14.40, 15.70, "decinema", {}),
    (15.74, 17.92, "ateagora", {}),
    (19.70, 21.32, "30s", {}),
    (21.32, 22.48, "1080", {}),
    (22.52, 24.08, "som", {}),
    (24.08, 25.04, "dialogo", {}),
    (25.04, 25.76, "efeito", {}),
    (25.76, 27.20, "trilha", {}),
    (27.24, 29.20, "10img", {}),
    (29.20, 30.58, "5vid", {}),
    (30.58, 31.98, "5aud", {}),
    (32.02, 33.10, "quadro", {}),
    (33.10, 36.86, "aspect", {}),
    (36.90, 39.96, "qualidade", {}),
    (39.96, 42.90, "quarto", dict(drop=[(42.62, [0, 1, 2, 5, 6])])),
    (42.94, 44.62, "imagine", {}),
    (44.62, 45.70, "engavetou", {}),
    (48.40, 99.0, "logo", dict(bloom=False)),
]

def frame(f):
    t = f / FPS
    shot = None
    for s in SHOTS:
        if s[0] - 1e-6 <= t < s[1] - 1e-6: shot = s; break
    if shot is None: shot = SHOTS[-1]
    t0, t1, fn, bw, weave = shot
    p = (t - t0) / max(1e-6, (t1 - t0))
    img = fn(f, t, p, t0, t1)
    kind = fn.__qualname__.split(".")[0]
    is_clip = kind in ("play", "freeze")
    if is_clip:
        img = grade(img, bw)
        if bw:
            rng = np.random.default_rng(f)
            img = img * (1 + rng.normal(0, 0.022))
            if weave:
                dx, dy = rng.normal(0, 1.1, 2)
                img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    is_flash = kind == "flashfn"
    # texto
    if t < 0.76 and t >= 0.08:
        ramp = max(0, (t - 0.60) / 0.16) * 0.9
        img = composite_typed(img, "Fazer cinema", 0.5, 0.5, 58, 0.18, 0.045, t, glow_ramp=ramp)
        img += ghost_script(f)[..., None] * ramp * 0.06
    elif is_flash and abs(t - 0.76) < 0.03:
        img = composite_typed(img, "Fazer cinema", 0.5, 0.5, 58, -1, 0, 1.0, color=DARKTXT)
    elif t >= 49.70:
        img = composite_typed(img, URL_PRODUTO, 0.5, 0.585, 64, 49.82, 0.08, t, tint=TEAL)
        if t >= 49.82:
            sub = layout([[("já disponível no", "r", 0)]], size=22, y=0.512)
            img = composite_text(img, sub, t, bloom=False, base_glow=0.12)
    for (a0, a1, key, opt) in TEXTS:
        if a0 - 1e-6 <= t < a1 - 1e-6 and not is_flash:
            img = composite_text(img, L(key), t, **opt)
    # pós global
    if not is_flash:
        img = halation(img, 0.30 if not bw else 0.22)
        img = img * VIGNETTE
    if t >= 54.24:
        img = img * max(0.0, 1 - (t - 54.24) / 0.16)
        img = np.maximum(img, 0.012)
    img = grain(img, f, 0.0315 if not is_flash else 0.0225)
    return np.clip(img, 0, 1)

def render(f0, f1, out):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        im = frame(f)
        p.stdin.write((im * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 50 == 0: print(out, f, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for t in map(float, sys.argv[2:]):
            f = fr(t); im = frame(f)
            cv2.imwrite(f"{ROOT}/render/still_{t:06.2f}.jpg", cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print("ok", t)
    else:
        f0, f1 = int(sys.argv[2]), int(sys.argv[3])
        render(f0, min(f1, NF), sys.argv[4])
