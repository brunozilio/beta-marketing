import json,glob,os
out=open("transcript_all.txt","w",encoding="utf-8")
for f in sorted(glob.glob("transcripts/T*.json")):
    t=os.path.basename(f)[:3]; d=json.load(open(f,encoding="utf-8"))
    ws=[w for w in d["words"] if w["type"] in("word","audio_event")]
    out.write(f"\n===== {t} ({d['audio_duration_secs']:.0f}s) =====\n")
    cur=[];
    def flush():
        if not cur: return
        sp=cur[0].get("speaker_id","?").replace("speaker_","S")
        txt=" ".join(w["text"] for w in cur)
        out.write(f"[{t} {cur[0]['start']:.2f}-{cur[-1]['end']:.2f} {sp}] {txt}\n")
    for w in ws:
        if cur and (w.get("speaker_id")!=cur[-1].get("speaker_id") or w["start"]-cur[-1]["end"]>0.7 or (cur[-1]["text"][-1:] in ".?!" and len(cur)>18)):
            flush(); cur=[]
        cur.append(w)
    flush()
out.close()
