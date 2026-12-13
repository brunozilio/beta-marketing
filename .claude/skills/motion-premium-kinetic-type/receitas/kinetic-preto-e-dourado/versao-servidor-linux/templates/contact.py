# Folha de contato: python3 contact.py <dir> <saida.jpg> t1 t2 ...  (lê <dir>/f_<t>.png)
import os
import sys
from PIL import Image, ImageDraw, ImageFont

src, out, times = sys.argv[1], sys.argv[2], sys.argv[3:]
TW, TH, COLS, PAD, LAB = 480, 270, 4, 8, 26
rows = (len(times) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * (TW + PAD) + PAD, rows * (TH + LAB + PAD) + PAD + 40), (18, 18, 20))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
except OSError:
    font = big = ImageFont.load_default()
d.text((PAD, 10), "keyframe sheet (local time)", fill=(240, 240, 240), font=big)
for i, t in enumerate(times):
    x = PAD + (i % COLS) * (TW + PAD)
    y = 40 + PAD + (i // COLS) * (TH + LAB + PAD)
    f = os.path.join(src, "f_%s.png" % t)
    if os.path.exists(f):
        im = Image.open(f).convert("RGB")
        im.thumbnail((TW, TH))
        sheet.paste(im, (x, y))
    else:
        d.rectangle([x, y, x + TW, y + TH], outline=(200, 60, 60))
    d.text((x, y + TH + 4), "t = %s s" % t, fill=(200, 200, 200), font=font)
sheet.save(out, quality=88)
print("contact", out, sheet.size)
