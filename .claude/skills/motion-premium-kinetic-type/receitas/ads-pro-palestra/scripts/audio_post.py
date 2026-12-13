"""Audio post for the four ADS PRO reels: SFX spotting from the AE job files, music levels with ducking under the voice
(and swells in the pauses), a reference mixdown, and an FCP7 XML per reel for Premiere with every layer on its own
track and levels set:  V1 picture | A1 voice | A2 music | A3 typing | A4 whoosh (camera + b-roll) | A5 hits & riser.
Usage: audio_post.py            (all four)   ->  RENDERS/REELS/MIX/<Reel>/<Reel>.xml + _mix_ref.wav + spot.json"""
import json, os, subprocess, sys
from pathlib import Path
from urllib.parse import quote

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("ADSPRO_REELS") or sys.exit("Defina ADSPRO_REELS com a pasta RENDERS/REELS do projeto ADS PRO (MIX/SFX, MIX/MUSIC, EDIT/)."))
MIX = ROOT / "MIX"
SFX = MIX / "SFX"
LOW = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)   # só existe no Windows; 0 nos outros sistemas
SR = 48000

REELS = {
    "r1": dict(name="Reel1_PhD_ADSPRO", music="Reel1_ES_Moving Up (edit 56s).wav", lufs=-12.9),
    "r2": dict(name="Reel2_DontCancel_ADSPRO", music="Reel2_ES_Theme of Uncertainty (edit 69s).wav", lufs=-20.4),
    "r4": dict(name="Reel4_CancellingPolicy_ADSPRO", music="Reel4_ES_Finding Melody (edit 83s).wav", lufs=-12.8),
}
# levels (dB on the clip); the voice stem is loudness-normalised to -15 LUFS
MUSIC_BED = -27.0          # music loudness under speech (LUFS)
MUSIC_SWELL = 6.0          # dB up in pauses > 0.9 s, at the head and the tail
SFX_LVL = {"typing": -16.0, "whoosh_cam": -19.0, "whoosh_broll": -22.0, "hit": -14.0, "riser": -18.0}
FILES = {"typing": "v3) Typing.wav", "whoosh_cam": "Whoosh 13.wav", "whoosh_broll": "Whoosh 11.wav",
         "hit": "Whoosh and Hit (3).wav", "riser": "ES_Riser Trailer Swell Reverse 02.wav"}
SFX_DUR = {"typing": 0.45, "whoosh_cam": 1.0, "whoosh_broll": 1.0, "hit": 2.62, "riser": 9.53}

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)

def read(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         capture_output=True, creationflags=LOW).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()

def peak_time(name):
    a = read(SFX / FILES[name], 1)[:, 0]
    env = np.convolve(np.abs(a), np.ones(480) / 480, mode="same")
    return float(np.argmax(env)) / SR

def spot(tag):
    """SFX events [(t, kind)] in reel seconds, from the AE job of that reel."""
    job = json.loads((HERE / tag / "job.json").read_text())
    ev = []
    texts = sorted({round(T["t"], 3) for S in job["scenes"] for T in S["texts"]})
    for t in texts:                                           # typing on every lettering (ADS: one per layer)
        ev.append((t, "typing"))
    prev_f, last_talk = None, None
    for S in job["scenes"]:
        if S["kind"] != "talk":
            if S["t0"] > 0.3:
                ev.append((S["t0"] - 0.35, "whoosh_broll"))   # the cut to the room: soft swish leading into it
            continue
        cams = S["cams"]
        if S.get("linear"):
            # baked cameras: side moves = where a side-aligned big/small block starts (camera leaves 0.45 s before)
            last = None
            for T in sorted(S["texts"], key=lambda T: T["t"]):
                if T["just"] in "LR" and T["just"] != last and T["t"] - S["t0"] > 0.9:
                    ev.append((T["t"] - 0.5, "whoosh_cam"))
                if T["look"] != "line":
                    last = T["just"]
            f0 = cams[0]["f"]
        else:
            for a, b in zip(cams, cams[1:]):                  # eased key pairs: a move starts at a, lands at b
                moved = abs(b["x"] - a["x"]) + abs(b["y"] - a["y"]) > 40 or abs(b["f"] - a["f"]) > 0.2
                if b.get("eout") is not None and moved and b["t"] - a["t"] > 0.3 and a["t"] - S["t0"] > 0.2:
                    ev.append((a["t"], "whoosh_cam"))
            f0 = cams[0]["f"]
        if prev_f is not None and f0 > prev_f * 1.2 and S["t0"] > 0.5:
            ev.append((S["t0"], "hit"))                       # punch in on a hard cut
        prev_f, last_talk = f0, S
    # riser into the last big line: peak lands on the first big word of the last scene with one
    for S in reversed(job["scenes"]):
        bigs = [T for T in S["texts"] if T["look"] == "big"]
        if bigs:
            ev.append((min(T["t"] for T in bigs), "riser"))
            break
    # thin out: no two typings closer than 0.12 s, no two whooshes closer than 0.6 s
    ev.sort()
    out = []
    for t, k in ev:
        if t < 0:
            continue
        if any(k2 == k and abs(t - t2) < (0.12 if k == "typing" else 0.6) for t2, k2 in out[-6:]):
            continue
        out.append((round(t, 3), k))
    return out, job

