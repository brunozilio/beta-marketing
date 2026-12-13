"""Telas de motion design CLEAN / PREMIUM (estilo editorial premium: papel off-white, Articulat CF italica, metal escuro,
linhas finas, easing longo). Cada tela recebe t (s) e devolve RGB float32 1080x1920.
- diversify(t, T): um bloco unico se divide em 6 placas que se espalham numa grade (diversificar)
- queda(t, T): comparacao imposto x queda do mercado: barra fina do imposto + grafico de linha caindo com contador -30..-50%"""
import os, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
# pasta das fontes Articulat CF: FONTES_DIR, acervo/fontes na raiz do projeto, as pastas de fontes do sistema (Mac, Windows)
_RAIZ = Path(__file__).resolve().parents[4]          # pasta que contém .claude
_ACERVO_F = os.path.join(os.environ.get("ACERVO", str(_RAIZ / "acervo")), "fontes")
_FW_CANDS = [os.environ.get("FONTES_DIR", ""), _ACERVO_F, os.path.expanduser("~/Library/Fonts"), "/Library/Fonts",
             "/System/Library/Fonts", "/System/Library/Fonts/Supplemental",
             os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")]
FW = next((d for d in _FW_CANDS if d and os.path.exists(os.path.join(d, "ArticulatCF-BoldOblique.otf"))), _ACERVO_F) + "/"
FL, FB, FD = FW + "ArticulatCF-ExtraLightOblique.otf", FW + "ArticulatCF-BoldOblique.otf", FW + "ArticulatCF-DemiBoldOblique.otf"
# sem a Articulat CF (paga), usa a Inter Tight Italic do acervo (livre, variável) no peso equivalente
_SUBST = os.path.join(_ACERVO_F, "InterTight-Italic.ttf")
_PESO = {"ExtraLight": 200, "Bold": 700, "DemiBold": 600}
_F = {}
def fo(p, s):
    k = (p, int(s))
    if k not in _F:
        if os.path.exists(p):
            _F[k] = ImageFont.truetype(p, int(s))
        elif os.path.exists(_SUBST):
            f = ImageFont.truetype(_SUBST, int(s))
            peso = _PESO.get(os.path.basename(p).replace("ArticulatCF-", "").replace("Oblique.otf", ""), 400)
            try: f.set_variation_by_axes([peso])
            except Exception: pass
            _F[k] = f
        else:
            sys.exit(f"motion_telas: falta a fonte {os.path.basename(p)}. Ponha as Articulat CF em acervo/fontes/ ou aponte FONTES_DIR para a pasta delas.")
    return _F[k]
def cl(x): return min(1.0, max(0.0, x))
def eio(p):                                  # easeInOutCubic
    p = cl(p); return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2
def eout(p): p = cl(p); return 1 - (1 - p) ** 4
_BG = {}
def papel(t, t0, t1):
    if "bg" not in _BG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
        g = np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 0.8)
        _BG["bg"] = (np.dstack([248 - 0 * r, 246 - 0 * r, 241 - 0 * r]) * (1 - 0.22 * r)[..., None] + 2.2 * g[..., None], xx, yy)
    bg, xx, yy = _BG["bg"]; img = bg.copy()
    q = cl((t - t0) / max(0.1, t1 - t0)); pos = -600 + q * (W + H + 900)
    img *= (1 + 0.05 * np.exp(-((xx * 0.55 + yy * 0.45 - pos) / 300) ** 2))[..., None]
    return img
def texto(img, s, x, y, f, tam, cor=(18, 18, 20), a=1.0, anchor="ls", tr=-0.02):
    if a <= 0.01 or not s: return
    lay = Image.new("L", (W, H), 0); d = ImageDraw.Draw(lay); F = fo(f, tam); xx = x
    if anchor == "ms":
        wt = sum(F.getlength(c) for c in s) + tr * tam * (len(s) - 1); xx = x - wt / 2
    for c in s: d.text((xx, y), c, font=F, fill=255, anchor="ls"); xx += F.getlength(c) + tr * tam
    m = np.asarray(lay).astype(np.float32) / 255 * a
    img[:] = img * (1 - m[..., None]) + np.asarray(cor, np.float32) * m[..., None]
