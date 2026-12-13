#!/usr/bin/env python3
"""filme-de-lancamento: motor de render quadro a quadro do filme de lançamento MAGI-2.

Tudo o que dá o "look" mora aqui (grade, halation, grão, vinheta, gate weave, texto que acende com bloom,
datilografia, flash creme, light leak, script fantasma, moldura com cantos, rajada, janela que muda de
proporção, rampa primeiro→último quadro, letra gigante com câmera, fundo final). O projeto só escreve a
linha do tempo num edit.py (veja templates/edit_template.py e reference/magi2_launch/edit.py).

Uso no edit.py:
    import sys, os  # + o bloco que acha o motor (ENGINE), igual ao de templates/edit_template.py
    from promo import *
    setup(root=os.path.dirname(os.path.abspath(__file__)), w=1080, h=1080, fps=25, dur=54.4,
          bw={"s01", "s02"}, ghost="magi")
    T(...); S(...); TX(...); OVERLAY(...)
    if __name__ == "__main__": main()

Comandos (python edit.py ...):  still 1.2 18.5 ...  |  video F0 F1 out.mp4  |  nf
"""
import sys, os, math, json, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = f"{SKILL}/kit/fonts"
F_LIGHT = f"{FONTS}/Satoshi-Light.otf"
F_REG = f"{FONTS}/Satoshi-Regular.otf"
F_MED = f"{FONTS}/Satoshi-Medium.otf"
F_BOLD = f"{FONTS}/Satoshi-Bold.otf"
F_BLACK = f"{FONTS}/Satoshi-Black.otf"
F_SCRIPT = f"{FONTS}/GreatVibes.ttf"
WEIGHTS = {"l": F_LIGHT, "r": F_REG, "m": F_MED, "b": F_BOLD, "k": F_BLACK}

# Paleta (medida na referência "wiive"): texto creme, flash creme, cartão quase preto, datilografia azul-petróleo
CREAM = np.array([0.937, 0.910, 0.824], np.float32)      # #EFE8D2
FLASH = np.array([0.898, 0.855, 0.718], np.float32)      # #E5DAB7
CARD = np.array([0.067, 0.075, 0.078], np.float32)       # #111314
DARKTXT = np.array([0.08, 0.08, 0.08], np.float32)
TEAL = np.array([0.31, 0.64, 0.65], np.float32)

# Pós: grão 0.0315 (0.042 −25 %)
GRAIN = 0.0315
GRAIN_FLASH = 0.0225
HALATION = 0.30
HALATION_BW = 0.22

# ------------------------------------------------------------------ estado (setup)
ROOT = os.getcwd(); W = H = 1080; FPS = 25; DUR = 10.0; NF = 250
BW = set(); GHOST_WORD = "magi"; CLIPDIR = "clips"
xx = yy = VIGNETTE = CARD_GRAD = None
SHOTS = []; TEXTS = []; OVERLAYS = []; TXT = {}; _lay = {}

def setup(root, w=1080, h=1080, fps=25, dur=54.4, bw=(), ghost="magi", clipdir="clips"):
    """Define formato e duração. 1080x1080 é o padrão aprovado; 1080x1920 (9:16) funciona igual."""
    global ROOT, W, H, FPS, DUR, NF, BW, GHOST_WORD, CLIPDIR, xx, yy, VIGNETTE, CARD_GRAD, _ghost
    ROOT, W, H, FPS, DUR = root, w, h, fps, dur
    NF = int(round(DUR * FPS)); BW = set(bw); GHOST_WORD = ghost; CLIPDIR = clipdir; _ghost = None
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    VIGNETTE = (1 - 0.30 * np.clip(r / 1.42, 0, 1) ** 2.2)[..., None]
    br = np.sqrt(((xx - W * 1.05) / W) ** 2 + ((yy - H * 1.05) / H) ** 2)
    CARD_GRAD = (0.035 * np.clip(1 - br / 0.9, 0, 1) ** 2)[..., None]
    # o edit.py faz "from promo import *" antes do setup: atualiza as cópias dele também
    import inspect
    caller = inspect.currentframe().f_back.f_globals
    if caller is not globals():
        caller.update(W=W, H=H, FPS=FPS, DUR=DUR, NF=NF, xx=xx, yy=yy, VIGNETTE=VIGNETTE, CARD_GRAD=CARD_GRAD)

