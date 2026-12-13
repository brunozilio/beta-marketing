"""Prints for the user: 1) conversion (LOG | CST | corrected), 2) looks at 20% on the corrected base."""
import json, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from common import *
import look

ROWS = [("FX3_9048_0.35", "couch_beige", "Sofá · bege"), ("FX3_9054_0.35", "couch_pink", "Sofá · rosa (9054)"),
        ("FX3_9062_0.35", "counter_pink", "Bancada · rosa")]
CW, CH = 432, 768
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

F = _fonte("segoeuib.ttf", 19)
F2 = _fonte("segoeui.ttf", 16)
os.makedirs("prints", exist_ok=True)

def cell(D, title, sub=""):
    im = Image.fromarray((np.clip(cv2.resize(D, (CW, CH), interpolation=cv2.INTER_AREA), 0, 1) * 255 + .5).astype(np.uint8))
    canvas = Image.new("RGB", (CW, CH + 58), (18, 18, 18)); canvas.paste(im, (0, 58))
    d = ImageDraw.Draw(canvas); d.text((10, 6), title, font=F, fill=(240, 240, 240)); d.text((10, 32), sub, font=F2, fill=(170, 170, 170))
    return canvas

def sheet(rows, path, gap=8):
    w = sum(c.width for c in rows[0]) + gap * (len(rows[0]) - 1); h = sum(r[0].height for r in rows) + gap * (len(rows) - 1)
    S = Image.new("RGB", (w, h), (0, 0, 0)); y = 0
    for r in rows:
        x = 0
        for c in r:
            S.paste(c, (x, y)); x += c.width + gap
        y += r[0].height + gap
    S.save(path, quality=92)

cal_all = {}
r1, r2 = [], []
for name, setup, lab in ROWS:
    P = load(f"src/{name}.png")
    raw = P.copy()
    D0 = cst(P)
    m = face_mask(D0)
    D1 = look.base(P, setup)
    cal = look.calibrate(P, m, setup); cal_all[setup] = cal
    f = lambda D: f"rosto {np.median(luma(D[m])):.0%}"
    r1.append([cell(raw, f"{lab} · LOG original", "S-Log3 como gravado"),
               cell(D0, "Rec.709 (CST DaVinci)", f"conversão técnica · {f(D0)}"),
               cell(D1, f"Rec.709 corrigido ({look.STOPS[setup]:+.1f} stop)", f"exposição no log · {f(D1)}")])
    row = [cell(D1, "Base 709 corrigida", f(D1))]
    for k, nodes in look.OPTIONS.items():
        X = look.apply(P, setup, nodes, cal)
        t, *rest = look.LABEL[k].split(" + ")
        row.append(cell(X, t, " + ".join(["+ " + r for r in rest] + [f(X)]).replace("+ " + f(X), f(X)) if rest else f(X)))
    r2.append(row)
    print(name, setup, cal)
sheet(r1, "prints/01_conversao_709.jpg")
sheet(r2, "prints/02_looks_20pct.jpg")
json.dump(cal_all, open("cal.json", "w"), indent=1)
