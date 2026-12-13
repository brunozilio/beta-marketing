"""Render de um short na identidade nova: câmera virtual (motion blur) ou cena de tela cheia + elementos por cima.
uso: python render.py NN quadros t1 t2 ...   -> stills em proj/<NN>/teste/
     python render.py NN video [--workers K]  -> proj/<NN>/video.mp4 (sem áudio; o mix vem depois)"""
import os, sys, importlib, subprocess, argparse
import numpy as np, cv2
import base as B
import ident as I

cv2.setNumThreads(2)
PASSO = 96

def _encoder():
    """VideoToolbox no Mac, NVENC com NVIDIA, libx264 no resto"""
    import shutil
    if sys.platform == "darwin": return ["-c:v", "h264_videotoolbox", "-b:v", "40M"]
    if shutil.which("nvidia-smi"): return ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "14", "-b:v", "0"]
    return ["-c:v", "libx264", "-crf", "14", "-preset", "slow"]

ENC = _encoder()

def roteiro(n):
    sys.path.insert(0, os.path.join(B.MOTION, "roteiros"))
    m = importlib.import_module(f"r{n:02d}"); importlib.reload(m)
    return m.montar()

def cabeca(R, t, src):
    amos = R.cam.amostras(t)
    acc = np.zeros((B.OH, B.OW, 3), np.float32)
    for ts in amos:
        M = R.cam.matriz(ts)
        esc = M[0, 0]                                           # px da fonte por px de saída
        s = src if esc < 1.25 else R._pre(src, esc)
        acc += cv2.warpAffine(s, M, (B.OW, B.OH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                              borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return acc / (255.0 * len(amos))

def quadro(R, i, src):
    t = i / B.FPS
    larg = B.largo(R.n, src)                               # vídeo real no centro + fundo expandido por IA nos lados
    ctx = {"src": src, "face": R.cam.f[min(i, R.cam.N - 1)], "i": i, "base_func": lambda: cabeca(R, t, larg)}
    cena = next((c for c in R.cenas if c.ativo(t)), None)
    img = cena.quadro(t, ctx) if cena else cabeca(R, t, larg)
    if not cena or getattr(cena, "texto_por_cima", False):
        acc = I.camada()
        for el in R.elementos: el.desenhar(acc, t)
        img = I.aplicar(img, acc)
    for fx in R.efeitos: img = fx(img, t)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def preparar(R, n):
    """renderiza os lados A e B de cada transição 3D e roda o Blender (cache por hash dos quadros)"""
    import hashlib, api, cenas as C
    for c in [x for x in R.cenas if isinstance(x, C.Transicao)]:
        da, db = os.path.join(c.dir, "a"), os.path.join(c.dir, "b")
        os.makedirs(da, exist_ok=True); os.makedirs(db, exist_ok=True)
        i0 = int(round(c.t0 * B.FPS))
        todas = list(R.cenas)
        ant = next((x for x in todas if x is not c and x is not c.cena_b and x.t0 - 1e-6 <= c.t0 - 1 / B.FPS < x.t1), None)
        h = hashlib.md5()
        for k, src in enumerate(B.ler(n, i0, c.D)):
            i = i0 + k
            if ant is not None:                                    # lado A: a cena anterior continua
                t1_ant = ant.t1; ant.t1 = c.t1 + 1
                R.cenas = [ant]
                img_a = quadro(R, i, src); ant.t1 = t1_ant
            else:                                                  # lado A: cabeça falante sem a cena B
                R.cenas = [x for x in todas if x is not c and x is not c.cena_b]
                img_a = quadro(R, i, src)
            R.cenas = [c.cena_b] if c.cena_b is not None else []          # sem cena B = volta para a cabeça
            img_b = quadro(R, i, src)
            R.cenas = todas
            cv2.imwrite(os.path.join(da, f"{k + 1:04d}.png"), img_a[..., ::-1])
            cv2.imwrite(os.path.join(db, f"{k + 1:04d}.png"), img_b[..., ::-1])
            h.update(img_a.tobytes()[::97]); h.update(img_b.tobytes()[::97])
        if c.tipo == "chicote":                                    # whip pan 2D com motion blur forte (Python)
            pasta = C.chicote(da, db, os.path.join(c.dir, "chicote"), c.D, lado=c.params.get("lado", 1))
        else:
            pasta = api.blender3d(n, c.tipo, dict({"quadros": c.D, "a": da, "b": db, "chave": h.hexdigest()[:12]}, **c.params),
                                  f"trans{i0}")
        open(os.path.join(c.dir, "pronto.txt"), "w", encoding="utf-8").write(pasta)
        c._arqs = None
        print("transição", i0, "->", pasta, flush=True)

def stills(n, tempos):
    R = roteiro(n)
    preparar(R, n)
    d = os.path.join(B.pasta(n), "teste"); os.makedirs(d, exist_ok=True)
    for t in tempos:
        i = int(round(float(t) * B.FPS))
        src = next(B.ler(n, i, 1))
        out = quadro(R, i, src)
        p = os.path.join(d, f"q_{float(t):06.2f}.jpg")
        cv2.imwrite(p, out[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92]); print(p, flush=True)

def trecho(args):
    n, n0, cnt, saida = args
    R = roteiro(n)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B.OW}x{B.OH}",
                            "-r", "24000/1001", "-i", "-", *ENC, "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
    for k, src in enumerate(B.ler(n, n0, cnt)):
        enc.stdin.write(quadro(R, n0 + k, src).tobytes())
    enc.stdin.close(); enc.wait()
    return saida

def video(n, workers=6):
    from multiprocessing import Pool
    preparar(roteiro(n), n)                            # garante os caches (Blender, roto, transições) antes dos workers
    N = B.n_quadros(n)
    d = os.path.join(B.pasta(n), "trechos"); os.makedirs(d, exist_ok=True)
    jobs = [(n, a, min(PASSO, N - a), os.path.join(d, f"t{a:05d}.mp4")) for a in range(0, N, PASSO)]
    with Pool(workers) as p:
        for s in p.imap_unordered(trecho, jobs): print("ok", os.path.basename(s), flush=True)
    lst = os.path.join(d, "lista.txt")
    open(lst, "w").write("".join(f"file '{os.path.basename(j[3])}'\n" for j in jobs))
    out = os.path.join(B.pasta(n), "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print(out)

def final(n, workers=6, versao=1):
    """vídeo + mix + mux -> proj/<NN>/<NN>_<Nome>_v<k>.mp4 (1080x1920, H.264 alta + AAC 320k)"""
    import mix
    video(n, workers)
    wav = mix.mixar(n)
    nome = os.path.basename(B.pasta(n))
    out = os.path.join(B.pasta(n), f"{nome}_v{versao}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(B.pasta(n), "video.mp4"), "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out], check=True)
    print(out)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("n", type=int); ap.add_argument("modo"); ap.add_argument("tempos", nargs="*")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.modo == "quadros": stills(a.n, a.tempos)
    elif a.modo == "final": final(a.n, a.workers, int(a.tempos[0]) if a.tempos else 1)
    else: video(a.n, a.workers)
