"""Recorte da pessoa (camada da FRENTE) para o texto/bandeira passar por trás do corpo.

Motor padrão "combo" (GPU):
  1. RVM (Robust Video Matting, ONNX) acha a pessoa e dá o alfa fino de cabelo/borda (recorrente = estável);
  2. SAM 2.1 hiera-large rastreia O OBJETO inteiro (pessoa + chapéu + bolsa + o que ela segura) no trecho todo,
     só daquela pessoa (ignora quem passa atrás) — prompt automático a partir do RVM ou manual (--point/--bbox);
  3. fusão: miolo = SAM; borda = filtro guiado com a imagem como guia; fios de cabelo = RVM dentro da máscara SAM
     dilatada; despill na borda com a cor de frente do RVM.
Motores alternativos: --engine rvm (só RVM, mais rápido, perde chapéu/objetos) · --engine sam2 (sem RVM).

uso (demucs-venv: torch cu128 + onnxruntime-gpu 1.22 + sam2 1.1 + torchvision):
  python roto_person.py VIDEO T0 DUR OUTDIR [--fps 23.976] [--preview]
      [--engine combo|rvm|sam2] [--point x,y[;x,y]] [--neg x,y[;x,y]] [--bbox x0,y0,x1,y1] [--pframe N]
      [--box x0,y0,x1,y1] [--ds 0.5] [--edge 1] [--gr 2] [--geps 1e-4] [--feather 0] [--hair 0] [--despill 1]
  Coordenadas em frações 0–1. --point/--bbox/--neg valem no frame --pframe (padrão: o de maior área de pessoa).
Saída: OUTDIR/00000.png... RGBA (pixels do vídeo + alfa), no MESMO fps do render. --preview grava _preview.mp4
(pessoa sobre magenta) e _prompt.jpg (o prompt usado) para conferir.
"""
import argparse, subprocess, shutil, tempfile
from pathlib import Path
import numpy as np
import torch  # com NVIDIA, carrega as DLLs CUDA/cuDNN antes do onnxruntime
import torch.nn.functional as F
import onnxruntime as ort
import cv2

import os, sys
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr; RVM = Path(sr.RVM_MODEL)   # local.json / env RVM_MODEL
except Exception:
    RVM = Path(os.path.expanduser(os.environ.get("RVM_MODEL") or str(next((q / "acervo" for q in Path(__file__).resolve().parents if (q / ".claude").is_dir()), Path.home() / "acervo") / "modelos" / "rvm_resnet50_fp32.onnx")))
SAM = "facebook/sam2.1-hiera-large"

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("t0", type=float); ap.add_argument("dur", type=float); ap.add_argument("out")
ap.add_argument("--fps", type=float, default=30000 / 1001)
ap.add_argument("--engine", default="combo", choices=["combo", "rvm", "sam2"])
ap.add_argument("--point", default=None); ap.add_argument("--neg", default=None); ap.add_argument("--bbox", default=None)
ap.add_argument("--pframe", type=int, default=None)
ap.add_argument("--box", default=None)
ap.add_argument("--ds", type=float, default=0.5)
ap.add_argument("--edge", type=float, default=1.0, help="largura da borda em px (1 = seca, estilo Fe; 3–4 = macia)")
ap.add_argument("--gr", type=int, default=2); ap.add_argument("--geps", type=float, default=1e-4)
ap.add_argument("--hair", type=int, default=0, help="1 = soma fios do RVM (cabelo solto contra céu liso); pode trazer pedaços do fundo")
ap.add_argument("--feather", type=float, default=0.0)
ap.add_argument("--fill", type=int, default=1, help="1 = tapa buracos do SAM com o RVM (alça da câmera, mão borrada)")
ap.add_argument("--fill_min", type=int, default=250, help="área mínima (px) de mancha do RVM para tapar")
ap.add_argument("--despill", type=int, default=1)
ap.add_argument("--tsmooth", type=float, default=1.0, help="suavização temporal da borda (0 = desliga)")
ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
ap.add_argument("--preview", action="store_true")
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
W, H, dev = a.w, a.h, ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
import sys as _sys, shutil as _shutil
# decodificação/encode por plataforma: VideoToolbox no Mac, CUDA/NVENC com NVIDIA, CPU no resto
HWACCEL = (["-hwaccel", "videotoolbox"] if _sys.platform == "darwin" else ["-hwaccel", "cuda"] if dev == "cuda" else [])
ENC_PREVIEW = (["-c:v", "h264_videotoolbox", "-b:v", "12M"] if _sys.platform == "darwin" else
               ["-c:v", "h264_nvenc", "-cq", "23"] if _shutil.which("nvidia-smi") else ["-c:v", "libx264", "-crf", "23"])

