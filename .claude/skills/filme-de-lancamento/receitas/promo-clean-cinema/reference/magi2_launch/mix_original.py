#!/usr/bin/env python3
# Mixagem do promo MAGI-2: VO + trilha (bed, pulso, acorde final) + SFX gerados, tudo posicionado no quadro.
import numpy as np, librosa, soundfile as sf, os, scipy.signal as sg

ROOT = os.path.dirname(os.path.abspath(__file__)); A = f"{ROOT}/audio"
SR = 48000; DUR = 54.40; N = int(DUR * SR)
mix = np.zeros((2, N), np.float32)
vo_bus = np.zeros((2, N), np.float32); mus_bus = np.zeros((2, N), np.float32); sfx_bus = np.zeros((2, N), np.float32)

_cache = {}
def load(path):
    if path not in _cache:
        y, _ = librosa.load(path, sr=SR, mono=False)
        if y.ndim == 1: y = np.stack([y, y])
        _cache[path] = y.astype(np.float32)
    return _cache[path]

def db(x): return 10 ** (x / 20)

def put(bus, y, t, gain_db=0.0, pan=0.0, fade_in=0.0, fade_out=0.0, length=None, rate=1.0, rev=False):
    if rev: y = y[:, ::-1]
    if rate != 1.0:
        y = np.stack([librosa.resample(c, orig_sr=SR, target_sr=int(SR / rate)) for c in y])
    if length: y = y[:, :int(length * SR)]
    y = y.copy()
    if fade_in > 0:
        k = min(y.shape[1], int(fade_in * SR)); y[:, :k] *= np.linspace(0, 1, k)
    if fade_out > 0:
        k = min(y.shape[1], int(fade_out * SR)); y[:, -k:] *= np.linspace(1, 0, k)
    g = db(gain_db); l = g * min(1, 1 - pan); r = g * min(1, 1 + pan)
    i0 = int(t * SR); i1 = min(N, i0 + y.shape[1])
    if i1 <= i0: return
    bus[0, i0:i1] += y[0, :i1 - i0] * l; bus[1, i0:i1] += y[1, :i1 - i0] * r

def sfx(name, t, g=0.0, **kw): put(sfx_bus, load(f"{A}/sfx/{name}.mp3"), t, g, **kw)

# ---------------------------------------------------------------- VO
VSTART = [0.30, 3.25, 8.95, 13.05, 16.40, 18.05, 19.75, 27.25, 32.30, 37.50, 43.30, 48.60]
for i, t in enumerate(VSTART):
    put(vo_bus, load(f"{A}/vo_proc/p{i:02d}.wav"), t, 0.0)

# leve EQ de presença + compressão suave na voz
def vo_process(x):
    b, a = sg.butter(2, 90 / (SR / 2), "high"); x = sg.lfilter(b, a, x, axis=1)
    env = np.abs(x).max(axis=0); env = sg.lfilter([0.002], [1, -0.998], env)
    gain = np.where(env > 0.25, (0.25 / np.maximum(env, 1e-6)) ** 0.35, 1.0)
    return (x * gain).astype(np.float32)
vo_bus = vo_process(vo_bus)

# ---------------------------------------------------------------- trilha
bed = load(f"{A}/music/bed.mp3"); pulse = load(f"{A}/music/pulse.mp3"); resolve = load(f"{A}/music/resolve.mp3")
put(mus_bus, bed, 0.0, -9.0, fade_in=0.4, length=46.6, fade_out=1.1)
put(mus_bus, pulse, 18.04, -14.0, fade_in=0.6, length=19.0, fade_out=1.5)
put(mus_bus, resolve, 45.62, -5.0, fade_in=0.08, length=DUR - 45.62)

# "respiração presa": a trilha cai quase a zero em "Até agora." e volta no MAGI-2
env = np.ones(N, np.float32)
def ramp(t0, t1, v0, v1):
    i0, i1 = int(t0 * SR), int(t1 * SR); env[i0:i1] = np.linspace(v0, v1, i1 - i0)
ramp(15.70, 16.10, 1.0, 0.12); env[int(16.10 * SR):int(18.00 * SR)] = 0.12; ramp(18.00, 18.05, 0.12, 1.0)
ramp(54.00, DUR, 1.0, 0.0)
mus_bus *= env

