# textura da película: quadros REAIS do A-roll do projeto lado a lado, com borda de filme e perfurações (alfa).
# python filme_tex.py <ID> [n=14]  ->  <MEDIA>/<ID>/b3d_tex/filme.png
import sys, os, glob
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', '..', 'scripts')); import sr
from PIL import Image, ImageDraw, ImageFilter
ID = sys.argv[1]; NQ = int(sys.argv[2]) if len(sys.argv) > 2 else 14
fr = sorted(glob.glob(sr.media(ID) + 'aroll/*.jpg'))
pick = [fr[int((k + 0.5) * len(fr) / NQ)] for k in range(NQ)]
CW, FH, M = 300, 480, 74                    # largura da célula, altura do quadro, margem perfurada
FW = 270
img = Image.new('RGBA', (CW * NQ, FH + 2 * M), (14, 12, 16, 245))
d = ImageDraw.Draw(img)
for k, f in enumerate(pick):
    im = Image.open(f).convert('RGB'); im = im.resize((FW, FH), Image.LANCZOS)
    x0 = k * CW + (CW - FW) // 2
    img.paste(im, (x0, M))
    for j in range(4):                       # perfurações
        hx = k * CW + 22 + j * 72
        for y in (20, FH + M + 20):
            d.rounded_rectangle([hx, y, hx + 40, y + 34], radius=7, fill=(0, 0, 0, 0))
    d.text((k * CW + 12, FH + M + 58), '', fill=(200, 160, 80, 255))
img.save(sr.media(ID) + 'b3d_tex/filme.png'); print(img.size)
