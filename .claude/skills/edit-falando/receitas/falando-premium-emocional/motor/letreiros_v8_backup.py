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
        E.append(Letreiro(t, t1, txt, 'bold', 60, 540, y, 'centro', anim='corte', saida='corte', ancora='tela', maxw=900))
        som(t, 'legenda')

def forte(t0, t1, txt, estilo='bold', tam=150, cor=BRANCO, ancora='mundo', y=None):
    y = y or (FORTE_Y if aberto(t0) else FORTE_Y_FECHADO)
    E.append(Letreiro(t0, t1, txt, estilo, tam, 540, y, 'centro', cor=cor, anim='sobe', saida='blur',
                  ancora=ancora, maxw=960))
    som(t0, 'forte')

def entrelinha(ant_est, ant_tam, est, tam, ant_txt='', txt=''):
    """entrelinha OPTICA: base real da linha de cima + respiro + topo real da linha de baixo"""
    _, _, _, _, b_ant = layout(ant_txt, ant_est, ant_tam)
    _, _, _, t_nov, _ = layout(txt, est, tam)
    respiro = 0.16 * min(ant_tam, tam)
    return int(max(0, b_ant) + respiro - t_nov)

def bloco(t_ref, x, y0, linhas, fim, guias=False):
    """bloco lateral alinhado a esquerda; linhas = (t, txt, estilo, tam[, cor]).
    Use ZE_X (bloco a esquerda, rosto a direita: camera o=0.70) ou ZD_X (bloco a direita: o=0.30)."""
    y = y0; ant = None
    for i, ln in enumerate(linhas):
        t, txt, est, tam = ln[:4]; cor = ln[4] if len(ln) > 4 else BRANCO
        if i: y += entrelinha(ant[0], ant[1], est, tam, ant[2], txt)
        ant = (est, tam, txt)
        grande = est in ('bold', 'serif') and tam >= 90
        xo = x - (0.04 * tam if est == 'serif' else 0)            # compensacao optica do italico
        E.append(Letreiro(t, fim, txt, est, tam, xo, y, 'esq', cor=cor, anim='sobe' if grande else 'foco', saida='blur',
                      t_ref=t_ref, maxw=ZW, dy=40))
        som(t, 'forte' if grande else 'leve')
    if guias:
        E.append(Guia(t_ref - 1.1, fim, 0, y0 - 110, x + ZW + 20, y0 - 110, t_ref=t_ref))
        E.append(Guia(t_ref - 1.05, fim, 0, y + 60, x + ZW - 40, y + 60, t_ref=t_ref))
        E.append(Guia(t_ref - 0.85, fim, x - 26, y0 - 160, x - 26, y + 130, t_ref=t_ref, dur=0.10))

def rosto(t):
    """(x_centro, y_centro, largura, altura) do rosto na saida 1080x1920 no instante t, com a camera planejada"""
    t = min(max(t, 0.0), DUR - 1 / FPS)
    cx, cy, z = _CAM.params(t); W = BASE_W / z; H = SH / z
    n = int(round(t * FPS)); n -= n % 2
    perto = sorted(_CAM.fb, key=lambda k: abs(k - n))[0]          # amostra de rosto mais proxima
    w, h = _CAM.fb[perto]
    s = OW / W
    return ((_CAM.fcx[n] - (cx - W / 2)) * s, (_CAM.fcy[n] - (cy - H / 2)) * s, w * s, h * s)

def heroi(t_ref, t_peq, peq, t_grande, grande, fim, entra=170, tam=250, y_base=None):
    """palavra emocional em serifa ao lado do rosto (plano ABERTO, camera o=0.82..0.87), com o fim da palavra
    entrando na cabeca (atras, com contorno fino por cima). Linha pequena colada em cima, alinhada a esquerda."""
    if t_grande >= DUR: return
    fx, fy, fw, fh = rosto(t_ref)
    x_fim = int(fx - 0.5 * fw + entra)
    yb = y_base or int(fy + 0.15 * fh)
    el = Letreiro(t_grande, fim, grande, 'serif', tam, x_fim, yb, 'dir', cor=ACENTO, anim='sobe', saida='blur',
              t_ref=t_ref, atras=True, maxw=x_fim - 40, dy=60)
    E.append(el)
    if peq:
        x_peq = el.x_esq + 0.05 * el.tam
        E.append(Letreiro(t_peq, fim, peq, 'light', int(el.tam * 0.30), x_peq, yb - int(el.tam * 0.66), 'esq',
                      anim='foco', saida='blur', t_ref=t_ref))
        som(t_peq, 'leve')
    som(t_grande, 'heroi')

