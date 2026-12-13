# Telas cheias "mesa vista de cima": fundo de papel off-white quadriculado, recortes de papel e documentos
# gerados em codigo (documentos.py), sombra de persiana. Coordenadas do "mundo" em px; tela 1080x1920.
# As cenas de cada video ficam no roteiro.py do projeto (lista CENAS); este arquivo e so o motor.
#
# B-ROLL: CenaClipe (abaixo) poe um clipe do broll.py em tela cheia. Contrato geral: qualquer objeto na lista CENAS com
#   t0, t1            inicio e fim da tela cheia em segundos
#   quadro(t, rng)    -> imagem RGB float 0-1 de 1080x1920 no instante t
#   cam_kfs           lista de keyframes de camera (pode ser vazia; cada 'io' ganha um whoosh no mix)
#   manter_legenda    opcional; True = a legenda corrida (L.leg) continua por cima (render.py e letreiros.finalizar)
# entra no render e no mix sem mudar mais nada. O render chama quadro(t) em ordem crescente dentro de cada trecho
# de 120 quadros, entao um clipe pode ser lido em sequencia (sem buscar quadro a quadro no ffmpeg).
import os, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import motor as M
import documentos as D
import config

OW, OH = 1080, 1920
WW, WH = 1520, 2720
CARVAO = (34, 32, 30)
OURO = (160, 118, 52)          # dourado mais fechado para ler sobre papel claro

