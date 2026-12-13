"""Look que NÃO tinge o neutro (nota do usuário: 'balanço de branco perfeito — equilibra o WB e só depois aplica o LUT').
Passa uma rampa de cinzas pelo look do render_base (LUT parcial + curvas + glow) e mede R,G,B de cada degrau.
Gera curvas de correção por canal (R e B levados ao G) -> cst/look_neutral.json, que o render_base aplica no fim do look.
Uso: python cst/look_neutral.py   (rodar de novo sempre que mudar LOOK_MIX/FIN/GLOW)"""
import json, os, subprocess, sys
import numpy as np
EDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, EDIT); os.chdir(EDIT)
os.environ["LOOK_NEUTRAL_OFF"] = "1"
import render_base as R

N = 33
lv = np.linspace(0.0, 1.0, N)
ramp = np.tile(np.repeat(lv, 1920 // N + 1)[:1920], (1080, 1))
img = (np.stack([ramp] * 3, -1) * 255).round().astype(np.uint8)
fc = R.look("0:v", "o", "t") + ";[o]format=rgb24[out]"
r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-i", "-", "-filter_complex", fc,
                    "-map", "[out]", "-frames:v", "1", "-f", "rawvideo", "-"], input=img.tobytes(), capture_output=True, check=True)
o = np.frombuffer(r.stdout, np.uint8).reshape(1080, 1920, 3).astype(float) / 255
w = 1920 / N
meas = np.array([o[300:780, int(i * w + w * .3):int(i * w + w * .7)].reshape(-1, 3).mean(0) for i in range(N)])  # centro de cada degrau (longe do glow das bordas)

# (notas do usuário: "esverdeado" e depois "o LUT não parece aplicado") o La Crème faz 2 coisas no cinza: esfria o azul (= creme,
# é o caráter do LUT -> fica quase todo) e baixa o vermelho em relação ao verde (= VERDE -> corrigido por inteiro, como o
# "magenta nos meios-tons" da receita do PB Valley)
STRENGTH = {0: 0.5, 2: 0.5}   # PADRÃO APROVADO (vídeo final-, "ficou perfeito"): devolve metade do desvio do LUT ao neutro em R e B

def curve(ch):
    xs, ys = meas[:, ch], meas[:, ch] + STRENGTH[ch] * (meas[:, 1] - meas[:, ch])
    pts = sorted({round(float(x), 4): round(float(y), 4) for x, y in zip(xs, ys)}.items())
    clean = []
    for x, y in pts:                     # monotônico
        if not clean or (x > clean[-1][0] + 0.004 and y >= clean[-1][1]):
            clean.append((x, y))
    if clean[0][0] > 0: clean.insert(0, (0.0, 0.0))
    if clean[-1][0] < 1: clean.append((1.0, max(clean[-1][1], 1.0)))
    return " ".join(f"{x:.4f}/{y:.4f}" for x, y in clean[::2] + ([clean[-1]] if len(clean) % 2 == 0 else []))

out = dict(red=curve(0), blue=curve(2), meas=meas.round(4).tolist())
json.dump(out, open(os.path.join(EDIT, "cst", "look_neutral.json"), "w"), indent=1)
for i in range(0, N, 4):
    print(f"cinza {lv[i]:.2f} -> R {meas[i,0]*255:5.1f} G {meas[i,1]*255:5.1f} B {meas[i,2]*255:5.1f}")
print("ok -> cst/look_neutral.json")
