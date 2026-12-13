# Biblioteca de letreiros no padrao validado (v8). O roteiro.py de cada video so chama estas funcoes.
#
#   import letreiros as L
#   PLANO = [...]                 # camera (ver SKILL.md)
#   L.iniciar(PLANO)
#   L.leg([(t, 'texto'), ...], fim)            legenda corrida (troca seca, no peito)
#   L.forte(t0, t1, 'palavra')                 palavra forte que sobe com desfoque
#   L.bloco(t_ref, L.ZE_X, y, [linhas], fim)   bloco lateral (lock-up light/bold/serifa)
#   L.heroi(...)                               serifa dourada ao lado do rosto, ponta entrando na cabeca
#   L.capa(...)                                serifa grande atras da cabeca na altura da testa (plano fechado)
#   L.digita(t0, t1, '5 a 10')                 numero digitado caractere por caractere
#   L.nome(t0, t1, 'Nome', 'Cargo', 'Empresa') lower third (unica excecao da zona segura)
#   ELEMENTOS, SONS = L.finalizar(janelas)     janelas = tempos das telas cheias (os letreiros ali saem)
import json
import numpy as np
import config
from motor import (Letreiro, Digita, Guia, BRANCO, ACENTO, CORTES, medir, layout, FPS, BASE_W, SH, OW, OH, Camera, N_QUADROS)

DUR = N_QUADROS / FPS

E = []
SONS = []                                 # (instante, 'TXT:papel', 0) -> mix.py escolhe o som e o volume
ZE_X, ZD_X, ZW = 70, 640, 380             # zonas laterais (esquerda / direita) e largura util
LEG_Y, FORTE_Y, DIG_Y = 1265, 1235, 1225  # zona segura: nada abaixo de ~1340 (interface do Reels/TikTok)
LEG_Y_FECHADO, FORTE_Y_FECHADO = 1335, 1300
# SAFE ZONE do Reels (nao e 100% regra, mas respeitar), em 1080x1920:
#   topo 250, esquerda 70; ate y 1110 a direita vai ate 1025; de 1110 a 1500 a direita para em 887
#   (coluna de curtir/comentar/enviar). Texto centralizado abaixo de 1110 centra em x 478, nao em 540.
SZ_TOPO, SZ_ESQ, SZ_DIR_ALTO, SZ_MEIO_Y, SZ_DIR_BAIXO, SZ_BASE = 250, 70, 1025, 1110, 887, 1500

def cx_seguro(y):
    """centro horizontal da safe zone na altura y (linha de base)"""
    return (SZ_ESQ + (SZ_DIR_ALTO if y < SZ_MEIO_Y else SZ_DIR_BAIXO)) // 2

def w_seguro(y, folga=40):
    return (SZ_DIR_ALTO if y < SZ_MEIO_Y else SZ_DIR_BAIXO) - SZ_ESQ - folga

_PLANO = None
_CAM = None
_FECHADO = None

def iniciar(plano):
    global _PLANO, _CAM, _FECHADO
    _PLANO = plano
    _CAM = Camera(config.caminho('faces.json'), plano)
    d = json.load(open(config.caminho('faces.json')))
    _CAM.fb = {f['i']: (f['w'], f['h']) for f in d['faces'] if f['cx'] is not None}
    # plano fechado = rosto grande (largura do rosto > 38% da altura do quadro)
    _FECHADO = {}
    for k in range(len(CORTES) - 1):
        a, b = int(round(CORTES[k] * FPS)), int(round(CORTES[k + 1] * FPS))
        ws = [w for i, (w, h) in _CAM.fb.items() if a <= i < b]
        _FECHADO[k] = bool(ws) and float(np.median(ws)) / SH > 0.38

def plano_k(t):
    return max(i for i in range(len(CORTES) - 1) if CORTES[i] <= t + 1e-9)

def aberto(t):
    return not _FECHADO.get(plano_k(t), False)

def som(t, tipo):
    """marca a entrada de um letreiro (tipo: forte, leve, legenda, heroi)"""
    SONS.append((t, 'TXT:' + tipo, 0))

def leg(seq, fim):
    """legenda corrida: troca seca, presa na tela, no peito (zona segura)"""
    for i, (t, txt) in enumerate(seq):
        t1 = seq[i + 1][0] if i + 1 < len(seq) else fim
        y = LEG_Y if aberto(t) else LEG_Y_FECHADO
        E.append(Letreiro(t, t1, txt, 'bold', 60, cx_seguro(y), y, 'centro', anim='corte', saida='corte', ancora='tela',
                      maxw=w_seguro(y)))
        som(t, 'legenda')