def metal(img, s, x, y, tam, a=1.0, anchor="ls"):
    """palavra em metal escuro com sombra suave (mesma linguagem do lettering)"""
    if a <= 0.01: return
    lay = Image.new("L", (W, H), 0); d = ImageDraw.Draw(lay); F = fo(FB, tam); tr = -0.045
    wt = sum(F.getlength(c) for c in s) + tr * tam * (len(s) - 1); xx = x - wt / 2 if anchor == "ms" else x
    for c in s: d.text((xx, y), c, font=F, fill=255, anchor="ls"); xx += F.getlength(c) + tr * tam
    m = np.asarray(lay).astype(np.float32) / 255 * a
    sh = np.roll(np.roll(cv2.GaussianBlur(m, (0, 0), 9), 12, 0), 8, 1) * 0.18
    img[:] = img * (1 - sh[..., None])
    ys = np.nonzero(m.max(1) > 0.05)[0]; y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, 1)
    rr = np.clip((np.arange(H, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    face = np.asarray((84, 84, 90), np.float32) + (np.asarray((14, 14, 16), np.float32) - np.asarray((84, 84, 90), np.float32)) * rr
    img[:] = img * (1 - m[..., None]) + face * m[..., None]
def caixa(img, x0, y0, x1, y1, cor, a=1.0, r=18, sombra=True):
    if a <= 0.01 or x1 - x0 < 2 or y1 - y0 < 2: return
    m = np.zeros((H, W), np.float32); x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1); r = int(min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1, -1, cv2.LINE_AA); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1, -1, cv2.LINE_AA)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
    m *= a
    if sombra:
        sh = np.roll(cv2.GaussianBlur(m, (0, 0), 22), 18, 0) * 0.20; img[:] = img * (1 - sh[..., None])
    img[:] = img * (1 - m[..., None]) + np.asarray(cor, np.float32) * m[..., None]
def linha(img, pts, cor, esp=3, a=1.0):
    if len(pts) < 2 or a <= 0.01: return
    m = np.zeros((H, W), np.float32); cv2.polylines(m, [np.int32(np.round(pts))], False, 1, esp, cv2.LINE_AA)
    m *= a; img[:] = img * (1 - m[..., None]) + np.asarray(cor, np.float32) * m[..., None]

def icone(nome, cx, cy, tam=64, cor=(30, 30, 34), a=1.0, img=None, esp=5):
    """icones de linha minimalistas: grafico, casa, documento, chave, moeda"""
    S = 4; c = np.zeros((tam * 2 * S, tam * 2 * S), np.uint8); o = tam * S; u = tam * S / 64.0
    L = lambda pts, fech=False: cv2.polylines(c, [np.int32([(o + x * u, o + y * u) for x, y in pts])], fech, 255, int(esp * S), cv2.LINE_AA)
    if nome == "grafico":
        L([(-40, 34), (40, 34)]); L([(-36, 22), (-14, 0), (4, 12), (34, -26)]); L([(18, -26), (34, -26), (34, -10)])
    elif nome == "casa":
        L([(-38, -2), (0, -36), (38, -2)]); L([(-28, -10), (-28, 34), (28, 34), (28, -10)]); L([(-8, 34), (-8, 12), (8, 12), (8, 34)])
    elif nome == "documento":
        L([(-26, -36), (14, -36), (28, -22), (28, 36), (-26, 36)], True); L([(-14, -12), (16, -12)]); L([(-14, 4), (16, 4)]); L([(-14, 20), (6, 20)])
    elif nome == "chave":
        cv2.circle(c, (int(o - 18 * u), int(o)), int(16 * u), 255, int(esp * S), cv2.LINE_AA); L([(-2, 0), (38, 0)]); L([(26, 0), (26, 14)]); L([(36, 0), (36, 10)])
    elif nome == "pessoa":
        cv2.circle(c, (o, int(o - 16 * u)), int(15 * u), 255, int(esp * S), cv2.LINE_AA)
        cv2.ellipse(c, (o, int(o + 34 * u)), (int(30 * u), int(30 * u)), 0, 180, 360, 255, int(esp * S), cv2.LINE_AA)
    elif nome == "balanca":
        L([(0, -36), (0, 34)]); L([(-22, 34), (22, 34)]); L([(-34, -24), (34, -24)])
        L([(-34, -24), (-44, 4), (-24, 4), (-34, -24)]); L([(34, -24), (24, 4), (44, 4), (34, -24)])
    elif nome == "calc":
        L([(-26, -36), (26, -36), (26, 36), (-26, 36)], True); L([(-16, -24), (16, -24), (16, -10), (-16, -10)], True)
        for yy_ in (6, 22):
            for xx_ in (-14, 0, 14): cv2.circle(c, (int(o + xx_ * u), int(o + yy_ * u)), int(3 * u), 255, -1, cv2.LINE_AA)
    elif nome == "moeda":
        cv2.circle(c, (o, o), int(34 * u), 255, int(esp * S), cv2.LINE_AA); cv2.circle(c, (o, o), int(22 * u), 255, int(max(1, esp * S * 0.5)), cv2.LINE_AA)
        L([(0, -12), (0, 12)])
    m = cv2.resize(c, (tam * 2, tam * 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * a
    x0, y0 = int(cx - tam), int(cy - tam); h_, w_ = m.shape
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h_)
    if xb <= xa or yb <= ya: return
    mm = m[ya - y0:yb - y0, xa - x0:xb - x0]; reg = img[ya:yb, xa:xb]
    reg[:] = reg * (1 - mm[..., None]) + np.asarray(cor, np.float32) * mm[..., None]
def _anel(r_in, r_out, a0, a1, cx, cy, ss=2):
    """mascara AA de um setor de anel (graus, 0 = topo, sentido horario)"""
    m = np.zeros((H * ss // 2, W * ss // 2), np.float32)
    k = ss / 2; c = (int(cx * k), int(cy * k))
    cv2.ellipse(m, c, (int(r_out * k), int(r_out * k)), -90, a0, a1, 1, -1, cv2.LINE_AA)
    cv2.ellipse(m, c, (int(r_in * k), int(r_in * k)), -90, a0 - 1, a1 + 1, 0, -1, cv2.LINE_AA)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) if ss != 2 else m
def diversify(t, T):
    """um disco unico (o patrimonio concentrado) se abre em anel com 5 fatias que se afastam do centro (explode),
    cada fatia com textura metalica propria, linha fina guia e rotulo; centro conta 1 -> 5. Papel claro, luz passando."""
    t0, t1 = T["t0"], T["t1"]; img = papel(t, t0, t1)
    texto(img, "where people know they need to", W / 2, 400, FL, 54, a=eout((t - t0) / 0.5), anchor="ms")
    metal(img, "diversify", W / 2, 590, 200, a=eout((t - T["t_div"]) / 0.35), anchor="ms")
    cx, cy, R = W / 2, 1060, 300
    a_in = eout((t - t0 - 0.2) / 0.6)
    p = eio((t - T["t_div"]) / 1.4)                                       # abre
    rot = -40 * (1 - eio((t - t0) / max(0.1, T["t_div"] + 1.6 - t0)))      # giro lento que assenta
    segs = [("grafico", 34, (30, 30, 33)), ("casa", 22, (74, 74, 80)), ("documento", 18, (128, 128, 136)),
            ("chave", 14, (176, 168, 150)), ("moeda", 12, (210, 206, 198))]
    # sombra do conjunto
    disco = np.zeros((H, W), np.float32); cv2.circle(disco, (int(cx), int(cy + 26)), int(R * (1 + 0.08 * p)), 1, -1, cv2.LINE_AA)
    sh = cv2.GaussianBlur(disco, (0, 0), 30) * 0.18 * a_in; img[:] = img * (1 - sh[..., None])
    ang = rot
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for k, (lab, pc, cor) in enumerate(segs):
        da = 360 * pc / 100; mid = np.radians(ang + da / 2 - 90)
        pk = eio((p - k * 0.07) / 0.75); off = 34 * pk; gap = 2.2 * pk
        ox, oy = cx + off * np.cos(mid), cy + off * np.sin(mid)
        r_in = R * 0.52 * pk                                               # disco cheio -> anel
        m = _anel(r_in, R, ang + gap, ang + da - gap, ox, oy) * a_in
        # textura metal: rampa radial + luz direcional
        d = np.sqrt((xx - ox) ** 2 + (yy - oy) ** 2) / R
        luz = 1 + 0.18 * np.cos(np.arctan2(yy - oy, xx - ox) + 2.3) * pk - 0.10 * d
        cor_k = np.asarray((28, 28, 31), np.float32) + (np.asarray(cor, np.float32) - np.asarray((28, 28, 31), np.float32)) * pk   # disco unico -> fatias
        face = cor_k[None, None, :] * luz[..., None]
        img[:] = img * (1 - m[..., None]) + np.clip(face, 0, 255) * m[..., None]
        # aresta fina clara
        ar = np.clip(m - cv2.erode(m, np.ones((3, 3), np.uint8)), 0, 1) * 0.5 * pk
        img[:] = img * (1 - ar[..., None]) + 250 * ar[..., None]
        # icone de linha DENTRO da fatia (claro sobre escuro, escuro sobre claro) + percentual pequeno embaixo
        al = eout((t - T["t_div"] - 0.9 - k * 0.12) / 0.5)
        if al > 0.01:
            rr_ = R * 0.76; ix, iy = ox + rr_ * np.cos(mid), oy + rr_ * np.sin(mid)
            claro = sum(cor) / 3 > 140; ci = (28, 28, 32) if claro else (246, 246, 248)
            sc = 0.6 + 0.4 * eout((t - T["t_div"] - 0.9 - k * 0.12) / 0.35)
            icone(lab, ix, iy - 14, int(50 * sc), cor=ci, a=al, img=img, esp=5)
            texto(img, f"{pc}%", ix, iy + 58, FD, 34, cor=ci, a=al, anchor="ms")
        ang += da
    # centro: 1 -> 5 classes
    ac = eout((t - T["t_div"] - 0.2) / 0.4)
    if ac > 0.01:
        n = 1 + int(round(4 * eio((t - T["t_div"] - 0.2) / 1.2)))
        metal(img, str(n), cx, cy + 40, 120, a=ac, anchor="ms")
        texto(img, "asset classes" if n > 1 else "asset class", cx, cy + 96, FL, 36, cor=(60, 60, 66), a=ac, anchor="ms")
    texto(img, "or divest of the", W / 2, 1560, FL, 56, a=eout((t - T["t_divest"]) / 0.4), anchor="ms")
    metal(img, "financial markets,", W / 2, 1680, 96, a=eout((t - T["t_mkt"]) / 0.35), anchor="ms")
    z = 1 + 0.04 * eio((t - t0) / max(0.1, t1 - t0)); M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def queda(t, T):
    """T: t0,t1, t_so, t_but, t_cap, t_or, t_drop, t_30, t_50 -> imposto (barra pequena) x queda do mercado (linha + contador)"""
    t0, t1 = T["t0"], T["t1"]; img = papel(t, t0, t1)
    texto(img, "so you may pay the taxes,", W / 2, 360, FL, 54, a=eout((t - T["t_so"]) / 0.4), anchor="ms")
    texto(img, "but would you rather pay", W / 2, 430, FL, 54, a=eout((t - T["t_but"]) / 0.4), anchor="ms")
    metal(img, "capital gains taxes,", W / 2, 560, 104, a=eout((t - T["t_cap"]) / 0.35), anchor="ms")
    # painel do grafico
    X0, X1, Y0, Y1 = 130, 950, 760, 1420
    ag = eout((t - t0 - 0.3) / 0.6)                            # grafico ja presente desde o inicio da tela
    for k in range(5):                                         # grade fina
        y = Y0 + k * (Y1 - Y0) / 4; linha(img, [(X0, y), (X1, y)], (200, 198, 192), 1, a=ag * 0.9)
    linha(img, [(X0, Y1), (X1, Y1)], (40, 40, 44), 2, a=ag)
    # barra do imposto (pequena, ao lado esquerdo)
    pb = eio((t - T["t_but"]) / 0.9); bh = 0.20 * (Y1 - Y0) * pb
    caixa(img, X0 + 40, Y1 - bh, X0 + 190, Y1, (176, 168, 150), a=ag, r=8, sombra=False)
    texto(img, "tax", X0 + 115, Y1 + 56, FD, 36, cor=(60, 60, 64), a=ag, anchor="ms")
    texto(img, "~20%", X0 + 115, Y1 - bh - 18, FD, 40, cor=(60, 60, 64), a=eout((t - T["t_but"] - 0.7) / 0.3), anchor="ms")
    # linha do mercado: sobe um pouco e despenca
    pl = eio((t - T["t_or"]) / 0.9); pd = eio((t - T["t_drop"]) / 1.2)
    xs = np.linspace(X0 + 260, X1 - 30, 60); base = Y0 + 0.15 * (Y1 - Y0)
    ys = base + 18 * np.sin(np.linspace(0, 6, 60)) - np.linspace(0, 40, 60)
    queda_ = (0.30 + 0.20 * eio((t - T["t_30"]) / 0.9)) * (Y1 - Y0) * 1.3
    ys = ys + np.clip((np.linspace(0, 1, 60) - 0.55) / 0.45, 0, 1) ** 1.6 * queda_ * pd
    n = int(60 * pl); n = n if n >= 6 else 0; pts = list(zip(xs[:n], ys[:n]))
    linha(img, pts, (18, 18, 20), 5, a=1.0)
    if n >= 3:
        px, py = pts[-1]; cv2.circle(img, (int(px), int(py)), 11, (18, 18, 20), -1, cv2.LINE_AA)
    texto(img, "market", X0 + 260, Y1 + 56, FD, 36, cor=(60, 60, 64), a=eout((t - T["t_or"]) / 0.4))
    # contador -30% -> -50%
    if t >= T["t_30"]:
        v = 30 + 20 * eio((t - T["t_30"]) / max(0.3, T["t_50"] - T["t_30"] + 0.25))
        metal(img, f"-{int(round(v))}%", W / 2, 1660, 210, a=eout((t - T["t_30"]) / 0.25), anchor="ms")
    texto(img, "or would you want to see that market drop", W / 2, 1760, FL, 40, a=eout((t - T["t_or"]) / 0.4) * 0.9, anchor="ms")
    z = 1 + 0.035 * eio((t - t0) / max(0.1, t1 - t0)); M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def no(img, cx, cy, r, nome, a, escuro=True, rotulo=None, ra=1.0):
    """no da rede: disco (escuro ou claro) com sombra + icone de linha + rotulo pequeno"""
    if a <= 0.01: return
    rr = r * (0.6 + 0.4 * eout(a))
    m = np.zeros((H, W), np.float32); cv2.circle(m, (int(cx), int(cy)), int(rr), 1, -1, cv2.LINE_AA); m *= cl(a * 1.4)
    sh = np.roll(cv2.GaussianBlur(m, (0, 0), 16), 12, 0) * 0.22; img[:] = img * (1 - sh[..., None])
    cor = (28, 28, 32) if escuro else (236, 232, 222)
    img[:] = img * (1 - m[..., None]) + np.asarray(cor, np.float32) * m[..., None]
    if not escuro:
        ar = np.clip(m - cv2.erode(m, np.ones((3, 3), np.uint8)), 0, 1) * 0.6; img[:] = img * (1 - ar[..., None]) + 60 * ar[..., None]
    icone(nome, cx, cy, int(rr * 0.55), cor=(246, 246, 248) if escuro else (30, 30, 34), a=cl(a * 1.4), img=img, esp=4)
    if rotulo: texto(img, rotulo, cx, cy + rr + 50, FD, 38, cor=(36, 36, 40), a=cl((a - 0.3) * 1.6) * ra, anchor="ms")
def ligacao(img, x0, y0, x1, y1, p, a=1.0):
    """linha fina que se desenha de (x0,y0) ate (x1,y1) com ponto na ponta"""
    if p <= 0.01: return
    xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    linha(img, [(x0, y0), (xe, ye)], (40, 40, 44), 3, a=a)
    cv2.circle(img, (int(xe), int(ye)), 6, (40, 40, 44), -1, cv2.LINE_AA)
def rede(t, T):
    """modo 'advisors': o dono no centro; CPA e advogado entram e se ligam a ele (coordenacao).
       modo 'bench': a rede cresce (6 recursos em arco) e tudo flui para 'future clients'."""
    t0, t1 = T["t0"], T["t1"]; img = papel(t, t0, t1)
    if T["modo"] == "advisors":
        texto(img, "hey, do you mind,", W / 2, 360, FL, 54, a=eout((t - T["t_hey"]) / 0.4), anchor="ms")
        texto(img, "if we talk to your", W / 2, 430, FL, 54, a=eout((t - T["t_talk"]) / 0.4), anchor="ms")
        a_cpa = eout((t - T["t_cpa"]) / 0.35); a_att = eout((t - T["t_att"]) / 0.35)
        metal(img, "CPA?", W / 2, 580, 150, a=a_cpa * (1 - a_att), anchor="ms")
        metal(img, "attorney", W / 2, 580, 150, a=a_att, anchor="ms")
        cx, cy, RO = W / 2, 1150, 330
        # orbita fina que se desenha + segunda orbita tracejada girando devagar
        po = eio((t - t0 - 0.1) / 1.0)
        if po > 0.01:
            m = np.zeros((H, W), np.float32)
            cv2.ellipse(m, (int(cx), int(cy)), (RO, RO), -90, 0, 360 * po, 1, 2, cv2.LINE_AA)
            img[:] = img * (1 - 0.55 * m[..., None]) + 60 * 0.55 * m[..., None]
            m2 = np.zeros((H, W), np.float32); rot = (t - t0) * 8
            for k in range(48):
                a0 = rot + k * 7.5; cv2.ellipse(m2, (int(cx), int(cy)), (RO + 70, RO + 70), 0, a0, a0 + 2.5, 1, 2, cv2.LINE_AA)
            img[:] = img * (1 - 0.25 * po * m2[..., None]) + 90 * 0.25 * po * m2[..., None]
        nos = [("grafico", "ADVISOR", 90, T["t_hey"] + 0.5), ("calc", "CPA", 215, T["t_cpa"]), ("balanca", "ATTORNEY", 325, T["t_att"])]
        RC, RN = 118, 84
        for ic, lab, ang, tt in nos:                                         # ligacoes de borda a borda (nunca cruzam rotulos)
            ar = np.radians(ang); ux, uy = np.cos(ar), np.sin(ar)
            x, y = cx + RO * ux, cy + RO * uy
            ligacao(img, x - RN * ux, y - RN * uy, cx + RC * ux, cy + RC * uy, eio((t - tt - 0.2) / 0.5), a=0.85)
        no(img, cx, cy, RC, "pessoa", eout((t - t0 - 0.2) / 0.5), escuro=True)
        texto(img, "YOU, THE OWNER", cx, cy - RC - 34, FD, 30, cor=(40, 40, 44), a=eout((t - t0 - 0.5) / 0.4), anchor="ms", tr=0.12)
        for ic, lab, ang, tt in nos:
            ar = np.radians(ang); x, y = cx + RO * np.cos(ar), cy + RO * np.sin(ar)
            ak = eout((t - tt) / 0.45)
            if ak > 0.01 and t - tt < 0.8:                                     # pulso quando o no entra
                q = cl((t - tt) / 0.8); m = np.zeros((H, W), np.float32)
                cv2.circle(m, (int(x), int(y)), int(RN * (1 + 0.8 * q)), 1, 3, cv2.LINE_AA)
                img[:] = img * (1 - 0.5 * (1 - q) * m[..., None]) + 40 * 0.5 * (1 - q) * m[..., None]
            no(img, x, y, RN, ic, ak, escuro=False)
            ly = y + RN + 56 if np.sin(np.radians(ang)) > 0.3 else y - RN - 30
            texto(img, lab, x, ly, FD, 32, cor=(40, 40, 44), a=cl((ak - 0.3) * 1.6), anchor="ms", tr=0.12)
    else:
        texto(img, "because now we've actually", W / 2, 340, FL, 52, a=eout((t - t0) / 0.4), anchor="ms")
        texto(img, "now widened", W / 2, 408, FL, 52, a=eout((t - T["t_wid"]) / 0.4), anchor="ms")
        metal(img, "our bench", W / 2, 560, 160, a=eout((t - T["t_bench"]) / 0.35), anchor="ms")
        cx, cy, R = W / 2, 1020, 340
        ics = ["calc", "balanca", "grafico", "casa", "chave", "moeda"]
        for k, ic in enumerate(ics):
            ang = np.radians(-150 + k * 24 * 2.5); x, y = cx + R * np.cos(ang) * 1.0, cy + R * np.sin(ang) * 0.55
            ak = eout((t - t0 - 0.4 - k * 0.18) / 0.4)
            ligacao(img, x, y + 70, cx, 1390, eio((t - T["t_fut"] + 0.4 - k * 0.05) / 0.7), a=0.6)
            no(img, x, y, 70, ic, ak, escuro=(k % 2 == 0))
        no(img, cx, 1470, 90, "pessoa", eout((t - T["t_fut"]) / 0.4), escuro=True)
        texto(img, "of resources that we can bring to", W / 2, 1650, FL, 46, a=eout((t - T["t_res"]) / 0.4), anchor="ms")
        metal(img, "future clients.", W / 2, 1770, 104, a=eout((t - T["t_fut"] - 0.1) / 0.35), anchor="ms")
    z = 1 + 0.04 * eio((t - t0) / max(0.1, t1 - t0)); M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
