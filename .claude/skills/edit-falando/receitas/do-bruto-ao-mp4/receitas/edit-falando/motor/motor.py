# Motor de render: qualquer proporcao -> 9:16 (1080x1920) com camera virtual (easy ease + motion blur),
# gradacao (CPU ou GPU), letreiros animados (padrao validado) e roto para texto atras da pessoa.
# Fonte horizontal: camera com pans laterais e deriva. Fonte vertical (celular): so zoom e deriva,
# com a mesma trava de cabeca (o rosto nunca sai do quadro).
import os, json, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import config

_V = config.info_video()
FPS = float(_V['fps'])
FPS_FR = _V['fps']                       # fracao exata (ex.: 24000/1001)
N_QUADROS = _V['quadros']
SW, SH = _V['largura'], _V['altura']     # fonte (1920x1080, 3840x2160, 1080x1920...)
OW, OH = 1080, 1920                      # saida 9:16
# maior janela 9:16 que cabe na fonte (em px da fonte), com zoom 1
if SW / SH >= OW / OH:
    BASE_H = float(SH); BASE_W = SH * OW / OH
else:
    BASE_W = float(SW); BASE_H = SW * OH / OW
ESCALA = BASE_W / 607.5                  # medidas em px da fonte foram calibradas em 1920x1080
# vertical = sobra menos de 15% de largura com zoom 1: sem pans laterais, so zoom e deriva
VERTICAL = (SW - BASE_W) / BASE_W < 0.15

_F = config.FONTES_DIR
# (arquivo, peso no eixo wght ou None, tracking em fracao do corpo)
# display: tracking negativo nos pesos fortes; italico leve so um pouco fechado (regra validada)
# serifa de destaque: Instrument Serif Italic (padrao) ou Libre Baskerville Italic (EDIT_SERIFA=baskerville)
_SERIFA = (f'{_F}/LibreBaskerville-Italic.ttf', None, -0.020) if os.environ.get('EDIT_SERIFA', '').lower() == 'baskerville' \
    else (f'{_F}/InstrumentSerif-Italic.ttf', None, -0.012)
FONTES = {
    'bold':   (f'{_F}/InterTight.ttf', 700, -0.040),
    'medium': (f'{_F}/InterTight.ttf', 560, -0.028),
    'light':  (f'{_F}/InterTight-Italic.ttf', 300, -0.018),
    'serif':  _SERIFA,
}
BRANCO = (250, 250, 248)
ACENTO = (242, 214, 160)      # champanhe

def _cortes():
    """cortes em segundos (quadro exato / fps), vindos de cortes.json (detectar_cortes.py). Ultimo = fim."""
    p = config.caminho('cortes.json')
    q = []
    if os.path.exists(p):
        d = json.load(open(p))
        try:
            config.conferir_carimbo(d, 'cortes.json', 'detectar_cortes.py')
            q = [k for k in d['quadros'] if 0 < k < N_QUADROS]
        except SystemExit as e:
            print('AVISO:', e, flush=True)
    return [0.0] + [k / FPS for k in q] + [N_QUADROS / FPS]

CORTES = _cortes()

# ---------------------------------------------------------------- curvas
def bezier(p1x, p1y, p2x, p2y):
    """cubic-bezier como no CSS/AE: devolve f(t)->y"""
    xs = np.linspace(0, 1, 2001)
    def bx(s): return 3*(1-s)**2*s*p1x + 3*(1-s)*s**2*p2x + s**3
    def by(s): return 3*(1-s)**2*s*p1y + 3*(1-s)*s**2*p2y + s**3
    X, Y = bx(xs), by(xs)
    return lambda t: float(np.interp(min(max(t, 0), 1), X, Y))

EASE = {
    'io':  bezier(0.72, 0.0, 0.28, 1.0),   # easy ease ~80% (pan lateral medido na referencia)
    'out': bezier(0.12, 0.55, 0.22, 1.0),  # abre ja em movimento e desacelera longo
    'in':  bezier(0.6, 0.0, 0.9, 0.6),
    'lin': lambda t: min(max(t, 0), 1),
}
# entrada "sobe" medida na referencia (30 fps): fracao do caminho por quadro
SOBE_TAB = [0, 0.11, 0.54, 0.81, 0.92, 0.97, 0.99, 1.0]
def sobe(t):  # t em segundos desde o inicio
    q = t * 30
    if q >= len(SOBE_TAB) - 1: return 1.0
    i = int(q); f = q - i
    return SOBE_TAB[i] + (SOBE_TAB[i+1] - SOBE_TAB[i]) * f

