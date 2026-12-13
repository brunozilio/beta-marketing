# MODELO DE MIXAGEM do filme de referência. Os blocos de `sec` (início, fim, ponto na faixa) são da trilha usada ali:
# ao trocar a música, refaça com scripts/batidas.py da skill. Os tempos de efeito seguem as cenas; depois do GIF somam D.
import json, os, re, subprocess, sys
import numpy as np
SR = 48000
D = 4 * 60 / 88
DUR = 43.62 + D
HAT, EXC, MID = 3, -1, -30
N = int(DUR * SR)
rng = np.random.default_rng(26)

def le(f, ss=0, t=None):
    if not os.path.exists(f):
        sys.exit(f"Falta o arquivo de áudio {f}: ponha a trilha em audio/trilha/ e o kit de efeitos em audio/sfx/ (copie de <receita>/audio/sfx/).")
    a =["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, dtype=np.float32).reshape(-1, 2).copy()
db = lambda v: 10 ** (v / 20)

FULL = le("audio/trilha/trilha_full.wav")
DRUMS = le("audio/trilha/trilha_drums.wav")
SFX = {n: le(f"audio/sfx/{n}.flac") for n in ["glitch1", "glitch2", "impacto1", "impacto2", "sub1", "sub2", "caneta", "clique", "tecla1", "tecla2", "whip1", "whip2", "whip3", "whip4", "whip5"]}

# ---- trilha, por blocos em cima da grade de compasso
sec = [(0.0, .6, 21.22), (.6, 22.42, 21.82), (22.42, 33.33 + D, 98.18), (33.33 + D, 34.69 + D, 32.73), (34.69 + D, 36.05 + D, 12.27, 'sem chimbal'), (36.05 + D, 40.14 + D, 21.82), (40.14 + D, 43.62 + D, 26.245)]
mus = np.zeros((N, 2), np.float32)
XF = int(.006 * SR)
for t0, t1, src, *_ in sec:
    a, n = int(t0 * SR), int((t1 - t0) * SR)
    s = FULL[int(src * SR) - XF: int(src * SR) + n + XF].copy()
    r = np.linspace(0, 1, 2 * XF)[:, None]
    s[:2 * XF] *= r; s[-2 * XF:] *= r[::-1]
    i0 = max(0, a - XF); s = s[i0 - (a - XF):]
    e = min(N, i0 + len(s)); mus[i0:e] += s[:e - i0]
# chimbais da própria trilha em paralelo e brilho por saturação, para o agudo denso medido na referência
hat = np.zeros((N, 2), np.float32)
for t0, t1, src, *r in sec:
    if r: continue
    a, n = int(t0 * SR), int((t1 - t0) * SR)
    d = DRUMS[int(src * SR): int(src * SR) + n]; e = min(N, a + len(d)); hat[a:e] += d[:e - a]
mus[:int(.6 * SR)] *= np.minimum(1, np.linspace(0, 1, int(.6 * SR)) * 1.5)[:, None] * db(-5)

def lowpass_part(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (f / fc) ** 8))[:, None]
    return np.fft.irfft(X, len(x), axis=0).astype(np.float32)
hat = hat - lowpass_part(hat, 3800)
brilho = mus - lowpass_part(mus, 4200)
mus = mus + hat * db(HAT) + (np.tanh(brilho * 6) / 6) * db(EXC)
faixa = lowpass_part(mus, 2600) - lowpass_part(mus, 380)
mus = mus + faixa * (db(3.4) - 1)
low = lowpass_part(mus, 170)
env = np.zeros(N, np.float32)
for a, f, n in [(2.02, 2.30, .03), (6.0, 6.06, .02), (13.05, 13.3, .03), (33.95 + D, 34.69 + D, .1)]:
    i, j = int(a * SR), int(f * SR); env[i:j] = 1
    k = int(n * SR); env[i - k:i] = np.linspace(0, 1, k); env[j:j + k] = np.linspace(1, 0, k)
mus -= low * env[:, None]