# ------------------------------------------------------------------ fundo
@functools.lru_cache(maxsize=1)
def fundo():
    rng = np.random.default_rng(11)
    base = np.ones((WH, WW, 3), np.float32) * np.array([0.930, 0.912, 0.878], np.float32)
    fib = cv2.GaussianBlur(rng.standard_normal((WH, WW)).astype(np.float32), (0, 0), 1.0) * 0.010
    man = cv2.resize(cv2.GaussianBlur(rng.standard_normal((WH // 16, WW // 16)).astype(np.float32), (0, 0), 4),
                     (WW, WH)) * 0.025
    img = base + (fib + man)[..., None]
    g = np.zeros((WH, WW), np.float32)
    for x in range(0, WW, 54): g[:, x:x + 1] = 0.050
    for y in range(0, WH, 54): g[y:y + 1, :] = 0.050
    for x in range(0, WW, 270): g[:, x:x + 2] = 0.085
    for y in range(0, WH, 270): g[y:y + 2, :] = 0.085
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    img = img * (1 - g[..., None]) + g[..., None] * np.array([0.55, 0.53, 0.50], np.float32)
    return np.clip(img, 0, 1).astype(np.float32)

@functools.lru_cache(maxsize=1)
def vinheta():
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
    r = np.sqrt(((xx - OW / 2) / (OW * 0.68)) ** 2 + ((yy - OH / 2) / (OH * 0.66)) ** 2)
    return (1 - 0.30 * np.clip(r, 0, 1.5) ** 2.4)[..., None].astype(np.float32)

def gobo(t):
    """sombra de persiana na diagonal "/" que anda devagar; multiplica a imagem"""
    yy, xx = np.mgrid[0:OH:4, 0:OW:4].astype(np.float32)
    d = (xx * 0.62 - yy * 0.78) + t * 14.0
    per = 760.0
    f = (np.sin(d / per * 2 * np.pi) + 0.15)
    s = np.clip(f * 2.2, 0, 1)
    s = cv2.GaussianBlur(s, (0, 0), 9)
    s = cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LINEAR)
    luz = 1.0 + 0.035 * (1 - s)
    return (1 - 0.30 * s)[..., None] * np.array([1.0, 0.99, 0.97], np.float32) * luz[..., None]

# ------------------------------------------------------------------ camadas
def premult(rgb, a):
    return (rgb * a[..., None]).astype(np.float32), a.astype(np.float32)

@functools.lru_cache(maxsize=16)
def asset_png(nome):
    """recorte em PNG com alpha: procura em <projeto>/assets e depois em <skill>/assets/props"""
    p = None
    for d in (config.caminho('assets'), config.PROPS_DIR):
        c = os.path.join(d, f'{nome}.png')
        if os.path.exists(c): p = c; break
    if p is None:
        raise SystemExit(f'Recorte "{nome}.png" nao encontrado em assets/ do projeto. Use um documento gerado '
                         f'(("doc", "recibo") etc.) ou coloque um PNG com fundo transparente em assets/.')
    im = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
    return premult(im[..., :3], im[..., 3])

@functools.lru_cache(maxsize=8)
def doc(nome):
    """documento gerado em codigo (documentos.py). nome = funcao do documentos.py ou do roteiro (DOCUMENTOS)"""
    import roteiro
    fn = getattr(roteiro, 'DOCUMENTOS', {}).get(nome) or getattr(D, nome)
    a, marcas = fn()
    al = np.ones(a.shape[:2], np.float32)
    # borda levemente mais escura (papel)
    k = np.zeros_like(al); k[:6, :] = k[-6:, :] = k[:, :6] = k[:, -6:] = 1
    a = a * (1 - 0.06 * cv2.GaussianBlur(k, (0, 0), 4)[..., None])
    return a.astype(np.float32), al, marcas

_SOMBRAS = {}
def sombra_de(alpha, chave):
    if chave not in _SOMBRAS: _SOMBRAS[chave] = cv2.GaussianBlur(alpha, (0, 0), 16)
    return _SOMBRAS[chave]

class Camada:
    def __init__(self, fonte, pose, marca_texto=None, z=0):
        """fonte: ('png', nome) ou ('doc', nome); pose(t) -> (x, y, rot_graus, escala, opac)"""
        self.fonte, self.pose, self.mt, self.z = fonte, pose, marca_texto or [], z

    def imagem(self, t):
        if self.fonte[0] == 'png':
            rgb, a = asset_png(self.fonte[1]); return rgb, a
        rgb, a, marcas = doc(self.fonte[1])
        if not self.mt: return rgb, a
        rgb = rgb.copy()
        for (nome, t0, dur) in self.mt:           # marca-texto varrendo da esquerda para a direita
            if t < t0: continue
            p = min(1.0, (t - t0) / dur); p = 1 - (1 - p) ** 3
            x0, y0, x1, y1 = marcas[nome]
            xe = int(x0 + (x1 - x0) * p)
            if xe <= x0: continue
            reg = rgb[y0:y1, x0:xe]
            hl = np.array([1.0, 0.93, 0.36], np.float32)
            borda = np.ones(reg.shape[:2], np.float32)
            borda[:3, :] = 0.6; borda[-3:, :] = 0.6
            rgb[y0:y1, x0:xe] = reg * (1 - borda[..., None] * (1 - hl))
        return rgb, a

    def marca_mundo(self, t, nome):
        """centro (mundo) de uma marca do documento no instante t"""
        rgb, a, marcas = doc(self.fonte[1])
        x0, y0, x1, y1 = marcas[nome]
        h, w = a.shape
        return self.local_mundo(t, ((x0 + x1) / 2, (y0 + y1) / 2), (w, h))

    def local_mundo(self, t, p, wh):
        x, y, rot, esc, _ = self.pose(t)
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        lx, ly = p[0] - wh[0] / 2, p[1] - wh[1] / 2
        return x + esc * (c * lx - s * ly), y + esc * (s * lx + c * ly)

def afim(cam, pose, wh, desl=(0, 0)):
    cx, cy, z = cam
    x, y, rot, esc, _ = pose
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    A = z * esc * np.array([[c, -s], [s, c]], np.float32)
    cen = np.array([wh[0] / 2, wh[1] / 2], np.float32)
    b = z * (np.array([x + desl[0], y + desl[1]], np.float32) - np.array([cx, cy], np.float32)) + \
        np.array([OW / 2, OH / 2], np.float32) - A @ cen
    return np.hstack([A, b[:, None]]).astype(np.float32)

def compor(acc, rgb, a, Mx, opac=1.0):
    C, A = acc
    r = cv2.warpAffine(rgb, Mx, (OW, OH), flags=cv2.INTER_LINEAR, borderValue=0) * opac
    al = cv2.warpAffine(a, Mx, (OW, OH), flags=cv2.INTER_LINEAR, borderValue=0) * opac
    C[:] = r + C * (1 - al[..., None]); A[:] = al + A * (1 - al)

# ------------------------------------------------------------------ texto escuro (sobre o papel)
@functools.lru_cache(maxsize=256)
def raster_escuro(txt, estilo, tam, cor):
    w, h, ox, oy = M._caixa(txt, estilo, tam)
    im = Image.new('L', (w, h), 0)
    M._desenhar(im, ox, oy, txt, estilo, tam)
    a = np.asarray(im, np.float32) / 255
    halo = cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5), np.uint8)), (0, 0), max(10, tam * 0.16))
    halo = np.clip(halo * 1.6, 0, 1) * 0.82          # halo cor de papel: separa do texto do documento
    al = np.clip(a + halo * (1 - a), 0, 1)
    col = np.array(cor, np.float32) / 255
    papel = np.array([0.935, 0.918, 0.885], np.float32)
    rgb = col * a[..., None] + papel * (halo * (1 - a))[..., None]
    return rgb.astype(np.float32), al, ox, oy

