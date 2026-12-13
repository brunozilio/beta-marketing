"""Câmera virtual sobre a fonte 9:16 4K (fundamento da edição premium):
- zoom base por cenário (o sofá tem vinheta de lente nos cantos: 1.15 tira);
- em cada jump cut alterna ABERTO / FECHADO (esconde o pulo), com deriva lenta dentro do plano;
- movimentos extras do roteiro (punch suave no meio do plano) com easy-ease e motion blur (subquadros);
- no fechado o rosto fica a ~38% da altura; nada sai do quadro."""
import json, os, numpy as np
import base as B
import rosto

ZB = {"couch_beige": 1.15, "couch_pink": 1.15, "counter_pink": 1.06, "estudio": 1.0}

def _bez(p1x, p1y, p2x, p2y):
    xs = np.linspace(0, 1, 2001)
    X = 3 * (1 - xs) ** 2 * xs * p1x + 3 * (1 - xs) * xs ** 2 * p2x + xs ** 3
    Y = 3 * (1 - xs) ** 2 * xs * p1y + 3 * (1 - xs) * xs ** 2 * p2y + xs ** 3
    return lambda t: float(np.interp(min(max(t, 0), 1), X, Y))

EASE_IO = _bez(0.72, 0.0, 0.28, 1.0)
SUAVE = _bez(0.65, 0.0, 0.35, 1.0)      # destaque (lento e suave): sem pico brusco no meio
CURVAS = {"io": EASE_IO, "suave": SUAVE}

def _curva(x, k):
    """curva opcional no fim da tupla (lados/moves: índice 3; travessias: índice 2); padrão = EASE_IO"""
    return CURVAS[x[k]] if len(x) > k else EASE_IO