def capa(t_ref, t_peq, peq, t_grande, grande, fim, tam=300, sobe_y=0.0, lado='esq'):
    """palavra em serifa grande ATRAS da cabeca, na altura da testa (plano FECHADO), tipo capa de revista.
    Regra: nunca centralizada na cabeca; fica num canto (alterne lado='esq'/'dir') e termina logo depois
    do centro da cabeca. Nunca cruza os olhos."""
    if t_grande >= DUR: return
    fx, fy, fw, fh = rosto(t_ref)
    yb = int(fy - 0.52 * fh - sobe_y * fh)
    yb = max(yb, 330 + int(tam * 0.62))                     # nao encosta no topo (interface)
    if lado == 'esq':
        el = Letreiro(t_grande, fim, grande, 'serif', tam, 46, yb, 'esq', cor=ACENTO, anim='sobe', saida='blur',
                  t_ref=t_ref, atras=True, maxw=int(fx + 0.05 * fw) - 46, dy=60)
        xp, al = el.x_esq + 0.05 * el.tam, 'esq'
    else:
        el = Letreiro(t_grande, fim, grande, 'serif', tam, 1034, yb, 'dir', cor=ACENTO, anim='sobe', saida='blur',
                  t_ref=t_ref, atras=True, maxw=1034 - int(fx - 0.05 * fw), dy=60)
        xp, al = 1034, 'dir'
    E.append(el)
    if peq:
        E.append(Letreiro(t_peq, fim, peq, 'light', int(el.tam * 0.27), xp, yb - int(el.tam * 0.68), al,
                      anim='foco', saida='blur', t_ref=t_ref))
        som(t_peq, 'leve')
    som(t_grande, 'heroi')

def digita(t0, t1, txt, tam=190, y=None, x=540, cor=BRANCO, t_ref=None, passo=0.1):
    """numero digitado caractere por caractere. Para o som de teclado, liste em TECLADO no roteiro."""
    y = y or (DIG_Y if aberto(t0) else 1300)
    E.append(Digita(t0, t1, txt, 'bold', tam, x, y, cor=cor, t_ref=t_ref, passo=passo))
    return [(t0 + i * passo) for i, ch in enumerate(txt) if ch != ' ']

def peq(t0, t1, txt, y, tam=72):
    E.append(Letreiro(t0, t1, txt, 'light', tam, 540, y, 'centro', anim='foco', saida='blur'))
    som(t0, 'leve')

def nome(t0, t1, nome_txt, cargo=None, empresa=None, t_cargo=None, t_empresa=None):
    """lower third: abaixo da boca (faixa y 1370-1565), excecao da zona segura validada"""
    E.append(Guia(t0 + 0.02, t1, 0, 1370, 720, 1370, ancora='tela', atras=False))
    E.append(Letreiro(t0, t1, nome_txt, 'bold', 86, 80, 1450, 'esq', anim='sobe', saida='blur', ancora='tela',
                  maxw=900, dy=40)); som(t0, 'forte')
    if cargo:
        tc = t_cargo or t0 + 0.6
        E.append(Letreiro(tc, t1, cargo, 'light', 56, 82, 1508, 'esq', anim='foco', saida='blur', ancora='tela'))
        som(tc, 'leve')
    if empresa:
        te = t_empresa or t0 + 1.2
        E.append(Letreiro(te, t1, empresa, 'medium', 56, 82, 1562, 'esq', cor=ACENTO, anim='foco', saida='blur',
                      ancora='tela')); som(te, 'leve')

def finalizar(janelas=()):
    """tira dos letreiros da pessoa tudo que cai dentro das telas cheias (janelas = [(t0, t1), ...])"""
    def fora(el):
        for a, b in janelas:
            if el.t0 < b and el.t1 > a:
                if el.t0 < a: el.t1 = a
                else: return False
        return el.t1 - el.t0 > 0.05 and el.t0 < DUR
    elementos = [el for el in E if fora(el)]
    sons = [s for s in SONS if not any(a <= s[0] < b for a, b in janelas)]
    return elementos, sons
