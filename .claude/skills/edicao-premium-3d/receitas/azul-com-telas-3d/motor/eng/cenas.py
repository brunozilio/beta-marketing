"""Cenas de tela cheia da identidade: tela azul (ex2), papel com objeto (ex1), recorte SAM 2.1 sobre branco (ex2),
B-roll de stock, e sequências renderizadas no Blender (RGBA ou opacas). Cada cena desenha o próprio fundo + elementos."""
import os, glob, functools, subprocess, numpy as np, cv2
from PIL import Image
import base as B
import ident as I
import elems as E

QF = 1.0 / B.FPS

class Cena:
    def __init__(self, t0, t1, elementos=()):
        self.t0, self.t1, self.elementos = t0, t1, list(elementos)

    def ativo(self, t): return self.t0 - 1e-6 <= t < self.t1

    def fundo(self, t, ctx): raise NotImplementedError

    def quadro(self, t, ctx):
        img = self.fundo(t, ctx).copy()
        acc = I.camada()
        for el in self.elementos: el.desenhar(acc, t)
        return I.aplicar(img, acc)

class Azul(Cena):
    """azul royal com sombra de persiana (deriva lenta da luz)"""
    def fundo(self, t, ctx):
        bg = I.fundo_azul()
        e = t - self.t0
        dx = int(18 * e); M = np.float32([[1.04, 0, -22 + dx], [0, 1.04, -38]])
        return cv2.warpAffine(bg, M, (B.OW, B.OH), borderMode=cv2.BORDER_REFLECT)