class Cam:
    def __init__(self, n, fechado=1.30, moves=(), comeca_fechado=False, deriva=0.035, plano=None, punches=(), lados=()):
        """moves: [(t0, dur, fator)] -> a partir de t0 vai (easy-ease, dur s) para zb*fator dentro do plano.
        plano: {indice_do_plano: fator} força o enquadramento de um plano (1.0 aberto, 1.3 fechado...)"""
        self.n = n
        self.zb = ZB[B.SETUP[B.short(n)["clip"]]]
        self.cortes = [0.0] + B.cortes(n) + [B.n_quadros(n) / B.FPS]
        d = rosto.rastrear(n)
        N = d["n"]
        f = np.array([[x if x is not None else np.nan for x in r[1:]] for r in d["faces"]], float)
        idx = np.arange(N)
        for c in range(3):                          # preenche buracos
            ok = ~np.isnan(f[:, c])
            f[:, c] = np.interp(idx, idx[ok], f[ok, c])
        # suaviza dentro de cada plano (sem vazar no corte)
        sig = 0.7 * B.FPS
        r = int(3 * sig); ker = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); ker /= ker.sum()
        f[:, 0] += B.EXP                            # coordenadas do quadro largo (fundo expandido nos lados)
        self.f = f.copy()
        cq = [int(round(c * B.FPS)) for c in self.cortes]
        for k in range(len(cq) - 1):
            a, b = cq[k], min(N, cq[k + 1])
            for c in range(3):
                v = np.pad(f[a:b, c], r, mode="edge")
                self.f[a:b, c] = np.convolve(v, ker, "valid")
        self.N = N
        self.fechado, self.deriva, self.moves = fechado, deriva, sorted(moves)
        self.punches = sorted(punches)                     # [(t, fator)]: corte de zoom (troca seca de enquadramento)
        self.lados = sorted(lados)                         # [(t_ini, t_fim, o)]: pan 'io' do rosto para a fração o
        self.travessias = []                               # [(a, b[, curva])]: a janela inteira desliza do enquadramento de
                                                           # antes ao de depois (nunca atravessa corte: o rosto pularia)
        self.chicotes = []                                 # [(a, b)]: chicotes dos destaques (obturador 540°, blur forte)
        plano = plano or {}
        self.fator_plano = [plano.get(k, (fechado if ((k % 2 == 1) != comeca_fechado) else 1.0))
                            for k in range(len(self.cortes) - 1)]

    def plano_de(self, t):
        for k in range(len(self.cortes) - 1):
            if t < self.cortes[k + 1] - 1e-9: return k
        return len(self.cortes) - 2

    def fator(self, t):
        """(fator, ts, te): enquadramento em t sem a deriva (plano, punches e movimentos do roteiro)"""
        k = self.plano_de(t)
        ts, te = self.cortes[k], self.cortes[k + 1]
        fat = self.fator_plano[k]
        for (tp, f) in self.punches:                    # corte de zoom dentro do plano: novo enquadramento e nova deriva
            if ts <= tp <= t: ts, fat = tp, f
        for mv in self.moves:                            # movimentos dentro do plano
            m0, dur, alvo = mv[:3]
            if ts <= m0 < te and t >= m0:
                p = 1.0 if dur < 0.01 else _curva(mv, 3)((t - m0) / dur)      # troca seca = degrau
                fat = fat + (alvo - fat) * p
        return fat, ts, te

    def zoom(self, t):
        fat, ts, te = self.fator(t)
        return self.zb * fat * (1 + self.deriva * (t - ts) / max(te - ts, 0.5))

    def o_de(self, t):
        """posição horizontal do rosto pedida (0.5 = centro; 0.70 = rosto à direita, bloco à esquerda). Pan 'io';
        se houver corte dentro do pan, troca seca no corte"""
        o = 0.5
        for ld in self.lados:
            a, b, alvo = ld[:3]
            if t < a: break
            corte = next((c for c in self.cortes[1:-1] if a < c <= b), None)
            if corte is not None:
                if t >= corte: o = alvo
                continue
            if t >= b or b - a < 0.01: o = alvo           # troca seca = degrau (uma rampa de 1 ms cai entre quadros
            else: return o + (alvo - o) * _curva(ld, 3)((t - a) / max(b - a, 1e-6))    # e pisca 1 quadro)
        return o

    def janela(self, t, t_rosto=None):
        """(cx, cy, z) da janela na fonte. t_rosto: posição do rosto desse instante (texto preso ao cenário não
        balança com o rosto, igual ao motor do edit-falando). Dentro de uma travessia a janela vai, em easy-ease contínuo,
        do enquadramento de antes ao de depois do corte (o cenário é o mesmo; só a pessoa pula, escondida no blur)"""
        for tv in self.travessias:
            a, b = tv[:2]
            if a <= t < b:
                A, Bj = self._janela(a - 1e-4, t_rosto), self._janela(b)
                p = _curva(tv, 2)((t - a) / (b - a))
                return tuple(A[i] + (Bj[i] - A[i]) * p for i in range(3))
        return self._janela(t, t_rosto)

    def _janela(self, t, t_rosto=None):
        z = self.zoom(t)
        i = min(self.N - 1, max(0, int(round((t if t_rosto is None else t_rosto) * B.FPS))))
        fx, fy, fw = self.f[i]
        W, H = B.SW / z, B.SH / z
        k = float(np.clip((z - 1.0) / 0.35, 0, 1))          # quanto mais fechado, mais centrado no rosto
        cx = (B.EXP + B.SW / 2) * (1 - k) + fx * k
        o = self.o_de(t)
        if abs(o - 0.5) > 1e-3:                              # enquadramento lateral do edit-falando
            wgt = min(1.0, abs(o - 0.5) / 0.2)
            cx = cx * (1 - wgt) + (fx + (0.5 - o) * W) * wgt
            # trava: no bloco lateral até ~1/4 da cabeça sai pela borda; no destaque (o >= 0.80), metade do rosto
            meia = (0.02 * fw) if abs(o - 0.5) >= 0.30 else (0.45 * fw + 28)
            lo, hi = fx + meia - W / 2, fx - meia + W / 2
            cx = min(max(cx, lo), hi) if lo <= hi else fx
        cy = B.SH / 2 * (1 - k) + (fy + 0.12 * H) * k
        cx = min(max(cx, W / 2), B.SWX - W / 2); cy = min(max(cy, H / 2), B.SH - H / 2)
        return cx, cy, z

    def matriz(self, t):
        cx, cy, z = self.janela(t)
        W, H = B.SW / z, B.SH / z
        return np.float32([[W / B.OW, 0, cx - W / 2], [0, H / B.OH, cy - H / 2]])

    def amostras(self, t):
        """subquadros do obturador 180° conforme o movimento (motion blur); nunca atravessa corte"""
        h = 0.25 / B.FPS
        degraus = (self.cortes[1:-1] + [p[0] for p in self.punches] + [l[0] for l in self.lados if l[1] - l[0] < 0.01]
                   + [m[0] for m in self.moves if m[1] < 0.01])        # o blur nunca atravessa troca seca
        if any(abs(t - c) < 0.75 / B.FPS for c in degraus): return [t]  # (o quadro misturaria 2 enquadramentos)
        a, b = self.janela(t - h), self.janela(t + h)
        s = B.OW / (B.SW / a[2])
        desl = max(abs(a[0] - b[0]) * s, abs(a[1] - b[1]) * s, abs(B.SW / a[2] - B.SW / b[2]) * s)
        if desl > 4 and any(ca <= t <= cb for ca, cb in self.chicotes):
            h = 0.5 / B.FPS; desl *= 2                       # movimento do destaque: obturador 360° (blur natural, liso)
            return list(np.linspace(t - h, t + h, int(min(48, max(3, np.ceil(desl / 3))))))
        if desl > 40:                                        # movimento rápido: obturador 360°, passo de 4 px
            h = 0.5 / B.FPS; desl *= 2
            return list(np.linspace(t - h, t + h, int(min(48, max(2, np.ceil(desl / 4))))))
        k = int(min(12, max(1, np.ceil(desl / 2.5))))
        return [t] if k == 1 else list(np.linspace(t - h, t + h, k))