def stft_mask(x, fn, t0):
    h, w = 1024, 4096; win = np.hanning(w); out = np.zeros_like(x); nor = np.zeros(len(x)) + 1e-9; f = np.fft.rfftfreq(w, 1 / SR)
    for i in range(0, len(x) - w, h):
        c = (i + w / 2) / SR + t0; m = fn(c, f)
        for ch in range(2):
            out[i:i + w, ch] += np.fft.irfft(np.fft.rfft(x[i:i + w, ch] * win) * m) * win
        nor[i:i + w] += win ** 2
    return out / np.maximum(nor, .25)[:, None]
i0, i1 = int((40.14 + D) * SR), int((43.62 + D) * SR)
pedaco = mus[i0:i1].copy()
def varre(c, f):
    p = np.clip((c - (40.9 + D)) / 2.65, 0, 1); fc = 9000 * (1000 / 9000) ** p
    return (1 / (1 + (f / fc) ** 5)) * (1 - p) ** 1.3
mus[i0:i1] = stft_mask(pedaco, varre, 40.14 + D)[:i1 - i0]
mus[int((43.62 + D) * SR):] = 0
# trilha repete um pedaço de semicolcheia antes do corte, como um GIF
A_, L_ = int(33.823 * SR), int(60 / 88 / 4 * SR)
ped = mus[A_:A_ + L_].copy(); fd = int(.004 * SR); ped[:fd] *= np.linspace(0, 1, fd)[:, None]; ped[-fd:] *= np.linspace(1, 0, fd)[:, None]
for k in (1, 2, 3): mus[A_ + k * L_:A_ + (k + 1) * L_] = ped