def forte(t0, t1, txt, estilo='bold', tam=150, cor=BRANCO, ancora='mundo', y=None, x=None):
    """x: centro (padrao = centro da safe zone na altura y; passe x=478 para empilhar com outra linha mais baixa)"""
    y = y or (FORTE_Y if aberto(t0) else FORTE_Y_FECHADO)
    E.append(Letreiro(t0, t1, txt, estilo, tam, x or cx_seguro(y), y, 'centro', cor=cor, anim='sobe', saida='blur',
                  ancora=ancora, maxw=w_seguro(y, 20)))
    som(t0, 'forte')

def entrelinha(ant_est, ant_tam, est, tam, ant_txt='', txt='', respiro=0.16):
    """entrelinha OPTICA: base real (tinta) da linha de cima + respiro + topo real (tinta) da linha de baixo"""
    _, _, _, _, b_ant = layout(ant_txt, ant_est, ant_tam)
    _, _, _, t_nov, _ = layout(txt, est, tam)
    return int(max(0, b_ant) + respiro * min(ant_tam, tam) - t_nov)

# ---------------------------------------------------------------- encaixe (lock-up) — receita v2 do video de exemplo
# Blocos de 2+ linhas viram uma CAIXA: cada linha ganha o corpo que a faz ocupar a mesma largura (como pecas de
# um quebra-cabeca), com entrelinha optica apertada (respiro 0,10 do corpo; 0,07 encosta por causa da sombra). Palavra curta (kicker, ate 4 letras) nao estoura: o corpo
# fica entre 0,5x e 2x do pedido. Na caixa, alterne pesos: termo-chave (seguro de vida, Beneficio em Vida, morte,
# cancer...) SEMPRE em bold ou serifa, nunca light; o light fica para ligacoes ("que", "e nao", "como um").
RESPIRO_CAIXA = 0.10

def _encaixar(linhas, W):
    out = []
    for ln in linhas:
        t, txt, est, tam = ln[:4]; cor = ln[4] if len(ln) > 4 else BRANCO
        w, _ = medir(txt, est, tam)
        if est == 'serif': w *= 1.0
        k = W / max(w, 1)
        curto = len(txt.replace(' ', '')) <= 4
        k = min(k, 1.35 if curto else 2.0); k = max(k, 0.5)
        out.append((t, txt, est, tam * k, cor))
    return out

def bloco(t_ref, x, y0, linhas, fim, guias=False, caixa=True, largura=None, respiro=None):
    """bloco lateral alinhado a esquerda; linhas = (t, txt, estilo, tam[, cor]).
    Use ZE_X (bloco a esquerda, rosto a direita: camera o=0.70) ou ZD_X (bloco a direita: o=0.30).
    caixa=True (padrao): lock-up, todas as linhas na mesma largura (largura=ZW) e entrelinha apertada.
    Quebre o texto em linhas CURTAS (1-2 palavras) para o corpo ficar grande."""
    W = largura or ZW
    if caixa and len(linhas) > 1: linhas = _encaixar(linhas, W)
    resp = respiro if respiro is not None else (RESPIRO_CAIXA if caixa else 0.16)
    y = y0; ant = None
    for i, ln in enumerate(linhas):
        t, txt, est, tam = ln[:4]; cor = ln[4] if len(ln) > 4 else BRANCO
        if i: y += entrelinha(ant[0], ant[1], est, tam, ant[2], txt, resp)
        ant = (est, tam, txt)
        grande = est in ('bold', 'serif') and tam >= 90
        xo = x - (0.04 * tam if est == 'serif' else 0)            # compensacao optica do italico
        E.append(Letreiro(t, fim, txt, est, tam, xo, y, 'esq', cor=cor, anim='sobe' if grande else 'foco', saida='blur',
                      t_ref=t_ref, maxw=W + 4, dy=40))
        som(t, 'forte' if grande else 'leve')
    if guias:
        E.append(Guia(t_ref - 1.1, fim, 0, y0 - 110, x + W + 20, y0 - 110, t_ref=t_ref))
        E.append(Guia(t_ref - 1.05, fim, 0, y + 60, x + W - 40, y + 60, t_ref=t_ref))
        E.append(Guia(t_ref - 0.85, fim, x - 26, y0 - 160, x - 26, y + 130, t_ref=t_ref, dur=0.10))

