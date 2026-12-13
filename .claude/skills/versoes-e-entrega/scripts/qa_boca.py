"""QA 'texto nunca na boca': para cada letreiro (frente) mede, a cada 2 quadros, a caixa da tinta na tela contra a
zona boca+queixo do rosto (camera virtual incluida). Rode de dentro do projeto: python qa_boca.py"""
import os, sys
S = os.path.join(os.environ.get('EDIT_SKILL', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'edit-falando', 'receitas', 'do-bruto-ao-mp4', 'receitas', 'edit-falando')), 'motor'); sys.path.insert(0, S); sys.path.insert(0, os.getcwd())
os.environ.setdefault("EDIT_GRADE", "0")
import roteiro, letreiros as L, motor as M
cam = L._CAM
def tela(t):
    cx, cy, z = cam.params(t); W = L.BASE_W / z; H = M.SH / z; s = M.OW / W
    return cx - W / 2, cy - H / 2, s
ruins = {}
for el in roteiro.ELEMENTOS:
    if not hasattr(el, 'txt') or getattr(el, 'atras', False): continue
    w, _ = M.medir(el.txt, el.estilo, el.tam)
    x0, x1 = el.x_esq, el.x_esq + w; y0, y1 = el.y - 0.80 * el.tam, el.y + 0.22 * el.tam
    rx, ry, rs = tela(el.t_ref)
    t = el.t0
    while t < el.t1:
        if getattr(el, 'ancora', 'mundo') == 'mundo':
            ox, oy, s = tela(t); f = s / rs
            X0 = ((x0 / rs + rx) - ox) * s; X1 = ((x1 / rs + rx) - ox) * s; Y0 = ((y0 / rs + ry) - oy) * s; Y1 = ((y1 / rs + ry) - oy) * s
        else:
            X0, X1, Y0, Y1 = x0, x1, y0, y1
        fx, fy, fw, fh = L.rosto(t)
        bx0, bx1, by0, by1 = fx - 0.48 * fw, fx + 0.48 * fw, fy + 0.05 * fh, fy + 0.75 * fh   # boca + queixo + margem
        if X0 < bx1 and X1 > bx0 and Y0 < by1 and Y1 > by0:
            k = (el.txt, round(el.t0, 2))
            ruins.setdefault(k, [t, t, by1, Y0]); ruins[k][1] = t; ruins[k][2] = max(ruins[k][2], by1)
        t += 2 / 23.976
for (txt, t0), (a, b, queixo, topo) in ruins.items():
    print(f"NA BOCA  {t0:6.2f}s  '{txt}'  ({a:.2f}-{b:.2f}s)  topo do texto y={topo:.0f}  queixo+margem ate y={queixo:.0f}")
print("RESULTADO:", "OK" if not ruins else f"{len(ruins)} letreiros na boca")
