import json,os,subprocess,sys,tempfile,shutil,contextlib
from pathlib import Path
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK","1")   # operações do SAM2 que o MPS não tem caem na CPU
import cv2,numpy as np,torch
# pesos em <projeto>/.claude/skills/edit-falando/modelos, senão <projeto>/acervo/modelos (projeto = pasta que contém .claude); SAM2_DIR sobrepõe
_ROOT=next((p for p in Path(__file__).resolve().parents if (p/".claude").is_dir()),Path.cwd())
_DIRS=[Path(os.environ["SAM2_DIR"])] if os.environ.get("SAM2_DIR") else [_ROOT/".claude/skills/edit-falando/modelos",_ROOT/"acervo/modelos"]
CK=next((d/"sam2.1_hiera_large.pt" for d in _DIRS if (d/"sam2.1_hiera_large.pt").exists()),_DIRS[0]/"sam2.1_hiera_large.pt"); CFG="configs/sam2.1/sam2.1_hiera_l.yaml"
if not CK.exists(): sys.exit(f"Falta o checkpoint {CK}. Defina SAM2_DIR com a pasta que tem sam2.1_hiera_large.pt.")
DEV=torch.device("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
AUTOCAST=(lambda: torch.autocast("cuda",dtype=torch.bfloat16)) if DEV.type=="cuda" else contextlib.nullcontext
W,H=960,540; K=4.0; FPS=24000/1001
# (reel_in, dur, head_x, head_y, head_h) annotated at 40% into the shot, plate px
SH=json.load(open("r2/shots.json"))
from sam2.build_sam import build_sam2_video_predictor
pred=build_sam2_video_predictor(CFG,str(CK),device=DEV)
T=[];X=[];Y=[];S=[]
for k,(t0,d,hx,hy,hh) in enumerate(SH):
    tmp=Path(tempfile.mkdtemp(prefix="trk_")); n=int(round(d*FPS))
    subprocess.run(["ffmpeg","-v","error","-ss",f"{t0:.4f}","-i","r2/plate.mp4","-frames:v",str(n),"-vf",f"scale={W}:{H}","-q:v","2","-start_number","0",str(tmp/"%05d.jpg")],check=True)
    n=len(list(tmp.glob("*.jpg"))); fi0=min(n-1,int(d*0.4*FPS)); fx,fy,fh=hx/K,hy/K,hh/K
    box=np.array([fx-fh*0.45,fy-fh*0.55,fx+fh*0.45,fy+fh*0.55],np.float32)
    pts=np.array([[fx,fy],[fx,fy-fh*0.25],[fx-fh*0.1,fy+fh*0.1]],np.float32)
    res={}
    with torch.inference_mode(),AUTOCAST():
        st=pred.init_state(video_path=str(tmp),offload_video_to_cpu=DEV.type!="cuda",offload_state_to_cpu=DEV.type!="cuda")
        pred.add_new_points_or_box(inference_state=st,frame_idx=fi0,obj_id=1,points=pts,labels=np.array([1,1,1],np.int32),box=box)
        for rev in (False,True):
            for fi,ids,lg in pred.propagate_in_video(st,start_frame_idx=fi0,reverse=rev):
                res[fi]=(lg[0,0].float()>0).cpu().numpy()
        pred.reset_state(st)
    for fi in sorted(res):
        ys,xs=np.nonzero(res[fi])
        if len(ys)>30: T.append(round(t0+fi/FPS,4));X.append(round(float(xs.mean())*K,1));Y.append(round(float(ys.mean())*K,1));S.append(round(float(np.sqrt(len(ys)))*K,1))
    shutil.rmtree(tmp,ignore_errors=True); print("shot",k,len(res),flush=True)
json.dump(dict(t=T,x=X,y=Y,s=S),open("r2/track.json","w"))
