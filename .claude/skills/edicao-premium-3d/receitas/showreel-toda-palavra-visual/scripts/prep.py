# Preparação de um projeto do showreel: python prep.py ID VIDEO [etapas]
# etapas (padrão todas): quadros,audio,palavras,cortes,rosto,roto,matte,cabelo,env,config
# Saída em <MEDIA>/ID (aroll/, matte/, matte_final/, audio/, rosto.json, cabelo.json) + <HOME>/projects/ID/config.json  (caminhos: scripts/sr.py)
import sys, os, json, glob, re, shutil, subprocess, unicodedata
import numpy as np, cv2

ID, VIDEO = sys.argv[1], sys.argv[2]
ETAPAS = sys.argv[3].split(',') if len(sys.argv) > 3 else ['quadros', 'audio', 'palavras', 'cortes', 'rosto', 'roto', 'matte', 'cabelo', 'env', 'config']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr
M = sr.media(ID); P = sr.proj(ID)
for d in ('aroll', 'matte', 'matte_final', 'audio', 'log'): os.makedirs(M + d, exist_ok=True)
os.makedirs(P, exist_ok=True)
PY = sys.executable
PY_GPU = sr.PY_GPU
PY_MP = sr.PY_MP
ROTO = sr.SCRIPTS + '/roto_person.py'
run = lambda *a, **k: subprocess.run(list(a), check=True, **k)
log = lambda *a: print(f'[{ID}]', *a, flush=True)

def nframes(): return len(glob.glob(M + 'aroll/*.jpg'))

if 'quadros' in ETAPAS and nframes() == 0:
    hw = ['-hwaccel', 'videotoolbox'] if sys.platform == 'darwin' else ['-hwaccel', 'cuda'] if shutil.which('nvidia-smi') else []
    run('ffmpeg', '-v', 'error', '-y', *hw, '-i', VIDEO, '-map', '0:v', '-q:v', '2', '-start_number', '0', M + 'aroll/%04d.jpg')
    log('quadros', nframes())
N = nframes()

if 'audio' in ETAPAS:
    run('ffmpeg', '-v', 'error', '-y', '-i', VIDEO, '-map', '0:a', '-ac', '2', '-ar', '48000', '-c:a', 'pcm_s24le', M + 'audio/voz48.wav')
    run('ffmpeg', '-v', 'error', '-y', '-i', VIDEO, '-map', '0:a', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', M + 'audio/voz16.wav')

if 'palavras' in ETAPAS and not os.path.exists(M + 'audio/palavras.json'):
    # ElevenLabs Scribe (palavra a palavra). Chave em ELEVENLABS_API_KEY.
    import requests
    key = os.environ.get('ELEVENLABS_API_KEY') or sys.exit('falta ELEVENLABS_API_KEY')
    with open(M + 'audio/voz16.wav', 'rb') as f:
        r = requests.post('(link)', headers={'xi-api-key': key},
                          data={'model_id': 'scribe_v1', 'language_code': os.environ.get('SR_LANG', 'por'), 'timestamps_granularity': 'word', 'tag_audio_events': 'false'},
                          files={'file': ('voz16.wav', f, 'audio/wav')}, timeout=600)
    r.raise_for_status()
    json.dump(r.json(), open(M + 'audio/scribe.json', 'w', encoding='utf-8'), ensure_ascii=False)
    code = f'''
import json, re, unicodedata, numpy as np, torch
from scipy.io import wavfile
from torchaudio.pipelines import MMS_FA as B
D = "{M}audio/"
ws = [dict(w) for w in json.load(open(D + "scribe.json", encoding="utf-8"))["words"] if w.get("type") == "word"]
for w in ws:
    w["text"] = re.sub(r"^(Cl[aá]udio|Cloud|Claudi)", "Claude", w["text"])
sr, wav = wavfile.read(D + "voz16.wav"); wav = wav.astype("float32") / 32768.0
def norm(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c)); return re.sub(r"[^a-z']", "", s)
dev = "cuda" if torch.cuda.is_available() else "cpu"   # o alinhamento forçado do torchaudio roda em CUDA ou CPU
model = B.get_model(with_star=False).to(dev); dic = B.get_dict(star=None); al = B.get_aligner()
bl, cur = [], [ws[0]]
for a, b in zip(ws, ws[1:]):
    if b["start"] - a["end"] > 0.45: bl.append(cur); cur = [b]
    else: cur.append(b)
bl.append(cur); out = []
for g in bl:
    t0 = max(0.0, g[0]["start"] - 0.35); t1 = min(len(wav) / sr, g[-1]["end"] + 0.35)
    x = torch.from_numpy(wav[int(t0 * sr):int(t1 * sr)]).unsqueeze(0).to(dev)
    toks = [norm(w["text"]) for w in g]; keep = [i for i, t in enumerate(toks) if t]
    with torch.inference_mode():
        em, _ = model(x); sp = al(em[0], [[dic[c] for c in toks[i]] for i in keep])
    r = x.shape[1] / em.shape[1] / sr
    for i, s in zip(keep, sp): out.append({{"w": g[i]["text"], "ini": round(t0 + s[0].start * r, 3), "fim": round(t0 + s[-1].end * r, 3)}})
json.dump(out, open(D + "palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
with open(D + "palavras.txt", "w", encoding="utf-8") as f:
    for k, o in enumerate(out): f.write(f"{{k:3d}} {{o['ini']:7.3f}} {{o['fim']:7.3f}}  {{o['w']}}\\n")
print(len(out), "palavras")
'''
    run(PY_GPU, '-c', code, stderr=subprocess.DEVNULL)
    log('palavras ok')

def cortes():
    fs = sorted(glob.glob(M + 'aroll/*.jpg')); prev = None; d = []
    for f in fs:
        im = cv2.resize(cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_8), (270, 480)).astype(np.float32)
        d.append(0.0 if prev is None else float(np.abs(im - prev).mean())); prev = im
    d = np.array(d); cuts = []
    for i in range(2, len(d) - 2):
        loc = np.median(d[max(1, i - 12):i + 12])
        if d[i] > max(3.2 * loc, 4.5) and d[i] == d[i - 2:i + 3].max(): cuts.append(i)
    return cuts, d

