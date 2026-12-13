"""Letreiros no padrão VALIDADO da skill edit-falando (letreiros.py + motor.py), portados para o
motor desta receita (fonte vertical 4K, câmera eng/cam.py), copiados fielmente;
ÚNICA troca: sem serifa.
  bold  (Inter Tight Bold)            -> Montserrat Bold, branco
  light (Inter Tight Light Italic)    -> Montserrat Light, branco
  serif (Instrument Serif dourada)    -> Inter Black no azul-céu da identidade (o papel do destaque)
Tipologias: bloco (lateral encaixado com guias, rosto no outro lado), pilha (centrada encaixada), forte."""
import functools
import numpy as np, cv2
import base as B
import ident as I

FPS = B.FPS
OW, OH = B.OW, B.OH
MAP = {"bold": "m_bold", "medium": "m_medium", "light": "m_light", "serif": "black"}
BRANCO = (250, 250, 248)
ACENTO = I.AZUL_CEU
ZE_X, ZD_X, ZW = 70, 640, 380                     # zonas laterais do edit-falando (esquerda / direita) e largura útil
SZ_ESQ, SZ_DIR, SZ_TOPO, SZ_BASE = 70, 1010, 250, 1500

SOBE_TAB = [0, 0.11, 0.54, 0.81, 0.92, 0.97, 0.99, 1.0]   # entrada "sobe" medida na referência (fração por quadro a 30 fps)

def sobe(e):
    q = e * 30
    if q >= len(SOBE_TAB) - 1: return 1.0
    i = int(q); f = q - i
    return SOBE_TAB[i] + (SOBE_TAB[i + 1] - SOBE_TAB[i]) * f

def medir(txt, estilo, tam):
    pos, larg, l, t, b = I.layout(txt, MAP[estilo], tam)
    return larg - l, l

def layout(txt, estilo, tam):
    return I.layout(txt, MAP[estilo], tam)

@functools.lru_cache(maxsize=512)
def raster(txt, estilo, tam, cor, sombra):
    """igual ao motor do edit-falando: glow duplo da cor do texto + sombra escura embaixo. (ox, oy) = esquerda/linha de base"""
    a, ox, oy = I.mascara_texto(txt, MAP[estilo], tam)
    col = np.array(cor, np.float32) / 255
    inner = cv2.GaussianBlur(a, (0, 0), max(2, tam * 0.030))
    outer = cv2.GaussianBlur(a, (0, 0), max(18, tam * 0.32))
    glow = np.clip(inner * 0.65 + outer * 0.26, 0, 1)
    sh = cv2.GaussianBlur(np.roll(a, 6, axis=0), (0, 0), max(14, tam * 0.30)) * sombra
    alpha = np.clip(a + glow * (1 - a) + sh * (1 - a) * (1 - glow), 0, 1)
    rgb = col * a[..., None] + col * (glow * (1 - a))[..., None]
    return rgb.astype(np.float32), alpha.astype(np.float32), ox, oy

def transf_mundo(cam, el, t):
    """afim (a, b, c) de saída no t_ref -> saída no t, para texto preso ao cenário (acompanha zoom e pan)"""
    if el.ancora != "mundo": return 1.0, 0.0, 0.0
    cxr, cyr, zr = cam.janela(el.t_ref); cx, cy, z = cam.janela(t, t_rosto=el.t_ref)
    Wr, Hr, W, H = B.SW / zr, B.SH / zr, B.SW / z, B.SH / z
    return z / zr, (cxr - Wr / 2 - cx + W / 2) * OW / W, (cyr - Hr / 2 - cy + H / 2) * OH / H

