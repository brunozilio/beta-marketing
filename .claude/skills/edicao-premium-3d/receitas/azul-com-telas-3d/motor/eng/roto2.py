"""Rotoscopia "combo" (adaptada da skill motion-doc-/roto_person.py) para o recorte no canto:
  1. RVM (Robust Video Matting, ONNX, GPU) dá o alfa fino dos fios de cabelo (recorrente = estável);
  2. Meta SAM 2.1 hiera-large rastreia a PESSOA (obj 1) e o MICROFONE (obj 2, cenário do sofá) no trecho todo;
  3. fusão: miolo = SAM; borda = filtro guiado na imagem; fios = RVM dentro do SAM dilatado; buracos do SAM
     tapados pelo RVM; despill da borda com a cor de frente do RVM; suavização temporal da borda.
Quadros lidos pelo índice EXATO do short (mesmo leitor do render). Saída: proj/<NN>/roto2_<a>_<b>/a_*.png, f_*.jpg
uso (demucs-venv): python roto2.py NN A B"""
import os, sys, shutil, tempfile, json
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
import onnxruntime as ort
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base as B

RVM = Path(os.environ.get("RVM_MODEL") or next((q / "acervo" for q in Path(__file__).resolve().parents if (q / ".claude").is_dir()), Path.home() / "acervo") / "modelos" / "rvm_resnet50_fp32.onnx")   # acervo/modelos; RVM_MODEL sobrepõe
SAM = "facebook/sam2.1-hiera-large"
W, H, dev = 1080, 1920, ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
EDGE, GR, GEPS, HAIR = 2.6, 3, 1e-4, 1          # borda macia (cabelo natural) + fios do RVM
MIC = [[690, 880], [690, 1090], [930, 960]]   # microfone branco + suporte no sofá (coords 1080x1920)

def boxf(x, r): return F.avg_pool2d(x, 2 * r + 1, stride=1, padding=r, count_include_pad=False)
def guided(I, p, r, eps):
    mI, mp = boxf(I, r), boxf(p, r)
    a_ = (boxf(I * p, r) - mI * mp) / (boxf(I * I, r) - mI * mI + eps)
    return boxf(a_, r) * I + boxf(mp - a_ * mI, r)
def dil(x, r): return F.max_pool2d(x, 2 * r + 1, stride=1, padding=r) if r > 0 else x
def ero(x, r): return -F.max_pool2d(-x, 2 * r + 1, stride=1, padding=r) if r > 0 else x

