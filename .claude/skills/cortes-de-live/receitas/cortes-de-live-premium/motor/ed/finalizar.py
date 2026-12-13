"""Monta o final (video do motor + mix) e faz o QA tecnico.
Uso (na pasta ed/): python finalizar.py <S> "../entrega/final/<Cliente>_Short_01_Uncle_Sam_401k.mp4"
QA impresso: duracao, LUFS integrado e true peak (alvo -14 / <= -1,0), quadros pretos (alvo 0),
e uma prancha de 6 quadros em cap/<S>_final.jpg para LER.
"""
import os, re, shutil, subprocess, sys

if sys.platform == "darwin":
    VENC = ["-c:v", "h264_videotoolbox", "-b:v", "20M"]
elif shutil.which("nvidia-smi"):
    VENC = ["-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", "18", "-b:v", "14M", "-maxrate", "20M", "-bufsize", "28M"]
else:
    VENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "16"]

S, o = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(os.path.abspath(o)), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"out/{S}_video.mp4", "-i", f"out/{S}_mix.wav", "-map", "0:v", "-map", "1:a"] + VENC + [
                "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", o], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", o], capture_output=True, text=True).stdout)
eb = subprocess.run(["ffmpeg", "-hide_banner", "-i", o, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)[-1]; TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)[-1]
bd = subprocess.run(["ffmpeg", "-hide_banner", "-i", o, "-vf", "blackdetect=d=0.03:pix_th=0.05", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
pretos = bd.count("black_start")
print(f"{o}\n  duracao {dur:.2f}s | {I} LUFS | true peak {TP} dBFS | quadros pretos: {pretos}")
ts = [dur * k / 6 + 0.5 for k in range(6)]
fil = "".join(f"[{i}:v]scale=300:533[v{i}];" for i in range(6)) + "".join(f"[v{i}]" for i in range(6)) + "hstack=inputs=6"
cmd = ["ffmpeg", "-v", "error", "-y"]
for t in ts:
    cmd += ["-ss", f"{t:.2f}", "-i", o]
subprocess.run(cmd + ["-filter_complex", fil, "-frames:v", "1", f"cap/{S}_final.jpg"], check=True)
print(f"  prancha: ed/cap/{S}_final.jpg ({', '.join(f'{t:.1f}s' for t in ts)})")
