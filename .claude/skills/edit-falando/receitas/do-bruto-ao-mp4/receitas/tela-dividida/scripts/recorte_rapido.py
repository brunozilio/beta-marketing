#!/usr/bin/env python3
"""Recorte leve da cabeça (modo rápido): MediaPipe no processador, sem placa de vídeo e sem SAM.

É o que deixa a cabeça atravessar a emenda no modo rápido, com o mesmo desenho do premium (a página desenha a
cabeça por cima do painel de cima, some com fade até 50 px abaixo da emenda; sem contorno).

Por quadro:
  1. máscara grossa da pessoa num recorte de cabeça e ombros, reduzido a 512 px: a do kit (comum/efeitos/
     recorte_pessoa.py: selfie + Pose do MediaPipe, estabilizada pelo fluxo óptico, sem rastro) quando o kit
     tem; senão a própria (selfie do MediaPipe + o mesmo tipo de estabilização);
  2. borda em resolução cheia só no retângulo da cabeça: filtro guiado numa faixa estreita em volta da máscara
     grossa (longe dela vale a máscara: sem halo espalhado), níveis, 1 px para dentro e borda macia;
  3. só cabeça e pescoço: elipse de orelha a orelha tirada do rosto + coluna do pescoço (tira ombro, encosto,
     estante e fundo ao lado do rosto); no cabelo a borda entra mais 1,5 px; suavização curta do alfa, sem cor
     somada (a cor é a da gravação: a cor trazida de dentro deixava um contorno marrom no cabelo);
  5. confere o quadro: sem rosto (mais de 3 quadros seguidos) ou máscara fora do normal = falha. Nos trechos de
     falha a cabeça some com rampa de 6 quadros (emenda reta só ali, sem piscar): recorte_op no projeto.
Saída: cut/NNNN.webp (RGBA, só o retângulo da cabeça; a posição fica em recorte_caixa no projeto).
"""
import glob
import os
import sys
import time

os.environ.setdefault('GLOG_minloglevel', '2')
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
import numpy as np
import cv2
import comum

SEAM = 960
LADO_TRAB = 512            # lado maior da imagem de trabalho da máscara grossa
FALHA_MIN = 4              # quadros seguidos sem rosto para contar como falha (lacuna menor é ponte)
RAMPA = 6                  # quadros da rampa de entrada e saída do recorte nos trechos de falha

# ── máscara grossa ─────────────────────────────────────────────────────
def carregar_efeitos():
    """A máscara de pessoa do kit (comum/efeitos/recorte_pessoa.py), se o kit tiver. Devolve o módulo ou None."""
    bases = [os.environ.get('ZIMKIT_HOME', ''), os.path.abspath(os.path.join(comum.SKILL, '..', '..', 'comum'))]
    for b in bases:
        if b and os.path.isfile(os.path.join(b, 'efeitos', 'recorte_pessoa.py')):
            if b not in sys.path:
                sys.path.append(b)
            try:
                from efeitos import recorte_pessoa as rp
                if all(hasattr(rp, n) for n in ('GrossoLeve', 'fundir', 'limpar', 'Estabilizador')):
                    return rp
            except Exception as e:                                          # o kit mudou: segue com a máscara própria
                comum.avisar(f'máscara do kit indisponível ({type(e).__name__}: {e}); usando a da tela dividida')
            return None
    return None

