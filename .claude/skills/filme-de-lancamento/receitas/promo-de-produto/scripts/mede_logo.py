# Acha a palavra da marca nas peças, para travar o logo no mesmo ponto do quadro.
# python mede_logo.py <palavra.png escura sobre branco> --cor 0B2FA8 peca1.jpg peca2.jpg:branco
# Saída: cx, cy e fw (largura da palavra sobre a largura da imagem). Score baixo pede conferência a olho.
import argparse

import cv2
import numpy as np

a = argparse.ArgumentParser()
a.add_argument("palavra")
a.add_argument("--cor", default="0B2FA8")
a.add_argument("pecas", nargs="+")
o = a.parse_args()
t0 = cv2.imread(o.palavra, 0)
t0 = cv2.copyMakeBorder(t0, 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=255)
base = (t0 < 128).astype(np.uint8)
cor = np.array([int(o.cor[i:i + 2], 16) for i in (4, 2, 0)], np.float32)
for item in o.pecas:
    f, _, modo = item.partition(":")
    im = cv2.imread(f)
    h, w = im.shape[:2]
    if modo == "branco":
        m = (im.min(2) > 170).astype(np.uint8)
    else:
        m = (np.linalg.norm(im.astype(np.float32) - cor, axis=2) < 95).astype(np.uint8)
    m = cv2.GaussianBlur(m * 255, (0, 0), 1.2).astype(np.float32) / 255 + np.random.default_rng(1).random(m.shape, dtype=np.float32) * .02
    melhor = (-1, 0, 0, 0)
    for lw in np.geomspace(120, min(w, 2400) * .95, 70):
        k = lw / base.shape[1]
        t = cv2.resize(base * 255, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        if t.shape[0] >= h or t.shape[1] >= w:
            continue
        r = np.nan_to_num(cv2.matchTemplate(m, t, cv2.TM_CCOEFF_NORMED), posinf=0, neginf=0)
        _, v, _, p = cv2.minMaxLoc(r)
        if v > melhor[0]:
            melhor = (v, lw, p[0] + t.shape[1] / 2, p[1] + t.shape[0] / 2)
    v, lw, cx, cy = melhor
    print(f"{f}: score {v:.3f} cx {cx / w:.4f} cy {cy / h:.4f} fw {lw / w:.4f}")
