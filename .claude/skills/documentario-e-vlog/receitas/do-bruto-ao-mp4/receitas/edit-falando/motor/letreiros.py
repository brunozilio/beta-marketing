# Biblioteca de letreiros no padrao validado. O roteiro.py de cada video so chama estas funcoes.
#
#   import letreiros as L
#   PLANO = [...]                 # camera (ver SKILL.md)
#   PLANO = L.plano_base(o=0.70)              # um plano por corte, deriva lenta; zoom alterna nos jump cuts
#   PLANO = L.pan(PLANO, 3.70, o=0.84)        # pan (horizontal) ou empurrao com z= (vertical) dentro de um plano
#   L.iniciar(PLANO)
#   L.leg([(t, 'texto'), ...], fim)            legenda corrida (troca seca, no peito)
#   L.leg_auto(t0, t1)                         a mesma legenda, montada sozinha a partir de palavras.txt
#   L.forte(t0, t1, 'palavra')                 palavra forte que sobe com desfoque
#   L.bloco(t_ref, L.ZE_X, y, [linhas], fim)   bloco lateral (lock-up light/bold/serifa); x=None escolhe sozinho
#   L.heroi(...)                               serifa dourada ao lado do rosto, ponta entrando na cabeca
#   L.capa(...)                                serifa grande atras da cabeca na altura da testa (plano fechado)
#   L.digita(t0, t1, '5 a 10')                 numero digitado caractere por caractere
#   L.nome(t0, t1, 'Nome', 'Cargo', 'Empresa') lower third (unica excecao da zona segura)
#   ELEMENTOS, SONS = L.finalizar(janelas)     janelas = tempos das telas cheias (os letreiros ali saem;
#                                              com (t0, t1, True) a legenda corrida continua por cima: B-roll)
import os, json
import numpy as np
import config
from motor import (Letreiro, Digita, Guia, BRANCO, ACENTO, CORTES, medir, layout, FPS, BASE_W, BASE_H, SH, OW, OH, Camera,
                   N_QUADROS, VERTICAL, EASE)

DUR = N_QUADROS / FPS

E = []
SONS = []                                 # (instante, 'TXT:papel', 0) -> mix.py escolhe o som e o volume
ZE_X, ZD_X, ZW = 70, 640, 380             # zonas laterais (esquerda / direita) e largura util
LEG_Y, FORTE_Y, DIG_Y = 1265, 1235, 1225  # zona segura: nada abaixo de ~1340 (interface do Reels/TikTok)
LEG_Y_FECHADO, FORTE_Y_FECHADO = 1335, 1300

_PLANO = None
_CAM = None
_FECHADO = None

def plano_base(o=0.5, deriva=0.03, salto=0.12, z=1.0):
    """PLANO pronto a partir de cortes.json: cada plano entra parado no corte (corte seco, sem zoom de entrada) e
    deriva devagar (zoom +deriva num plano de 5 s ou mais; menos nos curtos). Nas emendas do corte do bruto
    (jump cut no mesmo enquadramento) o zoom alterna entre z e z+salto, e o corte parece troca de camera; numa
    troca de camera de verdade ("cameras" em cortes.json) volta a z.
    o: posicao do rosto na largura (numero; lista com um valor por plano; ou dict {indice_do_plano: o}).
    No video vertical o e ignorado. Pans e empurroes: PLANO = L.pan(PLANO, t, o=..., z=...)."""
    emendas = set()
    try:
        emendas = {int(q) for q in json.load(open(config.caminho('cortes.json'))).get('emendas_do_corte', [])}
    except Exception:
        pass
    plano, alterna = [], 0
    for k in range(len(CORTES) - 1):
        a, b = CORTES[k], CORTES[k + 1]
        if k > 0:
            alterna = (1 - alterna) if int(round(a * FPS)) in emendas else 0
        if isinstance(o, dict): ok = o.get(k, 0.5)
        elif isinstance(o, (list, tuple)): ok = o[k] if k < len(o) else o[-1]
        else: ok = float(o)
        zk = z + salto * alterna
        plano.append((a, ok, zk, 'lin'))
        plano.append((b, ok, round(zk + deriva * min(1.0, (b - a) / 5.0), 5), 'lin'))
    return plano