class Papel(Cena):
    """papel claro com grade + objeto (PNG RGBA) que entra deslizando com motion blur e sombra"""
    def __init__(self, t0, t1, elementos=(), objeto=None, cx=540, cy=1180, larg=640, de=(0, 160)):
        super().__init__(t0, t1, elementos)
        self.obj, self.cx, self.cy, self.larg, self.de = objeto, cx, cy, larg, de

    def fundo(self, t, ctx):
        e = t - self.t0
        z = 1.0 + 0.02 * e
        bg = I.fundo_papel()
        M = np.float32([[1 / z, 0, B.OW * (1 - 1 / z) / 2], [0, 1 / z, B.OH * (1 - 1 / z) / 2]])
        img = cv2.warpAffine(bg, M, (B.OW, B.OH), flags=cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        if self.obj:
            acc = I.camada()
            p = min(1, e / (9 * QF)); ease = E.EASE_OUT(p)
            vel = 3 * (1 - p) ** 2 / 9
            k = int(min(10, max(1, vel * max(abs(self.de[0]), abs(self.de[1])) / 5)))
            for s in (np.linspace(-0.5, 0.5, k) if k > 1 else [0.0]):
                q = min(1, max(0, ease + s * vel))
                dx, dy = self.de[0] * (1 - q), self.de[1] * (1 - q)
                E.Pop(self.obj, self.cx + dx, self.cy + dy, self.larg * z, self.t0 - 1, self.t1 + 1, dur=1, flutua=False).desenhar_peso(acc, t, 1.0 / k)
            img = I.aplicar(img, acc)
        return img

# ---------------------------------------------------------------- papel do padrão edit premium da skill edit-falando (cenas.py da skill)
@functools.lru_cache(maxsize=1)
def _papel_mundo():
    WW, WH = 1520, 2720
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
def _vinheta_edit():
    yy, xx = np.mgrid[0:B.OH, 0:B.OW].astype(np.float32)
    r = np.sqrt(((xx - B.OW / 2) / (B.OW * 0.68)) ** 2 + ((yy - B.OH / 2) / (B.OH * 0.66)) ** 2)
    return (1 - 0.30 * np.clip(r, 0, 1.5) ** 2.4)[..., None].astype(np.float32)

def _gobo_edit(t):
    """sombra de persiana na diagonal "/" que anda devagar; multiplica a imagem (igual à skill)"""
    yy, xx = np.mgrid[0:B.OH:4, 0:B.OW:4].astype(np.float32)
    d = (xx * 0.62 - yy * 0.78) + t * 14.0
    f = (np.sin(d / 760.0 * 2 * np.pi) + 0.15)
    sm = cv2.GaussianBlur(np.clip(f * 2.2, 0, 1), (0, 0), 9)
    sm = cv2.resize(sm, (B.OW, B.OH), interpolation=cv2.INTER_LINEAR)
    luz = 1.0 + 0.035 * (1 - sm)
    return (1 - 0.30 * sm)[..., None] * np.array([1.0, 0.99, 0.97], np.float32) * luz[..., None]

def papel_edit(t):
    """papel off-white quadriculado (mundo 1520x2720, desliza devagar) x persiana x vinheta"""
    m = _papel_mundo()
    ox = int(220 + 10 * t); oy = int(400 + 6 * t)
    img = m[oy:oy + B.OH, ox:ox + B.OW]
    return np.clip(img * _gobo_edit(t) * _vinheta_edit(), 0, 1).astype(np.float32)

class Recorte(Cena):
    """pessoa recortada (RVM + SAM 2.1 por quadro) grande num canto, com sombra suave.
    fundo: 'branco' (ex2; bancada, blusa rosa) ou 'azul' (sofá: o microfone é branco e some no branco)"""
    def __init__(self, t0, t1, elementos=(), n=None, escala=0.56, rosto_alvo=(940, 690), roto_dir=None, fundo="branco"):
        super().__init__(t0, t1, elementos)
        self.n, self.s, self.alvo, self.roto_dir, self.tipo_fundo = n, escala, rosto_alvo, roto_dir, fundo

    def fundo(self, t, ctx):
        if self.tipo_fundo == "papel": img = papel_edit(t - self.t0)
        else: img = (I.fundo_branco() if self.tipo_fundo == "branco" else I.fundo_azul()).copy()
        i = int(round(t * B.FPS))
        src = ctx["src"]                                   # quadro 4K da fonte (RGB uint8)
        m = cv2.imread(os.path.join(self.roto_dir, f"a_{i:05d}.png"), cv2.IMREAD_UNCHANGED)
        fg = cv2.imread(os.path.join(self.roto_dir, f"f_{i:05d}.jpg"))
        if m is None: return img
        a = m.astype(np.float32) / 255
        rgb = (fg[..., ::-1].astype(np.float32) / 255) if fg is not None else src.astype(np.float32) / 255
        s = self.s * (B.SW / a.shape[1])
        fx, fy = ctx["face"][0] * self.s, ctx["face"][1] * self.s
        ox, oy = self.alvo[0] - fx, self.alvo[1] - fy
        M = np.float32([[s, 0, ox], [0, s, oy]])
        aa = cv2.warpAffine(a, M, (B.OW, B.OH), flags=cv2.INTER_AREA)
        cc = cv2.warpAffine(rgb, M, (B.OW, B.OH), flags=cv2.INTER_AREA)
        sh = cv2.GaussianBlur(aa, (0, 0), 28) * (0.35 if self.tipo_fundo == "azul" else 0.22)
        sh2 = np.zeros_like(sh); sh2[18:, 22:] = sh[:-18, :-22]; sh = sh2     # desloca SEM dar a volta (np.roll jogava a sombra do corpo no topo/esquerda)
        img = img * (1 - sh[..., None])
        return img * (1 - aa[..., None]) + cc * aa[..., None]

class Broll(Cena):
    """stock em tela cheia 9:16 (corte central de horizontal 4K ou vertical), push-in lento, puxado para o azul"""
    def __init__(self, t0, t1, elementos=(), arquivo=None, inicio=0.0, zoom=(1.0, 1.08), foco_x=0.5, tom=0.25,
                 veu=("baixo", 0.5)):
        super().__init__(t0, t1, elementos)
        self.arq, self.ini, self.zoom, self.fx, self.tom, self.veu = arquivo, inicio, zoom, foco_x, tom, veu
        self._cache = None

    def _quadros(self):
        if self._cache is None:
            dur = self.t1 - self.t0 + 1.2                 # folga: pode virar o lado A de uma transição
            import json as _json                        # json: com rotação (displaymatrix) o csv saía em 2 linhas e
            st = _json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json",
                                             self.arq], capture_output=True, text=True).stdout)["streams"][0]
            W, H = int(st["width"]), int(st["height"])  # o ffmpeg já gira ao decodificar
            rot = int(float(st.get("tags", {}).get("rotate", 0) or 0))
            for sd in st.get("side_data_list", []):
                if "rotation" in sd: rot = int(float(sd["rotation"]))
            if abs(rot) % 180 == 90: W, H = H, W
            if W / H > 9 / 16:                      # horizontal: corta 9:16 no foco
                cw = int(H * 9 / 16); x = int(min(max(self.fx * W - cw / 2, 0), W - cw))
                crop = f"crop={cw}:{H}:{x}:0,"
            else:
                ch = int(W * 16 / 9); crop = f"crop={W}:{min(ch, H)}:0:{max(0, (H - ch) // 2)},"
            out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{self.ini}", "-i", self.arq, "-t", f"{dur}",
                                  "-vf", crop + f"scale={int(B.OW * self.zoom[1])}:{int(B.OH * self.zoom[1])}:flags=lanczos,fps={B.FPS_FR}",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            S = int(B.OW * self.zoom[1]) * int(B.OH * self.zoom[1]) * 3
            self._cache = [np.frombuffer(out[k:k + S], np.uint8).reshape(int(B.OH * self.zoom[1]), int(B.OW * self.zoom[1]), 3)
                           for k in range(0, len(out) - S + 1, S)]
        return self._cache

    def fundo(self, t, ctx):
        q = self._quadros()
        k = min(len(q) - 1, int((t - self.t0) * B.FPS))
        f = q[k].astype(np.float32) / 255
        p = (t - self.t0) / max(self.t1 - self.t0, 0.1)
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * p
        H, W = f.shape[:2]
        w, h = B.OW * self.zoom[1] / z, B.OH * self.zoom[1] / z
        M = np.float32([[w / B.OW, 0, (W - w) / 2], [0, h / B.OH, (H - h) / 2]])
        img = cv2.warpAffine(f, M, (B.OW, B.OH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        if self.tom:                                   # puxa as sombras para o azul da identidade, tira um pouco de sat
            l = img.mean(2, keepdims=True)
            img = l + (img - l) * (1 - 0.15 * self.tom)
            img = img + (1 - l) ** 2 * np.array([-0.02, 0.0, 0.05], np.float32) * self.tom * 2
        if self.veu:                                   # véu azul-marinho em degradê no terço do texto (legibilidade)
            lado, forca = self.veu
            y = np.linspace(0, 1, B.OH, dtype=np.float32)[:, None, None]
            g = np.clip((y - 0.40) / 0.45, 0, 1) if lado == "baixo" else np.clip((0.48 - y) / 0.40, 0, 1)
            g = g * g * (3 - 2 * g) * forca
            img = img * (1 - g) + g * np.array([0.012, 0.045, 0.16], np.float32)
        return np.clip(img, 0, 1)

class Seq(Cena):
    """sequência PNG renderizada (Blender): opaca (cena inteira) ou RGBA por cima do que estiver embaixo"""
    def __init__(self, t0, t1, elementos=(), pasta=None, fundo_cena=None, offset=0):
        super().__init__(t0, t1, elementos)
        self.pasta, self.fc, self.offset = pasta, fundo_cena, offset
        self.arqs = sorted(glob.glob(os.path.join(pasta, "*.png")))

    def fundo(self, t, ctx):
        k = min(len(self.arqs) - 1, max(0, int(round((t - self.t0) * B.FPS)) + self.offset))
        im = cv2.imread(self.arqs[k], cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        im = cv2.resize(im, (B.OW, B.OH), interpolation=cv2.INTER_AREA) if im.shape[1] != B.OW else im
        rgb = im[..., 2::-1]
        if im.shape[2] == 4:
            a = im[..., 3:]
            base = self.fc.quadro(t, ctx) if self.fc else ctx.get("base_func", lambda: np.ones((B.OH, B.OW, 3), np.float32))()
            return base * (1 - a) + rgb * a
        return rgb

class Transicao(Cena):
    """transição 3D do Blender (blender/persiana_trans.py) que começa junto com a cena B: o lado A é o que estava na
    tela logo antes (cena anterior estendida ou cabeça falante), o lado B é a própria cena B. Os quadros A/B são
    renderizados pelo motor em render.preparar(); o resultado fica em proj/NN/trans_<quadro>/pronto.txt"""
    def __init__(self, cena_b, quadros=12, n=None, tipo="persiana_trans.py", t0=None, **params):
        """cena_b=None: o lado B é a cabeça falante (saída de uma cena); t0 = início da transição.
        tipo='chicote': whip pan 2D em Python com motion blur forte, sem Blender"""
        t0 = cena_b.t0 if t0 is None else t0
        super().__init__(t0, t0 + quadros / B.FPS)
        self.cena_b, self.D, self.n, self.tipo, self.params = cena_b, quadros, n, tipo, params
        self.dir = os.path.join(B.pasta(n), f"trans_{int(round(self.t0 * B.FPS)):05d}")
        self._arqs = None

    def arqs(self):
        if self._arqs is None:
            pr = os.path.join(self.dir, "pronto.txt")
            pasta = open(pr, encoding="utf-8").read().strip() if os.path.exists(pr) else ""
            self._arqs = sorted(glob.glob(os.path.join(pasta, "*.png"))) if pasta else []
        return self._arqs

    def quadro(self, t, ctx):
        a = self.arqs()
        if not a: return self.cena_b.quadro(t, ctx) if self.cena_b is not None else ctx["base_func"]()
        k = min(len(a) - 1, max(0, int(round((t - self.t0) * B.FPS))))
        return cv2.imread(a[k])[..., ::-1].astype(np.float32) / 255

def chicote(da, db, saida, D, lado=1, amostras=28):
    """whip pan entre A e B: A sai para a esquerda, B entra pela direita (lado=1), ease in-out, obturador 360°
    com 'amostras' subquadros -> rastro de motion blur bem forte no meio"""
    A = sorted(glob.glob(os.path.join(da, "*.png"))); Bq = sorted(glob.glob(os.path.join(db, "*.png")))
    os.makedirs(saida, exist_ok=True)
    io = lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
    for k in range(D):
        ia = cv2.imread(A[min(k, len(A) - 1)]).astype(np.float32)
        ib = cv2.imread(Bq[min(k, len(Bq) - 1)]).astype(np.float32)
        H_, W_ = ia.shape[:2]
        acc = np.zeros_like(ia)
        for j in range(amostras):
            u = min(1.0, max(0.0, (k + (j + 0.5) / amostras) / D))
            off = int(round(io(u) * W_))
            fr = np.empty_like(ia)
            if lado > 0:
                fr[:, :W_ - off] = ia[:, off:]; fr[:, W_ - off:] = ib[:, :off]
            else:
                fr[:, off:] = ia[:, :W_ - off]; fr[:, :off] = ib[:, W_ - off:]
            acc += fr
        cv2.imwrite(os.path.join(saida, f"{k + 1:04d}.png"), np.clip(acc / amostras, 0, 255).astype(np.uint8))
    return saida
