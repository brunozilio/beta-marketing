import numpy as np,subprocess,sys,os
# uso: music_scan.py [pasta_das_trilhas] [arquivo ...]  (padrão: ~/Downloads, todas as faixas de áudio)
# a pasta (D) e a lista de faixas (C) vêm da linha de comando
D=os.path.join(sys.argv[1] if len(sys.argv)>1 else os.path.expanduser("~/Downloads"),"")
C=sys.argv[2:] or sorted(f for f in os.listdir(D) if f.lower().endswith((".mp3",".wav",".m4a",".aif",".aiff",".flac")))
for f in C:
    p=D+f
    if not os.path.exists(p): print("MISSING",f); continue
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout or 0)
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-t","90","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    x=np.frombuffer(r,np.float32)
    if len(x)<16000*10: print(f,"short"); continue
    rms=20*np.log10(np.sqrt((x**2).mean())+1e-9)
    fr=x[:len(x)//320*320].reshape(-1,320); e=np.sqrt((fr**2).mean(1))
    on=np.maximum(0,np.diff(e)); thr=on.mean()+1.5*on.std(); onsets=((on[1:]>thr)&(on[1:]>on[:-1])).sum()/(len(x)/16000)
    sp=np.abs(np.fft.rfft(x[:len(x)//1024*1024].reshape(-1,1024)*np.hanning(1024),axis=1)); fq=np.fft.rfftfreq(1024,1/16000)
    cen=(sp*fq).sum()/sp.sum()
    dyn=np.percentile(20*np.log10(e+1e-9),90)-np.percentile(20*np.log10(e+1e-9),10)
    print(f"{f[:58]:58s} dur {d:5.0f}s rms {rms:5.1f} onsets/s {onsets:4.1f} centroid {cen:5.0f} dyn {dyn:4.1f}")
