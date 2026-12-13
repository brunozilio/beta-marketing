# Recorte em resolução MÉDIA (1440x2560 basta; SAM 2.1 + RVM "combo") só nos quadros em que a pessoa recortada aparece
# (<MEDIA>/<ID>/pessoa_quadros*.json, gerado por `node run.mjs <ID> mapa`). Grava por cima de matte_final/NNNN.png.
# uso: python roto_hd.py ID [proj_cfg_id ...]   (cfg_ids: projetos cujo pessoa_quadros entra na união; padrão = ID)
import sys, os, json, glob, subprocess, shutil
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr
ID = sys.argv[1]; M = sr.media(ID)
cfg = json.load(open(sr.proj(ID) + 'config.json'))
N, cuts, VIDEO = cfg['nframes'], cfg['cuts'], cfg['video']
qs = set()
for f in glob.glob(M + 'pessoa_quadros*.json'): qs |= set(json.load(open(f)))
PAD = 4
need = sorted({min(N - 1, max(0, q + d)) for q in qs for d in range(-PAD, PAD + 1)})
# trechos contínuos, quebrados nos cortes de câmera (o SAM rastreia dentro de um plano)
bounds = [0] + sorted(cuts) + [N]
segs = []
for q in need:
    if segs and q == segs[-1][1] and not any(segs[-1][0] < c <= q for c in cuts): segs[-1][1] = q + 1
    else: segs.append([q, q + 1])
segs = [s for s in segs if s[1] - s[0] >= 1]
print(ID, len(need), 'quadros em', len(segs), 'trechos', flush=True)
PY = sr.PY_GPU
ROTO = sr.SCRIPTS + '/roto_person.py'
W_, H_ = os.environ.get('ROTO_RES', '1440x2560').split('x')   # média basta (igual no 1080 final); 2160x3840 só se pedirem
os.makedirs(M + 'matte_hd', exist_ok=True); os.makedirs(M + 'matte_final_antes', exist_ok=True)
for k, (a, b) in enumerate(segs):
    out = M + f'matte_hd/h{a:04d}_{b:04d}'
    if not os.path.exists(out + f'/{b - a - 1:05d}.png'):
        if b - a < 3:   # SAM precisa de alguns quadros: estende dentro do mesmo plano
            pa = max(a - 2, max([c for c in bounds if c <= a])); pb = min(b + 2, min([c for c in bounds if c > a]))
        else: pa, pb = a, b
        subprocess.run([PY, ROTO, VIDEO, f'{pa / 24:.5f}', f'{(pb - pa) / 24:.5f}', out + '_tmp', '--fps', '24', '--w', W_, '--h', H_,
                        '--engine', 'combo', '--edge', '1.5', '--feather', '0', '--hair', '0', '--fill', '1'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        os.makedirs(out, exist_ok=True)
        for j in range(a, b):
            src = out + f'_tmp/{j - pa:05d}.png'
            if os.path.exists(src): shutil.move(src, out + f'/{j - a:05d}.png')
        shutil.rmtree(out + '_tmp', ignore_errors=True)
    for j in range(a, b):
        f = out + f'/{j - a:05d}.png'
        if not os.path.exists(f): continue
        al = cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., 3]
        m = (al > 127).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        if n > 1:   # só a pessoa (maior mancha + manchas grandes), sem ilhas soltas do fundo
            big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = np.zeros(n, bool); keep[big] = True
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] > 0.03 * m.size: keep[i] = True
            bad = cv2.dilate((~keep[lab] & (lab > 0)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; al = al.copy(); al[bad] = 0
        al = (np.clip((al.astype(np.float32) - 30) / 205.0, 0, 1) * 255).astype(np.uint8)   # tira o véu fraco da borda (resíduo de fundo)
        dst = M + f'matte_final/{j:04d}.png'
        bk = M + f'matte_final_antes/{j:04d}.png'
        if not os.path.exists(bk) and os.path.exists(dst): shutil.copy2(dst, bk)
        cv2.imwrite(dst, al)
    print(f'{ID} trecho {k + 1}/{len(segs)} {a}-{b} ok', flush=True)
print('FIM', ID)
