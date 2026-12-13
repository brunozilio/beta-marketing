"""QA dos TEXTOS (06/10, antes da entrega): lista cada lock-up exatamente como o motor desenha (linhas, estilo, tamanho,
cor, caixa na tela) e aponta as regras aprovadas pelo usuário:
  caixa: só começo de frase + Living Benefits / Beneficios en Vida + siglas (alerta = frase inteira em CAPS)
  palavra solta: linha sozinha com palavra curta (<= 4 letras)
  Living Benefits / Beneficios en Vida nunca partido em duas linhas
  lista: item terminado em vírgula = uma linha por item
  borda: caixa dentro da área segura (x 70-1010, y 250-1500); termo-chave = maior linha do lock-up
uso: python textos_qa.py [NN ...]  -> ../proj/_qa/textos_v10.txt (+ resumo no terminal)"""
import os, sys, io, re, contextlib, importlib.util
import base as B
import x as G

SAFE = (70, 250, 1010, 1500)
# palavras com maiúscula permitida no meio da frase = termo do produto (+ pronome I)
PERMITIDAS = {"Living", "Benefits", "Beneficios", "Vida", "I", "I'm", "I've", "I'll", "I'd"}

def montar(n):
    with contextlib.redirect_stdout(io.StringIO()):
        sp = importlib.util.spec_from_file_location(f"r{n:02d}", os.path.join(B.MOTION, "roteiros", f"r{n:02d}.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.montar()

def letras(w): return re.sub(r"[^A-Za-zÀ-ÿ]", "", w)

def checar(n, out):
    R = montar(n)
    dur = B.n_quadros(n) / B.FPS
    els = [e for e in R.elementos if isinstance(e, G.Letreiro) and e.t0 < dur]
    grupos = {}
    for e in els: grupos.setdefault(round(min(e.t1, dur), 2), []).append(e)
    avisos = []
    out.write(f"\n=== #{n:02d} {B.short(n)['name']}  ({len(grupos)} lock-ups, {len(els)} linhas)\n")
    for t1, g in sorted(grupos.items(), key=lambda kv: min(e.t0 for e in kv[1])):
        g = sorted(g, key=lambda e: (round(e.y), e.x_esq))
        t0 = min(e.t0 for e in g)
        cor = lambda e: "branco" if tuple(e.cor) == tuple(G.BRANCO) else ("azul" if tuple(e.cor) == tuple(G.ACENTO) else str(e.cor))
        out.write(f"  {t0:6.2f}-{t1:6.2f}s\n")
        for e in g:
            x0, y0, x1, y1 = e.ext
            out.write(f"      [{e.estilo:6s} {e.tam:5.1f} {cor(e):6s} {e.anim:4s}] {e.txt!r:42s} caixa ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})\n")
        txt = [e.txt for e in g]
        junto = " ".join(txt)
        palavras = junto.split()
        # 1) caixa: maiúscula no meio da frase (fora da lista e fora de começo de frase)
        alerta = sum(1 for p in palavras if letras(p) and letras(p).isupper() and len(letras(p)) > 1) >= max(2, len(palavras) - 1)
        if not alerta:
            for i, p in enumerate(palavras):
                l = letras(p)
                if not l or not l[0].isupper() or i == 0: continue
                if re.search(r"[.?!:]$", palavras[i - 1]): continue
                if p.strip(".,!?¿¡:;\"'") in PERMITIDAS or (l.isupper() and len(l) >= 2): continue
                avisos.append(f"#{n:02d} {t0:.2f}s maiúscula no meio da frase: '{p}' em {junto!r}")
        # 2) palavra solta (linha de 1 palavra curta)
        for e in g:
            ws = e.txt.split()
            if len(ws) == 1 and len(letras(ws[0])) <= 4 and len(g) > 1:
                avisos.append(f"#{n:02d} {t0:.2f}s palavra solta na linha: {e.txt!r} em {junto!r}")
        # 3) Living Benefits / Beneficios en Vida partido
        for a, b in zip(txt, txt[1:]):
            if (re.search(r"\bLiving$", a.strip(",.")) and re.match(r"Benefits", b)) or \
               (re.search(r"\bBeneficios$", a.strip(",.")) and re.match(r"en\b", b)) or \
               (re.search(r"\bBeneficios en$", a) and re.match(r"Vida", b)):
                avisos.append(f"#{n:02d} {t0:.2f}s produto PARTIDO: {a!r} / {b!r}")
        # 4) lista: vírgula no meio da linha com itens curtos (deveria ser um por linha)
        for e in g:
            partes = [p for p in e.txt.split(",") if p.strip()]
            if e.txt.count(",") >= 1 and len(partes) >= 2 and all(len(p.split()) <= 3 for p in partes) and e.txt.rstrip()[-1:] == ",":
                avisos.append(f"#{n:02d} {t0:.2f}s lista com 2 itens na mesma linha: {e.txt!r}")
        # 5) área segura (caixa no t_ref; texto preso ao mundo pode andar com a câmera, a folha confere)
        for e in g:
            x0, y0, x1, y1 = e.ext
            if x0 < SAFE[0] - 2 or x1 > SAFE[2] + 2 or y0 < SAFE[1] - 2 or y1 > SAFE[3] + 2:
                avisos.append(f"#{n:02d} {t0:.2f}s fora da área segura: {e.txt!r} caixa ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")
        # 6) hierarquia: o termo-chave (serif/black) é a maior linha
        chaves = [e for e in g if e.estilo == "serif"]
        if chaves:
            kmax = max(e.tam for e in chaves)
            for e in g:
                if e.estilo != "serif" and e.tam > kmax:
                    avisos.append(f"#{n:02d} {t0:.2f}s apoio MAIOR que a chave: {e.txt!r} {e.tam} > {kmax}")
    return avisos

if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or list(range(1, 19))
    os.makedirs(os.path.join(B.MOTION, "proj", "_qa"), exist_ok=True)
    p = os.path.join(B.MOTION, "proj", "_qa", "textos_v10.txt")
    todos = []
    with open(p, "w", encoding="utf-8") as out:
        for n in ns: todos += checar(n, out)
        out.write("\n\nAVISOS\n" + "\n".join(todos) + "\n")
    print("\n".join(todos) if todos else "nenhum aviso")
    print(p)
