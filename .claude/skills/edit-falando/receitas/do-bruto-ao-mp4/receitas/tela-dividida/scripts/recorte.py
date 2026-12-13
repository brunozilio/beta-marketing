#!/usr/bin/env python3
"""Recorte da cabeça: é o que deixa a cabeça atravessar a emenda (os dois modos).

Uso: td recorte --projeto PASTA                     modo rápido: recorte leve com MediaPipe (recorte_rapido.py)
     td recorte --projeto PASTA [--mic "x0,y0,x1,y1"] [--modelo l|b+] [--lado-justo direita|esquerda|nenhum]
                [--so-refino] [--so-sam]            modo premium: SAM 2.1
     td recorte --projeto PASTA --leve              recorte leve também num projeto premium (sem SAM)

Modo rápido: ver recorte_rapido.py (máscara do MediaPipe + borda refinada, ~1 a 2 s por segundo de vídeo, sem GPU).
Modo premium, duas etapas, nesta ordem:
  1. SAM 2.1 no vídeo inteiro (um pedido no primeiro quadro: caixa e pontos tirados do rosto que o
     `td novo` mediu). Saída: mascaras/NNNN.png. Com --mic, soma o microfone de mesa (o SAM costuma
     deixar ele de fora): abra um quadro de frames/av, ache a caixa do microfone e passe em pixels.
  2. Refino: soma o microfone, fecha buracos, limita a cabeça a uma elipse que acompanha o topo do
     cabelo em cada quadro (tira cadeira ou encosto colado na cabeça), aperta a borda e traz a cor dos
     fios de dentro (sem halo do fundo quando a cena de cima é clara). Saída: cut/NNNN.webp (RGBA, só o retângulo da cabeça; a posição fica em recorte_caixa no projeto).

Toda medida é relativa ao rosto (largura do rosto e linha dos olhos), então vale para gravação de
celular em pé, câmera deitada ou avatar, em qualquer resolução.
Tempo medido (M1 Pro, placa do Mac, modelo large, 1920x1080): SAM 1,7 s e refino 0,4 s por quadro; --modelo b+ é mais rápido.
"""
import argparse
import glob
import os
import sys
import time
import warnings
os.environ.setdefault('TQDM_DISABLE', '1')                    # o SAM imprime barras de progresso a cada quadro
warnings.filterwarnings('ignore')                              # aviso do pós-processamento opcional do SAM (não muda o resultado)

import numpy as np
import cv2
import comum

ROSTO_REF = 230.0        # largura do rosto (px) no vídeo de 720 px de altura em que as medidas foram calibradas

def geometria(pj):
    ro = pj['rosto']
    k = float(ro.get('largura_rosto') or 230) / ROSTO_REF                    # 1 "px de referência" em px deste vídeo
    fx = float(ro['x'])
    fy = float(ro.get('olhos_y') or ro.get('y'))
    return k, fx, fy

def dispositivo():
    import torch
    pedido = os.environ.get('ZIMKIT_DISPOSITIVO', '')
    if pedido == 'cuda' or (not pedido and torch.cuda.is_available()):
        return torch.device('cuda')
    if pedido == 'mps' or (not pedido and torch.backends.mps.is_available()):
        return torch.device('mps')
    return torch.device('cpu')

