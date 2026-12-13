#!/usr/bin/env python3
"""Folha de quadros para revisar: do vídeo final (um quadro a cada N s) ou de uma pasta de stills.

Uso: td folha --video PASTA/out/v1.mp4 [--cada 1.4] [--saida folha.jpg]
     td folha --pasta PASTA/out/stills [--saida folha.jpg]
     td folha --video PASTA/out/v1.mp4 --detalhe [--t 1.2,4,7.5] [--projeto PASTA]
Cada quadro sai com o tempo carimbado e as linhas-guia da faixa da legenda (y 1340 e 1480) em vermelho fino.
--detalhe: para cada momento, o quadro inteiro + a borda do cabelo a 200 % (onde a cabeça atravessa a emenda,
linha azul = emenda) + a legenda a 200 % com o queixo acima dela (linhas vermelhas = faixa). Saída: <vídeo>_detalhe.jpg
"""
import argparse
import glob
import os
import subprocess
import numpy as np
import cv2
import comum

LARG = 270                                                                   # largura de cada miniatura (1080 / 4)

def miniatura(img, rotulo, guias=True):
    h, w = img.shape[:2]
    m = cv2.resize(img, (LARG, int(LARG * h / w)), interpolation=cv2.INTER_AREA)
    if guias:
        for y in (1340, 1480):
            yy = int(y * m.shape[0] / 1920)
            cv2.line(m, (0, yy), (LARG, yy), (60, 60, 255), 1)
    cv2.rectangle(m, (0, 0), (92, 22), (0, 0, 0), -1)
    cv2.putText(m, rotulo, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return m

def montar(mins, saida, colunas=6):
    if not mins:
        comum.parar('nenhum quadro para montar')
    h = max(m.shape[0] for m in mins)
    linhas = []
    for i in range(0, len(mins), colunas):
        row = mins[i:i + colunas] + [np.zeros_like(mins[0])] * (colunas - len(mins[i:i + colunas]))
        linhas.append(np.hstack([cv2.copyMakeBorder(m, 0, h - m.shape[0], 0, 4, cv2.BORDER_CONSTANT) for m in row]))
    cv2.imwrite(saida, np.vstack([cv2.copyMakeBorder(l, 0, 4, 0, 0, cv2.BORDER_CONSTANT) for l in linhas]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('folha:', saida)

def quadro_em(video, t):
    raw = subprocess.run([comum.FFMPEG, '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)

def ampliar(img, cx, cy, w, h, linhas):
    """recorte w x h centrado em (cx, cy), ampliado 200 % (sem suavizar: pixel por pixel), com as linhas-guia."""
    H, W = img.shape[:2]
    x0 = int(np.clip(cx - w / 2, 0, W - w)); y0 = int(np.clip(cy - h / 2, 0, H - h))
    c = cv2.resize(img[y0:y0 + h, x0:x0 + w], (2 * w, 2 * h), interpolation=cv2.INTER_NEAREST)
    for y, cor in linhas:
        if y0 <= y < y0 + h:
            cv2.line(c, (0, 2 * (y - y0)), (2 * w, 2 * (y - y0)), cor, 1)
    return c

def detalhe(video, P, ts, saida):
    """folha de conferência da borda do cabelo e da legenda (200 %), usando o rosto e o enquadramento do projeto."""
    pj = comum.ler_projeto(P)
    e = pj['enquadramentos']['A']
    ro = pj['rosto']
    serie = np.array(pj.get('rosto_serie') or [[0, ro['olhos_y'], ro['boca_y'], ro['x'], ro['largura_rosto']]], float)
    leg = pj.get('legenda', {})
    f0, f1 = leg.get('faixa', [1340, 1480])
    blocos = []
    for t in ts:
        img = quadro_em(video, t)
        if img is None:
            continue
        k = int(np.argmin(np.abs(serie[:, 0] - t)))
        ey, my, cx, L = serie[k, 1], serie[k, 2], serie[k, 3], serie[k, 4]
        dd = ro['olho_boca'] * L / ro['largura_rosto']
        s = e['escala']
        x = e['left'] + cx * s
        topo = e['top'] + (ey - 1.85 * dd) * s
        queixo = e['top'] + (my + 0.65 * dd) * s
        cab = ampliar(img, x, max(topo + 60, 140), 440, 240, [(960, (255, 200, 60))])
        lg = ampliar(img, 540, (queixo + int(leg.get('y', 1434))) / 2 + 20, 440, 240, [(f0, (60, 60, 255)), (f1, (60, 60, 255))])
        th = miniatura(img, f'{t:5.2f}s')
        th = cv2.resize(th, (int(th.shape[1] * 480 / th.shape[0]), 480), interpolation=cv2.INTER_AREA)
        for im, rot in ((cab, 'cabelo 200%'), (lg, 'legenda 200%')):
            cv2.rectangle(im, (0, 0), (150, 24), (0, 0, 0), -1)
            cv2.putText(im, rot, (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        blocos.append(np.hstack([cv2.copyMakeBorder(th, 0, 0, 0, 6, cv2.BORDER_CONSTANT), cv2.copyMakeBorder(cab, 0, 0, 0, 6, cv2.BORDER_CONSTANT), lg]))
    if not blocos:
        comum.parar('nenhum quadro lido do vídeo')
    cv2.imwrite(saida, np.vstack([cv2.copyMakeBorder(b, 0, 6, 0, 0, cv2.BORDER_CONSTANT) for b in blocos]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('folha de detalhe:', saida)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video'); ap.add_argument('--pasta'); ap.add_argument('--cada', type=float, default=1.4)
    ap.add_argument('--saida'); ap.add_argument('--colunas', type=int, default=6)
    ap.add_argument('--detalhe', action='store_true'); ap.add_argument('--t'); ap.add_argument('--projeto')
    a = ap.parse_args()
    if a.detalhe:
        if not a.video:
            comum.parar('o --detalhe precisa de --video')
        P = a.projeto or os.path.dirname(os.path.dirname(os.path.abspath(a.video)))      # PASTA/out/v1.mp4 -> PASTA
        dur = float(comum.ffprobe_json(a.video)['format']['duration'])
        ts = [float(x) for x in a.t.split(',')] if a.t else [round(dur * (i + 0.5) / 6, 2) for i in range(6)]
        detalhe(a.video, P, ts, a.saida or os.path.splitext(a.video)[0] + '_detalhe.jpg')
        return
    mins = []
    if a.video:
        info = comum.ffprobe_json(a.video)
        dur = float(info['format']['duration'])
        t = 0.2
        while t < dur:
            raw = subprocess.run([comum.FFMPEG, '-v', 'error', '-ss', f'{t:.3f}', '-i', a.video, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is not None:
                mins.append(miniatura(img, f'{t:5.2f}s'))
            t += a.cada
        saida = a.saida or os.path.splitext(a.video)[0] + '_folha.jpg'
    elif a.pasta:
        for f in sorted(glob.glob(os.path.join(a.pasta, '*.png')) + glob.glob(os.path.join(a.pasta, '*.jpg'))):
            if 'folha' in os.path.basename(f):
                continue
            nome = os.path.splitext(os.path.basename(f))[0].lstrip('t')
            mins.append(miniatura(cv2.imread(f), f'{float(nome):5.2f}s' if nome.replace('.', '').isdigit() else nome[:10]))
        saida = a.saida or os.path.join(a.pasta, 'folha.jpg')
    else:
        comum.parar('use --video ou --pasta')
    montar(mins, saida, a.colunas)

if __name__ == '__main__':
    main()
