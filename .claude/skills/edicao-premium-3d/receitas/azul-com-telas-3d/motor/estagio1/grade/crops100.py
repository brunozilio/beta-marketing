"""100% face crops from the 4K frames: base + options, per setup."""
import json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from common import *
import look
def _pastas_fontes():
    """ACERVO/fontes (ou acervo/fontes na raiz do projeto, a pasta com .claude), pastas do Mac e por fim a do Windows"""
    import os
    from pathlib import Path
    ps = []
    if os.environ.get("ACERVO"): ps.append(Path(os.environ["ACERVO"]) / "fontes")
    for p in Path(__file__).resolve().parents:
        if (p / ".claude").is_dir(): ps.append(p / "acervo" / "fontes"); break
    ps += [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"),
           Path("/System/Library/Fonts/Supplemental"), Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"]
    return [p for p in ps if p.is_dir()]

# Segoe UI só existe no Windows; fora dele usa a Inter (variável) do acervo no peso equivalente
_SEGOE = {"segoeui.ttf": "Regular", "segoeuib.ttf": "Bold", "seguisb.ttf": "SemiBold", "segoeuil.ttf": "Light"}

def _fonte(nome, px):
    for d in _pastas_fontes():
        if (d / nome).exists(): return ImageFont.truetype(str(d / nome), px)
    if nome in _SEGOE:
        for d in _pastas_fontes():
            if (d / "Inter.ttf").exists():
                f = ImageFont.truetype(str(d / "Inter.ttf"), px); f.set_variation_by_name(_SEGOE[nome]); return f
    raise SystemExit(f"Fonte {nome} não encontrada: coloque-a em acervo/fontes ou defina ACERVO")

cal = json.load(open("cal.json"))
F = _fonte("segoeuib.ttf", 26)
rows = []
for p, setup in (("../frames/full_FX3_9046.png", "couch_beige"), ("../frames/full_FX3_9063.png", "counter_pink")):
    full = load(p); sm = cv2.resize(full, (full.shape[1] // 4, full.shape[0] // 4), interpolation=cv2.INTER_AREA)
    ys, xs = np.nonzero(face_mask(cst(sm))); cx, cy = int(xs.mean() * 4), int(ys.mean() * 4)
    rows.append((p, setup, (cx - 300, cy - 420, cx + 300, cy + 380)))
    print(p, cx, cy)
W = 540; out = []
for p, setup, (x0, y0, x1, y1) in rows:
    P = load(p)[y0:y1, x0:x1]
    cells = [("Base 709 corrigida", look.base(P, setup))] + [(look.LABEL[k].split(" + ")[0] + (" +" if " + " in look.LABEL[k] else ""), look.apply(P, setup, n, cal[setup])) for k, n in look.OPTIONS.items()]
    row = []
    for t, D in cells:
        im = Image.fromarray((np.clip(D, 0, 1) * 255 + .5).astype(np.uint8))
        c = Image.new("RGB", (im.width, im.height + 44), (18, 18, 18)); c.paste(im, (0, 44))
        ImageDraw.Draw(c).text((10, 6), t, font=F, fill=(240, 240, 240)); row.append(c)
    out.append(row)
w = sum(c.width for c in out[0]) + 8 * 4; h = sum(r[0].height for r in out) + 8
S = Image.new("RGB", (w, h)); y = 0
for r in out:
    x = 0
    for c in r: S.paste(c, (x, y)); x += c.width + 8
    y += r[0].height + 8
S.save("prints/03_rosto_100pct.jpg", quality=92); print(S.size)
