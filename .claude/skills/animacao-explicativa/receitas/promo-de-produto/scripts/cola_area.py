# Traz da imagem editada só uma área para a foto original, igualando a cor em volta. Garante que nada mais mudou.
# python cola_area.py original.jpg editada.jpg x0 y0 x1 y1 saida.jpg [--dx 0 --dy 0]
import argparse

import cv2
import numpy as np

a = argparse.ArgumentParser()
a.add_argument("orig")
a.add_argument("edit")
for n in ("x0", "y0", "x1", "y1"):
    a.add_argument(n, type=int)
a.add_argument("saida")
a.add_argument("--dx", type=int, default=0)
a.add_argument("--dy", type=int, default=0)
o = a.parse_args()
A = cv2.imread(o.orig)
E = cv2.imread(o.edit)
if E.shape != A.shape:
    E = cv2.resize(E, (A.shape[1], A.shape[0]))
Em = cv2.warpAffine(E, np.float32([[1, 0, o.dx], [0, 1, o.dy]]), (A.shape[1], A.shape[0]))
m = np.zeros(A.shape[:2], np.float32)
m[o.y0:o.y1, o.x0:o.x1] = 1
m = cv2.GaussianBlur(m, (0, 0), 3.5)
borda = (cv2.dilate((m > .02).astype(np.uint8), np.ones((9, 9))) > 0) & ~(cv2.erode((m > .98).astype(np.uint8), np.ones((3, 3))) > 0)
ganho = A[borda].mean(0) - Em[borda].mean(0)
R = A.astype(np.float32) * (1 - m[..., None]) + np.clip(Em.astype(np.float32) + ganho, 0, 255) * m[..., None]
cv2.imwrite(o.saida, R.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
print("ok", ganho)