class Letreiro:
    """um pedaço de texto animado (port fiel)"""
    def __init__(self, cam, t0, t1, txt, estilo="bold", tam=64, x=540, y=1400, alinh="centro", cor=BRANCO,
                 anim="foco", saida="blur", ancora="mundo", t_ref=None, sombra=0.42, dy=60, desfoque=18, dur_in=None,
                 maxw=None):
        self.cam, self.t0, self.t1, self.txt, self.estilo, self.tam = cam, t0, t1, txt, estilo, tam
        self.x, self.y, self.alinh, self.cor, self.anim, self.saida = x, y, alinh, cor, anim, saida
        self.ancora, self.sombra, self.dy, self.desfoque, self.dur_in = ancora, sombra, dy, desfoque, dur_in
        self.t_ref = t0 if t_ref is None else t_ref
        w, l = medir(txt, estilo, tam)
        while maxw and w > maxw and self.tam > 20:
            self.tam -= 2; w, l = medir(txt, estilo, self.tam)
        self.w = w
        self.x_esq = x if alinh == "esq" else (x - w if alinh == "dir" else x - w / 2)
        _, _, _, tp, bt = layout(txt, estilo, self.tam)
        self.ext = (self.x_esq, y + tp, self.x_esq + w, y + bt)           # caixa na tela no t_ref (proteção do rosto)

    def ativo(self, t): return self.t0 - 1e-6 <= t < self.t1

    def estado(self, t):
        if t < self.t0 or t >= self.t1: return None
        a, dy, bl = 1.0, 0.0, 0.0
        e = t - self.t0
        if self.anim == "sobe":
            p = sobe(e); dy = self.dy * (1 - p); bl = self.desfoque * (1 - p) ** 1.3
            a = 0.55 + 0.45 * min(1, e * 30 / 4)
        elif self.anim == "foco":
            d = self.dur_in or 4 / 30; p = min(1, e / d)
            p = 1 - (1 - p) ** 2; bl = 14 * (1 - p); a = p
        sai = self.t1 - t
        if self.saida == "blur" and sai < 3 / 30:
            q = 1 - sai / (3 / 30); bl = max(bl, 12 * q); a *= (1 - q)
        return a, dy, bl

    def desenhar(self, acc, t):
        st = self.estado(t)
        if st is None: return
        al, dy, bl = st
        rgb, alpha, ox, oy = raster(self.txt, self.estilo, int(round(self.tam)), self.cor, self.sombra)
        if bl > 0.6:
            rgb = cv2.GaussianBlur(rgb, (0, 0), bl); alpha = cv2.GaussianBlur(alpha, (0, 0), bl)
        amostras = self.cam.amostras(t) if self.ancora == "mundo" else [t]
        a, b, c = transf_mundo(self.cam, self, t)
        if abs(a - 1) > 0.004:
            hh, ww = alpha.shape
            sz = (max(1, int(round(ww * a))), max(1, int(round(hh * a))))
            rgb = cv2.resize(rgb, sz, interpolation=cv2.INTER_LINEAR); alpha = cv2.resize(alpha, sz, interpolation=cv2.INTER_LINEAR)
        x = int(round(self.x_esq * a + b - ox * a)); y = int(round((self.y + dy) * a + c - oy * a))
        if len(amostras) > 1:
            # motion blur do texto preso ao cenário: arrasta a letra no vetor do obturador com um kernel de linha
            # (cópias por subquadro caem em pixel inteiro e deixam o texto listrado/fantasma)
            p0 = transf_mundo(self.cam, self, amostras[0]); p1 = transf_mundo(self.cam, self, amostras[-1])
            xc, yc = self.x_esq + self.w / 2, self.y + dy
            dx = (xc * p1[0] + p1[1]) - (xc * p0[0] + p0[1]); dyv = (yc * p1[0] + p1[2]) - (yc * p0[0] + p0[2])
            if max(abs(dx), abs(dyv)) >= 1.0:
                kx, ky = int(np.ceil(abs(dx))) | 1, int(np.ceil(abs(dyv))) | 1      # ímpar: centro exato
                k8 = np.zeros((ky, kx), np.uint8)
                pa, pb = ((0, ky - 1), (kx - 1, 0)) if dx * dyv < 0 else ((0, 0), (kx - 1, ky - 1))
                cv2.line(k8, pa, pb, 255, 1, cv2.LINE_AA)
                k = k8.astype(np.float32); k /= k.sum()
                px, py = kx // 2 + 1, ky // 2 + 1
                rgb = cv2.filter2D(cv2.copyMakeBorder(rgb, py, py, px, px, cv2.BORDER_CONSTANT, value=0), -1, k)
                alpha = cv2.filter2D(cv2.copyMakeBorder(alpha, py, py, px, px, cv2.BORDER_CONSTANT, value=0), -1, k)
                x -= px; y -= py
        I.colar((acc[0], acc[1]), rgb, alpha, x, y, al)

