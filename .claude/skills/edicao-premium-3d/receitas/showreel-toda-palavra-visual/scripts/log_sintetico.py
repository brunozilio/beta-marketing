# Ajusta um LUT 3D "cor -> LOG" a partir dos pares reais (aroll x log) do próprio vídeo e gera quadros LOG SINTÉTICOS
# para preencher o intervalo sem log real (o motor só aceita um logRange contíguo).  uso: python lut_log.py C017A fit|apply q0 q1
import sys, glob, numpy as np, cv2, json, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr
from scipy import ndimage
ID, mode = sys.argv[1], sys.argv[2]
M = sr.media(ID)
N = 33
cube = M + 'log_sint.cube'
if mode == 'fit':
    train = [int(os.path.basename(f)[:4]) for f in sorted(glob.glob(M + 'log/*.jpg'))]
    hold = [q for q in train if q >= 864]
    use = [q for q in train if q < 864][::3] if len(sys.argv) < 4 else train[::3]
    S = np.zeros((N, N, N, 3)); C = np.zeros((N, N, N))
    for q in use:
        a = cv2.imread(M + f'aroll/{q:04d}.jpg', cv2.IMREAD_REDUCED_COLOR_4)[:, :, ::-1].astype(np.float32) / 255
        l = cv2.imread(M + f'log/{q:04d}.jpg', cv2.IMREAD_REDUCED_COLOR_4)[:, :, ::-1].astype(np.float32) / 255
        idx = np.clip(np.rint(a * (N - 1)).astype(int), 0, N - 1).reshape(-1, 3); lv = l.reshape(-1, 3)
        np.add.at(S, (idx[:, 0], idx[:, 1], idx[:, 2]), lv); np.add.at(C, (idx[:, 0], idx[:, 1], idx[:, 2]), 1)
    ok = C > 3
    L = np.where(ok[..., None], S / np.maximum(C, 1)[..., None], 0)
    # bins vazios: vizinho mais próximo com dado
    _, ind = ndimage.distance_transform_edt(~ok, return_indices=True)
    L = L[ind[0], ind[1], ind[2]]
    L = ndimage.gaussian_filter(L, sigma=(0.8, 0.8, 0.8, 0))
    with open(cube, 'w') as f:
        f.write(f'LUT_3D_SIZE {N}\n')
        for b in range(N):
            for g in range(N):
                for r in range(N):
                    f.write('%.5f %.5f %.5f\n' % tuple(L[r, g, b]))
    print('bins com dado', ok.mean().round(3), 'quadros', len(use))
    # erro nos quadros de validação (864+, fora do ajuste)
    for q in hold[::14]:
        out = M + f'_t{q}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', M + f'aroll/{q:04d}.jpg', '-vf', "lut3d=log_sint.cube", '-q:v', '2', out], check=True, cwd=M)
        s = cv2.imread(out).astype(float); r = cv2.imread(M + f'log/{q:04d}.jpg').astype(float); os.remove(out)
        print(q, 'erro medio', np.abs(s - r).mean().round(2), 'media sint/real', s.mean().round(1), r.mean().round(1))
else:
    q0, q1 = int(sys.argv[3]), int(sys.argv[4])
    for q in range(q0, q1):
        o = M + f'log/{q:04d}.jpg'
        if os.path.exists(o): continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', M + f'aroll/{q:04d}.jpg', '-vf', "lut3d=log_sint.cube", '-q:v', '2', o], check=True, cwd=M)
    print('ok', q0, q1)