# ducking da trilha pela voz (-4,5 dB, ataque 30 ms, soltura 350 ms)
vo_env = np.abs(vo_bus).max(axis=0)
att = np.exp(-1 / (0.03 * SR)); rel = np.exp(-1 / (0.35 * SR))
duck = np.zeros(N, np.float32); g = 0.0
key = (vo_env > 0.02).astype(np.float32)
for i in range(0, N, 64):
    k = key[i:i + 64].max(); c = att if k > g else rel
    g = c * g + (1 - c) * k; duck[i:i + 64] = g
mus_bus *= (1 - duck * (1 - db(-4.5)))

# ---------------------------------------------------------------- SFX (tempos = eventos da montagem)
# abertura: datilografia "Fazer cinema"
for k in range(12): sfx("type_a" if k % 2 == 0 else "type_b", 0.18 + k * 0.045, -17, pan=(k - 6) * 0.02)
sfx("riser", 0.10, -20, length=0.66, fade_out=0.05)
sfx("flash", 0.76, -8); sfx("click_a", 0.76, -10)
sfx("projector", 0.80, -15, length=0.30, fade_out=0.1)
sfx("boom_a", 1.00, -5)
sfx("crowd_set", 1.08, -19, length=0.44, fade_out=0.08)
sfx("click_b", 1.52, -12)
sfx("theater_hum", 1.52, -20, length=1.3, fade_out=0.1)
sfx("whoosh", 2.50, -14, length=0.3)
sfx("boom_b", 2.80, -4); sfx("flash", 2.80, -10)
sfx("flash", 3.00, -9); sfx("whoosh", 3.06, -10)
sfx("crowd_set", 3.16, -17, length=1.64, fade_out=0.2)
sfx("flash", 4.80, -9); sfx("clapper", 4.86, -8)
sfx("projector", 5.08, -14, length=1.32, fade_out=0.15)
sfx("flash", 6.40, -9); sfx("click_a", 6.40, -12)
sfx("pen", 6.46, -13, length=2.2, fade_out=0.3)
sfx("boom_c", 7.40, -8); sfx("click_b", 7.40, -10)
sfx("flash", 8.70, -8); sfx("boom_a", 8.72, -6)
for k, tt in enumerate([9.96, 10.08, 10.20, 10.32, 10.44]): sfx("click_a" if k % 2 else "click_b", tt, -11, pan=(-0.3 + k * 0.15))
sfx("click_a", 10.44, -12)
sfx("whoosh", 10.52, -13, length=0.4)
sfx("wind", 10.60, -16, length=2.3, fade_in=0.2, fade_out=0.4)
sfx("flash", 12.94, -9); sfx("boom_b", 12.96, -6)
sfx("counter", 12.98, -12, length=1.42, fade_out=0.15)
sfx("click_b", 14.40, -11); sfx("projector", 14.40, -16, length=1.3, fade_out=0.2)
sfx("flash", 15.70, -9)
sfx("heartbeat", 16.45, -10)
put(sfx_bus, load(f"{A}/sfx/user_riser.mp3"), 17.10, -4.0)
sfx("boom_c", 18.00, -10)
put(sfx_bus, load(f"{A}/sfx/user_desativar.wav"), 18.00, -2.0)          # MAGI-2 gigante
put(sfx_bus, load(f"{A}/sfx/user_desativar.wav"), 48.53, -2.0)          # logo MAGI-2
_r2 = load(f"{A}/sfx/user_riser2.wav"); _r2 = np.stack([librosa.effects.time_stretch(c, rate=_r2.shape[1] / SR / 3.0) for c in _r2])
put(sfx_bus, _r2, 15.00, -3.0, fade_in=0.15)                              # riser 15 s -> 18 s; sfx("flash", 18.00, -6)
sfx("flash", 19.62, -9); sfx("whoosh", 19.64, -11)
sfx("car", 19.70, -15, length=1.62, fade_in=0.15, fade_out=0.25)
sfx("click_a", 21.32, -11)
sfx("flash", 22.48, -9); sfx("heartbeat", 22.55, -11)
sfx("whisper", 24.08, -11, length=0.96, fade_out=0.15)
sfx("match", 25.06, -5, length=0.72, fade_out=0.12)
sfx("cello", 25.76, -13, length=1.44, fade_in=0.05, fade_out=0.4)
sfx("flash", 27.20, -9)
put(sfx_bus, load(f"{A}/sfx/user_glitch.mp3"), 27.20, -3.0, length=0.92, fade_out=0.12)
sfx("whoosh", 28.00, -14, length=0.3)
for k in range(5): sfx("click_a", 29.20 + k * 0.12, -10, pan=(-0.2 + k * 0.1))
for k in range(5): sfx("heartbeat", 30.62 + k * 0.13, -15, length=0.25, fade_out=0.08)
sfx("flash", 31.98, -9)
sfx("click_a", 32.02, -9)                      # congela o primeiro quadro
sfx("whoosh", 32.30, -10, length=0.8); sfx("riser", 32.30, -17, length=0.80, fade_in=0.15)   # a rampa wide -> close
sfx("click_b", 33.10, -9)                      # congela o último
sfx("riser", 34.25, -16, length=2.1, fade_in=0.3, fade_out=0.1)
sfx("wind", 34.10, -18, length=2.7, fade_in=0.3, fade_out=0.3)
sfx("boom_a", 36.86, -6); sfx("flash", 36.86, -9)
sfx("boom_b", 39.96, -6)
sfx("counter", 39.96, -13, length=2.0, rev=True, fade_out=0.4)
sfx("flash", 42.90, -9); sfx("click_b", 42.92, -12)
sfx("pen", 43.10, -21, length=1.2, fade_in=0.2, fade_out=0.3)
sfx("riser", 43.70, -13, length=2.0)
sfx("boom_c", 45.68, -6, length=1.6, fade_out=0.6)
sfx("boom_a", 48.40, -7)
for k in range(10): sfx("type_a" if k % 2 == 0 else "type_b", 49.82 + k * 0.08, -14, pan=(k - 5) * 0.03)
sfx("shimmer", 49.90, -12, fade_out=0.6)