# ---- efeitos
bus = np.zeros((N, 2), np.float32)
def coloca(n, t, g=0, pan=0, ss=0, dur=None, vel=1.0, fade=.004):
    x = SFX[n] if isinstance(n, str) else n
    if ss or dur: x = x[int(ss * SR): int((ss + dur) * SR) if dur else None]
    if vel != 1: i = np.arange(0, len(x) - 1, vel); x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
    x = x.copy(); k = min(int(fade * SR), len(x) // 2)
    if k > 1: x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    i = int(t * SR); e = min(N, i + len(x))
    if i >= N: return
    bus[i:e, 0] += x[:e - i, 0] * db(g) * l; bus[i:e, 1] += x[:e - i, 1] * db(g) * r

def ruido(t0, t1, fn, g):
    n = int((t1 - t0) * SR); x = rng.standard_normal((n, 2)).astype(np.float32)
    y = stft_mask(x, fn, t0)[:n]
    i = int(t0 * SR); bus[i:i + len(y)] += y * db(g)

# slam: ruído largo 0,45–0,9, glitch e pancada
def slam(c, f):
    e = np.clip((c - .45) / .15, 0, 1) * np.clip((.92 - c) / .3, 0, 1); return e * ((f > 300) & (f < 11000))
ruido(.42, .95, slam, -13)
coloca("glitch1", .60, -3, ss=1.16, dur=.3); coloca("glitch2", .76, -9, ss=.28, dur=.2, pan=.2)
coloca("impacto2", .60, -7, ss=.05)
coloca("whip4", 1.28, -13, pan=-.2)
for i, p in enumerate([-.6, -.4, .4, .6, .8]): coloca("tecla2", 1.64 + i * .07, -13, pan=p, vel=.72)
coloca("whip3", 2.02, -11, vel=.55, ss=.05)
coloca("whip5", 1.92, -12, pan=.1)
coloca("impacto1", 2.30, -8); coloca("glitch2", 2.30, -8, ss=.3, dur=.24)
def desce(c, f):
    p = np.clip((c - 2.4) / 3.6, 0, 1); fc = 8200 * (2000 / 8200) ** p; return np.exp(-((np.log(f + 1) - np.log(fc)) ** 2) / .16) * np.clip((6.1 - c) / .4, 0, 1) * np.clip((c - 2.35) / .1, 0, 1)
ruido(2.32, 6.1, desce, -22)
coloca("whip5", 3.2, -16, pan=-.2)
coloca("glitch2", 3.72, -13, ss=.3, dur=.3)
# digitação: uma tecla por letra do texto digitado, ritmo de gente
NT = len(json.load(open('captura/ui/tipo.json'))['posicoes']) if os.path.exists('captura/ui/tipo.json') else 37
pos = 3.97; POS = []
for i in range(NT):
    POS.append(pos); pos += (2.03 / NT) * (.62 + rng.random() * .76) + (.05 if i in (4, 9, 12, 17, 20, 27, 35) else 0) * .4
esc = (5.98 - 3.97) / (POS[-1] - 3.97)
for i, p in enumerate(POS): coloca("tecla1" if rng.random() > .4 else "tecla2", 3.97 + (p - 3.97) * esc, -10 - rng.random() * 4, pan=-.15 + i * .007, vel=.92 + rng.random() * .16)
coloca("whip1", 6.0, -11, pan=.2)
coloca("clique", 6.26, -7, pan=.1); coloca("clique", 6.64, -6, pan=.1)
coloca("whip2", 7.08, -14, pan=.3)
coloca("clique", 7.14, -7, pan=.3); coloca("clique", 7.46, -6, pan=.3)
coloca("whip3", 7.72, -6); coloca("whip1", 7.92, -13, vel=.8)
coloca("whip4", 8.86, -16, pan=.5)
coloca("clique", CLICK := 9.48, -2, pan=.3)
coloca("impacto2", 9.48, -9, ss=.04, dur=1.6, fade=.2); coloca("glitch1", 9.5, -7, ss=1.2, dur=.3); coloca("whip5", 9.14, -14)
for i in range(36):
    t = 9.56 + (i / 36) ** 1.5 * .9; coloca("tecla2", t, -19 - 6 * rng.random(), pan=rng.random() * 1.6 - .8, vel=.6 + rng.random() * .5)
coloca("sub2", 10.53, -11)
coloca("whip3", 12.72, -8, vel=.2, ss=.02); coloca("whip5", 12.86, -13)
coloca("whip2", 13.3, -13)
# caneta nos quatro riscos
cortes = [(14.2, .72, 0, -.1), (14.92, .7, 2.05, .1), (15.62, .34, 1.0, .25), (15.96, .34, 2.5, -.1)]
for t, d, ss, p in cortes:
    src = SFX["caneta"][int((2.0 + (ss % 1.0)) * SR): int((2.0 + (ss % 1.0) + d) * SR)]
    coloca(src, t, 1, pan=p, fade=.02)
coloca("glitch2", 16.35, -11, ss=.3, dur=.3); coloca("impacto2", 16.35, -11, ss=.04, dur=.9, fade=.2); coloca("sub2", 16.35, -14)
# logo travado: batida seca em cada corte
for i, k in enumerate([0, 1, 2, 3, 3.5]):
    t = 18.78 + k * (60 / 88); coloca("clique", t, -8, vel=.42, pan=[-.2, .1, -.1, .2, 0][i]); coloca("impacto2", t, -15, ss=.04, dur=.22, fade=.06)
coloca("whip2", 21.45, -12, pan=-.3); coloca("whip1", 23.38, -13, pan=.3)
coloca("whip3", 24.18, -11); coloca("whip3", 24.56, -9, vel=.22, ss=.02, pan=-.3); coloca("whip5", 24.9, -14, pan=.3)
coloca("whip1", 26.9, -11); coloca("glitch1", 26.96, -12, ss=1.2, dur=.2)
coloca("whip4", 27.1, -14, pan=-.5); coloca("whip4", 27.18, -14, pan=.5)
coloca("whip2", 29.63, -12)
# GIF: letras nas semicolcheias, mergulho no I, olhos abrem no tempo forte, parede pipoca de semicolcheia em semicolcheia
def bumbo(f0=150, f1=46, dec=.14, ms=.42):
    n = int(ms * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt / .028); fase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(fase) * np.exp(-tt / dec)
    cl = rng.standard_normal(n) * np.exp(-tt / .0022) * .22
    y = (x + cl) * np.minimum(1, tt / .0006)
    return np.stack([y, y], 1).astype(np.float32)
for i, t in enumerate([29.727, 29.897, 30.068]):
    coloca(bumbo(170, 52, .1), t, -5, fade=.001); coloca("clique", t, -6, vel=.5, pan=[-.45, 0, .45][i])
coloca("whip3", 30.8, -6, vel=.5, ss=.05); coloca("whip5", 30.92, -12)
coloca(bumbo(190, 44, .24, .7), 31.6, -3, fade=.001); coloca("clique", 31.6, -7, vel=.6); coloca("impacto1", 31.6 - .05, -11, dur=1.1, fade=.3)
for i, p in enumerate([.3, -.5, .55, -.2, .6, .15, .25, .5]):
    t = 32.287 + i * 60 / 88 / 4; coloca(bumbo(240, 95, .05, .2), t, -13, pan=p, fade=.001); coloca("clique", t, -8, vel=.46, pan=p); coloca("tecla2", t + .015, -14, pan=p, vel=.8)
coloca("whip1", 34.42, -9, pan=-.3)
# depois do GIF tudo anda quatro batidas
coloca("clique", 32.68 + D, -7)
coloca("whip3", 33.04 + D, -8, vel=.35, ss=.02); coloca("whip4", 33.2 + D, -14, pan=-.5); coloca("whip4", 33.28 + D, -14, pan=.5)
for i in range(8): coloca("tecla1" if i % 3 else "tecla2", 34.73 + D + i * .052 + rng.random() * .012, -9 - rng.random() * 3)
coloca("whip5", 34.5 + D, -18)
coloca("whip5", 34.76 + D, -13, pan=.2)
coloca("impacto2", 36.05 + D, -6, ss=.04, dur=2.2, fade=.2); coloca("glitch2", 36.05 + D, -10, ss=.3, dur=.28); coloca("whip3", 36.0 + D, -8)
for t, p in [(37.07, -.5), (38.09, .5), (39.11, -.5)]: coloca("whip3", t + D, -7, pan=p, vel=.6); coloca("whip4", t + D + .22, -13, pan=-p)
def sobe(c, f):
    p = np.clip((c - 39.74 - D) / .4, 0, 1); return p ** 2 * ((f > 900 * (1 + 4 * p)) & (f < 14000))
ruido(39.72 + D, 40.15 + D, sobe, -14)
# a pancada final fica no clarão do lockup
FIM = 40.14 + D
coloca("sub1", FIM - .1, -3, fade=.002); coloca(bumbo(170, 40, .34, 1.0), FIM, -1, fade=.001); coloca("impacto1", FIM - .1, -6, fade=.002); coloca("glitch1", FIM, -9, ss=1.16, dur=.24); coloca("whip5", FIM - .04, -11)
tn = np.arange(int(2.2 * SR)) / SR
tom = (np.sin(2 * np.pi * 600 * tn) * .6 + np.sin(2 * np.pi * 302 * tn) * .5) * np.exp(-tn * 2.1) * np.minimum(1, tn / .004)
coloca(np.stack([tom, tom], 1).astype(np.float32), FIM, -25)

mix = mus * db(-1.5) + bus
fim = int(.5 * SR); mix[-fim:] *= np.linspace(1, 0, fim)[:, None]

def lufs(x):
    x.astype(np.float32).tofile("audio/_m.f32")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "audio/_m.f32", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?\d+\.\d+) LUFS", r)[-1]); p = float(re.findall(r"Peak:\s+(-?\d+\.\d+) dBFS", r)[-1]); l = float(re.findall(r"LRA:\s+(\d+\.\d+) LU", r)[-1])
    return i, p, l
def limita(x, teto):
    p = np.abs(x).max(1); g = np.minimum(1, teto / (p + 1e-9)); k = int(.004 * SR)
    m = np.lib.stride_tricks.sliding_window_view(np.pad(g, (k, k), "edge"), 2 * k + 1).min(1)
    g2 = np.convolve(m, np.ones(k) / k, "same")
    return x * g2[:, None]
for _ in range(4):
    i, p, l = lufs(mix); print(f"LUFS {i:.1f} TP {p:.1f} LRA {l:.1f}")
    if abs(i + 14) < .15 and p <= -1.0: break
    mix = mix * db(-14 - i); mix = limita(mix, db(-1.6))
i, p, l = lufs(mix); print(f"final LUFS {i:.1f} TP {p:.1f} LRA {l:.1f}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "audio/_m.f32", "-c:a", "pcm_s24le", "audio/mix.wav"], check=True)
print("ok")
