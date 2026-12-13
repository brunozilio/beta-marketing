"""Cut engine: every cut lands in real silence measured on the waveform (10 ms energy), never on transcript times alone.
- word onset/offset come from SOUND REGIONS (contiguous energy above room tone + 6 dB, split by >= 30 ms of quiet),
  matched to the Scribe word; closures inside a word (<120 ms gap) are bridged, glued breaths are trimmed.
- pauses: kept as recorded up to a limit that depends on the punctuation, longer ones shrink to a target (breaths go).
- every kept interval starts/ends on a 23.976 frame boundary chosen INSIDE the silence (A/V stay frame-exact).
Output: edl.json (intervals in source frames + diagnostics)."""
import json, math, numpy as np
import audio_tools as A
from spec import SHORTS

FPS = A.FPS
GAP_QUIET = 3            # >= 30 ms of quiet splits two sound regions
CLOSURE = 0.12           # a gap shorter than this inside/after a word is a stop closure, not a pause
POLICY = {               # punctuation of the word before the pause: (keep pauses up to, shrink longer ones to)
    "sentence": (0.42, 0.28),
    "comma": (0.38, 0.22),
    "none": (0.28, 0.12),
}
MIN_REMOVE = 0.12        # removing less than this makes a micro jump cut: keep the pause instead
HEAD, TAIL = 0.12, 0.30  # air before the first word / after the last word of the short

def kind(text):
    t = text.rstrip('"\'”’»)')
    if t.endswith(("...", "…")): return "sentence"
    if t[-1:] in ".?!": return "sentence"
    if t[-1:] in ",:;—-": return "comma"
    return "none"