class Estabilizar:
    """Máscara do quadro anterior levada pelo fluxo óptico até o atual e misturada só onde a imagem confirma
    (sem rastro quando a pessoa se mexe). Igual ao do kit, para quando o kit não tem os efeitos."""

    def __init__(self, peso=0.55):
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        self.peso, self.cinza, self.p = peso, None, None

    def __call__(self, rgb, p):
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        if self.cinza is None or self.cinza.shape != g.shape:
            self.cinza, self.p = g, p
            return p
        f = self.dis.calc(g, self.cinza, None)
        h, w = g.shape
        gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        mx, my = gx + f[..., 0], gy + f[..., 1]
        p_ant = cv2.remap(self.p, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        g_ant = cv2.remap(self.cinza, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        erro = cv2.GaussianBlur(np.abs(g.astype(np.float32) - g_ant.astype(np.float32)) / 255.0, (0, 0), 1.0)
        w_ant = self.peso * np.exp(-erro / 0.03) * np.exp(-np.sqrt(f[..., 0] ** 2 + f[..., 1] ** 2) / 6.0)
        out = w_ant * p_ant + (1 - w_ant) * p
        self.cinza, self.p = g, out
        return out

class MascaraPropria:
    """Selfie do MediaPipe (um quadrado, ou dois com emenda macia quando o recorte é alto) + estabilização."""

    def __init__(self):
        import mediapipe as mp
        self.sel = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
        self.estab = Estabilizar()

    def _seg(self, sq):
        r = self.sel.process(np.ascontiguousarray(cv2.resize(sq, (256, 256), interpolation=cv2.INTER_AREA)))
        return cv2.resize(r.segmentation_mask.astype(np.float32), (sq.shape[1], sq.shape[0]))

    def __call__(self, tr):
        h, w = tr.shape[:2]
        if h > w * 1.15:
            a, b = self._seg(tr[:w]), self._seg(tr[h - w:])
            wa = np.clip((w - np.arange(h, dtype=np.float32)) / max(1, 2 * w - h), 0, 1)[:, None]
            m = np.zeros((h, w), np.float32)
            m[:w] += a * wa[:w]
            m[h - w:] += b * (1 - wa[h - w:])
        elif w > h * 1.15:
            x0 = (w - h) // 2
            m = np.zeros((h, w), np.float32)
            m[:, x0:x0 + h] = self._seg(tr[:, x0:x0 + h])
        else:
            m = self._seg(tr)
        return self.estab(tr, m)

# ── geometria: que parte da gravação pode aparecer acima da emenda ─────
def regioes(pj):
    """Retângulo de saída (só o que pode subir acima da emenda + 60 px, em qualquer enquadramento e plano, com a
    deriva de 2 %: o resto da pessoa vem do vídeo) e retângulo de contexto (cabeça e ombros, para a segmentação
    entender a pessoa)."""
    VW, VH = pj['largura'], pj['altura']
    ro = pj['rosto']
    d, L = float(ro['olho_boca']), float(ro['largura_rosto'])
    serie = pj.get('rosto_serie') or [[0, ro['olhos_y'], ro['boca_y'], ro['x'], L]]
    S = np.array(serie, dtype=float)
    dd = d * S[:, 4] / max(L, 1)
    topo = float((S[:, 1] - 1.85 * dd).min())                               # alto do cabelo (o mesmo 1,85 do td novo)
    queixo = float((S[:, 2] + 0.65 * dd).max())
    y_emenda = 0.0
    for e in (pj.get('enquadramentos') or {}).values():
        for x in (e, e.get('recuo') or e):                                    # recuo: plano em que a pessoa chega perto
            for lam in np.linspace(0, 1, 11):                                 # o núcleo usa qualquer ponto entre os dois
                s0, t0 = e['escala'] + (x['escala'] - e['escala']) * lam, e['top'] + (x['top'] - e['top']) * lam
                for f in (1.0, 1.02):
                    s = s0 * f
                    top = t0 + ro['olhos_y'] * s0 - ro['olhos_y'] * s
                    y_emenda = max(y_emenda, (SEAM + 60 - top) / s)
    Y0 = int(max(0, topo - 0.5 * d))
    Y1 = int(min(VH, max(y_emenda + 16, topo + 0.5 * d)))
    X0 = int(max(0, S[:, 3].min() - 1.25 * L))
    X1 = int(min(VW, S[:, 3].max() + 1.25 * L))
    CX0, CX1 = int(max(0, X0 - 0.3 * L)), int(min(VW, X1 + 0.3 * L))
    CY0, CY1 = Y0, int(min(VH, max(Y1, queixo + 1.0 * L)))
    return (X0, Y0, X1, Y1), (CX0, CY0, CX1, CY1)

def guiado(g, p, r, eps):
    if hasattr(cv2, 'ximgproc'):
        return cv2.ximgproc.guidedFilter(g, p, r, eps)
    k = (2 * r + 1, 2 * r + 1)                                              # o mesmo filtro com caixas (sem o opencv-contrib)
    mg, mp_ = cv2.boxFilter(g, -1, k), cv2.boxFilter(p, -1, k)
    a = (cv2.boxFilter(g * p, -1, k) - mg * mp_) / (cv2.boxFilter(g * g, -1, k) - mg * mg + eps)
    b = mp_ - a * mg
    return cv2.boxFilter(a, -1, k) * g + cv2.boxFilter(b, -1, k)

def rosto_no(det_list, tr):
    """(cx, olhos_y, boca_y, largura) na imagem de trabalho, ou None."""
    for det in det_list:
        r = det.process(np.ascontiguousarray(tr))
        if r.detections:
            d = max(r.detections, key=lambda x: x.location_data.relative_bounding_box.width * x.location_data.relative_bounding_box.height)
            k, bb = d.location_data.relative_keypoints, d.location_data.relative_bounding_box
            h, w = tr.shape[:2]
            return np.array([k[2].x * w, (k[0].y + k[1].y) / 2 * h, k[3].y * h, bb.width * w], np.float32)
    return None

# ── refino na resolução cheia ──────────────────────────────────────────
def refinar(I, p, rosto, u):
    """I: RGB 0..1 do retângulo de saída; p: máscara grossa no mesmo tamanho (já ampliada); rosto: (cx, olhos, boca,
    larg) no retângulo. Devolve alfa e cor (a cor é a da própria gravação).

    Onde a cor separa pessoa e fundo, o filtro guiado leva a borda até a borda de verdade; onde não separa (cabelo
    escuro em fundo escuro), a borda segue a máscara grossa, um pouco para dentro, com 3 a 4 px de transição: melhor
    que inventar fio. Longe da borda grossa vale a máscara (sem halo espalhado)."""
    h, w = p.shape
    g = cv2.cvtColor(I, cv2.COLOR_RGB2GRAY)
    a = guiado(g, p, max(2, int(round(4 * u))), 1e-3)
    b = (p > 0.5).astype(np.uint8)
    rr = max(2, int(round(5 * u)))
    ker = cv2.getStructuringElement(cv2.MORPH_RECT, (2 * rr + 1, 2 * rr + 1))   # retângulo: separável, rápido
    a = np.where(cv2.erode(b, ker) > 0, 1.0, np.where(cv2.dilate(b, ker) == 0, 0.0, a)).astype(np.float32)
    a = np.clip((a - 0.42) / 0.16, 0, 1)                                      # níveis apertados: borda firme
    a = a * a * (3 - 2 * a)
    e = max(1, int(round(1.5 * u)))
    a = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1)))   # para dentro: some a franja do fundo
    if rosto is not None:
        cx, ey, my, L = rosto
        dd = max(my - ey, 0.35 * L)
        ys = np.arange(h, dtype=np.float32)[:, None]
        xs = np.arange(w, dtype=np.float32)[None, :]
        # só cabeça e pescoço (C4): elipse de orelha a orelha (com o volume do cabelo) do alto do cabelo até o queixo,
        # mais uma coluna do pescoço abaixo dele. Ombro, encosto e fundo ao lado do rosto nunca sobem acima da emenda
        # (abaixo dela o vídeo mostra os mesmos pixels, então cortar ali não aparece).
        rx, ry, cy = 0.64 * L, 1.75 * dd, ey - 0.10 * dd                     # alto do cabelo: olhos - 1,85 olho-boca; queixo: olhos + 1,65
        r = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)
        ell = np.clip((1.0 - r) * 10 + 0.5, 0, 1)
        pesc = np.clip((0.40 * L - np.abs(xs - cx)) / (0.06 * L), 0, 1) * np.clip((ys - (my + 0.5 * dd)) / (0.3 * dd), 0, 1)
        a = a * np.maximum(ell, pesc)
        # cabelo (acima dos olhos): a borda entra mais 1,5 px, para não levar a franja do fundo nem virar linha
        e2 = max(1, int(round(1.5 * u)))
        a_in = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e2 + 1, 2 * e2 + 1)))
        wcab = np.clip((ey - 0.2 * dd - ys) / (0.3 * dd), 0, 1)
        a = a * (1 - wcab) + a_in * wcab
    a = cv2.GaussianBlur(a, (0, 0), 0.6 * u)                                  # suavização curta do alfa, sem cor somada
    # cor: a da própria gravação (sem trazer cor de dentro: na C3 isso deixava um contorno marrom no cabelo)
    return np.clip(a, 0, 1), I