def pts(s):
    return np.array([[float(v) for v in p.split(",")] for p in s.split(";")], np.float32) * [W, H] if s else None

def boxf(x, r): return F.avg_pool2d(x, 2 * r + 1, stride=1, padding=r, count_include_pad=False)

def guided(I, p, r, eps):  # filtro guiado (He et al.), tensores [1,1,H,W]
    mI, mp = boxf(I, r), boxf(p, r)
    a_ = (boxf(I * p, r) - mI * mp) / (boxf(I * I, r) - mI * mI + eps)
    return boxf(a_, r) * I + boxf(mp - a_ * mI, r)

def dil(x, r): return F.max_pool2d(x, 2 * r + 1, stride=1, padding=r) if r > 0 else x
def ero(x, r): return -F.max_pool2d(-x, 2 * r + 1, stride=1, padding=r) if r > 0 else x

# ---------- 1. frames (com 1 s de aquecimento para o RVM) ----------
warm = min(1.0, a.t0)
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", *HWACCEL, "-ss", f"{a.t0 - warm:.4f}", "-i", a.video,
       "-t", f"{a.dur + warm:.4f}", "-vf", f"fps={a.fps},scale={W}:{H}:flags=bicubic,format=rgb24", "-f", "rawvideo", "-"]
allf = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
nwarm, n = int(round(warm * a.fps)), int(round(a.dur * a.fps))
frames = allf[nwarm:nwarm + n]; n = len(frames)
print(f"{n} frames", flush=True)

# ---------- 2. RVM ----------
R = FG = None
if a.engine in ("combo", "rvm") or (a.point is None and a.bbox is None):
    sess = ort.InferenceSession(str(RVM), providers=[p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()])
    rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; ds = np.array([a.ds], np.float32)
    R = np.zeros((n, H, W), np.float16); FG = np.zeros((n, H, W, 3), np.uint8)
    for k, fr in enumerate(allf[:nwarm + n]):
        src = (fr.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ds})
        if k >= nwarm:
            R[k - nwarm] = pha[0, 0]; FG[k - nwarm] = np.clip(fgr[0].transpose(1, 2, 0) * 255, 0, 255)
    del sess
    print("rvm ok", flush=True)

