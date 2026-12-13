"""Folha de prints de um short para QA antes do render final: um quadro por letreiro (com todas as linhas já na tela)
e um por cena de tela cheia. Roda o Blender de verdade (3D e transições ficam no cache para o render).
uso: python prints.py NN [NN ...]  -> proj/<NN>/teste/prints_final.jpg"""
import os, sys, importlib.util
import numpy as np, cv2
import base as B
import cenas as C

# o _EDIT tem outro render.py (etapa 1) que entra antes no sys.path: carrega o do motor pelo caminho
_sp = importlib.util.spec_from_file_location("render_motion", os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.py"))
render = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(render)

def tempos(R):
    dur = B.n_quadros(R.n) / B.FPS
    grupos = {}
    for e in R.elementos:                              # letreiros: linhas que saem juntas = um lock-up
        if hasattr(e, "txt") and hasattr(e, "t1"):
            grupos.setdefault(round(min(e.t1, dur), 2), []).append(e)
    ts = [min(max(e.t0 for e in els) + 0.35, t1 - 0.12) for t1, els in grupos.items()]
    # bloco longo (destaque): também um quadro parado no meio, com a câmera pousada (o último sai no movimento)
    ts += [(min(e.t0 for e in els) + t1) / 2 + 0.3 for t1, els in grupos.items() if len(els) >= 4]
    ts += [(c.t0 + c.t1) / 2 for c in R.cenas if not isinstance(c, C.Transicao)]
    ts = [t for t in ts if 0 <= t < dur - 0.05 and not any(isinstance(c, C.Transicao) and c.ativo(t) for c in R.cenas)]
    return sorted(set(round(t, 2) for t in ts))

def folha(n, cols=6):
    R = render.roteiro(n)
    render.preparar(R, n)
    ts = tempos(R)
    ims = []
    for t in ts:
        i = int(round(t * B.FPS))
        src = next(B.ler(n, i, 1))
        im = np.ascontiguousarray(render.quadro(R, i, src)[..., ::-1])
        im = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{t:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
        cv2.putText(im, f"{t:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        ims.append(im)
    vazio = np.zeros_like(ims[0])
    linhas = [np.hstack(ims[k:k + cols] + [vazio] * (cols - len(ims[k:k + cols]))) for k in range(0, len(ims), cols)]
    out = os.path.join(B.pasta(n), "teste", "prints_final.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cv2.imwrite(out, np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out, len(ts), "quadros:", " ".join(f"{t:.2f}" for t in ts), flush=True)
    return out

if __name__ == "__main__":
    for a in sys.argv[1:]:
        try:
            folha(int(a))
        except Exception as ex:                        # um short com erro não para os outros
            import traceback
            print(f"#{int(a):02d} ERRO: {ex}", flush=True); traceback.print_exc()
