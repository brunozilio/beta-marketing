"""Rotoscopia v3, foco no CABELO (feedback 05/10: "corte de cabelo muito feio" no roto2 sobre azul).
Causa no roto2: na zona do cabelo o alfa era max(SAM, RVM) -> a borda em bloco do SAM virava a silhueta do cabelo
(dura, sem fios), e a franja do fundo verde/escuro aparecia no fundo novo.
v3:
  1. tudo em 1440x2560 (o recorte entra no vídeo REDUZIDO, nunca ampliado como no roto2 de 1080);
  2. RVM (ONNX, GPU, recorrente = estável) dá o alfa fino; na ZONA DO CABELO (em volta da cabeça, até o queixo)
     o alfa é SÓ o do RVM, com o SAM servindo apenas de cerca larga (nada de fundo entra);
  3. no corpo e no microfone (sofá) continua o SAM 2.1 com borda guiada + tapa-buraco do roto2;
  4. cor dos fios: pymatting estimate_foreground_ml no recorte da cabeça (resolve I = aF + (1-a)B) -> sem franja
     verde/escura no fundo branco; no resto, cor original (alfa ~1) ou a cor de frente do RVM na borda.
uso (demucs-venv): python roto3.py NN A B   -> proj/<NN>/roto3_<a>_<b>/a_*.png, f_*.jpg (1440x2560)"""
import os, sys, shutil, tempfile
from pathlib import Path
import numpy as np, cv2, torch
import torch.nn.functional as F
import onnxruntime as ort
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base as B

RVM = Path(os.environ.get("RVM_MODEL") or next((q / "acervo" for q in Path(__file__).resolve().parents if (q / ".claude").is_dir()), Path.home() / "acervo") / "modelos" / "rvm_resnet50_fp32.onnx")   # acervo/modelos; RVM_MODEL sobrepõe
SAM = "facebook/sam2.1-hiera-large"
W, H = (2160, 3840) if os.environ.get("ROTO_4K") else (1440, 2560)   # resolução do recorte
WS, HS = 1080, 1920                                 # resolução do SAM
dev = ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
MIC = [[690, 880], [690, 1090], [930, 960]]         # microfone + suporte no sofá (coords 1080x1920)

def boxf(x, r): return F.avg_pool2d(x, 2 * r + 1, stride=1, padding=r, count_include_pad=False)
def guided(I, p, r, eps):
    mI, mp = boxf(I, r), boxf(p, r)
    a_ = (boxf(I * p, r) - mI * mp) / (boxf(I * I, r) - mI * mI + eps)
    return boxf(a_, r) * I + boxf(mp - a_ * mI, r)
def dil(x, r): return F.max_pool2d(x, 2 * r + 1, stride=1, padding=r) if r > 0 else x
def ero(x, r): return -F.max_pool2d(-x, 2 * r + 1, stride=1, padding=r) if r > 0 else x

