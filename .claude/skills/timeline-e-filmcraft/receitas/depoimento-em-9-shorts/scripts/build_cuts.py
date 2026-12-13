"""Turn resolved.json (word-level beats) into frame-accurate edit decisions.

- drops fillers (um/uh), cut-off words, immediate stutter repeats and other-speaker interjections
- tightens pauses longer than PAUSE_MAX
- snaps every cut to the quietest 10 ms of audio inside the gap, so no word is clipped
- alternates Cam A / Cam B at every cut (min shot length), falling back when a camera has no coverage
"""
import json, re
import numpy as np
from scipy.io import wavfile
from wordtools import words, norm

FPS = 24000 / 1001
PAUSE_MAX = 0.55      # pauses longer than this inside a piece are cut
HOOK_HOLD = 0.45      # extra room tone after the hook (dramatic beat)
MIN_SHOT = 1.2        # don't switch angle again before this many seconds
# per-short overrides ("gentle" = only cut in real silence, keep natural pauses, slower angle changes)
GENTLE = dict(gentle=True, min_shot=4.0, bridge_max=1.6)
CFG = {}   # per-short overrides, e.g. {"AG1_...": dict(GENTLE, max_front=12.0)}
FILLERS = {"um", "uh", "uhm", "umm", "er", "mm", "mmhmm", "hmm", "uhhuh"}

sync = json.load(open("sync.json"))
from proj import CAM, FRONT, MASTER as ZOOM, AUDIO_PATCH, P as PROJ   # per-project maps from _EDIT/project.json
# "analysis_band": [300, 4000] measures energy on the speech band only, for a steady room tone (HVAC) that would
# otherwise sit near the silence threshold (Shannon Hay / Don: full band SNR ~18 dB, speech band ~25 dB).
# Only the silence analysis changes; the audio in the edit is untouched.
BAND = PROJ.get("analysis_band")
# "fillers": replaces the English filler set for another language (Portuguese: "um" is an article there,
# so it must not be dropped; "hã"/"ééé" are the fillers). Words are compared after wordtools.norm (accents folded).
if PROJ.get("fillers") is not None:
    FILLERS = set(PROJ["fillers"])
# "keep_repeats": words whose doubling is idiomatic, not a stutter (Portuguese "o que que é", "não, não")
KEEP_REPEATS = set(PROJ.get("keep_repeats", []))

def cam_options(take):
    As, bs = CAM[take]
    s = sync[take]
    opts = {"A": [("A", a, s["A_" + a]["zoom_minus_cam_sec"], s["A_" + a]["cam_len"]) for a in As],
            "B": [("B", b, s["B_" + b]["zoom_minus_cam_sec"], s["B_" + b]["cam_len"]) for b in bs]}
    return opts

def coverage(take, cam, t0, t1):
    for (c, f, off, ln) in cam_options(take)[cam]:
        if t0 - off >= 0.05 and t1 - off <= ln - 0.05:
            return (c, f, off)
    return None

_rms = {}
def rms(take):
    if take not in _rms:
        sr, x = wavfile.read(f"audio16k/{take}.wav")
        x = x.astype(np.float32)
        if BAND:
            from scipy.signal import butter, sosfiltfilt
            x = sosfiltfilt(butter(4, BAND, btype="band", fs=sr, output="sos"), x).astype(np.float32)
        hop = sr // 100
        n = len(x) // hop
        _rms[take] = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-9)
    return _rms[take]

def quietest(take, lo, hi, prefer):
    """time of the quietest 10ms frame in [lo, hi]; ties broken toward `prefer`."""
    r = rms(take)
    a, b = int(max(lo, 0) * 100), int(hi * 100)
    if b <= a:
        return prefer
    seg = r[a:b + 1]
    floor = seg.min()
    cand = np.where(seg <= floor * 1.6 + 1.0)[0]
    best = min(cand, key=lambda k: abs((a + k) / 100 - prefer))
    return (a + best) / 100 + 0.005

def is_filler(w):
    return norm(w["text"]).replace("'", "") in FILLERS

