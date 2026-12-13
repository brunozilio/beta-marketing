#!/usr/bin/env python3
"""Recorte da pessoa com SAM 2.1 no vídeo inteiro (um plano só: um pedido no quadro 0).

Uso: python3 roto.py --projeto DIR [--modelo l|b+] [--mic "x0,y0,x1,y1"]
Saída: DIR/mascaras/NNNN.png (alfa) e, com --mic, DIR/mascaras/mic.png (microfone parado, somado a todas).
Placa de vídeo: CUDA no Windows, MPS no Mac. ~2,8 s por quadro no M1 Pro com o modelo large.
O microfone fica de fora do recorte se não for marcado (ele reclamou disso): veja um quadro e passe a caixa.
Memória: o SAM carrega cada quadro como 1024x1024 em float32 (12,6 MB). Vídeo longo estoura 16 GB, então
roda em blocos (--bloco, padrão 300 quadros): o bloco seguinte começa da máscara final do anterior, sem salto.
Blocos já prontos (todas as máscaras no disco) são pulados: dá para retomar se cair.
"""
import argparse, json, os, time, glob, shutil, numpy as np, cv2, torch
os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')

def dispositivo():
    if torch.cuda.is_available(): return torch.device('cuda')
    if torch.backends.mps.is_available(): return torch.device('mps')
    return torch.device('cpu')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projeto', required=True); ap.add_argument('--modelo', default='l')
    ap.add_argument('--ckpt', default=os.environ.get('TELA_DIVIDIDA_SAM2', os.path.expanduser('~/.cache/tela-dividida/sam2')), help='pasta dos pesos do SAM 2.1')
    ap.add_argument('--mic', help='caixa do microfone "x0,y0,x1,y1" no quadro original')
    ap.add_argument('--bloco', type=int, default=300, help='quadros por bloco (memória)')
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto)); pj = json.load(open(os.path.join(P, 'dados/projeto.json')))
    W, H, fx, fy = pj['largura'], pj['altura'], pj['rosto']['x'], pj['rosto']['y']; k = H / 720
    cfg = {'l': ('configs/sam2.1/sam2.1_hiera_l.yaml', 'sam2.1_hiera_large.pt'), 'b+': ('configs/sam2.1/sam2.1_hiera_b+.yaml', 'sam2.1_hiera_base_plus.pt')}[a.modelo]
    from sam2.build_sam import build_sam2_video_predictor, build_sam2
    dev = dispositivo(); print('dispositivo:', dev)
    pred = build_sam2_video_predictor(cfg[0], os.path.join(a.ckpt, cfg[1]), device=dev)
    out = os.path.join(P, 'mascaras'); os.makedirs(out, exist_ok=True)
    # caixa e pontos relativos ao rosto (calibrados num vídeo 1280x720 de pessoa falando com microfone)
    box = np.array([max(0, fx - 405 * k), max(0, fy - 195 * k), min(W - 1, fx + 345 * k), H - 1], np.float32)
    pts = np.array([[fx, fy], [fx, fy - 125 * k], [fx - 55 * k, fy + 235 * k], [fx + 125 * k, fy + 325 * k]], np.float32)
    pts = np.clip(pts, [0, 0], [W - 1, H - 1])
    t0 = time.time(); off = dev.type != 'cuda'
    quadros = sorted(glob.glob(os.path.join(P, 'frames/av/*.jpg'))); N = len(quadros); n = 0; prev = None
    for b0 in range(0, N, a.bloco):
        b1 = min(N, b0 + a.bloco + 1)                                      # 1 quadro de sobra: liga com o próximo bloco
        feitos = all(os.path.exists(os.path.join(out, f'{i + 1:04d}.png')) for i in range(b0, b1))
        if feitos:
            prev = cv2.imread(os.path.join(out, f'{b1:04d}.png'), 0).astype(np.float32) / 255; n += b1 - b0; continue
        tmp = os.path.join(P, 'mascaras', '_bloco'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        for j, f in enumerate(quadros[b0:b1]): os.symlink(f, os.path.join(tmp, f'{j:05d}.jpg'))
        with torch.inference_mode(), (torch.autocast('cuda', dtype=torch.bfloat16) if dev.type == 'cuda' else torch.autocast('cpu', enabled=False)):
            st = pred.init_state(video_path=tmp, offload_video_to_cpu=off, offload_state_to_cpu=off)
            if prev is None:
                pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=1, points=pts, labels=np.ones(len(pts), np.int32), box=box)
            else:
                pred.add_new_mask(inference_state=st, frame_idx=0, obj_id=1, mask=torch.from_numpy(prev > 0.5))
            for fi, ids, logits in pred.propagate_in_video(st):
                m = cv2.resize(torch.sigmoid(logits[0, 0].float()).cpu().numpy(), (W, H), interpolation=cv2.INTER_LINEAR)
                cv2.imwrite(os.path.join(out, f'{b0 + fi + 1:04d}.png'), np.clip(m * 255 + .5, 0, 255).astype(np.uint8))
                if fi == b1 - b0 - 1: prev = m
                if fi > 0 or b0 == 0: n += 1
                if n % 100 == 0: print(f'{n} quadros, {n / (time.time() - t0):.2f} q/s', flush=True)
            del st
        if dev.type == 'mps': torch.mps.empty_cache()
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'{n} máscaras em {time.time() - t0:.0f}s')
    if a.mic:
        from sam2.sam2_image_predictor import SAM2ImagePredictor
        x0, y0, x1, y1 = [float(v) for v in a.mic.split(',')]
        ip = SAM2ImagePredictor(build_sam2(cfg[0], os.path.join(a.ckpt, cfg[1]), device=dev)); acc = None
        quadros = sorted(glob.glob(os.path.join(P, 'frames/av/*.jpg')))
        for f in [quadros[0], quadros[len(quadros) // 2], quadros[-1]]:
            ip.set_image(cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB))
            ms, sc, _ = ip.predict(point_coords=np.array([[(x0 + x1) / 2, (y0 + y1) / 2]], np.float32), point_labels=np.array([1]), box=np.array([x0, y0, x1, y1], np.float32), multimask_output=True)
            mm = ms[int(np.argmax(sc))].astype(np.float32); acc = mm if acc is None else np.maximum(acc, mm)
        cv2.imwrite(os.path.join(out, 'mic.png'), (cv2.GaussianBlur(acc, (5, 5), 0) * 255).astype(np.uint8)); print('microfone salvo')

if __name__ == '__main__':
    main()