def gravar_webp(caminho, cor, a):
    """RGBA em WebP. Com o Pillow, método 0 (5x mais rápido que o do OpenCV, alfa sem perda); senão, o OpenCV."""
    rgba = np.dstack([(cor * 255 + 0.5).astype(np.uint8), (a * 255 + 0.5).astype(np.uint8)])
    try:
        from PIL import Image
        Image.fromarray(rgba, 'RGBA').save(caminho, 'WEBP', quality=90, method=0)
    except Exception:
        cv2.imwrite(caminho, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 92])

def opacidades(ok):
    """Falhas de 1 a 3 quadros viram ponte; as outras apagam a cabeça com rampa (sem piscar)."""
    n = len(ok)
    bad = ~np.asarray(ok, bool)
    i = 0
    while i < n:                                                              # ponte nas lacunas curtas
        if bad[i]:
            j = i
            while j < n and bad[j]:
                j += 1
            if j - i < FALHA_MIN and i > 0 and j < n:
                bad[i:j] = False
            i = j
        else:
            i += 1
    if not bad.any():
        return None
    dist = np.full(n, float(n))                                               # quadros até a falha mais perto
    for k in range(n):
        dist[k] = 0.0 if bad[k] else (dist[k - 1] + 1 if k else float(n))
    for k in range(n - 2, -1, -1):
        dist[k] = min(dist[k], dist[k + 1] + 1)
    return [round(float(v), 2) for v in np.clip(dist / RAMPA, 0, 1)]

