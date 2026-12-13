"""Corta a folha final (6 colunas de 360x640) em partes de 3x2 quadros (1080x1280) para revisão em resolução cheia.
uso: python folha_partes.py [NN ...]  -> ../proj/_qa/folhas/NN_a.jpg, NN_b.jpg ..."""
import os, sys, glob
import numpy as np, cv2
import base as B

DST = os.path.join(B.MOTION, "proj", "_qa", "folhas")
os.makedirs(DST, exist_ok=True)
for n in [int(a) for a in sys.argv[1:]] or range(1, 19):
    fs = glob.glob(os.path.join(B.pasta(n), "teste", "final_v*.jpg"))
    p = max(fs, key=lambda f: int(os.path.basename(f)[7:-4]))          # folha da versão mais nova
    im = cv2.imread(p)
    qs = []
    for r in range(im.shape[0] // 640):
        for c in range(6):
            q = im[r * 640:(r + 1) * 640, c * 360:(c + 1) * 360]
            if q.mean() > 3: qs.append(q)
    for k in range(0, len(qs), 6):
        parte = qs[k:k + 6] + [np.zeros_like(qs[0])] * (6 - len(qs[k:k + 6]))
        folha = np.vstack([np.hstack(parte[0:3]), np.hstack(parte[3:6])])
        cv2.imwrite(os.path.join(DST, f"{n:02d}_{chr(97 + k // 6)}.jpg"), folha, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(n, len(qs), "quadros")
