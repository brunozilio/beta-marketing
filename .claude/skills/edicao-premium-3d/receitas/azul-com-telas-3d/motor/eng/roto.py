"""Rotoscopia com Meta SAM 2.1 (large, GPU) em modo VÍDEO numa janela de quadros do short polido.
Saída em proj/<NN>/roto_<a>_<b>/: a_<quadro>.png (alpha 1080x1920) e f_<quadro>.jpg (cor descontaminada).
Borda igual ao still aprovado: silhueta binária do SAM (cabelo sólido, vãos dos cachos transparentes), faixa da
fronteira refinada por guided filter guiado pela imagem, descontaminação de cor só na faixa."""
import os, sys, json, shutil, tempfile, subprocess, numpy as np, cv2, torch
import base as B
import rosto

dev = ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")

SK = os.path.expanduser(os.environ.get("SAM2_CKPT") or str(next((q / "acervo" for q in Path(__file__).resolve().parents if (q / ".claude").is_dir()), Path.home() / "acervo") / "modelos" / "sam2.1_hiera_large.pt"))   # checkpoint do SAM 2.1 large
CFG = "configs/sam2.1/sam2.1_hiera_l.yaml"
RW, RH = 1080, 1920

def refinar(rgb, lg, fw):
    """rgb uint8 RHxRWx3, lg logits float32 -> (alpha, fg float32)"""
    H, W = rgb.shape[:2]
    lg = cv2.GaussianBlur(lg, (0, 0), 1.2)
    m = (lg > 0).astype(np.uint8)
    k = max(3, int(fw * 0.010)) | 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 2: m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    r = max(3, int(fw * 0.022))
    g = cv2.ximgproc.guidedFilter(rgb, m * 255, radius=r, eps=(0.02 * 255) ** 2).astype(np.float32) / 255
    ker = np.ones((2 * r + 1, 2 * r + 1), np.uint8)
    band = cv2.dilate(m, ker) - cv2.erode(m, ker)
    a = np.where(band > 0, np.clip((g - 0.08) / 0.84, 0, 1), m.astype(np.float32))
    a = cv2.GaussianBlur(a, (0, 0), 0.6)
    f = rgb.astype(np.float32) / 255
    core = (a > 0.97).astype(np.float32)
    est = np.zeros_like(f); ws = np.zeros((H, W), np.float32)
    for sig in (2, 5, 12):
        est += cv2.GaussianBlur(f * core[..., None], (0, 0), sig); ws += cv2.GaussianBlur(core, (0, 0), sig)
    est = est / np.maximum(ws, 1e-4)[..., None]
    mix = (np.clip((0.97 - a) / 0.5, 0, 1) * (band > 0))[..., None]
    return a, f * (1 - mix) + est * mix

MIC_SOFA = [[690, 880], [690, 1090], [930, 960]]        # microfone branco + suporte (cenário do sofá, 1080x1920)

def janela(n, a, b, neg_bancada=None, com_mic=None):
    """roto dos quadros [a, b) do short n. neg_bancada=None decide pelo cenário (bancada = pontos negativos embaixo)"""
    out = os.path.join(B.pasta(n), f"roto_{a}_{b}")
    if os.path.exists(os.path.join(out, f"a_{b - 1:05d}.png")): return out
    os.makedirs(out, exist_ok=True)
    setup = B.SETUP[B.short(n)["clip"]]
    if neg_bancada is None: neg_bancada = setup == "counter_pink"
    if com_mic is None: com_mic = setup.startswith("couch")
    if not os.path.exists(SK):
        raise FileNotFoundError(f"falta o checkpoint do SAM 2.1 ({SK}): baixe sam2.1_hiera_large.pt para essa pasta ou defina SAM2_CKPT")
    from sam2.build_sam import build_sam2_video_predictor
    pred = build_sam2_video_predictor(CFG, SK, device=torch.device(dev))
    tmp = tempfile.mkdtemp(prefix="sam_")
    frames = []
    for i, f in enumerate(B.ler(n, a, b - a)):
        sm = cv2.resize(f, (RW, RH), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(tmp, f"{i:05d}.jpg"), sm[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95]); frames.append(sm)
    faces = rosto.rastrear(n)["faces"]
    fa = faces[a]; s = RW / B.SW
    cx, cy, fw = fa[1] * s, fa[2] * s, fa[3] * s
    box = np.float32([max(0, cx - 2.6 * fw), max(0, cy - 1.4 * fw), RW - 1 if B.SETUP[B.short(n)["clip"]].startswith("couch") else min(RW - 1, cx + 2.6 * fw), RH - 1])
    pts = [[cx, cy], [cx, min(RH - 5, cy + 1.6 * fw)], [cx - 0.9 * fw, min(RH - 5, cy + 2.6 * fw)],
           [cx + 0.9 * fw, min(RH - 5, cy + 2.6 * fw)], [cx, cy - 0.7 * fw]]
    if com_mic: pts += MIC_SOFA                           # no ex2 o microfone entra no recorte (está na frente dela)
    lab = [1] * len(pts)
    if neg_bancada:
        pts += [[RW * 0.5, RH * 0.96], [RW * 0.15, RH * 0.96], [RW * 0.85, RH * 0.96]]; lab += [0, 0, 0]
    with torch.inference_mode(), torch.autocast("cuda" if dev == "cuda" else "cpu", dtype=torch.bfloat16, enabled=dev == "cuda"):
        st = pred.init_state(video_path=tmp)
        pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=1, points=np.float32(pts),
                                   labels=np.int32(lab), box=box)
        for fi, ids, logits in pred.propagate_in_video(st):
            lg = logits[0, 0].float().cpu().numpy()
            lg = cv2.resize(lg, (RW, RH), interpolation=cv2.INTER_LINEAR)
            alpha, fg = refinar(frames[fi], lg, fw)
            cv2.imwrite(os.path.join(out, f"a_{a + fi:05d}.png"), (alpha * 255 + 0.5).astype(np.uint8))
            cv2.imwrite(os.path.join(out, f"f_{a + fi:05d}.jpg"), (fg[..., ::-1] * 255 + 0.5).astype(np.uint8),
                        [cv2.IMWRITE_JPEG_QUALITY, 96])
        pred.reset_state(st)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"roto #{n:02d} quadros {a}-{b}: ok -> {out}")
    return out

if __name__ == "__main__":
    n, a, b = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    janela(n, a, b)
