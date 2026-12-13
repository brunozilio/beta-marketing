"""Equalização por fonte com o frame APROVADO do PB Valley (C4251 @ 20 s, FX3 S-Log3 −1 stop -> CST DaVinci; referência v8).
Mesma conta do PB Valley: mede os trechos usados no edl.json (convertidos como a base converte: FX3 log -> CST −1 stop;
DJI Rec.709 intocado) e grava cache/color_match.json {fonte: {stops, gains:[r,1,b], sat}}.
Exposição parcial (0,45 do caminho, mantém o clima da cena — noite continua noite), balanço de branco parcial (0,3),
saturação só nos DJI. Uso: python cst/color_match.py"""
import json, os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
EDIT = os.path.dirname(HERE)
edl = json.load(open(os.path.join(EDIT, "edl.json"), encoding="utf-8"))
inv = {r["name"]: r for r in json.load(open(os.path.join(EDIT, "inventory.json"), encoding="utf-8"))}
inv.update(json.load(open(os.path.join(EDIT, "extra_sources.json"), encoding="utf-8")))  # stock (ST_*) também recebe o WB
INTERIOR = {f"C{n}" for n in list(range(4051, 4081)) + list(range(4092, 4097))}  # catálogo visual: lugares fechados
REF = {"ymed": 0.13564743397863374, "rg": 0.847481170133645, "bg": 0.6932489910703993, "chroma": 0.08692248566638268}  # PB Valley C4251@20s
CST = "cst/cst_-1.00.cube"
W, H = 480, 270

use = {}
for it in edl["items"]:
    if it["kind"] == "A":
        for p in it["pieces"]:
            use.setdefault(it["src"], []).append((p["tin"], p["tout"]))
    else:
        use.setdefault(it["src"], []).append((it["tin"], it["tin"] + it["dur"] / it["speed"]))
    for c in it.get("covers", []):
        use.setdefault(c["src"], []).append((c["tin"], c["tin"] + c["n"] / 23.976 / c["speed"]))
use = {k: v for k, v in use.items() if k in inv and inv[k]["dev"] in ("fx3", "drone", "stock")}

def frame(name, t):
    log = inv[name].get("gamma") == "s-log3-cine"
    vf = (f"scale={W}:{H}:in_range=full:in_color_matrix=bt709,format=gbrpf32le,lut3d={CST},format=rgb24" if log
          else f"scale={W}:{H},format=rgb24")
    for tt in (t, max(0, t - 0.7), 0.5):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tt:.2f}", "-i", inv[name]["path"], "-frames:v", "1", "-vf", vf,
                            "-f", "rawvideo", "-"], capture_output=True, cwd=EDIT)
        if len(r.stdout) >= W * H * 3:
            return np.frombuffer(r.stdout, np.uint8)[: W * H * 3].reshape(H, W, 3).astype(np.float64) / 255
    raise RuntimeError(f"{name} @ {t}: {r.stderr[-300:]}")

def stats(img):
    lin = img ** 2.4
    y = lin @ [0.2126, 0.7152, 0.0722]
    mid = (y > 0.03) & (y < 0.6)
    m = lin[mid].mean(0) if mid.sum() > 500 else lin.reshape(-1, 3).mean(0)
    yy = img @ [0.2126, 0.7152, 0.0722]
    # pixels "neutros" (paredes, camisetas, céu): meios-tons com a menor saturação do quadro -> base do WB perfeito
    g = img.reshape(-1, 3); yg = g @ [0.2126, 0.7152, 0.0722]; sat = g.max(1) - g.min(1)
    mm = (yg > 0.35) & (yg < 0.93)                     # brancos/cinzas CLAROS (camiseta, louça, parede clara) = neutro mais confiável
    if mm.sum() < 4000:
        mm = (yg > 0.18) & (yg < 0.93)
    if mm.sum() > 2000:
        sel = g[mm][sat[mm] <= np.percentile(sat[mm], 10)]
        neu, cnt = sel.mean(0), len(sel)
    else:
        neu, cnt = g.mean(0), 1
    h, w = y.shape
    return dict(cnt=float(cnt), nr=float(neu[0]), ng=float(neu[1]), nb=float(neu[2]), ymed=float(np.median(y)), yc=float(np.median(y[int(h * .2):int(h * .85), int(w * .2):int(w * .8)])), rg=float(m[0] / m[1]), bg=float(m[2] / max(m[1], 1e-6)),
                chroma=float(np.mean(np.hypot(img[..., 2] - yy, img[..., 0] - yy))))

def measure(name):
    ts = sorted((a + b) / 2 for a, b in use[name])
    ts = ts[:: max(1, len(ts) // 14)][:14]
    ss = [stats(frame(name, t)) for t in ts]
    r = {k: float(np.median([s[k] for s in ss])) for k in ss[0]}
    wsum = sum(s["cnt"] for s in ss)                     # neutros: média PONDERADA pelos pixels brancos de cada quadro (não mediana)
    for k in ("nr", "ng", "nb"):
        r[k] = sum(s[k] * s["cnt"] for s in ss) / wsum
    return name, r

if __name__ == "__main__":
    with ThreadPoolExecutor(6) as ex:
        meas = dict(ex.map(measure, sorted(use)))
    out = {}
    for n, s in meas.items():
        dji = inv[n]["dev"] == "drone"
        # internas mais escuras: equilibrar a exposição, todas no mesmo fotograma
        # noite = hora local >= 20h (pela hora, não pela data, senão o dia inteiro conta como noite)
        night = inv[n]["dev"] == "fx3" and int((inv[n]["local"] or "T00")[11:13] or 0) >= 20
        # internas (pâtisserie, mercado, igreja por dentro) = exposição pelo sujeito, 80 % do caminho; externas = 45 % do caminho
        interior = n in INTERIOR
        if interior:
            stops = float(np.clip(np.log2(REF["ymed"] / max(s["yc"], 1e-4)) * 0.8, -0.6, 2.0))
        else:
            stops = float(np.clip(np.log2(REF["ymed"] / max(s["ymed"], 1e-4)) * 0.45, -0.6, 1.0 if night else 0.8))
        k = 0.15 if night else 0.45                                  # WB mais neutro no dia (tira o laranja das lâmpadas internas)
        # WB COMPLETO pelos pixels neutros (temperatura + tint), no domínio gamma
        # os ganhos do render_base são aplicados no linear^(1/2.4) -> converter: ganho_linear = ganho_gamma ** 2.4
        gr_g, gb_g = s["ng"] / max(s["nr"], 1e-4), s["ng"] / max(s["nb"], 1e-4)
        gains = [float(np.clip(gr_g ** 2.4, 0.6, 1.6)), 1.0, float(np.clip(gb_g ** 2.4, 0.6, 1.6))]
        sat = float(np.clip((REF["chroma"] / max(s["chroma"], 1e-4)) ** 0.7, 0.75, 1.1)) if dji else 1.0
        if inv[n]["dev"] == "stock":                       # stock: exposição/saturação fixas (já vem tratado), só o WB neutro
            stops, sat = -0.2, 0.66
        out[n] = dict(stops=round(stops, 2), gains=[round(g, 3) for g in gains], sat=round(sat, 3),
                      ymed=round(s["ymed"], 4), rg=round(s["rg"], 3), bg=round(s["bg"], 3))
    json.dump(dict(reference=REF, sources=out), open(os.path.join(EDIT, "cache", "color_match.json"), "w"), indent=1)
    for n, v in out.items():
        print(f"{n[-14:]:>14} stops {v['stops']:+.2f} gains {v['gains']} sat {v['sat']} ymed {v['ymed']}")