# ---------------------------------------------------------------- camera
class Camera:
    def __init__(self, faces_json, plano):
        if not os.path.exists(faces_json):
            raise SystemExit('faces.json nao existe: rode rastrear_rosto.py antes.')
        d = json.load(open(faces_json))
        config.conferir_carimbo(d, 'faces.json', 'rastrear_rosto.py')
        n = max(d['n'], N_QUADROS)
        det = [f for f in d['faces'] if f['cx'] is not None]
        idx = np.array([f['i'] for f in det], int)
        cx = np.array([f['cx'] for f in det], float)
        cy = np.array([f['cy'] for f in det], float)
        fwv = np.array([f['w'] for f in det], float)
        # sem rosto nenhum no video: centro do quadro, rosto de tamanho medio
        padrao = (SW / 2, SH / 2 - 0.08 * BASE_H, 0.22 * BASE_W)
        allf = np.arange(n)
        self.fcx = np.zeros(n); self.fcy = np.zeros(n); self.fw = np.zeros(n)
        self.sem_rosto = []                    # planos sem nenhuma deteccao (camera manteve a ultima posicao)
        sig = 1.1 * FPS
        r = int(3*sig); ker = np.exp(-0.5*(np.arange(-r, r+1)/sig)**2); ker /= ker.sum()
        pad = lambda v: np.pad(v, r, mode='edge')
        ultimo = None
        for k in range(len(CORTES) - 1):  # suaviza dentro de cada plano, sem vazar no corte
            a = int(round(CORTES[k]*FPS))
            b = n if k == len(CORTES) - 2 else min(n, int(round(CORTES[k+1]*FPS)))
            if b <= a: continue
            m = (idx >= a) & (idx < b)
            if m.any():
                xs = np.interp(allf[a:b], idx[m], cx[m]); ys = np.interp(allf[a:b], idx[m], cy[m])
                ws = np.interp(allf[a:b], idx[m], fwv[m])
            else:
                # plano sem rosto (mao na frente, objeto, cutaway): mantem a ultima posicao conhecida;
                # no comeco do video, usa a proxima deteccao; sem nenhuma, o centro
                self.sem_rosto.append(k)
                if ultimo is None:
                    dep = idx >= b
                    ultimo = (cx[dep][0], cy[dep][0], fwv[dep][0]) if dep.any() else padrao
                xs = np.full(b - a, ultimo[0]); ys = np.full(b - a, ultimo[1]); ws = np.full(b - a, ultimo[2])
            self.fcx[a:b] = np.convolve(pad(xs), ker, 'valid'); self.fcy[a:b] = np.convolve(pad(ys), ker, 'valid')
            self.fw[a:b] = np.convolve(pad(ws), ker, 'valid')
            ultimo = (xs[-1], ys[-1], ws[-1])
        if not plano:
            plano = [(0.0, 0.5, 1.0, 'lin')]
        # keyframe a menos de meio quadro de um corte vale como o proprio corte (13.833 = 415/30):
        # sem isso a camera para de interpolar e da um pulo no keyframe seguinte
        def _gruda(t):
            for c in CORTES:
                if abs(t - c) < 0.6 / FPS: return c
            return t
        plano = [(_gruda(p[0]),) + tuple(p[1:]) for p in plano]
        self.plano = sorted(plano, key=lambda p: p[0])  # lista de (t, o, z, ease)
        self.plano_de = np.zeros(n, int)
        for k in range(len(CORTES) - 1):
            a, b = int(round(CORTES[k]*FPS)), min(n, int(round(CORTES[k+1]*FPS)))
            self.plano_de[a:b] = k
        self.plano_de[int(round(CORTES[-2]*FPS)):] = len(CORTES) - 2

    def borda_corte(self, i):
        return i - 0.5

    def params(self, t, t_rosto=None):
        """(cx, cy, z) da janela na fonte no instante t (continuo, para subquadros).
        t_rosto: usa a posicao do rosto desse instante (texto preso ao cenario nao balanca com o rosto)"""
        kf = self.plano
        j = max(i for i in range(len(kf)) if kf[i][0] <= t + 1e-9) if t >= kf[0][0] else 0
        t0, o0, z0, e = kf[j]
        if j + 1 < len(kf):
            t1, o1, z1, _ = kf[j+1]
            # nao interpola atravessando um corte. Keyframe EM CIMA do corte seguinte: se ele fecha o plano (logo
            # depois vem outro keyframe no mesmo corte, o que abre o plano novo) ou e o fim do video, a deriva
            # vai ate ele; se ele so abre o plano novo, o plano atual fica parado (keyframe unico no corte).
            meio_q = 0.5 / FPS
            fecha = abs(t1 - CORTES[-1]) < meio_q or (j + 2 < len(kf) and abs(kf[j+2][0] - t1) < meio_q)
            if any(t0 + meio_q < c < t1 - meio_q for c in CORTES[1:]) or \
                    (not fecha and any(abs(c - t1) < meio_q for c in CORTES[1:])):
                o1, z1 = o0, z0
            p = EASE[e]((t - t0) / (t1 - t0)) if t1 > t0 else 1
            o = o0 + (o1 - o0) * p; z = z0 + (z1 - z0) * p
        else:
            o, z = o0, z0
        z = max(1.0, z)
        if VERTICAL: o = 0.5                                     # celular: sem pan lateral, rosto no centro
        n = min(len(self.fcx)-1, max(0, int(round(t * FPS))))
        # rosto continuo entre quadros
        tr = t if t_rosto is None else t_rosto
        fi = tr * FPS; i0 = min(len(self.fcx)-2, max(0, int(fi))); fr = fi - i0
        if self.plano_de[i0] != self.plano_de[i0 + 1]:      # nunca interpola o rosto atravessando um corte
            fr = 0.0 if fi < self.borda_corte(i0 + 1) else 1.0
        fx = self.fcx[i0] * (1-fr) + self.fcx[i0+1] * fr
        fy = self.fcy[i0] * (1-fr) + self.fcy[i0+1] * fr
        fwi = self.fw[i0] * (1-fr) + self.fw[i0+1] * fr
        W = BASE_W / z; H = BASE_H / z
        cx = fx + (0.5 - o) * W
        # trava: a cabeca inteira (com orelhas, ~1,24x a largura do rosto detectado) + margem fica dentro do quadro
        meia = 0.62 * fwi + 14 * ESCALA
        lo, hi = fx + meia - W/2, fx - meia + W/2
        cx = min(max(cx, lo), hi) if lo <= hi else fx
        cy = fy + (0.5 - 0.40) * H
        cx = min(max(cx, W/2), SW - W/2); cy = min(max(cy, H/2), SH - H/2)
        return cx, cy, z

    @staticmethod
    def matriz(cx, cy, z):
        W = BASE_W / z; H = BASE_H / z
        return np.float32([[W/OW, 0, cx - W/2], [0, H/OH, cy - H/2]])