# ----------------------------------------------------------------- utilidades
def ease_out(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def ease_io(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def fr(t): return int(round(t * FPS))

# ------------------------------------------------------------------ clipes
class Clip:
    def __init__(self, name):
        path = name if os.path.isabs(name) else f"{ROOT}/{CLIPDIR}/{name}.mp4"
        if not os.path.exists(path): raise FileNotFoundError(path)
        self.cap = cv2.VideoCapture(path)
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or FPS
        self.pos = -1; self.cache = {}
    def get(self, idx):
        idx = int(min(max(0, idx), self.n - 1))
        if idx in self.cache: return self.cache[idx]
        if idx != self.pos + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, f = self.cap.read()
        if not ok:
            f = self.cache.get(self.pos)
            if f is None: raise RuntimeError(f"quadro {idx} ilegível")
            self.pos = idx; return f
        self.pos = idx
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        if len(self.cache) > 6: self.cache.pop(next(iter(self.cache)))
        self.cache[idx] = f
        return f

CLIPS = {}
def clip(name):
    if name not in CLIPS: CLIPS[name] = Clip(name)
    return CLIPS[name]

def place(src, z=1.0, cx=0.5, cy=0.5, dx=0.0, dy=0.0, out_w=None, out_h=None, blur_x=0):
    """Enquadra (cover) com zoom z centrado em (cx, cy) da fonte. Um 16:9 vira 1:1 pelo centro."""
    out_w = out_w or W; out_h = out_h or H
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
    if bw:     # P&B de arquivo: preto esmagado, branco creme
        l = img[..., 0] * 0.3 + img[..., 1] * 0.59 + img[..., 2] * 0.11
        l = np.clip((l - 0.04) / 0.92, 0, 1)
        l = l * l * (3 - 2 * l) * 0.55 + l * 0.45
        sh = np.array([0.035, 0.038, 0.042], np.float32)
        return sh + (CREAM * 1.02 - sh) * l[..., None]
    x = np.clip(img, 0, 1)
    x = x * x * (3 - 2 * x) * 0.35 + x * 0.65                                # contraste
    l = (x[..., 0] * 0.3 + x[..., 1] * 0.59 + x[..., 2] * 0.11)[..., None]
    x = l + (x - l) * 0.88                                                    # saturação
    x = x + (1 - l) * np.array([-0.012, 0.004, 0.012], np.float32) * 1.4     # sombras frias
    x = x + l * np.array([0.020, 0.008, -0.025], np.float32)                 # altas quentes
    x = 0.030 + x * (0.965 - 0.030)                                          # preto levantado, branco creme
    x = x * np.array([1.0, 0.985, 0.94], np.float32)
    return np.clip(x, 0, 1)

def halation(img, amt=HALATION):
    l = img.max(axis=2)
    hl = np.clip(l - 0.72, 0, 1)
    small = cv2.resize(hl, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(small, (0, 0), 6)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + g[..., None] * np.array([1.0, 0.55, 0.35], np.float32) * amt

def grain(img, f, amt=GRAIN):
    rng = np.random.default_rng(1000 + f)
    n = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    n = cv2.GaussianBlur(n, (0, 0), 0.6)
    l = img.mean(axis=2, keepdims=True)
    wgt = 0.55 + 0.45 * (1 - np.abs(2 * l - 1))
    return img + n[..., None] * amt * wgt

# ------------------------------------------------------------------- texto
@functools.lru_cache(maxsize=64)
def font(path, size):
    if not os.path.exists(path):
        sys.exit(f"Falta a fonte {path}: ponha o kit (kit/fonts com Satoshi e GreatVibes) em receitas/promo-clean-cinema/kit/ da skill filme-de-lancamento, ou peça à pessoa.")
    return ImageFont.truetype(path, size)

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
    """lines: [[(texto, peso, t_on), ...], ...]  peso: l/r/m/b/k. Diagrama já na posição final (não re-centra).
    size 58 em 1080 de altura ≈ 4 % da tela (padrão da referência)."""
    while True:
        track = -0.035 * size
        rows = []
        for ln in lines:
            items = []; cur = 0
            sp = font(F_REG, size).getlength(" ") * 0.92
            for (txt, wgt, ton) in ln:
                a, pad, wpx, asc = render_word(txt, WEIGHTS[wgt], size, track)
                items.append([a, pad, cur, asc, ton, txt, wgt]); cur += wpx + sp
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
        for (a, pad, cx, asc, ton, txt, wgt) in items:
            out.append(dict(a=a, x=int(round(x0 + cx - pad)), y=int(round(base_y - asc - pad)), t=ton, txt=txt,
                            bold=wgt in ("b", "k")))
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
    """Cada palavra acende no lugar com bloom forte que assenta em ~5 quadros (filamento ligando).
    drop=[(t, [índices])]: apaga palavras do começo antes do corte, deixando a palavra-chave."""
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
    g = blur_small(sharp, 7) * base_glow
    if glow.max() > 0:
        g = g + blur_small(glow, 12) * 0.55 + blur_small(glow, 34) * 0.45
    return out + color * g[..., None]

def composite_typed(img, text, x, y, size, t0, step, t, path=None, tint=None, color=CREAM, glow_ramp=None):
    """Datilografia: cada letra nasce em t0+i*step; a nova vem translúcida (tingida de TEAL se tint)."""
    path = path or F_REG
    f = font(path, size); track = -0.035 * size
    adv = [f.getlength(text[:i]) for i in range(len(text) + 1)]
    total = adv[-1] + track * (len(text) - 1)
    x0 = x * W - total / 2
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

def typed_events(text, t0, step):
    """Tempos de cada letra datilografada (para os SFX de máquina de escrever)."""
    return [t0 + i * step for i in range(len(text))]

# ------------------------------------------------------------ fundos/efeitos
_ghost = None
def ghost_script(f):
    """Caligrafia gigante fantasma (5-10 %) atrás dos cartões escuros, deslizando devagar."""
    global _ghost
    if _ghost is None:
        gw, gh = max(2600, W + 1520), max(1600, H + 520)
        im = Image.new("L", (gw, gh), 0); d = ImageDraw.Draw(im)
        d.text((80, int(gh * 1250 / 1600)), GHOST_WORD, font=font(F_SCRIPT, int(1350 * gh / 1600)), fill=255, anchor="ls")
        _ghost = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 9)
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
    """Luz creme crescendo do canto inferior direito (pré-corte quente, ~10 quadros)."""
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
def T(key, lines, **kw):
    """Registra uma frase: T("chave", [[("palavra", "r"|"b"|..., t_on), ...], ...], size=, align=, x=, y=)."""
    TXT[key] = (lines, kw); _lay.pop(key, None)

def L(key):
    if key not in _lay:
        lines, kw = TXT[key]; _lay[key] = layout(lines, **kw)
    return _lay[key]

def S(t0, t1, fn, bw=False, weave=False):
    """Plano de t0 a t1 (s). bw=P&B de arquivo (grade P&B + flicker); weave=gate weave."""
    SHOTS.append((t0, t1, fn, bw, weave))

def TX(t0, t1, key, **opt):
    """Mostra a frase `key` entre t0 e t1 (opções de composite_text: drop, bloom, base_glow...)."""
    TEXTS.append((t0, t1, key, opt))

def OVERLAY(fn):
    """fn(f, t, img, is_flash) -> img. Para datilografia de abertura/fecho e qualquer extra."""
    OVERLAYS.append(fn)

def vo_word_time(vo_words, vstart, line, idx, lead=0.05):
    """Tempo absoluto da palavra idx da fala `line` (vo_words.json do gen_audio.py vo-proc)."""
    return vstart[line] + vo_words[f"p{line:02d}"]["words"][idx]["s"] - lead

# ---- fábricas de planos (fn(f, t, p, t0, t1) -> imagem linear 0..1)
def play(name, src0, speed=1.0, z0=1.0, z1=1.04, cx=0.5, cy=0.5, bright=1.0, rev=False, blur_x=0):
    """Toca o clipe a partir de src0 s com push-in lento z0→z1 (o 'respiro' de todo plano)."""
    def fn(f, t, p, t0, t1):
        c = clip(name)
        st = (t - t0) * speed
        idx = (src0 - st) * c.fps if rev else (src0 + st) * c.fps
        img = place(c.get(idx), z0 + (z1 - z0) * p, cx, cy, blur_x=blur_x)
        return img * bright
    return fn

def freeze(name, src):
    def fn(f, t, p, t0, t1):
        c = clip(name); return place(c.get(src * c.fps), 1.0)
    return fn

def cardfn(ghost=True, leak=None):
    """Cartão escuro #111314 (+ script fantasma, + light leak entre leak[0] e leak[1])."""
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

def negative(name, src, z=1.18, cy=0.70):
    def fn(f, t, p, t0, t1):
        c = clip(name)
        img = place(c.get(src * c.fps), z, cy=cy)
        l = img.mean(axis=2, keepdims=True)
        return FLASH * 0.25 + (1 - l) * FLASH * 0.85
    return fn

def burst(items, frames_each, corners=False):
    """Rajada: items=[(clipe, s), ...], cada um por frames_each quadros (2-3). corners=moldura viewfinder."""
    def fn(f, t, p, t0, t1):
        k = int((f - fr(t0)) // frames_each); k = min(k, len(items) - 1)
        name, src = items[k]
        c = clip(name)
        img = place(c.get(src * c.fps + (f - fr(t0)) % frames_each), 1.06)
        img = grade(img, name in BW)
        if corners: img = corner_squares(img, (70, 70, W - 70, H - 70))
        return img
    return fn

def shrink(name, src, scale=0.46):
    """O mundo fica pequeno: imagem reduzida no centro com 4 quadradinhos nos cantos."""
    def fn(f, t, p, t0, t1):
        c = clip(name)
        img = grade(place(c.get((src + (t - t0)) * c.fps), 1.0), name in BW)
        small = cv2.resize(img, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
        out = np.zeros((H, W, 3), np.float32) + 0.02
        y0 = (H - small.shape[0]) // 2; x0 = (W - small.shape[1]) // 2
        out[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
        b = int(min(W, H) * 0.31)
        return corner_squares(out, (W / 2 - b, H / 2 - b, W / 2 + b, H / 2 + b))
    return fn

def aspect_anim(name, src, ta, tb, r0=9 / 16, r1=21 / 9):
    """Janela que anima de uma proporção para outra (ex.: 'do vertical ao 21:9')."""
    def fn(f, t, p, t0, t1):
        q = ease_io((t - ta) / (tb - ta))
        h0 = 0.86 * H; w0 = h0 * r0
        w1 = 0.96 * W; h1 = w1 / r1
        ww = w0 + (w1 - w0) * q; hh = h0 + (h1 - h0) * q
        c = clip(name)
        win = grade(place(c.get((src + (t - t0)) * c.fps), 1.02, out_w=int(ww), out_h=int(hh)))
        out = np.zeros((H, W, 3), np.float32) + 0.03
        x0 = int((W - win.shape[1]) / 2); y0 = int((H - win.shape[0]) / 2)
        out[y0:y0 + win.shape[0], x0:x0 + win.shape[1]] = win
        return corner_squares(out, (x0 - 12, y0 - 12, x0 + win.shape[1] + 12, y0 + win.shape[0] + 12), s=12)
    return fn

def first_last(name, ta, tb, hold_corners=True):
    """Primeiro e último quadro (modo first+last do motor): segura o wide, rampa de velocidade com motion
    blur e chega no close a ~1x. NÃO congelar no fim: corte o plano em tb, ainda em movimento."""
    def src_at(c, t):
        q = min(1, max(0, (t - ta) / (tb - ta)))
        w = (FPS * (tb - ta)) / (c.n - 3)          # inclinação = 1x nas pontas
        e = q * q * (3 - 2 * q) * (1 - w) + q * w
        return 1 + e * (c.n - 3)
    def fn(f, t, p, t0, t1):
        c = clip(name)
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
        img = grade(place(img, 1.0))
        if t < ta and hold_corners:
            img = corner_squares(img * 0.94, (64, 64, W - 64, H - 64))
        return img
    return fn

def giant(word, t0g, t1g, size=None):
    """O ÚNICO momento de letra gigante: palavra maior que a tela, câmera trava da esquerda p/ direita, bordas
    desfocadas (profundidade de campo rasa)."""
    size = size or int(640 * H / 1080)
    big = {}
    def fn(f, t, p, t0, t1):
        if not big:
            big["v"] = render_word(word, F_MED, size, -0.035 * size)
        a, pad, wpx, asc = big["v"]
        q = ease_out((t - t0g) / (t1g - t0g))
        x_start = W * 0.14; x_end = W - wpx - W * 0.10
        x = x_start + (x_end - x_start) * q
        img = card(f, ghost=False)
        layer = np.zeros((H, W), np.float32)
        paste_alpha(layer, a, int(x - pad), int(H * 0.5 + size * 0.36 - asc - pad))
        blurred = cv2.GaussianBlur(layer, (0, 0), 11)
        m = np.clip((np.abs(xx - W / 2) / (W / 2) - 0.25) / 0.75, 0, 1)
        lay = layer * (1 - m) + blurred * m
        out = img * (1 - lay[..., None]) + CREAM * lay[..., None]
        out += CREAM * (blur_small(lay, 18) * 0.35 + blur_small(lay, 50) * 0.25)[..., None]
        return out
    return fn

def ending(bg_clip, t_bg, src0=0.4, z=1.12, cy=0.42):
    """Cartão final: fundo (nuvens/céu) revela de cima para baixo atrás do logo."""
    def fn(f, t, p, t0, t1):
        img = card(f, ghost=False)
        if t >= t_bg:
            q = ease_io((t - t_bg) / 2.0)
            c = clip(bg_clip)
            bg = grade(place(c.get((t - t_bg) * c.fps + src0 * c.fps), z, cy=cy))
            m = np.clip((1 - yy / H) * 1.6 - (1 - q) * 1.2, 0, 1)[..., None] * (0.35 + 0.65 * q)
            img = img * (1 - m) + bg * m * 1.25
        return img
    return fn

# ---- overlays prontos
def opening_typed(text, t_card0, t_flash, size=58, t0=None, step=0.045):
    """Abertura da referência: texto datilografado no cartão escuro (com script fantasma acendendo),
    depois 1 quadro de flash creme com o texto invertido em escuro."""
    t0 = t_card0 + 0.10 if t0 is None else t0
    def fn(f, t, img, is_flash):
        if t_card0 <= t < t_flash:
            ramp = max(0, (t - (t_flash - 0.16)) / 0.16) * 0.9
            img = composite_typed(img, text, 0.5, 0.5, size, t0, step, t, glow_ramp=ramp)
            img = img + ghost_script(f)[..., None] * ramp * 0.06
        elif is_flash and abs(t - t_flash) < 0.03:
            img = composite_typed(img, text, 0.5, 0.5, size, -1, 0, 1.0, color=DARKTXT)
        return img
    fn.typed = (text, t0, step)
    return fn

def closing_url(url, t0, sub=None, y=0.585, size=64, step=0.08, sub_size=22, sub_y=0.512):
    """Fecho: endereço datilografado letra a letra, letra nova tingida de azul-petróleo; linha pequena acima."""
    sub_lay = {}
    def fn(f, t, img, is_flash):
        if t >= t0 - 0.12:
            img = composite_typed(img, url, 0.5, y, size, t0, step, t, tint=TEAL)
            if sub and t >= t0:
                if "v" not in sub_lay: sub_lay["v"] = layout([[(sub, "r", 0)]], size=sub_size, y=sub_y)
                img = composite_text(img, sub_lay["v"], t, bloom=False, base_glow=0.12)
        return img
    fn.typed = (url, t0, step); fn.sub = (sub, t0)
    return fn

# ------------------------------------------------------------------- quadro
FADE_OUT = 0.16      # só os últimos 4 quadros escurecem (logo + URL ficam até o fim)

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
    if kind in ("play", "freeze"):
        img = grade(img, bw)
        if bw:
            rng = np.random.default_rng(f)
            img = img * (1 + rng.normal(0, 0.022))          # flicker
            if weave:
                dx, dy = rng.normal(0, 1.1, 2)
                img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    is_flash = kind == "flashfn"
    for ov in OVERLAYS:
        img = ov(f, t, img, is_flash)
    for (a0, a1, key, opt) in TEXTS:
        if a0 - 1e-6 <= t < a1 - 1e-6 and not is_flash:
            img = composite_text(img, L(key), t, **opt)
    if not is_flash:
        img = halation(img, HALATION if not bw else HALATION_BW)
        img = img * VIGNETTE
    if t >= DUR - FADE_OUT:
        img = img * max(0.0, 1 - (t - (DUR - FADE_OUT)) / FADE_OUT)
        img = np.maximum(img, 0.012)
    img = grain(img, f, GRAIN if not is_flash else GRAIN_FLASH)
    return np.clip(img, 0, 1)

def render(f0, f1, out):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write((frame(f) * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 50 == 0: print(out, f, flush=True)
    p.stdin.close(); p.wait()

def check():
    """Furos e sobreposições na linha do tempo, texto fora da tela."""
    probs = []
    sh = sorted(SHOTS, key=lambda s: s[0])
    if sh[0][0] > 1e-6: probs.append(f"buraco no início: 0 → {sh[0][0]}")
    for a, b in zip(sh, sh[1:]):
        if abs(a[1] - b[0]) > 1e-6: probs.append(f"plano termina {a[1]} e o próximo começa {b[0]}")
    if sh[-1][1] < DUR - 1e-6: probs.append(f"último plano termina {sh[-1][1]} < DUR {DUR}")
    for (a0, a1, key, opt) in TEXTS:
        for wd in L(key):
            h, w = wd["a"].shape
            if wd["x"] < 0 or wd["y"] < 0 or wd["x"] + w > W or wd["y"] + h > H:
                probs.append(f"texto '{wd['txt']}' ({key}) encosta/sai da tela")
            if wd["t"] > a1: probs.append(f"palavra '{wd['txt']}' ({key}) acende em {wd['t']:.2f} depois do fim {a1}")
    print("\n".join(probs) if probs else "linha do tempo ok")
    return probs

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "nf":
        print(NF)
    elif cmd == "check":
        check()
    elif cmd == "still":
        os.makedirs(f"{ROOT}/render", exist_ok=True)
        for t in map(float, sys.argv[2:]):
            im = frame(fr(t))
            out = f"{ROOT}/render/still_{t:06.2f}.jpg"
            cv2.imwrite(out, cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(out)
    elif cmd == "video":
        f0, f1 = int(sys.argv[2]), int(sys.argv[3])
        render(f0, min(f1, NF), sys.argv[4])
    else:
        print(__doc__)
