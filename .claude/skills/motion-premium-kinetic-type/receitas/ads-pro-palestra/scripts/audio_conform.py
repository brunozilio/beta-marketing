"""Music + SFX stems conformed to the user's Premiere sequences (their ripple cuts), voice stays on A1."""
import json, sys
from pathlib import Path
import numpy as np
exec(open(Path(__file__).with_name("audio_lee.py")).read().split("peaks = {k:")[0])   # imports, constants, helpers
OUT2 = OUTROOT.parent / "05_audio_conformado"   # $LEE_SRC/REELS/05_audio_conformado
RENDER = {"r1": 34.56, "r2": 44.64, "r3": 32.40}
# V1 clips of the user's sequences: (seq_start, seq_end, media_in) -> media time = comp time of the AE render
SEQ = {
 "r1": [(0, 2.4, .72), (2.4, 8.44, 3.44), (8.44, 10.88, 9.96), (10.88, 18.04, 13.04), (18.04, 19.48, 21.4), (19.48, 30.4, 23.44)],
 "r2": [(0, 4.4, 0.0), (4.4, 41.12, 5.76), (41.12, 41.16, 42.48), (41.16, 41.2, 42.48), (41.2, 43.28, 42.56)],
 "r3": [(0, 14.8, .44), (14.8, 14.84, 15.28), (14.84, 14.88, 15.28), (14.88, 31.72, 15.32)],
}
peaks = {k: ap.peak_time(k) for k in ap.FILES}
peaks["typing"] = 0.0
peaks["whoosh_cam"] = min(peaks["whoosh_cam"], 0.45)
for tag, (name, mfile) in REELS.items():
    out = OUT2 / name; out.mkdir(parents=True, exist_ok=True)
    events, job = ap.spot(tag)
    total = RENDER[tag]; n = int(total * SR)
    mpath = DL / mfile; Mu = ap.read(mpath); bed = ap.MUSIC_BED - lufs(mpath)
    mkeys = ap.music_keys(ap.speech_mask_words(tag, min(total, float(job["dur"]))), total, bed, None)
    t = np.arange(min(n, len(Mu))) / SR
    g = 10 ** (np.interp(t, [k[0] for k in mkeys], [k[1] for k in mkeys]) / 20)
    raw = {k: np.zeros((n, 2), np.float32) for k in ("02_music", "03_typing", "04_whoosh", "05_hits_riser")}
    raw["02_music"][: len(t)] = Mu[: len(t)] * g[:, None]
    cache = {}
    for te, k in events:
        if k not in cache: cache[k] = ap.read(ap.SFX / ap.FILES[k])[: int(ap.SFX_DUR[k] * SR)]
        s = cache[k] * 10 ** (ap.SFX_LVL[k] / 20); st = int((te - peaks[k]) * SR); a, b = max(0, st), min(n, st + len(s))
        if b > a: raw[GROUP[k]][a:b] += s[a - st: b - st]
    seq_end = SEQ[tag][-1][1]; m = int(seq_end * SR); fadn = int(0.006 * SR)
    for k, arr in raw.items():
        c = np.zeros((m, 2), np.float32)
        for (s0, s1, mi) in SEQ[tag]:
            a, b = int(round(s0 * SR)), int(round(s1 * SR)); src = int(round(mi * SR))
            seg = arr[src: src + (b - a)].copy()
            if len(seg) < b - a: seg = np.pad(seg, ((0, b - a - len(seg)), (0, 0)))
            f = min(fadn, len(seg) // 2)
            if f > 1:
                ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]; seg[:f] *= ramp; seg[-f:] *= ramp[::-1]
            c[a:b] = seg
        if k == "02_music":
            L = int(1.5 * SR); c[-L:] *= np.linspace(1, 0, L, dtype=np.float32)[:, None]    # music out over the last 1.5 s
        write(out / f"{name}_{k}_conformado.wav", c)
    print(name, "seq", seq_end, "music", mfile, flush=True)
