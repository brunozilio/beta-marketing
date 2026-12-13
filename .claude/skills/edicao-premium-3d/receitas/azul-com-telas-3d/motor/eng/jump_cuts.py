"""QA de JUMP CUT (07/10, nota do cliente no #14 11:11 "jump cut, could be smoother with a slight punch in"):
em cada corte seco com a apresentadora na tela dos dois lados (fora de cena cheia), compara a janela da câmera 1 quadro
antes e 1 depois. Jump cut = zoom muda menos que 'MIN_Z' e o centro anda menos que 'MIN_D' da largura da janela.
uso: python jump_cuts.py [NN ...]"""
import os, io, sys, contextlib, importlib.util
import base as B
import cenas as C

MIN_Z, MIN_D = 1.08, 0.06

def montar(n):
    with contextlib.redirect_stdout(io.StringIO()):
        sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.montar()

def checar(n):
    R = montar(n)
    cam = R.cam
    q = 1 / B.FPS
    em_cena = lambda t: any(not isinstance(c, C.Transicao) and c.t0 - 1e-6 <= t < c.t1 for c in R.cenas)
    achados = []
    for tc in cam.cortes[1:-1]:
        a, b = tc - q, tc + 0.5 * q
        if em_cena(a) or em_cena(b): continue
        (xa, ya, za), (xb, yb, zb) = cam.janela(a), cam.janela(b)
        dz = max(za, zb) / min(za, zb)
        dd = ((xa - xb) ** 2 + (ya - yb) ** 2) ** 0.5 / (B.SW / max(za, zb))
        if dz < MIN_Z and dd < MIN_D: achados.append((round(tc, 2), round(dz, 3), round(dd, 3)))
    return achados

if __name__ == "__main__":
    for n in [int(a) for a in sys.argv[1:]] or range(1, 19):
        r = checar(n)
        print(f"#{n:02d}", "ok" if not r else "JUMP CUT em " + ", ".join(f"{t}s (zoom x{z}, desloc {d})" for t, z, d in r), flush=True)