def roto(n, a, b):
    out = Path(B.pasta(n)) / f"roto2_{a}_{b}"
    if (out / f"a_{b - 1:05d}.png").exists(): return str(out)
    out.mkdir(parents=True, exist_ok=True)
    setup = B.SETUP[B.short(n)["clip"]]
    sofa = setup.startswith("couch")
    warm = min(24, a)
    allf = np.stack([cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA) for f in B.ler(n, a - warm, b - a + warm)])
    frames = allf[warm:]; nfr = len(frames)
    # ---------- RVM ----------
    sess = ort.InferenceSession(str(RVM), providers=[p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()])
    rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; ds = np.array([0.4], np.float32)
    R = np.zeros((nfr, H, W), np.float16); FG = np.zeros((nfr, H, W, 3), np.uint8)
    for k, fr in enumerate(allf):
        src = (fr.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ds})
        if k >= warm:
            R[k - warm] = pha[0, 0]; FG[k - warm] = np.clip(fgr[0].transpose(1, 2, 0) * 255, 0, 255)
    del sess
    # ---------- SAM 2.1 (pessoa + microfone) ----------
    import rosto
    fa = rosto.rastrear(n)["faces"][a]; s = W / B.SW
    cx, cy, fw = fa[1] * s, fa[2] * s, fa[3] * s
    box = np.float32([max(0, cx - 2.6 * fw), max(0, cy - 1.4 * fw), W - 1 if sofa else min(W - 1, cx + 2.6 * fw), H - 1])
    P = [[cx, cy], [cx, min(H - 5, cy + 1.6 * fw)], [cx - 0.9 * fw, min(H - 5, cy + 2.6 * fw)],
         [cx + 0.9 * fw, min(H - 5, cy + 2.6 * fw)], [cx, cy - 0.7 * fw]]
    L = [1] * len(P)
    if not sofa:
        P += [[W * 0.5, H * 0.96], [W * 0.15, H * 0.96], [W * 0.85, H * 0.96]]; L += [0, 0, 0]
    from sam2.build_sam import build_sam2_video_predictor_hf
    tmp = Path(tempfile.mkdtemp(prefix="sam2_"))
    for k, fr in enumerate(frames): cv2.imwrite(str(tmp / f"{k:05d}.jpg"), fr[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    pred = build_sam2_video_predictor_hf(SAM, device=dev)
    S = np.zeros((nfr, H, W), np.float16); M = np.zeros((nfr, H, W), np.float16) if sofa else None
    with torch.inference_mode(), torch.autocast("cuda" if dev == "cuda" else "cpu", dtype=torch.bfloat16, enabled=dev == "cuda"):
        st = pred.init_state(video_path=str(tmp), offload_video_to_cpu=True)
        pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=1, points=np.float32(P), labels=np.int32(L), box=box)
        if sofa:
            pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=2, points=np.float32(MIC), labels=np.int32([1, 1, 1]),
                                       box=np.float32([560, 740, W - 1, 1260]))
        for fi, ids, logits in pred.propagate_in_video(st):
            for j, oid in enumerate(ids):
                p = torch.sigmoid(logits[j, 0].float()).cpu().numpy()
                if oid == 1: S[fi] = p
                elif oid == 2: M[fi] = p
    shutil.rmtree(tmp, ignore_errors=True); del pred; torch.cuda.empty_cache() if dev == "cuda" else None
    # suavização temporal ponderada pelo movimento (tira a tremida da borda sem fantasma)
    Sm = S.copy()
    for k in range(nfr):
        acc, wsum = S[k].astype(np.float32), np.ones((H, W), np.float32)
        for j in (k - 1, k + 1):
            if 0 <= j < nfr:
                mot = np.abs(frames[j].astype(np.int16) - frames[k].astype(np.int16)).mean(2)
                wj = np.exp(-cv2.GaussianBlur(mot.astype(np.float32), (0, 0), 3) / 6)
                acc += wj * S[j]; wsum += wj
        Sm[k] = acc / wsum
    S = Sm
    # ---------- fusão ----------
    lum = torch.tensor([.299, .587, .114], device=dev).view(1, 3, 1, 1)
    with torch.no_grad():
        for k in range(nfr):
            img = torch.from_numpy(frames[k]).to(dev).permute(2, 0, 1)[None].float() / 255
            I = (img * lum).sum(1, keepdim=True)
            r = torch.from_numpy(R[k].astype(np.float32)).to(dev)[None, None]
            sp = torch.from_numpy(S[k].astype(np.float32)).to(dev)[None, None].clamp(1e-4, 1 - 1e-4)
            lg = torch.log(sp / (1 - sp)); al = torch.sigmoid(lg * (4.0 / EDGE))
            g = guided(I, al, GR, GEPS).clamp(0, 1)
            band = (dil((al > .5).float(), 3) - ero((al > .5).float(), 3)).clamp(0, 1)
            al = al * (1 - band) + g * band
            hair = torch.where(r > .35, r, torch.zeros_like(r)) * dil((al > .5).float(), 10)
            al = torch.maximum(al, hair)
            # pessoa = só o MAIOR pedaço do SAM (ele às vezes pega a almofada escura do sofá como ilha solta)
            hardP = (S[k] > .5).astype(np.uint8)
            ncp, labp, sttp, _ = cv2.connectedComponentsWithStats(hardP)
            main = (labp == 1 + int(np.argmax(sttp[1:, cv2.CC_STAT_AREA]))) if ncp > 1 else hardP.astype(bool)
            if M is not None:                       # microfone: objeto rígido, borda guiada
                mp_ = torch.from_numpy(M[k].astype(np.float32)).to(dev)[None, None].clamp(1e-4, 1 - 1e-4)
                am = torch.sigmoid(torch.log(mp_ / (1 - mp_)) * 4.0)
                am = guided(I, am, 2, 1e-4).clamp(0, 1)
                al = torch.maximum(al, am)
            core = main | ((M[k] >.5) if M is not None else False)
            # frestas finas entre microfone e corpo (nenhum dos dois SAM > .5): fecha onde o RVM diz que é frente
            cu8 = core.astype(np.uint8)
            fecho = cv2.morphologyEx(cu8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
            fill = ((fecho > 0) & ~core & (R[k] > .3)).astype(np.float32)
            core2 = core | (fill > 0)
            # buracos da união pessoa+microfone (conector/blusa atrás do suporte): pequenos = tapa sempre,
            # grandes só onde o RVM diz que é frente (vão real entre braço e corpo continua vazado)
            ff = np.pad(core2.astype(np.uint8), 1); cv2.floodFill(ff, np.zeros((H + 4, W + 4), np.uint8), (0, 0), 1)
            hol = (ff[1:-1, 1:-1] == 0).astype(np.uint8)
            if hol.any():
                nh, labh, sth, _ = cv2.connectedComponentsWithStats(hol)
                peq = np.zeros(nh, bool); peq[1:] = sth[1:, cv2.CC_STAT_AREA] < 2500
                fill = np.maximum(fill, (peq[labh] | ((labh > 0) & (R[k] > .5))).astype(np.float32))
            if fill.any():
                fill = cv2.GaussianBlur(cv2.dilate(fill, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
                al = torch.maximum(al, torch.from_numpy(fill).to(dev)[None, None])
            core = core2
            al8 = (al.clamp(0, 1)[0, 0] * 255).byte().cpu().numpy()
            # só a pessoa (+ microfone): componentes soltos que não tocam o miolo saem (almofada, pedaço de sofá)
            nc, lab, stt, _ = cv2.connectedComponentsWithStats((al8 > 100).astype(np.uint8))
            if nc > 2:
                keep = np.zeros(nc, bool)
                for ci in range(1, nc):
                    if core[lab == ci].any(): keep[ci] = True
                km = cv2.dilate(keep[lab].astype(np.uint8), np.ones((15, 15), np.uint8))
                al8 = (al8.astype(np.float32) * cv2.GaussianBlur(km.astype(np.float32), (0, 0), 3)).astype(np.uint8)
            kk = al8.astype(np.float32)[..., None] / 255
            wedge = np.clip(1 - np.abs(kk - .5) * 2, 0, 1) ** .5
            col = (frames[k] * (1 - wedge) + FG[k] * wedge).astype(np.uint8)
            cv2.imwrite(str(out / f"a_{a + k:05d}.png"), al8)
            cv2.imwrite(str(out / f"f_{a + k:05d}.jpg"), col[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96])
    print(f"roto2 #{n:02d} {a}-{b}: {nfr} quadros -> {out}", flush=True)
    return str(out)

if __name__ == "__main__":
    roto(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
