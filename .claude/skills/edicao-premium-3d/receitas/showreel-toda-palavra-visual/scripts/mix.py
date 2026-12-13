# Mix: voz (polida) + trilha alinhada (trilha.py, ducking na fala) + SFX das cues do motor (assets/sfx da skill).
# Master: -14 LUFS / -1,2 dBTP (loudnorm em 2 passadas). uso: python mix.py ID cues3.json mix3.wav  (env PITCH opcional)
# Saída: <MEDIA>/ID/audio/<saida> (+ stems p/ conferência)
import json, subprocess, sys, os, re
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr

SR = 48000
import sys as _s; ID = _s.argv[1]; A = sr.media(ID) + 'audio/'; SFX = sr.SFX_DIR + '/'

START_ALIGN = {'r1_riser_fast', 'r2_cymbal_rev', 'r3_bass_riser', 'x_typing2s', 'x_typing4s', 'x_clock_fast', 'x_startup', 'g4_databeat', 'g2_error', 'x_shimmer', 'h_crystal_shatter', 'h_tape_ffwd', 'h_projector', 'h_shimmer_drone'}

def load(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def lufs(x):
    p = A + '_tmp_lufs.wav'; sf.write(p, x, SR, subtype='FLOAT')
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', out)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)[-1])
    os.remove(p); return i, pk

def env(x, win=0.05):
    m = np.abs(x).mean(1); h = int(win * SR); n = len(m) // h
    e = np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)); return e, h

def smooth_gain(target_db, h, att=0.03, rel=0.25):
    # envelope de ganho com ataque/soltura (amostras de controle a cada h)
    g = np.zeros_like(target_db); cur = 0.0
    ka, kr = np.exp(-h / SR / att), np.exp(-h / SR / rel)
    for i, v in enumerate(target_db):
        k = ka if v < cur else kr; cur = k * cur + (1 - k) * v; g[i] = cur
    return g

# ---------------------------------------------------------------- voz
voz = load(A + 'voz48.wav'); N = len(voz)
PITCH = os.environ.get('PITCH')          # voz afinando de propósito: "a:b:fator,..." em segundos
if PITCH:
    for seg in PITCH.split(','):
        a_, b_, fct = map(float, seg.split(':')); i0, i1 = int(a_ * SR), int(b_ * SR); pad = int(.08 * SR)
        s0 = max(0, i0 - pad); s1 = min(N, i1 + pad); x = voz[s0:s1]
        y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"rubberband=pitch={fct}:transients=crisp", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).reshape(-1, 2)
        y = np.vstack([y, np.zeros((max(0, len(x) - len(y)), 2), np.float32)])[:len(x)]
        w = np.ones(len(x)); fd = int(.015 * SR); w[:i0 - s0] = 0; w[i1 - s0:] = 0
        w[i0 - s0:i0 - s0 + fd] = np.linspace(0, 1, fd); w[i1 - s0 - fd:i1 - s0] = np.linspace(1, 0, fd)
        voz[s0:s1] = x * (1 - w[:, None]) + y * w[:, None]
# ---------------------------------------------------------------- trilha (já alinhada e cortada por trilha.py)
mus = load(A + 'trilha_alinhada.wav')[:N]; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
# ducking: -4,5 dB com voz ativa; volta em 250 ms nas pausas
ev, h = env(voz); vdb = 20 * np.log10(ev + 1e-9); act = vdb > (np.percentile(vdb, 95) - 26)
duck = smooth_gain(np.where(act, -4.5, 0.0), h)
gd = np.interp(np.arange(N), np.arange(len(duck)) * h + h / 2, duck)
mus *= (10 ** (gd / 20))[:, None]
# ---------------------------------------------------------------- SFX
CUES = _s.argv[2] if len(_s.argv) > 2 else 'cues.json'; OUTN = _s.argv[3] if len(_s.argv) > 3 else 'mix.wav'
cues = json.load(open(A + CUES, encoding='utf-8'))['sfx']
cache = {}
def sfx_norm(name):
    if name not in cache:
        x = load(SFX + f'{name}.flac' if os.path.exists(SFX + f'{name}.flac') else SFX + f'{name}.wav'); e, hh = env(x, 0.05); ref = e.max() + 1e-9
        cache[name] = x * (10 ** (-14 / 20) / ref)                 # pico de RMS (50 ms) em -14 dBFS
    return cache[name]
