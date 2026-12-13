# Kit de telas de papel v2: telas estilo Vox/papel com mais elementos de motion design.
# Receitas tiradas do estudo de uma referência de papel/stop-motion: papeis que CAEM com fisica (mola com ~4% de overshoot e
# rotacao que assenta), animacao "on twos" (12 fps) com boil de stop-motion, marcador que se DESENHA (escrita,
# sublinhado, seta, rota), fita adesiva, carimbo que BATE (escala 1.35 -> 1 em 4 quadros + tranco de camera),
# odometro, e transicao de continuidade (o quadro do video vira a polaroid na mesa).
# Usado pelo auto.py: @papel foto | nota | mapa | valor.
import math, os, sys, json, functools
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

# motor, cenas e config vêm do motor do edit-falando (não moram nesta skill). EDIT_SKILL aponta para a receita que tem motor/.
_SKILLS = Path(__file__).resolve().parents[2]
_EDIT = Path(os.environ.get('EDIT_SKILL', _SKILLS / 'edit-falando' / 'receitas' / 'do-bruto-ao-mp4' / 'receitas' / 'edit-falando'))
if not (_EDIT / 'motor' / 'motor.py').exists():
    sys.exit(f"papel_kit: não achei motor/motor.py em {_EDIT}. Defina EDIT_SKILL com a pasta da receita edit-falando que tem motor/ "
             "(ex.: .claude/skills/edit-falando/receitas/do-bruto-ao-mp4/receitas/edit-falando).")
sys.path.insert(0, str(_EDIT / 'motor'))
import motor as M
import cenas as C
import config

FPS_STOP = 12
TINTA = np.array([0.12, 0.11, 0.10], np.float32)
VERMELHO = np.array([0.74, 0.14, 0.12], np.float32)
# fonte de marcador escrito à mão: Ink Free (vem no Windows; no Mac, copie o Inkfree.ttf para acervo/fontes).
_RAIZ = Path(__file__).resolve().parents[4]          # pasta que contém .claude
_INK_CANDS = [os.environ.get('PAPEL_INK', ''), os.path.join(os.environ.get('ACERVO', str(_RAIZ / 'acervo')), 'fontes', 'Inkfree.ttf'),
              os.path.expanduser('~/Library/Fonts/Inkfree.ttf'), '/Library/Fonts/Inkfree.ttf',
              os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', 'Inkfree.ttf')]
INK = next((p for p in _INK_CANDS if p and os.path.exists(p)), _INK_CANDS[1])
OW, OH = 1080, 1920

# ------------------------------------------------------------------ tempo / movimento
def quant(t, t0=0.0):
    """stop motion: cada pose fica 2 quadros (12 fps)"""
    return t0 + math.floor((t - t0) * FPS_STOP + 1e-6) / FPS_STOP

def mola(tau, zeta=0.70, f=1.9):
    """degrau de mola fechado (0 -> 1), ~4% de overshoot, assenta em ~0,5 s"""
    if tau <= 0: return 0.0
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - zeta * zeta)
    return 1 - math.exp(-zeta * w * tau) * (math.cos(wd * tau) + zeta / math.sqrt(1 - zeta * zeta) * math.sin(wd * tau))

def pose_cai(t0, de, para, seed=0, stop=True, boil=1.0, some_antes=True):
    """pose (x, y, rot, escala, opac): sai de 'de' e assenta em 'para' com mola; on twos + boil de stop motion"""
    def f(t):
        if t < t0 and some_antes: return (de[0], de[1], de[2], de[3], 0.0)
        tq = quant(t, t0) if stop else t
        p = mola(tq - t0)
        v = [a + (b - a) * p for a, b in zip(de[:4], para[:4])]
        if boil:
            r = np.random.default_rng((seed * 7919 + int(math.floor(t * FPS_STOP))) % (2 ** 31))
            v[0] += r.uniform(-0.9, 0.9) * boil; v[1] += r.uniform(-0.9, 0.9) * boil; v[2] += r.uniform(-0.14, 0.14) * boil
        return (v[0], v[1], v[2], v[3], 1.0)
    return f