# ---- SFX de lettering: cada palavra/linha que aparece na tela ganha o seu som (lidos do render.py)
import sys; sys.path.insert(0, ROOT)
import render as R
VAR = ["let_a", "let_b", "let_d", "let_e", "let_f"]
# "Snap Mechanism 2" (enviado pela pessoa): 3 estalos no arquivo; cada palavra que aparece sozinha usa um, alternando
_sn = load(f"{A}/sfx/user_snap.mp3")
SNAPS = [_sn[:, int(o * SR):int((o + 0.17) * SR)] for o in (0.03, 0.21, 0.45)]
def snap(t, k, g):
    if any(abs(t - p) < 0.06 for p in placed): return
    placed.append(t); put(sfx_bus, SNAPS[k % 3], t, g, fade_out=0.04)
placed = []
def let(t, name, g):
    if any(abs(t - p) < 0.06 for p in placed): return
    placed.append(t); sfx(name, t, g)
k = 0
for (a0, a1, key, opt) in R.TEXTS:
    for wd in R.L(key):
        t = max(wd["t"], a0)
        if t >= a1: continue
        bold = R.TXT[key][0] and any(w[0] == wd["txt"] and w[1] in ("b", "k") for ln in R.TXT[key][0] for w in ln)
        if wd["t"] < a0 + 0.01: let(a0, "let_c", -14)            # linha que chega junto com o corte
        elif bold: snap(t, k, -5.0); k += 1
        else: snap(t, k, -7.0); k += 1
let(49.82, "let_d", -15)                                          # "já disponível no"
print("lettering SFX:", len(placed))

# ---------------------------------------------------------------- soma
mix = vo_bus * db(-1.0) + mus_bus * db(6.0) + sfx_bus * db(-5.5)
peak = np.abs(mix).max(); print("pico antes", round(20 * np.log10(peak), 2), "dBFS")
mix = mix / max(peak, 1e-6) * db(-3.0)
sf.write(f"{ROOT}/render/mix_pre.wav", mix.T, SR, subtype="FLOAT")
for nm, bus in [("vo", vo_bus), ("mus", mus_bus), ("sfx", sfx_bus)]:
    sf.write(f"{ROOT}/render/stem_{nm}.wav", (bus / max(peak, 1e-6) * db(-3.0)).T, SR, subtype="FLOAT")
print("ok")
