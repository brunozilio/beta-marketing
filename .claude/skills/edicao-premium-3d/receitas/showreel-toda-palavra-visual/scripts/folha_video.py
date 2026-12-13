# Folhas do MP4 final: 12 quadros por folha (6x2, 360x640), a cada 'passo' quadros entre q0 e q1
import sys, subprocess
from PIL import Image, ImageDraw
import numpy as np
v, out = sys.argv[1], sys.argv[2]; q0, q1, passo = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
sel = f"select='between(n,{q0},{q1 - 1})*not(mod(n-{q0},{passo}))',scale=360:640"
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', sel, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 640, 360, 3)
qs = list(range(q0, q1, passo))[:len(fr)]
cols, per = 6, 12
for p in range(0, len(fr), per):
    part = fr[p:p + per]; rows = (len(part) + cols - 1) // cols
    S = Image.new('RGB', (cols * 360, rows * 668), (16, 16, 16)); d = ImageDraw.Draw(S)
    for k, im in enumerate(part):
        x, y = (k % cols) * 360, (k // cols) * 668
        S.paste(Image.fromarray(im), (x, y + 28)); q = qs[p + k]; d.text((x + 6, y + 6), f'q{q}  {q / 24:.2f}s', fill=(255, 230, 0))
    S.save(f'{out}_{p // per:02d}.jpg', quality=86)
print(len(fr), 'quadros')
