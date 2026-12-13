# V3 audio: new VO (IA pt), Deorc Decuple music, layered SFX + the personal SFX library (G)
import numpy as np, subprocess, re, os, json, random
random.seed(11)
SR=48000; R=os.environ.get("DEMO_ROOT", os.getcwd()); A=R+"/audio"  # R: pasta do projeto do demo
G=os.path.join(os.environ.get("SFX_LIB", os.path.join(os.environ.get("ACERVO", os.path.join(os.path.dirname(os.path.abspath(__file__)).split(os.sep+".claude"+os.sep)[0], "acervo")), "sfx-biblioteca")), "")  # biblioteca pessoal de SFX
TOTAL=28.5; STARTS={"a":0.0,"b":9.6,"c":18.2}; LETTER={"a":0.04,"b":0.036,"c":0.035}
def load(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(r,dtype=np.float32).reshape(-1,2).copy()
db=lambda x:10**(x/20)
N=int(TOTAL*SR); Z=lambda:np.zeros((N,2),np.float32)
vo=Z(); mus=Z(); fx=Z(); tk=Z()
v=load(A+"/vo_v6c.wav"); vo[:min(N,len(v))]=v[:N]
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",A+"/trilha_v4.wav","-af","equalizer=f=2500:t=q:w=0.9:g=-4,equalizer=f=1000:t=q:w=1:g=-2","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,dtype=np.float32).reshape(-1,2).copy(); mus[:min(N,len(m))]=m[:N]
S1=A+"/sfx/"; S3=A+"/sfx_v3/"
def f3(k): return S3+[x for x in os.listdir(S3) if k in x][0]
def g(n): return G+n if os.path.exists(G+n) else None
cache={}; use={}
def clip(p,trim=None):
    k=(p,trim)
    if k not in cache:
        c=load(p)
        if trim: c=c[int(trim[0]*SR):int(trim[1]*SR)]
        c=c/(np.abs(c).max()+1e-9)*0.9; cache[k]=c
    return cache[k]
def vary(c,st=1.2,lp=True):
    r=2**(random.uniform(-st,st)/12); n=int(len(c)/r); idx=np.linspace(0,len(c)-1,n)
    y=np.stack([np.interp(idx,np.arange(len(c)),c[:,k]) for k in (0,1)],1).astype(np.float32)
    return y
def put(buf,t,c,gain,peak=False):
    off=int(np.argmax(np.abs(c).mean(1))) if peak else 0
    s=int(t*SR)-off; a=max(0,s); b=min(N,s+len(c))
    if b>a: buf[a:b]+=c[a-s:b-s]*db(gain)
# --- pools (each Epidemic/library sample <=2x;'s "signature" sounds may repeat with variation where he said so)
POOL={
 "whoosh":[f3("Airy_Fast_Light"),S1+"whoosh_tech.wav",S1+"whoosh_zoom.wav",S1+"whoosh_wide.wav",S1+"whoosh_dark.wav",f3("Cold_Whoosh_13")],
 "whoosh_soft":[x for x in [g("rush_lento.mp3"),g("rush_camera.mp3")] if x]+[f3("Designed_Whoosh_Soft_Airy"),f3("Whoosh_"),f3("Cold_Whoosh_08"),S1+"whoosh_air.wav",S1+"whoosh_light.wav"],
 "swish":[S1+"swish_bright.wav",S1+"swipe_stick.wav",S1+"whoosh_ui.wav",S1+"whoosh_reverse.wav",S1+"whoosh_air.wav"],
 "riser":[f3("Beautiful_Subtle"),f3("Reverse_Build_Up_Suspense_Tonal"),S1+"riser.wav",S1+"riser_reverse.wav",S1+"air_suck.wav"],
 "boom":[f3("Designed_Boom_Low_Hit"),f3("Cinematic_Hit_Low_Boom"),S1+"hit_thud.wav",S1+"hit_low.wav",S1+"hit_deep.wav",S1+"hit_simple.wav",S1+"hit_slap.wav"],
 "sub":[S1+"sub_drop.wav",S1+"hit_heavy.wav",G+"extra_02.wav"],
 "glass":[S1+"glass_clink2.wav",S1+"glass_clink4.wav",S1+"glass_tick.wav",S1+"click_glass.wav"],
 "chime":[f3("Magic__Soft_Airy"),S1+"chime_bright.wav",S1+"confirm_soft.wav"],
 "shimmer":[S1+"shimmer.wav",G+"extra_03.mp3",f3("Magic__Soft_Airy")],
 "tick":[S1+"glass_tick.wav",S1+"data_telemetry.wav"],
 "data":[S1+"data_burst.wav",S1+"data_stream.wav"],
 "haptic":[f3("Haptic_02"),f3("Lock_Screen_Unlock")],
 "backspace":[f3,S1+"click_zap.wav",S1+"click_pop.wav"],
}
POOL={k:[p for p in v if p and os.path.exists(p)] for k,v in POOL.items()}
GAIN={"whoosh":-9,"whoosh_soft":-12,"swish":-13,"riser":-13,"boom":-8,"sub":-9,"glass":-15,"chime":-16,"shimmer":-15,"tick":-21,"data":-19,"haptic":-14,"backspace":-19,"popup":-12,"interface":-15,"click":-13,"enter":-13,"divertido":-12,"digital":-15,"end":-6}
def pick(typ):
    c=[p for p in POOL.get(typ,[]) if use.get(p,0)<2]
    if not c: return None
    c.sort(key=lambda p:(use.get(p,0),random.random())); p=c[0]; use[p]=use.get(p,0)+1; return p