def rodar(P, pj, log=lambda *x: print(*x, flush=True)):
    import mediapipe as mp
    VW, VH, n = pj['largura'], pj['altura'], pj['quadros']
    (X0, Y0, X1, Y1), (CX0, CY0, CX1, CY1) = regioes(pj)
    cw, ch = CX1 - CX0, CY1 - CY0
    ro = pj['rosto']
    d_med, L_med = float(ro['olho_boca']), float(ro['largura_rosto'])
    u = max(0.6, L_med / 350.0)                                               # 1 "px de referência" (rosto de ~350 px)
    rp = carregar_efeitos()
    if rp:
        gl = rp.GrossoLeve(cw, ch, lado_trabalho=LADO_TRAB)
        est = rp.Estabilizador()
        ws, hs = gl.ws, gl.hs
        fonte = 'máscara do kit (selfie + Pose do MediaPipe)'
    else:
        mp_propria = MascaraPropria()
        esc = LADO_TRAB / max(cw, ch)
        ws, hs = int(round(cw * esc / 2) * 2), int(round(ch * esc / 2) * 2)
        fonte = 'máscara própria (selfie do MediaPipe)'
    dets = [mp.solutions.face_detection.FaceDetection(model_selection=m, min_detection_confidence=0.5) for m in (0, 1)]
    sx, sy = cw / ws, ch / hs
    out = os.path.join(P, 'cut')
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, '*.webp')):
        os.remove(f)
    log(f'recorte leve: {n} quadros, cabeça em x {X0} a {X1}, y {Y0} a {Y1} da gravação; {fonte}')
    t0 = time.time()
    c0 = time.process_time()
    rostos, ultimo = [], None
    oy, ox = Y0 - CY0, X0 - CX0

    def borda(i, rgb, p, rr):
        """refino, conferência e gravação de um quadro (numa linha paralela: o OpenCV e o Pillow soltam o Python)."""
        pf = np.clip(cv2.resize(cv2.GaussianBlur(p, (0, 0), 1.0), (cw, ch), interpolation=cv2.INTER_CUBIC), 0, 1)[oy:oy + (Y1 - Y0), ox:ox + (X1 - X0)]   # sem degraus
        I = rgb[oy:oy + (Y1 - Y0), ox:ox + (X1 - X0)].astype(np.float32) / 255.0
        a, cor = refinar(I, pf, rr, u)
        area, centro = np.nan, False
        if rr is not None:                                                    # conferência: área da cabeça no retângulo e testa coberta
            cx, ey, my, L = rr
            dd = max(my - ey, 0.35 * L)
            area = float(a[:int(np.clip(ey, 1, a.shape[0]))].sum()) / max(1.0, L * dd)
            ty = int(np.clip(min(ey - 0.8 * dd, a.shape[0] - 1), 0, a.shape[0] - 1))
            centro = float(a[ty, int(np.clip(cx, 0, a.shape[1] - 1))]) > 0.5
        gravar_webp(os.path.join(out, f'{i:04d}.webp'), cor, a)
        return area, centro

    from concurrent.futures import ThreadPoolExecutor
    futuros = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(1, n + 1):
            img = cv2.imread(os.path.join(P, f'frames/av/{i:04d}.jpg'))
            rgb = cv2.cvtColor(img[CY0:CY1, CX0:CX1], cv2.COLOR_BGR2RGB)
            tr = cv2.resize(rgb, (ws, hs), interpolation=cv2.INTER_AREA)
            if rp:
                p_sel, p_pose, pts = gl(tr)
                p = rp.fundir(p_sel, p_pose, pts, cw, ch)
                p = est(tr, p)
                p = rp.limpar(p, pts, cw, ch)
            else:
                p = mp_propria(tr)
            r = rosto_no(dets, tr)
            if r is not None:                                                 # na gravação, depois no retângulo de saída
                r = np.array([r[0] * sx + CX0 - X0, r[1] * sy + CY0 - Y0, r[2] * sy + CY0 - Y0, r[3] * sx], np.float32)
                ultimo = r
            rostos.append(r)
            futuros.append(pool.submit(borda, i, rgb, p, r if r is not None else ultimo))
            while len([f for f in futuros if not f.done()]) > 4:              # não acumula quadros na memória
                time.sleep(0.005)
            if i % 60 == 0:
                el = time.time() - t0
                log(f'  {i}/{n} quadros, {el / i:.2f} s por quadro, faltam ~{(n - i) * el / i:.0f} s')
    res = [f.result() for f in futuros]
    areas = [x[0] for x in res]
    centro_ok = [x[1] for x in res]
    cpu = time.process_time() - c0
    dt = time.time() - t0
    A = np.array(areas, dtype=float)
    med = float(np.nanmedian(A)) if np.isfinite(A).any() else 1.0
    ok = [rostos[k] is not None and centro_ok[k] and 0.45 * med <= A[k] <= 1.6 * med for k in range(n)]
    op = opacidades(ok)
    sem = int(n - sum(ok))
    log(f'{n} recortes em {dt:.0f} s ({dt / n:.2f} s por quadro, {dt / (n / pj["fps"]):.1f} s por segundo de vídeo; '
        f'processador {cpu / (n / pj["fps"]):.1f} s por segundo de vídeo)'
        + (f'; {sem} quadros sem rosto ou com máscara fora do normal: nesses trechos a emenda fica reta' if op else ''))
    return round(dt, 1), [X0, Y0, X1, Y1], op, fonte
