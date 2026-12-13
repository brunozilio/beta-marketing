# Caixa do conteúdo (alfa > 24) por quadro de cada sequência Blender -> <pasta_da_sequencia>/bbox.json  ([x0,y0,x1,y1] normalizados, y para baixo)
import sys, json, glob, os
import numpy as np
from PIL import Image
for d in sys.argv[1:]:
    fs = sorted(glob.glob(d + '/[0-9][0-9][0-9][0-9].png')); out = []
    for f in fs:
        a = np.asarray(Image.open(f).getchannel('A')) > 24
        ys, xs = np.where(a)
        out.append([0.5, 0.5, 0.5, 0.5] if len(xs) == 0 else [round(xs.min() / 1080, 4), round(ys.min() / 1080, 4), round((xs.max() + 1) / 1080, 4), round((ys.max() + 1) / 1080, 4)])
    json.dump(out, open(d + '/bbox.json', 'w')); print(d, len(out))