class Clip:
    def __init__(self, clip):
        self.clip = clip
        self.e = A.env(clip)
        self.fl, self.sp = A.levels(clip)
        self.S = self.e >= self.sp - 24
        self.snd = self.e >= self.fl + 6
        self.ws = A.words(clip)
        # sound regions
        k, n, R = 0, len(self.e), []
        while k < n:
            if self.snd[k]:
                s = k; q = 0; j = k
                while j < n:
                    if self.snd[j]: q = 0
                    else:
                        q += 1
                        if q >= GAP_QUIET: break
                    j += 1
                e = j - q + 1 if j < n else n
                R.append([s, e, int(self.S[s:e].sum()) >= 3])
                k = j + 1
            else:
                k += 1
        self.R = R

    def region_at(self, k):
        for r in self.R:
            if r[0] <= k < r[1]: return r
        return None

    def regions_between(self, k0, k1):
        return [r for r in self.R if r[1] > k0 and r[0] < k1]

    # ---------------------------------------------------------------- onset of word i
    def onset(self, i, flags):
        w = self.ws[i]
        prev_end = self.ws[i - 1]["end"] if i > 0 else -1
        k0, k1 = A.t2k(w["start"] - 0.10), A.t2k(min(w["end"], w["start"] + 0.25))
        cand = [r for r in self.regions_between(k0, k1) if r[2]]
        if not cand:
            cand = self.regions_between(k0, k1)
            flags.append(f"onset w{i} '{w['text']}': no strong region")
        if not cand:
            flags.append(f"onset w{i} '{w['text']}': NO SOUND")
            return w["start"], w["start"] - 0.2
        r = cand[0]
        s = r[0]
        # region started inside the previous word -> glued speech: cut in the deepest dip before this word
        if prev_end > 0 and s < A.t2k(prev_end - 0.03):
            a, b = max(A.t2k(prev_end - 0.02), A.t2k(w["start"] - 0.35)), A.t2k(w["start"] + 0.04)
            fs = next((k for k in range(A.t2k(w["start"] - 0.12), A.t2k(w["end"])) if self.S[k]), None)
            if fs is not None and fs - 3 > a and self.e[fs - 4:fs - 1].max() < self.sp - 24:
                d = fs - 2
            else:
                seg = self.e[a:b]
                d = a + int(np.argmin(seg))
            # a detected breath that ends before the word: start right after it (protects an unvoiced s/f/h onset)
            fsk = fs if fs is not None else d
            for b0, b1 in A.breaths(self.clip):
                if b1 * 100 <= fsk and b1 * 100 > d - 20 and b1 * 100 < d:
                    d = A.t2k(b1)
            flags.append(f"GLUED IN w{i} '{w['text']}' to previous '{self.ws[i-1]['text']}': dip {d/100:.2f} ({self.e[d]-self.fl:+.0f} dB over floor)")
            return d / 100, (d - 3) / 100
        # weak lead-in longer than 0.2 s before the first strong frame = a breath glued to the word
        firstS = s + int(np.argmax(self.S[s:r[1]])) if r[2] else s
        if firstS - s > 20:
            s = firstS - 12
            flags.append(f"breath trimmed before w{i} '{w['text']}' ({(firstS - r[0])/100:.2f}s weak lead-in)")
        # a short burst just before (stop release / weak onset) belongs to the word
        while True:
            prv = [q for q in self.R if q[1] <= s and q[1] > s - A.t2k(CLOSURE)]
            if not prv: break
            q = prv[-1]
            if (q[0] < A.t2k(prev_end + 0.03) and prev_end > 0) or (q[1] - q[0]) > 25: break
            if q[2] or (q[1] - q[0]) <= 8:
                s = q[0]; flags.append(f"onset w{i} '{w['text']}' extended over a {(q[1]-q[0])/100:.2f}s burst")
            else:
                break
        fsk = next((k for k in range(s, min(s + 80, len(self.S))) if self.S[k]), s)
        for b0, b1 in A.breaths(self.clip):
            if b1 * 100 > s and b1 * 100 <= fsk + 1 and b0 * 100 < fsk:
                s = max(s, A.t2k(b1)); flags.append(f"breath {b0:.2f}-{b1:.2f} excluded before w{i} '{w['text']}'")
        before = [q for q in self.R if q[1] <= s]
        free_from = before[-1][1] / 100 if before else 0.0
        return s / 100, free_from

    # ---------------------------------------------------------------- offset of word j
    def offset(self, j, flags):
        w = self.ws[j]
        nxt_start = self.ws[j + 1]["start"] if j + 1 < len(self.ws) else 1e9
        k0, k1 = A.t2k(max(w["start"], w["end"] - 0.25)), A.t2k(w["end"] + 0.06)
        cand = [r for r in self.regions_between(k0, k1) if r[2]] or self.regions_between(k0, k1)
        if not cand:
            cand = [r for r in self.R if r[0] < A.t2k(w["end"]) and r[2]][-1:]
            flags.append(f"offset w{j} '{w['text']}': region before Scribe end used")
        r = cand[-1]
        e = r[1]
        if e > A.t2k(nxt_start + 0.03) and nxt_start < 1e8:
            a, b = A.t2k(w["end"] - 0.06), A.t2k(nxt_start + 0.12)
            seg = self.e[a:b]
            d = a + int(np.argmin(seg))
            flags.append(f"GLUED OUT w{j} '{w['text']}' to next '{self.ws[j+1]['text']}': dip {d/100:.2f} ({self.e[d]-self.fl:+.0f} dB over floor)")
            return d / 100, (d + 1) / 100
        lastS = (r[0] + len(self.S[r[0]:e]) - 1 - int(np.argmax(self.S[r[0]:e][::-1]))) if r[2] else e - 1
        if e - lastS > 30:
            e = lastS + 15
            flags.append(f"tail trimmed after w{j} '{w['text']}' ({(r[1] - lastS)/100:.2f}s weak tail)")
        # closure: another sound region right after, still before the next word -> same word
        while True:
            nx = [q for q in self.R if q[0] >= e and q[0] < e + A.t2k(CLOSURE)]
            if not nx: break
            q = nx[0]
            if q[0] >= A.t2k(nxt_start - 0.04) or q[1] > A.t2k(nxt_start + 0.02) or (q[1] - q[0]) > 30: break
            if q[2] or (q[1] - q[0]) <= 8:
                e = q[1]; flags.append(f"offset w{j} '{w['text']}' extended over a closure ({(q[1]-q[0])/100:.2f}s more)")
            else:
                break
        lsk = next((k for k in range(e - 1, max(e - 120, 0), -1) if self.S[k]), e)
        for b0, b1 in A.breaths(self.clip):
            if b0 * 100 >= lsk - 1 and b0 * 100 < e:
                flags.append(f"breath {b0:.2f}-{b1:.2f} excluded after w{j} '{w['text']}'")
                e = A.t2k(b0); break
        after = [q for q in self.R if q[0] >= e]
        free_to = after[0][0] / 100 if after else len(self.e) / 100
        return e / 100, free_to

def snap(t, lo, hi, prefer):
    """frame boundary (time = f/FPS) inside [lo, hi] closest to t; if none fits, the side given by `prefer`"""
    fa, fb = math.ceil(lo * FPS - 1e-9), math.floor(hi * FPS + 1e-9)
    if fa <= fb:
        f = min(max(round(t * FPS), fa), fb)
        return f, True
    return (fb if prefer == "early" else fa), False

