# folhas de revisão: 6 colunas, 360x640, legenda com o tempo
import sys, glob, os
from PIL import Image, ImageDraw
d = sys.argv[1]; per = int(sys.argv[2]) if len(sys.argv) > 2 else 12
nome = lambda f: os.path.basename(f)[:-4]
fs = sorted(glob.glob(os.path.join(d, '*.png')), key=lambda f: float(nome(f)))
for n in range(0, len(fs), per):
    part = fs[n:n + per]; cols = 6; w, h = 360, 640; rows = (len(part) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * (h + 28)), (16, 16, 16)); dr = ImageDraw.Draw(S)
    for k, f in enumerate(part):
        im = Image.open(f).convert('RGB').resize((w, h)); x, y = (k % cols) * w, (k // cols) * (h + 28)
        S.paste(im, (x, y + 28)); dr.text((x + 6, y + 6), nome(f) + 's', fill=(255, 230, 0))
    S.save(os.path.join(d, f'folha_{n // per:02d}.jpg'), quality=88)
print('ok', len(fs))
