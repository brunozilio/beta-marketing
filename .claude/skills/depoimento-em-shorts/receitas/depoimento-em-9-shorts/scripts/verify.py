"""assemble preview audio for each short, re-transcribe, diff vs script, and derive boundary nudges"""
import json, difflib, re, sys, shutil, os, unicodedata
import numpy as np
from scipy.io import wavfile
from proj import VIDEO_USE, EDIT
sys.path.insert(0, VIDEO_USE + "/helpers")
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from transcribe import load_api_key, transcribe_one
FPS = 24000 / 1001
ROOT = EDIT
nm = lambda x: re.sub(r"[^a-z0-9']", "", unicodedata.normalize("NFKD", x.lower()).encode("ascii", "ignore").decode())
cuts = json.load(open(ROOT / "cuts.json", encoding="utf-8"))
only = sys.argv[1:] or list(cuts)
shutil.rmtree(ROOT / "verify", ignore_errors=True); (ROOT / "preview_audio").mkdir(exist_ok=True)
for f in (ROOT / "preview_audio").glob("*.wav"): f.unlink()
cache = {}
for n in only:
    parts = []
    for g in cuts[n]["segs"]:
        if g["take"] not in cache: cache[g["take"]] = wavfile.read(ROOT / f"audio16k/{g['take']}.wav")[1]
        x = cache[g["take"]]; a = round(g["zf0"] / FPS * 16000); b = round(g["zf1"] / FPS * 16000)
        seg = x[a:b].astype(np.float32)
        ap = g.get("a1_patch")
        if ap:   # director pickup over a mumbled word (same as the A1 track in DaVinci)
            d = round(ap["dst_f0"] / FPS * 16000) - a; s0 = round(ap["src_f0"] / FPS * 16000); m = round((ap["src_f1"] - ap["src_f0"]) / FPS * 16000)
            seg[d:d + m] = x[s0:s0 + m].astype(np.float32)[:len(seg[d:d + m])] * 10 ** (ap.get("gain_db", 0) / 20)
        f = min(48, len(seg) // 2); r = np.linspace(0, 1, f)
        seg[:f] *= r; seg[-f:] *= r[::-1]; parts.append(seg)
    wavfile.write(ROOT / f"preview_audio/{n}.wav", 16000, np.concatenate(parts).astype(np.int16))
key = load_api_key()
# language per short: a name with "_PT_" is re-transcribed as Portuguese (Rickson Amorim: 6 EN + 6 PT shorts)
from proj import P as PROJ
# project.json "language": "por" re-transcribes every short in Portuguese (for a Portuguese-only interview)
LANG = lambda stem: "por" if "_PT_" in stem or PROJ.get("language") == "por" else "en"
with ThreadPoolExecutor(5) as ex:
    list(ex.map(lambda w: transcribe_one(w, ROOT / "verify", key, language=LANG(w.stem), verbose=False), sorted((ROOT / "preview_audio").glob("*.wav"))))
IGNORE = {"mmhmm", "mm", "yeah", "right", "happy", "for", "sure", "uhhuh", "uhum", "hum", "ne", "wow"}  # on-camera partner interjections
adjust = json.load(open(ROOT / "adjust.json", encoding="utf-8")) if (ROOT / "adjust.json").exists() else {}
issues = 0
for n in only:
    s = cuts[n]; ew = []
    for si, g in enumerate(s["segs"]):
        ew += [(nm(w), si) for w in g["text"].split() if nm(w)]
    d = json.load(open(ROOT / f"verify/transcripts/{n}.json", encoding="utf-8"))
    gw = [(nm(w["text"]), w["start"], w["end"]) for w in d["words"] if w["type"] == "word" and nm(w["text"])]
    sm = difflib.SequenceMatcher(None, [e[0] for e in ew], [g[0] for g in gw], autojunk=False)
    print(f"## {n}: ratio={sm.ratio():.3f}")
    for op, a, b, c, e in sm.get_opcodes():
        if op == "equal": continue
        got = [x[0] for x in gw[c:e]]; exp = [x[0] for x in ew[a:b]]
        if op == "insert" and all(w in IGNORE for w in got): continue
        issues += 1
        print(f"   {op} exp={exp} got={got} @{gw[c][1] if c < len(gw) else -1:.2f}")
        if op != "insert": continue
        t0, t1 = gw[c][1], gw[e - 1][2]
        bounds = [g["rec"] / FPS for g in s["segs"]] + [s["total_frames"] / FPS]
        k = min(range(len(bounds)), key=lambda i: abs(bounds[i] - (t0 + t1) / 2))
        if any(w in IGNORE for w in got): continue
        if k < len(s["segs"]) and t1 >= bounds[k] - 0.02 and t0 <= bounds[k] + 0.35 and (k == 0 or t0 >= bounds[k] - 0.15):
            g = s["segs"][k]; nxt = gw[e][1] if e < len(gw) else t1 + 0.2
            shift = min(max(t1 - bounds[k] + 0.03, 0.02), max(nxt - bounds[k] - 0.03, 0.0), 0.5)
            kk = f'{g["take"]}|{g["text"]}'; adjust.setdefault(n, {}).setdefault(kk, {})
            adjust[n][kk]["start"] = round(adjust[n][kk].get("start", 0) + shift, 3)
            print(f"      -> nudge start of seg{k} by +{shift:.3f}s")
        elif k > 0 and t1 >= bounds[k] - 0.35:
            g = s["segs"][k - 1]; prv = gw[c - 1][2] if c > 0 else t0 - 0.2
            shift = min(max(bounds[k] - t0 + 0.03, 0.02), max(bounds[k] - prv - 0.03, 0.0), 0.5)
            kk = f'{g["take"]}|{g["text"]}'; adjust.setdefault(n, {}).setdefault(kk, {})
            adjust[n][kk]["end"] = round(adjust[n][kk].get("end", 0) + shift, 3)
            print(f"      -> trim end of seg{k-1} by {shift:.3f}s")
json.dump(adjust, open(ROOT / "adjust.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("ISSUES", issues)
