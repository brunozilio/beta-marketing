import numpy as np, json
from scipy.io import wavfile
from scipy.signal import fftconvolve
SR=8000
def load(p):
    sr,x=wavfile.read(p); x=x.astype(np.float32); x-=x.mean(); return x/(np.abs(x).max()+1e-9)
def xcorr(zoom, cam):
    c=fftconvolve(zoom, cam[::-1], mode='full')
    k=np.argmax(np.abs(c)); lag=k-(len(cam)-1)
    return lag, np.abs(c[k])/np.median(np.abs(c))
def win_off(zoom, cam, zt, base_lag, w=20):
    a=int(zt*SR); seg=zoom[a:a+w*SR]
    cs=a-base_lag-SR; ce=cs+w*SR+2*SR
    if cs<0 or ce>len(cam) or len(seg)<w*SR: return None
    c=fftconvolve(cam[cs:ce], seg[::-1], mode='valid')
    k=np.argmax(np.abs(c)); return (a-(cs+k))
from proj import CAM
# master audio ("zoom8k/T.wav") vs every camera of the take
pairs={t:["A_"+a for a in As]+["B_"+b for b in bs] for t,(As,bs) in CAM.items()}
res={}
for t,cams in pairs.items():
    z=load(f"zoom8k/{t}.wav"); res[t]={}
    for c in cams:
        x=load(f"cam8k/{c}.wav"); lag,snr=xcorr(z,x); L=len(x)/SR
        checks=[]
        for frac in (0.1,0.5,0.9):
            zt=max(0,(lag/SR))+frac*L*0.95
            r=win_off(z,x,zt,lag); checks.append(None if r is None else round(r/SR,4))
        res[t][c]={"zoom_minus_cam_sec":round(lag/SR,4),"snr":round(float(snr),1),"checks":checks,"cam_len":round(L,2),"zoom_len":round(len(z)/SR,2)}
        print(t,c,res[t][c],flush=True)
json.dump(res,open("sync.json","w"),indent=1)