# ---------------------------------------------------------------- texto
@functools.lru_cache(maxsize=96)
def fonte(estilo, tam):
    p, w, _ = FONTES[estilo]
    f = ImageFont.truetype(config.exigir_fonte(p), int(round(tam)))
    if w is not None: f.set_variation_by_axes([w])
    return f

@functools.lru_cache(maxsize=1024)
def layout(txt, estilo, tam):
    """posicoes x de cada caractere com kerning da fonte + tracking do estilo. -> (lista (ch, x), largura, l, t, b)"""
    f = fonte(estilo, tam); trk = FONTES[estilo][2] * tam
    pos = [(ch, f.getlength(txt[:i]) + i * trk) for i, ch in enumerate(txt)]
    larg = f.getlength(txt) + (len(txt) - 1) * trk
    l, t, r, b = f.getbbox(txt, anchor='ls')
    return pos, larg, l, t, b

def medir(txt, estilo, tam):
    pos, larg, l, t, b = layout(txt, estilo, tam)
    return larg - l, l

def _desenhar(im, ox, oy, txt, estilo, tam, S=1):
    f = fonte(estilo, tam * S)
    pos, _, _, _, _ = layout(txt, estilo, tam)
    d = ImageDraw.Draw(im)
    for ch, x in pos:
        if ch != ' ': d.text((ox * S + x * S, oy * S), ch, font=f, fill=255, anchor='ls')

def _caixa(txt, estilo, tam):
    pos, larg, l, t, b = layout(txt, estilo, tam)
    pad = int(tam * 0.9) + 60
    w, h = int(larg - l + tam * 0.4) + 2*pad, int(b - t) + 2*pad
    return w, h, pad - l, pad - t

