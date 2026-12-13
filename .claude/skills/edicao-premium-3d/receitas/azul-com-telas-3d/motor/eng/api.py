"""Atalhos para escrever os roteiros: palavras com tempo, lock-ups, cenas, sons."""
import numpy as np, cv2
import base as B
import ident as I
import elems as E
import cenas as C
from cam import Cam

ICON = B.MOTION + r"\assets3d\icons"
QF = 1.0 / B.FPS

class Roteiro:
    def __init__(self, n, **cam_kw):
        self.n = n
        self.cam = Cam(n, **cam_kw)
        self.elementos, self.cenas, self.efeitos, self.sons = [], [], [], []
        self._pk = None

    def _pre(self, src, esc):
        """anti-alias antes de reduzir a fonte 4K (cache do quadro atual)"""
        k = (id(src), round(esc, 1))
        if self._pk is None or self._pk[0] != k:
            s = 0.42 * esc
            self._pk = (k, cv2.GaussianBlur(src, (0, 0), s))
        return self._pk[1]

    def som(self, t, tipo, ganho=0.0):
        self.sons.append((round(t, 3), tipo, ganho))

def W(n, frase, mostrar=None, depois=0.0, antes=1):
    """[(palavra exibida, tempo)] da frase falada; 'antes' = quadros de antecipação (ex1: 0-1)"""
    t0, t1 = B.achar(n, frase, depois)
    k = len(frase.split())
    ws = [w for w in B.palavras(n) if w[1] >= t0 - 1e-6][:k]
    disp = mostrar.split() if mostrar else [w[0] for w in ws]
    assert len(disp) == len(ws), (frase, mostrar)
    return [(d, max(0.0, w[1] - antes * QF)) for d, w in zip(disp, ws)]

def fim_de(n, frase, depois=0.0, folga=0.10):
    return B.achar(n, frase, depois)[1] + folga

def ini_de(n, frase, depois=0.0):
    return B.achar(n, frase, depois)[0]

def icone(nome):
    return f"{ICON}\\{nome}.png"

# ---------------------------------------------------------------- regra: NENHUM texto/ícone na frente do rosto/boca
MARGEM = 26
SZ_TOPO, SZ_BASE = 250, 1500                       # safe zone do Reels (memória safe-zone-reels)
SZ_ESQ, SZ_DIR, SZ_DIR_BAIXO, SZ_Y_BOTOES = 70, 1010, 1010, 1110   # ADS: margem simétrica, sem a trava de 887 dos botões do Reels -> blocos centrados em 540

def caixa_rosto(R, t):
    """caixa do rosto na tela (x0, y0, x1, y1), da testa a abaixo do queixo, com a câmera virtual"""
    i = min(R.cam.N - 1, max(0, int(round(t * B.FPS))))
    fx, fy, fw = R.cam.f[i]
    cx, cy, z = R.cam.janela(t)
    W_, H_ = B.SW / z, B.SH / z
    s = B.OW / W_
    ox, oy, hw = (fx - (cx - W_ / 2)) * s, (fy - (cy - H_ / 2)) * s, fw * s
    return ox - 0.62 * hw, oy - 0.80 * hw, ox + 0.62 * hw, oy + 0.80 * hw

def _caixa_linhas(linhas):
    x0 = min(l.x0 for l in linhas); x1 = max(l.x0 + l.larg for l in linhas)
    ys = []
    for l in linhas:
        full = " ".join(p for p, _, _ in l.itens)
        _, _, _, t, b = I.layout(full, l.estilo, int(round(l.tam)))
        ys += [l.y + t, l.y + b]
    return x0, min(ys), x1, max(ys)

def _cruza(a, b, m=MARGEM):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])

class Texto:
    """lock-up registrado no roteiro; a posição final é resolvida em finalizar() (proteção do rosto)"""
    def __init__(self, linhas, x, y0, t_fim, kw):
        self.spec, self.x, self.y0, self.t_fim, self.kw, self.esc = linhas, x, y0, t_fim, kw, 1.0

    def construir(self):
        if self.kw.get("lego"):                         # bloco encaixado: escala = largura do bloco
            kw = {k: v for k, v in self.kw.items() if k not in ("lego", "W")}
            return E.bloco(self.spec, self.x, self.y0, self.t_fim, W=self.kw.get("W", 640) * self.esc, **kw)
        sp = [tuple([ln[0], ln[1], ln[2] * self.esc] + list(ln[3:])) for ln in self.spec]
        return E.lockup(sp, self.x, self.y0, self.t_fim, **self.kw)

def _rosto_no_intervalo(R, t0, t1):
    caixas = [caixa_rosto(R, t) for t in np.arange(t0, t1, 2 / B.FPS) if not any(c.ativo(t) for c in R.cenas)]
    if not caixas: return None
    return (min(c[0] for c in caixas), min(c[1] for c in caixas), max(c[2] for c in caixas), max(c[3] for c in caixas))