log=[]
def fire(t,typ,p=None,gain=None,trim=None,st=1.2,peak=None):
    p=p or pick(typ)
    if not p: return
    c=vary(clip(p,trim),st); gg=(GAIN.get(typ,-14) if gain is None else gain)+random.uniform(-1.5,1.5)
    put(fx,t,c,gg,peak if peak is not None else typ in("whoosh","whoosh_soft","swish","riser")); log.append((round(t,2),typ,os.path.basename(p)))
# --- parse notes
ev=[]; letters=[]
for prt,st0 in STARTS.items():
    for line in open(f"{R}/v2/part-{prt}/NOTES.md"):
        mm=re.match(r"\s*([0-9]+(?:\.[0-9]+)?)\s*\|\s*([A-Za-z_]+)\s*\|\s*(.*)",line)
        if mm: ev.append((st0+float(mm.group(1)),mm.group(2).lower(),mm.group(3),prt)); continue
        if line.startswith("- ") and "·" in line and re.match(r"- [0-9]",line):
            for t,w in re.findall(r"([0-9]+\.[0-9]+)\s+([^\s·]+)",line):
                dt=0.055 if w=="MOTION" else LETTER[prt]
                letters.append((st0+float(t),w,dt))
ev.sort()
SPECIAL={("c",7.42):"divertido",("c",7.78):"divertido"}
popalt=[G+"popup_elemento.wav",G+"popup_2.wav"]; popalt=[p for p in popalt if os.path.exists(p)]; pc=0
TROCA=[9.6,18.2]; SUCC=9.6+5.58
def clash(t,typ):
    if t<0.6 and typ in("whoosh","whoosh_soft","sub","riser"): return True
    if any(-0.3<=t-x<=0.35 for x in TROCA) and typ in("whoosh","whoosh_soft","sub","boom","riser","shimmer"): return True
    if abs(t-SUCC)<0.15 and typ in("chime","data","shimmer"): return True
    return False
fire(0.0,"intro",G+"intro_favorito.wav",gain=-9,st=0.01)
for x in TROCA: fire(x,"troca",G+"troca_momentum.wav",gain=-10,st=0.4,peak=True)
fire(SUCC,"sucesso",G+"sucesso_saas.wav",gain=-11,st=0.01)
KD=A+"/keys/"; SNAPS=[KD+x for x in sorted(os.listdir(KD)) if any(k in x for k in ("bt_space","magic02","Computers_","olympia"))]+[S1+"mouse_click.wav",f3]
snap_last=[None]
for t,typ,desc,prt in ev:
    if clash(t,typ): continue
    lt=round(t-STARTS[prt],2); d=desc.lower()
    if typ=="key": continue  # replaced by per-letter ticks + bed
    if typ=="enter": fire(t,"enter",G+"enter_teclado.wav"); continue
    if typ=="tap": fire(t,"click",G+"mouse_digital.wav"); fire(t+0.01,"click",G+"clique_mouse_2.wav",gain=-17); continue
    if SPECIAL.get((prt,lt))=="divertido": fire(t,"divertido",G+"popup_divertido.mp3"); continue
    if typ=="pop":
        fire(t,"popup",popalt[pc%len(popalt)],st=1.5); pc+=1; continue
    if typ=="glass" and any(k in d for k in ("pílula","iphone","cronômetro")):
        fire(t,"interface",G+"interface.mp3",trim=(0,1.2),st=1.0); fire(t,"glass"); continue
    if typ=="chime" and "cta assenta" in d:
        fire(t,"end",G+"encerramento_logo.mp3"); continue
    if typ in("hit","boom"):
        fire(t,"boom"); fire(t,"sub",gain=-15)
        fire(t-0.45,"riser",gain=-17); continue
    if typ=="sub":
        fire(t,"sub"); fire(t-0.02,"boom",gain=-14); continue
    if typ=="whoosh": fire(t,"whoosh"); continue
    if typ=="backspace":
        ts=[float(x) for x in re.findall(r"\b([0-9]+\.[0-9]+)\b",desc.split("(")[0] if "letras" in desc else desc)]
        mm=re.search(r"([0-9]+) letras, ([0-9.]+)–([0-9.]+)",desc)
        if mm: k=int(mm.group(1)); ts=list(np.linspace(float(mm.group(2)),float(mm.group(3)),k))
        ts=[STARTS[prt]+x for x in ts] or [t]
        for x in ts:
            c=[q for q in SNAPS if q!=snap_last[0]]; q=random.choice(c); snap_last[0]=q
            fire(x+random.uniform(-0.006,0.006),"snap",q,gain=-40+random.uniform(-0.5,0.5),st=2.0)
        continue
    if typ in POOL: fire(t,typ)
