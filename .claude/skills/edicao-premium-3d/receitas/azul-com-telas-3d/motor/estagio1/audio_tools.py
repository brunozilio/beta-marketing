"""Audio analysis shared by the cut engine and the QA tools.
Envelope = RMS of the 48 kHz mono camera track (80 Hz high-passed), 10 ms hop, 20 ms window, in dBFS."""
import json, functools, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import butter, sosfiltfilt

FPS = 24000 / 1001
SR = 48000
SPF = 2002            # samples per frame (48000 * 1001 / 24000)
HOP = 480             # 10 ms

@functools.lru_cache(None)
def audio(clip):
    x, sr = sf.read(f"audio48k/{clip}.wav", dtype="float32")
    assert sr == SR
    return x

@functools.lru_cache(None)
def env(clip):
    x = audio(clip)
    sos = butter(4, 80, "highpass", fs=SR, output="sos")
    y = sosfiltfilt(sos, x).astype(np.float32)
    n = len(y) // HOP
    p = np.pad(y, (HOP // 2, HOP // 2 + 1))
    fr = np.lib.stride_tricks.sliding_window_view(p, 2 * HOP)[::HOP][:n]
    r = np.sqrt(np.mean(fr.astype(np.float64) ** 2, axis=1)) + 1e-9
    return 20 * np.log10(r)           # e[k] = level around t = k * 10 ms

@functools.lru_cache(None)
def words(clip):
    d = json.loads(Path(f"transcripts/{clip}.json").read_text(encoding="utf-8"))
    return [w for w in d["words"] if w["type"] != "spacing"]

@functools.lru_cache(None)
def levels(clip):
    """(floor_db, speech_db): room tone = 8th pct of the whole clip; speech = 90th pct inside word spans"""
    e = env(clip)
    inside = np.zeros(len(e), bool)
    for w in words(clip):
        if w["type"] == "word":
            inside[int(w["start"] * 100):int(w["end"] * 100) + 1] = True
    return float(np.percentile(e, 8)), float(np.percentile(e[inside], 90))

def t2k(t):
    return int(round(t * 100))

def trace(clip, t0, t1, marks=()):
    """ASCII energy strip, 10 ms per char: ' ' < floor+6, '.' < speech-30, ':' < speech-20, '|' < speech-10, '#' above"""
    e = env(clip); fl, sp = levels(clip)
    s = ""
    for k in range(t2k(t0), t2k(t1)):
        v = e[k]
        s += " " if v < fl + 6 else "." if v < sp - 30 else ":" if v < sp - 20 else "|" if v < sp - 10 else "#"
    return s

# ------------------------------------------------------------------ breaths
from scipy.signal import butter as _butter, sosfiltfilt as _sff
import re as _re

@functools.lru_cache(None)
def bands(clip):
    """(low 100-900 Hz, high 2.5-9 kHz) RMS dB per 10 ms frame, aligned with env()"""
    x = audio(clip)
    out = []
    for lo, hi in ((100, 900), (2500, 9000)):
        y = _sff(_butter(4, [lo, hi], "bandpass", fs=SR, output="sos"), x)
        n = len(y) // HOP
        p = np.pad(y, (HOP // 2, HOP // 2 + 1))
        fr = np.lib.stride_tricks.sliding_window_view(p, 2 * HOP)[::HOP][:n]
        out.append(20 * np.log10(np.sqrt(np.mean(fr.astype(np.float64) ** 2, axis=1)) + 1e-9))
    return out[0], out[1]

_FRIC_END = _re.compile(r"(s|z|x|f|ce|se|ze|sh|ch|th|ph|gh|ss)$")
_FRIC_START = _re.compile(r"^(s|z|f|h|th|sh|ch|ph|c[ei])")

def _clean(t):
    return _re.sub(r"[^a-záéíóúñü]", "", t.lower())

@functools.lru_cache(None)
def breaths(clip):
    """breath segments [(t0, t1)]: unvoiced noise (low band >= 6 dB under the high band), below strong speech,
    >= 80 ms, outside the unvoiced margins a word may legitimately have (final s/f/th..., initial h/s/f...)."""
    e = env(clip); fl, sp = levels(clip); lo, hi = bands(clip)
    n = len(e)
    cand = (e >= fl + 6) & (e < sp - 24) & (lo - hi <= -6)
    voiced = (lo >= sp - 35) & (lo - hi >= -3)
    allow = np.zeros(n, bool)
    for w in words(clip):
        if w["type"] != "word": continue
        a, b = max(t2k(w["start"] - 0.10), 0), t2k(w["end"] + 0.15)
        v = np.nonzero(voiced[a:b])[0]
        if len(v) == 0:
            allow[max(t2k(w["start"]), 0):t2k(w["end"])] = True; continue
        fv, lv = a + v[0], a + v[-1]
        allow[fv:lv + 1] = True
        t = _clean(w["text"])
        tail = 25 if _FRIC_END.search(t) or t.endswith(("ts", "ds", "ks", "ps", "st")) else 8
        head = 15 if _FRIC_START.search(t) else 6
        allow[lv:lv + tail] = True
        allow[max(fv - head, 0):fv] = True
    b = cand & ~allow
    segs, k = [], 0
    while k < n:
        if b[k]:
            s = k
            while k < n and b[k]: k += 1
            if k - s >= 8: segs.append((s / 100, k / 100))
        else:
            k += 1
    return segs