# ajuste fino por som (medido na banda da fala 300 Hz–4 kHz: estes mascaravam palavras)
TRIM = {'x_magnet': -6, 'u1_glass_pops': -4, 'r2_cymbal_rev': -4, 'g4_databeat': -4, 'x_chime': -4, 'w1_whoosh_med': -3, 'w3_dark_fast': -3,
        'w4_swish_bright': -3, 'x_typing2s': -3, 'x_clock_fast': -4, 'u6_confirm': -3, 'x_shutter_sony': -4, 'x_mouse': -3, 'x_stamp': -2, 'x_shimmer': -3,
        'g1_data06': -3, 'g2_error': -2, 'w2_tech_data': -2, 'w7_short_dry': -2}
SFX_GLOBAL = -7.5
NO_DUCK = {'i1_low_dark', 'i2_deep_boom', 'i3_low_hit', 'i4_big_hit', 'x_stamp'}
bus = np.zeros((N, 2), np.float32); busNd = np.zeros((N, 2), np.float32)
for c in cues:
    x = sfx_norm(c['name']).copy()
    if c.get('dur'): d = int(c['dur'] * SR); x = x[:d]; f = min(int(0.06 * SR), len(x)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    if c['name'] in START_ALIGN: s0 = int(c['t'] * SR)
    else:
        e, hh = env(x, 0.005); pk = int(np.argmax(e)) * hh; s0 = int(c['t'] * SR) - pk
    a, b = max(0, s0), min(N, s0 + len(x))
    g = 10 ** ((c['db'] + TRIM.get(c['name'], 0) + SFX_GLOBAL) / 20)
    if b > a: (busNd if c['name'] in NO_DUCK else bus)[a:b] += x[a - s0: b - s0] * g
duck2 = smooth_gain(np.where(act, -3.0, 0.0), h, att=0.02, rel=0.18)
g2 = np.interp(np.arange(N), np.arange(len(duck2)) * h + h / 2, duck2)
bus = bus * (10 ** (g2 / 20))[:, None] + busNd
# ---------------------------------------------------------------- níveis
Lv, _ = lufs(voz); Lm, _ = lufs(mus); Ls, _ = lufs(bus)
mus *= 10 ** (((Lv - 12.0) - Lm) / 20)                              # trilha ~8,5 LU abaixo da voz (antes do ducking pesar)
Lm2, _ = lufs(mus)
mix = voz + mus + bus
sf.write(A + 'stem_voz.wav', voz, SR, subtype='FLOAT'); sf.write(A + 'stem_trilha.wav', mus, SR, subtype='FLOAT'); sf.write(A + 'stem_sfx.wav', bus, SR, subtype='FLOAT')
sf.write(A + 'mix_pre.wav', mix, SR, subtype='FLOAT')
print(f'voz {Lv:.1f} LUFS | trilha {Lm2:.1f} | sfx {Ls:.1f} | cues {len(cues)}')
# loudnorm 2 passadas -> -14 LUFS, -1 dBTP
m1 = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', A + 'mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
js = json.loads(m1[m1.rindex('{'): m1.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + 'mix_pre.wav', '-af', af + ',aresample=48000', '-c:a', 'pcm_s24le', A + OUTN], check=True)
out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', A + OUTN, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('final:', re.findall(r'I:\s+(-?[\d.]+) LUFS', out)[-1], 'LUFS | TP', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)[-1], 'dBTP')
