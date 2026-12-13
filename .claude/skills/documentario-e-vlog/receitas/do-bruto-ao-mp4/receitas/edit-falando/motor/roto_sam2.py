# Roto da pessoa com Meta SAM 2.1 (GPU: CUDA no Windows/NVIDIA, MPS no Mac). So no MODO COMPLETO:
# no modo leve este passo e pulado e o render recorta a pessoa com o MediaPipe (mais rapido, borda mais mole).
#   python <skill>/motor/roto_sam2.py auto          so as janelas onde ha texto atras da cabeca (pelo roteiro)
#   python <skill>/motor/roto_sam2.py planos        o video inteiro, plano a plano
#   python <skill>/motor/roto_sam2.py 1200-1260 ... janelas de quadros
# saida: roto/m_<quadro>.png (metade da resolucao da fonte), lidos com indice EXATO de quadro.
import os, sys, json, shutil, subprocess, time, tempfile
os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')
import config
if not config.PERFIL['sam'] and '--forcar' not in sys.argv:
    print('Modo leve: recorte pelo MediaPipe no proprio render, nada a fazer aqui. '
          '(Para usar o SAM mesmo assim: --forcar, com o SAM 2.1 instalado.)')
    sys.exit(0)
sys.argv = [a for a in sys.argv if a != '--forcar']
import numpy as np, cv2, torch
import motor as M

FF = config.FF
MODELO = config.sam_modelo()                        # l = large (melhor), b+ = base_plus (mais rapido)
CFG = {'l': 'configs/sam2.1/sam2.1_hiera_l.yaml', 'b+': 'configs/sam2.1/sam2.1_hiera_b+.yaml'}[MODELO]
CK = os.path.join(config.MODELOS_DIR, {'l': 'sam2.1_hiera_large.pt', 'b+': 'sam2.1_hiera_base_plus.pt'}[MODELO])
if not os.path.exists(CK):
    outro = os.path.join(config.MODELOS_DIR, {'l': 'sam2.1_hiera_base_plus.pt', 'b+': 'sam2.1_hiera_large.pt'}[MODELO])
    if os.path.exists(outro):
        MODELO = 'b+' if MODELO == 'l' else 'l'
        CFG = {'l': 'configs/sam2.1/sam2.1_hiera_l.yaml', 'b+': 'configs/sam2.1/sam2.1_hiera_b+.yaml'}[MODELO]
        CK = outro
    else:
        raise SystemExit(f'Pesos do SAM 2.1 nao encontrados em {config.MODELOS_DIR}. Rode "kit reparar" ou use o '
                         f'modo leve (o render recorta a pessoa pelo MediaPipe).')
RW, RH = M.SW // 2, M.SH // 2

def janelas_auto():
    import roteiro
    js = []
    for e in roteiro.ELEMENTOS:
        if getattr(e, 'atras', False) and isinstance(e, M.Letreiro):
            js.append((max(0, int(e.t0 * M.FPS) - 3), min(M.N_QUADROS, int(e.t1 * M.FPS) + 3)))
    js.sort(); fund = []
    for a, b in js:                                  # junta janelas sobrepostas
        if fund and a <= fund[-1][1]: fund[-1] = (fund[-1][0], max(fund[-1][1], b))
        else: fund.append((a, b))
    # nao atravessa corte: divide a janela em cada corte (o prompt e feito no 1o quadro de cada pedaco)
    cortes = [int(round(c * M.FPS)) for c in M.CORTES[1:-1]]
    out = []
    for a, b in fund:
        pts = [a] + [c for c in cortes if a < c < b] + [b]
        out += [(pts[i], pts[i + 1]) for i in range(len(pts) - 1) if pts[i + 1] > pts[i]]
    return out

def main():
    args = sys.argv[1:] or ['auto']
    if args[0] == 'auto': JAN = janelas_auto()
    elif args[0] == 'planos':
        JAN = [(int(round(M.CORTES[k] * M.FPS)), int(round(M.CORTES[k + 1] * M.FPS))) for k in range(len(M.CORTES) - 1)]
    else: JAN = [tuple(int(v) for v in x.split('-')) for x in args]
    if not JAN: print('nada para recortar (nenhum texto atras da pessoa)'); return

    from sam2.build_sam import build_sam2_video_predictor
    dev = torch.device(config.dispositivo())
    pred = build_sam2_video_predictor(CFG, CK, device=dev)
    faces = {f['i']: f for f in json.load(open(config.caminho('faces.json')))['faces'] if f['cx'] is not None}
    os.makedirs(config.caminho('roto'), exist_ok=True)

    chaves = np.array(sorted(faces), int)

    def rosto_perto(i):
        """deteccao mais proxima do quadro i; sem nenhuma no video, um rosto no centro"""
        if len(chaves):
            j = int(chaves[int(np.argmin(np.abs(chaves - i)))])
            if abs(j - i) > 40: print(f'AVISO: sem rosto perto do quadro {i}; usando o do quadro {j}.', flush=True)
            return faces[j]
        print('AVISO: nenhum rosto no video; o recorte parte do centro do quadro.', flush=True)
        return {'cx': M.SW / 2, 'cy': M.SH * 0.4, 'w': 0.22 * M.BASE_W}

    autocast = torch.autocast('cuda', dtype=torch.bfloat16) if dev.type == 'cuda' else torch.autocast('cpu', enabled=False)
    for k, (a, b) in enumerate(JAN):
        tmp = tempfile.mkdtemp(prefix='sam_')
        pre = max(0, a - 48)
        subprocess.run([FF, '-v', 'error', '-ss', f'{pre / M.FPS:.6f}', '-i', config.SRC, '-copyts',
                        '-vf', f"select='gte(n+{pre}\\,{a})',scale={RW}:{RH}", '-fps_mode', 'passthrough', '-frames:v', str(b - a),
                        '-q:v', '2', '-start_number', '0', os.path.join(tmp, '%05d.jpg')], check=True)
        t0 = time.time(); feitos = 0
        with torch.inference_mode(), autocast:
            st = pred.init_state(video_path=tmp, offload_video_to_cpu=(dev.type != 'cuda'),
                                 offload_state_to_cpu=(dev.type != 'cuda'))
            f = rosto_perto(a); s = RW / M.SW
            cx, cy, w = f['cx'] * s, f['cy'] * s, f['w'] * s
            box = np.array([max(0, cx - 1.7 * w), max(0, cy - 1.0 * w), min(RW - 1, cx + 1.7 * w), RH - 1], np.float32)
            pts = np.array([[cx, cy], [cx, min(RH - 5, cy + 1.25 * w)], [cx - 0.6 * w, min(RH - 5, cy + 1.6 * w)]], np.float32)
            pred.add_new_points_or_box(inference_state=st, frame_idx=0, obj_id=1, points=pts,
                                       labels=np.array([1, 1, 1], np.int32), box=box)
            for fi, ids, logits in pred.propagate_in_video(st):
                m = torch.sigmoid(logits[0, 0].float()).cpu().numpy()
                cv2.imwrite(config.caminho('roto', f'm_{a + fi:05d}.png'), (cv2.resize(m, (RW, RH)) * 255 + 0.5).astype(np.uint8))
                feitos += 1
            pred.reset_state(st)
        dt = time.time() - t0
        print(f'janela {k + 1}/{len(JAN)}: quadros {a}-{b} ({feitos}) em {dt:.0f}s = {feitos / max(dt, 1e-6):.1f} q/s', flush=True)
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    main()