# ---------- 3. SAM 2.1 ----------
S = None
if a.engine in ("combo", "sam2"):
    from sam2.build_sam import build_sam2_video_predictor_hf
    pf = a.pframe if a.pframe is not None else (int(np.argmax([(r > .5).sum() for r in R])) if R is not None else 0)
    P, B = pts(a.point), None
    if a.bbox: B = np.array([float(v) for v in a.bbox.split(",")], np.float32) * [W, H, W, H]
    if P is None and B is None:
        m = (R[pf] > .5).astype(np.uint8)
        if a.box:
            bx = [float(v) for v in a.box.split(",")]; mm = np.zeros_like(m)
            mm[int(bx[1] * H):int(bx[3] * H), int(bx[0] * W):int(bx[2] * W)] = 1; m *= mm
        nc, lab, st, cen = cv2.connectedComponentsWithStats(m)
        if nc < 2: raise SystemExit("RVM não achou pessoa no frame de prompt — passe --point/--bbox")
        score = [st[i, cv2.CC_STAT_AREA] / (1 + 3 * np.hypot(cen[i][0] / W - .5, cen[i][1] / H - .5)) for i in range(1, nc)]
        ci = 1 + int(np.argmax(score)); x, y, w, h = st[ci, :4]
        # caixa folgada (chapéu/objetos que o RVM perde) + pontos positivos no tronco e no rosto
        B = np.array([max(0, x - .12 * w), max(0, y - .18 * h), min(W, x + 1.12 * w), min(H, y + h + .05 * h)], np.float32)
        ys, xs = np.nonzero(lab == ci); top = ys < np.percentile(ys, 12)
        P = np.array([[np.median(xs), np.median(ys)], [np.median(xs[top]), np.median(ys[top])]], np.float32)
    L = np.ones(len(P), np.int32) if P is not None else None
    N = pts(a.neg)
    if N is not None:
        P = N if P is None else np.vstack([P, N])
        L = np.concatenate([L if L is not None else np.zeros(0, np.int32), np.zeros(len(N), np.int32)])
    tmp = Path(tempfile.mkdtemp(prefix="sam2_"))
    for k, fr in enumerate(frames): cv2.imwrite(str(tmp / f"{k:05d}.jpg"), fr[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    pred = build_sam2_video_predictor_hf(SAM, device=dev)
    S = np.zeros((n, H, W), np.float16)
    with torch.inference_mode(), torch.autocast("cuda" if dev == "cuda" else "cpu", dtype=torch.bfloat16, enabled=dev == "cuda"):
        state = pred.init_state(video_path=str(tmp), offload_video_to_cpu=True)
        pred.add_new_points_or_box(inference_state=state, frame_idx=pf, obj_id=1, points=P, labels=L, box=B)
        for rev in (False, True):
            for fi, _, logits in pred.propagate_in_video(state, start_frame_idx=pf, reverse=rev):
                S[fi] = torch.sigmoid(logits[0, 0].float()).cpu().numpy()
    shutil.rmtree(tmp, ignore_errors=True); del pred; torch.cuda.empty_cache() if dev == "cuda" else None
    if a.tsmooth > 0 and n > 2:
        # média temporal ponderada pelo movimento: onde a imagem quase não mudou, junta com os vizinhos
        # (tira a tremida da borda); onde mexeu (mão rápida), fica o frame atual (sem fantasma)
        Sm = S.copy()
        for k in range(n):
            acc, wsum = S[k].astype(np.float32), np.ones((H, W), np.float32)
            for j in (k - 1, k + 1):
                if 0 <= j < n:
                    mot = np.abs(frames[j].astype(np.int16) - frames[k].astype(np.int16)).mean(2)
                    wj = a.tsmooth * np.exp(-cv2.GaussianBlur(mot.astype(np.float32), (0, 0), 3) / 6)
                    acc += wj * S[j]; wsum += wj
            Sm[k] = acc / wsum
        S = Sm
    if a.preview:
        vis = frames[pf][..., ::-1].copy()
        if B is not None: cv2.rectangle(vis, (int(B[0]), int(B[1])), (int(B[2]), int(B[3])), (0, 255, 255), 3)
        for (px_, py_), l in zip(P if P is not None else [], L if L is not None else []):
            cv2.circle(vis, (int(px_), int(py_)), 12, (0, 255, 0) if l else (0, 0, 255), -1)
        cv2.imwrite(str(out / "_prompt.jpg"), vis)
    print(f"sam2 ok (prompt no frame {pf})", flush=True)

# ---------- 4. fusão + refino + saída ----------
prev = None
if a.preview:
    prev = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-", *ENC_PREVIEW,
                             str(out / "_preview.mp4")], stdin=subprocess.PIPE)
