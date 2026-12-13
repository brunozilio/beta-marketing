#!/usr/bin/env python3
"""Cria a pasta de um vídeo novo a partir da gravação (celular em pé, câmera deitada ou avatar).

Uso: td novo --video cortado.mp4 --projeto DIR [--modo rapido|premium]
             [--inicio 0] [--fim 20] [--whisper large-v3] [--perfil arquivo.json]

Faz, nesta ordem:
  1. normaliza a entrada: fps constante, rotação aplicada, áudio alinhado ao primeiro quadro
     (gravação de iPhone começa o áudio alguns quadros depois do vídeo);
  2. extrai os quadros (frames/av) e a voz (voz.wav);
  3. acha o rosto ~6 vezes por segundo (olhos, boca, tamanho) com MediaPipe; a série vai para o projeto;
  4. calcula o enquadramento da metade de baixo para qualquer formato de entrada (1080x1920, 16:9...),
     sem faixa lateral, com a cabeça atravessando a emenda (os dois modos) e a legenda abaixo do queixo,
     na faixa de referência (caixa entre y 1340 e 1480);
  5. transcreve palavra por palavra (dados/palavras.json, palavras.txt, frases.txt);
  6. grava dados/projeto.json e copia o modelo de cena.
Depois: td recorte (os dois modos), td cenas --esboco, preencher cenas.json, td sortear, td cenas, td stills, td mix, td render.
"""
import argparse
import json
import os
os.environ.setdefault('GLOG_minloglevel', '2')            # MediaPipe e TensorFlow Lite falam demais no terminal
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
import warnings
warnings.filterwarnings('ignore')
import shutil
import subprocess
import sys
import time
from fractions import Fraction

import numpy as np
import comum
import hdr

SEAM, W, H = 960, 1080, 1920
# Padrão medido nos reels de referência: a cabeça recortada sobe 110 a 225 px acima da emenda,
# rosto com ~360 px de largura, legenda sem caixa com o centro em y ~1434 (74,7 % da altura), abaixo do queixo.
# Vale para os dois modos: o rápido recorta a cabeça com MediaPipe, o premium com SAM 2.1.
FAIXA_LEGENDA = (1340, 1480)  # a caixa da legenda fica entre estas linhas (as vermelhas da folha); abaixo de 1480 a interface do Reels cobre
Y_LEGENDA_IDEAL = 1434        # centro da legenda nos reels de referência
ROSTO_ALVO = 380              # largura do rosto na saída (px): ~360 a ~400 nos reels de referência
ROSTO_FAIXA = (360, 420)      # faixa boa da largura do rosto na saída
TRAV_ALVO = 160               # quanto a cabeça sobe acima da emenda (reels de referência: 110 a 225 px, ~150 típico)
MAX_TRAVESSIA = 300           # limite DURO da subida da cabeça (px)
MIN_TRAVESSIA = 50            # abaixo disso a travessia nem aparece
FOLGA_OLHOS = 80              # olhos (no ponto mais alto deles, p10) pelo menos 80 px abaixo da emenda: regra dura. O ponto do MediaPipe fica 20 a 40 px abaixo da pupila; com 80, a pupila fica abaixo de y ~1000
FOLGA_MIN = 80                # o mesmo, em cada momento medido dos planos em que a pessoa chega perto da câmera (o núcleo confere)
TOPO_CABELO = 1.85            # alto do cabelo = olhos - 1,85 x olho-boca (medido: com volume de cabelo ou touca, 1,6 ficava curto)
DERIVA = 0.02                 # o núcleo aproxima a gravação 2 % ao longo de cada plano, presa nos olhos: o queixo desce um pouco

# ── 1 e 2. entrada ─────────────────────────────────────────────────────
def fps_da_fonte(st):
    """fps constante para a saída: o nominal da gravação, arredondado para o padrão mais perto."""
    cand = []
    for k in ('avg_frame_rate', 'r_frame_rate'):
        try:
            v = float(Fraction(st.get(k, '0/1')))
            if 1 < v < 241:
                cand.append(v)
        except Exception:
            pass
    v = cand[0] if cand else 30.0
    p = min((23.976, 24, 25, 29.97, 30, 48, 50, 59.94, 60), key=lambda q: abs(v - q))
    if abs(v - p) < 0.6:
        v = p
    frac = {23.976: '24000/1001', 29.97: '30000/1001', 59.94: '60000/1001'}.get(v, str(int(round(v))))
    return v, frac