def texto(R, linhas, x, y0, t_fim, **kw):
    if not hasattr(R, "textos"): R.textos = []
    R.textos.append(Texto(linhas, x, y0, t_fim, kw))

def finalizar(R):
    """resolve a posição de todo texto/ícone sobre a pessoa: nada encosta no rosto (testa ao queixo)"""
    caixas_txt = []                                    # (t0, t1, [caixa por linha]) de cada lock-up já resolvido
    for tx in getattr(R, "textos", []):
        ic = getattr(tx, "icone", None)
        GAP_IC, IW = 26, 150
        if ic is not None and tx.kw.get("lego") and not getattr(tx, "_ic_ok", False):
            # emblema colado à direita da chave: o bloco abre espaço e (texto + emblema) fica centrado em 540
            tx.kw["W"] = tx.kw.get("W", 780) - IW - GAP_IC
            tx.x = 540 - (IW + GAP_IC) / 2
            tx._ic_ok = True
        res_dir = (IW + GAP_IC) if ic is not None and tx.kw.get("lego") else 0
        linhas = tx.construir()
        t0 = min(l.t0 for l in linhas)
        rc = _rosto_no_intervalo(R, t0, tx.t_fim)
        for _ in range(30):
            bx = _caixa_linhas(linhas)
            if rc is not None and _cruza(bx, rc):      # 1) rosto: desce até abaixo do queixo
                tx.y0 += rc[3] + MARGEM - bx[1] + 1
            elif bx[3] > SZ_BASE:                      # 2) base da safe zone: encolhe
                tx.esc *= 0.93
            else:                                      # 3) laterais: abaixo de y 1110 os botões do Reels limitam a 887
                xmax = SZ_DIR_BAIXO if bx[3] > SZ_Y_BOTOES else SZ_DIR
                if bx[0] >= SZ_ESQ and bx[2] <= xmax - res_dir: break
                if tx.kw.get("lego"):                  # bloco centrado: encolhe em volta do eixo, nunca desloca
                    meia = min(tx.x - SZ_ESQ, xmax - res_dir - tx.x)
                    tx.esc *= meia / max(tx.x - bx[0], bx[2] - tx.x) * 0.99
                elif bx[2] - bx[0] > xmax - SZ_ESQ: tx.esc *= (xmax - SZ_ESQ) / (bx[2] - bx[0]) * 0.99
                else: tx.x += (SZ_ESQ + xmax) / 2 - (bx[0] + bx[2]) / 2
            linhas = tx.construir()
        bx = _caixa_linhas(linhas)
        if rc is not None and _cruza(bx, rc):
            print(f"AVISO rosto: texto em {t0:.2f}s ainda encosta no rosto")
        if bx[0] < SZ_ESQ - 1 or bx[2] > (SZ_DIR_BAIXO if bx[3] > SZ_Y_BOTOES else SZ_DIR) + 1 or bx[3] > SZ_BASE + 1:
            print(f"AVISO safe zone: texto em {t0:.2f}s fora {tuple(int(v) for v in bx)}")
        if ic is not None and tx.kw.get("lego"):       # posiciona o emblema na altura da chave, colado no bloco
            chave = max(linhas, key=lambda l: l.tam)
            ic.larg = int(min(IW, max(110, 1.25 * chave.tam)))
            ic.cx = bx[2] + GAP_IC + ic.larg / 2
            ic.cy = chave.y - 0.37 * chave.tam
            ic._preso = True
        caixas_txt.append((t0, tx.t_fim, [_caixa_linhas([l]) for l in linhas]))
        R.elementos += linhas
    # ícones: nem no rosto nem em cima de linha de texto. Candidatos, em ordem: onde está; acima do bloco;
    # ao lado do rosto; encaixado ao lado de uma linha curta. Se nada couber, encolhe (0.8, 0.65) e tenta de novo
    for el in list(R.elementos):
        if not isinstance(el, E.Pop) or getattr(el, "_preso", False): continue
        rc = _rosto_no_intervalo(R, el.t0, el.t1)
        txs = [c for a, b, cs in caixas_txt if a < el.t1 and b > el.t0 for c in cs]
        larg0, ok, fator_ok = el.larg, None, 1.0

        def livre(cx, cy, h):
            cx_ = (cx - h, cy - h, cx + h, cy + h)
            xmax = SZ_DIR_BAIXO if cy + h > SZ_Y_BOTOES else SZ_DIR
            return (rc is None or not _cruza(cx_, rc)) and not any(_cruza(cx_, c, 12) for c in txs)                 and SZ_ESQ + h <= cx <= xmax - h and SZ_TOPO + h <= cy <= SZ_BASE - h

        def perto_do_texto(h):
            cands = []
            for c in sorted(txs, key=lambda c: c[1]):          # colado na ponta de uma linha (topo, meio, base)
                for cy in (c[1] + h, (c[1] + c[3]) / 2, c[3] - h):
                    cands += [(c[2] + 18 + h, cy), (c[0] - 18 - h, cy)]
            topo = min(c[1] for c in txs); x0b = min(c[0] for c in txs); x1b = max(c[2] for c in txs)
            cands += [(x1b - h, topo - 12 - h), (x0b + h, topo - 12 - h), ((x0b + x1b) / 2, topo - 12 - h)]
            cands += [((x0b + x1b) / 2, max(c[3] for c in txs) + 12 + h)]
            return cands

        def longe(h):
            cands = [(el.cx, el.cy)]
            if rc is not None:
                for cy in (el.cy, (rc[1] + rc[3]) / 2, rc[3] - h):
                    cands += [(rc[2] + MARGEM + h, cy), (rc[0] - MARGEM - h, cy)]
            return cands
        # 1º: colado no texto em qualquer tamanho (emblema perto do texto); 2º: o resto
        for gerar in ([perto_do_texto] if txs else []) + [longe]:
            for fator in (1.0, 0.85, 0.7, 0.55):
                h = larg0 * fator / 2
                ok = next(((x, y) for x, y in gerar(h) if livre(x, y, h)), None)
                if ok: fator_ok = fator; break
            if ok: break
        if ok is None:
            print(f"AVISO ícone em {el.t0:.2f}s: sem lugar livre, mantido")
        else:
            el.cx, el.cy = ok; el.larg = int(larg0 * fator_ok)
    return R