class TextoCena:
    def __init__(self, t0, t1, txt, estilo, tam, x, y, alinh='centro', cor=CARVAO, anim='sobe'):
        self.__dict__.update(locals()); del self.__dict__['self']
        w, _ = M.medir(txt, estilo, tam)
        while w > 980 and self.tam > 20:
            self.tam -= 2; w, _ = M.medir(txt, estilo, self.tam)
        self.xe = x if alinh == 'esq' else (x - w if alinh == 'dir' else x - w / 2)

    def desenhar(self, acc, t):
        if not (self.t0 <= t < self.t1): return
        e = t - self.t0; a, dy, bl = 1.0, 0.0, 0.0
        if self.anim == 'sobe':
            p = M.sobe(e); dy = 50 * (1 - p); bl = 14 * (1 - p) ** 1.3; a = 0.5 + 0.5 * min(1, e * 30 / 4)
        else:
            p = min(1, e / (4 / 30)); p = 1 - (1 - p) ** 2; bl = 12 * (1 - p); a = p
        if self.t1 - t < 3 / 30:
            q = 1 - (self.t1 - t) / (3 / 30); bl = max(bl, 10 * q); a *= 1 - q
        rgb, al, ox, oy = raster_escuro(self.txt, self.estilo, self.tam, self.cor)
        if bl > 0.6: rgb = cv2.GaussianBlur(rgb, (0, 0), bl); al = cv2.GaussianBlur(al, (0, 0), bl)
        M.colar(acc, rgb, al, int(round(self.xe - ox)), int(round(self.y + dy - oy)), a)

# ------------------------------------------------------------------ animacao
def kf_interp(kfs, t):
    """kfs = [(t, (valores...), ease)] -> valores interpolados"""
    if t <= kfs[0][0]: return kfs[0][1]
    for i in range(len(kfs) - 1):
        t0, v0, e = kfs[i]; t1, v1, _ = kfs[i + 1]
        if t0 <= t <= t1:
            p = M.EASE[e]((t - t0) / (t1 - t0))
            return tuple(a + (b - a) * p for a, b in zip(v0, v1))
    return kfs[-1][1]

