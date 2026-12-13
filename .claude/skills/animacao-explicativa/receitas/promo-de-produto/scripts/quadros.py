# Tira quadros do arquivo final e monta a folha.
# python quadros.py <video.mp4> <pasta_saida> 0.9,1.9,3.0 [colunas] [largura]
import subprocess
import sys
from pathlib import Path

video, pasta, tempos = sys.argv[1], Path(sys.argv[2]), sys.argv[3].split(",")
pasta.mkdir(parents=True, exist_ok=True)
for t in tempos:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", t, "-i", video, "-frames:v", "1", str(pasta / f"{int(float(t) * 100):05d}.png")], check=True)
subprocess.run([sys.executable, str(Path(__file__).with_name("folha.py")), str(pasta), str(pasta) + ".jpg", *sys.argv[4:]], check=True)
