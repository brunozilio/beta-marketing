# Contorno das letras do logo: o risco à mão segue o desenho pesado e o modelo mantém o peso.
# python contorno_letras.py <palavra.png> <saida.json>
import json
import sys

import cv2
import numpy as np

im = cv2.imread(sys.argv[1], 0)
h, w = im.shape
cs, _ = cv2.findContours((im < 128).astype(np.uint8) * 255, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
s = [{"x": float(c[:, 0, 0].min()), "pts": cv2.approxPolyDP(c, 1.1, True)[:, 0, :].astype(float).tolist()} for c in cs if cv2.contourArea(c) >= 40]
s.sort(key=lambda q: q["x"])
json.dump({"w": w, "h": h, "tr": [q["pts"] for q in s]}, open(sys.argv[2], "w"))
print(w, h, len(s))
