import subprocess,json,re,os,sys,numpy as np
D=os.environ.get("LEE_SRC") or sys.exit("Defina LEE_SRC com a pasta do bruto da palestra (Cam A/, Cam B/, ZOOM0007/, REELS/).")
OUT=D+"/REELS/02_decupado_"   # mesmo nome que plate4k.py e shots_grid.py leem
ZOOM=D+"/ZOOM0007/ZOOM0007_Tr12.WAV"
ZA=54.3976
CAM={"A":(D+"/Cam A/C0066_1.mp4",ZA),"B2":(D+"/Cam B/FX3_0302.MP4",73.6584),"B3":(D+"/Cam B/FX3_0303.MP4",112.8968),
     "B4":(D+"/Cam B/FX3_0304.MP4",204.5206),"B4b":(D+"/Cam B/FX3_0304.MP4",204.4665)}
REELS={
 "R1_24_anos":[(24.95,33.95,"B2"),(34.10,40.00,"B2"),(40.00,42.30,"A"),(42.30,47.55,"B2"),(48.50,59.50,"A")],
 "R2_Cheque":[(151.60,155.85,"B4"),(157.05,160.00,"B4"),(160.40,165.40,"B4"),
      (170.70,175.80,"B4"),(175.80,178.00,"A"),(178.00,179.75,"B4"),(180.45,189.55,"B4"),
      (189.55,196.00,"B4"),(196.00,198.60,"A"),(198.60,201.10,"B4"),(201.25,203.30,"B4")],
 "R3_48_dias":[(248.10,250.80,"A"),(250.80,254.00,"B4b"),(255.20,256.75,"B4b"),(261.40,268.45,"B4b"),
      (270.15,274.50,"B4b"),(278.30,283.00,"B4b"),(283.00,285.20,"A"),(285.20,290.65,"B4b")],
}
# 5 ms energy of the Zoom (lav) track
zr=subprocess.run(["ffmpeg","-v","error","-i",ZOOM,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
z=np.frombuffer(zr,dtype=np.float32).astype(np.float64); H=80
nf=len(z)//H; E=np.sqrt((z[:nf*H].reshape(nf,H)**2).mean(1))  # 5 ms frames
def valley(t_talk,lo,hi):
    """quietest 20 ms in [t+lo,t+hi] (talk time) -> talk time"""
    a=int((t_talk+ZA+lo)/0.005); b=int((t_talk+ZA+hi)/0.005)
    sm=np.convolve(E[a:b+4],np.ones(4)/4,'valid'); i=int(np.argmin(sm))
    return (a+i+2)*0.005-ZA
meta={}
for name,segs in REELS.items():
    # group into contiguous audio ranges
    groups=[]
    for s in segs:
        if groups and abs(groups[-1][-1][1]-s[0])<0.03: groups[-1].append(list(s))
        else: groups.append([list(s)])
    aud=[]
    for g in groups:
        a0=valley(g[0][0],-0.18,0.04); b1=valley(g[-1][1],-0.04,0.22)
        print(name,"in",g[0][0],"->",round(a0,3),"out",g[-1][1],"->",round(b1,3))
        g[0][0]=a0; g[-1][1]=b1; aud.append((a0,b1))
    vsegs=[tuple(s) for g in groups for s in g]
    cmd=["ffmpeg","-v","error","-y"]
    for a,b,c in vsegs:
        f,zs=CAM[c]; cmd+=["-ss",f"{a+ZA-zs:.4f}","-t",f"{b-a:.4f}","-i",f]
    for a,b in aud: cmd+=["-ss",f"{a+ZA:.4f}","-t",f"{b-a:.4f}","-i",ZOOM]
    n=len(vsegs); fc=""
    for i in range(n): fc+=f"[{i}:v]scale=1920:1080,fps=60000/1001,setsar=1,setpts=PTS-STARTPTS[v{i}];"
    for j,(a,b) in enumerate(aud):
        d=b-a; fc+=f"[{n+j}:a]pan=mono|c0=c0,afade=t=in:d=0.012,afade=t=out:st={d-0.012:.3f}:d=0.012,asetpts=PTS-STARTPTS[a{j}];"
    fc+="".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[v];"
    fc+="".join(f"[a{j}]" for j in range(len(aud)))+f"concat=n={len(aud)}:v=0:a=1[a]"
    tmp=f"{OUT}/_tmp_{name}.mkv"
    subprocess.run(cmd+["-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","fast","-crf","20","-c:a","pcm_s16le",tmp],check=True)
    # fixed-gain normalisation to -16 LUFS (no pumping)
    r=subprocess.run(["ffmpeg","-hide_banner","-i",tmp,"-af","loudnorm=I=-16:TP=-1.5:print_format=json","-vn","-f","null","-"],capture_output=True,text=True).stderr
    li=float(re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"',r).group(1)); gain=-16-li
    subprocess.run(["ffmpeg","-v","error","-y","-i",tmp,"-c:v","copy","-af",f"volume={gain:.2f}dB,alimiter=limit=0.89,pan=stereo|c0=c0|c1=c0","-c:a","aac","-b:a","192k",f"{OUT}/{name}.mp4"],check=True)
    import os; os.remove(tmp)
    t=0; rows=[]
    for a,b,c in vsegs: rows.append({"talk_in":round(a,3),"talk_out":round(b,3),"cam":c,"reel_in":round(t,3),"zoom_in":round(a+ZA,3)}); t+=b-a
    meta[name]={"duration":round(t,2),"gain_db":round(gain,2),"segments":rows}
    print(name,round(t,1),"gain",round(gain,1),flush=True)
json.dump({"zoom_of_camA_t0":ZA,"cams":{k:v[1] for k,v in CAM.items()},"reels":meta},open(OUT+"/cortes_.json","w"),indent=1)