def keep_words(take, i, j):
    ws = words(take)
    rng = list(range(i, j + 1))
    spk = max(set(ws[k]["speaker_id"] for k in rng), key=lambda s: sum(ws[k]["speaker_id"] == s for k in rng))
    keep = []
    for n, k in enumerate(rng):
        w = ws[k]
        t = w["text"]
        if w["speaker_id"] != spk:
            continue                      # interjection from someone else
        if is_filler(w):
            continue
        stem = norm(t).rstrip("-")
        if t.rstrip('",.?!').endswith("-") and n < len(rng) - 1:
            nxt_w = next((ws[m] for m in rng[n + 1:] if ws[m]["speaker_id"] == spk), None)
            if len(stem) <= 2 or (nxt_w and norm(nxt_w["text"]).startswith(stem[:2])):
                continue                  # cut-off word that gets restarted
        nxt = next((ws[m] for m in rng[n + 1:] if ws[m]["speaker_id"] == spk and not is_filler(ws[m])), None)
        if (nxt is not None and norm(t) == norm(nxt["text"]) and nxt["start"] - w["end"] < 0.6
                and norm(t) not in KEEP_REPEATS and not t.rstrip("\"'").endswith((".", "?", "!"))):
            continue                      # stutter repeat ("we, we"); a sentence end + the same word opening the next one
                                          # is not a stutter ("contado pra eles. Eles dizem", "Recomendo. Recomendo.")
        keep.append(k)
    return keep

def restore_glued(take, i, j, keep, min_gap=0.12):
    """put back removed main-speaker words that are not separated from the kept speech by real silence"""
    ws = words(take)
    kept = set(keep)
    spk_words = [k for k in range(i, j + 1) if ws[k]["speaker_id"] == ws[keep[0]]["speaker_id"]]
    blocks, cur = [], []
    for k in spk_words:
        if k in kept:
            if cur: blocks.append(cur); cur = []
        else:
            cur.append(k)
    if cur: blocks.append(cur)
    for bl in blocks:
        before = max((k for k in kept if k < bl[0]), default=None)
        after = min((k for k in kept if k > bl[-1]), default=None)
        gap_b = ws[bl[0]]["start"] - ws[before]["end"] if before is not None else 9
        gap_a = ws[after]["start"] - ws[bl[-1]]["end"] if after is not None else 9
        if gap_b < min_gap or gap_a < min_gap:
            kept.update(bl)
    return sorted(kept)

def runs_for_piece(take, i, j, cfg=None):
    cfg = cfg or {}
    gentle = cfg.get("gentle", False)
    pause_max = cfg.get("pause_max", PAUSE_MAX)
    ws = words(take)
    keep = keep_words(take, i, j)
    if gentle:
        from energy_cut import piece_intervals
        return piece_intervals(take, i, j, keep, rms)
    runs = []
    cur = [keep[0]]
    for k in keep[1:]:
        prev = cur[-1]
        contiguous = all(m in keep or ws[m]["speaker_id"] != ws[prev]["speaker_id"] for m in range(prev + 1, k))
        if gentle and any(ws[m]["speaker_id"] != ws[prev]["speaker_id"] for m in range(prev + 1, k)):
            contiguous = True             # someone answers in between: keep the exchange intact
        gap = ws[k]["start"] - ws[prev]["end"]
        if contiguous and gap <= pause_max:
            cur.append(k)
        else:
            runs.append(cur)
            cur = [k]
    runs.append(cur)
    out = []
    for r in runs:
        s, e = ws[r[0]]["start"], ws[r[-1]]["end"]
        prev_end = ws[r[0] - 1]["end"] if r[0] > 0 else 0
        next_start = ws[r[-1] + 1]["start"] if r[-1] + 1 < len(ws) else e + 1
        if gentle:
            spk = ws[r[0]]["speaker_id"]
            prev_main = next((ws[m]["end"] for m in range(r[0] - 1, -1, -1) if ws[m]["speaker_id"] == spk), 0)
            next_main = next((ws[m]["start"] for m in range(r[-1] + 1, len(ws)) if ws[m]["speaker_id"] == spk), e + 2)
            half = cfg.get("pause_keep", 0.5) / 2
            # other speaker talking right after: include the whole interjection if it fits, else stop before it
            lim = min(next_main - 0.04, e + max(half + 0.1, 0.45))
            for m in range(r[-1] + 1, len(ws)):
                w = ws[m]
                if w["start"] > lim or w["speaker_id"] == spk: break
                lim = min(next_main - 0.04, w["end"] + 0.15) if w["end"] + 0.15 < next_main - 0.04 else max(e + 0.08, w["start"] - 0.03)
            cs = quietest(take, max(prev_main - 0.06, s - max(half, 0.3)), s + 0.01, s - 0.05)
            ce = quietest(take, e + 0.08, max(lim, e + 0.1), min(e + half, lim))
            next_start = next_main
        else:
            cs = quietest(take, max(prev_end + 0.01, s - 0.22), s - 0.01, s - 0.06)
            ce = quietest(take, e + 0.01, min(next_start - 0.01, e + 0.28), e + 0.08)
        out.append(dict(take=take, t0=cs, t1=ce, text=" ".join(ws[m]["text"] for m in r), next_start=next_start))
    return out

def _text_between(take, a, b, fallback):
    ws = [w["text"] for w in words(take) if w["type"] == "word" and a <= (w["start"] + w["end"]) / 2 <= b]
    return " ".join(ws) or fallback

