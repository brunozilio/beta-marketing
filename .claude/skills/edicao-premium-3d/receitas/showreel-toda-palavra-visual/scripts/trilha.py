# Alinha uma trilha ao storyboard: python trilha.py ID NOME
# Lê MUSIC = {drop, quiet, end} do scenes.js do projeto; acha os "drops" da faixa (subida forte de energia, de preferência depois de
# um vale) e escolhe o deslocamento que põe um drop no instante MUSIC.drop do vídeo. Saída: <MEDIA>/ID/audio/trilha_alinhada.wav + music_plan.json
import sys, re, json, subprocess
import numpy as np, soundfile as sf, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr
ID, NOME = sys.argv[1], sys.argv[2]
SR = 48000; M = sr.media(ID) + 'audio/'
import os
src = open(sr.proj(ID) + 'scenes.js', encoding='utf-8').read()
mm = re.search(r'MUSIC\s*=\s*\{([^}]*)\}', src).group(1)
num = lambda k: (lambda r: float(r.group(1)) if r else None)(re.search(k + r'\s*:\s*([\d.]+)', mm))
DROP, END = num('drop'), num('end')
q = re.search(r'quiet\s*:\s*\[\s*([\d.]+)\s*,\s*([\d.]+)\s*\]', mm); QUIET = (float(q.group(1)), float(q.group(2))) if q else None
_i = sf.info(M + 'voz48.wav'); dur = _i.frames / _i.samplerate
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{sr.TRILHAS}/{NOME}.wav', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); L = len(x) / SR
h = SR // 20; n = len(x) // h; e = 10 * np.log10((x[:n * h].mean(1).reshape(n, h) ** 2).mean(1) + 1e-10)
sm = lambda a, k: np.convolve(a, np.ones(k) / k, 'same')
es = sm(e, 3)
cands = []
for i in range(30, n - 30):
    jump = es[i:i + 16].mean() - es[i - 16:i].mean()
    if jump > 5 and es[i] - es[i - 2] > 2:
        if cands and i - cands[-1][0] < 30:
            if jump > cands[-1][1]: cands[-1] = (i, jump)
        else: cands.append((i, jump))
best = None
for i, jump in cands:
    td = i / 20; off = td - DROP
    if off < 0 or L - off < END + 1: continue
    sc = jump
    pre = es[max(0, i - 20):i]; sc += 0.4 * max(0, -(pre.mean() - es[i:i + 20].mean()))          # vale antes do drop vale mais
    st = es[int(off * 20):int(off * 20) + 30].mean(); sc -= max(0, (np.median(es) - 6) - st) * 0.8  # começo do vídeo não pode cair num buraco
    if QUIET:
        a, b = int((QUIET[0] + off) * 20), int((QUIET[1] + off) * 20); sc += max(0, np.median(es) - es[a:b].mean()) * 0.5
    if best is None or sc > best[0]: best = (sc, td, off, jump)
if best is None:                                                     # sem drop que caiba: começa no início da faixa
    best = (0, DROP, 0.0, 0)
sc, td, off, jump = best
N = int(dur * SR); y = x[int(off * SR): int(off * SR) + N]; y = np.pad(y, ((0, max(0, N - len(y))), (0, 0)))
fi = int(0.03 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]
e0 = min(N, int((END + 0.05) * SR)); fo = int(0.07 * SR); y[e0 - fo:e0] *= np.linspace(1, 0, fo)[:, None]; y[e0:] = 0
sf.write(M + 'trilha_alinhada.wav', y, SR, subtype='FLOAT')
ids = (json.load(open(sr.TRILHAS + '/ids.json')) if os.path.exists(sr.TRILHAS + '/ids.json') else {})
json.dump({'video': ID, 'blocks': [{'title': NOME, 'epidemic_id': ids.get(NOME), 'offset_s': round(off, 3), 'drop_faixa': round(td, 3), 'drop_video': DROP}]},
          open(M + 'music_plan.json', 'w'), indent=1)
print(f'{ID}: {NOME} desloc {off:.2f}s, drop da faixa {td:.2f}s -> vídeo {DROP:.2f}s (salto {jump:.1f} dB), {len(cands)} candidatos')