if 'cortes' in ETAPAS or not os.path.exists(M + 'cortes.json'):
    cuts, d = cortes()
    # trechos para o recorte: cortes reais + divisão de trechos longos (máx. 260 quadros) no quadro mais calmo
    bounds = [0] + cuts + [N]; segs = []
    for a, b in zip(bounds, bounds[1:]):
        while b - a > 260:
            m = a + 130 + int(np.argmin(d[a + 130: min(b - 60, a + 260)])); segs.append((a, m)); a = m
        segs.append((a, b))
    json.dump({'cortes': cuts, 'trechos': segs, 'n': N}, open(M + 'cortes.json', 'w'))
    log('cortes', cuts, 'trechos', len(segs))
CJ = json.load(open(M + 'cortes.json'))

if 'rosto' in ETAPAS and not os.path.exists(M + 'rosto.json'):
    code = f'''
import cv2, json, glob, numpy as np, mediapipe as mp
fs = sorted(glob.glob("{M}aroll/*.jpg")); fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=0.4, min_tracking_confidence=0.4)
R = []
for f in fs:
    im = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_4); r = fm.process(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    if not r.multi_face_landmarks: R.append(None); continue
    L = np.array([[p.x, p.y] for p in r.multi_face_landmarks[0].landmark]); x0, y0 = L.min(0); x1, y1 = L.max(0)
    b = L[[13, 14, 78, 308]].mean(0); o = L[[33, 263]].mean(0)
    R.append([x0, y0, x1, y1, b[0], b[1], o[0], o[1], L[152][1], L[10][1]])
n = len(R); ok = [i for i in range(n) if R[i] is not None]
A = np.array([R[i] if R[i] is not None else R[min(ok, key=lambda j: abs(j - i))] for i in range(n)], np.float64)
Q = [0] + {CJ["cortes"]} + [n]; S = A.copy()
for a, b in zip(Q, Q[1:]):
    for i in range(a, b): S[i] = A[max(a, i - 3):min(b, i + 4)].mean(0)
json.dump({{"n": n, "falhas": n - len(ok), "q": [[round(v, 4) for v in s] for s in S]}}, open("{M}rosto.json", "w"))
print("rosto", n, "sem rosto", n - len(ok))
'''
    run(PY_MP, '-c', code, stderr=subprocess.DEVNULL)