@functools.lru_cache(maxsize=512)
def raster(txt, estilo, tam, cor, sombra):
    """RGBA pre-multiplicado com glow duplo + sombra escura. ox, oy = ancora (esquerda/linha de base)."""
    w, h, ox, oy = _caixa(txt, estilo, tam)
    im = Image.new('L', (w, h), 0); _desenhar(im, ox, oy, txt, estilo, tam)
    a = np.asarray(im, np.float32) / 255
    col = np.array(cor, np.float32) / 255
    inner = cv2.GaussianBlur(a, (0, 0), max(2, tam*0.030))
    outer = cv2.GaussianBlur(a, (0, 0), max(18, tam*0.32))
    glow = np.clip(inner*0.65 + outer*0.26, 0, 1)
    sh = cv2.GaussianBlur(np.roll(a, 6, axis=0), (0, 0), max(14, tam*0.30)) * sombra
    rgb = np.zeros((h, w, 3), np.float32)
    alpha = np.clip(a + glow*(1-a) + sh*(1-a)*(1-glow), 0, 1)
    rgb += col * a[..., None]
    rgb += col * (glow*(1-a))[..., None]
    return rgb, alpha, ox, oy

@functools.lru_cache(maxsize=128)
def raster_contorno(txt, estilo, tam, cor, sombra=None, opac=0.85):
    """so o contorno FINO das letras (~1 px), por cima da pessoa quando o texto passa por tras.
    Desenhado em 3x e reduzido: linha lisa e sutil (regra validada)."""
    S = 3
    w, h, ox, oy = _caixa(txt, estilo, tam)
    cheio = Image.new('L', (w*S, h*S), 0); _desenhar(cheio, ox, oy, txt, estilo, tam, S)
    aS = np.asarray(cheio, np.float32) / 255
    fora = cv2.dilate(aS, np.ones((3, 3), np.uint8))
    dentro = cv2.erode(aS, np.ones((3, 3), np.uint8))
    anel = np.clip(fora - dentro, 0, 1)
    anel = cv2.resize(anel, (w, h), interpolation=cv2.INTER_AREA)
    anel = np.clip(anel * 1.6, 0, 1) * opac
    col = np.array(cor, np.float32) / 255
    return (col * anel[..., None]).astype(np.float32), anel.astype(np.float32), ox, oy

class Letreiro:
    """um pedaco de texto animado"""
    def __init__(self, t0, t1, txt, estilo='bold', tam=64, x=540, y=1400, alinh='centro',
                 cor=BRANCO, anim='corte', saida='blur', ancora='mundo', t_ref=None,
                 atras=False, sombra=0.42, dy=60, desfoque=18, dur_in=None, maxw=None):
        self.__dict__.update(locals()); del self.__dict__['self']
        self.t_ref = t0 if t_ref is None else t_ref
        w, l = medir(txt, estilo, tam)
        while maxw and w > maxw and self.tam > 20:
            self.tam -= 2; w, l = medir(txt, estilo, self.tam)
        tam = self.tam
        self.x_esq = x if alinh == 'esq' else (x - w if alinh == 'dir' else x - w/2)

    def estado(self, t):
        """(alpha, desloc_y, blur, escala) ou None"""
        if t < self.t0 or t >= self.t1: return None
        a, dy, bl, sc = 1.0, 0.0, 0.0, 1.0
        e = t - self.t0
        if self.anim == 'sobe':
            p = sobe(e); dy = self.dy * (1-p); bl = self.desfoque * (1-p)**1.3
            a = 0.55 + 0.45 * min(1, e*30/4)
        elif self.anim == 'foco':
            d = self.dur_in or 4/30; p = min(1, e/d)
            p = 1-(1-p)**2; bl = 14*(1-p); a = p
        elif self.anim == 'desliza':
            d = 4/30; p = min(1, e/d); p = 1-(1-p)**3
            bl = 16*(1-p); a = p; dy = 0; self._dx = -22*(1-p)
        sai = self.t1 - t
        if self.saida == 'blur' and sai < 3/30:
            q = 1 - sai/(3/30); bl = max(bl, 12*q); a *= (1-q)
        return a, dy, bl, sc

