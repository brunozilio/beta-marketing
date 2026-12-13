"""Re-transcribe every assembled short (Scribe) and diff it against the words the edit is supposed to contain.
Differences are reported with their time in the short and the distance to the nearest cut."""
import sys, json, re, difflib, subprocess, os
from pathlib import Path
# transcribe.py (load_api_key, call_scribe do ElevenLabs Scribe) não vem na skill: fica na pasta deste script ou em SCRIBE_DIR
sys.path.insert(0, os.environ.get("SCRIBE_DIR") or os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
try:
    from transcribe import load_api_key, call_scribe
except ImportError:
    sys.exit("falta transcribe.py (load_api_key, call_scribe do ElevenLabs Scribe): coloque ao lado deste script ou defina SCRIBE_DIR")
from spec import LANG

FPS = 24000 / 1001
key = load_api_key()
edl = json.load(open("edl.json", encoding="utf-8"))
only = [int(a) for a in sys.argv[1:]]
Path("verify").mkdir(exist_ok=True)

def norm(t):
    t = t.lower().replace("’", "'")
    t = re.sub(r"[^\w'.]+", " ", t)          # keep digits like 1.5
    t = t.replace("built-up", "built up")
    return [w.strip(".'") for w in t.split() if w.strip(".'")]

def go(r):
    tag = f"{r['n']:02d}_{r['name']}"
    wav16 = Path("verify") / f"{tag}_16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"audio/{tag}.wav", "-ac", "1", "-ar", "16000", str(wav16)], check=True)
    lang = "spa" if LANG.get(r["name"]) == "es" else "eng"
    out = Path("verify") / f"{tag}.json"
    if not out.exists():
        out.write_text(json.dumps(call_scribe(wav16, key, lang, 1), ensure_ascii=False), encoding="utf-8")
    d = json.loads(out.read_text(encoding="utf-8"))
    got = [(w["text"], w["start"]) for w in d["words"] if w["type"] == "word"]
    exp = " ".join(iv["text"] for iv in r["intervals"])
    E = norm(exp)
    G, Gt = [], []
    for t, s in got:
        for x in norm(t): G.append(x); Gt.append(s)
    # cut positions in the short (seconds)
    cuts, acc = [], 0
    for iv in r["intervals"][:-1]:
        acc += iv["f1"] - iv["f0"]; cuts.append(acc / FPS)
    sm = difflib.SequenceMatcher(a=E, b=G, autojunk=False)
    lines = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal": continue
        t = Gt[b0] if b0 < len(Gt) else (Gt[-1] if Gt else 0)
        near = min((abs(t - c) for c in cuts), default=99)
        lines.append(f"   {op:7s} @{t:6.2f}s (cut {near:4.2f}s away)  expected: {' '.join(E[a0:a1])!r}  heard: {' '.join(G[b0:b1])!r}")
    ratio = sm.ratio()
    return tag, ratio, lines

todo = [r for r in edl if not only or r["n"] in only]
with ThreadPoolExecutor(6) as ex:
    for tag, ratio, lines in ex.map(go, todo):
        print(f"{tag}: match {ratio:.3f}" + ("" if lines else "  (identical)"))
        for l in lines: print(l)
