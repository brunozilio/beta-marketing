"""Identidade visual dos shorts da cliente (ex1 lettering + ex2 paleta azul/branco + fundamentos da edição premium).
Tudo em 1080x1920. Texto rasterizado com PIL (Inter variável no tamanho óptico Display + PT Serif itálica)."""
import os, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "fontes")
OW, OH = 1080, 1920

# ---------------------------------------------------------------- paleta
BRANCO = (245, 247, 250)
AZUL_CEU = (20, 174, 245)       # #14AEF5  destaque (ex2 BOOST/Best)
AZUL_ROYAL = (8, 85, 224)       # #0855E0  telas (ex2)
AZUL_TINTA = (11, 74, 196)      # #0B4AC4  texto azul sobre branco (mais contraste que o céu)
CINZA = (78, 83, 91)            # #4E535B  texto sobre branco/papel
CINZA_CLARO = (150, 156, 166)
VERMELHO = (232, 51, 10)        # #E8330A  alerta (no máximo 1x por vídeo)
PRETO_TXT = (28, 31, 36)

# ---------------------------------------------------------------- fontes
# estilo: (arquivo, eixos variáveis [opsz, wght] ou None, tracking em fração do corpo)
FONTES = {
    "light":    (f"{F}/Inter.ttf", [32, 300], -0.012),          # ligação (no lugar da serifa)
    "regular":  (f"{F}/Inter.ttf", [32, 430], -0.020),
    "medium":   (f"{F}/Inter.ttf", [32, 520], -0.022),
    "semibold": (f"{F}/Inter.ttf", [32, 610], -0.026),
    "bold":     (f"{F}/Inter.ttf", [32, 720], -0.032),
    "black":    (f"{F}/Inter.ttf", [32, 900], -0.032),          # Inter Black: palavra-chave
    "m_light":  (f"{F}/montserrat/Montserrat-Light.ttf", None, -0.004),     # Montserrat: linhas de apoio
    "m_medium": (f"{F}/montserrat/Montserrat-Medium.ttf", None, -0.010),
    "m_semi":   (f"{F}/montserrat/Montserrat-SemiBold.ttf", None, -0.012),
    "m_bold":   (f"{F}/montserrat/Montserrat-Bold.ttf", None, -0.022),
    "caps":     (f"{F}/Inter.ttf", [32, 640], +0.075),          # caixa-alta espaçada das linhas de apoio
    "serif":    (f"{F}/ptserif/PTF56F.ttf", None, -0.004),     # PT Serif Italic
    "serifb":   (f"{F}/ptserif/PTF76F.ttf", None, -0.008),     # PT Serif Bold Italic
}

@functools.lru_cache(maxsize=256)
def fonte(estilo, tam):
    p, eixos, _ = FONTES[estilo]
    f = ImageFont.truetype(p, max(4, int(round(tam))))
    if eixos: f.set_variation_by_axes(eixos)
    return f

@functools.lru_cache(maxsize=2048)
def layout(txt, estilo, tam):
    """(posições x de cada caractere, largura, l, t, b) com kerning + tracking"""
    f = fonte(estilo, tam); trk = FONTES[estilo][2] * tam
    pos = [(ch, f.getlength(txt[:i]) + i * trk) for i, ch in enumerate(txt)]
    larg = f.getlength(txt) + max(0, len(txt) - 1) * trk
    l, t, r, b = f.getbbox(txt, anchor="ls")
    return tuple(pos), larg, l, t, b

def largura(txt, estilo, tam):
    return layout(txt, estilo, tam)[1]

def mascara_texto(txt, estilo, tam, S=2):
    """alpha float32 do texto em supersample S (anti-alias melhor), devolve (alpha, ox, oy) na escala 1"""
    pos, larg, l, t, b = layout(txt, estilo, tam)
    pad = int(tam * 0.9) + 40
    w, h = int(larg - l + tam * 0.5) + 2 * pad, int(b - t) + 2 * pad
    im = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(im)
    f = fonte(estilo, tam * S)
    ox, oy = pad - l, pad - t
    for ch, x in pos:
        if ch != " ": d.text(((ox + x) * S, oy * S), ch, font=f, fill=255, anchor="ls")
    a = np.asarray(im, np.float32) / 255
    if S > 1: a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    return a, ox, oy

