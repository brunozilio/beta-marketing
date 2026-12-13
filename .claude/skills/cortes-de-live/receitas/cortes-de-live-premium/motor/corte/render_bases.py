"""Renderiza as bases (16:9, sem edicao) a partir de cortes.json.
Cada pedaco e cortado em QUADRO EXATO (N = round(dur*30)) e o audio em amostra exata
(N*1600 a 48 kHz), com fade de 10 ms nas pontas para nao estalar.
Pausa = ultimo quadro do gancho congelado (duracao de PAUSA) + room tone real do mesmo microfone.
Uso (na pasta do projeto): python render_bases.py [prefixo_do_short]   -> cortes/<nome>_BASE.mp4
Encoder pela maquina: VideoToolbox no macOS, NVENC com GPU NVIDIA, senao libx264; quadro e amostra conferidos por assert.
"""
import json, os, shutil, subprocess, sys
D = os.environ.get("PROJ", os.getcwd()).replace("\\", "/")
SRC = D + "/src/live.mp4"
FPS, SR = 30, 48000
SPF = SR // FPS  # 1600 amostras por quadro
FADE = 0.010
plano = json.load(open(D + "/cortes.json", encoding="utf8"))
if sys.platform == "darwin":
    VENC = ["-c:v", "h264_videotoolbox", "-b:v", "40M", "-pix_fmt", "yuv420p"]
elif shutil.which("nvidia-smi"):
    VENC = ["-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "16", "-b:v", "0", "-pix_fmt", "yuv420p"]
else:
    VENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p"]

def ff(args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)

def frames(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())

def amostras(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration_ts",
                          "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return int(out)

def peca(a, b, out):
    n = round((b - a) * FPS)
    d = n / FPS
    af = (f"aresample={SR},apad,atrim=end_sample={n * SPF},"
          f"afade=t=in:d={FADE},afade=t=out:st={d - FADE:.4f}:d={FADE}")
    ff(["-ss", f"{a:.4f}", "-i", SRC, "-frames:v", str(n), "-af", af, "-r", str(FPS)] + VENC +
       ["-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", out])
    return n

def pausa(t_ultimo, out, ROOM):
    n = round((ROOM[1] - ROOM[0]) * FPS)
    d = n / FPS
    ff(["-ss", f"{t_ultimo:.4f}", "-i", SRC, "-ss", f"{ROOM[0]:.4f}", "-i", SRC,
        "-filter_complex", f"[0:v]trim=end_frame=1,loop=loop={n - 1}:size=1:start=0,setpts=N/{FPS}/TB[v];"
                           f"[1:a]aresample={SR},apad,atrim=end_sample={n * SPF},afade=t=in:d=0.03,"
                           f"afade=t=out:st={d - 0.03:.4f}:d=0.03[a]",
        "-map", "[v]", "-map", "[a]", "-frames:v", str(n), "-r", str(FPS)] + VENC +
       ["-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", out])
    return n

filtro = sys.argv[1] if len(sys.argv) > 1 else ""
os.makedirs(D + "/cortes", exist_ok=True)
for nome, p in plano.items():
    if filtro and not nome.startswith(filtro):
        continue
    ROOM = tuple(p["pausa"][0])
    pasta = f"{D}/tmp/{nome}"
    os.makedirs(pasta, exist_ok=True)
    itens = [("h", a, b) for a, b in p["hook"]] + [("p", None, None)] + [("c", a, b) for a, b in p["conteudo"]]
    lista, total_n = [], 0
    for i, (tipo, a, b) in enumerate(itens):
        out = f"{pasta}/{i:03d}.mov"
        if tipo == "p":
            ult = p["hook"][-1][1] - 1 / FPS
            n = pausa(ult, out, ROOM)
        else:
            n = peca(a, b, out)
        fn, sa = frames(out), amostras(out)
        assert fn == n, f"{out}: {fn} quadros, esperado {n}"
        assert sa == n * SPF, f"{out}: {sa} amostras, esperado {n * SPF}"
        total_n += n
        lista.append(f"file '{out}'")
    open(f"{pasta}/lista.txt", "w").write("\n".join(lista))
    final = f"{D}/cortes/{nome}_BASE.mp4"
    ff(["-f", "concat", "-safe", "0", "-i", f"{pasta}/lista.txt", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
        "-movflags", "+faststart", final])
    fn = frames(final)
    print(f"{nome}: {len(itens)} itens, {total_n} quadros esperados, {fn} no final ({fn / FPS:.2f} s) -> {final}")
    assert fn == total_n
