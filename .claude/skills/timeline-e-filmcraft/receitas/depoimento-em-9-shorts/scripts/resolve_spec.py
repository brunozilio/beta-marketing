import json, os, sys
sys.path.insert(0, os.getcwd())   # shorts_spec.py lives in the project _EDIT folder
from wordtools import find, words, text
from shorts_spec import SHORTS

out = {}
errs = []
for name, s in SHORTS.items():
    tot = 0
    beats = []
    for bi, b in enumerate(s["beats"]):
        rp = []
        for (t, a, na, bb, nb) in b["pieces"]:
            try:
                i = find(t, a, na, win=8)
                j = find(t, bb, nb, win=8, last=True)
                if j < i:
                    raise ValueError(f"end before start {t} {a}|{bb}")
                ws = words(t)
                rp.append(dict(take=t, i=i, j=j, start=ws[i]["start"], end=ws[j]["end"], text=text(t, i, j)))
                tot += ws[j]["end"] - ws[i]["start"]
            except Exception as e:
                errs.append(f"{name} beat{bi}: {e}")
        beats.append(dict(who=b["who"], hook=b.get("hook", False), pieces=rp))
    out[name] = dict(kind=s["kind"], title=s["title"], beats=beats, raw_dur=tot, cfg=s.get("cfg", {}))   # per-short engine knobs

json.dump(out, open("resolved.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for e in errs:
    print("ERR", e)
for n, s in out.items():
    print(f"\n### {n}  raw={s['raw_dur']:.1f}s")
    for b in s["beats"]:
        for p in b["pieces"]:
            print(f"  {'HOOK ' if b['hook'] else ''}{b['who'][:5]} {p['take']} {p['start']:.2f}-{p['end']:.2f}: {p['text']}")