def normalizar(a, P):
    info = comum.ffprobe_json(a.video)
    vs = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    au = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    if not vs:
        comum.parar('o arquivo não tem vídeo')
    if not au:
        comum.parar('o arquivo não tem áudio (a legenda e o corte dependem da fala)')
    fps, frac = fps_da_fonte(vs)
    rot = 0
    for sd in vs.get('side_data_list', []) or []:
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    rot = int(vs.get('tags', {}).get('rotate', rot))
    w0, h0 = int(vs['width']), int(vs['height'])
    if abs(rot) % 180 == 90:
        w0, h0 = h0, w0
    dur_total = float(info['format']['duration'])
    ini = max(0.0, a.inicio or 0.0)
    fim = min(dur_total, a.fim) if a.fim else dur_total
    if fim - ini < 1:
        comum.parar('trecho curto demais (menos de 1 s)')
    atraso = float(au.get('start_time', 0) or 0) - float(vs.get('start_time', 0) or 0)
    if abs(atraso) > 0.004:
        print(f'áudio começa {atraso * 1000:+.0f} ms em relação ao vídeo na gravação: alinhando ao primeiro quadro')
    # largura máxima 1920 do lado maior (4K vira 1080p: a metade de baixo nunca precisa de mais)
    esc = min(1.0, 1920 / max(w0, h0))
    VW, VH = int(round(w0 * esc / 2) * 2), int(round(h0 * esc / 2) * 2)
    print(f'entrada: {w0}x{h0}' + (f' (girado {rot}°)' if rot else '') + f', {fps:g} fps, trecho {ini:.2f} a {fim:.2f} s'
          + (f', reduzido para {VW}x{VH}' if esc < 1 else ''))
    fr = os.path.join(P, 'frames', 'av')
    shutil.rmtree(fr, ignore_errors=True)
    os.makedirs(fr)
    corte = ['-ss', f'{ini:.3f}', '-to', f'{fim:.3f}'] if (ini > 0 or fim < dur_total) else []
    sdr = hdr.filtros_sdr(vs)                                                    # iPhone grava em HDR: cores normais antes dos quadros
    vf = (','.join(sdr) + ',' if sdr else '') + f'fps={frac}:start_time=0' + (f',scale={VW}:{VH}:flags=lanczos' if esc < 1 else '')
    subprocess.run([comum.FFMPEG, '-v', 'error', '-y'] + corte + ['-i', a.video, '-map', '0:v:0', '-vf', vf,
                    '-q:v', '2', '-start_number', '1', os.path.join(fr, '%04d.jpg')], check=True)
    subprocess.run([comum.FFMPEG, '-v', 'error', '-y'] + corte + ['-i', a.video, '-map', '0:a:0', '-af',
                    'aresample=async=1:first_pts=0', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le',
                    os.path.join(P, 'voz.wav')], check=True)
    n = len([f for f in os.listdir(fr) if f.endswith('.jpg')])
    dur = round(n / fps, 3)
    # áudio do mesmo tamanho do vídeo (sem isso o último quadro some no render)
    tmp = os.path.join(P, 'voz_tmp.wav')
    subprocess.run([comum.FFMPEG, '-v', 'error', '-y', '-i', os.path.join(P, 'voz.wav'), '-af', f'apad=whole_dur={dur}',
                    '-t', f'{dur}', '-c:a', 'pcm_s16le', tmp], check=True)
    os.replace(tmp, os.path.join(P, 'voz.wav'))
    return {'fps': fps, 'fps_ffmpeg': frac, 'quadros': n, 'dur': dur, 'largura': VW, 'altura': VH,
            'fonte': {'arquivo': os.path.abspath(a.video), 'inicio': ini, 'fim': fim, 'rotacao': rot, 'atraso_audio': round(atraso, 3)}}