class Digita:
    """numero digitado caractere por caractere (pop a partir da linha de base)"""
    def __init__(self, t0, t1, txt, estilo='bold', tam=180, x=540, y=1400, cor=BRANCO,
                 passo=0.1, ancora='mundo', t_ref=None, atras=False, sombra=0.42, cresce=0.10):
        self.__dict__.update(locals()); del self.__dict__['self']
        self.t_ref = t0 if t_ref is None else t_ref
        f = fonte(estilo, tam)
        w, l = medir(txt, estilo, tam)
        x0 = x - w/2
        pos = layout(txt, estilo, tam)[0]
        self.chars = []
        for i, (ch, xx) in enumerate(pos):
            if ch == ' ': continue
            px = x0 + xx
            cw = f.getlength(ch)
            self.chars.append((t0 + i*passo, ch, px, cw))

class Guia:
    """linha fina que se desenha (horizontal ou vertical), com brilho na ponta"""
    def __init__(self, t0, t1, x0, y0, x1, y1, ancora='mundo', t_ref=None, atras=True, dur=0.14):
        self.__dict__.update(locals()); del self.__dict__['self']
        self.t_ref = t0 if t_ref is None else t_ref

# ---------------------------------------------------------------- composicao
def colar(acc, rgb, alpha, x, y, a_mult=1.0, dupla=False):
    """soma pre-multiplicada (over) de rgb/alpha na posicao inteira x,y.
    dupla=True: mesmo resultado de colar duas vezes seguidas (o look padrao dos letreiros usa
    cada letreiro desenhado em dobro; aqui sai igual com uma passada so: alpha*(2-alpha))"""
    h, w = alpha.shape
    X0, Y0 = max(0, x), max(0, y); X1, Y1 = min(OW, x+w), min(OH, y+h)
    if X1 <= X0 or Y1 <= Y0: return
    sx, sy = X0-x, Y0-y
    al = alpha[sy:sy+Y1-Y0, sx:sx+X1-X0] * a_mult
    co = rgb[sy:sy+Y1-Y0, sx:sx+X1-X0] * a_mult
    if dupla:
        k = 2 - al; co = co * k[..., None]; al = al * k
    C, A = acc
    C[Y0:Y1, X0:X1] = co + C[Y0:Y1, X0:X1] * (1-al[..., None])
    A[Y0:Y1, X0:X1] = al + A[Y0:Y1, X0:X1] * (1-al)

def transf_mundo(cam, el, t):
    """afim (a, b, c) de out_ref -> out_t para elemento preso no mundo"""
    if el.ancora != 'mundo': return 1.0, 0.0, 0.0
    cxr, cyr, zr = cam.params(el.t_ref); cx, cy, z = cam.params(t, t_rosto=el.t_ref)
    Wr, Hr, W, H = BASE_W/zr, BASE_H/zr, BASE_W/z, BASE_H/z
    a = z / zr
    b = (cxr - Wr/2 - cx + W/2) * OW / W
    c = (cyr - Hr/2 - cy + H/2) * OH / H
    return a, b, c

def desenhar_texto(acc, el, cam, t, amostras, contorno=False):
    st = el.estado(t)
    if st is None: return
    al, dy, bl, sc = st
    rf = raster_contorno if contorno else raster
    rgb, alpha, ox, oy = rf(el.txt, el.estilo, el.tam, el.cor, el.sombra)
    if bl > 0.6:
        k = (0, 0)
        rgb = cv2.GaussianBlur(rgb, k, bl); alpha = cv2.GaussianBlur(alpha, k, bl)
    dx = getattr(el, '_dx', 0.0)
    for ts in amostras:
        a, b, c = transf_mundo(cam, el, ts)
        X = (el.x_esq + dx) * a + b; Y = (el.y + dy) * a + c
        if abs(a - 1) > 0.004:
            hh, ww = alpha.shape
            nw, nh = max(1, int(ww*a)), max(1, int(hh*a))
            r2 = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LINEAR)
            a2 = cv2.resize(alpha, (nw, nh), interpolation=cv2.INTER_LINEAR)
            colar(acc, r2, a2, int(round(X - ox*a)), int(round(Y - oy*a)), al/len(amostras), dupla=True)
        else:
            colar(acc, rgb, alpha, int(round(X - ox)), int(round(Y - oy)), al/len(amostras), dupla=True)

