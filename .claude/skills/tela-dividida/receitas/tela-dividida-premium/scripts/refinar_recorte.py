#!/usr/bin/env python3
"""Do SAM ao recorte final (o que ele aprovou na v4): soma o microfone, fecha buracos, limita a
cabeça a uma elipse que acompanha a cabeça em cada quadro (tira cadeira e capuz do lado), aperta a
borda 1 a 2 px e traz a cor dos fios de dentro (sem halo do fundo no fundo claro).

Uso: python3 refinar_recorte.py --projeto DIR
Saída: DIR/cut/NNNN.webp (RGBA). Só a cabeça que sobe para a metade de cima usa este recorte.
"""
import argparse, json, os, glob, time, numpy as np, cv2

def conv_norm(img, m, s):
    return cv2.GaussianBlur(img * m[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s)[..., None], 1e-4)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--projeto', required=True)
    ap.add_argument('--lado-justo', choices=['direita', 'esquerda', 'nenhum'], default='direita', help='lado da cabeça onde há cadeira/capuz colado')
    ap.add_argument('--linhas', type=int, default=0, help='só as N primeiras linhas do quadro (a cabeça); o resto fica transparente. 0 = quadro inteiro')
    ap.add_argument('--parte', default='0/1', help='i/n: processa um quadro a cada n (para rodar em paralelo)')
    ap.add_argument('--refazer', action='store_true', help='refaz recortes que já existem')
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto)); pj = json.load(open(os.path.join(P, 'dados/projeto.json')))
    H0, W0 = pj['altura'], pj['largura']; k = H0 / 720; H = a.linhas or H0
    X0 = int(max(0, pj['rosto']['x'] - 330 * k)) if a.linhas else 0; X1 = int(min(W0, pj['rosto']['x'] + 330 * k)) if a.linhas else W0   # com --linhas, só a faixa da cabeça
    W = X1 - X0; fx = pj['rosto']['x'] - X0   # vídeo de 1080p: recortar só a cabeça economiza ~3x
    micp = os.path.join(P, 'mascaras/mic.png'); mic = cv2.imread(micp, 0).astype(np.float32)[:H, X0:X1] / 255 if os.path.exists(micp) else None
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x_a, x_b = int(max(0, fx - 225 * k)), int(min(W, fx + 225 * k))
    t0 = time.time(); fs = sorted(glob.glob(os.path.join(P, 'mascaras/[0-9]*.png'))); i0, n0 = map(int, a.parte.split('/')); fs = fs[i0::n0]
    for f in fs:
        n = os.path.basename(f)[:-4]
        if not a.refazer and os.path.exists(os.path.join(P, f'cut/{n}.webp')): continue
        I = cv2.imread(os.path.join(P, f'frames/av/{n}.jpg'))[:H, X0:X1].astype(np.float32) / 255
        a0 = cv2.imread(f, 0)[:H, X0:X1].astype(np.float32) / 255
        if mic is not None: a0 = np.maximum(a0, mic)
        b = cv2.morphologyEx((a0 > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        ff = b.copy(); msk = np.zeros((H + 2, W + 2), np.uint8)
        for x in range(0, W, 8):
            if ff[0, x] == 0: cv2.floodFill(ff, msk, (x, 0), 2)
        for y in range(0, H, 8):
            for x in (0, W - 1):
                if ff[y, x] == 0: cv2.floodFill(ff, msk, (x, y), 2)
        a0 = np.maximum(a0, cv2.GaussianBlur((ff == 0).astype(np.float32), (7, 7), 0))   # buraco dentro da pessoa (peito acima do microfone)
        col = a0[:, x_a:x_b] > 0.5; rows = np.nonzero(col.any(1))[0]; top = int(rows[0]) if len(rows) else int(60 * k)
        xs = np.nonzero(col[top:top + int(50 * k)])[1]; cx = x_a + (xs.mean() if len(xs) else (x_b - x_a) / 2)
        justo, largo = 120 * k, 138 * k
        ea = np.where(xx > cx, justo if a.lado_justo == 'direita' else largo, justo if a.lado_justo == 'esquerda' else largo)
        dist = np.sqrt(((xx - cx) / ea) ** 2 + ((yy - (top + 165 * k)) / (185 * k)) ** 2)
        ell = np.maximum(np.clip((1.0 - dist) * 9 + 0.5, 0, 1), np.clip((yy - (top + 250 * k)) / (60 * k), 0, 1))
        a1 = np.clip((a0 * ell - 0.18) / 0.7, 0, 1)
        a1 = cv2.GaussianBlur(a1, (0, 0), 1.1)
        interior = conv_norm(I, (a0 > 0.97).astype(np.float32), 5)
        w = np.clip((a1 - 0.35) / 0.55, 0, 1)[..., None]
        cor = w * I + (1 - w) * interior
        rgba = np.dstack([cor * 255, a1 * 255]).astype(np.uint8)
        if H < H0 or W < W0: full = np.zeros((H0, W0, 4), np.uint8); full[:H, X0:X1] = rgba; rgba = full
        cv2.imwrite(os.path.join(P, f'cut/{n}.webp'), rgba, [cv2.IMWRITE_WEBP_QUALITY, 95])
    print(f'{len(fs)} recortes em {time.time() - t0:.0f}s')

if __name__ == '__main__':
    main()
