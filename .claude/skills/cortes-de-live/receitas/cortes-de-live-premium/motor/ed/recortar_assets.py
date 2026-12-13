"""Recorta o fundo dos objetos gerados no Muse (rembg BiRefNet na GPU) -> assets/<nome>_cut.png.
Uso (na pasta ed/): python recortar_assets.py assets/ampulheta.webp assets/moedas.webp ...
Depois CONFIRA a prancha cap/_recortes.jpg: o BiRefNet come vidro/aba transparente (a cartola do Jack).
Nesses casos use --cor (recorte pela cor do fundo liso do Muse) no arquivo problematico.
"""
import os, sys
import numpy as np
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
por_cor = "--cor" in sys.argv
os.makedirs("cap", exist_ok=True)
outs = []
if not por_cor:
    from rembg import remove, new_session
    import onnxruntime as ort
    s = new_session("birefnet-general", providers=[p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()])
for src in args:
    n = os.path.splitext(os.path.basename(src))[0]
    im = Image.open(src).convert("RGB")
    if por_cor:  # fundo liso: alfa pela distancia da cor dos cantos, com des-mistura da borda
        a0 = np.asarray(im).astype(np.float32)
        corner = np.median(np.concatenate([a0[:40, :40].reshape(-1, 3), a0[:40, -40:].reshape(-1, 3),
                                           a0[-40:, :40].reshape(-1, 3), a0[-40:, -40:].reshape(-1, 3)]), axis=0)
        d = np.sqrt(((a0 - corner) ** 2).sum(-1)); al = np.clip((d - 8) / (34 - 8), 0, 1); a3 = al[..., None]
        rgb = np.clip(np.where(a3 > .01, (a0 - corner * (1 - a3)) / np.maximum(a3, 1e-3), 0), 0, 255)
        out = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA")
    else:
        out = remove(im, session=s, post_process_mask=True)
    a = np.asarray(out)[..., 3]; ys, xs = np.where(a > 8); p = 12
    out = out.crop((max(xs.min() - p, 0), max(ys.min() - p, 0), xs.max() + p, ys.max() + p))
    dst = f"assets/{n}_cut.png"; out.save(dst); outs.append(dst); print(dst, out.size)
bg = Image.new("RGB", (330 * len(outs), 360), (232, 236, 242))
for i, f in enumerate(outs):
    t = Image.open(f); t.thumbnail((310, 340)); bg.paste(t, (i * 330 + 10, 10), t)
bg.save("cap/_recortes.jpg", quality=88); print("prancha: cap/_recortes.jpg")
