# Para cada plano do A-roll, acha a transformação (similaridade) quadro -> placa limpa, usando só o fundo (fora do recorte).
# python alinhar_placa.py ID placa.png   -> <MEDIA>/ID/placa.json  {shots:[{q0,q1,M:[[a,b,tx],[c,d,ty]]}]}  (coords normalizadas 0..1 do quadro e da placa)
import sys, os, json, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sr
ID, PL = sys.argv[1], sys.argv[2]
M = sr.media(ID)
cfg = json.load(open(sr.proj(ID) + 'config.json'))
cuts = [0] + cfg['cuts'] + [cfg['nframes']]
plate = cv2.imread(PL, cv2.IMREAD_GRAYSCALE); ph, pw = plate.shape
sift = cv2.SIFT_create(6000)
kp2, d2 = sift.detectAndCompute(plate, None)
out = []
for a, b in zip(cuts[:-1], cuts[1:]):
    if b - a < 2: out.append({'q0': a, 'q1': b, 'M': None}); continue
    q = (a + b) // 2
    fr = cv2.imread(f'{M}aroll/{q:04d}.jpg', cv2.IMREAD_GRAYSCALE); fh, fw = fr.shape
    s = pw / fw; fr = cv2.resize(fr, (pw, int(fh * s)))
    mt = cv2.imread(f'{M}matte_final/{q:04d}.png', cv2.IMREAD_GRAYSCALE)
    if mt is None:                      # sem recorte ainda: tira um bloco largo em volta do rosto até o pé do quadro
        fq = json.load(open(M + 'rosto.json'))['q'][q]; Hh, Ww = fr.shape
        mt = np.zeros((Hh, Ww), np.uint8); x0 = int((fq[0] - 0.28) * Ww); x1 = int((fq[2] + 0.28) * Ww); y0 = int((fq[9] - 0.12) * Hh)
        mt[max(0, y0):, max(0, x0):min(Ww, x1)] = 255
    mt = cv2.resize(mt, (fr.shape[1], fr.shape[0]))
    mask = (cv2.dilate(mt, np.ones((41, 41), np.uint8)) < 40).astype(np.uint8) * 255
    kp1, d1 = sift.detectAndCompute(fr, mask)
    mm = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [m for m, n in mm if m.distance < 0.72 * n.distance]
    src = np.float32([kp1[m.queryIdx].pt for m in good]); dst = np.float32([kp2[m.trainIdx].pt for m in good])
    A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4)
    # normaliza: (u,v) do quadro em 0..1 -> (u',v') da placa em 0..1
    S1 = np.diag([fr.shape[1], fr.shape[0], 1.0]); S2 = np.diag([1 / pw, 1 / ph, 1.0])
    A3 = np.vstack([A, [0, 0, 1]]); N = S2 @ A3 @ S1
    sc = float(np.hypot(A[0, 0], A[1, 0]))
    out.append({'q0': a, 'q1': b, 'M': N[:2].tolist(), 'inliers': int(inl.sum()), 'scale': round(sc, 4)})
    print(f'plano {a}-{b}: {len(good)} pares, {int(inl.sum())} inliers, escala {sc:.3f}, desloc {A[0,2]:.0f},{A[1,2]:.0f}')
json.dump({'plate': PL, 'shots': out}, open(M + 'placa.json', 'w'), indent=1)