def speech_mask_words(tag, total):
    """50 ms speech flags from the forced-aligned words (energy gating failed: the room tone sits above any threshold)."""
    words = json.loads((HERE / f"{tag}_words.json").read_text())
    n = int(total / 0.05) + 1
    flags = np.zeros(n, bool)
    for w in words:
        a, b = max(0, int((w["t"] - 0.05) / 0.05)), min(n, int((w["e"] + 0.12) / 0.05) + 1)
        flags[a:b] = True
    return flags

def speech_mask(voice, total):
    env = np.sqrt(np.convolve(voice.mean(1) ** 2, np.ones(SR // 20) / (SR // 20), mode="same"))
    on = env > 10 ** (-38 / 20)
    step = SR // 20
    blocks = on[: len(on) // step * step].reshape(-1, step).any(1)       # 50 ms speech flags
    return blocks

def music_keys(blocks, total, bed_gain, tail_from):
    """Volume keys (t, dB): bed under speech, swell in pauses > 0.9 s, up at the head before the first word and
    after the last word, ramps of 0.35 s (down) / 0.6 s (up)."""
    t_step = 0.05
    gaps, i, n = [], 0, len(blocks)
    while i < n:
        if not blocks[i]:
            j = i
            while j < n and not blocks[j]:
                j += 1
            gaps.append((i * t_step, j * t_step))
            i = j
        else:
            i += 1
    keys = [(0.0, bed_gain + (MUSIC_SWELL if not blocks[0] else 0.0))]
    for a, b in gaps:
        if a < 0.05:                                  # head: up until the first word
            keys += [(max(0.0, b - 0.35), bed_gain + MUSIC_SWELL), (b, bed_gain)]
            continue
        if b >= total - 0.1:                          # tail: up after the last word, then out
            keys += [(a, bed_gain), (a + 0.6, bed_gain + MUSIC_SWELL)]
            continue
        if b - a > 0.9:
            keys += [(a + 0.05, bed_gain), (a + 0.6, bed_gain + MUSIC_SWELL * 0.7),
                     (b - 0.35, bed_gain + MUSIC_SWELL * 0.7), (b, bed_gain)]
    # tail: bed held until the last word, then up for what is left (no long ramp across the reel)
    on = np.nonzero(blocks[: int(total / t_step)])[0]
    last = (on[-1] + 1) * t_step if len(on) else 0.0
    keys = [k for k in keys if k[0] <= last]
    keys.append((last, bed_gain))
    if total - last > 0.3:
        keys.append((min(total, last + 0.6), bed_gain + MUSIC_SWELL))
    keys.append((total, bed_gain + (MUSIC_SWELL if total - last > 0.3 else 0.0)))
    keys = sorted(set((round(t, 3), round(g, 2)) for t, g in keys))
    clean = []
    for t, g in keys:
        if clean and t - clean[-1][0] < 0.04:
            clean[-1] = (clean[-1][0], g)
        else:
            clean.append((t, g))
    return clean

def gain_at(keys, t):
    return float(np.interp(t, [k[0] for k in keys], [k[1] for k in keys]))

def mixdown(out, voice, music, mkeys, events, total, peaks):
    n = int(total * SR)
    mix = np.zeros((n, 2), np.float32)
    v = voice[:n]; mix[: len(v)] += v
    m = music[:n]
    g = 10 ** (np.interp(np.arange(len(m)) / SR, [k[0] for k in mkeys], [k[1] for k in mkeys]) / 20)
    fade = np.clip((len(m) - np.arange(len(m))) / (1.5 * SR), 0, 1)       # last 1.5 s fade (also in the XML)
    mix[: len(m)] += m * (g * fade)[:, None]
    cache = {}
    for t, k in events:
        if k not in cache:
            cache[k] = read(SFX / FILES[k])[: int(SFX_DUR[k] * SR)]
        s = cache[k] * 10 ** (SFX_LVL[k] / 20)
        st = int((t - peaks[k]) * SR)
        a, b = max(0, st), min(n, st + len(s))
        if b > a:
            mix[a:b] += s[a - st: b - st]
    peak = np.abs(mix).max()
    trim = min(0.0, -1.0 - 20 * np.log10(peak))
    mix *= 10 ** (trim / 20)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                    "-c:a", "pcm_s24le", str(out)], input=mix.tobytes(), check=True, creationflags=LOW)
    return float(trim)

# ---------------- FCP7 XML ----------------
def url(p):
    return "file://localhost/" + quote(str(p).replace("\\", "/"), safe="/:")

def fileel(fid, path, frames, tb, video, ch=2, w=1080, h=1920):
    med = []
    if video:
        med.append(f"<video><samplecharacteristics><rate><timebase>{tb}</timebase><ntsc>{'TRUE' if tb == 30 else 'FALSE'}</ntsc></rate>"
                   f"<width>{w}</width><height>{h}</height></samplecharacteristics></video>")
    med.append(f"<audio><samplecharacteristics><depth>24</depth><samplerate>{SR}</samplerate></samplecharacteristics>"
               f"<channelcount>{ch}</channelcount></audio>")
    return (f'<file id="{fid}"><name>{Path(path).name}</name><pathurl>{url(path)}</pathurl>'
            f"<rate><timebase>{tb}</timebase><ntsc>{'TRUE' if tb == 30 else 'FALSE'}</ntsc></rate>"
            f"<duration>{frames}</duration><media>{''.join(med)}</media></file>")

def level_filter(db, keys=None, fps=30000 / 1001):
    lin = lambda d: f"{10 ** (d / 20):.6f}"
    kf = ""
    if keys:
        kf = "".join(f"<keyframe><when>{int(round(t * fps))}</when><value>{lin(g)}</value></keyframe>" for t, g in keys)
    return ("<filter><effect><name>Audio Levels</name><effectid>audiolevels</effectid><effectcategory>audiolevels</effectcategory>"
            "<effecttype>audiolevels</effecttype><mediatype>audio</mediatype><parameter><parameterid>level</parameterid>"
            f"<name>Level</name><valuemin>0</valuemin><valuemax>3.98109</valuemax><value>{lin(db)}</value>{kf}</parameter></effect></filter>")

def build_xml(tag, info, render, voice, music, mkeys, events, peaks, total, trim=0.0):
    tb = 25 if tag == "r3" else 30
    fps = 25.0 if tag == "r3" else 30000 / 1001
    ntsc = "FALSE" if tag == "r3" else "TRUE"
    F = lambda s: int(round(s * fps))
    nfr = F(total)
    ids = {}

    def fref(path, frames, video=False):
        key = str(path)
        if key in ids:
            return f'<file id="{ids[key]}"/>'
        ids[key] = f"f{len(ids) + 1}"
        return fileel(ids[key], path, frames, tb, video)

    def clip(cid, name, path, start, end, src_in, src_frames, lvl, keys=None, video=False, fades=None):
        tr = []
        if fades:
            a, b = fades
            if a:
                tr.append(f"<transitionitem><start>{start}</start><end>{start + a}</end><alignment>start-black</alignment>"
                          "<effect><name>Constant Power</name><effectid><id></effectid><effecttype>transition</effecttype>"
                          "<mediatype>audio</mediatype></effect></transitionitem>")
        body = (f'<clipitem id="{cid}"><name>{name}</name><enabled>TRUE</enabled><duration>{src_frames}</duration>'
                f"<rate><timebase>{tb}</timebase><ntsc>{ntsc}</ntsc></rate><start>{start}</start><end>{end}</end>"
                f"<in>{src_in}</in><out>{src_in + end - start}</out>{fref(path, src_frames, video)}"
                + ("" if video else f"<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>")
                + ("" if video or lvl is None else level_filter(lvl, keys, fps)) + "</clipitem>")
        return "".join(tr[:0]) + body

    vid = clip("v1", info["name"], render, 0, nfr, 0, nfr, None, video=True)
    tracks = {"A1 VOICE": [], "A2 MUSIC": [], "A3 SFX TYPING": [], "A4 SFX WHOOSH": [], "A5 SFX HITS + RISER": []}
    vframes = F(dur(voice))
    tracks["A1 VOICE"].append(clip("a_voice", "VOICE", voice, 0, min(nfr, vframes), 0, vframes, trim))
    mframes = F(dur(music))
    mend = min(nfr, mframes)
    # music: clip level 0 dB, the level automation carries bed / swells and the 1.5 s fade out
    mk = [(t, g) for t, g in mkeys if t <= total]
    mk = [(t, g) for t, g in mk if t < total - 1.5] + [(total - 1.5, gain_at(mkeys, total - 1.5)), (total, -60.0)]
    mk = [(t, g + trim) for t, g in mk]
    tracks["A2 MUSIC"].append(clip("a_music", "MUSIC - " + Path(music).stem, music, 0, mend, 0, mframes, 0.0, mk))
    tmap = {"typing": "A3 SFX TYPING", "whoosh_cam": "A4 SFX WHOOSH", "whoosh_broll": "A4 SFX WHOOSH",
            "hit": "A5 SFX HITS + RISER", "riser": "A5 SFX HITS + RISER"}
    lastend = {k: -1 for k in tracks}
    extra = {}
    for n_, (t, k) in enumerate(events):
        st = F(t - peaks[k])
        src_in = 0
        if st < 0:
            src_in, st = -st, 0
        sfr = F(dur(SFX / FILES[k]))
        length = min(F(SFX_DUR[k]) - src_in, nfr - st)
        if length <= 0:
            continue
        tr = tmap[k]
        if st < lastend[tr]:                       # overlap on the same track: put it on a spare track
            tr2 = tr + " B"
            extra.setdefault(tr2, [])
            if st < lastend.get(tr2, -1):
                continue
            extra[tr2].append(clip(f"s{n_}", Path(FILES[k]).stem, SFX / FILES[k], st, st + length, src_in, sfr, SFX_LVL[k] + trim))
            lastend[tr2] = st + length
            continue
        tracks[tr].append(clip(f"s{n_}", Path(FILES[k]).stem, SFX / FILES[k], st, st + length, src_in, sfr, SFX_LVL[k] + trim))
        lastend[tr] = st + length
    order = ["A1 VOICE", "A2 MUSIC", "A3 SFX TYPING", "A3 SFX TYPING B", "A4 SFX WHOOSH", "A4 SFX WHOOSH B",
             "A5 SFX HITS + RISER", "A5 SFX HITS + RISER B"]
    allt = {**tracks, **extra}
    atracks = "".join(f"<track><enabled>TRUE</enabled><locked>FALSE</locked>{''.join(allt[k])}"
                      f"<outputchannelindex>1</outputchannelindex></track>" for k in order if allt.get(k))
    xml = ('<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE xmeml><xmeml version="4"><sequence>'
           f"<name>{info['name']} - MIX</name><duration>{nfr}</duration><rate><timebase>{tb}</timebase><ntsc>{ntsc}</ntsc></rate>"
           "<media><video><format><samplecharacteristics>"
           f"<rate><timebase>{tb}</timebase><ntsc>{ntsc}</ntsc></rate><width>1080</width><height>1920</height>"
           "<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>"
           f"<track>{vid}</track></video><audio><numOutputChannels>2</numOutputChannels>{atracks}</audio></media></sequence></xmeml>")
    names = [k for k in order if allt.get(k)]
    return xml, names

def main():
    peaks = {k: peak_time(k) for k in FILES}
    peaks["typing"] = 0.0                                   # typing starts on the word
    peaks["whoosh_cam"] = min(peaks["whoosh_cam"], 0.45)    # the move starts on the swell, not the tail
    print("sfx peak offsets", {k: round(v, 2) for k, v in peaks.items()})
    report = {}
    for tag, info in REELS.items():
        out = MIX / info["name"]
        out.mkdir(parents=True, exist_ok=True)
        render = ROOT / "EDIT" / f"{info['name']}.mp4"
        total = dur(render)
        voice = out / f"{info['name']}_VOICE.wav"
        import shutil
        if not voice.exists():
            shutil.copyfile(HERE / tag / "stems" / "01_voice.wav", voice)
        music = MIX / "MUSIC" / info["music"]
        events, job = spot(tag)
        V = read(voice)
        Mu = read(music)
        bed_gain = MUSIC_BED - info["lufs"]
        mkeys = music_keys(speech_mask_words(tag, total), total, bed_gain, None)
        trim = mixdown(out / f"{info['name']}_mix_ref.wav", V, Mu, mkeys, events, total, peaks)
        xml, names = build_xml(tag, info, render, voice, music, mkeys, events, peaks, total, trim)
        (out / f"{info['name']}_MIX.xml").write_text(xml, encoding="utf-8")
        (out / "spot.json").write_text(json.dumps(dict(events=events, music_keys=mkeys, bed_gain=bed_gain), indent=0))
        cnt = {}
        for _, k in events:
            cnt[k] = cnt.get(k, 0) + 1
        report[tag] = dict(total=round(total, 2), events=cnt, tracks=names, music_bed_db=round(bed_gain, 1), trim_db=round(trim, 2))
        print(tag, report[tag])
    (MIX / "report.json").write_text(json.dumps(report, indent=1))

if __name__ == "__main__":
    main()
