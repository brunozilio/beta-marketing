# Folha de contato: python folha.py <pasta com png> <saida.jpg> [colunas] [largura]
import glob
import os
import sys

from PIL import Image, ImageDraw

d, saida = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
W = int(sys.argv[4]) if len(sys.argv) > 4 else 400
fs = sorted(glob.glob(d + "/*.png"))
H = W * 9 // 16
linhas = (len(fs) + cols - 1) // cols
c = Image.new("RGB", (cols * (W + 4), linhas * (H + 4)), (60, 60, 70))
dr = ImageDraw.Draw(c)
for k, f in enumerate(fs):
    i = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS)
    x, y = k % cols * (W + 4), (k // cols) * (H + 4)
    c.paste(i, (x, y))
    dr.rectangle((x, y, x + 58, y + 16), fill=(0, 0, 0))
    dr.text((x + 3, y + 2), os.path.basename(f)[:-4], fill=(255, 255, 0))
c.save(saida, quality=86)
print(c.size)