# ── 3. rosto ───────────────────────────────────────────────────────────
def medir_rosto(P, n, VW, VH, fps):
    """Olhos, boca, centro e largura do rosto ao longo do vídeo (~6 vezes por segundo).

    Devolve o resumo (medianas e faixas: a pessoa se mexe) e a série no tempo, que o núcleo usa para pôr a
    legenda abaixo do queixo em cada plano."""
    import cv2
    passo = max(1, int(round(fps / 6)), int(np.ceil(n / 900)))
    idx = list(range(1, n + 1, passo))
    if idx[-1] != n:
        idx.append(n)
    pts = []
    try:
        import mediapipe as mp
        dets = [mp.solutions.face_detection.FaceDetection(model_selection=m, min_detection_confidence=0.5) for m in (0, 1)]
        for i in idx:
            img = cv2.imread(os.path.join(P, f'frames/av/{i:04d}.jpg'))
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            for det in dets:
                r = det.process(rgb)
                if r.detections:
                    d = max(r.detections, key=lambda x: x.location_data.relative_bounding_box.width * x.location_data.relative_bounding_box.height)
                    k = d.location_data.relative_keypoints
                    bb = d.location_data.relative_bounding_box
                    ey = (k[0].y + k[1].y) / 2 * VH
                    my = k[3].y * VH
                    pts.append({'i': i, 'ey': ey, 'my': my, 'cx': k[2].x * VW, 'larg': bb.width * VW})
                    break
        metodo = 'mediapipe'
    except ImportError:
        metodo = 'opencv'
        cas = cv2.CascadeClassifier(os.path.join(getattr(getattr(cv2, 'data', None), 'haarcascades', ''), 'haarcascade_frontalface_default.xml'))
        for i in (idx if not cas.empty() else []):
            g = cv2.cvtColor(cv2.imread(os.path.join(P, f'frames/av/{i:04d}.jpg')), cv2.COLOR_BGR2GRAY)
            f = cas.detectMultiScale(g, 1.1, 6, minSize=(min(VW, VH) // 10,) * 2)
            if len(f):
                x0, y0, w0, h0 = max(f, key=lambda b: b[2] * b[3])
                pts.append({'i': i, 'ey': y0 + 0.40 * h0, 'my': y0 + 0.76 * h0, 'cx': x0 + w0 / 2, 'larg': w0})
    if len(pts) < max(3, len(idx) // 4):
        comum.avisar(f'achei o rosto em só {len(pts)} de {len(idx)} momentos: confira o enquadramento nos stills')
    if not pts:
        comum.avisar('nenhum rosto detectado: usando o centro do quadro (ajuste dados/projeto.json -> enquadramentos)')
        pts = [{'i': 1, 'ey': VH * 0.36, 'my': VH * 0.36 + VH * 0.08, 'cx': VW / 2, 'larg': VH * 0.18}]
    A = {k: np.array([p[k] for p in pts], dtype=float) for k in pts[0]}
    if len(pts) >= 3:                                                         # mediana de 3 momentos: tira o pulo de uma detecção ruim
        for k in ('ey', 'my', 'cx', 'larg'):
            v = A[k].copy()
            for j in range(1, len(v) - 1):
                if A['i'][j + 1] - A['i'][j - 1] <= 4 * passo:
                    v[j] = np.median(A[k][j - 1:j + 2])
            A[k] = v
    d = float(np.median(A['my'] - A['ey']))
    L = float(np.median(A['larg']))
    dd = d * A['larg'] / max(L, 1.0)                                         # olho-boca de cada momento (pelo tamanho do rosto)
    queixo = A['my'] + 0.65 * dd                                              # queixo: proporção média de um rosto adulto
    topo = A['ey'] - TOPO_CABELO * dd                                         # alto do cabelo
    g = {'metodo': metodo, 'amostras': len(pts), 'de': len(idx),
         'olhos_y': float(np.median(A['ey'])), 'olhos_y_min': float(np.percentile(A['ey'], 10)), 'olhos_y_max': float(np.percentile(A['ey'], 90)),
         'boca_y': float(np.median(A['my'])), 'boca_y_max': float(np.percentile(A['my'], 90)),
         'x': float(np.median(A['cx'])), 'x_min': float(np.percentile(A['cx'], 10)), 'x_max': float(np.percentile(A['cx'], 90)),
         'olho_boca': d, 'largura_rosto': L,
         'cabeca_topo': float(np.percentile(topo, 5)), 'queixo': float(np.percentile(queixo, 95)),
         'queixo_tipico': float(np.percentile(queixo, 75)), 'queixo_max': float(queixo.max())}
    serie = [[round((A['i'][j] - 1) / fps, 3), round(A['ey'][j], 1), round(A['my'][j], 1), round(A['cx'][j], 1), round(A['larg'][j], 1)] for j in range(len(pts))]
    return g, serie

# ── 4. enquadramento e legenda ─────────────────────────────────────────
# Ordem de prioridade (C4): travessia da cabeça e olhos abaixo da emenda são regras duras; a escala da gravação é o
# que se ajusta para cumpri-las; a altura da legenda vem por último, dentro da faixa. Gravação em pé com o rosto
# grande demais para caber em escala 1 sem a cabeça subir demais: a gravação diminui e as laterais que sobram
# recebem a borda da própria gravação esticada, desfocada e escurecida (desenhada pelo núcleo).
def _faixa_top(s, VH):
    return H - VH * s, float(SEAM)                                         # sem buraco embaixo (acima da emenda o vídeo some atrás do painel)

def _left(s, VW, g):
    if VW * s >= W - 0.5:
        return float(np.clip(540 - g['x'] * s, W - VW * s, 0))
    return float(np.clip(540 - g['x'] * s, 0, W - VW * s))                  # gravação mais estreita que a tela: rosto no meio, laterais estendidas

def lateral(s, VW):
    """Fração da largura da tela que fica para a extensão lateral (0 = a gravação cobre tudo)."""
    return max(0.0, (W - VW * s) / W)

def faixa_legenda(leg):
    """Centro mínimo e máximo da legenda, centro ideal e altura da caixa (px num quadro 1080x1920)."""
    fs = int(leg.get('tamanho', 52))
    cap = round(fs * 1.3)
    f0, f1 = [int(v) for v in (leg.get('faixa') or FAIXA_LEGENDA)]
    y0, y1 = f0 + cap / 2, f1 - cap / 2
    return y0, y1, float(np.clip(Y_LEGENDA_IDEAL, y0, y1)), cap

def folga_queixo(g, s):
    """Espaço entre o queixo e o topo da caixa da legenda (cresce com o rosto)."""
    return max(18.0, 0.05 * g['largura_rosto'] * s)

def _custo_rosto(larg):
    a, b = ROSTO_FAIXA
    return 0.0 if a <= larg <= b else min(abs(larg - a), abs(larg - b)) / ROSTO_ALVO

def _avaliar(g, VW, VH, leg, s, max_trav=MAX_TRAVESSIA, folga_olhos=FOLGA_OLHOS):
    """Melhor posição vertical para a escala s, ou None se ela não cumpre as regras duras.

    Duras: a cabeça atravessa a emenda entre MIN_TRAVESSIA e max_trav; os olhos (no ponto mais alto deles) ficam
    folga_olhos abaixo da emenda; sem buraco embaixo; o queixo de sempre (com a deriva) cabe acima da legenda mais
    baixa da faixa. Dentro disso a cabeça sobe o mais perto possível de TRAV_ALVO, e a legenda fica onde der na faixa."""
    y0, y1, yid, cap = faixa_legenda(leg)
    topo, olhos, oy = g['cabeca_topo'], g['olhos_y_min'], g['olhos_y']
    q = g.get('queixo_tipico', g['queixo'])                                   # o queixo de sempre; quando a pessoa chega perto,
    queixo = q + DERIVA * (q - oy)                                            # o núcleo ajusta só aquele plano (recuo)
    gap = folga_queixo(g, s)
    lo, hi = _faixa_top(s, VH)
    if lo > hi + 0.5:
        return None
    acima = min(hi, SEAM - MIN_TRAVESSIA - s * topo, y1 - cap / 2 - gap - s * queixo)
    abaixo = max(lo, SEAM - max_trav - s * topo, SEAM + folga_olhos - s * olhos)
    if abaixo > acima + 0.5:
        return None
    top = float(np.clip(SEAM - TRAV_ALVO - s * topo, abaixo, acima))       # 1. a travessia dos reels de referência
    yc = float(np.clip(max(yid, top + s * queixo + gap + cap / 2), y0, y1))  # 2. a legenda, por último, abaixo do queixo
    trav = SEAM - (top + s * topo)
    custo = (_custo_rosto(g['largura_rosto'] * s) + 0.5 * abs(trav - TRAV_ALVO) / TRAV_ALVO
             + abs(yc - yid) / 120 + 1.5 * lateral(s, VW))
    return custo, {'escala': s, 'top': top, 'left': _left(s, VW, g)}, yc, trav

def enquadrar(g, VW, VH, modo, leg, forcar=False):
    """Escolhe escala e posição da gravação na metade de baixo e a altura da legenda (os dois modos).

    Regras duras: a cabeça recortada atravessa a emenda até MAX_TRAVESSIA (alvo TRAV_ALVO), os olhos ficam pelo
    menos FOLGA_OLHOS abaixo dela e o queixo fica acima da legenda (caixa entre y 1340 e 1480). A escala é a
    variável de ajuste: se a gravação cheia deixa o rosto grande demais, ela diminui e as laterais recebem a
    extensão do fundo. Se nenhuma escala cumpre as regras, para com a explicação (ou, com forcar, segue com o
    enquadramento mais perto e avisa). Devolve (enquadramentos, legenda, a cabeça atravessa, mensagem, rosto grande).
    """
    y0, y1, yid, cap = faixa_legenda(leg)
    s_cobre = max(W / VW, SEAM / VH)                                          # a gravação cobre a metade de baixo inteira
    s_abs = SEAM / VH                                                         # menor escala possível (laterais estendidas)
    ss = sorted({*(s_abs * (1 + 0.004 * i) for i in range(0, 600)), *(s_cobre * (1 + 0.004 * i) for i in range(0, 300))})
    grande = g['largura_rosto'] * s_cobre > ROSTO_FAIXA[1] + 20
    melhor = None
    for s in ss:
        r = _avaliar(g, VW, VH, leg, s)
        if r and (melhor is None or r[0] < melhor[0]):
            melhor = r
    forcado = False
    if melhor is None:
        # nenhuma escala cumpre travessia, olhos e legenda ao mesmo tempo: explica o que falta
        motivo = (f'o rosto ocupa {g["largura_rosto"] / VW * 100:.0f} % da largura da gravação e o queixo fica muito perto '
                  f'do fim dela: não dá para a cabeça subir até {MAX_TRAVESSIA} px acima da emenda com os olhos abaixo dela '
                  f'e a legenda abaixo do queixo ao mesmo tempo')
        if not forcar:
            comum.parar(motivo + '. Grave a um braço de distância, com o peito no quadro (ou rode de novo com '
                        '--forcar-enquadramento para seguir assim, sabendo que a cabeça vai subir demais)')
        comum.avisar(motivo + '; seguindo com o enquadramento mais perto (--forcar-enquadramento)')
        forcado = True
        for s in ss:                                                          # solta a travessia, depois os olhos
            r = _avaliar(g, VW, VH, leg, s, 10 ** 4, FOLGA_MIN) or _avaliar(g, VW, VH, leg, s, 10 ** 4, -10 ** 4)
            if r and (melhor is None or r[0] < melhor[0]):
                melhor = r
        if melhor is None:
            s = s_cobre
            lo, hi = _faixa_top(s, VH)
            top = float(lo)
            melhor = (0, {'escala': s, 'top': top, 'left': _left(s, VW, g)}, y1, SEAM - (top + s * g['cabeca_topo']))
    _, A, yc, trav = melhor
    B = dict(A) if forcado else variante_b(A, g, VW, VH, leg, yc)
    for e in (A, B):                                                          # plano em que a pessoa chega perto da câmera
        e['recuo'] = recuo(g, VW, VH, leg, e)
    olhos = A['top'] + A['escala'] * g['olhos_y']
    larg = g['largura_rosto'] * A['escala']
    msg = (f'legenda abaixo do queixo (centro y {yc:.0f}, faixa {y0 - cap / 2:.0f} a {y1 + cap / 2:.0f}); a cabeça atravessa a emenda '
           f'{trav:.0f} px (alvo {TRAV_ALVO}, limite {MAX_TRAVESSIA}); olhos em y {olhos:.0f} ({olhos - SEAM:.0f} px abaixo da emenda); '
           f'rosto com {larg:.0f} px (recorte {"SAM 2.1" if modo == "premium" else "leve, MediaPipe"})')
    lat = lateral(A['escala'], VW)
    if lat > 0:
        msg += (f'. O rosto estava grande no quadro ({g["largura_rosto"] * s_cobre:.0f} px com a gravação cobrindo a tela): a gravação '
                f'diminuiu para {A["escala"] * 100:.0f} % e as laterais ({lat * W:.0f} px) levam a extensão do fundo, '
                'a borda da própria gravação esticada, desfocada e escurecida. Gravando a um braço de distância, não precisa')
    rc = A['recuo']
    abre = 100 * (1 - rc['escala'] / A['escala'])
    sobe = (A['top'] + g['olhos_y'] * A['escala'] - g['olhos_y'] * rc['escala']) - rc['top']
    partes = ([f'o plano abre até {abre:.0f} %'] if abre >= 0.5 else []) + ([f'o plano fecha até {-abre:.0f} %'] if abre <= -0.5 else []) \
        + ([f'a gravação sobe até {sobe:.0f} px'] if sobe >= 1 else [])
    if partes:
        msg += '; nos planos em que a pessoa chega perto da câmera, ' + ' e '.join(partes) + ' para o queixo continuar acima da legenda'
        if not rc.get('cabe', True):
            msg += ' (nem assim cabe por inteiro: o td stills mostra o aviso no plano)'
    leg_out = {'modo': 'queixo', 'y': round(yc), 'faixa': [round(y0 - cap / 2), round(y1 + cap / 2)], 'ideal': round(yid)}
    return {'A': A, 'B': B}, leg_out, trav >= MIN_TRAVESSIA, msg, grande or forcado

def recuo(g, VW, VH, leg, e):
    """Enquadramento para o plano em que a pessoa mais chega perto (queixo mais baixo do vídeo). Procura, perto do
    enquadramento e, sem quebrar as regras duras (travessia até MAX_TRAVESSIA, olhos FOLGA_MIN abaixo da emenda),
    a escala e a altura em que o queixo cabe acima da legenda; se nenhuma couber, a que deixa o queixo mais alto.
    O núcleo usa em cada plano só o quanto precisar entre o enquadramento e este recuo; o recorte cobre até aqui."""
    y0, y1, yid, cap = faixa_legenda(leg)
    oy, topo, olhos = g['olhos_y'], g['cabeca_topo'], g['olhos_y_min']
    q = g.get('queixo_max', g['queixo'])
    q = q + DERIVA * (q - oy)
    s_abs = SEAM / VH
    lat0 = lateral(e['escala'], VW)
    melhor = None
    for s in np.linspace(max(s_abs, e['escala'] * 0.8), e['escala'] * 1.15, 36):
        if lateral(s, VW) > lat0 + 0.12:                                      # não abre a lateral muito além do enquadramento
            continue
        lo, hi = _faixa_top(s, VH)
        if lo > hi:
            continue
        a_ = max(lo, SEAM - MAX_TRAVESSIA - s * topo, SEAM + FOLGA_MIN - s * olhos)
        b_ = min(hi, SEAM - MIN_TRAVESSIA - s * topo)
        if a_ > b_ + 0.5:
            continue
        lim = y1 - cap / 2 - folga_queixo(g, s) - s * q                       # topo máximo para o queixo caber
        top = float(np.clip(min(e['top'] + oy * e['escala'] - oy * s, lim), a_, b_))
        excesso = max(0.0, top - lim)                                           # quanto o queixo passa do limite
        muda = abs(s / e['escala'] - 1) * 4 + abs(top - e['top']) / 400
        chave = (excesso > 0.5, excesso, muda)
        if melhor is None or chave < melhor[0]:
            melhor = (chave, {'escala': float(s), 'top': top, 'cabe': bool(excesso <= 0.5)})
    if melhor is None:
        return {'escala': e['escala'], 'top': e['top'], 'cabe': False}
    return melhor[1]

def variante_b(A, g, VW, VH, leg, yc):
    """Enquadramento B: até 8 % mais fechado, com as mesmas regras duras do A (travessia, olhos, queixo acima da
    legenda). Tenta manter os olhos na mesma altura e, se não couber, o queixo. Se nada couber, fica igual ao A."""
    y0, y1, yid, cap = faixa_legenda(leg)
    topo, olhos = g['cabeca_topo'], g['olhos_y_min']
    q = g.get('queixo_tipico', g['queixo'])
    queixo = q + DERIVA * (q - g['olhos_y'])
    for f in (1.08, 1.05, 1.03):
        s = A['escala'] * f
        if lateral(s, VW) > 0 and _custo_rosto(g['largura_rosto'] * s) > 0:
            continue                                                          # com lateral estendida, B só se o rosto seguir na faixa
        lo, hi = _faixa_top(s, VH)
        for ancora in (g['olhos_y'], queixo):
            top = A['top'] + ancora * A['escala'] - ancora * s
            if not (lo - 0.5 <= top <= hi + 0.5):
                continue
            trav = SEAM - (top + s * topo)
            if top + s * queixo + folga_queixo(g, s) + cap / 2 > y1 + 0.5:       # o queixo tem de caber acima da legenda mais baixa
                continue
            if not (MIN_TRAVESSIA <= trav <= MAX_TRAVESSIA) or top + s * olhos < SEAM + FOLGA_OLHOS:
                continue
            return {'escala': s, 'top': float(np.clip(top, lo, hi)), 'left': _left(s, VW, g)}
    return {k: v for k, v in A.items() if k != 'recuo'}

# ── 5. fala ────────────────────────────────────────────────────────────
def ajustar_inicios(Wd, x, sr=16000):
    """Depois de uma pausa o Whisper põe o começo da palavra dentro do silêncio, e a legenda entraria até 0,4 s antes
    da voz. Puxa o começo para onde a voz começa (energia em janelas de 10 ms, 30 ms seguidos acima do limiar),
    só quando o começo cai em silêncio, no máximo 0,6 s e nunca além do começo da palavra seguinte. Devolve quantas mudaram."""
    hop = sr // 100
    k = len(x) // hop
    if k < 10:
        return 0
    db = 20 * np.log10(np.sqrt((x[:k * hop].reshape(k, hop).astype(np.float64) ** 2).mean(1)) + 1e-9)
    piso, ref = float(np.percentile(db, 5)), float(np.percentile(db, 95))
    thr = min(max(piso + 8.0, ref - 30.0), ref - 15.0)
    voz = db > thr
    movidas = 0
    for i, w in enumerate(Wd):
        a = int(round(w['a'] * 100))
        if a >= k - 3 or voz[a:a + 3].any():
            continue
        # o Whisper às vezes põe a palavra inteira dentro da pausa: o limite é o começo da palavra seguinte
        prox = Wd[i + 1]['a'] if i + 1 < len(Wd) else w['b']
        lim = min(int(round(min(max(w['b'], prox), w['a'] + 0.6) * 100)), k - 3)
        j = a
        while j <= lim and not voz[j:j + 3].all():
            j += 1
        if j > lim:
            continue
        novo = j / 100 - 0.03
        if novo - w['a'] >= 0.06:
            w['a'] = round(novo, 3)
            w['b'] = round(max(w['b'], novo + 0.05), 3)
            movidas += 1
    return movidas

def transcricao_pronta(video, modelo, idioma, termos, dur, trecho):
    """As palavras que o td cortar já transcreveu (<video>_palavras.json), no tempo deste vídeo. None se não servir."""
    arq = os.path.splitext(video)[0] + '_palavras.json'
    if trecho or not os.path.exists(arq):
        return None
    try:
        d = json.load(open(arq, encoding='utf-8'))
    except Exception:
        return None
    ativo = modelo or os.environ.get('ZIMKIT_WHISPER') or 'medium'
    tset = lambda t: {x.strip().lower() for x in (t or '').split(',') if x.strip()}
    motivo = None
    if os.path.abspath(d.get('video', '')) != os.path.abspath(video) or d.get('tamanho') != os.path.getsize(video):
        motivo = 'o vídeo mudou depois do corte'
    elif d.get('idioma', 'pt') != idioma:
        motivo = 'outro idioma'
    elif d.get('whisper') != ativo:
        motivo = f"o corte usou o modelo {d.get('whisper')} e este projeto usa o {ativo}"
    elif not tset(termos) <= tset(d.get('termos')):
        motivo = 'há termos novos para a transcrição acertar'
    elif abs(float(d.get('duracao', 0)) - dur) > 0.25:
        motivo = 'a duração não bate'
    if motivo:
        print(f'transcrevendo de novo ({motivo})')
        return None
    return d

def transcrever(P, modelo, idioma, termos, pronta=None):
    import subprocess as sp
    pcm = sp.run([comum.FFMPEG, '-v', 'error', '-i', os.path.join(P, 'voz.wav'), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    hop = 160
    k = len(x) // hop
    r = np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1))
    r = np.clip(r / max(np.percentile(r, 98), 1e-6), 0, 1.2)
    open(os.path.join(P, 'dados/env.js'), 'w').write('window.ENV=' + json.dumps([round(float(v), 3) for v in r]) + ';\n')
    t0 = time.time()
    Wd, fins = [], []
    if pronta:                                                                  # o td cortar já transcreveu: só remapeado
        modelo, dev = pronta.get('whisper'), 'do corte'
        for w in pronta['palavras']:
            Wd.append({'w': w['w'], 'a': w['a'], 'b': w['b']})
            if w.get('fim_trecho'):
                fins.append(len(Wd) - 1)
        frases = [(f['a'], f['b'], f['texto']) for f in pronta.get('frases', [])]
    else:
        m, modelo, dev = comum.whisper(modelo)
        # contexto em frase pontuada: só a lista de termos faz o modelo tirar a pontuação (e a legenda quebra pior)
        ctx = ('Transcrição de um vídeo, com pontuação. Nomes e termos: ' + ', '.join(t.strip() for t in termos.split(',') if t.strip()) + '.') if termos else None
        segs, _ = m.transcribe(x, language=idioma, word_timestamps=True, beam_size=5, vad_filter=False, initial_prompt=ctx)
        segs = list(segs)
        for s in segs:
            ws = [{'w': w.word.strip(), 'a': round(w.start, 3), 'b': round(w.end, 3)} for w in s.words if w.word.strip()]
            Wd += ws
            if ws:
                fins.append(len(Wd) - 1)
        frases = [(s.start, s.end, s.text.strip()) for s in segs]
    # fim de trecho do modelo seguido de palavra com maiúscula (começo de frase) e sem pontuação: o Whisper menor
    # às vezes não põe o ponto, e a legenda juntaria o fim de uma frase com o começo da seguinte no mesmo bloco.
    # Marca 'f' (a legenda quebra ali). Trecho que termina no meio da frase (próxima palavra minúscula) não marca.
    for i in fins:
        if i + 1 < len(Wd) and Wd[i]['w'][-1] not in '.,?!;:…':
            nx = Wd[i + 1]['w']
            if nx[:1].isupper() and (len(nx) == 1 or not nx.isupper()):
                Wd[i]['f'] = 1
    movidas = ajustar_inicios(Wd, x)
    if movidas:
        print(f'{movidas} começos de palavra puxados para onde a voz começa (estavam dentro de pausas)')
    json.dump(Wd, open(os.path.join(P, 'dados/palavras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open(os.path.join(P, 'dados/palavras.js'), 'w', encoding='utf-8').write('window.PALAVRAS=' + json.dumps(Wd, ensure_ascii=False) + ';\n')
    open(os.path.join(P, 'palavras.txt'), 'w', encoding='utf-8').write(''.join(f"{w['a']:7.2f}  {w['w']}\n" for w in Wd))
    open(os.path.join(P, 'frases.txt'), 'w', encoding='utf-8').write(''.join(f'{a0:7.2f} a {b0:6.2f}  {tx}\n' for a0, b0, tx in frases))
    if pronta:
        print(f'{len(Wd)} palavras reaproveitadas da transcrição do corte (sem transcrever de novo)')
    else:
        print(f'{len(Wd)} palavras transcritas ({modelo}, {dev}) em {time.time() - t0:.1f} s')
    return Wd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--projeto', required=True)
    ap.add_argument('--modo', choices=comum.MODOS, default='rapido')
    ap.add_argument('--inicio', type=float); ap.add_argument('--fim', type=float)
    ap.add_argument('--whisper', default=None, help='modelo de transcrição (padrão: o ativo do kit)'); ap.add_argument('--idioma', default='pt')
    ap.add_argument('--termos', default='', help='nomes e marcas que a transcrição deve acertar, separados por vírgula')
    ap.add_argument('--perfil'); ap.add_argument('--sem-transcricao', action='store_true')
    ap.add_argument('--transcrever-de-novo', action='store_true', help='não reaproveita a transcrição do td cortar')
    ap.add_argument('--forcar-enquadramento', action='store_true', help='segue mesmo se a gravação não cumpre travessia e olhos (avisa)')
    a = ap.parse_args()
    if not os.path.exists(a.video):
        comum.parar(f'vídeo não encontrado: {a.video}')
    if a.modo == 'premium':
        ok, porque = comum.premium_disponivel()
        if not ok:
            comum.parar('modo premium indisponível: ' + porque + '. Use --modo rapido.')
    P = comum.pasta_projeto(a.projeto)
    for d in ['frames/av', 'mascaras', 'cut', 'dados', 'scene', 'out', 'assets', 'sfx']:
        os.makedirs(os.path.join(P, d), exist_ok=True)
    perfil = comum.ler_perfil(a.perfil)
    sem_arroba = (perfil.get('arroba') or '').strip() in ('', '@', '@seuperfil')
    if sem_arroba and perfil.get('hud', True):
        comum.parar('falta o seu @ na moldura do vídeo. Rode: td perfil --arroba @voce --nome "Seu Nome" '
                    '(ou, sem @, desligue a moldura: td perfil --hud nao) e rode o td novo de novo')
    T = {}
    t = time.time(); base = normalizar(a, P); T['normalizar_e_extrair'] = round(time.time() - t, 1)
    t = time.time(); g, serie = medir_rosto(P, base['quadros'], base['largura'], base['altura'], base['fps']); T['rosto'] = round(time.time() - t, 1)
    enq, leg, atravessa, msg, grande = enquadrar(g, base['largura'], base['altura'], a.modo, perfil['legenda'], a.forcar_enquadramento)
    print(msg)
    for k, e in enq.items():
        print(f"  enquadramento {k}: escala {e['escala']:.3f}, topo {e['top']:.0f}, esquerda {e['left']:.0f}"
              + (f", laterais estendidas {lateral(e['escala'], base['largura']) * W:.0f} px" if lateral(e['escala'], base['largura']) > 0 else ''))
    if not atravessa:
        comum.avisar('neste enquadramento a cabeça não chega a atravessar a emenda: o recorte não vai aparecer (confira nos stills)')
    for f in os.listdir(os.path.join(P, 'cut')):                               # recorte antigo não vale para os quadros novos
        os.remove(os.path.join(P, 'cut', f))
    if not a.sem_transcricao:
        pronta = None if a.transcrever_de_novo else transcricao_pronta(a.video, a.whisper, a.idioma, a.termos, base['dur'],
                                                                         bool(a.inicio or a.fim))
        t = time.time(); transcrever(P, a.whisper, a.idioma, a.termos, pronta); T['transcricao'] = round(time.time() - t, 1)
    pj = {**base, 'modo': a.modo, 'cabeca_atravessa': bool(atravessa), 'rosto_grande': bool(grande),
          'rosto': {k: round(v, 1) if isinstance(v, float) else v for k, v in g.items()},
          'rosto_serie': serie,
          # padrão: sem contorno. '#FFB27A' gravado em perfis de teste vale como nenhum
          'contorno_recorte': None if (perfil.get('contorno_recorte') or '').upper() in ('', '#FFB27A') else perfil['contorno_recorte'],
          'enquadramentos': {k: {kk: ({k2: round(v2, 4) for k2, v2 in vv.items()} if isinstance(vv, dict) else round(vv, 4)) for kk, vv in e.items()} for k, e in enq.items()},
          'enquadramento': [[0, 'A']],
          'legenda': {**leg, 'tamanho': int(perfil['legenda'].get('tamanho', 52)), 'texto': perfil['legenda']['texto'], 'destaque': perfil['legenda']['destaque'],
                      'tela_cheia': perfil['legenda'].get('tela_cheia', 'abaixo')},
          'perfil': {'arroba': '' if sem_arroba else perfil.get('arroba', ''),
                     'nome': '' if (perfil.get('nome') or '').strip() == 'Seu Nome' else perfil.get('nome', ''),
                     'hud': bool(perfil.get('hud', True))},
          'secoes': [], 'flashes': [], 'rapidos': [], 'telaCheia': [], 'tempos_s': T}
    antigo = os.path.join(P, 'dados', 'projeto.json')
    if os.path.exists(antigo):                                                  # refazendo o projeto: guarda o que já foi decidido
        velho = json.load(open(antigo, encoding='utf-8'))
        for k in ('secoes', 'enquadramento', 'flashes', 'rapidos', 'telaCheia'):
            if velho.get(k):
                pj[k] = velho[k]
    comum.gravar_projeto(P, pj)
    for f in ['index.html', 'nucleo.js', 'blocos.js', 'tipos.js', 'montador.js', 'cenas.js']:
        dst = os.path.join(P, 'scene', f)
        if f == 'cenas.js' and os.path.exists(dst):
            continue                                                            # nunca apaga os ajustes à mão
        shutil.copy(os.path.join(comum.SKILL, 'assets/template/scene', f), dst)
    for d in ['fonts', 'icones']:
        shutil.copytree(os.path.join(comum.SKILL, 'assets', d), os.path.join(P, 'assets', d), dirs_exist_ok=True)
    if not os.path.exists(os.path.join(P, 'scene', 'estilo.js')):                 # estilo provisório até o sorteio
        est = json.load(open(os.path.join(comum.SKILL, 'assets', 'estilos.json'), encoding='utf-8'))['estilos'][0]
        open(os.path.join(P, 'scene', 'estilo.js'), 'w', encoding='utf-8').write('window.ESTILO = ' + json.dumps({**est, 'fio': 'bola', 'transicao': 'seco'}, ensure_ascii=False) + ';\n')
    print(f'projeto pronto em {P} ({base["quadros"]} quadros, {base["dur"]:.2f} s, modo {a.modo})')
    print('próximo: td recorte --projeto ' + P + ' (em segundo plano; ' + ('SAM 2.1, demora' if a.modo == 'premium' else 'recorte leve da cabeça, ~2 a 6 s por segundo de vídeo') + ')'
          ' e td cenas --esboco --projeto ' + P + ' (uma cena por frase), preencha tipo e dados de cada cena e rode td sortear --projeto ' + P)

if __name__ == '__main__':
    main()