def desenhar_digita(acc, el, cam, t, amostras):
    if t < el.t0 or t >= el.t1: return
    sai = el.t1 - t; fade = 1.0
    bl_out = 0
    if sai < 3/30: q = 1 - sai/(3/30); fade = 1-q; bl_out = 12*q
    g = 1 + el.cresce * min(1, (t - el.t0) / 1.6)   # o numero inteiro cresce devagar
    for (tc, ch, px, cw) in el.chars:
        if t < tc: continue
        e = t - tc; p = min(1, e/0.28); p = 1-(1-p)**3
        s = (0.25 + 0.75*p) * g
        rgb, alpha, ox, oy = raster(ch, el.estilo, el.tam, el.cor, el.sombra)
        hh, ww = alpha.shape
        if bl_out > 0.6:
            rgb = cv2.GaussianBlur(rgb, (0, 0), bl_out); alpha = cv2.GaussianBlur(alpha, (0, 0), bl_out)
        for ts in amostras:
            a, b, c = transf_mundo(cam, el, ts)
            ss = s * a
            # ancora: centro do caractere na linha de base; o grupo cresce a partir do centro
            cxc = el.x + (px + cw/2 - el.x) * g
            X = cxc * a + b; Y = el.y * a + c
            nw, nh = max(1, int(ww*ss)), max(1, int(hh*ss))
            r2 = cv2.resize(rgb, (nw, nh)); a2 = cv2.resize(alpha, (nw, nh))
            colar(acc, r2, a2, int(round(X - (ox + cw/2)*ss)), int(round(Y - oy*ss)), fade/len(amostras), dupla=True)

