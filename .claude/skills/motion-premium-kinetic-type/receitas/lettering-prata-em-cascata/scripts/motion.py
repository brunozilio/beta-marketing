"""Motion de icones Ronny1 (estilo CAU).

Um MOTION e um momento em que o fundo desfoca/escurece e icones brancos contam o que a pessoa fala.
Sequencia completa (tudo opcional menos o primeiro icone):
  icone A entra (de baixo pra cima com ease out, por padrao) -> treme -> estilhaca (break)
  -> icone B se monta com os pedacos (assemble) ou entra -> brilho (sparkle) -> cresce (grow)
  -> sai (pra baixo com ease in, por padrao) e o fundo volta.

Config (um dict por motion, tempos em segundos da timeline de saida):
  dict(bg_in=16.28, out=21.70,                 # fundo comeca a desfocar / icone comeca a sair
       center=(0.50, 0.47), width=560,          # posicao (fracao da tela) e largura do icone em px
       a=dict(icon="old_house", t=16.32, enter="bottom"),
       break_t=17.70,                           # opcional: estilhaca A
       b=dict(icon="new_house", t=18.60, enter="assemble"),   # opcional
       sparkle=20.50, grow=21.18, exit="down")  # opcionais
  enter: bottom | top | left | right | fly | pop | assemble (so para B, depois de um break)
  exit:  down | up | left | right | fly | pop
  icon:  nome de ICONS abaixo, ou caminho de um PNG (silhueta branca/qualquer cor com alpha)
"""
import math, random
import numpy as np, cv2
import os
def _fonte_heavy():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts", "HelveticaNeue-Heavy.otf")
    return p   # sem o arquivo, ImageFont.truetype da OSError e o icone sai sem o "$" (ver icon_dollar_cycle)
from PIL import Image, ImageDraw

W, H = 1080, 1920