def pilha(linhas, fim, y_base=None, x=None, largura=None, ancora='tela', caixa=True, respiro=None, t_ref=None):
    """linhas CENTRALIZADAS empilhadas e encaixadas (ex.: 'entao o' / 'Beneficio em Vida').
    y_base = linha de base da ULTIMA linha (padrao 1330, dentro da safe zone); x = centro (padrao 478).
    linhas = (t, txt, estilo, tam[, cor]); a largura da caixa e a da linha mais larga (limitada a safe zone)."""
    y_base = y_base or 1330
    x = x or XB
    lim = (SZ_DIR_BAIXO - SZ_ESQ - 30) if y_base > SZ_MEIO_Y else (SZ_DIR_ALTO - SZ_ESQ - 30)
    if largura is None:
        largura = min(lim, max(medir(ln[1], ln[2], ln[3])[0] for ln in linhas))
    if caixa and len(linhas) > 1: linhas = _encaixar(linhas, largura)
    resp = respiro if respiro is not None else (RESPIRO_CAIXA if caixa else 0.16)
    ys = [0]
    for i in range(1, len(linhas)):
        a, b = linhas[i - 1], linhas[i]
        ys.append(ys[-1] + entrelinha(a[2], a[3], b[2], b[3], a[1], b[1], resp))
    ys = [y_base - ys[-1] + v for v in ys]
    for (t, txt, est, tam, *c), y in zip(linhas, ys):
        cor = c[0] if c else BRANCO
        grande = est in ('bold', 'serif') and tam >= 90
        xo = x - (0.02 * tam if est == 'serif' else 0)
        E.append(Letreiro(t, fim, txt, est, tam, xo, y, 'centro', cor=cor, anim='sobe' if grande else 'foco',
                      saida='blur', ancora=ancora, t_ref=t_ref, maxw=largura + 4, dy=40))
        som(t, 'forte' if grande else 'leve')

XB = 478                                   # centro da safe zone abaixo de y 1110

def rosto(t):
    """(x_centro, y_centro, largura, altura) do rosto na saida 1080x1920 no instante t, com a camera planejada"""
    t = min(max(t, 0.0), DUR - 1 / FPS)
    cx, cy, z = _CAM.params(t); W = BASE_W / z; H = SH / z
    n = int(round(t * FPS)); n -= n % 2
    perto = sorted(_CAM.fb, key=lambda k: abs(k - n))[0]          # amostra de rosto mais proxima
    w, h = _CAM.fb[perto]
    s = OW / W
    return ((_CAM.fcx[n] - (cx - W / 2)) * s, (_CAM.fcy[n] - (cy - H / 2)) * s, w * s, h * s)

def heroi(t_ref, t_peq, peq, t_grande, grande, fim, entra=170, tam=250, y_base=None, estilo_peq='light'):
    """palavra emocional em serifa ao lado do rosto (plano ABERTO, camera o=0.82..0.87), com o fim da palavra
    entrando na cabeca (atras, com contorno fino por cima). Linha pequena colada em cima, alinhada a esquerda."""
    if t_grande >= DUR: return
    fx, fy, fw, fh = rosto(t_ref)
    x_fim = int(fx - 0.5 * fw + entra)
    yb = y_base or int(fy + 0.15 * fh)
    el = Letreiro(t_grande, fim, grande, 'serif', tam, x_fim, yb, 'dir', cor=ACENTO, anim='sobe', saida='blur',
              t_ref=t_ref, atras=True, maxw=x_fim - SZ_ESQ, dy=60)
    E.append(el)
    if peq:
        x_peq = el.x_esq + 0.05 * el.tam
        E.append(Letreiro(t_peq, fim, peq, estilo_peq, int(el.tam * (0.27 if estilo_peq == 'bold' else 0.30)), x_peq,
                      yb - int(el.tam * 0.66), 'esq',
                      anim='foco', saida='blur', t_ref=t_ref, maxw=SZ_DIR_ALTO - x_peq - 10))
        som(t_peq, 'leve')
    som(t_grande, 'heroi')

def capa(t_ref, t_peq, peq, t_grande, grande, fim, tam=300, sobe_y=0.0, lado='esq', estilo_peq='light'):
    """palavra em serifa grande ATRAS da cabeca, na altura da testa (plano FECHADO), tipo capa de revista.
    Regra: nunca centralizada na cabeca; fica num canto (alterne lado='esq'/'dir') e termina logo depois
    do centro da cabeca. Nunca cruza os olhos."""
    if t_grande >= DUR: return
    fx, fy, fw, fh = rosto(t_ref)
    yb = int(fy - 0.52 * fh - sobe_y * fh)
    yb = max(yb, SZ_TOPO + 60 + int(tam * 0.68))             # linha pequena + serifa abaixo do topo da safe zone
    if lado == 'esq':
        el = Letreiro(t_grande, fim, grande, 'serif', tam, SZ_ESQ, yb, 'esq', cor=ACENTO, anim='sobe', saida='blur',
                  t_ref=t_ref, atras=True, maxw=int(fx + 0.05 * fw) - SZ_ESQ, dy=60)
        xp, al = el.x_esq + 0.05 * el.tam, 'esq'
    else:
        el = Letreiro(t_grande, fim, grande, 'serif', tam, SZ_DIR_ALTO, yb, 'dir', cor=ACENTO, anim='sobe', saida='blur',
                  t_ref=t_ref, atras=True, maxw=SZ_DIR_ALTO - int(fx - 0.05 * fw), dy=60)
        xp, al = SZ_DIR_ALTO, 'dir'
    E.append(el)
    if peq:
        E.append(Letreiro(t_peq, fim, peq, estilo_peq, int(el.tam * 0.27), xp, yb - int(el.tam * 0.68), al,
                      anim='foco', saida='blur', t_ref=t_ref, maxw=(SZ_DIR_ALTO - xp - 10) if al == 'esq' else (xp - SZ_ESQ)))
        som(t_peq, 'leve')
    som(t_grande, 'heroi')

