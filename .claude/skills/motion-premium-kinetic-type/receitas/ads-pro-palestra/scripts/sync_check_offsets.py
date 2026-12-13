import numpy as np,subprocess
def ld(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-af","highpass=f=200,lowpass=f=5000","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    return np.frombuffer(r,dtype=np.float32).astype(np.float64)
SR=16000; z=ld("zoom16k.wav"); x=ld("b4.wav"); st=204.5206; W=8*SR
for s in range(0,len(x)-W,W):
    seg=x[s:s+W]; base=int(st*SR)+s; zz=z[base-SR//2:base+W+SR//2]
    N=1<<(len(zz)+W).bit_length()
    R=np.fft.rfft(zz,N)*np.conj(np.fft.rfft(seg,N)); R/=np.abs(R)+1e-12
    c=np.fft.irfft(R,N)[:SR]; med=np.median(np.abs(c))
    a=c[SR//2-5:SR//2+6].max()/med; b=c[SR//2-870-8:SR//2-870+9].max()/med
    print(s,"at0",round(a,1),"at-54ms",round(b,1))
