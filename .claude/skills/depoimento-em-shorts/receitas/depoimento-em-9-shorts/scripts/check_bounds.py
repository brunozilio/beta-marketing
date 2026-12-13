"""For every piece in resolved.json: is there a real silence right before its first word and right after its last word?
Prints the offending pieces with the nearest safe alternative boundaries (word index and text)."""
import json, sys
import numpy as np
from wordtools import words
from build_cuts import rms

THR = 0.06

def speech_level(take, t0, t1):
    r = rms(take)
    return np.percentile(r[int(t0 * 100):int(t1 * 100) + 1], 80)

def dip(take, t0, t1, sp):
    r = rms(take)
    a, b = int(t0 * 100), int(t1 * 100) + 1
    return r[a:b].min() / sp if b > a else 9

def start_dip(take, k, sp):
    ws = words(take)
    return dip(take, ws[k]["start"] - 0.18, ws[k]["start"] + 0.03, sp)

def end_dip(take, k, sp):
    ws = words(take)
    return dip(take, ws[k]["end"] - 0.03, ws[k]["end"] + 0.22, sp)

res = json.load(open("resolved.json", encoding="utf-8"))
only = sys.argv[1:] or list(res)
bad = 0
for n in only:
    for bi, b in enumerate(res[n]["beats"]):
        for pi, p in enumerate(b["pieces"]):
            t, i, j = p["take"], p["i"], p["j"]
            ws = words(t)
            sp = speech_level(t, ws[i]["start"], ws[j]["end"])
            r = rms(t); lo_win = r[int((ws[i]["start"] - 0.6) * 100):int((ws[j]["end"] + 0.9) * 100)]
            thr = max(THR, min(0.10, 1.8 * np.percentile(lo_win, 10) / sp))   # same room-tone adaptation as energy_cut
            ds, de = start_dip(t, i, sp), end_dip(t, j, sp)
            if ds <= thr and de <= thr:
                continue
            bad += 1
            print(f"{n[:4]} b{bi}p{pi} {t} thr={thr:.2f} start={ds:.2f} end={de:.2f} | {p['text'][:50]!r} … {p['text'][-40:]!r}")
            if ds > thr:
                alts = [(k, start_dip(t, k, sp)) for k in range(max(i - 6, 0), min(i + 6, j))]
                print("    start alts:", [(k - i, ws[k]["text"], round(d, 2)) for k, d in alts if d <= thr])
            if de > thr:
                alts = [(k, end_dip(t, k, sp)) for k in range(max(j - 6, i), min(j + 7, len(ws)))]
                print("    end alts:  ", [(k - j, ws[k]["text"], round(d, 2)) for k, d in alts if d <= thr])
print("BAD", bad)
