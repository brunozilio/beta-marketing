"""Folha extra do mp4 final (06/10): cada lock-up de B-roll/Seq COMPLETO (todas as linhas já entraram) e cada tela 3D
no fim (letras assentadas) — a folha_final só pega o meio das cenas de B-roll. Partes 3x2 de 360x640.
uso: python folha_extra.py [NN ...]  -> ../proj/_qa/folhas_extra/NN_a.jpg ..."""
import os, sys, re, io, glob, contextlib, subprocess, importlib.util
import numpy as np, cv2
import base as B
import x as G
import cenas as C

DST = os.path.join(B.MOTION, "proj", "_qa", "folhas_extra")
os.makedirs(DST, exist_ok=True)

def montar(n):
    with contextlib.redirect_stdout(io.StringIO()):
        sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.montar()

def quadro(mp4, t):
    q = int(round(t * B.FPS))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"select='eq(n\\,{q})',scale=360:640",
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    im = np.frombuffer(raw, np.uint8).reshape(640, 360, 3).copy() if len(raw) == 360 * 640 * 3 else np.zeros((640, 360, 3), np.uint8)
    cv2.putText(im, f"{t:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
    cv2.putText(im, f"{t:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    return im

for n in [int(a) for a in sys.argv[1:]] or range(1, 19):
    R = montar(n)
    dur = B.n_quadros(n) / B.FPS
    mp4 = max(glob.glob(os.path.join(B.pasta(n), f"{n:02d}_*_v*.mp4")), key=lambda p: int(re.search(r"_v(\d+)\.mp4$", p).group(1)))
    ts = []
    for c in R.cenas:
        if isinstance(c, C.Transicao): continue
        els = [e for e in (getattr(c, "elementos", []) or []) if isinstance(e, G.Letreiro)]
        grupos = {}
        for e in els: grupos.setdefault(round(min(e.t1, dur), 2), []).append(e)
        for t1, g in grupos.items():
            ts.append(min(max(e.t0 for e in g) + 0.35, t1 - 0.08))
        if type(c).__name__ == "Azul": ts.append(min(c.t1, dur) - 0.1)
    ts = sorted(set(round(t, 2) for t in ts if 0 <= t < dur - 0.04))
    qs = [quadro(mp4, t) for t in ts]
    for k in range(0, len(qs), 6):
        parte = qs[k:k + 6] + [np.zeros_like(qs[0])] * (6 - len(qs[k:k + 6]))
        cv2.imwrite(os.path.join(DST, f"{n:02d}_{chr(97 + k // 6)}.jpg"),
                    np.vstack([np.hstack(parte[0:3]), np.hstack(parte[3:6])]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(n, len(qs), "quadros", flush=True)
