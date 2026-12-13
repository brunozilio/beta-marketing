import numpy as np,subprocess,json
def ld(f,hp=300,lp=3400):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-af",f"highpass=f={hp},lowpass=f={lp}","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    return np.frombuffer(r,dtype=np.float32).astype(np.float64)
SR=16000; z=ld("zoom16k.wav")
res={}
for name,f,st in [("A","camA16k.wav",54.398),("B1","b1.wav",13.833),("B2","b2.wav",73.658),("B3","b3.wav",112.897),("B4","b4.wav",204.521)]:
    x=ld(f); base=int(st*SR); zz=z[base-SR:base+len(x)+SR]
    N=1<<(len(zz)+len(x)).bit_length()
    R=np.fft.rfft(zz,N)*np.conj(np.fft.rfft(x,N)); R/=np.abs(R)+1e-12
    c=np.fft.irfft(R,N)[:2*SR]
    k=int(np.argmax(c))-SR; res[name]=round(st+k/SR,4)
    print(name,res[name],"shift ms",round(k/SR*1000,1),"peak",round(c.max(),4),"2nd",round(np.sort(c)[-50],4))
json.dump(res,open("offsets.json","w"))