def build(sh):
    C = Clip(sh["clip"])
    ws = C.ws
    flags, cuts = [], []
    segs = []          # kept source intervals (seconds), before snapping, with snapping ranges
    for pi, (i, j) in enumerate(sh["pieces"]):
        idx = [k for k in range(i, j + 1) if ws[k]["type"] == "word"]
        on, free_before = C.onset(idx[0], flags)
        cur = dict(on=on, free_before=free_before, first=idx[0])
        # internal pauses
        for a, b in zip(idx, idx[1:]):
            off_a, free_after_a = C.offset(a, [])
            on_b, free_before_b = C.onset(b, [])
            gap = on_b - off_a
            keep, target = POLICY[kind(ws[a]["text"])]
            if gap > keep and gap - target >= MIN_REMOVE:
                tail = min(target * 0.55, max(free_after_a - off_a - 0.015, 0))
                lead = min(target - tail, max(on_b - free_before_b - 0.015, 0))
                cur.update(off=off_a, free_after=free_after_a, last=a, out_at=off_a + tail)
                segs.append(cur)
                cuts.append(dict(kind="pause", at=ws[a]["text"] + " | " + ws[b]["text"], src_gap=round(gap, 2), new_gap=round(tail + lead, 2)))
                cur = dict(on=on_b, free_before=free_before_b, first=b, in_at=on_b - lead)
        off, free_after = C.offset(idx[-1], flags)
        cur.update(off=off, free_after=free_after, last=idx[-1])
        segs.append(cur)
        cur["piece_end"] = True
    # piece joins and the head/tail of the short
    for k, s in enumerate(segs):
        if k == 0:
            s["in_at"] = s["on"] - min(HEAD, max(s["on"] - s["free_before"] - 0.015, 0))
        elif "in_at" not in s:
            prev = segs[k - 1]
            keep, target = POLICY[kind(ws[prev["last"]]["text"])]
            avail_t = max(prev["free_after"] - prev["off"] - 0.015, 0)
            avail_l = max(s["on"] - s["free_before"] - 0.015, 0)
            tail = min(target * 0.55, avail_t); lead = min(target - tail, avail_l); tail = min(target - lead, avail_t)
            prev["out_at"] = prev["off"] + tail
            s["in_at"] = s["on"] - lead
            cuts.append(dict(kind="take", at=ws[prev["last"]]["text"] + " | " + ws[s["first"]]["text"], new_gap=round(tail + lead, 2)))
        if k == len(segs) - 1:
            s["out_at"] = s["off"] + min(TAIL, max(s["free_after"] - s["off"] - 0.015, 0))
    # snap to frames inside the silence
    iv = []
    for s in segs:
        lo_in, hi_in = s["free_before"] + 0.005, s["on"] - 0.012
        f0, ok0 = snap(s["in_at"], lo_in, hi_in, "early")
        lo_out, hi_out = s["off"] + 0.012, s["free_after"] - 0.005
        f1, ok1 = snap(s["out_at"], lo_out, hi_out, "late")
        if not ok0: flags.append(f"IN frame outside silence at '{ws[s['first']]['text']}' ({s['free_before']:.3f}..{s['on']:.3f}) -> {f0/FPS:.3f}")
        if not ok1: flags.append(f"OUT frame outside silence at '{ws[s['last']]['text']}' ({s['off']:.3f}..{s['free_after']:.3f}) -> {f1/FPS:.3f}")
        txt = " ".join(w["text"] for w in ws[s["first"]:s["last"] + 1] if w["type"] == "word")
        iv.append(dict(f0=f0, f1=f1, on=round(s["on"], 3), off=round(s["off"], 3), first=s["first"], last=s["last"], text=txt))
    # sanity: increasing within a piece, minimum length
    for a, b in zip(iv, iv[1:]):
        if b["f0"] < a["f1"] and abs(b["first"] - a["last"]) < 3:
            flags.append(f"OVERLAP between '{a['text'][-30:]}' and '{b['text'][:30]}'")
    for x in iv:
        if (x["f1"] - x["f0"]) / FPS < 0.6:
            flags.append(f"SHORT interval {(x['f1']-x['f0'])/FPS:.2f}s: '{x['text']}'")
    frames = sum(x["f1"] - x["f0"] for x in iv)
    return dict(n=sh["n"], name=sh["name"], clip=sh["clip"], intervals=iv, cuts=cuts, flags=flags,
                frames=frames, seconds=round(frames / FPS, 2))

if __name__ == "__main__":
    import sys
    only = [int(a) for a in sys.argv[1:]]
    out = []
    for sh in SHORTS:
        if only and sh["n"] not in only: continue
        r = build(sh)
        out.append(r)
        print(f"\n#{r['n']:02d} {r['name']} ({r['clip']}): {len(r['intervals'])} intervals, {r['seconds']:.1f}s, "
              f"{sum(1 for c in r['cuts'] if c['kind']=='pause')} pause cuts, {sum(1 for c in r['cuts'] if c['kind']=='take')} take joins")
        for f in r["flags"]: print("   !", f)
    if not only:
        json.dump(out, open("edl.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("\nedl.json written")