def _planos_do(plano):
    """separa os keyframes por plano (entre cortes). No instante de um corte, com dois keyframes o 1o fecha o
    plano anterior e o 2o abre o novo; com um so, ele abre o novo."""
    pl = sorted(plano, key=lambda p: p[0])
    meio = 0.5 / FPS
    por = [[] for _ in range(len(CORTES) - 1)]
    i = 0
    while i < len(pl):
        t = pl[i][0]
        grupo = [p for p in pl[i:] if abs(p[0] - t) < meio]
        corte = next((k for k, c in enumerate(CORTES) if abs(c - t) < meio), None)
        if corte is None:
            k = max(0, max(j for j in range(len(CORTES) - 1) if CORTES[j] <= t))
            por[min(k, len(por) - 1)].extend(grupo)
        elif corte == 0:
            por[0].extend(grupo)
        elif corte >= len(CORTES) - 1:
            por[-1].extend(grupo)
        else:
            if len(grupo) >= 2:
                por[corte - 1].append(grupo[0]); por[corte].extend(grupo[1:])
            else:
                por[corte].extend(grupo)
        i += len(grupo)
    return por

def _valor(kfs, t):
    """(o, z) no instante t dentro de um plano (mesma interpolacao da camera)"""
    if not kfs: return 0.5, 1.0
    if t <= kfs[0][0]: return kfs[0][1], kfs[0][2]
    for a, b in zip(kfs, kfs[1:]):
        if a[0] <= t <= b[0]:
            p = EASE[a[3]]((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 1.0
            return a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p
    return kfs[-1][1], kfs[-1][2]

def pan(plano, t, o=None, z=None, dur=1.0):
    """movimento easy ease ('io') dentro de um plano: comeca em t e chega em o (posicao do rosto) e/ou z (zoom,
    valor absoluto) em dur segundos. Pan lateral: o, dur 0,9 a 1,2 s. Empurrao (o unico movimento do vertical):
    z = zoom atual + 0,08 a 0,12, dur ~0,7 s. Depois o plano segue a deriva com o valor novo. Nao atravessa
    corte. Devolve o PLANO novo: PLANO = L.pan(PLANO, 3.70, o=0.84)"""
    por = _planos_do(plano)
    k = max(j for j in range(len(CORTES) - 1) if CORTES[j] <= t + 1e-9)
    kfs = sorted(por[k], key=lambda p: p[0])
    fim_plano = CORTES[k + 1]
    t1 = min(t + dur, fim_plano - 2.0 / FPS)
    if t1 <= t + 2.0 / FPS:
        config.aviso(f'pan em {t:.2f}s fica sem tempo antes do corte; ignorado.'); return plano
    o0, z0 = _valor(kfs, t)
    o1 = o0 if o is None else o
    z1 = z0 if z is None else z
    novos = [p for p in kfs if p[0] < t - 1e-6]
    novos += [(t, o0, z0, 'io'), (t1, o1, z1, 'lin')]
    for p in kfs:                                            # o resto do plano segue com o valor novo
        if p[0] > t1 + 1e-6:
            novos.append((p[0], o1 if o is not None else p[1], p[2] + (z1 - z0) if z is not None else p[2], p[3]))
    if not any(p[0] > t1 + 1e-6 for p in kfs):
        novos.append((fim_plano, o1, z1, 'lin'))
    por[k] = novos
    return [p for lista in por for p in lista]

def _disfarcar_saltos(plano):
    """jump cut (emenda do corte do bruto) sem mudanca de enquadramento parece pulo de quadro. Se o zoom do plano
    novo ficou quase igual ao do fim do anterior (ex.: depois de um empurrao), o plano novo ganha +-0,12 de zoom.
    Muda a lista no lugar (o render e o mix leem o mesmo PLANO)."""
    try:
        emendas = {int(q) for q in json.load(open(config.caminho('cortes.json'))).get('emendas_do_corte', [])}
    except Exception:
        return
    if not emendas or not plano: return
    por = _planos_do(plano)
    mudou = []
    for k in range(1, len(CORTES) - 1):
        c = CORTES[k]
        if int(round(c * FPS)) not in emendas or not por[k] or not por[k - 1]: continue
        o_a, z_a = _valor(sorted(por[k - 1], key=lambda p: p[0]), c)
        o_b, z_b = _valor(sorted(por[k], key=lambda p: p[0]), c)
        if abs(z_b - z_a) >= 0.06 or (not VERTICAL and abs(o_b - o_a) >= 0.08): continue
        dz = 0.12 if z_a < 1.08 else -0.12
        if min(p[2] for p in por[k]) + dz < 1.0: dz = 0.12
        por[k] = [(p[0], p[1], round(p[2] + dz, 5), p[3]) for p in por[k]]
        mudou.append(f'{c:.2f}s')
    if mudou:
        plano[:] = [p for lista in por for p in lista]
        config.aviso('jump cut sem mudanca de enquadramento em ' + ', '.join(mudou) +
                     ': o zoom do plano seguinte mudou 0,12 para o corte nao parecer pulo.')

def iniciar(plano):
    global _PLANO, _CAM, _FECHADO
    # o roteiro pode ser executado mais de uma vez no mesmo processo (render recarrega): comeca do zero
    E.clear(); SONS.clear()
    _disfarcar_saltos(plano)
    _PLANO = plano
    _CAM = Camera(config.caminho('faces.json'), plano)
    d = json.load(open(config.caminho('faces.json')))
    _CAM.fb = {f['i']: (f['w'], f['h']) for f in d['faces'] if f['cx'] is not None}
    _CAM.fb_idx = np.array(sorted(_CAM.fb), int)
    # plano fechado = rosto grande (largura do rosto > 38% da altura da janela 9:16)
    _FECHADO = {}
    for k in range(len(CORTES) - 1):
        a, b = int(round(CORTES[k] * FPS)), int(round(CORTES[k + 1] * FPS))
        ws = [w for i, (w, h) in _CAM.fb.items() if a <= i < b]
        _FECHADO[k] = bool(ws) and float(np.median(ws)) / BASE_H > 0.38
    try:                                     # palavras.txt tem de ser do video de trabalho (depois do corte, refazer)
        ti = json.load(open(config.caminho('transcricao_info.json'), encoding='utf-8'))
        if ti.get('fonte') and ti['fonte'] != os.path.basename(config.SRC):
            config.aviso(f'palavras.txt foi feito com {ti["fonte"]}, mas o video de trabalho agora e '
                         f'{os.path.basename(config.SRC)}: rode transcrever.py de novo antes de escrever o roteiro.')
    except Exception:
        pass
    if _CAM.sem_rosto:
        config.aviso('planos sem rosto detectado (camera mantem a ultima posicao): ' +
                     ', '.join(f'{CORTES[k]:.2f}-{CORTES[k + 1]:.2f}s' for k in _CAM.sem_rosto))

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
        el = Letreiro(t, t1, txt, 'bold', 60, 540, y, 'centro', anim='corte', saida='corte', ancora='tela', maxw=900)
        el.papel = 'legenda'
        E.append(el)
        som(t, 'legenda')

def _y_no_peito(y, t_ref, t0, t1):
    """texto preso no mundo desce junto com um empurrao da camera (zoom 1,00 -> 1,10 leva y 1300 a ~1340).
    Devolve o y que, no pior quadro de t0 a t1, fica na tela no maximo em y (zona segura)."""
    if _CAM is None or y <= OH / 2: return y
    import motor as M
    el = type('ElRef', (), {'ancora': 'mundo', 't_ref': t_ref})()
    melhor = y
    for t in np.arange(t0, t1, 1.0 / FPS):
        a, b, c = M.transf_mundo(_CAM, el, float(t))
        if a > 0: melhor = min(melhor, (y - c) / a)
    return int(melhor)

def forte(t0, t1, txt, estilo='bold', tam=150, cor=BRANCO, ancora='mundo', y=None):
    y = y or (FORTE_Y if aberto(t0) else FORTE_Y_FECHADO)
    if ancora == 'mundo': y = _y_no_peito(y, t0, t0, t1)
    E.append(Letreiro(t0, t1, txt, estilo, tam, 540, y, 'centro', cor=cor, anim='sobe', saida='blur',
                  ancora=ancora, maxw=960))
    som(t0, 'forte')

def entrelinha(ant_est, ant_tam, est, tam, ant_txt='', txt=''):
    """entrelinha OPTICA: base real da linha de cima + respiro + topo real da linha de baixo"""
    _, _, _, _, b_ant = layout(ant_txt, ant_est, ant_tam)
    _, _, _, t_nov, _ = layout(txt, est, tam)
    respiro = 0.16 * min(ant_tam, tam)
    return int(max(0, b_ant) + respiro - t_nov)

def espaco_lados(t):
    """px livres na saida entre a cabeca (com orelhas e margem) e cada borda, no instante t: (esq, dir)"""
    fx, fy, fw, fh = rosto(t)
    cab = 0.62 * fw + 14
    return max(0.0, fx - cab), max(0.0, OW - (fx + cab))

def bloco(t_ref, x, y0, linhas, fim, guias=False):
    """bloco lateral alinhado a esquerda; linhas = (t, txt, estilo, tam[, cor]).
    Use ZE_X (bloco a esquerda, rosto a direita: camera o=0.70) ou ZD_X (bloco a direita: o=0.30).
    x=None: escolhe sozinho o lado com espaco; sem espaco dos lados (video vertical com rosto grande),
    o bloco vai para cima da cabeca ou para a faixa do peito, centralizado. No vertical, um x que cairia
    em cima do rosto tambem e corrigido (com aviso)."""
    # linhas de base relativas (entrelinha optica) e larguras
    rel = []; ant = None; y = 0
    for i, ln in enumerate(linhas):
        t, txt, est, tam = ln[:4]
        if i: y += entrelinha(ant[0], ant[1], est, tam, ant[2], txt)
        ant = (est, tam, txt); rel.append(y)
    larg = max(medir(ln[1], ln[2], ln[3])[0] for ln in linhas)
    alt_topo = 0.75 * linhas[0][3]                      # do topo da 1a linha ate a 1a linha de base
    maxw = ZW
    if x is None or VERTICAL:
        el_, dr_ = espaco_lados(t_ref)
        wb = min(ZW, larg)
        precisa = wb + 90
        lado_ok = {'esq': el_ >= precisa, 'dir': dr_ >= precisa}
        pedido = None if x is None else ('esq' if x < OW / 2 else 'dir')
        if pedido and lado_ok[pedido]:
            pass
        elif lado_ok['esq'] or lado_ok['dir']:
            novo = ZE_X if (lado_ok['esq'] and (not lado_ok['dir'] or el_ >= dr_)) else int(OW - 50 - wb)
            if x is not None: config.aviso(f'bloco em {t_ref:.2f}s cairia no rosto; mudei de lado.')
            x = novo
        else:
            fx, fy, fw, fh = rosto(t_ref)
            maxw = 940
            larg = min(larg, maxw)
            x = int((OW - larg) / 2)
            topo_cab = fy - 0.95 * fh
            if topo_cab - 40 - 250 >= rel[-1] + alt_topo:        # cabe acima da cabeca (abaixo de y 250)
                y0 = int(250 + alt_topo)
            else:                                               # faixa do peito: ultima linha em y 1300
                y0 = int(_y_no_peito(1300, t_ref, min(ln[0] for ln in linhas), fim) - rel[-1])
                # (descendente de g/j/p/q fica acima de 1340, mesmo com empurrao da camera durante o bloco)
            if pedido is not None:
                config.aviso(f'bloco em {t_ref:.2f}s nao cabe do lado do rosto; foi para '
                      f'{"cima da cabeca" if y0 < 900 else "a faixa do peito"}.')
    for i, ln in enumerate(linhas):
        t, txt, est, tam = ln[:4]; cor = ln[4] if len(ln) > 4 else BRANCO
        y = y0 + rel[i]
        grande = est in ('bold', 'serif') and tam >= 90
        xo = x - (0.04 * tam if est == 'serif' else 0)            # compensacao optica do italico
        E.append(Letreiro(t, fim, txt, est, tam, xo, y, 'esq', cor=cor, anim='sobe' if grande else 'foco', saida='blur',
                      t_ref=t_ref, maxw=maxw, dy=40))
        som(t, 'forte' if grande else 'leve')
    y = y0 + rel[-1]
    if guias:
        E.append(Guia(t_ref - 1.1, fim, 0, y0 - 110, x + ZW + 20, y0 - 110, t_ref=t_ref))
        E.append(Guia(t_ref - 1.05, fim, 0, y + 60, x + ZW - 40, y + 60, t_ref=t_ref))
        E.append(Guia(t_ref - 0.85, fim, x - 26, y0 - 160, x - 26, y + 130, t_ref=t_ref, dur=0.10))

def rosto(t):
    """(x_centro, y_centro, largura, altura) do rosto na saida 1080x1920 no instante t, com a camera planejada"""
    t = min(max(t, 0.0), DUR - 1 / FPS)
    cx, cy, z = _CAM.params(t); W = BASE_W / z; H = BASE_H / z
    n = min(len(_CAM.fcx) - 1, int(round(t * FPS)))
    w = _CAM.fw[n]; h = w * 1.05
    if len(_CAM.fb_idx):                                          # altura medida na amostra mais proxima
        k = _CAM.fb_idx[int(np.argmin(np.abs(_CAM.fb_idx - n)))]
        if abs(k - n) < 2 * FPS:
            w0, h0 = _CAM.fb[k]; h = w * h0 / max(w0, 1e-6)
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
        # a linha pequena fica na frente da pessoa: termina antes da cabeca (encolhe se precisar)
        livre = int(fx - 0.62 * fw - 24 - x_peq)
        E.append(Letreiro(t_peq, fim, peq, 'light', int(el.tam * 0.30), x_peq, yb - int(el.tam * 0.66), 'esq',
                      anim='foco', saida='blur', t_ref=t_ref, maxw=max(160, livre)))
        som(t_peq, 'leve')
    som(t_grande, 'heroi')

def capa(t_ref, t_peq, peq, t_grande, grande, fim, tam=300, sobe_y=0.0, lado='esq'):
    """palavra em serifa grande ATRAS da cabeca, na altura da testa (plano FECHADO), tipo capa de revista.
    Regra: nunca centralizada na cabeca; fica num canto (alterne lado='esq'/'dir') e termina logo depois
    do centro da cabeca. Nunca cruza os olhos."""
    if t_grande >= DUR: return
    fx, fy, fw, fh = rosto(t_ref)
    limite = fy - 0.30 * fh                                 # linha de base nunca desce ate os olhos
    if 330 + 0.62 * tam > limite:                           # rosto alto no quadro: a palavra encolhe
        novo = max(120, int((limite - 330) / 0.62))
        if novo < tam:
            config.aviso(f'capa em {t_grande:.2f}s encolheu de {tam} para {novo} px para nao cruzar os olhos.')
            tam = novo
    yb = int(fy - 0.52 * fh - sobe_y * fh)
    yb = max(yb, 330 + int(tam * 0.62))                     # nao encosta no topo (interface)
    if yb > limite:
        config.aviso(f'capa em {t_grande:.2f}s pode encostar nos olhos; prefira L.forte neste plano.')
    # o lado pedido precisa ter fundo livre fora da cabeca (no vertical o rosto costuma ficar fora do centro):
    # se sobra menos de 200 px de um lado e o outro tem mais, a palavra troca de lado
    cab = 0.62 * fw
    livre = {'esq': fx - cab - 46, 'dir': 1034 - (fx + cab)}
    outro = 'dir' if lado == 'esq' else 'esq'
    if livre[lado] < 200 and livre[outro] > livre[lado]:
        config.aviso(f'capa em {t_grande:.2f}s: do lado {lado} a palavra ficaria toda atras da cabeca; foi para o lado {outro}.')
        lado = outro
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

# palavras que nao podem fechar uma legenda (artigo, preposicao, conjuncao): a legenda segura mais uma palavra
_FRACAS = {'à', 'às', 'a', 'o', 'as', 'os', 'um', 'uma', 'uns', 'umas', 'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na', 'nos',
           'nas', 'por', 'pelo', 'pela', 'pelos', 'pelas', 'para', 'pra', 'pro', 'com', 'sem', 'e', 'ou', 'que', 'se',
           'mas', 'nem', 'ao', 'aos', 'meu', 'minha', 'seu', 'sua', 'esse', 'essa', 'este', 'esta'}

def _palavras(t0, t1):
    try:
        frases = json.load(open(config.caminho('transcricao.json'), encoding='utf-8'))
    except Exception:
        return []
    return [w for f in frases for w in f.get('palavras', []) if t0 - 1e-6 <= w['ini'] < t1]

def _n(p):
    """minuscula sem pontuacao, COM acento (esta x está)"""
    import re as _re
    return _re.sub(r'[^\w%]+', '', p.lower())

def leg_auto(t0, t1, max_palavras=3):
    """legenda corrida automatica de t0 a t1 a partir de transcricao.json (palavras.txt): blocos de 1 a 3 palavras,
    quebra na pontuacao e nas pausas, nunca termina em artigo ou preposicao e nunca atravessa um corte.
    Confira a grafia: o texto e o da transcricao (corrija transcricao.json ou use L.leg para trocar uma palavra)."""
    ws = []
    for w in _palavras(t0, t1):                                 # o Whisper separa "100" e "%": junta
        if ws and w['p'].startswith('%'):
            ws[-1] = dict(ws[-1], p=ws[-1]['p'] + w['p'], fim=w['fim'])
        else:
            ws.append(dict(w))
    if not ws: return
    meio_q = 0.5 / FPS
    # frases: quebra dura em corte, pontuacao e pausa > 0,35 s
    frases, cur = [], []
    for w in ws:
        if cur:
            cruza = any(cur[0]['ini'] + meio_q < c <= w['ini'] + meio_q for c in CORTES[1:-1])
            if cruza or cur[-1]['p'][-1:] in '.,!?;:' or w['ini'] - cur[-1]['fim'] > 0.35:
                frases.append(cur); cur = []
        cur.append(w)
    if cur: frases.append(cur)
    # cada frase em blocos de 1 a max_palavras: menos blocos, sem bloco de 1 palavra e, sobretudo, sem bloco
    # terminando em artigo ou preposicao (a escolha e a de menor custo)
    juntos = []
    for fr in frases:
        n = len(fr)
        custo = [0.0] + [1e9] * n; de = [0] * (n + 1)
        for i in range(1, n + 1):
            for t in range(1, min(max_palavras, i) + 1):
                c = custo[i - t] + 1.0 + (1.5 if t == 1 else 0.0) + \
                    (6.0 if i < n and _n(fr[i - 1]['p']) in _FRACAS else 0.0)
                if c < custo[i]: custo[i] = c; de[i] = i - t
        fins, i = [], n
        while i > 0: fins.append(i); i = de[i]
        ini = 0
        for c in reversed(fins):
            juntos.append(fr[ini:c]); ini = c
    limpa = lambda p: p.rstrip('.,;:') if len(p) > 1 else p
    por_plano = {}
    for g in juntos:
        txt = ' '.join(limpa(x['p']) for x in g).replace(' %', '%')        # o Whisper separa "100" e "%"
        por_plano.setdefault(plano_k(g[0]['ini']), []).append((round(g[0]['ini'], 3), txt))
    for k, seq in sorted(por_plano.items()):
        fim = min(t1, CORTES[k + 1])
        leg(seq, fim)

def finalizar(janelas=()):
    """tira dos letreiros da pessoa tudo que cai dentro das telas cheias.
    janelas = [(t0, t1), ...] ou [(t0, t1, manter_legenda), ...]. Com manter_legenda=True (B-roll),
    a legenda corrida (L.leg) continua por cima da tela cheia e os outros letreiros saem. B-roll sem nenhuma
    legenda no roteiro ganha a legenda automatica (leg_auto) da fala daquele trecho."""
    jan = [(j[0], j[1], bool(j[2]) if len(j) > 2 else False) for j in janelas]
    for a, b, leg_ok in jan:
        if leg_ok and not any(getattr(el, 'papel', '') == 'legenda' and el.t0 < b and el.t1 > a for el in E):
            antes = len(E)
            leg_auto(a, b)
            if len(E) > antes:
                config.aviso(f'B-roll em {a:.2f}-{b:.2f}s sem legenda no roteiro: entrou a legenda automatica da fala.')

    def fora(el):
        for a, b, leg_ok in jan:
            if leg_ok and getattr(el, 'papel', '') == 'legenda': continue
            if el.t0 < b and el.t1 > a:
                if el.t0 < a: el.t1 = a
                else: return False
        return el.t1 - el.t0 > 0.05 and el.t0 < DUR
    elementos = [el for el in E if fora(el)]
    sons = [s for s in SONS if not any(a <= s[0] < b and not (k and s[1] == 'TXT:legenda') for a, b, k in jan)]
    return elementos, sons