# ---------------------------------------------------------------- efeitos de texto
@functools.lru_cache(maxsize=512)
def raster(txt, estilo, tam, cor, efeito="sombra", cor_sombra=None):
    """RGB pré-multiplicado + alpha + âncora (ox, oy = esquerda/linha de base).
    efeito: 'sombra' (ex1: sombra escura difusa), 'glow' (ex2: bloom azul), 'longa' (ex2 recorte: sombra longa
    diagonal suave), 'extrude' (ex2 tela azul: sombra de extrusão), 'nada'"""
    a, ox, oy = mascara_texto(txt, estilo, tam)
    col = np.array(cor, np.float32) / 255
    h, w = a.shape
    rgb = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.float32)

    def over(c, m):
        nonlocal rgb, al
        rgb = c * m[..., None] + rgb * (1 - m[..., None]); al = m + al * (1 - m)

    if efeito == "sombra":
        s = cv2.GaussianBlur(np.roll(a, int(tam * 0.035) + 2, axis=0), (0, 0), max(6, tam * 0.11)) * 0.55
        s2 = cv2.GaussianBlur(a, (0, 0), max(16, tam * 0.30)) * 0.22
        over(np.zeros(3, np.float32), np.clip(s + s2, 0, 0.75))
    elif efeito == "glow":
        # sombra escura larga primeiro (separa do fundo claro), depois bloom da MESMA cor, contido
        s = cv2.GaussianBlur(a, (0, 0), max(14, tam * 0.22)) * 0.55
        s += cv2.GaussianBlur(np.roll(a, int(tam * 0.05) + 2, axis=0), (0, 0), max(6, tam * 0.08)) * 0.45
        over(np.array([0.0, 0.03, 0.10], np.float32), np.clip(s, 0, 0.72))
        g1 = cv2.GaussianBlur(a, (0, 0), max(2, tam * 0.030)) * 0.75
        g2 = cv2.GaussianBlur(a, (0, 0), max(10, tam * 0.13)) * 0.40
        over(np.clip(col * 1.08, 0, 1), np.clip(g1 + g2, 0, 1) * 0.70)
    elif efeito == "longa":
        cs = np.array(cor_sombra or (150, 165, 190), np.float32) / 255
        acc = np.zeros_like(a)
        n = 26
        for k in range(1, n + 1):          # sombra longa: soma de deslocamentos na diagonal
            dx = int(k * tam * 0.012); dy = int(k * tam * 0.016)
            acc = np.maximum(acc, np.roll(np.roll(a, dy, 0), dx, 1) * (1 - k / (n + 1)))
        acc = cv2.GaussianBlur(acc, (0, 0), max(6, tam * 0.08)) * 0.45
        over(cs, np.clip(acc, 0, 1))
    elif efeito == "extrude":
        cs = np.array(cor_sombra or (40, 60, 120), np.float32) / 255
        acc = np.zeros_like(a)
        for k in range(1, int(tam * 0.06) + 2):
            acc = np.maximum(acc, np.roll(np.roll(a, k, 0), k // 2, 1))
        soft = cv2.GaussianBlur(np.roll(a, int(tam * 0.10), 0), (0, 0), max(10, tam * 0.16)) * 0.35
        over(np.zeros(3, np.float32), np.clip(soft, 0, 0.6))
        over(cs, np.clip(acc, 0, 1) * 0.85)
    over(col, a)
    return rgb.astype(np.float32), al.astype(np.float32), ox, oy

# ---------------------------------------------------------------- composição
def colar(acc, rgb, alpha, x, y, mult=1.0):
    """over pré-multiplicado de (rgb, alpha) em acc=(C, A) na posição inteira (x, y)"""
    C, A = acc; H, W = A.shape
    h, w = alpha.shape
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if X1 <= X0 or Y1 <= Y0: return
    sx, sy = X0 - x, Y0 - y
    al = alpha[sy:sy + Y1 - Y0, sx:sx + X1 - X0] * mult
    co = rgb[sy:sy + Y1 - Y0, sx:sx + X1 - X0] * mult
    C[Y0:Y1, X0:X1] = co + C[Y0:Y1, X0:X1] * (1 - al[..., None])
    A[Y0:Y1, X0:X1] = al + A[Y0:Y1, X0:X1] * (1 - al)

def camada():
    return (np.zeros((OH, OW, 3), np.float32), np.zeros((OH, OW), np.float32))

def aplicar(img, acc):
    C, A = acc
    return img * (1 - A[..., None]) + C

# ---------------------------------------------------------------- curvas
def bezier(p1x, p1y, p2x, p2y):
    xs = np.linspace(0, 1, 2001)
    def bx(s): return 3 * (1 - s) ** 2 * s * p1x + 3 * (1 - s) * s ** 2 * p2x + s ** 3
    def by(s): return 3 * (1 - s) ** 2 * s * p1y + 3 * (1 - s) * s ** 2 * p2y + s ** 3
    X, Y = bx(xs), by(xs)
    return lambda t: float(np.interp(min(max(t, 0), 1), X, Y))

EASE = {"io": bezier(0.72, 0.0, 0.28, 1.0), "out": bezier(0.12, 0.55, 0.22, 1.0),
        "out3": lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3, "lin": lambda t: min(max(t, 0), 1)}

# ---------------------------------------------------------------- fundos
@functools.lru_cache(maxsize=4)
def fundo_azul(seed=3):
    """azul royal (#0855E0) com sombra de persiana desfocada na diagonal (ex2)"""
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
    base = np.array(AZUL_ROYAL, np.float32) / 255
    u = (xx * 0.80 + yy * 0.60)                                       # direção das ripas
    ripas = 0.5 + 0.5 * np.sign(np.sin(u / 34.0))
    jan = np.clip(1 - np.abs((xx * 0.6 - yy * 0.8) + 420) / 900, 0, 1) ** 0.6   # mancha da janela
    luz = cv2.GaussianBlur((ripas * jan).astype(np.float32), (0, 0), 22)
    v = 1 - 0.22 * (((xx - OW / 2) / OW) ** 2 + ((yy - OH * 0.45) / OH) ** 2) * 2.2
    img = base[None, None, :] * (0.78 + 0.30 * luz[..., None]) * v[..., None]
    rng = np.random.default_rng(seed)
    img += rng.standard_normal((OH, OW, 1)).astype(np.float32) * 0.006
    return np.clip(img, 0, 1).astype(np.float32)

@functools.lru_cache(maxsize=4)
def fundo_papel(seed=5):
    """papel claro com grade fina e luz de janela suave (ex1)"""
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
    img = np.ones((OH, OW, 3), np.float32) * np.array([0.925, 0.930, 0.937], np.float32)
    rng = np.random.default_rng(seed)
    fib = cv2.GaussianBlur(rng.standard_normal((OH, OW)).astype(np.float32), (0, 0), 1.2) * 0.012
    img += fib[..., None]
    g = np.zeros((OH, OW), np.float32)
    passo = 72
    for x in range(passo // 2, OW, passo): g[:, x] = 1
    for y in range(passo // 2, OH, passo): g[y, :] = 1
    g = cv2.GaussianBlur(g, (0, 0), 0.7)
    img -= g[..., None] * 0.10
    u = (xx * 0.62 - yy * 0.78)
    ripas = 0.5 + 0.5 * np.sign(np.sin(u / 46.0))
    jan = np.clip(1 - np.abs(xx * 0.78 + yy * 0.62 - 1100) / 950, 0, 1)
    sombra = cv2.GaussianBlur((1 - ripas * jan).astype(np.float32), (0, 0), 30)
    img *= (1 - 0.13 * sombra)[..., None]
    v = 1 - 0.10 * (((xx - OW / 2) / OW) ** 2 + ((yy - OH / 2) / OH) ** 2) * 2
    img *= v[..., None]
    return np.clip(img, 0, 1).astype(np.float32)

@functools.lru_cache(maxsize=2)
def fundo_branco():
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
    v = 1 - 0.035 * (((xx - OW * 0.6) / OW) ** 2 + ((yy - OH * 0.5) / OH) ** 2) * 2
    return np.clip(np.ones((OH, OW, 3), np.float32) * 0.992 * v[..., None], 0, 1).astype(np.float32)