if 'roto' in ETAPAS:
    for k, (a, b) in enumerate(CJ['trechos']):
        out = M + f'matte/s{k:02d}'
        if os.path.exists(out + f'/{b - a - 1:05d}.png'): continue
        log(f'roto trecho {k + 1}/{len(CJ["trechos"])} quadros {a}-{b}')
        run(PY_GPU, ROTO, VIDEO, f'{a / 24:.5f}', f'{(b - a) / 24:.5f}', out, '--fps', '24', '--w', '1440', '--h', '2560', '--engine', 'combo',
            '--edge', '1', '--feather', '0', '--hair', '0', '--fill', '1', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if 'matte' in ETAPAS:
    from concurrent.futures import ThreadPoolExecutor
    jobs = []
    for k, (a, b) in enumerate(CJ['trechos']):
        fs = sorted(glob.glob(M + f'matte/s{k:02d}/0*.png'))
        if len(fs) != b - a: log('AVISO trecho', k, 'tem', len(fs), 'esperado', b - a)
        for j, f in enumerate(fs[:b - a]): jobs.append((a + j, f))
    def go(job):
        g, f = job
        al = cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255.0
        al = np.clip((al - 0.3) / 0.4, 0, 1); al = al * al * (3 - 2 * al)
        m = (al > 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        if n > 1:
            big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = np.zeros(n, bool); keep[big] = True
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] > 0.03 * m.size: keep[i] = True
            bad = cv2.dilate((~keep[lab] & (lab > 0)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; al[bad] = 0
        al = cv2.GaussianBlur(al, (0, 0), 0.8)
        cv2.imwrite(M + f'matte_final/{g:04d}.png', (al * 255 + 0.5).astype(np.uint8))
    with ThreadPoolExecutor(12) as ex: list(ex.map(go, jobs))
    log('matte_final', len(glob.glob(M + 'matte_final/*.png')), 'de', N)

if 'cabelo' in ETAPAS:
    out = []
    for f in sorted(glob.glob(M + 'matte_final/*.png')):
        m = cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_4); h, w = m.shape; band = m[:, int(w * 0.3):int(w * 0.7)] > 127
        rows = band.mean(1) > 0.04; out.append(float(np.argmax(rows) / h) if rows.any() else 0.5)
    a = np.array(out); sm = np.convolve(np.pad(a, 3, mode='edge'), np.ones(7) / 7, 'valid')
    json.dump({'q': [round(float(x), 4) for x in sm]}, open(M + 'cabelo.json', 'w'))
    log('cabelo ok')

if 'env' in ETAPAS:
    import soundfile as sf
    SR = 48000; v, _ = sf.read(M + 'audio/voz48.wav'); v = v.mean(1) if v.ndim > 1 else v
    mus = M + 'audio/trilha_alinhada.wav'
    if os.path.exists(mus):
        m, _ = sf.read(mus); m = m.mean(1) if m.ndim > 1 else m; m = np.pad(m, (0, max(0, len(v) - len(m))))[:len(v)]; x = v + 0.6 * m
    else: x = v
    hop = SR // 48; win = 4096; NB = 24; edges = np.geomspace(70, 9000, NB + 1); fr = np.fft.rfftfreq(win, 1 / SR)
    idx = [(fr >= edges[k]) & (fr < edges[k + 1]) for k in range(NB)]; xp = np.pad(x, (win // 2, win // 2)); F = []
    for i in range(len(x) // hop):
        S = np.abs(np.fft.rfft(xp[i * hop:i * hop + win] * np.hanning(win))) ** 2; F.append([10 * np.log10(S[b].mean() + 1e-12) for b in idx])
    A = np.array(F); lo, hi = np.percentile(A, 20, axis=0), np.percentile(A, 99, axis=0); A = np.clip((A - lo) / (hi - lo + 1e-9), 0, 1)
    json.dump({'rate': 48, 'bands': NB, 'q': np.round(A, 3).tolist()}, open(M + 'audio/env.json', 'w'))

if 'config' in ETAPAS:
    cfg = json.load(open(P + 'config.json')) if os.path.exists(P + 'config.json') else {}
    cfg.update({'id': ID, 'video': VIDEO, 'nframes': N, 'cuts': CJ['cortes']}); cfg.setdefault('logRange', [-1, -1])
    json.dump(cfg, open(P + 'config.json', 'w'), indent=1)
    log('config', cfg)
