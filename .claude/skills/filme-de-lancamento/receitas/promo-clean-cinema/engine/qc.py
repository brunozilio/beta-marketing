#!/usr/bin/env python3
"""filme-de-lancamento: QA do arquivo EXPORTADO (nunca do render intermediário).

    qc.py sheet  FILE.mp4 [fps=1]            -> qc/sheet.jpg (1 quadro/s, 9 por linha)
    qc.py strip  FILE.mp4 T0 DUR [rotulo]    -> qc/strip_<rotulo>.jpg (TODOS os quadros do trecho, máx ~60)
    qc.py frame  FILE.mp4 T [T ...]          -> qc/frame_<T>.jpg (quadro EXATO: confirme aqui antes de achar erro;
                                                a folha por fps amostra quadros vizinhos e já enganou uma vez)
    qc.py loud   PROJ_DIR                     -> LUFS de mix_pre e stems + balanço voz/trilha/SFX (alvo: trilha ~7 dB
                                                e SFX ~6 dB abaixo da voz)
    qc.py tails  PROJ_DIR [T0 T1]             -> caudas tonais longas no barramento de SFX (o "uooool" reprovado)
    qc.py sync   FILE.mp4 edit.py             -> palavra falada × palavra na tela (aceito: tela de −0,3 a +0,1 s)
"""
import sys, os, subprocess, json
PY = sys.executable

def sh(*a): return subprocess.run(a, capture_output=True, text=True)

def sheet(f, fps=1):
    os.makedirs("qc", exist_ok=True)
    w = 216
    sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"fps={fps},scale={w}:-2,tile=9x7:padding=2", "qc/sheet_%02d.jpg")
    print("qc/sheet_*.jpg")

def strip(f, t0, dur, name="x"):
    os.makedirs("qc", exist_ok=True)
    sh("ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", f, "-vf",
       "scale=180:-2,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=12:fontcolor=yellow:box=1:boxcolor=black,tile=10x6:padding=2",
       "-frames:v", "1", f"qc/strip_{name}.jpg")
    print(f"qc/strip_{name}.jpg")

def frame(f, ts):
    os.makedirs("qc", exist_ok=True)
    fps = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f).stdout.strip()
    num, den = (fps.split("/") + ["1"])[:2]; r = float(num) / float(den)
    for t in ts:
        n = int(round(float(t) * r))
        sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"select=eq(n\\,{n})", "-frames:v", "1", f"qc/frame_{float(t):06.2f}.jpg")
        print(f"qc/frame_{float(t):06.2f}.jpg (quadro {n})")

def lufs(path):
    o = sh("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    I = [l for l in o.splitlines() if l.strip().startswith("I:")]
    P = [l for l in o.splitlines() if l.strip().startswith("Peak:")]
    return float(I[-1].split()[1]) if I else None, (P[-1].strip() if P else "")

def loud(proj):
    r = {}
    for n in ["mix_pre", "stem_vo", "stem_mus", "stem_sfx"]:
        p = f"{proj}/render/{n}.wav" if os.path.isdir(f"{proj}/render") else f"{proj}/{n}.wav"
        if os.path.exists(p): r[n] = lufs(p); print(f"{n:9s} I {r[n][0]} LUFS  {r[n][1]}")
    if "stem_vo" in r and "stem_mus" in r:
        print(f"trilha {r['stem_mus'][0] - r['stem_vo'][0]:+.1f} dB da voz (alvo ≈ −7)")
    if "stem_vo" in r and "stem_sfx" in r:
        print(f"SFX    {r['stem_sfx'][0] - r['stem_vo'][0]:+.1f} dB da voz (alvo ≈ −6)")

def tails(proj, t0=0, t1=1e9):
    """Procura trechos > 1,2 s no stem de SFX em que o som é tonal (flatness baixa) e alto: candidato a 'uooool'."""
    import numpy as np, librosa
    p = f"{proj}/render/stem_sfx.wav" if os.path.isdir(f"{proj}/render") else f"{proj}/stem_sfx.wav"
    y, sr = librosa.load(p, sr=22050, mono=True)
    hop = 512; fl = librosa.feature.spectral_flatness(y=y, hop_length=hop)[0]
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]; db_ = 20 * np.log10(rms + 1e-9)
    cen = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
    # tonal + alto + acima de 250 Hz (sub-boom é tonal mas grave e é o que deve ficar no drop)
    ton = (fl < 0.01) & (db_ > db_.max() - 30) & (cen > 250)
    found = 0; i = 0
    while i < len(ton):
        if ton[i]:
            j = i
            while j < len(ton) and ton[j]: j += 1
            a_, b_ = i * hop / sr, j * hop / sr
            if b_ - a_ > 1.2 and t0 <= a_ <= t1:
                print(f"cauda tonal {a_:6.2f} → {b_:6.2f} s ({b_ - a_:.1f} s)"); found += 1
            i = j
        else:
            i += 1
    print("nenhuma cauda tonal longa" if not found else f"{found} trecho(s): ouça/corte (só boom seco no drop)")

def sync(f, edit):
    import numpy as np, librosa, importlib.util
    from faster_whisper import WhisperModel
    sys.argv = [edit, "nf"]; spec = importlib.util.spec_from_file_location("edit", edit)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    import promo as P
    screen = sorted((max(wd["t"], a0), wd["txt"].strip(".,:…").lower()) for (a0, a1, k, o) in P.TEXTS for wd in P.L(k) if wd["t"] < a1)
    y, sr = librosa.load(f, sr=16000)
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    spoken = [(w.start, w.word.strip(" .,:!?…").lower()) for s in wm.transcribe(y, language="pt", word_timestamps=True)[0] for w in s.words]
    bad = 0
    for (ts, w) in screen:
        c = [s for s in spoken if s[1] == w and abs(s[0] - ts) < 1.5]
        if not c: continue
        d = ts - min(c, key=lambda s: abs(s[0] - ts))[0]
        flag = "" if -0.30 <= d <= 0.10 else "  <-- fora"
        bad += bool(flag); print(f"{w:14s} tela {ts:6.2f}  fala {ts - d:6.2f}  {d:+.2f}{flag}")
    print("sync ok" if not bad else f"{bad} palavra(s) fora da janela")

if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "sheet": sheet(sys.argv[2], *(sys.argv[3:4]))
    elif c == "strip": strip(sys.argv[2], sys.argv[3], sys.argv[4], *(sys.argv[5:6]))
    elif c == "frame": frame(sys.argv[2], sys.argv[3:])
    elif c == "loud": loud(sys.argv[2])
    elif c == "tails": tails(sys.argv[2], *map(float, sys.argv[3:5]))
    elif c == "sync": sync(sys.argv[2], sys.argv[3])
    else: print(__doc__)
