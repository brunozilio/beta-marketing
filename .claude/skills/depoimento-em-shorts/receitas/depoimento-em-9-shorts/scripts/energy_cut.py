"""Energy-based cutting: every cut lands inside a real silence of the audio (not Scribe's compressed word gaps)."""
import numpy as np
from wordtools import words, norm
THR = 0.06          # silence = below 6% of the piece's speech level
LEAD = 0.12         # air kept before a phrase
TAIL = 0.28         # air kept after a phrase
KEEP_PAUSE = 0.4    # a long pause is shortened to this
PAUSE_MAX = 0.8
from proj import START_AT, END_AT   # hand-measured cut points live in _EDIT/overrides.json

def regions(r, a, b, thr):
    m = r[a:b] < thr
    out, k = [], 0
    while k < len(m):
        if m[k]:
            e = k
            while e < len(m) and m[e]: e += 1
            if e - k >= 5:  # >= 50 ms
                out.append(((a + k) / 100, (a + e) / 100))
            k = e
        else:
            k += 1
    return out

def piece_intervals(take, i, j, keep, rms_fn, tail=TAIL):
    ws = words(take)
    r = rms_fn(take)
    s0, e0 = ws[i]["start"], ws[j]["end"]
    sp = np.percentile(r[int(s0 * 100):int(e0 * 100) + 1], 80)
    lo_win = r[int((s0 - 0.6) * 100):int((e0 + 0.9) * 100)]
    thr = max(THR * sp, min(0.10 * sp, 1.8 * np.percentile(lo_win, 10)))   # adapt to room tone
    R = regions(r, int((s0 - 0.6) * 100), int((e0 + 0.9) * 100), thr)
    spk = ws[keep[0]]["speaker_id"]
    others = [(w["start"], w["end"]) for w in ws[i:j + 1] if w["speaker_id"] != spk]

    # start: silence ending right before the first word
    forced = START_AT.get((take, round(s0, 2)))
    pre = [] if forced else [g for g in R if g[1] <= s0 + 0.08 and g[1] >= s0 - 0.35]
    if pre:
        g = max(pre, key=lambda g: g[1]); start = max(g[0], min(min(g[1], s0) - LEAD, g[1] - 0.04)); pre_sil = (g[0], min(g[1], s0))
    elif forced:
        start = forced; pre_sil = (forced, forced)
    else:
        seg = r[int((s0 - 0.2) * 100):int((s0 + 0.03) * 100) + 1]; start = s0 - 0.2 + np.argmin(seg) / 100; pre_sil = (start, start)
    # end: silence starting right after the last main word; include partner interjections that follow closely
    # partner interjection right after ("mm-hmm", "yeah"): include it only if it's a lone interjection;
    # if the partner starts an actual sentence, stop before them
    last = e0
    INTERJ = {"mmhmm", "mm", "yeah", "right", "uhhuh", "yep", "okay", "mhm"}
    fol = [w for w in ws[j + 1:j + 6]]
    if fol and fol[0]["speaker_id"] != spk and fol[0]["start"] - e0 < 0.3:
        run = []
        for w in fol:
            if w["speaker_id"] == spk: break
            if run and w["start"] - run[-1]["end"] > 0.3: break
            run.append(w)
        if all(norm(w["text"]).replace("'", "") in INTERJ for w in run) and len(run) <= 2:
            last = run[-1]["end"]
    forced_end = END_AT.get((take, round(e0, 2)))
    nxt_any = next((w["start"] for w in ws[j + 1:] if w["start"] > last), last + 5)
    # Scribe word ends run ~0.1-0.15 s late: accept a silence that starts a bit before the reported end
    post = [g for g in R if g[0] >= max(last - 0.25, ws[j]["start"] + 0.12) and g[0] <= min(last + 0.4, nxt_any)]
    if forced_end:
        end = sil_end = forced_end
    elif post:
        g = min(post, key=lambda g: g[0]); sil_end = min(g[1] - 0.04, nxt_any - 0.06); end = max(g[0] + 0.01, min(sil_end, max(g[0], last) + tail))
    else:
        seg = r[int((last - 0.03) * 100):int((last + 0.25) * 100) + 1]; end = last - 0.03 + np.argmin(seg) / 100; sil_end = end

    cuts = []
    # removal blocks (fillers / stutters / cut-offs) that are bounded by silence on both sides
    kept = set(keep)
    main = [k for k in range(i, j + 1) if ws[k]["speaker_id"] == spk]
    block = []
    for k in main + [None]:
        if k is not None and k not in kept:
            block.append(k); continue
        if block:
            a, b = block[0], block[-1]
            before = [g for g in R if ws[a]["start"] - 0.4 <= g[1] <= ws[a]["start"] + 0.06]
            after = [g for g in R if ws[b]["end"] - 0.06 <= g[0] <= ws[b]["end"] + 0.4]
            if before and after:
                gb = max(before, key=lambda g: g[1]); ga = min(after, key=lambda g: g[0])
                c0 = gb[0] + min(0.1, (gb[1] - gb[0]) / 2); c1 = ga[1] - min(0.1, (ga[1] - ga[0]) / 2)
                # never take kept words with it: when the filler is glued to the next words, the first silence
                # "after" it can sit after them (Don: "Um, it would tell you" lost "it would")
                kept_in = any(c0 < (ws[m]["start"] + ws[m]["end"]) / 2 < c1 for m in kept if i <= m <= j)
                if c1 > c0 and not kept_in and not any(o0 < c1 and o1 > c0 for o0, o1 in others):
                    cuts.append((c0, c1))
            block = []
    # long pauses
    for g in R:
        if g[0] > start and g[1] < end and g[1] - g[0] > PAUSE_MAX:
            c0, c1 = g[0] + KEEP_PAUSE / 2, g[1] - KEEP_PAUSE / 2
            if not any(o0 < c1 and o1 > c0 for o0, o1 in others):
                cuts.append((c0, c1))
    cuts.sort()
    merged = []
    for c in cuts:
        if merged and c[0] <= merged[-1][1]: merged[-1] = (merged[-1][0], max(merged[-1][1], c[1]))
        else: merged.append(c)
    iv, cur = [], start
    for c0, c1 in merged:
        if c0 > cur and c1 < end:
            iv.append((cur, c0)); cur = c1
    iv.append((cur, end))
    out = []
    for n_, (a, b) in enumerate(iv):
        txt = " ".join(w["text"] for w in ws[i:j + 1] if w["speaker_id"] == spk and a <= (w["start"] + w["end"]) / 2 <= b)
        if txt:
            nxt = next((w["start"] for w in ws if w["start"] > b), b + 2)
            sil = [(g[0] + g[1]) / 2 for g in R if g[0] > a + 0.5 and g[1] < b - 0.5 and g[1] - g[0] >= 0.15]
            d = dict(take=take, t0=a, t1=b, text=txt, next_start=nxt, silences=sil)
            # silence the cut may move within: [lo_start, t0] at the head, [t1, hi_end] at the tail
            d["lo_start"] = pre_sil[0] if n_ == 0 else a
            d["hi_end"] = sil_end if n_ == len(iv) - 1 else b
            out.append(d)
    return out
