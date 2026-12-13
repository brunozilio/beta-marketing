import os,requests
K=os.environ["K"]
jobs={
"bed":("Minimal cinematic ambient drone pad, one single sustained warm chord in D, slowly evolving analog synth texture, soft tape hiss, very subtle felt piano notes every few seconds, melancholic but hopeful, no drums, no percussion, no beat, no melody lead, no vocals, steady level, film trailer underscore",52000),
"resolve":("Warm sustained low chord in D major swelling in, deep sub bass, lush slow strings and soft brass pad, emotional resolution, majestic and intimate, no drums, no percussion, no vocals, long natural fade at the end",14000),
"pulse":("Soft low analog synth pulse in D, steady eighth notes at 92 bpm, muted and warm, hopeful, very minimal, no drums, no vocals, no melody",22000)}
for n,(p,ms) in jobs.items():
    r=requests.post("https://api.elevenlabs.io/v1/music",headers={"xi-api-key":K},json={"prompt":p,"music_length_ms":ms,"model_id":"music_v1","force_instrumental":True},timeout=600)
    print(n,r.status_code,len(r.content),r.text[:200] if r.status_code!=200 else "")
    if r.status_code==200: open(f"music/{n}.mp3","wb").write(r.content)