lum = torch.tensor([.299, .587, .114], device=dev).view(1, 3, 1, 1)
QA = []
with torch.no_grad():
    for k in range(n):
        img = torch.from_numpy(frames[k]).to(dev).permute(2, 0, 1)[None].float() / 255
        I = (img * lum).sum(1, keepdim=True)
        r = torch.from_numpy(R[k].astype(np.float32)).to(dev)[None, None] if R is not None else None
        if S is not None:
            s = torch.from_numpy(S[k].astype(np.float32)).to(dev)[None, None].clamp(1e-4, 1 - 1e-4)
            # borda SECA: reafia a probabilidade do SAM para uma rampa de ~--edge px (o upsample do SAM é mole)
            lg = torch.log(s / (1 - s))
            al = torch.sigmoid(lg * (4.0 / max(a.edge, .3)))
            if a.gr > 0:                                           # encaixa a rampa no contorno real (raio pequeno)
                g = guided(I, al, a.gr, a.geps).clamp(0, 1)
                band = (dil((al > .5).float(), 2) - ero((al > .5).float(), 2)).clamp(0, 1)
                al = al * (1 - band) + g * band
            if r is not None and a.hair:                           # fios de cabelo: só alfa ALTO do RVM, colado no objeto
                hair = torch.where(r > .6, r, torch.zeros_like(r)) * dil((al > .5).float(), 6)
                al = torch.maximum(al, hair)
            # --- buracos que o SAM deixa ---
            hard = (S[k] > .5).astype(np.uint8)
            # (a) buraco fechado dentro da silhueta (vira frente)
            ff = np.pad(hard, 1)                                   # borda de 0 garante semente de fundo
            cv2.floodFill(ff, np.zeros((H + 4, W + 4), np.uint8), (0, 0), 1)
            holes = (ff[1:-1, 1:-1] == 0).astype(np.float32)
            if R is not None: holes *= (R[k] > .5)                 # vão real entre braço e corpo NÃO é buraco
            # (b) coisa que o RVM diz que é pessoa e o SAM tirou, COLADA na silhueta: alça/mochila por cima do ombro,
            #     mão borrada pelo movimento. Entra o alfa do RVM (mantém o borrado natural da mão), só nessas manchas.
            patch = np.zeros((H, W), np.float32)
            if R is not None and a.fill:
                near = cv2.dilate(hard, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81)))
                away = 1 - cv2.dilate(hard, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
                miss = ((R[k] > .5) & (away > 0)).astype(np.uint8)
                nc, lab, st, _ = cv2.connectedComponentsWithStats(miss)
                keep = np.zeros(nc, bool)
                for ci in range(1, nc):
                    if st[ci, cv2.CC_STAT_AREA] >= a.fill_min and near[lab == ci].any(): keep[ci] = True
                if keep.any():
                    m = cv2.dilate(keep[lab].astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
                    patch = R[k].astype(np.float32) * m
            if holes.any() or patch.any():
                al = torch.maximum(al, torch.from_numpy(np.maximum(holes, patch)).to(dev)[None, None])
        else:
            al = r
            if a.gr > 0:
                g = guided(I, r, a.gr, a.geps).clamp(0, 1)
                e = dil(((r > .02) & (r < .98)).float(), a.gr); al = r * (1 - e) + g * e
            if a.box:
                bx = [float(v) for v in a.box.split(",")]; m = torch.zeros_like(al)
                m[..., int(bx[1] * H):int(bx[3] * H), int(bx[0] * W):int(bx[2] * W)] = 1; al = al * m
        al8 = (al.clamp(0, 1)[0, 0] * 255).byte().cpu().numpy()
        if a.feather > 0: al8 = cv2.GaussianBlur(al8, (0, 0), a.feather)
        col = frames[k]
        if a.despill and FG is not None:
            kk = al8.astype(np.float32)[..., None] / 255
            wedge = np.clip(1 - np.abs(kk - .5) * 2, 0, 1) ** .5
            col = (col * (1 - wedge) + FG[k] * wedge).astype(np.uint8)
        cv2.imwrite(str(out / f"{k:05d}.png"), np.dstack([col[..., ::-1], al8]), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if R is not None:   # QA: pessoa que o RVM vê e ficou FORA do recorte, colada na silhueta (alça, mão, ombro)
            hard8 = (al8 > 127).astype(np.uint8)
            near = cv2.dilate(hard8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
            miss = ((R[k] > .6) & (al8 < 64) & (near > 0)).astype(np.uint8)
            miss = cv2.morphologyEx(miss, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))   # ignora franja de 1–2 px
            nc, lab, st, _ = cv2.connectedComponentsWithStats(miss)
            big = [(int(st[i, cv2.CC_STAT_AREA]), [int(v) for v in st[i, :4]]) for i in range(1, nc) if st[i, cv2.CC_STAT_AREA] >= 400]
            QA.append({"k": k, "miss_px": sum(b[0] for b in big), "miss_boxes": [b[1] for b in big]})
        if prev:
            kk = al8[..., None].astype(np.float32) / 255
            prev.stdin.write((frames[k] * kk + np.array([255, 0, 255], np.float32) * (1 - kk)).astype(np.uint8).tobytes())
if prev: prev.stdin.close(); prev.wait()
import json
(out / "_qa_rvm.json").write_text(json.dumps(QA))
print(f"{n} frames -> {out}")
print("agora rode: python roto_qa.py", out)