def roto(n, a, b):
    out = Path(B.pasta(n)) / (f"roto3k_{a}_{b}" if W == 2160 else f"roto3_{a}_{b}")
    if (out / f"a_{b - 1:05d}.png").exists(): return str(out)
    out.mkdir(parents=True, exist_ok=True)
    sofa = B.SETUP[B.short(n)["clip"]].startswith("couch")
    warm = min(24, a)
    allf = np.stack([cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA) for f in B.ler(n, a - warm, b - a + warm)])
    frames = allf[warm:]; nfr = len(frames)
    # ---------- RVM a 1440 (downsample 0.3 ~ entrada de 768 px no ramo base) ----------
    sess = ort.InferenceSession(str(RVM), providers=[p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()])
    rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; ds = np.array([0.25 if W == 2160 else 0.3], np.float32)
    R = np.zeros((nfr, H, W), np.float16); FG = np.zeros((nfr, H, W, 3), np.uint8)
    for k, fr in enumerate(allf):
        src = (fr.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ds})
        if k >= warm:
            R[k - warm] = pha[0, 0]; FG[k - warm] = np.clip(fgr[0].transpose(1, 2, 0) * 255, 0, 255)
    del sess
    # ---------- SAM 2.1 (pessoa + microfone) a 1080 ----------
    import rosto
    caras = rosto.rastrear(n)["faces"]
    ult = next(c for c in caras if c[1] is not None)
    cheias = []
    for c in caras:                                    # quadro sem rosto detectado herda o último válido
        if c[1] is not None: ult = c
        cheias.append(ult)
    caras = cheias
    fa = caras[a]; s = WS / B.SW
    cx, cy, fw = fa[1] * s, fa[2] * s, fa[3] * s
    box = np.float32([max(0, cx - 2.6 * fw), max(0, cy - 1.4 * fw), WS - 1 if sofa else min(WS - 1, cx + 2.6 * fw), HS - 1])
    P = [[cx, cy], [cx, min(HS - 5, cy + 1.6 * fw)], [cx - 0.9 * fw, min(HS - 5, cy + 2.6 * fw)],
         [cx + 0.9 * fw, min(HS - 5, cy + 2.6 * fw)], [cx, cy - 0.7 * fw]]
    L = [1] * len(P)
    if not sofa:
        P += [[WS * 0.5, HS * 0.96], [WS * 0.15, HS * 0.96], [WS * 0.85, HS * 0.96]]; L += [0, 0, 0]
    from sam2.build_sam import build_sam2_video_predictor_hf
    tmp = Path(tempfile.mkdtemp(prefix="sam2_"))
    for k, fr in enumerate(frames):
        cv2.imwrite(str(tmp / f"{k:05d}.jpg"), cv2.resize(fr, (WS, HS), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    pred = build_sam2_video_predictor_hf(SAM, device=dev)
    S = np.zeros((nfr, HS, WS), np.float16); M = np.zeros((nfr, HS, WS), np.float16) if sofa else None
    with torch.inference_mode(), torch.autocast("cuda" if dev == "cuda" else "cpu", dtype=torch.bfloat16, enabled=dev == "cuda"):
        st = pred.init_state(video_path=str(tmp), offload_video_to_cpu=True)
        pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=1, points=np.float32(P), labels=np.int32(L), box=box)
        if sofa:
            pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=2, points=np.float32(MIC), labels=np.int32([1, 1, 1]),
                                       box=np.float32([560, 740, WS - 1, 1260]))
        for fi, ids, logits in pred.propagate_in_video(st):
            for j, oid in enumerate(ids):
                p = torch.sigmoid(logits[j, 0].float()).cpu().numpy()
                if oid == 1: S[fi] = p
                elif oid == 2: M[fi] = p
    shutil.rmtree(tmp, ignore_errors=True); del pred; torch.cuda.empty_cache() if dev == "cuda" else None
    from pymatting import estimate_foreground_ml
    lum = torch.tensor([.299, .587, .114], device=dev).view(1, 3, 1, 1)
    up = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    k15 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
    with torch.no_grad():
        for k in range(nfr):
            img = frames[k]
            Sk = up(S[k]); Mk = up(M[k]) if M is not None else None
            # pessoa = maior pedaço do SAM (a almofada escura vira ilha solta)
            hardP = (Sk > .5).astype(np.uint8)
            ncp, labp, sttp, _ = cv2.connectedComponentsWithStats(hardP)
            main = (labp == 1 + int(np.argmax(sttp[1:, cv2.CC_STAT_AREA]))) if ncp > 1 else hardP.astype(bool)
            core = main | ((Mk > .5) if Mk is not None else False)
            # --- corpo/microfone: SAM com borda guiada (como o roto2), na escala 1440
            It = torch.from_numpy(img).to(dev).permute(2, 0, 1)[None].float() / 255
            I1 = (It * lum).sum(1, keepdim=True)
            sp = torch.from_numpy(np.clip(Sk * main, 1e-4, 1 - 1e-4)).to(dev)[None, None]
            al = torch.sigmoid(torch.log(sp / (1 - sp)) * 1.5)
            g = guided(I1, al, 4, 1e-4).clamp(0, 1)
            band = (dil((al > .5).float(), 4) - ero((al > .5).float(), 4)).clamp(0, 1)
            corpo = al * (1 - band) + g * band
            if Mk is not None:
                mp_ = torch.from_numpy(np.clip(Mk, 1e-4, 1 - 1e-4)).to(dev)[None, None]
                am = guided(I1, torch.sigmoid(torch.log(mp_ / (1 - mp_)) * 4.0), 3, 1e-4).clamp(0, 1)
                corpo = torch.maximum(corpo, am)
            corpo = corpo[0, 0].cpu().numpy()
            # frestas e buracos da união (conector do microfone / blusa) onde o RVM diz que é frente
            fecho = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_CLOSE, k15) > 0
            fill = (fecho & ~core & (R[k] > .3)).astype(np.float32)
            ff = np.pad((core | (fill > 0)).astype(np.uint8), 1); cv2.floodFill(ff, np.zeros((H + 4, W + 4), np.uint8), (0, 0), 1)
            hol = (ff[1:-1, 1:-1] == 0).astype(np.uint8)
            if hol.any():
                nh, labh, sth, _ = cv2.connectedComponentsWithStats(hol)
                peq = np.zeros(nh, bool); peq[1:] = sth[1:, cv2.CC_STAT_AREA] < 4500
                fill = np.maximum(fill, (peq[labh] | ((labh > 0) & (R[k] > .5))).astype(np.float32))
            corpo = np.maximum(corpo, cv2.GaussianBlur(fill, (0, 0), 1.2))
            # --- zona do cabelo: em volta da cabeça até o queixo, borda macia; alfa = RVM puro dentro da cerca
            fk = caras[min(a + k, len(caras) - 1)]
            hx, hy, hw = fk[1] * W / B.SW, fk[2] * H / B.SH, fk[3] * W / B.SW
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            zona = np.clip((hy + 0.62 * hw - yy) / (0.25 * hw), 0, 1) * np.clip((2.3 * hw - np.abs(xx - hx)) / (0.4 * hw), 0, 1)
            kc = int(61 * W / 1440) | 1
            cerca = cv2.GaussianBlur(cv2.dilate(core.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kc, kc))).astype(np.float32), (0, 0), 8 * W / 1440)
            # níveis: o alfa baixo do RVM em volta do cabelo é fundo (névoa cinza no branco); os fios ficam
            cabelo = np.clip((R[k].astype(np.float32) - 0.14) / (0.88 - 0.14), 0, 1) * np.clip(cerca, 0, 1)
            # LED ciano atrás dela entra como "cabelo" semitransparente: fora do miolo da pessoa, ciano forte sai
            imf = img.astype(np.float32) / 255
            ciano = ((imf[..., 2] - imf[..., 0] > 0.22) & (imf[..., 1] - imf[..., 0] > 0.15)).astype(np.float32)
            ciano *= 1 - (cv2.erode(main.astype(np.uint8), k15) > 0)
            cabelo *= 1 - 0.85 * cv2.GaussianBlur(ciano, (0, 0), 3)
            cabelo = np.where(main & (cv2.erode(main.astype(np.uint8), k15) > 0), np.maximum(cabelo, 1.0), cabelo)   # miolo do rosto opaco
            alfa = zona * cabelo + (1 - zona) * np.maximum(corpo, np.where(cv2.dilate(core.astype(np.uint8), k15) > 0, R[k], 0))
            alfa = np.clip(alfa, 0, 1)
            # só o que toca a pessoa/microfone (tira ilhas)
            a8 = (alfa * 255).astype(np.uint8)
            nc, lab, stt, _ = cv2.connectedComponentsWithStats((a8 > 60).astype(np.uint8))
            if nc > 2:
                keep = np.zeros(nc, bool)
                for ci in range(1, nc):
                    if core[lab == ci].any(): keep[ci] = True
                km = cv2.dilate(keep[lab].astype(np.uint8), np.ones((21, 21), np.uint8))
                alfa = alfa * cv2.GaussianBlur(km.astype(np.float32), (0, 0), 4)
            # --- cor: estimate_foreground_ml no quadrado da cabeça (fios sem franja do fundo); resto = original / fgr do RVM
            cor = img.astype(np.float32) / 255
            borda = (alfa > 0.02) & (alfa < 0.97)
            wedge = np.clip(1 - np.abs(alfa - .5) * 2, 0, 1)[..., None] ** .5
            cor = cor * (1 - wedge) + (FG[k].astype(np.float32) / 255) * wedge
            x0, x1 = int(max(0, hx - 2.5 * hw)), int(min(W, hx + 2.5 * hw))
            y0, y1 = int(max(0, hy - 2.2 * hw)), int(min(H, hy + 1.2 * hw))
            if borda[y0:y1, x0:x1].any():
                fgc = estimate_foreground_ml(img[y0:y1, x0:x1].astype(np.float64) / 255, alfa[y0:y1, x0:x1].astype(np.float64),
                                             n_small_iterations=2, n_big_iterations=2)
                zc = zona[y0:y1, x0:x1, None]
                cor[y0:y1, x0:x1] = cor[y0:y1, x0:x1] * (1 - zc) + np.clip(fgc, 0, 1).astype(np.float32) * zc
            # despill na borda do cabelo: o rim ciano do LED vira franja ciano no branco -> verde/azul não passam do vermelho
            bz = (zona > 0.05)[..., None]                   # zona toda do cabelo (pele/boca: vermelho já domina, não muda)
            r_ = cor[..., 0:1]
            limpo = np.concatenate([r_, np.minimum(cor[..., 1:2], r_ * 1.02 + 0.02), np.minimum(cor[..., 2:3], r_ * 0.98 + 0.02)], 2)
            cor = np.where(bz, limpo, cor)
            cv2.imwrite(str(out / f"a_{a + k:05d}.png"), (alfa * 255 + .5).astype(np.uint8))
            cv2.imwrite(str(out / f"f_{a + k:05d}.jpg"), (np.clip(cor, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1],
                        [cv2.IMWRITE_JPEG_QUALITY, 97])
    print(f"roto3 #{n:02d} {a}-{b}: {nfr} quadros -> {out}", flush=True)
    return str(out)

if __name__ == "__main__":
    roto(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
