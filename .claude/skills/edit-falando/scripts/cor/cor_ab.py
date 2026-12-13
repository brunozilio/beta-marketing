"""Prints de cor em 3 colunas (pedido do usuário: equilibrar o WB ANTES do LUT e mandar os prints antes de renderizar):
ANTES (base atual, look v1) | SÓ WB (CST + exposição + balanço de branco, sem look) | FINAL (WB + look neutro).
Em cada coluna mede o tint dos pixels neutros (meios-tons menos saturados): R-G e B-G em 0–255 (perfeito = 0).
uso: python cst/cor_ab.py C4033:20 C4064:3 ...  -> verify/cor_v3/<clip>_<t>.jpg + _review.jpg + tint.txt"""
import os, sys, subprocess
import numpy as np
EDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, EDIT); sys.path.insert(0, os.path.join(EDIT, "final")); os.chdir(EDIT)
import render_base as R
import anchors
from PIL import Image, ImageDraw, ImageFont

out = os.path.join(EDIT, "verify", "cor_v3"); os.makedirs(out, exist_ok=True)
def _acervo_fontes():
    if os.environ.get("ACERVO"): return os.path.join(os.environ["ACERVO"], "fontes")
    d = os.path.dirname(os.path.abspath(__file__))
    while os.path.dirname(d) != d and not os.path.isdir(os.path.join(d, ".claude")): d = os.path.dirname(d)
    return os.path.join(d, "acervo", "fontes")
# Arial Bold; sem ela, Liberation Sans Bold do acervo (mesmas medidas)
_FONTES = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", os.path.join(_acervo_fontes(), "LiberationSans-Bold.ttf"),
           os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arialbd.ttf"),
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FONT = next((ImageFont.truetype(f_, 26) for f_ in _FONTES if os.path.exists(f_)), None) or ImageFont.load_default()
LOOK = R.look

def tint(im):
    a = np.asarray(im.convert("RGB"), float).reshape(-1, 3); y = a @ [.2126, .7152, .0722]; s = a.max(1) - a.min(1)
    m = (y > 45) & (y < 230); sel = a[m][s[m] <= np.percentile(s[m], 15)] if m.sum() > 2000 else a
    v = sel.mean(0); return v[0] - v[1], v[2] - v[1]

def grab(name, t, dst, look=True):
    R.look = LOOK if look else (lambda inp, o, tt: f"[{inp}]null[{o}]")
    fc = R.vclip("0:v", name, 0.0, 1, 1.0, "v"); R.look = LOOK
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-noautorotate"] if R.inv[name].get("noautorotate") else []), "-ss", f"{t}",
                    "-i", R.inv[name]["path"], "-filter_complex", fc, "-map", "[v]", "-frames:v", "1", "-q:v", "2", dst], check=True)

rows, log = [], []
for a in sys.argv[1:]:
    name, t = a.split(":"); t = float(t)
    fs = [os.path.join(out, f"_{name}_{t:g}_{k}.jpg") for k in ("antes", "wb", "final")]
    try:
        to = anchors.out(name, t)
    except Exception:
        try:
            to = anchors.out(name, t, hook=True)
        except Exception:
            to = None
    if to is not None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{to:.3f}", "-i", "base_montagem.mov", "-frames:v", "1", "-q:v", "2", fs[0]], check=True)
    grab(name, t, fs[1], look=False); grab(name, t, fs[2], look=True)
    g = Image.new("RGB", (1920, 360)); line = f"{name}:{t:g}"
    for i, (f, lab) in enumerate(zip(fs, ["ANTES", "SO WB", "FINAL"])):
        im = Image.open(f) if os.path.exists(f) else Image.new("RGB", (1920, 1080), (30, 30, 30))
        rg, bg = tint(im); line += f" | {lab}: R-G {rg:+5.1f} B-G {bg:+5.1f}"
        im = im.resize((640, 360)); d = ImageDraw.Draw(im)
        d.rectangle([8, 8, 420, 44], fill=(0, 0, 0)); d.text((16, 11), f"{lab} · {name}  R-G {rg:+.0f} B-G {bg:+.0f}", font=FONT, fill=(255, 226, 52))
        g.paste(im, (i * 640, 0))
    g.save(os.path.join(out, f"{name}_{t:g}.jpg"), quality=88); rows.append(g); log.append(line)
    for f in fs:
        if os.path.exists(f): os.remove(f)
G = Image.new("RGB", (1920, 360 * len(rows)))
for i, g in enumerate(rows):
    G.paste(g, (0, 360 * i))
G.save(os.path.join(out, "_review.jpg"), quality=84)
open(os.path.join(out, "tint.txt"), "w").write("\n".join(log))
print("\n".join(log))
