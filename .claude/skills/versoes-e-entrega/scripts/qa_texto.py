# QA de letreiros: em TODOS os quadros, cada texto visivel tem que estar inteiro dentro da tela (margem 24 px)
# e fora do rosto (testa ao queixo, orelhas). Pega texto cortado no zoom do inicio e bloco encostado na borda.
import sys, os
sys.path.insert(0, os.path.join(os.environ.get('EDIT_SKILL', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'edit-falando', 'receitas', 'do-bruto-ao-mp4', 'receitas', 'edit-falando')), 'motor'))
import numpy as np
import motor as M, letreiros as L
import roteiro as R
import cenas as C

cam = L._CAM
janelas = [(c.t0, c.t1) for c in R.CENAS]
MARG = 24
# casal: confere tambem o rosto da outra pessoa (deteccoes de faces_todos.json levadas pela camera)
_TODOS = {}
if os.path.exists('faces_todos.json'):
    import json
    for a_ in json.load(open('faces_todos.json'))['amostras']: _TODOS[a_['i']] = a_['f']

def outros(t, x0, x1, y0, y1):
    if not _TODOS: return False
    n = int(round(t * M.FPS)); n -= n % 2
    cx, cy, z = cam.params(t); W = M.BASE_W / z; H = M.SH / z; s = M.OW / W
    alvo = L.rosto(t)
    for f in _TODOS.get(n, []):
        fx, fy = (f['cx'] - (cx - W / 2)) * s, (f['cy'] - (cy - H / 2)) * s
        fw, fh = f['w'] * s, f['h'] * s
        if abs(fx - alvo[0]) < 0.3 * alvo[2]: continue          # e o proprio alvo
        rx0, rx1, ry0, ry1 = fx - 0.56 * fw, fx + 0.56 * fw, fy - 0.62 * fh, fy + 0.55 * fh
        if x1 > rx0 and x0 < rx1 and y1 > ry0 and y0 < ry1:
            ov = (min(x1, rx1) - max(x0, rx0)) * (min(y1, ry1) - max(y0, ry0))
            if ov > 0.04 * (x1 - x0) * (y1 - y0): return True
    return False
prob = {}
for n in range(M.N_QUADROS):
    t = n / M.FPS
    if any(a <= t < b for a, b in janelas): continue
    fx, fy, fw, fh = L.rosto(t)
    import azul as AZ
    em_pan = any(a[0] <= t < b[0] and a[3] == 'io' for a, b in zip(R.PLANO, R.PLANO[1:]))
    escuro = any(a0 <= t < a1 and e >= 0.3 for a0, a1, e, _ in AZ.FUNDOS)   # tela de impacto: fundo escuro/desfocado
    rx0, rx1 = fx - 0.56 * fw, fx + 0.56 * fw
    ry0, ry1 = fy - 0.62 * fh, fy + 0.55 * fh
    for el in R.ELEMENTOS:
        if not isinstance(el, M.Letreiro) or not (el.t0 <= t < el.t1 - 3 / 30): continue
        if t - el.t0 < 4 / 30: continue                      # entrando (sobe/foco)
        a, b, c = M.transf_mundo(cam, el, t)
        w, l = M.medir(el.txt, el.estilo, el.tam)
        _, _, _, top, bot = M.layout(el.txt, el.estilo, el.tam)
        x0 = el.x_esq * a + b; x1 = x0 + w * a
        y0 = (el.y + top) * a + c; y1 = (el.y + bot) * a + c
        tipo = None
        if (x0 < MARG or x1 > M.OW - MARG or y0 < 120 or y1 > M.OH - 200) and not (em_pan and el.ancora == 'mundo'): tipo = 'FORA DA TELA'
        elif outros(t, x0, x1, y0, y1):
            tipo = 'NO ROSTO (outra pessoa)'
        elif not escuro and x1 > rx0 and x0 < rx1 and y1 > ry0 and y0 < ry1:
            ov = (min(x1, rx1) - max(x0, rx0)) * (min(y1, ry1) - max(y0, ry0))
            if ov > 0.04 * (x1 - x0) * (y1 - y0): tipo = 'NO ROSTO'
        if tipo:
            k = (tipo, el.txt, round(el.t0, 2))
            prob.setdefault(k, []).append((t, int(x0), int(x1), int(y0), int(y1)))
if not prob:
    print('QA TEXTO: OK (nenhum texto fora da tela ou no rosto)')
for (tipo, txt, t0), v in sorted(prob.items(), key=lambda kv: kv[1][0][0]):
    t, x0, x1, y0, y1 = v[0]
    print(f'{tipo:13s} {txt!r:32s} entra {t0:6.2f}  de {v[0][0]:6.2f} a {v[-1][0]:6.2f} ({len(v)} q)  ex.: x {x0}..{x1} y {y0}..{y1}')
