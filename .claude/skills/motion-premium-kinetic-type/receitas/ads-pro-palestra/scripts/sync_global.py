import numpy as np,subprocess
def ld(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-af","highpass=f=150,lowpass=f=4000","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    return np.frombuffer(r,dtype=np.float32).astype(np.float64)
z=ld("zoom16k.wav"); print("zoom s",len(z)/16000)
N=1<<(len(z)+16000*400-1).bit_length()
Z=np.fft.rfft(z,N)
for name,f in [("A","camA16k.wav"),("B1","b1.wav"),("B2","b2.wav"),("B3","b3.wav"),("B4","b4.wav")]:
    x=ld(f); X=np.fft.rfft(x,N)
    R=Z*np.conj(X); R/= (np.abs(R)+1e-9)**0.7 if False else (np.abs(R)+1e-12)
    c=np.fft.irfft(R,N)
    lags=np.concatenate([c[:len(z)],]) # lag k = x starts at z[k]
    i=int(np.argmax(lags)); pk=lags[i]
    m=lags.copy(); m[max(0,i-1600):i+1600]=0; p2=m.max()
    print(name,"starts in ZOOM at",round(i/16000,3),"s  peak/2nd",round(pk/p2,2),"len",round(len(x)/16000,1))