def digita(t0, t1, txt, tam=190, y=None, x=None, cor=BRANCO, t_ref=None, passo=0.1):
    """numero digitado caractere por caractere. Para o som de teclado, liste em TECLADO no roteiro."""
    y = y or (DIG_Y if aberto(t0) else 1300)
    x = x or cx_seguro(y)
    E.append(Digita(t0, t1, txt, 'bold', tam, x, y, cor=cor, t_ref=t_ref, passo=passo))
    return [(t0 + i * passo) for i, ch in enumerate(txt) if ch != ' ']

def peq(t0, t1, txt, y, tam=72, x=None):
    E.append(Letreiro(t0, t1, txt, 'light', tam, x or cx_seguro(y), y, 'centro', anim='foco', saida='blur', maxw=w_seguro(y)))
    som(t0, 'leve')

def nome(t0, t1, nome_txt, cargo=None, empresa=None, t_cargo=None, t_empresa=None):
    """lower third abaixo da boca, faixa y 1300-1490 (dentro da base 1500 da safe zone do Reels)"""
    E.append(Guia(t0 + 0.02, t1, 0, 1300, 720, 1300, ancora='tela', atras=False))
    E.append(Letreiro(t0, t1, nome_txt, 'bold', 86, 80, 1380, 'esq', anim='sobe', saida='blur', ancora='tela',
                  maxw=SZ_DIR_BAIXO - 80, dy=40)); som(t0, 'forte')
    if cargo:
        tc = t_cargo or t0 + 0.6
        E.append(Letreiro(tc, t1, cargo, 'light', 56, 82, 1438, 'esq', anim='foco', saida='blur', ancora='tela',
                      maxw=SZ_DIR_BAIXO - 82))
        som(tc, 'leve')
    if empresa:
        te = t_empresa or t0 + 1.2
        E.append(Letreiro(te, t1, empresa, 'medium', 56, 82, 1490, 'esq', cor=ACENTO, anim='foco', saida='blur',
                      ancora='tela', maxw=SZ_DIR_BAIXO - 82)); som(te, 'leve')

def finalizar(janelas=()):
    """tira dos letreiros da pessoa tudo que cai dentro das telas cheias (janelas = [(t0, t1), ...])"""
    def fora(el):
        for a, b in janelas:
            if el.t0 < b and el.t1 > a:
                if el.t0 < a: el.t1 = a
                else: return False
        return el.t1 - el.t0 > 0.05 and el.t0 < DUR
    elementos = [el for el in E if fora(el)]
    conferir_safe_zone(elementos)
    sons = [s for s in SONS if not any(a <= s[0] < b for a, b in janelas)]
    return elementos, sons

def conferir_safe_zone(elementos):
    """avisa (nao bloqueia) texto fora da safe zone do Reels. Posicao na tela no instante de referencia."""
    from motor import Letreiro as _E
    for el in elementos:
        if not isinstance(el, _E): continue
        w, _ = medir(el.txt, el.estilo, el.tam)
        _, _, _, top, bot = layout(el.txt, el.estilo, el.tam)
        x0, x1, y0, y1 = el.x_esq, el.x_esq + w, el.y + top, el.y + bot
        dir_ = SZ_DIR_ALTO if y1 < SZ_MEIO_Y else SZ_DIR_BAIXO
        prob = []
        if x0 < SZ_ESQ - 8: prob.append(f'esq {x0:.0f}')
        if x1 > dir_ + 8: prob.append(f'dir {x1:.0f}>{dir_}')
        if y0 < SZ_TOPO - 8: prob.append(f'topo {y0:.0f}')
        if y1 > SZ_BASE + 8: prob.append(f'base {y1:.0f}')
        if prob:
            print(f'  [safe zone] {el.t0:6.2f}s "{el.txt}": ' + ', '.join(prob))
