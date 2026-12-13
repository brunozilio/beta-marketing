import json,numpy as np
from build_cuts import rms
FPS=24000/1001
cuts=json.load(open("cuts.json",encoding="utf-8"))
tot_bad=0
for n,s in cuts.items():
    bad=[];same=[]
    for k,g in enumerate(s["segs"]):
        r=rms(g["take"]); a,b=int(g["zf0"]/FPS*100),int(g["zf1"]/FPS*100); sp=np.percentile(r[a:b],80)
        prev=s["segs"][k-1] if k else None; nxt=s["segs"][k+1] if k+1<len(s["segs"]) else None
        cin = prev and prev["take"]==g["take"] and prev["zf1"]==g["zf0"]
        cout = nxt and nxt["take"]==g["take"] and nxt["zf0"]==g["zf1"]
        e0=r[a:a+3].mean()/sp; e1=r[max(b-3,a):b].mean()/sp
        if not cin and e0>0.1: bad.append(f"in@{g['rec']/FPS:.1f}s={e0:.2f}")
        if not cout and e1>0.1: bad.append(f"out@{(g['rec']+g['zf1']-g['zf0'])/FPS:.1f}s={e1:.2f}")
        if prev and prev["cam"]==g["cam"]: same.append(f"{g['rec']/FPS:.1f}s")
    shots=np.diff([g["rec"] for g in s["segs"]]+[s["total_frames"]])/FPS
    tot_bad+=len(bad)
    print(f"{n:32s} {s['total_frames']/FPS:6.1f}s cuts={len(s['segs'])-1:2d} shortest_shot={shots.min():.1f}s noisy={bad} same_angle={same}")
print("TOTAL NOISY",tot_bad)
