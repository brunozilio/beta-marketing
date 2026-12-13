"""Folha de revisão do VÍDEO FINAL: os mesmos instantes do prints.py (um quadro por letreiro e por cena de tela cheia),
tirados do mp4 renderizado (o que vai para o cliente), sem renderizar nada.
uso: SECO=1 python folha_final.py NN [NN ...]  -> proj/<NN>/teste/final_vK.jpg"""
import os, sys, re, glob, io, contextlib, subprocess, importlib.util
import numpy as np, cv2
import base as B
import prints

def folha(n, cols=6):
    vs = glob.glob(os.path.join(B.pasta(n), f"{n:02d}_*_v*.mp4"))
    mp4 = max(vs, key=lambda p: int(re.search(r"_v(\d+)\.mp4$", p).group(1)))
    with contextlib.redirect_stdout(io.StringIO()):
        sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); R = m.montar()
    ts = prints.tempos(R)
    ims = []
    for t in ts:
        q = int(round(t * B.FPS))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"select='eq(n\\,{q})',scale=360:640",
                              "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        im = np.frombuffer(raw, np.uint8).reshape(640, 360, 3).copy() if len(raw) == 360 * 640 * 3 else np.zeros((640, 360, 3), np.uint8)
        cv2.putText(im, f"{t:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
        cv2.putText(im, f"{t:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        ims.append(im)
    vazio = np.zeros_like(ims[0])
    linhas = [np.hstack(ims[k:k + cols] + [vazio] * (cols - len(ims[k:k + cols]))) for k in range(0, len(ims), cols)]
    out = os.path.join(B.pasta(n), "teste", "final_" + re.search(r"_(v\d+)\.mp4$", mp4).group(1) + ".jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cv2.imwrite(out, np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out, flush=True)

if __name__ == "__main__":
    for a in sys.argv[1:]: folha(int(a))