def fixo(x, y, rot, esc, t0=-1e9):
    return lambda t: (x, y, rot, esc, 1.0 if t >= t0 else 0.0)

# ------------------------------------------------------------------ imagens geradas
def _arr(im):
    a = np.asarray(im.convert('RGBA'), np.float32) / 255
    return (a[..., :3] * a[..., 3:4]).astype(np.float32), a[..., 3].astype(np.float32)

def _papel(w, h, cor, seed=1, grao=0.018):
    rng = np.random.default_rng(seed)
    base = np.ones((h, w, 3), np.float32) * np.array(cor, np.float32)
    n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2) * grao
    m = cv2.resize(cv2.GaussianBlur(rng.standard_normal((max(2, h // 24), max(2, w // 24))).astype(np.float32), (0, 0), 2),
                   (w, h)) * grao * 1.6
    return np.clip(base + (n + m)[..., None], 0, 1)

def _fonte(tam):
    if not os.path.exists(INK):
        sys.exit(f"papel_kit: falta a fonte de marcador Inkfree.ttf. Ponha em {INK} (acervo/fontes/) ou aponte PAPEL_INK para ela.")
    return ImageFont.truetype(INK, int(tam))

def _escrever(img, txt, x, y, tam, cor, ate=None, anchor='la'):
    """escreve em PIL (img RGBA); ate = numero de caracteres (escrita a mao progressiva)"""
    d = ImageDraw.Draw(img)
    s = txt if ate is None else txt[:max(0, int(ate))]
    if s: d.text((x, y), s, font=_fonte(tam), fill=tuple(int(c * 255) for c in cor) + (255,), anchor=anchor)
    return d

@functools.lru_cache(maxsize=8)
def polaroid(chave, frame_path, legenda, lado=600):
    """polaroid: foto quadrada (impressa: mais quente, menos contraste) em cartao branco; legenda a mao"""
    ph = cv2.cvtColor(cv2.imread(frame_path), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    ph = cv2.resize(ph, (lado, lado), interpolation=cv2.INTER_AREA)
    ph = 0.06 + 0.88 * ph
    ph = ph * np.array([1.03, 1.0, 0.94], np.float32)
    yy, xx = np.mgrid[0:lado, 0:lado].astype(np.float32) / lado - 0.5
    ph *= (1 - 0.22 * (xx ** 2 + yy ** 2))[..., None]
    W, H = lado + 64, lado + 64 + 170
    card = _papel(W, H, (0.965, 0.955, 0.935), seed=3, grao=0.010)
    card[32:32 + lado, 32:32 + lado] = np.clip(ph, 0, 1)
    im = Image.fromarray((card * 255).astype(np.uint8)).convert('RGBA')
    if legenda:
        tam = 78
        while _fonte(tam).getlength(legenda) > W - 80 and tam > 30: tam -= 4
        _escrever(im, legenda, W // 2, 32 + lado + 92, tam, TINTA, anchor='mm')
    return _arr(im)

@functools.lru_cache(maxsize=16)
def fita(seed=0, w=250, h=70):
    rng = np.random.default_rng(seed)
    rgb = _papel(w, h, (0.93, 0.89, 0.78), seed=seed + 9, grao=0.02)
    a = np.full((h, w), 0.70, np.float32)
    for x0, sentido in ((0, 1), (w - 1, -1)):            # pontas serrilhadas
        for y in range(h):
            d = int(abs(math.sin(y * 0.9 + seed)) * 7 + rng.integers(0, 3))
            if sentido > 0: a[y, :d] = 0
            else: a[y, w - d:] = 0
    a[:2, :] *= 0.5; a[-2:, :] *= 0.5
    return (rgb * a[..., None]).astype(np.float32), a

def _quebra_eq(txt, fonte, larg):
    """quebra equilibrada por largura em px, sem palavra curta sozinha (nada de 'The problem / was')"""
    import itertools, re as _re
    ws = txt.split()
    if not ws: return []
    orfa = lambda p: len(p) == 1 and len(_re.sub(r'\W', '', p[0])) <= 4
    melhor = None
    for n in range(1, min(len(ws), 6) + 1):
        for cs in itertools.combinations(range(1, len(ws)), n - 1):
            ps = [ws[a:b] for a, b in zip((0,) + cs, cs + (len(ws),))]
            mx = max(fonte.getlength(' '.join(p)) for p in ps)
            pen = (0 if mx <= larg else 10000 + mx) + 1000 * sum(orfa(p) for p in ps if len(ps) > 1) + mx * 0.001 + n * 50
            if melhor is None or pen < melhor[0]: melhor = (pen, ps)
        if melhor[0] < 1000: break
    _quebra_eq.ok = melhor[0] < 1000                   # sem palavra solta e dentro da largura
    return [' '.join(p) for p in melhor[1]]

def _quebra(txt, fonte, larg):
    ls, cur = [], ''
    for w in txt.split():
        if cur and fonte.getlength(cur + ' ' + w) > larg: ls.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: ls.append(cur)
    return ls

@functools.lru_cache(maxsize=256)
def nota(txt, ate, sub, cor=(0.99, 0.89, 0.42), lado=740, chave=''):
    """post-it: texto a mao (quebra de linha = linha nova) escrito ate 'ate' caracteres; 'sub' (0..1) = sublinhado de marcador
    sob as palavras da 'chave' (mesmo quebradas em varias linhas)"""
    rgb = _papel(lado, lado, cor, seed=5, grao=0.016)
    yy = np.linspace(0, 1, lado, dtype=np.float32)[:, None]
    rgb *= (1 - 0.10 * np.clip((yy - 0.75) / 0.25, 0, 1) ** 2)[..., None]     # ponta de baixo levemente curvada
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    tam = 96
    while True:
        ls, ok = [], True
        for par in txt.split('\n'):
            ls += _quebra_eq(par, _fonte(tam), lado - 90); ok = ok and _quebra_eq.ok
        if (len(ls) * tam * 1.12 <= lado - 120 and ok) or tam <= 40: break
        tam -= 4
    y = (lado - len(ls) * tam * 1.12) / 2 + tam * 0.1
    resto = ate
    d = ImageDraw.Draw(im)
    alvo = [w.strip(' ,.!?"').lower() for w in chave.split()]
    trechos = []                                       # (xa, xb, y) de cada pedaco sublinhado
    k = 0                                              # proxima palavra da chave a achar
    for ln in ls:
        x = (lado - _fonte(tam).getlength(ln)) / 2
        _escrever(im, ln, x, y, tam, TINTA, ate=resto)
        if alvo and k < len(alvo):
            ws = ln.split(' '); pos = 0; ini = fim = None
            for w in ws:
                if k < len(alvo) and w.strip(' ,.!?"').lower() == alvo[k]:
                    xa = x + _fonte(tam).getlength(ln[:pos]); xb = xa + _fonte(tam).getlength(w.rstrip(',.!?"'))
                    ini = xa if ini is None else ini; fim = xb; k += 1
                elif ini is not None: break
                pos += len(w) + 1
            if ini is not None: trechos.append((ini, fim, y + tam * 1.02))
        resto -= len(ln) + 1
        y += tam * 1.12
    if sub > 0 and trechos and k == len(alvo):         # marcador vermelho, levemente torto, pedaco por pedaco
        tot = sum(b - a for a, b, _ in trechos); feito = tot * min(1.0, sub)
        for xa, xb, yb in trechos:
            L_ = min(xb - xa, feito); feito -= L_
            if L_ <= 0: break
            n = 30; pts = [(xa - 8 + (L_ + 16) * u / n, yb + 5 * math.sin(u / n * 3.1) - 3 * u / n) for u in range(n + 1)]
            d.line(pts, fill=tuple(int(c * 255) for c in VERMELHO) + (235,), width=max(6, int(tam * 0.11)), joint='curve')
    return _arr(im)

@functools.lru_cache(maxsize=4)
def carimbo(txt, cor=tuple(VERMELHO)):
    """carimbo de tinta: moldura dupla arredondada + texto; tinta falhada (alpha com ruido)"""
    f = M.fonte('bold', 150)
    tw = int(f.getlength(txt)); W, H = tw + 150, 270
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = tuple(int(v * 255) for v in cor) + (255,)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 34, outline=c, width=14)
    d.rounded_rectangle((30, 30, W - 30, H - 30), 22, outline=c, width=5)
    d.text((W / 2, H / 2 + 6), txt, font=f, fill=c, anchor='mm')
    rgb, a = _arr(im)
    rng = np.random.default_rng(4)
    ru = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.6)
    falha = np.clip((ru - 0.36) * 4.0, 0, 1)
    a2 = a * (0.55 + 0.45 * falha) * 0.92
    return (rgb / np.maximum(a[..., None], 1e-4) * a2[..., None]).astype(np.float32), a2.astype(np.float32)

def seta(prog, w=380, h=230, cor=TINTA, seed=0):
    """seta curva de marcador desenhada ate 'prog'; ponta aparece no fim"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = tuple(int(v * 255) for v in cor) + (240,)
    P0, P1, P2 = (20, 40), (w * 0.55, -10), (w - 34, h - 40)
    n = 50; k = int(n * max(0, min(1, prog)))
    pts = [((1 - u) ** 2 * P0[0] + 2 * (1 - u) * u * P1[0] + u * u * P2[0],
            (1 - u) ** 2 * P0[1] + 2 * (1 - u) * u * P1[1] + u * u * P2[1]) for u in [i / n for i in range(k + 1)]]
    if len(pts) > 1: d.line(pts, fill=c, width=9, joint='curve')
    if prog >= 1:
        ang = math.atan2(P2[1] - P1[1], P2[0] - P1[0])
        for da in (2.6, -2.6):
            d.line([P2, (P2[0] + 46 * math.cos(ang + da), P2[1] + 46 * math.sin(ang + da))], fill=c, width=9)
    return _arr(im)

# ------------------------------------------------------------------ camadas e cena
class CamadaFn(C.Camada):
    """camada com imagem gerada por funcao do tempo (fn(t) -> rgb premult, alpha); sombra opcional"""
    def __init__(self, chave, fn, pose, z=0, sombra=True):
        self.fonte, self.fn, self.pose, self.mt, self.z, self.sombra = ('fn', chave), fn, pose, [], z, sombra

    def imagem(self, t): return self.fn(t)

class TextoFn:
    """texto da tela (coordenadas de tela) com conteudo que muda no tempo (odometro)"""
    def __init__(self, t0, t1, fn_txt, estilo, tam, x, y, cor=C.CARVAO):
        self.t0, self.t1, self.fn, self.estilo, self.tam, self.x, self.y, self.cor = t0, t1, fn_txt, estilo, tam, x, y, cor

    def desenhar(self, acc, t):
        if not (self.t0 <= t < self.t1): return
        txt = self.fn(t)
        rgb, al, ox, oy = C.raster_escuro(txt, self.estilo, self.tam, self.cor)
        w, _ = M.medir(txt, self.estilo, self.tam)
        e = t - self.t0; a = min(1.0, e / 0.12)
        M.colar(acc, rgb, al, int(round(self.x - w / 2 - ox)), int(round(self.y - oy)), a)

class CenaKit(C.Cena):
    """Cena com: camadas sem sombra (tinta, carimbo, seta), boil de stop motion na mesa e textos dinamicos"""
    def quadro(self, t, rng):
        h = 0.25 / M.FPS
        def desl(f):
            a, b = f(t - h), f(t + h); return max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        d = desl(lambda s: self.cam(s)) * self.cam(t)[2]
        # stop motion nao tem borrao: camadas do kit (CamadaFn) ficam fora da conta e usam a pose de t (sem fantasma)
        d = max([d] + [desl(lambda s, c=c: c.pose(s)) * self.cam(t)[2] for c in self.camadas if not isinstance(c, CamadaFn)])
        dz = abs(self.cam(t - h)[2] - self.cam(t + h)[2]) * 1000
        k = int(min(8, max(1, math.ceil(max(d, dz) / 3.5))))
        amos = [t] if k == 1 else list(np.linspace(t - h, t + h, k))
        img = np.zeros((OH, OW, 3), np.float32)
        F = C.fundo()
        r12 = np.random.default_rng(int(math.floor(t * FPS_STOP)) + 77)
        jx, jy = r12.uniform(-0.8, 0.8), r12.uniform(-0.8, 0.8)          # boil da mesa (12 fps)
        for ts in amos:
            cx, cy, z = self.cam(ts)
            Mb = np.float32([[z, 0, OW / 2 - z * cx + jx], [0, z, OH / 2 - z * cy + jy]])
            fr = cv2.warpAffine(F, Mb, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            acc = (np.zeros((OH, OW, 3), np.float32), np.zeros((OH, OW), np.float32))
            for c in sorted(self.camadas, key=lambda c: c.z):
                pose = c.pose(t if isinstance(c, CamadaFn) else ts)
                if pose[4] <= 0.001: continue
                rgb, a = c.imagem(t if isinstance(c, CamadaFn) else ts)
                wh = (a.shape[1], a.shape[0])
                if getattr(c, 'sombra', True):
                    sh = C.sombra_de(a, c.fonte)
                    Ms = C.afim((cx, cy, z), pose, wh, desl=(14 * pose[3] / 0.6, 24 * pose[3] / 0.6))
                    Cc, A = acc
                    als = cv2.warpAffine(sh, Ms, (OW, OH), flags=cv2.INTER_LINEAR, borderValue=0) * 0.34 * pose[4]
                    Cc[:] = Cc * (1 - als[..., None]); A[:] = als + A * (1 - als)
                C.compor(acc, rgb, a, C.afim((cx, cy, z), pose, wh), pose[4])
            Cc, A = acc
            img += fr * (1 - A[..., None]) + Cc
        img /= len(amos)
        acc = (np.zeros((OH, OW, 3), np.float32), np.zeros((OH, OW), np.float32))
        for tx in self.textos: tx.desenhar(acc, t)
        Cc, A = acc
        img = img * (1 - A[..., None]) + Cc
        img = img * C.gobo(t) * C.vinheta() * (1 + r12.uniform(-0.008, 0.008))
        img += cv2.resize(rng.standard_normal((OH // 2, OW // 2)).astype(np.float32) * 0.008, (OW, OH))[..., None]
        return np.clip(img, 0, 1)

# ------------------------------------------------------------------ fonte das fotos: o quadro do video
def quadro_rosto(t, saida, larg_rel=3.4):
    """recorte quadrado do bruto no instante t em volta do(s) rosto(s) (faces_todos.json); salva JPG"""
    if os.path.exists(saida): return saida
    cap = cv2.VideoCapture(config.SRC)
    n = int(round(t * M.FPS)); cap.set(cv2.CAP_PROP_POS_FRAMES, n)
    ok, fr = cap.read()
    H, W = fr.shape[:2]
    if os.path.exists('faces_todos.json'):
        am = json.load(open('faces_todos.json'))['amostras']
        a = min(am, key=lambda a_: abs(a_['i'] - n))
        fs = [f for f in a['f'] if f['w'] > 0.04 * W] or a['f']
    else:                                              # uma pessoa so: faces.json do rastreio normal
        am = [f for f in json.load(open('faces.json'))['faces'] if f.get('cx') is not None]
        fs = [min(am, key=lambda f: abs(f['i'] - n))]
    if fs:
        x0 = min(f['cx'] - f['w'] / 2 for f in fs); x1 = max(f['cx'] + f['w'] / 2 for f in fs)
        cy = np.mean([f['cy'] for f in fs]); wmax = max(f['w'] for f in fs)
        lado = max(x1 - x0 + 1.8 * wmax, larg_rel * wmax); cx = (x0 + x1) / 2; cy = cy + 0.55 * wmax
    else:
        lado, cx, cy = H * 0.9, W / 2, H / 2
    lado = min(lado, H)
    x = int(np.clip(cx - lado / 2, 0, W - lado)); y = int(np.clip(cy - lado / 2, 0, H - lado))
    cv2.imwrite(saida, fr[y:y + int(lado), x:x + int(lado)], [cv2.IMWRITE_JPEG_QUALITY, 95])
    return saida
