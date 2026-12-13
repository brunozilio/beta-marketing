"""Elementos animados (texto palavra a palavra, lock-ups, pops de ícone) na identidade nova.
Medidas do estudo: palavra entra em 3 quadros (desfoque -> nítido, sem deslizar) no tempo em que é falada (ex1);
entradas laterais com motion blur em 4 quadros (ex2 recorte); pop de selo em 6 quadros (fade, sobe, desfoque)."""
import functools, glob, os, numpy as np, cv2
from PIL import Image
import base as B
import ident as I

QF = 1.0 / B.FPS
EASE_OUT = lambda p: 1 - (1 - min(max(p, 0), 1)) ** 3

def _blur(rgb, a, s):
    if s < 0.6: return rgb, a
    return cv2.GaussianBlur(rgb, (0, 0), s), cv2.GaussianBlur(a, (0, 0), s)

@functools.lru_cache(maxsize=64)
def _sombra_caixa(w, h):
    pad = int(max(8, h * 0.25))
    a = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); a[pad:pad + h, pad:pad + w] = 1
    return cv2.GaussianBlur(a, (0, 0), pad / 2.5), pad

@functools.lru_cache(maxsize=64)
def _traco(w, esp, cor):
    """traço horizontal de pontas redondas com brilho suave (sublinhado da chave)"""
    pad = esp * 4
    S = 3
    m = np.zeros(((esp + 2 * pad) * S, (w + 2 * pad) * S), np.uint8)
    cv2.line(m, ((pad + esp // 2) * S, (pad + esp // 2) * S), ((pad + w - esp // 2) * S, (pad + esp // 2) * S), 255,
             esp * S, cv2.LINE_AA)
    a = cv2.resize(m, (w + 2 * pad, esp + 2 * pad), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    g = cv2.GaussianBlur(a, (0, 0), esp * 1.2) * 0.55
    c = np.array(cor, np.float32) / 255
    al = np.clip(a + g * (1 - a), 0, 1)
    rgb = c[None, None, :] * al[..., None]
    return rgb.astype(np.float32), al.astype(np.float32), pad

class Linha:
    """uma linha de texto cujas palavras aparecem no tempo de cada uma.
    palavras: [(texto, t)]; y = linha de base; alinh: centro/esq/dir; entrada: foco | sobe | esq | dir | cai"""
    def __init__(self, palavras, estilo, tam, cor, x, y, t_fim, alinh="centro", efeito="sombra", entrada="foco",
                 saida="blur", dur=3, cor_sombra=None, maxw=None, caixa=None, sublinhado=None):
        self.estilo, self.tam, self.cor, self.efeito, self.cs = estilo, tam, cor, efeito, cor_sombra
        full = " ".join(p for p, _ in palavras)
        larg = I.largura(full, estilo, tam)
        if maxw and larg > maxw:
            self.tam = tam = tam * maxw / larg; larg = I.largura(full, estilo, tam)
        pos = I.layout(full, estilo, tam)[0]
        x0 = x if alinh == "esq" else (x - larg / 2 if alinh == "centro" else x - larg)
        self.itens, k = [], 0
        for p, t in palavras:
            self.itens.append((p, t, x0 + pos[k][1])); k += len(p) + 1
        self.x0, self.larg, self.y = x0, larg, y
        self.t0 = min(t for _, t in palavras); self.t1 = t_fim
        self.entrada, self.saida, self.dur = entrada, saida, dur * QF
        self.sublinhado = sublinhado                    # cor do traço que se desenha embaixo da chave
        # caixa sólida atrás da linha (palavra-chave): retângulo da altura de caixa-alta + respiro
        self.caixa = caixa
        cap = 0.73 * tam
        if caixa is not None:
            self.px, self.py = 0.24 * tam, 0.17 * tam
            self.ext = (x0 - self.px, y - cap - self.py, x0 + larg + self.px, y + self.py)
        else:
            self.ext = (x0, y - cap, x0 + larg, y + 0.08 * tam)

    def ativo(self, t): return self.t0 - 1e-6 <= t < self.t1

    def _desenhar_caixa(self, acc, t, fade_out):
        """caixa entra varrendo da esquerda em 5 quadros (ease-out) junto com a 1ª palavra; sombra curta embaixo"""
        p = EASE_OUT((t - self.t0 + QF) / (5 * QF))
        if p <= 0: return
        x0, y0, x1, y1 = [int(round(v)) for v in self.ext]
        w, h = max(1, int(round((x1 - x0) * p))), y1 - y0
        sh = _sombra_caixa(x1 - x0, h)
        I.colar(acc, np.zeros(sh[0].shape + (3,), np.float32), sh[0][:, : w + 2 * sh[1]], x0 - sh[1], y0 - sh[1] + int(h * 0.10),
                0.30 * fade_out)
        a = np.ones((h, w), np.float32)
        rgb = np.ones((h, w, 3), np.float32) * (np.array(self.caixa, np.float32) / 255)
        I.colar(acc, rgb, a, x0, y0, fade_out)

    def desenhar(self, acc, t):
        if not self.ativo(t): return
        sai = self.t1 - t
        fade_out = 1.0; blur_out = 0
        if self.saida == "blur" and sai < 2 * QF:
            q = 1 - sai / (2 * QF); fade_out = 1 - q; blur_out = 10 * q
        if self.caixa is not None: self._desenhar_caixa(acc, t, fade_out)
        if self.sublinhado is not None:                # traço: começa 2 quadros depois da última palavra, 7 quadros
            pr = EASE_OUT((t - max(tp for _, tp, _ in self.itens) - 2 * QF) / (7 * QF))
            if pr > 0:
                esp = max(5, int(round(self.tam * 0.055)))
                rgb, a, pad = _traco(int(round(self.larg)), esp, self.sublinhado)
                wv = int(round(self.larg * pr)) + 2 * pad
                I.colar(acc, rgb[:, :wv], a[:, :wv], int(round(self.x0)) - pad, int(round(self.y + 0.27 * self.tam)) - pad,
                        fade_out)
        for p, tp, xp in self.itens:
            e = t - tp
            if e < -1e-6: continue
            pr = min(1, e / self.dur) if self.dur > 0 else 1
            rgb, a, ox, oy = I.raster(p, self.estilo, int(round(self.tam)), self.cor, self.efeito, self.cs)
            alpha = EASE_OUT(pr) * fade_out
            bl = max(10 * (1 - pr) ** 1.5, blur_out)
            dx = dy = 0.0
            amostras = [0.0]
            if self.entrada == "sobe": dy = 26 * (1 - EASE_OUT(pr))
            elif self.entrada in ("esq", "dir") and pr < 1:
                sgn = -1 if self.entrada == "esq" else 1
                d = 260 * (1 - EASE_OUT(pr))
                dx = sgn * d
                vel = 260 * 3 * (1 - pr) ** 2 / (self.dur * B.FPS)          # px por quadro (derivada)
                k = int(min(10, max(1, vel / 6)))
                amostras = list(np.linspace(-0.5, 0.5, k) * vel * sgn) if k > 1 else [0.0]
                bl = min(bl, 2.0)
            elif self.entrada == "cai" and pr < 1:
                d = 420 * (1 - EASE_OUT(pr)); dy = -d
                vel = 420 * 3 * (1 - pr) ** 2 / (self.dur * B.FPS)
                k = int(min(12, max(1, vel / 6)))
                amostras = [("y", v) for v in (np.linspace(-0.5, 0.5, k) * vel)] if k > 1 else [0.0]
                bl = min(bl, 2.0)
            rgb, a = _blur(rgb, a, bl)
            for s in amostras:
                if isinstance(s, tuple): ddx, ddy = dx, dy + s[1]
                else: ddx, ddy = dx + s, dy
                I.colar(acc, rgb, a, int(round(xp + ddx - ox)), int(round(self.y + ddy - oy)), alpha / len(amostras))

def lockup(linhas, x, y0, t_fim, alinh="centro", respiro=0.12, **kw):
    """empilha linhas: cada item = (palavras [(txt,t)], estilo, tam, cor[, efeito][, entrada]).
    entrelinha óptica (tinta da linha de cima + respiro + tinta da de baixo). devolve [Linha]"""
    out, y = [], y0
    ant = None
    for i, ln in enumerate(linhas):
        pal, est, tam, cor = ln[:4]
        ef = ln[4] if len(ln) > 4 else "sombra"
        ent = ln[5] if len(ln) > 5 else kw.get("entrada", "foco")
        full = " ".join(p for p, _ in pal)
        if ant is not None:
            _, _, _, _, b_ant = I.layout(ant[0], ant[1], ant[2])
            _, _, _, t_nov, _ = I.layout(full, est, tam)
            y += int(max(0, b_ant) + respiro * min(ant[2], tam) - t_nov)
        out.append(Linha(pal, est, tam, cor, x, y, t_fim, alinh=alinh, efeito=ef, entrada=ent,
                         cor_sombra=kw.get("cor_sombra"), maxw=kw.get("maxw"), saida=kw.get("saida", "blur")))
        ant = (full, est, tam)
    return out

def bloco(linhas, x, y0, t_fim, W=640, alinh="centro", respiro=0.10, escada=False, sublinha=None, **kw):
    """lock-up como PEÇA ÚNICA (05/10): Montserrat nas linhas + Inter Black na chave; linhas ENCAIXADAS na mesma
    largura W, no mesmo eixo. linhas: [(palavras, estilo, cor, efeito, papel[, entrada])], papel:
      'chave' -> corpo que faz a linha caber em W (80-210 px)
      'apoio' -> cabe em W, no máximo 0,62 do corpo da chave (42-92 px): linha curta não estoura
      'rabo'  -> 1-2 palavras curtas que vão NA MESMA LINHA DE BASE da chave anterior, ao lado dela, a 40% do corpo
    escada=True: linhas de apoio mais curtas encostam alternadamente nas bordas do bloco (ritmo diagonal)
    sublinha=cor: traço animado embaixo da chave"""
    its = []
    for ln in linhas:
        pal, est, cor, ef, papel = ln[:5]
        ent = ln[5] if len(ln) > 5 else kw.get("entrada", "foco")
        if papel == "rabo" and its and its[-1]["papel"] == "chave" and its[-1]["rabo"] is None:
            its[-1]["rabo"] = (pal, est, cor, ef, ent)
            continue
        its.append(dict(pal=pal, est=est, cor=cor, ef=ef, papel="apoio" if papel == "rabo" else papel, ent=ent, rabo=None))
    for it in its:
        w1 = I.largura(" ".join(p for p, _ in it["pal"]), it["est"], 100) / 100
        if it["rabo"]:
            wr1 = I.largura(" ".join(p for p, _ in it["rabo"][0]), it["rabo"][1], 100) / 100
            it["fit"] = W / (w1 + 0.22 + 0.40 * wr1)
        else:
            it["fit"] = W / max(w1, 1e-6)
    chs = [max(80, min(210, it["fit"])) for it in its if it["papel"] == "chave"]
    t_ch = max(chs) if chs else 120
    for it in its:
        it["tam"] = max(80, min(210, it["fit"])) if it["papel"] == "chave" else max(42, min(92, it["fit"], 0.62 * t_ch))
        it["larg"] = I.largura(" ".join(p for p, _ in it["pal"]), it["est"], it["tam"])
        if it["rabo"]:
            it["tr"] = 0.40 * it["tam"]
            it["lr"] = I.largura(" ".join(p for p, _ in it["rabo"][0]), it["rabo"][1], it["tr"])
            it["larg_tot"] = it["larg"] + 0.22 * it["tam"] + it["lr"]
        else:
            it["larg_tot"] = it["larg"]
    Wb = max(it["larg_tot"] for it in its)
    out, y, ant, k_ap = [], y0, None, 0
    cs, saida = kw.get("cor_sombra"), kw.get("saida", "blur")
    for it in its:
        full = " ".join(p for p, _ in it["pal"])
        if ant is not None:
            _, _, _, _, b_ant = I.layout(ant[0], ant[1], ant[2])
            _, _, _, t_nov, _ = I.layout(full, it["est"], it["tam"])
            y += int(max(0, b_ant) + respiro * min(ant[2], it["tam"]) - t_nov)
        sub = (it["cor"] if sublinha is True else sublinha) if it["papel"] == "chave" else None   # traço na cor da chave
        if it["rabo"]:
            xk = x - it["larg_tot"] / 2
            out.append(Linha(it["pal"], it["est"], it["tam"], it["cor"], xk, y, t_fim, alinh="esq", efeito=it["ef"],
                             entrada=it["ent"], cor_sombra=cs, saida=saida, sublinhado=sub))
            pr, er, cr, efr, entr = it["rabo"]
            out.append(Linha(pr, er, it["tr"], cr, xk + it["larg"] + 0.22 * it["tam"], y, t_fim, alinh="esq", efeito=efr,
                             entrada=entr, cor_sombra=cs, saida=saida))
        elif escada and it["papel"] == "apoio" and it["larg"] < 0.8 * Wb:
            lado = "esq" if k_ap % 2 == 0 else "dir"; k_ap += 1
            out.append(Linha(it["pal"], it["est"], it["tam"], it["cor"], x - Wb / 2 if lado == "esq" else x + Wb / 2, y, t_fim,
                             alinh=lado, efeito=it["ef"], entrada=it["ent"], cor_sombra=cs, saida=saida))
        else:
            out.append(Linha(it["pal"], it["est"], it["tam"], it["cor"], x, y, t_fim, alinh=alinh, efeito=it["ef"],
                             entrada=it["ent"], cor_sombra=cs, saida=saida, sublinhado=sub))
        ant = (full, it["est"], it["tam"])
    return out

@functools.lru_cache(maxsize=64)
def _icone(caminho, larg):
    im = np.asarray(Image.open(caminho).convert("RGBA")).astype(np.float32) / 255
    h, w = im.shape[:2]; s = larg / w
    im = cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    rgb, a = im[..., :3] * im[..., 3:4], im[..., 3]
    h, w = a.shape; pad = int(larg * 0.3)
    sh = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); sh[pad:pad + h, pad:pad + w] = a
    sh = cv2.GaussianBlur(np.roll(sh, int(larg * 0.07), 0), (0, 0), larg * 0.07) * 0.40
    return rgb.astype(np.float32), a.astype(np.float32), sh, pad

class Pop:
    """ícone 3D / imagem que pula na tela: fade + sobe 24 px + escala 0.85->1 + desfoque em 6 quadros; flutua leve"""
    def __init__(self, caminho, cx, cy, larg, t0, t1, dur=6, sombra=True, flutua=True):
        self.c, self.cx, self.cy, self.larg, self.t0, self.t1 = caminho, cx, cy, int(larg), t0, t1
        self.dur, self.sombra, self.flutua = dur * QF, sombra, flutua

    def ativo(self, t): return self.t0 - 1e-6 <= t < self.t1

    def desenhar_peso(self, acc, t, peso=1.0):
        self.desenhar(acc, t, peso)

    def desenhar(self, acc, t, peso=1.0):
        if not self.ativo(t): return
        e = t - self.t0; pr = min(1, e / self.dur)
        sai = self.t1 - t
        fo = 1.0 if sai >= 3 * QF else sai / (3 * QF)
        s = 0.85 + 0.15 * EASE_OUT(pr)
        if sai < 3 * QF: s *= 0.92 + 0.08 * fo
        larg = max(8, int(self.larg * s))
        rgb, a, sh, pad = _icone(self.c, larg)
        bl = 8 * (1 - pr) ** 1.5 + (1 - fo) * 6
        rgb, a = _blur(rgb, a, bl)
        dy = 24 * (1 - EASE_OUT(pr)) + (4 * np.sin(2 * np.pi * (t - self.t0) / 2.6) if self.flutua else 0)
        h, w = a.shape
        x, y = int(self.cx - w / 2), int(self.cy - h / 2 + dy)
        al = EASE_OUT(pr) * fo * peso
        if self.sombra:
            I.colar(acc, np.zeros(sh.shape + (3,), np.float32), sh, x - pad, y - pad, al)
        I.colar(acc, rgb, a, x, y, al)

@functools.lru_cache(maxsize=256)
def _quadro_seq(arq, larg):
    im = cv2.imread(arq, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    im = cv2.resize(im, (larg, larg), interpolation=cv2.INTER_AREA)
    a = im[..., 3]; rgb = im[..., 2::-1] * a[..., None]
    pad = int(larg * 0.15)
    sh = np.zeros((larg + 2 * pad, larg + 2 * pad), np.float32); sh[pad:pad + larg, pad:pad + larg] = a
    sh = cv2.GaussianBlur(np.roll(sh, int(larg * 0.035), 0), (0, 0), larg * 0.035) * 0.40
    return np.ascontiguousarray(rgb), np.ascontiguousarray(a), sh, pad

class PopSeq(Pop):
    """ícone 3D ANIMADO no Blender (sequência RGBA de blender/icone3d.py): entrada com mola, giro, flutuação e saída
    já vêm do render (keyframes + motion blur). Aqui: posição, tamanho (quadro do render = 2 x larg) e sombra do alfa."""
    def __init__(self, pasta, cx, cy, larg, t0, t1, sombra=True):
        super().__init__(None, cx, cy, larg, t0, t1, sombra=sombra, flutua=False)
        self.pasta = pasta
        self.arqs = sorted(glob.glob(os.path.join(pasta, "*.png")))

    def desenhar(self, acc, t, peso=1.0):
        if not self.ativo(t) or not self.arqs: return
        k = min(len(self.arqs) - 1, max(0, int(round((t - self.t0) * B.FPS))))
        rgb, a, sh, pad = _quadro_seq(self.arqs[k], 2 * int(self.larg))
        h, w = a.shape
        x, y = int(round(self.cx - w / 2)), int(round(self.cy - h / 2))
        if self.sombra:
            I.colar(acc, np.zeros(sh.shape + (3,), np.float32), sh, x - pad, y - pad, peso)
        I.colar(acc, rgb, a, x, y, peso)