class Cena:
    def __init__(self, t0, t1, cam_kfs, camadas, textos):
        self.t0, self.t1, self.cam_kfs, self.camadas, self.textos = t0, t1, cam_kfs, camadas, textos

    def cam(self, t): return kf_interp(self.cam_kfs, t)

    def quadro(self, t, rng):
        h = 0.25 / M.FPS
        # quantas amostras de obturador: pelo deslocamento da camera e das camadas
        def desl(f):
            a, b = f(t - h), f(t + h); return max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        d = desl(lambda s: self.cam(s)) * self.cam(t)[2]
        d = max([d] + [desl(lambda s, c=c: c.pose(s)) * self.cam(t)[2] for c in self.camadas])
        dz = abs(self.cam(t - h)[2] - self.cam(t + h)[2]) * 1000
        k = int(min(min(8, config.PERFIL['mb_max']), max(1, math.ceil(max(d, dz) / 3.5))))   # leve: ate 4
        amos = [t] if k == 1 else list(np.linspace(t - h, t + h, k))
        img = np.zeros((OH, OW, 3), np.float32)
        F = fundo()
        for ts in amos:
            cx, cy, z = self.cam(ts)
            Mb = np.float32([[z, 0, OW / 2 - z * cx], [0, z, OH / 2 - z * cy]])
            fr = cv2.warpAffine(F, Mb, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            acc = (np.zeros((OH, OW, 3), np.float32), np.zeros((OH, OW), np.float32))
            for c in sorted(self.camadas, key=lambda c: c.z):
                pose = c.pose(ts)
                if pose[4] <= 0.001: continue
                rgb, a = c.imagem(ts)
                wh = (a.shape[1], a.shape[0])
                sh = sombra_de(a, c.fonte)
                Ms = afim((cx, cy, z), pose, wh, desl=(14 * pose[3] / 0.6, 24 * pose[3] / 0.6))
                C, A = acc
                als = cv2.warpAffine(sh, Ms, (OW, OH), flags=cv2.INTER_LINEAR, borderValue=0) * 0.34 * pose[4]
                C[:] = C * (1 - als[..., None]); A[:] = als + A * (1 - als)
                compor(acc, rgb, a, afim((cx, cy, z), pose, wh), pose[4])
            C, A = acc
            img += fr * (1 - A[..., None]) + C
        img /= len(amos)
        # texto na mesa (antes da persiana, para a sombra passar por cima)
        acc = (np.zeros((OH, OW, 3), np.float32), np.zeros((OH, OW), np.float32))
        for tx in self.textos: tx.desenhar(acc, t)
        C, A = acc
        img = img * (1 - A[..., None]) + C
        img = img * gobo(t) * vinheta()
        img += cv2.resize(rng.standard_normal((OH // 2, OW // 2)).astype(np.float32) * 0.008, (OW, OH))[..., None]
        return np.clip(img, 0, 1)

# ------------------------------------------------------------------ B-roll (clipe em tela cheia)
_DUR_CLIPE = {}

class CenaClipe:
    """B-roll em tela cheia de t0 a t1: o clipe (o broll.py ja deixa em 1080x1920 no fps do projeto; outro arquivo
    e recortado e ajustado na leitura) com a MESMA gradacao da pessoa, um zoom lento de 1,00 a 1,04 para a cena
    nao ficar parada, e a legenda corrida por cima (manter_legenda). Entra e sai em corte seco; o mix poe o whoosh
    suave de tela cheia na entrada e na saida.
    Clipe sempre a 1,0x: se o trecho for mais longo que o clipe, use dois clipes (o fim congelaria, com aviso).
      C.CenaClipe(9.8, 12.6, 'broll/dinheiro.mp4', inicio=0.0)
    x: onde recortar um clipe deitado que nao passou pelo broll.py (0 esquerda, 0,5 centro, 1 direita)."""
    manter_legenda = True

    def __init__(self, t0, t1, arquivo, inicio=0.0, zoom=(1.0, 1.04), x=0.5):
        self.t0, self.t1, self.inicio, self.zoom, self.x = float(t0), float(t1), float(inicio), zoom, float(x)
        self.cam_kfs = []
        self.arquivo = arquivo if os.path.isabs(arquivo) else config.caminho(arquivo)
        if not os.path.exists(self.arquivo):
            raise SystemExit(f'B-roll nao encontrado: {arquivo}. Baixe com broll.py (ou confira o nome).')
        if self.arquivo not in _DUR_CLIPE:
            import subprocess
            r = subprocess.run([config.FFPROBE, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                self.arquivo], capture_output=True, text=True)
            try: _DUR_CLIPE[self.arquivo] = float(r.stdout.strip())
            except ValueError: _DUR_CLIPE[self.arquivo] = 0.0
        self.dur_clipe = _DUR_CLIPE[self.arquivo]
        falta = self.inicio + (self.t1 - self.t0) - self.dur_clipe
        if falta > 1.5 / M.FPS:
            config.aviso(f'o clipe {os.path.basename(arquivo)} tem {self.dur_clipe:.1f} s e a cena pede '
                         f'{self.inicio + self.t1 - self.t0:.1f} s: o fim congela {falta:.1f} s. Use dois clipes '
                         f'(nunca camera lenta).')
        self._proc = None; self._prox = None; self._ultimo = None

    # leitura em sequencia: o render pede os quadros em ordem dentro de cada trecho; so reabre se pular
    def _abrir(self, n):
        import subprocess
        t = self.inicio + n / M.FPS
        fr = M.FPS_FR
        vf = (f'fps={fr.numerator}/{fr.denominator},scale={OW}:{OH}:force_original_aspect_ratio=increase:flags=bicubic,'
              f'crop={OW}:{OH}:(iw-{OW})*{self.x:.3f}:(ih-{OH})/2,format=rgb24')
        cmd = [config.FF, '-v', 'error', '-nostdin']
        if t > 0: cmd += ['-ss', f'{t:.4f}']
        cmd += ['-i', self.arquivo, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self._proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self._prox = n

    def _fechar(self):
        if self._proc is not None:
            try:
                self._proc.stdout.close(); self._proc.kill(); self._proc.wait()
            except Exception:
                pass
        self._proc = None

    def __del__(self):
        self._fechar()

    def _ler(self, n):
        if n == (self._prox or 0) - 1 and self._ultimo is not None:
            return self._ultimo                                 # o mesmo quadro de novo
        if self._proc is None or n != self._prox:
            self._fechar(); self._abrir(n)
        tam = OW * OH * 3
        b = self._proc.stdout.read(tam)
        if len(b) < tam:                                        # acabou o clipe: congela o ultimo quadro
            img = self._ultimo if self._ultimo is not None else np.zeros((OH, OW, 3), np.uint8)
            self._fechar(); self._prox = None
        else:
            img = np.frombuffer(b, np.uint8).reshape(OH, OW, 3)
            self._prox = n + 1
        self._ultimo = img
        return img

    def quadro(self, t, rng):
        n = max(0, int(round((t - self.t0) * M.FPS)))
        img = self._ler(n).astype(np.float32) / 255.0
        p = min(1.0, max(0.0, (t - self.t0) / max(1e-6, self.t1 - self.t0)))
        z = round(self.zoom[0] + (self.zoom[1] - self.zoom[0]) * p, 5)       # 5 casas: zoom lento sem degrau
        if abs(z - 1.0) > 1e-5:
            Mz = np.float32([[z, 0, OW / 2 * (1 - z)], [0, z, OH / 2 * (1 - z)]])
            img = cv2.warpAffine(img, Mz, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return M.nitidez_gradacao(np.clip(img, 0, 1), rng)              # mesma gradacao da pessoa

# ------------------------------------------------------------------ poses
def pose_kf(kfs):
    """pose animada de uma camada: [(t, (x, y, rot_graus, escala, opac), ease), ...]"""
    return lambda t: kf_interp(kfs, t)

_CENAS = None
def cenas():
    """lista de Cena do roteiro do projeto (variavel CENAS no roteiro.py; pode ser vazia)"""
    global _CENAS
    if _CENAS is None:
        import roteiro
        _CENAS = list(getattr(roteiro, 'CENAS', []) or [])
    return _CENAS

def cena_em(t):
    """tela cheia ativa no instante t, por QUADRO (t0 = 9.667 e o quadro 290 de 30 fps = 9.6667 s caem juntos)"""
    n = int(round(t * M.FPS))
    for c in cenas():
        if int(round(c.t0 * M.FPS)) <= n < int(round(c.t1 * M.FPS)): return c
    return None
