"""Passo 7 — extrai os quadros que o motor desenha (decodifica na GPU: VideoToolbox no macOS, NVDEC com NVIDIA), a partir de cortes/<nome>_BASE.mp4.
  fr_p/<nome>/%05d.jpg  plate 4:5 grande (1536x1920) para o modo "full" (o motor faz pan suave dentro dele)
  fr_w/<nome>/%05d.jpg  quadro 4:5 aberto (720x900) para os modos card / mini / circle
Uso (na pasta ed/): python extrair_plates.py <cx> [prefixo]
  cx = x (em px da fonte) do CENTRO do rosto do falante na live. Exemplo (1920x1080, falante a direita): 1390.
  Meça num quadro: ffmpeg -ss 60 -i ../src/live.mp4 -frames:v 1 ../sheets/quadro.jpg  e leia a imagem.
Confira depois um quadro de cada pasta: rosto inteiro, sem faixa/logo da live na borda.
"""
import os, shutil, subprocess, sys

HW = ["-hwaccel", "videotoolbox"] if sys.platform == "darwin" else ["-hwaccel", "cuda"] if shutil.which("nvidia-smi") else []

ED = os.getcwd(); P = os.path.dirname(ED)
cx = float(sys.argv[1]); filtro = sys.argv[2] if len(sys.argv) > 2 else ""
procs = []
for f in sorted(os.listdir(os.path.join(P, "cortes"))):
    if not f.endswith("_BASE.mp4") or not f.startswith(filtro):
        continue
    n = f[:-len("_BASE.mp4")]; src = os.path.join(P, "cortes", f)
    iw, ih = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src],
                                     capture_output=True, text=True).stdout.strip().split(","))
    k = ih / 1080
    for pasta, ch, y, sc, sharp in (("fr_p", 1000 * k, 0, "1536:1920", .4), ("fr_w", 950 * k, 28 * k, "720:900", .35)):
        ch = int(round(ch)); cw = int(round(ch * 4 / 5)); x = int(min(max(cx - cw / 2, 0), iw - cw))
        out = os.path.join(ED, pasta, n); os.makedirs(out, exist_ok=True)
        for old in os.listdir(out):
            os.remove(os.path.join(out, old))
        vf = f"crop={cw}:{ch}:{x}:{int(y)},scale={sc}:flags=lanczos,unsharp=5:5:{sharp}"
        procs.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y"] + HW + ["-i", src, "-vf", vf, "-q:v", "3", os.path.join(out, "%05d.jpg")]))
        print(n, pasta, vf)
for p in procs:
    p.wait()
for f in sorted(os.listdir(os.path.join(ED, "fr_p"))):
    print(f, "quadros:", len(os.listdir(os.path.join(ED, "fr_p", f))))
