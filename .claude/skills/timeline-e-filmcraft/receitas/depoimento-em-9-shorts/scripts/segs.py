# usage: python segs.py SHORT_PREFIX [SHORT_PREFIX..] -> segment table
import json, sys
FPS = 24000/1001
c = json.load(open("cuts.json", encoding="utf-8"))
for n, s in c.items():
    if not any(n.startswith(p) for p in sys.argv[1:]): continue
    print("##", n, f"{s['total_frames']/FPS:.1f}s")
    for k, g in enumerate(s["segs"]):
        print(f" {k:2d} rec={g['rec']/FPS:6.2f} dur={(g['zf1']-g['zf0'])/FPS:5.2f} {g['take']} {g['zf0']/FPS:8.3f}-{g['zf1']/FPS:8.3f} cam={g['cam']} {'H' if g['hook'] else ' '} | {g['text'][:60]} … {g['text'][-35:]}")
