"""QA texto × FALA (06/10, antes da entrega): TODO texto na tela (letreiros sobre ela, B-roll, legenda das telas 3D e
as palavras 3D) comparado palavra a palavra com a transcrição do short (B.palavras):
  NAO_FALADA = palavra na tela que não está na fala por perto (erro de digitação, plural, palavra trocada)
  PULADA     = palavra falada no meio do trecho que o letreiro omitiu (às vezes de propósito: conferir)
uso: python textos_fala.py [NN ...]  -> ../proj/_qa/textos_fala.txt"""
import os, sys, io, re, contextlib, difflib, importlib.util
import base as B
import x as G
import dsl

CHAMADAS_3D = []
_orig = dsl.Diretor.azul3d

def _gravar(self, a, b, linhas, sub=None, **kw):
    CHAMADAS_3D.append((a, b, linhas, sub))
    return _orig(self, a, b, linhas, sub=sub, **kw)

dsl.Diretor.azul3d = _gravar
norm = lambda w: re.sub(r"[^\wáéíóúñü']", "", w.lower().replace("’", "'"))

def montar(n):
    with contextlib.redirect_stdout(io.StringIO()):
        sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.montar()

def lockups(R, dur):
    """(t0, t1, origem, [linhas]) — linhas de um mesmo lock-up saem juntas"""
    fontes = [("ela", e) for e in R.elementos if isinstance(e, G.Letreiro)]
    for c in R.cenas:
        for e in getattr(c, "elementos", []) or []:
            if isinstance(e, G.Letreiro): fontes.append((type(c).__name__, e))
    g = {}
    for orig, e in fontes:
        if e.t0 >= dur: continue
        g.setdefault((orig, round(min(e.t1, dur), 2)), []).append(e)
    out = []
    for (orig, t1), els in g.items():
        els = sorted(els, key=lambda e: (round(e.y), e.x_esq))
        out.append((min(e.t0 for e in els), t1, orig, [e.txt for e in els]))
    return sorted(out)

def conferir(n, out):
    CHAMADAS_3D.clear()
    R = montar(n)
    dur = B.n_quadros(n) / B.FPS
    fala = [(norm(w[0]), w[1], w[0]) for w in B.palavras(n)]
    itens = lockups(R, dur)
    for a, b, linhas, sub in CHAMADAS_3D:
        itens.append((a, b, "3D", [x.strip() for x in linhas.split("|")]))
    itens.sort()
    avisos = []
    out.write(f"\n=== #{n:02d} {B.short(n)['name']}\n")
    for t0, t1, orig, linhas in itens:
        tela = [norm(w) for w in " ".join(linhas).split() if norm(w)]
        jan = [k for k, f in enumerate(fala) if t0 - 4.0 <= f[1] <= t1 + 1.5]
        if not jan: avisos.append(f"#{n:02d} {t0:6.2f}s [{orig}] SEM FALA por perto: {' / '.join(linhas)}"); continue
        fw = [fala[k][0] for k in jan]
        sm = difflib.SequenceMatcher(None, tela, fw, autojunk=False)
        blocos = [m for m in sm.get_matching_blocks() if m.size]
        nao = [tela[i] for i in range(len(tela)) if not any(m.a <= i < m.a + m.size for m in blocos)]
        pul = []
        if blocos:
            j0, j1 = blocos[0].b, blocos[-1].b + blocos[-1].size
            pul = [fw[j] for j in range(j0, j1) if not any(m.b <= j < m.b + m.size for m in blocos)]
        marca = ("  NAO_FALADA " + str(nao) if nao else "") + ("  PULADA " + str(pul) if pul else "")
        out.write(f"  {t0:6.2f}s [{orig:5s}] {' / '.join(linhas)}{marca}\n")
        if nao or pul:
            fala_txt = " ".join(fala[k][2] for k in jan if fala[k][1] >= t0 - 1.0)[:160]
            avisos.append(f"#{n:02d} {t0:6.2f}s [{orig}] {' / '.join(linhas)}{marca}\n        fala: {fala_txt}")
    return avisos

if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or list(range(1, 19))
    p = os.path.join(B.MOTION, "proj", "_qa", "textos_fala.txt")
    todos = []
    with open(p, "w", encoding="utf-8") as out:
        for n in ns: todos += conferir(n, out)
        out.write("\n\nAVISOS\n" + "\n".join(todos) + "\n")
    print("\n".join(todos) if todos else "nenhum aviso")
    print(p)