try:
    ADJ = json.load(open("adjust.json", encoding="utf-8"))
except FileNotFoundError:
    ADJ = {}

def build(name, short):
    adj = ADJ.get(name, {})
    cfg = dict(CFG.get(name, GENTLE), **short.get("cfg", {}))   # gentle for every short; spec "cfg" overrides knobs
    min_shot = cfg.get("min_shot", MIN_SHOT)
    segs = []
    for bi, b in enumerate(short["beats"]):
        for pi, p in enumerate(b["pieces"]):
            for r in runs_for_piece(p["take"], p["i"], p["j"], cfg):
                r.update(beat=bi, who=b["who"], hook=b["hook"], piece=(bi, pi))
                key = f'{r["take"]}|{r["text"]}'
                if key in adj:
                    r["t0"] += adj[key].get("start", 0)
                    r["t1"] -= adj[key].get("end", 0)
                segs.append(r)
    if cfg.get("gentle"):
        # bridge cuts inside a piece when the current shot is still too short to change angle (no jump cuts)
        merged = []
        shot_len = 0.0
        for r in segs:
            if merged:
                p = merged[-1]
                gap = r["t0"] - p["t1"]
                short_tail = r["t1"] - r["t0"] < 3.0           # a 1-2 s leftover after a removed pause would flash an angle
                if p["piece"] == r["piece"] and 0 <= gap and ((gap <= cfg.get("bridge_max", 1.5) and shot_len < min_shot)
                                                              or (gap <= cfg.get("bridge_tail", 1.8) and short_tail)):
                    shot_len += r["t1"] - p["t1"]
                    p["silences"] = p.get("silences", []) + [(p["t1"] + r["t0"]) / 2] + r.get("silences", [])
                    p["t1"] = r["t1"]; p["text"] += " " + r["text"]; p["next_start"] = r["next_start"]; p["hi_end"] = r.get("hi_end", r["t1"])
                    continue
            merged.append(dict(r))
            shot_len = r["t1"] - r["t0"]
        segs = merged
        segs[-1]["t1"] = min(segs[-1]["t1"] + 0.4, segs[-1].get("hi_end", segs[-1]["t1"]) - 0.03, segs[-1]["next_start"] - 0.05)
        # angle plan: the FRONTAL camera carries the short; the lateral one is a 4-6 s insert.
        # every real cut (time removed) switches angle; long shots switch at a silence without removing time
        split = []
        cam = None
        for r in segs:
            front = FRONT[r["take"]]; lat = "A" if front == "B" else "B"
            want = front if cam is None else (lat if cam == front else front)
            oth = lambda c: "A" if c == "B" else "B"
            if coverage(r["take"], want, r["t0"], r["t1"]) is None and coverage(r["take"], oth(want), r["t0"], r["t1"]):
                want = oth(want)          # that angle isn't rolling here: the plan follows the camera actually used
            sil = sorted(set(r.get("silences", [])))
            cur = dict(r)
            while True:
                d = cur["t1"] - cur["t0"]
                hold = cfg.get("lat_hold", PROJ.get("lat_hold"))   # project.json "lat_hold": 9.5 -> a lateral run up to 9.5 s stays
                if want == lat and d > 7.0 and hold and d <= hold:  # whole instead of lateral 5 s + a 3-4 s frontal flash
                    cand = []                                        # (Rickson Amorim: B4.6 A4.3 B4.3 read as frantic)
                elif want == lat and d > 7.0:
                    cand = [t for t in sil if cur["t0"] + 3.5 <= t <= min(cur["t0"] + 6.5, cur["t1"] - 3.0)]; target = cur["t0"] + 5.0
                    if not cand:   # no pause: the audio is untouched by an angle switch, so take the quietest 10 ms around 5 s
                        cand = [quietest(cur["take"], cur["t0"] + 4.0, min(cur["t0"] + 6.5, cur["t1"] - 3.0), target)]
                elif want == front and d > cfg.get("max_front", 16.0):
                    cand = [t for t in sil if cur["t0"] + 8.0 <= t <= cur["t1"] - 4.0]; target = cur["t0"] + 11.0
                    if not cand and d > 22.0:
                        cand = [quietest(cur["take"], cur["t0"] + 9.0, cur["t0"] + 13.0, target)]
                else:
                    cand = []
                if not cand:
                    break
                t = min(cand, key=lambda x: abs(x - target))
                if coverage(cur["take"], oth(want), t, min(t + 4.0, cur["t1"])) is None:
                    break                 # the other angle isn't rolling there: no switch
                a = dict(cur); a["t1"] = t; a["next_start"] = t; a["hi_end"] = t; a["text"] = _text_between(a["take"], a["t0"], t, cur["text"])
                a["pause_after"] = False; a["want"] = want
                split.append(a)
                cur = dict(cur); cur["t0"] = t; cur["lo_start"] = t; cur["text"] = _text_between(cur["take"], t, cur["t1"], cur["text"])
                cur["seamless"] = True
                want = front if want == lat else lat
            cur["want"] = want
            split.append(cur)
            cam = want
        segs = split
    # hook hold: breathe after the last hook segment
    last_hook = max(k for k, s in enumerate(segs) if s["hook"])
    s = segs[last_hook]
    s["t1"] = min(s["t1"] + HOOK_HOLD, s.get("hi_end", s["next_start"]) - 0.03, s["next_start"] - 0.05)
    s["pause_after"] = True
    # frames
    rec = 0
    cam = "A"
    last_switch = -1e9
    out = []
    for k, s in enumerate(segs):
        if cfg.get("gentle") and not s.get("seamless"):
            lo = s.get("lo_start", s["t0"])
            f0 = int(np.floor(s["t0"] * FPS))
            if f0 / FPS < lo - 0.005: f0 = int(np.ceil(lo * FPS))
        else:
            f0 = int(np.floor(s["t0"] * FPS))
        if cfg.get("gentle"):
            hi = s.get("hi_end", s["t1"])
            f1 = int(np.ceil(s["t1"] * FPS))
            if f1 / FPS > hi + 0.005: f1 = int(np.floor(hi * FPS))
        else:
            f1 = int(np.ceil(s["t1"] * FPS))
        if out and out[-1]["take"] == s["take"] and out[-1]["zf0"] <= f0 < out[-1]["zf1"]:
            f0 = out[-1]["zf1"]            # never overlap the previous piece of the same take
        if f1 - f0 < 3:
            continue
        want = s.get("want") or (FRONT[s["take"]] if k == 0 else ("B" if cam == "A" else "A"))
        t0, t1 = f0 / FPS, f1 / FPS
        cov = coverage(s["take"], want, t0, t1) or coverage(s["take"], "B" if want == "A" else "A", t0, t1)
        assert cov, (name, s)
        pv = out[-1] if out else None
        if (pv and pv["take"] == s["take"] and pv["cam"] == cov[0] and pv["piece"] == s["piece"] and 0 < f0 - pv["zf1"] <= 3.0 * FPS
                and coverage(s["take"], cov[0], pv["zf0"] / FPS, t1) and coverage(s["take"], cov[0], pv["zf0"] / FPS, t1)[1] == pv["cam_file"]):
            # only one angle rolling here (Shannon Hay: Cam A stopped 84 s before the end of T06): cutting out the pause
            # would be a jump cut, so keep it and extend the shot
            rec += f1 - pv["zf1"]; pv["cf1"] += f1 - pv["zf1"]; pv["zf1"] = f1; pv["text"] += " " + s["text"]
            pv["pause_after"] = pv["pause_after"] or s.get("pause_after", False)
            continue
        if cov[0] != cam or k == 0:
            last_switch = rec
        cam = cov[0]
        c, f, off = cov
        cf0 = f0 - int(round(off * FPS))
        out.append(dict(take=s["take"], zoom=ZOOM[s["take"]], zf0=f0, zf1=f1, cam=c, cam_file=f,
                        cf0=cf0, cf1=cf0 + (f1 - f0), rec=rec, beat=s["beat"], who=s["who"], piece=s["piece"],
                        hook=s["hook"], pause_after=s.get("pause_after", False), text=s["text"]))
        rec += f1 - f0
    for (pt, dst_s, src_s, dur_s, gain, *_) in AUDIO_PATCH:   # director pickups over a mumbled word (audio only)
        d0, n, s0 = int(round(dst_s * FPS)), int(round(dur_s * FPS)), int(round(src_s * FPS))
        for g in out:
            if g["take"] == pt and g["zf0"] <= d0 and d0 + n <= g["zf1"]:
                g["a1_patch"] = dict(src_f0=s0, src_f1=s0 + n, dst_f0=d0, dst_f1=d0 + n, gain_db=gain)
    return out, rec

if __name__ == "__main__":
    res = json.load(open("resolved.json", encoding="utf-8"))
    allcuts = {}
    for name, short in res.items():
        segs, total = build(name, short)
        allcuts[name] = dict(kind=short["kind"], title=short["title"], total_frames=total, segs=segs)
        sw = sum(1 for a, b in zip(segs, segs[1:]) if a["cam"] != b["cam"])
        print(f"{name:34s} {total / FPS:6.1f}s  cuts={len(segs) - 1:3d}  angle_switches={sw}")
    json.dump(allcuts, open("cuts.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
