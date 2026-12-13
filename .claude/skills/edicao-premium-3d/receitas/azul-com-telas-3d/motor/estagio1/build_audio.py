"""Assemble each short's dialogue from edl.json, sample-exact with the video (f*2002 samples at 48 kHz).
- 6 ms fades at every cut (cuts sit in silence, this only kills clicks)
- breaths that stay inside kept pauses are lowered 12 dB (no time removed, no extra jump cut)
- 70 Hz high-pass, loudness normalised to -16 LUFS integrated (true peak <= -1.5 dBTP) for the next editing stage
Writes audio/NN_name.wav (48 kHz 24-bit stereo) and audio_raw/NN_name.wav (no processing, for QA)."""
import json, os, re, subprocess, sys, tempfile, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
import audio_tools as A
import cut

SPF, SR = A.SPF, A.SR
FADE = int(0.006 * SR)
BREATH_DB = -15.0
os.makedirs("audio", exist_ok=True); os.makedirs("audio_raw", exist_ok=True)

def breath_gain(clip, a0, a1):
    """gain curve (len a1-a0 samples) lowering the breaths found by audio_tools.breaths (never word margins)"""
    g = np.ones(a1 - a0, np.float32)
    n = 0
    for t0, t1 in A.breaths(clip):
        s0, s1 = int(t0 * SR) - a0, int(t1 * SR) - a0
        if s1 <= 0 or s0 >= len(g): continue
        ramp = int(0.015 * SR)
        lo = 10 ** (BREATH_DB / 20)
        env = np.ones(s1 - s0 + 2 * ramp, np.float32) * lo
        env[:ramp] = np.linspace(1, lo, ramp); env[-ramp:] = np.linspace(lo, 1, ramp)
        a, b = s0 - ramp, s1 + ramp
        ea, eb = max(a, 0), min(b, len(g))
        g[ea:eb] = np.minimum(g[ea:eb], env[ea - a:eb - a])
        n += 1
    return g, n

def ebur128(y):
    """integrated loudness (LUFS) and true peak (dBTP) measured by ffmpeg's ebur128"""
    fd, p = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    sf.write(p, np.stack([y, y], 1), SR, subtype="FLOAT")
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    os.remove(p)
    summ = out[out.rfind("Summary:"):]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
    return lufs, tp

def limit(y, gain_db):
    fd, p = tempfile.mkstemp(suffix=".wav"); os.close(fd); q = p.replace(".wav", "_l.wav")
    sf.write(p, y, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af",
                    f"volume={gain_db:.3f}dB,alimiter=limit=0.7943:attack=5:release=60:level=disabled", "-c:a", "pcm_f32le", q], check=True)
    z, _ = sf.read(q, dtype="float32"); os.remove(p); os.remove(q)
    return z[:len(y)] if len(z) >= len(y) else np.pad(z, (0, len(y) - len(z)))

def build(r, process=True):
    x = A.audio(r["clip"])
    parts, nb = [], 0
    for iv in r["intervals"]:
        a0, a1 = iv["f0"] * SPF, iv["f1"] * SPF
        seg = x[a0:a1].astype(np.float32).copy()
        if len(seg) < a1 - a0: seg = np.pad(seg, (0, a1 - a0 - len(seg)))
        if process:
            g, n = breath_gain(r["clip"], a0, a1); seg *= g; nb += n
        seg[:FADE] *= np.linspace(0, 1, FADE); seg[-FADE:] *= np.linspace(1, 0, FADE)
        parts.append(seg)
    y = np.concatenate(parts)
    assert len(y) == r["frames"] * SPF
    if process:
        y = sosfiltfilt(butter(2, 70, "highpass", fs=SR, output="sos"), y).astype(np.float32)
        # gain to -16 LUFS + transparent look-ahead limiter on the plosive peaks (sample peak -2 dBFS -> TP <= -1.5)
        for _ in range(3):
            lufs, tp = ebur128(y)
            if abs(lufs + 16.0) < 0.15 and tp <= -1.5: break
            y = limit(y, -16.0 - lufs)
    return np.stack([y, y], 1), nb

if __name__ == "__main__":
    edl = json.load(open("edl.json", encoding="utf-8"))
    only = [int(a) for a in sys.argv[1:]]
    for r in edl:
        if only and r["n"] not in only: continue
        tag = f"{r['n']:02d}_{r['name']}"
        y, nb = build(r)
        sf.write(f"audio/{tag}.wav", y, SR, subtype="PCM_24")
        raw, _ = build(r, process=False)
        sf.write(f"audio_raw/{tag}.wav", raw, SR, subtype="PCM_24")
        print(f"{tag}: {len(y)/SR:.2f}s, {len(r['intervals'])} cuts-intervals, breaths lowered: {nb}")
