# Render do video vertical (rode de dentro da pasta do projeto).
#   python <skill>/motor/render.py quadros 1.5 7.6 22.9      stills de teste em teste/
#   python <skill>/motor/render.py video [--workers N]       render completo em saida/trechos/
#   python <skill>/motor/render.py video --so 1800 2160      re-renderiza so os trechos que comecam nesses quadros
# Modo leve: ate 4 subquadros de motion blur, gradacao na CPU, processos pela RAM (config.workers_seguros).
import sys, os, subprocess, importlib, argparse, time, json
import numpy as np, cv2
import config
import motor as M

cv2.setNumThreads(1)                    # varios processos em paralelo: 1 thread de OpenCV por processo
FF = config.FF
SRC = config.SRC
PASSO = 120                             # quadros por trecho
# reamostragem do quadro parado: Lanczos no completo; bicubica no leve (12x mais rapida, diferenca minima
# depois da nitidez e do grao)
INTERP = cv2.INTER_LANCZOS4 if config.MODO == 'completo' else cv2.INTER_CUBIC

def carregar():
    import roteiro; importlib.reload(roteiro)
    cam = M.Camera(config.caminho('faces.json'), roteiro.PLANO)
    return cam, roteiro.ELEMENTOS

class Seg:
    """mascara da pessoa: SAM 2.1 (roto/m_*.png, metade da resolucao da fonte, modo completo) levada pela
    mesma camera; MediaPipe quando o quadro nao tem mascara (modo leve usa sempre o MediaPipe)"""
    def __init__(self):
        self.s = None

    def _mp(self):
        if self.s is None:
            import mediapipe as mp
            self.s = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
        return self.s

    def __call__(self, rgb01, n=None, cam=None, amos=None):
        p = config.caminho('roto', f'm_{n:05d}.png')
        if n is not None and os.path.exists(p):
            m0 = cv2.imread(p, 0).astype(np.float32) / 255
            esc = M.SW / m0.shape[1]                         # mascara em resolucao reduzida
            acc = np.zeros((M.OH, M.OW), np.float32)
            for ts in amos:
                Mx = M.Camera.matriz(*cam.params(ts)) / esc
                acc += cv2.warpAffine(m0, Mx, (M.OW, M.OH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                                      borderMode=cv2.BORDER_REPLICATE)
            m = np.clip((acc / len(amos) - 0.25) / 0.5, 0, 1)
            return cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
        small = cv2.resize((rgb01 * 255).astype(np.uint8), (540, 960))
        m = self._mp().process(small).segmentation_mask.astype(np.float32)
        m = np.clip((m - 0.35) / 0.35, 0, 1)
        m = cv2.GaussianBlur(cv2.resize(m, (M.OW, M.OH)), (0, 0), 2.5)
        return m[..., None]

def amostras_mb(cam, t):
    """subquadros do obturador de 180 graus conforme a velocidade da camera (motion blur)"""
    h = 0.25 / M.FPS
    if any(abs(t - c) < 0.75 / M.FPS for c in M.CORTES[1:]):
        return [t]
    pa, pb = cam.params(t - h), cam.params(t + h)
    def cantos(p):
        W = M.BASE_W / p[2]
        return np.array([(p[0] - W / 2), (p[1] - M.BASE_H / p[2] / 2), W])
    a, b = cantos(pa), cantos(pb)
    s = M.OW / a[2]
    desl = max(abs(a[0] - b[0]) * s, abs(a[1] - b[1]) * s, abs(a[2] - b[2]) * s)
    k = int(min(config.PERFIL['mb_max'], max(1, np.ceil(desl / 2.5))))
    return [t] if k == 1 else list(np.linspace(t - h, t + h, k))

def quadro(n, src_bgr, cam, elems, rng, seg):
    t = n / M.FPS
    import cenas
    c = cenas.cena_em(t)
    if c is not None:
        img = np.clip(c.quadro(t, rng), 0, 1).astype(np.float32)
        # ENCAIXE B-ROLL: cena com manter_legenda=True (clipe de banco de imagens) recebe a legenda corrida por cima
        if getattr(c, 'manter_legenda', False):
            acc = (np.zeros((M.OH, M.OW, 3), np.float32), np.zeros((M.OH, M.OW), np.float32))
            for el in elems:
                if getattr(el, 'papel', '') == 'legenda' and el.t0 <= t < el.t1:
                    M.desenhar_texto(acc, el, cam, t, [t])
            C, A = acc
            img = img * (1 - A[..., None]) + C
        if n > M.N_QUADROS - 13:                      # fade final para preto (12 quadros) tambem na tela cheia
            img = img * max(0.0, (M.N_QUADROS - 1 - n) / 12)
        return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    amos = amostras_mb(cam, t)
    if len(amos) == 1:
        img = cv2.warpAffine(src_bgr, M.Camera.matriz(*cam.params(t)), (M.OW, M.OH),
                             flags=INTERP | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        img = img.astype(np.float32)
    else:
        img = np.zeros((M.OH, M.OW, 3), np.float32)
        for ts in amos:
            img += cv2.warpAffine(src_bgr, M.Camera.matriz(*cam.params(ts)), (M.OW, M.OH),
                                  flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        img /= len(amos)
    img = M.nitidez_gradacao(img[..., ::-1] / 255.0, rng)        # GPU quando disponivel

    fr = (np.zeros((M.OH, M.OW, 3), np.float32), np.zeros((M.OH, M.OW), np.float32))
    at = (np.zeros((M.OH, M.OW, 3), np.float32), np.zeros((M.OH, M.OW), np.float32))
    ol = (np.zeros((M.OH, M.OW, 3), np.float32), np.zeros((M.OH, M.OW), np.float32))
    tem_atras = False
    for el in elems:
        if not (el.t0 <= t < el.t1): continue
        alvo = at if getattr(el, 'atras', False) else fr
        if isinstance(el, M.Letreiro):
            M.desenhar_texto(alvo, el, cam, t, amos); tem_atras |= alvo is at
            if alvo is at: M.desenhar_texto(ol, el, cam, t, amos, contorno=True)
        elif isinstance(el, M.Digita):
            M.desenhar_digita(alvo, el, cam, t, amos); tem_atras |= alvo is at
        elif isinstance(el, M.Guia):
            M.desenhar_guia(alvo, el, cam, t, amos); tem_atras |= alvo is at
    if tem_atras:
        C, A = at
        comp = img * (1 - A[..., None]) + C
        m = seg(img, n, cam, amos)
        img = comp * (1 - m) + img * m
        Co, Ao = ol                                   # contorno fino das letras so por cima da pessoa
        img = img * (1 - Ao[..., None] * m) + Co * m
    C, A = fr
    img = img * (1 - A[..., None]) + C
    if n > M.N_QUADROS - 13:                          # fade final para preto (12 quadros)
        img = img * max(0.0, (M.N_QUADROS - 1 - n) / 12)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def ler(n0, cnt):
    """le os quadros n0..n0+cnt-1 com indice EXATO (mesma contagem do rastreio de rosto e da camera).
    Salto rapido ate ~2 s antes e descarte preciso por quadro (select). Sem isso o enquadramento
    do plano novo entra um quadro antes do corte (flick)."""
    pre = max(0, n0 - 48)
    cmd = [FF, '-v', 'error', '-ss', f'{pre / M.FPS:.6f}', '-i', SRC, '-copyts',
           '-vf', f"select='gte(n+{pre}\\,{n0})'", '-fps_mode', 'passthrough', '-frames:v', str(cnt),
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    tam = M.SW * M.SH * 3
    for _ in range(cnt):
        b = p.stdout.read(tam)
        if len(b) < tam: break
        yield np.frombuffer(b, np.uint8).reshape(M.SH, M.SW, 3)
    p.stdout.close(); p.wait()

def stills(tempos):
    cam, elems = carregar(); seg = Seg(); rng = np.random.default_rng(1)
    os.makedirs(config.caminho('teste'), exist_ok=True)
    for t in tempos:
        n = int(round(float(t) * M.FPS))
        src = next(ler(n, 1))
        out = quadro(n, src, cam, elems, rng, seg)
        p = config.caminho('teste', f'q_{float(t):07.2f}.jpg')
        cv2.imwrite(p, out[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92]); print(p)

def trecho(args):
    n0, cnt, saida = args
    t_ini = time.time()
    cam, elems = carregar(); seg = Seg(); rng = np.random.default_rng(n0)
    # trecho intermediario quase sem perda (x264 rapido); a montagem final so concatena
    enc = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{M.OW}x{M.OH}',
                            '-r', str(M.FPS_FR), '-i', '-', '-c:v', 'libx264', '-preset', 'faster', '-crf', '12',
                            '-pix_fmt', 'yuv420p', saida], stdin=subprocess.PIPE)
    feitos = 0
    for i, src in enumerate(ler(n0, cnt)):
        enc.stdin.write(quadro(n0 + i, src, cam, elems, rng, seg).tobytes()); feitos += 1
    enc.stdin.close(); enc.wait()
    if feitos != cnt:
        raise RuntimeError(f'trecho {n0}: {feitos} de {cnt} quadros (leitura do video falhou)')
    return saida, time.time() - t_ini

def video(workers=None, so=None):
    from multiprocessing import Pool
    workers = workers or config.workers_seguros()
    d = config.caminho('saida', 'trechos'); os.makedirs(d, exist_ok=True)
    if not so:                                        # render completo: tira trechos velhos de outra duracao
        for f in os.listdir(d):
            if f.startswith('t') and f.endswith('.mp4') and int(f[1:6]) >= M.N_QUADROS:
                os.remove(os.path.join(d, f))
    jobs = [(a, min(PASSO, M.N_QUADROS - a), os.path.join(d, f't{a:05d}.mp4'))
            for a in range(0, M.N_QUADROS, PASSO) if (not so or a in so)]
    onde = config.dispositivo() if config.usa_gpu_na_imagem() else 'cpu'
    print(f'modo {config.MODO}: {len(jobs)} trechos, {workers} processos, gradacao em {onde}, '
          f'motion blur ate {config.PERFIL["mb_max"]} subquadros', flush=True)
    t0 = time.time()
    with Pool(workers) as p:
        for s, dt in p.imap_unordered(trecho, jobs): print(f'ok {os.path.basename(s)} ({dt:.0f} s)', flush=True)
    dt = time.time() - t0
    nq = sum(j[1] for j in jobs)
    print(f'render: {nq} quadros em {dt:.0f} s ({nq / max(dt, 1e-6):.2f} quadros/s, '
          f'{dt / max(nq / M.FPS, 1e-6):.1f} s de maquina por segundo de video)', flush=True)
    try:
        json.dump({'modo': config.MODO, 'processos': workers, 'quadros': nq, 'segundos': round(dt, 1),
                   'mb_max': config.PERFIL['mb_max']}, open(config.caminho('saida', 'tempo_render.json'), 'w'), indent=1)
    except Exception:
        pass

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['quadros', 'video'])
    ap.add_argument('tempos', nargs='*')
    ap.add_argument('--workers', type=int)
    ap.add_argument('--so', type=int, nargs='*', help='quadros iniciais dos trechos a refazer (multiplos de 120)')
    a = ap.parse_args()
    if a.modo == 'quadros': stills(a.tempos)
    else: video(a.workers, set(a.so) if a.so else None)
