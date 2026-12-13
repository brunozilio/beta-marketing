"""SFX + music + voice stems for the three LEE DUCAN reels (ADS PRO style), one folder per reel.
Uses the spotting/ducking logic of the ADS PRO audio_post.py."""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))   # audio_post.py lives next to this script
import audio_post as ap
HERE = Path(__file__).resolve().parent
ap.HERE = HERE
ap.SFX = Path(os.environ.get("ADSPRO_SFX", ap.SFX))   # padrão: $ADSPRO_REELS/MIX/SFX
OUTROOT = Path(os.environ.get("LEE_SRC") or sys.exit("Defina LEE_SRC com a pasta do bruto da palestra.")) / "REELS" / "05_audio"
DL = Path(os.environ.get("LEE_MUSIC", Path.home() / "Downloads"))   # trilhas baixadas
SR = ap.SR
REELS = {
 "r1": ("_Jerry24Anos", "ES_Brand New Beginning -.mp3"),
 "r2": ("_ChequeLivingBenefits", "ES_Tears - Breathing.mp3"),
 "r3": ("_48Dias", "ES_Chasing the Top - Experia.mp3"),
}
GROUP = {"typing": "03_typing", "whoosh_cam": "04_whoosh", "whoosh_broll": "04_whoosh", "hit": "05_hits_riser", "riser": "05_hits_riser"}

def lufs(path, secs=90):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-t", str(secs), "-i", str(path), "-af", "loudnorm=I=-16:print_format=json", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', r).group(1))

def write(path, a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_s24le", str(path)],
                   input=a.astype(np.float32).tobytes(), check=True)

peaks = {k: ap.peak_time(k) for k in ap.FILES}
peaks["typing"] = 0.0
peaks["whoosh_cam"] = min(peaks["whoosh_cam"], 0.45)
report = {}
for tag, (name, mfile) in REELS.items():
    out = OUTROOT / name; out.mkdir(parents=True, exist_ok=True)
    events, job = ap.spot(tag)
    total = float(job["dur"])
    n = int(total * SR)
    V = ap.read(HERE / tag / "voice.wav")[:n]
    mpath = DL / mfile
    Mu = ap.read(mpath)
    bed = ap.MUSIC_BED - lufs(mpath)
    mkeys = ap.music_keys(ap.speech_mask_words(tag, total), total, bed, None)
    g = 10 ** (np.interp(np.arange(min(n, len(Mu))) / SR, [k[0] for k in mkeys], [k[1] for k in mkeys]) / 20)
    fade = np.clip((min(n, len(Mu)) - np.arange(min(n, len(Mu)))) / (1.5 * SR), 0, 1)
    M = np.zeros((n, 2), np.float32); mm = Mu[:n]; M[: len(mm)] = mm * (g[: len(mm)] * fade[: len(mm)])[:, None]
    stems = {"01_voice": np.zeros((n, 2), np.float32), "02_music": M, "03_typing": np.zeros((n, 2), np.float32),
             "04_whoosh": np.zeros((n, 2), np.float32), "05_hits_riser": np.zeros((n, 2), np.float32)}
    stems["01_voice"][: len(V)] = V
    cache = {}
    for t, k in events:
        if k not in cache: cache[k] = ap.read(ap.SFX / ap.FILES[k])[: int(ap.SFX_DUR[k] * SR)]
        s = cache[k] * 10 ** (ap.SFX_LVL[k] / 20); st = int((t - peaks[k]) * SR); a, b = max(0, st), min(n, st + len(s))
        if b > a: stems[GROUP[k]][a:b] += s[a - st: b - st]
    mix = sum(stems.values()); peak = float(np.abs(mix).max()); trim = min(0.0, -1.0 - 20 * np.log10(peak)); f = 10 ** (trim / 20)
    for k, v in stems.items(): write(out / f"{name}_{k}.wav", v * f)
    write(out / f"{name}_MIX.wav", mix * f)
    (out / "sfx_spotting.json").write_text(json.dumps(dict(music=mfile, events=events, music_keys=mkeys), indent=0))
    cnt = {}
    for _, k in events: cnt[k] = cnt.get(k, 0) + 1
    report[name] = dict(total=round(total, 2), music=mfile, events=cnt, trim_db=round(float(trim), 2)); print(name, report[name], flush=True)