def desenhar_guia(acc, el, cam, t, amostras):
    if t < el.t0 or t >= el.t1: return
    p = min(1, (t - el.t0) / el.dur); p = 1-(1-p)**3
    sai = el.t1 - t; fade = 1 if sai > 3/30 else sai/(3/30)
    for ts in amostras:
        a, b, c = transf_mundo(cam, el, ts)
        x0, y0 = el.x0*a+b, el.y0*a+c
        x1, y1 = el.x0 + (el.x1-el.x0)*p, el.y0 + (el.y1-el.y0)*p
        x1, y1 = x1*a+b, y1*a+c
        L = np.zeros((OH, OW), np.float32)
        cv2.line(L, (int(x0), int(y0)), (int(x1), int(y1)), 0.85, 2, cv2.LINE_AA)
        # brilho pontudo na origem
        horiz = abs(el.y1-el.y0) < 1
        if horiz:
            for k in range(46):
                cv2.line(L, (int(x0), int(y0)), (int(x0 + 46*np.sign(el.x1-el.x0+1e-6)), int(y0)), 1.0, max(1, 5 - k//10))
        g = cv2.GaussianBlur(L, (0, 0), 3) * 0.6
        Lt = np.clip(L + g, 0, 1) * fade / len(amostras)
        Lt = Lt * (2 - Lt)                                   # equivalente a desenhar duas vezes (look padrao)
        C, A = acc
        C[:] = Lt[..., None] * np.array(BRANCO, np.float32)/255 + C * (1-Lt[..., None])
        A[:] = Lt + A * (1-Lt)

# ---------------------------------------------------------------- imagem
_vin = None
_FRIA = np.array([-0.012, 0.002, 0.016], np.float32)
_QUENTE = np.array([0.022, 0.010, -0.016], np.float32)

def _curva_canal(v):
    """parte da gradacao que vale canal a canal: x0,97, segura as luzes acima de 0,68, curva em S suave"""
    v = v * 0.97
    v = np.where(v > 0.68, 0.68 + (v - 0.68) * 0.70, v)                # segura o fundo claro
    v = np.clip(v, 0, 1)
    return v + 0.10 * (v - 0.5) * (1 - np.abs(2*v - 1))                 # curva em S suave

_LUT = _curva_canal(np.linspace(0, 1, 4096, dtype=np.float32)).astype(np.float32)

def gradacao(img, rng):
    """img float32 0-1 RGB 1080x1920: look premium, quente nas luzes, sombras frias.
    Versao CPU rapida: a curva canal a canal vira tabela de 4096 niveis (diferenca < 0,05 de 255)."""
    global _vin
    t = np.clip(img, 0, 1).astype(np.float32, copy=False); t = t * 4095.0; t += 0.5
    x = _LUT[t.astype(np.uint16)]
    l = cv2.transform(x, np.full((1, 3), 1 / 3, np.float32))[..., None]   # media dos canais
    x -= l; x *= 0.90; x += l                                           # saturacao -10%
    il = 1 - l
    x += (il * il) * _FRIA                                              # sombras frias
    x += (l * l) * _QUENTE                                              # luzes quentes
    if _vin is None:
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
        r = np.sqrt(((xx - OW/2)/(OW*0.62))**2 + ((yy - OH*0.46)/(OH*0.62))**2)
        _vin = (1 - 0.42 * np.clip(r, 0, 1.4)**2.2)[..., None].astype(np.float32)
    x *= _vin
    n = rng.standard_normal((OH//2, OW//2), dtype=np.float32); n *= 0.010
    x += cv2.resize(n, (OW, OH))[..., None]
    return np.clip(x, 0, 1, out=x)

def nitidez(img):
    b = cv2.GaussianBlur(img, (0, 0), 1.3)
    return np.clip(img + 0.45 * (img - b), 0, 1)

# ---------------------------------------------------------------- mesma nitidez + gradacao na GPU (torch)
_T = None
def _gpu():
    """(torch, device) ou False. So no modo completo com GPU (EDIT_GPU=0 desliga). Mesmas contas da versao numpy."""
    global _T
    if _T is None:
        dev = config.dispositivo()
        if not config.usa_gpu_na_imagem():
            _T = False
        else:
            import torch
            _T = (torch, torch.device(dev))
    return _T

@functools.lru_cache(maxsize=4)
def _kernel(sigma, dev_str):
    torch, dev = _gpu()
    k = int(round(sigma * 4 * 2 + 1)) | 1                # mesmo tamanho que o cv2 usa para float32
    r = k // 2
    x = torch.arange(-r, r + 1, dtype=torch.float32, device=dev)
    g = torch.exp(-0.5 * (x / sigma) ** 2); g = g / g.sum()
    return g, r

def _blur_t(x, sigma):
    torch, dev = _gpu()
    import torch.nn.functional as Fn
    g, r = _kernel(sigma, str(dev))
    c = x.shape[1]
    x = Fn.pad(x, (r, r, 0, 0), mode='reflect')
    x = Fn.conv2d(x, g.view(1, 1, 1, -1).repeat(c, 1, 1, 1), groups=c)
    x = Fn.pad(x, (0, 0, r, r), mode='reflect')
    return Fn.conv2d(x, g.view(1, 1, -1, 1).repeat(c, 1, 1, 1), groups=c)

_vin_t = None
def nitidez_gradacao(img, rng):
    """img float32 RGB 0-1 (OH x OW x 3). Usa a GPU quando existe; senao numpy."""
    G = _gpu()
    if not G:
        return gradacao(nitidez(img), rng)
    global _vin_t
    torch, dev = G
    import torch.nn.functional as Fn
    x = torch.from_numpy(np.ascontiguousarray(img)).to(dev).permute(2, 0, 1).unsqueeze(0)
    x = torch.clamp(x + 0.45 * (x - _blur_t(x, 1.3)), 0, 1)
    x = x * 0.97
    x = torch.where(x > 0.68, 0.68 + (x - 0.68) * 0.70, x)
    x = torch.clamp(x, 0, 1)
    x = x + 0.10 * (x - 0.5) * (1 - torch.abs(2 * x - 1))
    l = x.mean(dim=1, keepdim=True)
    x = l + (x - l) * 0.90
    fria = torch.tensor([-0.012, 0.002, 0.016], device=dev).view(1, 3, 1, 1)
    quente = torch.tensor([0.022, 0.010, -0.016], device=dev).view(1, 3, 1, 1)
    x = x + (1 - l) * fria * (1 - l) + l * l * quente
    if _vin_t is None:
        yy, xx = torch.meshgrid(torch.arange(OH, device=dev, dtype=torch.float32),
                                torch.arange(OW, device=dev, dtype=torch.float32), indexing='ij')
        r = torch.sqrt(((xx - OW / 2) / (OW * 0.62)) ** 2 + ((yy - OH * 0.46) / (OH * 0.62)) ** 2)
        _vin_t = (1 - 0.42 * torch.clamp(r, 0, 1.4) ** 2.2).view(1, 1, OH, OW)
    x = x * _vin_t
    n = torch.from_numpy(rng.standard_normal((OH // 2, OW // 2)).astype(np.float32) * 0.010).to(dev)
    x = x + Fn.interpolate(n.view(1, 1, OH // 2, OW // 2), size=(OH, OW), mode='bilinear', align_corners=False)
    return torch.clamp(x, 0, 1).squeeze(0).permute(1, 2, 0).contiguous().cpu().numpy()