def sam(P, pj, modelo, mic):
    os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')
    import torch
    from sam2.build_sam import build_sam2_video_predictor, build_sam2
    W, H = pj['largura'], pj['altura']
    k, fx, fy = geometria(pj)
    cfg = {'l': 'configs/sam2.1/sam2.1_hiera_l.yaml', 'b+': 'configs/sam2.1/sam2.1_hiera_b+.yaml'}[modelo]
    pesos = comum.achar_pesos(modelo)
    if not pesos:
        comum.parar(f'pesos do SAM 2.1 ({comum.PESOS[modelo]}) não encontrados. Rode: kit reparar (modo completo)')
    dev = dispositivo()
    print(f'SAM 2.1 {modelo} em {dev} ({pesos})', flush=True)
    pred = build_sam2_video_predictor(cfg, pesos, device=dev)
    out = os.path.join(P, 'mascaras')
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, '[0-9]*.png')):
        os.remove(f)
    # caixa e pontos relativos ao rosto: cabeça, testa, peito e ombro (calibrados em busto falando para a câmera)
    box = np.array([max(0, fx - 405 * k), max(0, fy - 195 * k), min(W - 1, fx + 345 * k), H - 1], np.float32)
    pts = np.array([[fx, fy], [fx, fy - 125 * k], [fx - 55 * k, fy + 235 * k], [fx + 125 * k, fy + 325 * k]], np.float32)
    pts = np.clip(pts, [0, 0], [W - 1, H - 1])
    t0 = time.time()
    off = dev.type != 'cuda'
    ctx = torch.autocast('cuda', dtype=torch.bfloat16) if dev.type == 'cuda' else torch.autocast('cpu', enabled=False)
    n = 0
    with torch.inference_mode(), ctx:
        st = pred.init_state(video_path=os.path.join(P, 'frames/av'), offload_video_to_cpu=off, offload_state_to_cpu=off)
        pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=1, points=pts, labels=np.ones(len(pts), np.int32), box=box)
        total = pj['quadros']
        for fi, ids, logits in pred.propagate_in_video(st):
            m = cv2.resize(torch.sigmoid(logits[0, 0].float()).cpu().numpy(), (W, H), interpolation=cv2.INTER_LINEAR)
            cv2.imwrite(os.path.join(out, f'{fi + 1:04d}.png'), np.clip(m * 255 + .5, 0, 255).astype(np.uint8))
            n += 1
            if n % 50 == 0:
                el = time.time() - t0
                print(f'  {n}/{total} quadros, {el / n:.2f} s por quadro, faltam ~{(total - n) * el / n / 60:.0f} min', flush=True)
    print(f'{n} máscaras em {time.time() - t0:.0f} s', flush=True)
    if mic:
        from sam2.sam2_image_predictor import SAM2ImagePredictor
        x0, y0, x1, y1 = [float(v) for v in mic.split(',')]
        ip = SAM2ImagePredictor(build_sam2(cfg, pesos, device=dev))
        acc = None
        quadros = sorted(glob.glob(os.path.join(P, 'frames/av/*.jpg')))
        for f in [quadros[0], quadros[len(quadros) // 2], quadros[-1]]:
            ip.set_image(cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB))
            ms, sc, _ = ip.predict(point_coords=np.array([[(x0 + x1) / 2, (y0 + y1) / 2]], np.float32), point_labels=np.array([1]),
                                   box=np.array([x0, y0, x1, y1], np.float32), multimask_output=True)
            mm = ms[int(np.argmax(sc))].astype(np.float32)
            acc = mm if acc is None else np.maximum(acc, mm)
        cv2.imwrite(os.path.join(out, 'mic.png'), (cv2.GaussianBlur(acc, (5, 5), 0) * 255).astype(np.uint8))
        print('microfone somado (mascaras/mic.png)')
    return round(time.time() - t0, 1)

def conv_norm(img, m, s):
    return cv2.GaussianBlur(img * m[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s)[..., None], 1e-4)

def refinar(P, pj, lado_justo):
    H, W = pj['altura'], pj['largura']
    k, fx, fy = geometria(pj)
    # só a cabeça e o alto do peito entram no vídeo: o refino trabalha num retângulo em volta deles (2 a 3x mais rápido)
    X0, X1 = int(max(0, fx - 330 * k)), int(min(W, fx + 330 * k))
    Y1 = int(min(H, fy + 430 * k))
    h, w = Y1, X1 - X0
    micp = os.path.join(P, 'mascaras/mic.png')
    mic = cv2.imread(micp, 0).astype(np.float32)[:Y1, X0:X1] / 255 if os.path.exists(micp) else None
    yy, xx = np.mgrid[0:h, X0:X1].astype(np.float32)
    x_a, x_b = int(max(0, fx - 225 * k)) - X0, int(min(W, fx + 225 * k)) - X0
    os.makedirs(os.path.join(P, 'cut'), exist_ok=True)
    fs = sorted(glob.glob(os.path.join(P, 'mascaras/[0-9]*.png')))
    if not fs:
        comum.parar('não há máscaras: rode o recorte sem --so-refino')
    t0 = time.time()
    fecha = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(5, int(15 * k) | 1),) * 2)
    for f in fs:
        n = os.path.basename(f)[:-4]
        I = cv2.imread(os.path.join(P, f'frames/av/{n}.jpg'))[:Y1, X0:X1].astype(np.float32) / 255
        a0 = cv2.imread(f, 0)[:Y1, X0:X1].astype(np.float32) / 255
        if mic is not None:
            a0 = np.maximum(a0, mic)
        b = cv2.morphologyEx((a0 > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, fecha)
        ff = b.copy()
        msk = np.zeros((h + 2, w + 2), np.uint8)
        for x in range(0, w, 8):
            if ff[0, x] == 0:
                cv2.floodFill(ff, msk, (x, 0), 2)
        for y in range(0, h, 8):
            for x in (0, w - 1):
                if ff[y, x] == 0:
                    cv2.floodFill(ff, msk, (x, y), 2)
        a0 = np.maximum(a0, cv2.GaussianBlur((ff == 0).astype(np.float32), (7, 7), 0))     # buraco dentro da pessoa
        col = a0[:, max(0, x_a):max(1, x_b)] > 0.5
        rows = np.nonzero(col.any(1))[0]
        top = int(rows[0]) if len(rows) else int(max(0, fy - 175 * k))
        xs = np.nonzero(col[top:top + int(50 * k)])[1]
        cx = X0 + max(0, x_a) + (xs.mean() if len(xs) else (x_b - x_a) / 2)
        justo, largo = 120 * k, 138 * k
        ea = np.where(xx > cx, justo if lado_justo == 'direita' else largo, justo if lado_justo == 'esquerda' else largo)
        dist = np.sqrt(((xx - cx) / ea) ** 2 + ((yy - (top + 165 * k)) / (185 * k)) ** 2)
        ell = np.maximum(np.clip((1.0 - dist) * 9 + 0.5, 0, 1), np.clip((yy - (top + 250 * k)) / (60 * k), 0, 1))
        a1 = np.clip((a0 * ell - 0.18) / 0.7, 0, 1)
        a1 = cv2.GaussianBlur(a1, (0, 0), 1.1 * max(1, k * 0.8))
        limpo = conv_norm(I, (a0 > 0.97).astype(np.float32), 5 * k)   # cor de dentro, sem o fundo
        wgt = np.clip((a1 - 0.35) / 0.55, 0, 1)[..., None]
        cor = wgt * I + (1 - wgt) * limpo
        # grava só o retângulo (a página desenha na posição de recorte_caixa): metade do tempo de gravação
        cv2.imwrite(os.path.join(P, f'cut/{n}.webp'), np.dstack([cor * 255, a1 * 255]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 95])
    print(f'{len(fs)} recortes em {time.time() - t0:.0f} s')
    return round(time.time() - t0, 1), [X0, 0, X1, Y1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projeto', required=True)
    ap.add_argument('--modelo', choices=['l', 'b+'], default=('b+' if os.environ.get('ZIMKIT_SAM2_MODELO') == 'base_plus' else 'l'))
    ap.add_argument('--mic', help='caixa do microfone "x0,y0,x1,y1" em pixels do quadro de frames/av')
    ap.add_argument('--lado-justo', choices=['direita', 'esquerda', 'nenhum'], default='nenhum',
                    help='lado da cabeça onde há cadeira ou encosto colado (a elipse fica mais justa desse lado)')
    ap.add_argument('--so-refino', action='store_true'); ap.add_argument('--so-sam', action='store_true')
    ap.add_argument('--leve', action='store_true', help='recorte leve (MediaPipe) mesmo num projeto premium')
    a = ap.parse_args()
    P = comum.pasta_projeto(a.projeto)
    pj = comum.ler_projeto(P)
    if not pj.get('cabeca_atravessa'):
        comum.avisar('neste enquadramento a cabeça não atravessa a emenda: o recorte não vai aparecer no vídeo')
    T = {}
    if pj.get('modo') != 'premium' or a.leve:
        import recorte_rapido
        T['leve'], caixa, op, fonte = recorte_rapido.rodar(P, pj)
        pj = comum.ler_projeto(P)
        pj['recorte_caixa'], pj['recorte_metodo'] = caixa, 'leve'
        if op:
            pj['recorte_op'] = op
        else:
            pj.pop('recorte_op', None)
        pj.setdefault('tempos_s', {}).update({'recorte_leve': T['leve'], 'recorte_leve_s_por_segundo': round(T['leve'] / max(pj['dur'], 0.1), 2)})
        comum.gravar_projeto(P, pj)
        return
    ok, porque = comum.premium_disponivel()
    if not ok and not a.so_refino:
        comum.parar('modo premium indisponível: ' + porque + '. O recorte leve funciona sem SAM: td recorte --projeto PASTA --leve')
    if not a.so_refino:
        T['sam'] = sam(P, pj, a.modelo, a.mic)
    caixa = None
    if not a.so_sam:
        T['refino'], caixa = refinar(P, pj, a.lado_justo)
    pj = comum.ler_projeto(P)
    if caixa:
        pj['recorte_caixa'], pj['recorte_metodo'] = caixa, 'sam'
        pj.pop('recorte_op', None)
    pj.setdefault('tempos_s', {}).update({f'recorte_{k}': v for k, v in T.items()})
    comum.gravar_projeto(P, pj)

if __name__ == '__main__':
    main()