# extras: extra_01 first hit layered on the big "agente" boom; digital.mp3 on VO "computador" and "IA"
from scipy.ndimage import uniform_filter1d
RS=f3('Riser_Short_Fast')  # acha pelo prefixo em sfx_v3/
rc=clip(RS); pk=int(np.argmax(uniform_filter1d(np.abs(rc).mean(1),int(0.02*SR))))
put(fx,26.4-pk/SR,rc,-19.0); log.append((26.4,'riser_final','Riser_Short_Fast_.wav'))
fire(9.6+0.42,"boom",G+"extra_01.mp3",gain=-11,trim=(0,0.35))
if os.path.exists(G+"digital.mp3"):
    fire(6.68,"digital",G+"digital.mp3"); fire(18.2+1.54,"digital",G+"digital.mp3",gain=-17)
# --- per-letter ticks + typing bed
TK=sorted(os.listdir(G+"ticks")); LPOOL=[A+"/keys/"+x for x in sorted(os.listdir(A+"/keys"))]+[G+"ticks/"+TK[i] for i in (0,4,9,13,17,22,25)]+[S1+"mouse_click.wav"]
bed=load(G+"typewriting_bed.wav"); bed=bed/(np.abs(bed).max()+1e-9)
bo=int(3*SR); nt=0; runs=[]; lastp=None; LUSE={}
for t0,w,dt in letters:
    for i,ch in enumerate(w):
        t=t0+i*dt+random.uniform(-0.006,0.006); q=random.choice([p for p in LPOOL if p!=lastp]); lastp=q; LUSE[os.path.basename(q)]=LUSE.get(os.path.basename(q),0)+1
        c=vary(clip(q),2.0); put(tk,t,c,-34.5+random.uniform(-2,2)); nt+=1
    runs.append((t0,t0+len(w)*dt))
# merge runs within 0.15s and lay the bed under them
runs.sort(); mr=[]
for a,b in runs:
    if mr and a-mr[-1][1]<0.15: mr[-1][1]=max(mr[-1][1],b)
    else: mr.append([a,b])
for a,b in mr:
    L=int((b-a+0.08)*SR); seg=bed[bo:bo+L].copy(); bo+=L+int(0.5*SR)
    if bo+L>len(bed): bo=int(1*SR)
    fd=min(L//3,int(0.03*SR)); seg[:fd]*=np.linspace(0,1,fd)[:,None]; seg[-fd:]*=np.linspace(1,0,fd)[:,None]
    put(tk,a,seg,-40.5)
# --- music: ~11 dB under VO in speech, up between phrases and at end
w=int(0.3*SR); ker=np.ones(w)/w
vr=np.sqrt(np.convolve((vo**2).mean(1),ker,"same"))+1e-9; mr_=np.sqrt(np.convolve((mus**2).mean(1),ker,"same"))+1e-9
act=vr>0.01
from scipy.ndimage import minimum_filter1d, uniform_filter1d, maximum_filter1d
act=maximum_filter1d(act.astype(np.uint8),int(0.25*SR))>0
vl=20*np.log10(np.sqrt((vo[act]**2).mean())); ml=20*np.log10(np.sqrt((mus[act]**2).mean()))
VL=db(vl)
# steady ducking: static music gain + phrase-level duck (no per-window re-targeting)
ph=maximum_filter1d(act.astype(np.uint8),int(0.7*SR))>0      # fill short gaps -> whole phrases
g0=VL*db(-8.0)/(np.sqrt((mus[act]**2).mean())+1e-9)            # music ~8 dB under VO on average in speech
gdb=np.where(ph,0.0,3.0); gdb=np.where((np.arange(N)/SR>26.2)&~ph,4.0,gdb)
from scipy.ndimage import gaussian_filter1d
gdb=gaussian_filter1d(gdb.astype(np.float64),0.18*SR)          # ~0.4 s smooth transitions
g=g0*db(gdb)
mus*=g[:,None]
# fx level relative to VO
fl=20*np.log10(np.sqrt((fx[act]**2).mean())+1e-9); fx*=db(min(0.0,(vl-9)-fl))
fo=int(0.6*SR); r_=np.linspace(1,0,fo)[:,None]; mus[-fo:]*=r_
mix=vo+mus+fx+tk
for nm,x in (("premaster_v6",mix),("vo_v6",vo),("music_v6",mus),("sfx_v6",fx+tk)): x.astype(np.float32).tofile(f"{R}/mix/{nm}.f32")
json.dump(log,open(f"{R}/mix/sfx_log_v3.json","w"),ensure_ascii=False,indent=0)
from collections import Counter
print(json.dumps({"events":len(log),"letters_ticks":nt,"bed_runs":len(mr),"distinct":len(set(x[2] for x in log)),"max_reuse_epidemic":max(use.values()),"sfx_lib":Counter(x[2] for x in log if x[2] in os.listdir(G))},ensure_ascii=False))

print("LETTER POOL USE",json.dumps(LUSE))
print("SNAPS",[os.path.basename(x[2]) for x in log if x[1]=="snap"])