def _bez(p1x, p1y, p2x, p2y):
    def f(x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(30):
            t = (lo + hi) / 2
            bx = 3*(1-t)**2*t*p1x + 3*(1-t)*t**2*p2x + t**3
            lo, hi = (t, hi) if bx < x else (lo, t)
        t = (lo + hi) / 2
        return 3*(1-t)**2*t*p1y + 3*(1-t)*t**2*p2y + t**3
    return f
EASY = _bez(0.70, 0.0, 0.30, 1.0)       # easy ease (in e out)
OUTQ = _bez(0.12, 0.90, 0.25, 1.0)      # ease out forte
EASE_IN = _bez(0.70, 0.0, 1.0, 1.0)     # ease in

def back_out(x, s=1.5):
    x = min(1, max(0, x)) - 1
    return x * x * ((s + 1) * x + s) + 1

IN_D, NEW_D, OUT_D = 0.48, 0.50, 0.38
BG_IN_D, BG_OUT_D = 0.30, 0.32
SHAKE_D = 0.24

# ------------------------------------------------------------------ icones vetoriais (canvas 1000x1000)
K = 4

def _canvas():
    im = Image.new("L", (1000 * K, 1000 * K), 0)
    return im, ImageDraw.Draw(im)

def P(pts): return [(x * K, y * K) for x, y in pts]
def R(x0, y0, x1, y1): return [x0 * K, y0 * K, x1 * K, y1 * K]

def icon_old_house():
    im, d = _canvas()
    d.polygon(P([(95, 470), (500, 150), (905, 470)]), fill=255)
    d.polygon(P([(642, 190), (668, 176), (690, 192), (722, 180), (722, 330), (642, 330)]), fill=255)
    d.polygon(P([(690, 320), (745, 365), (712, 382), (668, 352)]), fill=0)
    d.line(P([(150, 478), (850, 478)]), fill=0, width=16 * K)
    d.rectangle(R(170, 488, 830, 878), fill=255)
    d.rectangle(R(440, 660, 560, 878), fill=0)
    d.line(P([(440, 690), (560, 780)]), fill=255, width=18 * K)
    d.line(P([(440, 790), (560, 720)]), fill=255, width=18 * K)
    d.rectangle(R(238, 560, 372, 684), fill=0)
    d.line(P([(232, 556), (378, 690)]), fill=255, width=20 * K)
    d.line(P([(378, 556), (232, 690)]), fill=255, width=20 * K)
    d.rectangle(R(628, 560, 762, 684), fill=0)
    d.polygon(P([(628, 560), (700, 560), (655, 610), (628, 640)]), fill=255)
    d.polygon(P([(762, 684), (762, 618), (730, 655), (700, 684)]), fill=255)
    d.line(P([(300, 488), (322, 520), (305, 540), (330, 556)]), fill=0, width=9 * K)
    d.line(P([(830, 870), (790, 830), (805, 800), (770, 760), (785, 720)]), fill=0, width=9 * K)
    d.line(P([(180, 850), (215, 812), (205, 790), (238, 760)]), fill=0, width=8 * K)
    d.rectangle(R(90, 888, 910, 914), fill=255)
    return im.rotate(-4, resample=Image.BICUBIC, center=(500 * K, 600 * K))

def icon_new_house():
    im, d = _canvas()
    d.rectangle(R(120, 280, 880, 322), fill=255)
    d.rectangle(R(320, 322, 840, 548), fill=255)
    d.rectangle(R(100, 548, 900, 582), fill=255)
    d.rectangle(R(140, 582, 860, 878), fill=255)
    d.rectangle(R(372, 368, 788, 506), fill=0)
    for x in (510, 650):
        d.rectangle(R(x - 8, 368, x + 8, 506), fill=255)
    d.rectangle(R(190, 630, 470, 840), fill=0)
    d.rectangle(R(322, 630, 338, 840), fill=255)
    d.rectangle(R(560, 650, 655, 878), fill=0)
    d.ellipse(R(632, 755, 646, 769), fill=255)
    d.rectangle(R(705, 630, 810, 760), fill=0)
    d.rectangle(R(130, 470, 320, 482), fill=255)
    for x in range(140, 320, 36):
        d.rectangle(R(x, 482, x + 8, 548), fill=255)
    d.rectangle(R(70, 888, 930, 914), fill=255)
    return im

def icon_dollar_cycle():
    im, d = _canvas()
    d.arc(R(150, 150, 850, 850), start=200, end=520, fill=255, width=70 * K)
    d.polygon(P([(640, 120), (800, 160), (700, 290)]), fill=255)
    d.ellipse(R(300, 300, 700, 700), fill=0)
    from PIL import ImageFont
    try:
        f = ImageFont.truetype(_fonte_heavy(), 380 * K)
        d.text((500 * K, 520 * K), "$", font=f, fill=255, anchor="mm")
    except OSError:
        pass
    return im

def icon_key():
    im, d = _canvas()
    d.ellipse(R(110, 330, 450, 670), fill=255)
    d.ellipse(R(210, 430, 350, 570), fill=0)
    d.rectangle(R(430, 455, 900, 545), fill=255)
    d.rectangle(R(760, 545, 820, 660), fill=255)
    d.rectangle(R(640, 545, 700, 620), fill=255)
    return im

ICONS = {"old_house": icon_old_house, "new_house": icon_new_house,
         "dollar_cycle": icon_dollar_cycle, "key": icon_key}

def load_icon(name):
    if name in ICONS:
        return ICONS[name]()
    im = Image.open(name).convert("RGBA")
    a = im.split()[-1].resize((1000 * K, 1000 * K * im.height // im.width), Image.LANCZOS)
    return a

def to_sprite(mask_img, width):
    m = mask_img.resize((1000, max(1, int(1000 * mask_img.height / mask_img.width))), Image.LANCZOS)
    a = np.asarray(m).astype(np.float32) / 255
    ys, xs = np.where(a > 0.01)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = width / a.shape[1]
    a = cv2.resize(a, (width, max(1, int(a.shape[0] * s))), interpolation=cv2.INTER_AREA)
    h, w = a.shape
    pad = 70
    A = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    A[pad:pad + h, pad:pad + w] = a
    g = np.linspace(1.0, 0.80, A.shape[0])[:, None]          # sombreado branco -> cinza claro
    shade = np.repeat(g, A.shape[1], axis=1)
    col = np.stack([shade * 255, shade * 255, shade * 252], -1)
    sh = np.roll(cv2.GaussianBlur(A, (0, 0), 9), 10, axis=0) * 0.55
    halo = cv2.GaussianBlur(A, (0, 0), 34) * 0.30
    sh = 1 - (1 - np.clip(sh, 0, 1)) * (1 - np.clip(halo, 0, 1))
    alpha = A + sh * (1 - A)
    return dict(c=(col * A[..., None]).astype(np.float32), a=alpha.astype(np.float32), core=A)

def star_sprite(size=96):
    s = size * 4
    im = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(im)
    c = s / 2
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        r = s * 0.48 if i % 2 == 0 else s * 0.11
        pts.append((c + r * math.cos(ang), c + r * math.sin(ang)))
    d.polygon(pts, fill=255)
    a = np.pad(np.asarray(im.resize((size, size), Image.LANCZOS)).astype(np.float32) / 255, 20)
    alpha = np.clip(a + cv2.GaussianBlur(a, (0, 0), 8) * 0.6, 0, 1)
    return dict(c=(np.repeat(alpha[..., None], 3, -1) * 255).astype(np.float32), a=alpha.astype(np.float32))

def shatter(sp, n=30, seed=3):
    rng = np.random.RandomState(seed)
    core = sp["core"]
    h, w = core.shape
    ys, xs = np.where(core > 0.3)
    idx = rng.choice(len(xs), min(n, len(xs)), replace=False)
    seeds = np.stack([xs[idx], ys[idx]], 1).astype(np.float32)
    gy, gx = np.mgrid[0:h, 0:w]
    lab = ((gx[..., None] - seeds[:, 0]) ** 2 + (gy[..., None] - seeds[:, 1]) ** 2).argmin(-1)
    pieces = []
    for k in range(len(seeds)):
        m = cv2.GaussianBlur((lab == k).astype(np.float32), (0, 0), 0.6)
        a = sp["a"] * m
        if a.max() < 0.05: continue
        yy, xx = np.where(a > 0.004)
        y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
        pc = dict(c=(sp["c"] * m[..., None])[y0:y1, x0:x1].copy(), a=a[y0:y1, x0:x1].copy())
        ccy, ccx = np.mean(yy), np.mean(xx)
        pc["anchor"] = (ccx - x0, ccy - y0)
        pieces.append((pc, (ccx - w / 2, ccy - h / 2)))
    return pieces

def warp_blit(dstC, dstA, sp, cx, cy, scale=1.0, rot=0.0, alpha=1.0, blur=0.0, anchor=None, add=False):
    if alpha <= 0.003 or scale <= 0.01: return
    c, a = sp["c"], sp["a"]
    h, w = a.shape
    ax, ay = anchor if anchor is not None else (w / 2, h / 2)
    M = cv2.getRotationMatrix2D((ax, ay), -rot, scale)
    M[0, 2] += cx - ax
    M[1, 2] += cy - ay
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    x0 = int(max(0, math.floor(corners[:, 0].min() - blur * 3 - 2)))
    y0 = int(max(0, math.floor(corners[:, 1].min() - blur * 3 - 2)))
    x1 = int(min(W, math.ceil(corners[:, 0].max() + blur * 3 + 2)))
    y1 = int(min(H, math.ceil(corners[:, 1].max() + blur * 3 + 2)))
    if x1 <= x0 or y1 <= y0: return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    cw = cv2.warpAffine(c, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=0)
    aw = cv2.warpAffine(a, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=0)
    if blur > 0.5:
        cw = cv2.GaussianBlur(cw, (0, 0), blur); aw = cv2.GaussianBlur(aw, (0, 0), blur)
    aw *= alpha; cw *= alpha
    if add:
        dstC[y0:y1, x0:x1] += cw; dstA[y0:y1, x0:x1] += aw
        return
    dstC[y0:y1, x0:x1] *= (1 - aw[..., None]); dstC[y0:y1, x0:x1] += cw
    dstA[y0:y1, x0:x1] = dstA[y0:y1, x0:x1] * (1 - aw) + aw

def enter_state(kind, k):
    p = OUTQ(k)
    if kind == "bottom": return (0.0, 0.62 * H * (1 - p), 1.0, 7 * (1 - p), 1.0)
    if kind == "top":    return (0.0, -0.62 * H * (1 - p), 1.0, -7 * (1 - p), 1.0)
    if kind == "left":   return (-0.85 * W * (1 - p), 0.0, 1.0, -8 * (1 - p), 1.0)
    if kind == "right":  return (0.85 * W * (1 - p), 0.0, 1.0, 8 * (1 - p), 1.0)
    if kind == "fly":    return (-0.55 * W * (1 - p), -0.38 * H * (1 - p), 3.2 - 2.2 * p, -22 * (1 - p), min(1, k / 0.25))
    return (0.0, 0.0, 0.3 + 0.7 * back_out(k), 0.0, min(1, k / 0.3))      # pop

def exit_state(kind, k):
    q = EASE_IN(k)
    if kind == "down":  return (0.0, 0.70 * H * q, 1.0, -6 * q, 1.0)
    if kind == "up":    return (0.0, -0.70 * H * q, 1.0, 6 * q, 1.0)
    if kind == "left":  return (-0.9 * W * q, 0.0, 1.0, -8 * q, 1.0)
    if kind == "right": return (0.9 * W * q, 0.0, 1.0, 8 * q, 1.0)
    if kind == "fly":   return (0.62 * W * q, -0.34 * H * q, 1 + 1.6 * q, 18 * q, 1 - q ** 2)
    return (0.0, 0.0, 1 - 0.8 * q, 0.0, 1 - q)                              # pop

class IconMotion:
    def __init__(self, cfg, seed=0):
        self.cfg = cfg
        self.cx, self.cy = cfg.get("center", (0.5, 0.47))
        self.cx *= W; self.cy *= H
        iw = cfg.get("width", 560)
        self.A = cfg["a"]
        self.B = cfg.get("b")
        self.brk = cfg.get("break_t")
        self.out = cfg["out"]
        self.exit = cfg.get("exit", "down")
        self.spA = to_sprite(load_icon(self.A["icon"]), iw)
        self.spB = to_sprite(load_icon(self.B["icon"]), iw) if self.B else None
        self.star = star_sprite(96)
        rng = random.Random(5 + seed)
        if self.brk:
            self.pA = shatter(self.spA, 30, seed=3 + seed)
            self.vA = []
            for pc, (ox, oy) in self.pA:
                dist = math.hypot(ox, oy) + 1e-3
                sp = rng.uniform(650, 1350)
                self.vA.append((ox / dist * sp + rng.uniform(-120, 120), oy / dist * sp * 0.8 - rng.uniform(250, 700),
                                rng.uniform(-520, 520), rng.uniform(0.0, 0.05)))
            self.dust = []
            for _ in range(46):
                ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(500, 1500)
                self.dust.append((rng.uniform(-200, 200), rng.uniform(-120, 160), math.cos(ang) * sp, math.sin(ang) * sp - 300,
                                  rng.uniform(3, 9), rng.uniform(0.35, 0.7)))
        if self.B and self.B.get("enter") == "assemble":
            self.pB = shatter(self.spB, 26, seed=8 + seed)
            self.aB = []
            for pc, (ox, oy) in self.pB:
                ang = math.atan2(oy, ox) + rng.uniform(-0.5, 0.5); dist = rng.uniform(650, 1100)
                self.aB.append((math.cos(ang) * dist, math.sin(ang) * dist, rng.uniform(-220, 220), rng.uniform(0, 0.16)))
        self.stars = [(0.36, -0.42, 0.00, 1.0), (-0.44, -0.20, 0.09, 0.75), (0.47, 0.05, 0.17, 0.6), (-0.10, -0.55, 0.24, 0.55)]

    # ---- fundo / camera
    def bg_amount(self, t):
        a, o = self.cfg["bg_in"], self.out
        if t < a or t > o + BG_OUT_D: return 0.0
        if t < a + BG_IN_D: return EASY((t - a) / BG_IN_D)
        if t > o: return 1 - EASY((t - o) / BG_OUT_D)
        return 1.0

    def shake(self, t):
        if self.brk and self.brk <= t < self.brk + 0.40:
            k = math.exp(-(t - self.brk) / 0.11)
            return 18 * k * math.sin((t - self.brk) * 2 * math.pi * 23), 14 * k * math.cos((t - self.brk) * 2 * math.pi * 19)
        return 0.0, 0.0

    # ---- estados
    def _grow(self, t, base_t):
        sc = 1.0
        if self.B and self.B.get("enter") == "assemble":
            land = self.B["t"] + NEW_D + 0.16
            if land <= t < land + 0.35: sc *= 1 + 0.07 * math.sin(math.pi * (t - land) / 0.35)
        sp = self.cfg.get("sparkle")
        if sp and t >= sp: sc *= 1 + 0.05 * math.sin(math.pi * min(1, (t - sp) / 0.30))
        g = self.cfg.get("grow")
        if g and t >= g: sc *= 1 + 0.16 * back_out((t - g) / 0.35, 1.2)
        return sc

    def _state_A(self, t):
        tA = self.A["t"]
        if t < tA: return None
        k = (t - tA) / IN_D
        if k < 1: return enter_state(self.A.get("enter", "bottom"), k)
        fy = 5 * math.sin((t - tA) * 2 * math.pi * 0.6)
        sc = (1 + 0.03 * EASY(min(1, (t - tA - IN_D) / 0.9)))
        dx = rot = 0.0
        if self.brk and t >= self.brk - SHAKE_D:
            q = (t - (self.brk - SHAKE_D)) / SHAKE_D
            dx = (4 + 10 * q) * math.sin(t * 2 * math.pi * 21)
            rot = 2.5 * q * math.sin(t * 2 * math.pi * 17)
            sc *= 1 - 0.05 * q
        if not self.B:
            sc *= self._grow(t, tA)
            if t >= self.out:
                e = exit_state(self.exit, min(1, (t - self.out) / OUT_D))
                return (dx + e[0], fy + e[1], sc * e[2], rot + e[3], e[4])
        elif not self.brk and t >= self.B["t"]:                 # troca direta sem quebra
            e = exit_state("pop", min(1, (t - self.B["t"]) / 0.2))
            return (e[0], fy + e[1], sc * e[2], e[3], e[4])
        return (dx, fy, sc, rot, 1.0)

    def _state_B(self, t):
        tB = self.B["t"]
        if t < tB: return None
        kind = self.B.get("enter", "pop")
        fy = 5 * math.sin((t - tB) * 2 * math.pi * 0.6)
        sc = self._grow(t, tB)
        if kind != "assemble" and t < tB + IN_D:
            e = enter_state(kind, (t - tB) / IN_D)
            return (e[0], fy + e[1], sc * e[2], e[3], e[4])
        if t >= self.out:
            e = exit_state(self.exit, min(1, (t - self.out) / OUT_D))
            return (e[0], fy + e[1], sc * e[2], e[3], e[4])
        return (0.0, fy, sc, 0.0, 1.0)

    def _draw_multi(self, C, A, sp, t, fn):
        st = fn(t)
        if st is None or st[4] <= 0.003: return
        prev = fn(t - 1 / 48)
        sp_px = 0 if prev is None else math.hypot(st[0] - prev[0], st[1] - prev[1]) + abs(st[2] - prev[2]) * 400
        n = 1 if sp_px < 5 else min(8, 2 + int(sp_px / 18))          # motion blur por sub-amostragem
        if n == 1:
            warp_blit(C, A, sp, self.cx + st[0], self.cy + st[1], st[2], st[3], st[4], 0)
            return
        tC = np.zeros_like(C); tA = np.zeros_like(A)
        for i in range(n):
            s2 = fn(t - (i / (n - 1)) * (1 / 48))
            if s2 is None: continue
            warp_blit(tC, tA, sp, self.cx + s2[0], self.cy + s2[1], s2[2], s2[3], s2[4] / n, 0, add=True)
        tA = np.clip(tA, 0, 1)
        C *= (1 - tA[..., None]); C += tC
        A[:] = A * (1 - tA) + tA

    def end_time(self):
        return self.out + max(OUT_D, BG_OUT_D)

    def draw(self, C, A, t):
        if t < self.cfg["bg_in"] or t > self.end_time(): return
        tA = self.A["t"]
        endA = self.brk if self.brk else (self.B["t"] + 0.2 if self.B else self.end_time())
        if tA <= t < endA:
            self._draw_multi(C, A, self.spA, t, self._state_A)
        if self.brk and self.brk <= t < self.brk + 0.95:
            self._draw_break(C, A, t)
        if self.B and t >= self.B["t"]:
            if self.B.get("enter") == "assemble" and t < self.B["t"] + NEW_D + 0.16:
                self._draw_assemble(C, A, t)
            else:
                self._draw_multi(C, A, self.spB, t, self._state_B)
        sp = self.cfg.get("sparkle")
        if sp:
            sc = self._grow(t, 0)
            for (sx, sy, d, s) in self.stars:
                k = (t - sp - d) / 0.55
                if 0 <= k <= 1:
                    pop = math.sin(math.pi * k) ** 0.8
                    iw = (self.spB or self.spA)["core"].shape[1]
                    warp_blit(C, A, self.star, self.cx + sx * iw * sc, self.cy + sy * iw * sc, s * pop, 90 * k, min(1, pop * 1.4), 0)

    def _draw_break(self, C, A, t):
        dt = t - self.brk
        base_sc = self._state_A(self.brk - 1e-3)[2]
        for (pc, (ox, oy)), (vx, vy, w_, delay) in zip(self.pA, self.vA):
            tt = max(0.0, dt - delay)
            x = self.cx + ox * base_sc + vx * tt
            y = self.cy + oy * base_sc + vy * tt + 0.5 * 2600 * tt * tt
            al = 1.0 if tt < 0.28 else max(0.0, 1 - (tt - 0.28) / 0.45)
            warp_blit(C, A, pc, x, y, base_sc * (1 - 0.15 * min(1, tt / 0.6)), w_ * tt, al, min(6, tt * 14), anchor=pc["anchor"])
        for (x0, y0, vx, vy, r, life) in self.dust:
            if dt > life: continue
            k = dt / life
            x = self.cx + x0 + vx * dt
            y = self.cy + y0 + vy * dt + 0.5 * 1400 * dt * dt
            rr = r * (1 - 0.5 * k); a = (1 - k) ** 1.5
            y0i, y1i = int(max(0, y - rr - 2)), int(min(H, y + rr + 3))
            x0i, x1i = int(max(0, x - rr - 2)), int(min(W, x + rr + 3))
            if y1i <= y0i or x1i <= x0i: continue
            gy, gx = np.mgrid[y0i:y1i, x0i:x1i]
            m = np.clip(rr + 0.5 - np.hypot(gx - x, gy - y), 0, 1) * a
            C[y0i:y1i, x0i:x1i] = C[y0i:y1i, x0i:x1i] * (1 - m[..., None]) + 245 * m[..., None]
            A[y0i:y1i, x0i:x1i] = A[y0i:y1i, x0i:x1i] * (1 - m) + m
        if dt < 0.10:
            core = self.spA["core"]
            warp_blit(C, A, dict(c=255 * np.repeat(core[..., None], 3, -1), a=core),
                      self.cx, self.cy, base_sc * (1 + dt * 1.5), 0, (1 - dt / 0.10) * 0.55, 10 + dt * 120)

    def _draw_assemble(self, C, A, t):
        for (pc, (ox, oy)), (fx, fy, r0, delay) in zip(self.pB, self.aB):
            k = (t - self.B["t"] - delay) / NEW_D
            if k <= 0: continue
            p = OUTQ(min(1, k))
            warp_blit(C, A, pc, self.cx + ox + fx * (1 - p), self.cy + oy + fy * (1 - p), 1.0 + 0.6 * (1 - p),
                      r0 * (1 - p), min(1, k / 0.35), (1 - p) * 9, anchor=pc["anchor"])

    def sfx_events(self):
        ev = []
        ka = self.A.get("enter", "bottom")
        ev.append((self.A["t"] + (0.0 if ka == "pop" else IN_D * 0.25), "whoosh", -14.0))
        if self.brk: ev.append((self.brk, "crash", -9.0))
        if self.B:
            kb = self.B.get("enter", "pop")
            ev.append((self.B["t"] + (NEW_D * 0.6 if kb == "assemble" else IN_D * 0.25), "whoosh", -15.0))
        if self.cfg.get("sparkle"): ev.append((self.cfg["sparkle"], "shimmer", -17.0))
        ev.append((self.out + OUT_D * 0.75, "whoosh", -15.0))
        return ev

class Motions:
    """Todos os motions do video."""
    def __init__(self, cfgs):
        self.items = [IconMotion(c, i) for i, c in enumerate(cfgs or [])]
    def bg_amount(self, t):
        return max([m.bg_amount(t) for m in self.items] or [0.0])
    def shake(self, t):
        for m in self.items:
            s = m.shake(t)
            if s != (0.0, 0.0): return s
        return 0.0, 0.0
    def draw(self, C, A, t):
        for m in self.items: m.draw(C, A, t)
    def sfx_events(self):
        return [e for m in self.items for e in m.sfx_events()]