class Guia:
    """linha fina que se desenha (horizontal ou vertical), com brilho pontudo na origem (port)"""
    def __init__(self, cam, t0, t1, x0, y0, x1, y1, ancora="mundo", t_ref=None, dur=0.14):
        self.cam, self.t0, self.t1, self.x0, self.y0, self.x1, self.y1 = cam, t0, t1, x0, y0, x1, y1
        self.ancora, self.dur = ancora, dur
        self.t_ref = t0 if t_ref is None else t_ref

    def ativo(self, t): return self.t0 - 1e-6 <= t < self.t1

    def desenhar(self, acc, t):
        if t < self.t0 or t >= self.t1: return
        p = min(1, (t - self.t0) / self.dur); p = 1 - (1 - p) ** 3
        sai = self.t1 - t; fade = 1 if sai > 3 / 30 else sai / (3 / 30)
        a, b, c = transf_mundo(self.cam, self, t)
        x0, y0 = self.x0 * a + b, self.y0 * a + c
        x1, y1 = self.x0 + (self.x1 - self.x0) * p, self.y0 + (self.y1 - self.y0) * p
        x1, y1 = x1 * a + b, y1 * a + c
        X0, X1 = int(max(0, min(x0, x1) - 60)), int(min(OW, max(x0, x1) + 60))
        Y0, Y1 = int(max(0, min(y0, y1) - 60)), int(min(OH, max(y0, y1) + 60))
        if X1 <= X0 or Y1 <= Y0: return
        L = np.zeros((Y1 - Y0, X1 - X0), np.float32)
        cv2.line(L, (int(x0 - X0), int(y0 - Y0)), (int(x1 - X0), int(y1 - Y0)), 0.85, 2, cv2.LINE_AA)
        if abs(self.y1 - self.y0) < 1:                  # brilho pontudo na origem
            sg = np.sign(self.x1 - self.x0 + 1e-6)
            for k in range(46):
                cv2.line(L, (int(x0 - X0), int(y0 - Y0)), (int(x0 - X0 + 46 * sg), int(y0 - Y0)), 1.0, max(1, 5 - k // 10))
        g = cv2.GaussianBlur(L, (0, 0), 3) * 0.6
        Lt = np.clip(L + g, 0, 1) * fade
        rgb = Lt[..., None] * (np.array(BRANCO, np.float32) / 255)
        I.colar((acc[0], acc[1]), rgb.astype(np.float32), Lt, X0, Y0)

# ---------------------------------------------------------------- encaixe (lock-up) — receita v2 do edit-falando
RESPIRO_CAIXA = 0.10

def entrelinha(ant_est, ant_tam, est, tam, ant_txt="", txt="", respiro=0.16):
    """entrelinha ÓPTICA: base real (tinta) da linha de cima + respiro + topo real (tinta) da linha de baixo"""
    _, _, _, _, b_ant = layout(ant_txt, ant_est, ant_tam)
    _, _, _, t_nov, _ = layout(txt, est, tam)
    return int(max(0, b_ant) + respiro * min(ant_tam, tam) - t_nov)

@functools.lru_cache(maxsize=2048)
def _perfil(txt, estilo, tam):
    """silhueta da linha: para cada coluna, topo e base da tinta (relativos à linha de base), com 4 px de folga
    lateral; (topo, base, tem_tinta, ox)"""
    a, ox, oy = I.mascara_texto(txt, MAP[estilo], int(round(tam)))
    m = cv2.dilate((a > 0.2).astype(np.uint8), np.ones((1, 9), np.uint8)) > 0
    cols = m.any(axis=0); H = m.shape[0]
    top = (np.where(cols, m.argmax(axis=0), H) - oy).astype(np.float32)
    bot = (np.where(cols, H - 1 - m[::-1].argmax(axis=0), -1) - oy).astype(np.float32)
    return top, bot, cols, ox

def dist_linhas(ant, nov, gap):
    """distância mínima entre as linhas de base para a tinta de 'nov' ficar 'gap' px abaixo da de 'ant' em CADA
    coluna (encaixe de verdade: a perna do j/y só pesa onde há letra embaixo dela, sem vão)"""
    ta, ba, ca, oxa = _perfil(ant.txt, ant.estilo, int(round(ant.tam)))
    tn, bn, cn, oxn = _perfil(nov.txt, nov.estilo, int(round(nov.tam)))
    xa0, xn0 = int(round(ant.x_esq - oxa)), int(round(nov.x_esq - oxn))
    lo, hi = max(xa0, xn0), min(xa0 + len(ba), xn0 + len(tn))
    piso = 0.73 * nov.tam * 0.80 + gap                 # nunca menos que isso (linha estreita embaixo de vão)
    if hi <= lo: return max(piso, 0.73 * nov.tam + gap)
    ia, ib = np.arange(lo, hi) - xa0, np.arange(lo, hi) - xn0
    ok = ca[ia] & cn[ib]
    if not ok.any(): return max(piso, 0.73 * nov.tam + gap)
    return max(piso, float((ba[ia][ok] - tn[ib][ok]).max()) + gap)

def empilhar(els, gap_k=0.05):
    """posiciona as linhas (já com x/tam) de cima para baixo, coladas pela silhueta"""
    for i in range(1, len(els)):
        a, b = els[i - 1], els[i]
        d = dist_linhas(a, b, gap_k * min(a.tam, b.tam))
        dy = (a.y + d) - b.y
        b.y += dy; b.ext = (b.ext[0], b.ext[1] + dy, b.ext[2], b.ext[3] + dy)

def encaixar(linhas, W):
    """cada linha ganha o corpo que a faz ocupar a largura W; palavra curta (até 4 letras) não estoura"""
    out = []
    for ln in linhas:
        t, txt, est, tam = ln[:4]; cor = ln[4] if len(ln) > 4 else BRANCO
        w, _ = medir(txt, est, tam)
        k = W / max(w, 1)
        curto = len(txt.replace(" ", "")) <= 4
        k = min(k, 1.35 if curto else 2.0); k = max(k, 0.5)
        out.append((t, txt, est, tam * k, cor))
    return out

def bloco(cam, t_ref, x, y0, linhas, fim, guias=True, caixa=True, largura=None, respiro=None, ancora="mundo"):
    """bloco LATERAL alinhado à esquerda (port fiel); linhas = (t, txt, estilo, tam[, cor]). x = ZE_X (bloco à
    esquerda, rosto à direita: câmera o=0.70) ou ZD_X (bloco à direita: o=0.30). Devolve [elementos]."""
    W = largura or ZW
    if caixa and len(linhas) > 1: linhas = encaixar(linhas, W)
    els = []
    for i, ln in enumerate(linhas):
        t, txt, est, tam = ln[:4]; cor = ln[4] if len(ln) > 4 else BRANCO
        grande = est in ("bold", "serif") and tam >= 90
        els.append(Letreiro(cam, t, fim, txt, est, tam, x, y0, "esq", cor=cor, anim="sobe" if grande else "foco",
                        saida="blur", t_ref=t_ref, maxw=W + 4, dy=40, ancora=ancora))
    empilhar(els)
    y = els[-1].y
    if guias:
        x0g = 0 if x < 540 else 1080                   # as guias nascem na borda do lado do bloco
        xg1 = x + W + 20 if x < 540 else x - 20
        xg2 = x + W - 40 if x < 540 else x + 40
        xv = x - 26 if x < 540 else x + W + 26
        els.append(Guia(cam, t_ref - 1.1, fim, x0g, y0 - 110, xg1, y0 - 110, t_ref=t_ref, ancora=ancora))
        els.append(Guia(cam, t_ref - 1.05, fim, x0g, y + 60, xg2, y + 60, t_ref=t_ref, ancora=ancora))
        els.append(Guia(cam, t_ref - 0.85, fim, xv, y0 - 160, xv, y + 130, t_ref=t_ref, dur=0.10, ancora=ancora))
    return els

def pilha(cam, linhas, fim, y_base=1330, x=540, largura=None, ancora="tela", caixa=True, respiro=None, t_ref=None):
    """linhas CENTRALIZADAS empilhadas e encaixadas (port fiel; x = 540 porque é ADS).
    y_base = linha de base da ÚLTIMA linha."""
    lim = SZ_DIR - SZ_ESQ - 30
    if largura is None:
        largura = min(lim, max(medir(ln[1], ln[2], ln[3])[0] for ln in linhas))
    if caixa and len(linhas) > 1: linhas = encaixar(linhas, largura)
    els = []
    for (t, txt, est, tam, *c) in linhas:
        cor = c[0] if c else BRANCO
        grande = est in ("bold", "serif") and tam >= 90
        els.append(Letreiro(cam, t, fim, txt, est, tam, x, 0, "centro", cor=cor, anim="sobe" if grande else "foco",
                        saida="blur", ancora=ancora, t_ref=t_ref, maxw=largura + 4, dy=40))
    empilhar(els)
    dy = y_base - els[-1].y
    for e in els:
        e.y += dy; e.ext = (e.ext[0], e.ext[1] + dy, e.ext[2], e.ext[3] + dy)
    return els

def forte(cam, t0, t1, txt, estilo="bold", tam=150, cor=BRANCO, y=1235, x=540, ancora="mundo", maxw=None):
    return [Letreiro(cam, t0, t1, txt, estilo, tam, x, y, "centro", cor=cor, anim="sobe", saida="blur", ancora=ancora,
                 maxw=maxw or (SZ_DIR - SZ_ESQ - 20))]
