import os,glob,json,sys
import torch
if os.name=='nt':   # ctranslate2 acha cuBLAS/cuDNN pelos do torch no Windows
    for d in [os.path.join(os.path.dirname(torch.__file__),'lib')]:
        os.add_dll_directory(d); os.environ['PATH']=d+os.pathsep+os.environ['PATH']
from faster_whisper import WhisperModel
# GPU NVIDIA em float16; sem ela (Mac incluso, o faster-whisper nao usa MPS) CPU int8
gpu=torch.cuda.is_available()
m=WhisperModel('large-v3',device='cuda' if gpu else 'cpu',compute_type='float16' if gpu else 'int8')
import numpy as np,subprocess
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
aud=np.frombuffer(raw,dtype=np.float32)
segs,info=m.transcribe(aud,word_timestamps=True,vad_filter=True)
print('lang',info.language,flush=True)
out=[]
for s in segs:
    ws=[{'p':w.word.strip(),'ini':w.start,'fim':w.end} for w in s.words]
    out.append({'ini':s.start,'fim':s.end,'texto':s.text.strip(),'palavras':ws})
    print(f"[{s.start:.1f}-{s.end:.1f}] {s.text.strip()}",flush=True)
json.dump(out,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