def _blender():
    import os, shutil
    if os.environ.get("BLENDER"): return os.environ["BLENDER"]
    for c in (shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender", r"C:\Blender\5.2\blender.exe"):
        if c and os.path.exists(c): return c
    return "blender"

BLENDER = _blender()

def blender3d(n, script, params, nome):
    """renderiza uma cena animada do Blender (motion/blender/<script>) com cache por hash dos parâmetros;
    devolve a pasta com 0000.png, 0001.png, ..."""
    import os, json, hashlib, subprocess
    if os.environ.get("SECO"): return os.path.join(B.pasta(n), "_seco")          # validação a seco: não renderiza
    src = b"".join(open(os.path.join(B.MOTION, "blender", f), "rb").read() for f in (script, "lib3d.py"))
    h = hashlib.md5(json.dumps(params, sort_keys=True).encode() + src).hexdigest()[:8]   # muda o script -> re-renderiza
    out = os.path.join(B.pasta(n), f"b3d_{nome}_{h}")
    nq = int(params["quadros"])
    if not params.get("so_quadros") and os.path.exists(os.path.join(out, f"{nq - 1:04d}.png")):
        return out
    os.makedirs(out, exist_ok=True)
    pj = os.path.join(out, "params.json")
    with open(pj, "w", encoding="utf-8") as f: json.dump(dict(params, saida=out), f, ensure_ascii=False)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(B.MOTION, "blender", script), "--", pj],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or "Traceback" in r.stdout + r.stderr:
        raise RuntimeError(f"Blender {script} falhou:\n{(r.stdout + r.stderr)[-3000:]}")
    return out

def icone3d(n, nome, t0, t1, **kw):
    """ícone 3D animado no Blender para o intervalo [t0, t1) -> PopSeq (posição resolvida em finalizar)"""
    nq = int(round((t1 - t0) * B.FPS)) + 1
    pasta = blender3d(n, "icone3d.py", dict({"quadros": nq, "icone": nome}, **kw), f"ic_{nome}")
    return pasta

def roto_combo(n, a, b, v=3, k4=False):
    """garante o roto e devolve a pasta. v3 (padrão): RVM 1440 + SAM 2.1 + cor dos fios (pymatting);
    v2 = versão de 1080 (cabelo 'recortado'). Roda no demucs-venv."""
    import os, subprocess
    out = os.path.join(B.pasta(n), (f"roto{v}k_{a}_{b}" if k4 else f"roto{v}_{a}_{b}"))
    if os.environ.get("SECO"): return out
    if not os.path.exists(os.path.join(out, f"a_{b - 1:05d}.png")):
        env = dict(os.environ, **({"ROTO_4K": "1"} if k4 else {}))
        r = subprocess.run([os.environ.get("AZUL_ROTO_PY", "python3"), os.path.join(B.MOTION, "eng", f"roto{v}.py"),
                            str(n), str(a), str(b)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        if r.returncode != 0:
            raise RuntimeError(f"roto{v} falhou:\n{(r.stdout + r.stderr)[-3000:]}")
    return out
