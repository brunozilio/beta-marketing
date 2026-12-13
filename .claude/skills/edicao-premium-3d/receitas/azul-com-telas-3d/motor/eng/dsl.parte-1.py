"""Linguagem curta dos roteiros desta receita. O roteiro diz O QUE e ONDE; o resto é do motor.
O lettering é o da skill edit-falando (eng/x.py, copiado da skill edit-falando), sem serifa:
  bold -> Montserrat Bold, light -> Montserrat Light, destaque (serifa dourada no edit-falando) -> Inter Black azul-céu.

Lettering (uma string, linhas separadas por '|'; linhas CURTAS, 1-2 palavras, deixam o corpo grande):
    "Did you just | BUY A HOME?"     CAIXA ALTA = destaque (Inter Black, Title Case na tela: "Buy a Home?")
    "_all those things_"             entre _..._ = Montserrat Light (ligação)
    "!TOO LATE."                      '!' = destaque em vermelho (no máximo 1 por vídeo)
    "It might be"                    resto = Montserrat Bold branca
  As palavras exibidas são as faladas; cada linha entra no tempo em que é dita.
  Para exibir outra coisa: "1.5M=1.5+million" (exibido=falado).
Tipologias (fim() escolhe e alterna, como no edit-falando): 'bloco' lateral encaixado com guias (o rosto vai para o
outro lado num pan 'io'), 'pilha' centrada encaixada, 'forte' (palavra única que sobe). F(..., tipo=, lado=) força."""
import os, re, glob, json
import base as B, ident as I, elems as E, cenas as C, x as G
from api import Roteiro, finalizar, roto_combo, blender3d, icone3d, caixa_rosto, _cruza

QF = 1.0 / B.FPS
TAM = {"bold": 100, "serif": 120, "light": 72}

def _tok_linha(linha):
    """'1.5M=1.5+million homes' -> [('1.5M', ['1.5', 'million']), ('homes', ['homes'])]"""
    out = []
    for tk in linha.split():
        if "=" in tk:
            d, f = tk.split("=", 1)
            out.append((d, f.split("+")))
        else:
            out.append((tk, [tk]))
    return out

def _corte_ok(itens, k):
    """nunca separar o nome do produto entre linhas ('Beneficios / en Vida' também não)"""
    so = lambda j: re.sub(r"[^a-zà-ÿ]", "", itens[j][0].lower()) if 0 <= j < len(itens) else ""
    if so(k - 1) == "living" and so(k).startswith("benefits"): return False
    if so(k - 1) == "beneficios" and so(k) == "en" and so(k + 1).startswith("vida"): return False
    if so(k - 1) == "en" and so(k).startswith("vida") and so(k - 2) == "beneficios": return False
    return True

class Diretor:
    PONTO_INICIA = True                               # palavra depois de . ? ! = começo de frase (maiúscula)
    W_PILHA = 760                                    # bloco centrado nunca encosta nas bordas
    CONJ = {"or", "and", "but", "so", "nor", "y", "o", "e", "ou", "pero"}
    PEQ = {"a", "an", "the", "of", "to", "in", "on", "and", "or", "for", "with", "at", "by", "as", "is", "it",
           "de", "la", "el", "en", "y", "con", "para", "los", "las", "un", "una", "del", "al", "tu", "tus", "que", "e"}

    def __init__(self, n, **cam):
        self.n = n
        self.R = Roteiro(n, **cam)
        self.cursor = 0.0
        self.setup = B.SETUP[B.short(n)["clip"]]
        self.sofa = self.setup.startswith("couch")
        self.dir_broll = os.path.join(B.EDIT, "broll", f"{n:02d}_{B.short(n)['name']}")
        self.alertas = 0
        self.zoom_volta = [1.32, 1.0]                     # enquadramento na volta de cada cena (alterna)
        self.reqs = []
        self.k_lado = 0
        self.chicotes = []                                # janelas (a, b) dos chicotes de câmera dos destaques
        self.texto_no_fundo = False                       # (opção blocos laterais na blusa rosa: não escolhida)
        self.chave_branca = self.setup in B.CHAVE_BRANCA    # blusa rosa: azul não lê -> chave BRANCA

    # ------------------------------------------------------------ palavras
    def _achar_linha(self, toks, depois):
        falado = " ".join(w for _, fs in toks for w in fs)
        t0, _ = B.achar(self.n, falado, depois)
        ws = [w for w in B.palavras(self.n) if w[1] >= t0 - 1e-6]
        out, k = [], 0
        for d, fs in toks:
            out.append((d, max(0.0, ws[k][1] - QF)))
            k += len(fs)
        return out, ws[k - 1][2]

    @classmethod
    def _titulo(cls, d, primeira):
        """CAIXA ALTA do roteiro -> Title Case na tela"""
        if not d.isupper(): return d
        base = re.sub(r"[^\wÀ-ÿ']", "", d).lower()
        if not primeira and base in cls.PEQ: return d.lower()
        k = next((i for i, ch in enumerate(d) if ch.isalpha()), 0)
        return d[:k] + d[k].upper() + d[k + 1:].lower()

    def _caixa_frase(self, d, t):
        """caixa de frase: só os começos de frase têm maiúscula, mais o L e o B de Living Benefits; o
        resto tudo minúsculo. A caixa vem da TRANSCRIÇÃO (começo de frase e nome próprio já vêm maiúsculos);
        sigla fica (US); número fica; 'Living Benefits' / 'Beneficios en Vida' com iniciais (termo do produto)."""
        ws = B.palavras(self.n)
        # o tempo do item é o início da palavra MENOS 1 quadro (entrada antecipada do texto, _achar_linha)
        k = min(range(len(ws)), key=lambda j: abs(ws[j][1] - (t + QF))) if ws else None
        if re.search(r"\d", d):                         # número fica; ordinal em minúscula ("14TH" -> "14th")
            return re.sub(r"(\d)(ST|ND|RD|TH)\b", lambda m: m.group(1) + m.group(2).lower(), d)
        if k is None or abs(ws[k][1] - (t + QF)) > 0.06: return d
        so = lambda s: re.sub(r"[^A-Za-zÀ-ÿ]", "", s)
        fala = ws[k][0]
        if len(so(d)) >= 2 and so(d).isupper() and so(fala).isupper(): return d          # sigla: US
        viz = lambda j: so(ws[j][0]).lower() if 0 <= j < len(ws) else ""

        def cap(s):
            i = next((j for j, ch in enumerate(s) if ch.isalpha()), None)
            return s if i is None else s[:i] + s[i].upper() + s[i + 1:]
        w0 = so(fala).lower()
        termo = ((w0 == "living" and viz(k + 1) == "benefits") or (w0 == "benefits" and viz(k - 1) == "living")
                 or (w0 == "beneficios" and viz(k + 1) == "en" and viz(k + 2) == "vida")
                 or (w0 == "vida" and viz(k - 1) == "en" and viz(k - 2) == "beneficios"))
        # começo de frase também pela pontuação: a transcrição às vezes deixa minúscula depois do ponto
        # ('professional. not just', 'too. that's why')
        inicio = self.PONTO_INICIA and (k == 0 or re.search(r"[.?!][\"'”’)]*$", ws[k - 1][0].strip()) is not None)
        return cap(d.lower()) if termo or inicio or so(fala)[:1].isupper() else d.lower()

    def _linhas(self, spec, depois, cores="cabeca"):
        """spec -> [(t, txt, estilo_, tam, cor)], t_ini, t_fala"""
        res, t_ini, t_fala = [], None, None
        branco = cores == "branco"
        for bruta in [x.strip() for x in spec.split("|")]:
            alerta = bruta.startswith("!"); bruta = bruta.lstrip("!")
            leve = bruta.startswith("_") and bruta.endswith("_"); bruta = bruta.strip("_")
            toks = _tok_linha(bruta)
            itens, fim = self._achar_linha(toks, depois)
            depois = itens[0][1] + QF
            t_ini = itens[0][1] if t_ini is None else t_ini
            t_fala = fim
            pal = [w for w in (re.sub(r"[^A-Za-zÀ-ÿ]", "", d) for d, _ in toks) if len(w) >= 2]
            # chave = a linha INTEIRA em caixa alta (uma sigla como "US" numa linha leve não vira chave)
            chave = alerta or (not leve and bool(pal) and all(w.isupper() for w in pal))
            # caixa de frase em TUDO (chave e apoio); alerta continua inteiro em caixa alta
            itens = [(d.upper(), t) if alerta else (self._caixa_frase(d, t), t) for d, t in itens]
            if chave:
                if alerta: cor = I.VERMELHO; self.alertas += 1
                elif branco: cor = I.AZUL_ROYAL
                else: cor = G.BRANCO if (self.chave_branca and cores == "cabeca") else G.ACENTO   # B-roll fica azul
                est = "serif"
            else:
                est = "light" if leve else "bold"
                cor = I.CINZA if branco else G.BRANCO
            linha = (itens[0][1], " ".join(d for d, _ in itens), est, TAM[est], cor, itens)
            res.extend(self._lista(linha) or [linha])
        return res, t_ini, t_fala

    @staticmethod
    def _lista(l):
        """lista falada ('heart attack, cancer, stroke,') -> um item por linha, entrando um a um, em bold
        (mais impacto). Lista = 2+ itens terminados em
        vírgula, cada um com até 3 palavras ('Now, how are you going' não é lista)."""
        grupos, cur = [], []
        for it in l[5]:
            cur.append(it)
            if it[0].rstrip().endswith(","): grupos.append(cur); cur = []
        if cur: grupos.append(cur)
        virg = sum(1 for g in grupos if g[-1][0].rstrip().endswith(","))
        if len(grupos) < 2 or virg < 2 or any(len(g) > 3 for g in grupos): return None
        est = "bold" if l[2] == "light" else l[2]
        return [(g[0][1], " ".join(d for d, _ in g), est, TAM[est], l[4], g) for g in grupos]

    @staticmethod
    def _partir2(l):
        """linha comprida -> 2 linhas equilibradas pela largura (em vez de
        ocupar a borda); prefere cortar depois de vírgula; nenhuma metade vira palavra curta solta (até 4 letras)"""
        it = l[5]
        if len(it) < 2: return None
        letras = lambda xs: len(re.sub(r"[^A-Za-zÀ-ÿ0-9]", "", "".join(d for d, _ in xs)))
        larg = lambda xs: G.medir(" ".join(d for d, _ in xs), l[2], int(round(l[3])))[0]
        ks = [k for k in range(1, len(it)) if _corte_ok(it, k) and not (k == 1 and letras(it[:1]) <= 4)
              and not (len(it) - k == 1 and letras(it[k:]) <= 4)]
        if not ks: return None
        k = min(ks, key=lambda k: max(larg(it[:k]), larg(it[k:])) * (0.85 if it[k - 1][0].rstrip().endswith(",") else 1))
        return [(p[0][1], " ".join(d for d, _ in p), l[2], l[3], l[4], p) for p in (it[:k], it[k:])]

    def _larg_pilha(self, linhas):
        return min(self.W_PILHA, max(G.medir(l[1], l[2], int(round(l[3])))[0] for l in linhas))

    def _partir_longas(self, linhas, f_min=62, W=None, max_l=5, f_min_bold=52):
        """pilha: linha de apoio comprida fica miúda no encaixe do edit-falando ('Having a life insurance policy', 52 px):
        se a letra cairia abaixo de f_min px, divide em 2 linhas equilibradas (sem palavra solta). W = largura real do
        bloco (640 com emblema ao lado); repete enquanto houver linha miúda, até max_l linhas"""
        W = W or self._larg_pilha(linhas)
        for _ in range(3):
            out, mudou = [], False
            for l in linhas:
                nat = G.medir(l[1], l[2], int(round(l[3])))[0]
                f = l[3] * W / max(1.0, nat)
                lim = f_min if l[2] == "light" else f_min_bold      # o traço fino do light some antes do bold
                duas = self._partir2(l) if (l[2] != "serif" and f < lim and len(l[5]) >= 3) else None
                out.extend(duas or [l]); mudou = mudou or bool(duas)
            if not mudou or len(out) > max_l: break
            linhas = out
        return linhas

    def _pilha_alta(self, rq, ls):
        """a pilha centrada não cabe entre o queixo e a base da safe zone (senão o motor encolhe o bloco inteiro, ex.:
        'if illness, / injury, / or diagnosis / takes / you out.'): vai para o bloco lateral, com espaço ao lado do rosto"""
        # simula a pilha REAL do _montar (quebra de chave, palavra solta vira prefixo/junta, largura com emblema) com
        # a base no máximo (1470, o _montar desce até lá antes de encolher) e o rosto no mesmo intervalo (t_ini..fim)
        ic = rq["icone"] is not None
        ls2, pref = self._sem_palavra_solta(self._quebrar_chaves(ls, maxc=10 if ic else 15))
        larg = 640 if ic else self._larg_pilha(ls2)
        els = G.pilha(None, ls2, 1e9, y_base=1470, x=540, ancora="tela", largura=larg)
        nl = self._chave_maior(ls2, els)
        if nl: els = G.pilha(None, nl, 1e9, y_base=1470, x=540, ancora="tela", largura=larg)
        topo, base = min(e.ext[1] for e in els), max(e.ext[3] for e in els)
        rc = self._rosto(rq["t_ini"], max(rq["t_ini"] + 0.2, rq.get("fim", rq["t_fala"])))
        # encolher um pouco (~8%) é aceitável; só vai para o lado se precisar > 15%
        return rc is not None and (base - (rc[3] + 30)) < 0.85 * (base - topo)

    # ------------------------------------------------------------ lettering sobre a cabeça falante
    def F(self, spec, tipo=None, lado=None, t_fim=None, zoom=None):
        linhas, t_ini, t_fala = self._linhas(spec, self.cursor)
        self.cursor = t_ini + QF
        self.reqs.append(dict(linhas=linhas, t_ini=t_ini, t_fala=t_fala, tipo=tipo, lado=lado, t_fim=t_fim, icone=None))
        if zoom: self.punch(t_ini - 2 * QF, zoom)
        return t_ini, t_fala

    def punch(self, t, fator):
        self.R.cam.punches = sorted(self.R.cam.punches + [(t, fator)])

    def corte(self, t):
        """tempo EXATO do corte seco mais perto de t: punch de corte tem que cair no próprio quadro do corte (um
        tempo arredondado 0,4 ms depois deixa o 1º quadro com o enquadramento velho = piscada)"""
        return min(self.R.cam.cortes[1:-1], key=lambda c: abs(c - t))

    def suavizar_corte(self, t, fator=1.15):
        """jump cut suavizado com um leve punch-in: troca leve de
        enquadramento NO corte; o letreiro que atravessava o corte termina nele (texto não pula junto com a câmera).
        Chamar depois do F() desse letreiro."""
        tc = self.corte(t)
        self.punch(tc, fator)
        for rq in self.reqs:
            if rq["t_ini"] < tc < (rq["t_fim"] if rq["t_fim"] is not None else rq["t_fala"] + 1.5):
                rq["t_fim"] = tc
        return tc

    def som(self, t, tipo, g=0.0):
        self.R.som(t, tipo, g)

    # ------------------------------------------------------------ ícone 3D animado (Blender)
    def icone(self, nome, t0, t1, cx=820, cy=720, larg=220, cena=None):
        if cena is not None:                           # emblema da cena fica ACIMA do letreiro dela: a quebra da chave
            txt = [e for e in cena.elementos if isinstance(e, G.Letreiro)]       # sobe o bloco (o emblema não pode
            if txt and cy + larg / 2 + 24 > min(e.ext[1] for e in txt):      # cair em cima do texto)
                cy = min(e.ext[1] for e in txt) - 24 - larg / 2
        el = E.PopSeq(icone3d(self.n, nome, t0, t1), cx, cy, larg, t0, t1)
        (cena.elementos if cena is not None else self.R.elementos).append(el)
        if cena is None and self.reqs:                 # emblema + letreiro = uma peça só (posição no fim())
            rq = self.reqs[-1]
            if rq["t_ini"] < t1 and rq["t_fala"] + 1.6 > t0 and rq["icone"] is None: rq["icone"] = el
        self.som(t0 + 0.06, "pop")
        return el

    # ------------------------------------------------------------ letreiros dentro das cenas (presos à tela)
    def _sons_txt(self, els):
        """som de entrada dos letreiros = RECEITA DO EDIT-FALANDO: um clique por grupo de linhas que entram juntas
        (até 0,08 s), alternando t_snap1/t_mouse/t_enter no mix; 'txt_forte' quando a linha sobe ou é chave (serif),
        'txt_leve' nas pequenas. Sem swish e sem brilho: o brilho soa como címbalo."""
        # RECEITA DO EDIT-FALANDO (o mesmo som do Edit Premium): um clique por linha,
        # 'forte' se a linha é grande (entra subindo), 'leve' se é pequena; linhas que entram juntas soam uma vez
        txt = sorted([e for e in els if isinstance(e, G.Letreiro)], key=lambda e: e.t0)
        grupos = []
        for e in txt:
            forte = e.anim == "sobe" or e.estilo == "serif"     # palavra-chave sempre 'forte' (ela é sempre grande)
            if grupos and e.t0 - grupos[-1][0] <= 0.08: grupos[-1][1] = grupos[-1][1] or forte
            else: grupos.append([e.t0, forte])
        for t, forte in grupos:
            self.som(t, "txt_forte" if forte else "txt_leve")

    @staticmethod
    def _quebrar_chaves(linhas, maxc=15):
        """pilha: chave longa numa linha só vira a MENOR linha no encaixe do edit-falando ('Heart Attacks, Cancer,',
        'Financial Emergencies'): com 2+ palavras e mais de maxc letras quebra em 2 linhas equilibradas.
        'Living Benefits' (15) fica inteiro."""
        ln = lambda xs: len(" ".join(d for d, _ in xs))
        out = []
        for l in linhas:
            t, txt, est, tam, cor, itens = l[:6]
            if Diretor._produto(txt):                  # nome do produto nunca quebra na pilha (o 'g' de Living
                out.append(l); continue                # desce sobre o 'fi' de Benefits e abre um vão)
            if est == "serif" and len(itens) >= 2 and len(re.sub(r"[^\w ]", "", txt)) > maxc:   # sem pontuação
                ks_ok = [k for k in range(1, len(itens)) if _corte_ok(itens, k)] or list(range(1, len(itens)))
                k = min(ks_ok, key=lambda k: (max(ln(itens[:k]), ln(itens[k:])), -k))
                out += [(p[0][1], " ".join(d for d, _ in p), est, tam, cor, p) for p in (itens[:k], itens[k:])]
            else:
                out.append(l)
        return out

    @staticmethod
    def _solta(l, tipo="pilha"):
        """linha de apoio com UMA palavra curta (até 4 letras) que fica PEQUENA sozinha: 'con', 'to', 'like'.
        Leve: em qualquer tipo. Bold: só na pilha -- no bloco lateral (coluna estreita) a palavra curta bold cresce
        até 1,35x e faz parte do desenho do edit-falando; juntá-la deixa a linha minúscula ('Life insurance with')."""
        curta = l[2] != "serif" and len(re.sub(r"[^A-Za-zÀ-ÿ]", "", l[1])) <= 4      # 'to', 'like', 'or a'
        return curta and (l[2] == "light" or tipo != "bloco")

    def _sem_palavra_solta(self, linhas, tipo="pilha"):
        """junta a palavra solta numa linha vizinha (nada de palavra em linha solta):
        'to' antes de uma chave vira prefixo leve ao lado dela ('to protect'); senão sobe para a linha de apoio de
        cima ('El seguro de vida con', 'Serious health events like'); sem apoio em cima desce para a de baixo (ou vira
        prefixo da chave de baixo). Devolve (linhas, prefixos {t da linha-chave: (texto, t)})."""
        L, out, pref = list(linhas), [], {}
        i = 0
        while i < len(L):
            l = L[i]
            if not self._solta(l, tipo):
                out.append(l); i += 1; continue
            prox = L[i + 1] if i + 1 < len(L) else None
            ant = out[-1] if out else None
            palavra = re.sub(r"[^A-Za-zÀ-ÿ]", "", l[1].split()[0]).lower()       # 1a palavra ('or a' -> 'or')
            if prox is not None and prox[2] == "serif" and (palavra == "to" or palavra in self.CONJ):
                pref[round(prox[0], 3)] = (l[1], l[0])          # 'to protect', 'or terminal'
            elif palavra in self.CONJ and prox is not None:     # conjunção abre a frase seguinte: desce
                L[i + 1] = (l[0], l[1] + " " + prox[1], prox[2], prox[3], prox[4], list(l[5]) + list(prox[5]))
            elif ant is not None and ant[2] != "serif":
                out[-1] = (ant[0], ant[1] + " " + l[1], ant[2], ant[3], ant[4], list(ant[5]) + list(l[5]))
            elif prox is not None and prox[2] != "serif":
                L[i + 1] = (l[0], l[1] + " " + prox[1], prox[2], prox[3], prox[4], list(l[5]) + list(prox[5]))
            elif prox is not None:
                pref[round(prox[0], 3)] = (l[1], l[0])
            else:
                out.append(l)
            i += 1
        return out, pref

    @staticmethod
    def _ext(e):
        _, _, _, tp, bt = G.layout(e.txt, e.estilo, int(round(e.tam)))
        e.ext = (e.x_esq, e.y + tp, e.x_esq + e.w, e.y + bt)

    def _hierarquia(self, els, tipo="pilha", f=0.85):
        """pilha: o encaixe do edit-falando leva linha curta de apoio à largura do bloco e ela fica MAIOR que a chave comprida
        ('protects you' > chave): nenhuma linha de apoio passa de f x a maior chave; reempilha"""
        rows = [e for e in els if isinstance(e, G.Letreiro) and not getattr(e, "eh_prefixo", False)]
        ch = [e.tam for e in rows if e.estilo == "serif"]
        if not ch or tipo == "bloco": return
        lim = f * max(ch)
        mudou = False
        for o in rows:
            if o.estilo == "serif" or o.tam <= lim: continue
            xc = o.x_esq + o.w / 2
            k = lim / o.tam; o.tam = lim; o.w *= k; o.x_esq = xc - o.w / 2
            self._ext(o); mudou = True
        if mudou: self._reempilhar(els, tipo)

    @staticmethod
    def _reempilhar(els, tipo):
        """refaz o empilhamento pela silhueta depois de mudar o corpo de uma linha (a chave que encolhe para o
        emblema deixaria VÃO em cima dela). O prefixo anda junto; a pilha mantém a base."""
        rows = [e for e in els if isinstance(e, G.Letreiro) and not getattr(e, "eh_prefixo", False)]
        if len(rows) < 2: return
        base = rows[-1].y
        G.empilhar(rows)
        dy = (base - rows[-1].y) if tipo != "bloco" else 0.0
        for e in rows:
            e.y += dy; Diretor._ext(e)
            if getattr(e, "prefixo", None) is not None:
                e.prefixo.y = e.y; Diretor._ext(e.prefixo)

    def _aplicar_prefixos(self, els, pref, tipo):
        """palavra solta antes da chave vira prefixo LEVE na mesma linha de base, à esquerda dela ('to protect').
        Se o conjunto passa da largura do bloco a chave encolhe; depois reempilha (sem vão)."""
        if not pref: return els
        txt = [e for e in els if isinstance(e, G.Letreiro)]
        x0 = min(e.ext[0] for e in txt); x1 = max(e.ext[2] for e in txt); W = x1 - x0
        novos = []
        for e in txt:
            p = pref.get(round(e.t0, 3))
            if p is None: continue
            ptxt, pt = p
            tp = min(TAM["light"], 0.5 * e.tam)
            wp = G.medir(ptxt, "light", int(round(tp)))[0]; gap = 0.22 * tp
            if wp + gap + e.w > W:                     # o conjunto não cabe: a chave encolhe
                k = max(0.7, (W - wp - gap) / max(1.0, e.w)); e.tam *= k; e.w *= k
            tot = wp + gap + e.w
            xl = x0 if tipo == "bloco" else (x0 + x1) / 2 - tot / 2
            e.x_esq = xl + wp + gap; self._ext(e)
            pe = G.Letreiro(e.cam, min(pt, e.t0), e.t1, ptxt, "light", tp, xl, e.y, "esq", cor=G.BRANCO, anim="foco",
                        saida="blur", ancora=e.ancora, t_ref=e.t_ref, dy=40)
            pe.eh_prefixo = True
            e.prefixo, e.pw = pe, wp + gap
            novos.append(pe)
        self._reempilhar(txt, tipo)
        return els + novos

    @staticmethod
    def _produto(txt):
        """o nome do produto não quebra: o 'g' de Living descia sobre o 'fi' de Benefits e abre um vão.
        Regra: 'Living Benefits' nunca divide; vale igual para 'Beneficios en Vida'."""
        return re.sub(r"[^a-zà-ÿ]", "", txt.lower()) in ("livingbenefits", "beneficiosenvida")

    @staticmethod
    def _chave_maior(linhas, els, lim=0.9, tipo="pilha"):
        """depois do encaixe do edit-falando a chave tem que ser a MAIOR linha: chave de 2+ palavras menor que 90% da maior linha
        de apoio (light pesa 0,8: o traço é fino) quebra -- 2 palavras: uma por linha; 3+: 2 linhas equilibradas -- e o
        encaixe é refeito ('Keep Working.', 'Make Sure'). Devolve as linhas novas ou None.
        Na pilha o nome do produto (Living Benefits) fica inteiro (encaixa melhor)."""
        txt = [e for e in els if isinstance(e, G.Letreiro)]
        if len(txt) != len(linhas): return None
        ref = [e.tam * (0.8 if l[2] == "light" else 1.0) for e, l in zip(txt, linhas) if l[2] != "serif"]
        if not ref: return None
        ln = lambda xs: len(" ".join(d for d, _ in xs))
        letras = lambda xs: len(re.sub(r"[^A-Za-zÀ-ÿ0-9]", "", "".join(d for d, _ in xs)))
        out, mudou = [], False
        for e, l in zip(txt, linhas):
            itens = l[5] if len(l) > 5 else None
            ks = [k for k in range(1, len(itens or [])) if letras(itens[:k]) > 3 and letras(itens[k:]) > 3   # nunca "you"
                  and _corte_ok(itens, k)]                                                       # sozinho
            if tipo != "bloco" and Diretor._produto(l[1]): ks = []          # produto inteiro na pilha
            if l[2] == "serif" and ks and e.tam < lim * max(ref):     # nunca isola palavra de 1-2 letras ("of")
                k = min(ks, key=lambda k: (max(ln(itens[:k]), ln(itens[k:])), -k))
                out += [(p[0][1], " ".join(d for d, _ in p), l[2], l[3], l[4], p) for p in (itens[:k], itens[k:])]
                mudou = True
            else:
                out.append(l)
        return out if mudou else None

    def _pilha_cena(self, spec, t1, y_base=1400, y_topo=None, cores="cena", partir=True):
        linhas, t_ini, t_fala = self._linhas(spec, self.cursor, cores)
        self.cursor = t_ini + QF
        linhas, pref = self._sem_palavra_solta(self._quebrar_chaves(linhas))
        if partir and len(linhas) == 1 and G.medir(linhas[0][1], linhas[0][2], int(linhas[0][3]))[0] > self.W_PILHA:
            linhas = self._partir2(linhas[0]) or linhas          # linha única comprida: 2 linhas
        if partir: linhas = self._partir_longas(linhas)        # linha de apoio miúda no B-roll
        els = G.pilha(None, linhas, t1, y_base=y_base, x=540, ancora="tela", largura=self._larg_pilha(linhas))
        nl = self._chave_maior(linhas, els)
        if nl:
            linhas = nl
            els = G.pilha(None, nl, t1, y_base=y_base, x=540, ancora="tela", largura=self._larg_pilha(nl))
        els = self._aplicar_prefixos(els, pref, "pilha")
        self._hierarquia(els)
        if y_topo is not None:
            dy = y_topo - min(e.ext[1] for e in els)
            for e in els:
                e.y += dy; e.ext = (e.ext[0], e.ext[1] + dy, e.ext[2], e.ext[3] + dy)
        self._sons_txt(els)
        return els

    def _volta(self, b):
        """volta da cena para a cabeça: troca de enquadramento (anti-quadro-sobrando, ângulo novo a cada corte)"""
        z = self.zoom_volta[0]; self.zoom_volta.reverse()
        self.punch(b, z)

    def broll(self, a, b, arquivo, spec=None, inicio=0.0, pos="baixo", transicao=False, whoosh=True, y_base=1400, **kw):
        arq = arquivo if os.path.isabs(arquivo) else (glob.glob(os.path.join(self.dir_broll, f"*{arquivo}*")) or
                                                       glob.glob(os.path.join(B.EDIT, "broll", "*", f"*{arquivo}*")))[0]
        els = []
        if spec:                                     # y_base: desce a pilha quando os rostos da cena ficam baixos
            els = self._pilha_cena(spec, b, y_base=y_base) if pos == "baixo" else self._pilha_cena(spec, b, y_topo=300)
        cena = C.Broll(a, b, els, arquivo=arq, inicio=inicio, veu=(pos, 0.5 if pos == "baixo" else 0.55), **kw)
        self.R.cenas.append(cena)
        if whoosh: self.som(a, "whoosh")             # lista em cortes rápidos: só o clique
                                                     # das letras marca cada imagem
        if transicao: self.R.cenas.insert(0, C.Transicao(cena, quadros=12, n=self.n, laminas=9, cascata=0.5))
        self._volta(b)
        return cena

    def azul3d(self, a, b, linhas, sub=None, transicao=True, larg=0.84):
        """tela azul: palavras 3D despencam (Blender, Inter Display Black) no tempo da fala; 'sub' = linha pequena.
        A cena fica pelo menos 0,5 s com a última letra assentada (senão a cena corta com a letra no ar):
        estica até a próxima fala; se ainda faltar, a cascata letra a letra acelera."""
        ls, dep = [], max(self.cursor, a - 0.3)
        for linha in [x.strip() for x in linhas.split("|")]:
            toks = _tok_linha(linha)
            itens, _ = self._achar_linha(toks, dep)
            dep = itens[0][1] + QF
            ls.append([{"txt": d, "q": int(round((t + QF - a) * B.FPS + 1.5))} for d, t in itens])
        self.cursor = dep
        ult = ls[-1][-1]
        pouso = lambda dfs: a + (ult["q"] + dfs * (len(ult["txt"]) - 1)) / B.FPS
        if b - pouso(1.0) < 0.5:
            prox = next((w[1] for w in B.palavras(self.n) if w[1] > b - 0.05), B.n_quadros(self.n) / B.FPS)
            b = max(b, min(pouso(1.0) + 0.5, prox - 0.02))
        defas = 1.0
        if b - pouso(1.0) < 0.45 and len(ult["txt"]) > 1:
            defas = max(0.4, 1.0 - (0.45 - (b - pouso(1.0))) * B.FPS / (len(ult["txt"]) - 1))
        nq = int(round((b - a) * B.FPS)) + 2
        prm = {"quadros": nq, "linhas": ls, "larg": larg, "centro_y": 0.08, "amostras": 64}
        if defas < 1.0: prm["defasagem"] = round(defas, 3)
        pasta = blender3d(self.n, "tela_azul3d.py", prm, f"azul{int(round(a * B.FPS))}")
        y_sub = 1330
        try:
            lay = json.load(open(os.path.join(pasta, "layout.json")))
            y_sub = int(min(1460, lay["y_base_px"] + 140))           # logo abaixo da última linha 3D
        except Exception: pass
        if sub and not any("_" in x for x in sub.split("|")):          # linha pequena = Montserrat Light
            sub = " | ".join(f"_{x.strip()}_" for x in sub.split("|"))
        els = self._pilha_cena(sub, b, y_base=y_sub, partir=False) if sub else []
        cena = C.Seq(a, b, els, pasta=pasta)
        self.R.cenas.append(cena)
        if transicao:
            self.R.cenas.insert(0, C.Transicao(cena, quadros=12, n=self.n, laminas=9, cascata=0.5))
            self.som(a, "swoosh")
        else:
            self.som(a, "whoosh")
        for l in ls:
            self.som(a + l[0]["q"] / B.FPS, "impact", 0 if l is ls[0] else -3)
        self._volta(b)
        return cena

    def destaque(self, a, b, spec, lado="esq"):
        """destaque é CÂMERA sobre o fundo expandido por IA (o recorte do cabelo não
        fica bom). Movimento de câmera até ela ficar grande na borda com metade do rosto; o bloco do edit-falando entra do
        outro lado; movimento de volta no fim. 0,75 s com curva suave (lento e suave).
        O movimento NUNCA atravessa um corte (com o deslize lento o rosto pularia no corte): corte perto da ida ->
        a câmera sai logo depois dele; corte perto da volta -> ela pousa 1 quadro antes e o corte troca de
        enquadramento (aberto -> fechado), como todo jump cut do vídeo."""
        cam = self.R.cam
        D = 18 / B.FPS
        o = 0.96 if lado == "esq" else 0.04             # metade do rosto na borda (mesma posição do fundo branco)

        def corte_em(x0, x1):
            cs = [c for c in cam.cortes[1:-1] if x0 - QF < c < x1 + QF]
            return min(cs, key=lambda c: abs(c - (x0 + x1) / 2)) if cs else None
        ca = corte_em(a - 0.3 * D, a + 0.7 * D)        # a ida sai no fim da frase anterior e pousa já na fala nova
        a0 = ca + 0.5 * QF if ca is not None else a - 0.3 * D
        cb = corte_em(b - 0.5 * D, b + 0.5 * D)
        Dv = 16 / B.FPS if cb is not None else D
        b0 = cb - QF - Dv if cb is not None else b - D / 2
        # o estado da câmera troca seco no início de cada movimento e a travessia desliza a janela inteira (pan + zoom
        # na mesma curva) do enquadramento de antes ao de depois. O pouso da volta é provisório: o fim() acerta depois
        # de planejar a câmera do vídeo todo (_contraste_destaque)
        mv_volta = (b0, 1e-3, cam.fator_plano[cam.plano_de(b0)], "suave")
        cam.lados.append((a0, a0 + 1e-3, o)); cam.moves.append((a0, 1e-3, 1.70 / cam.zb, "suave"))
        cam.lados.append((b0, b0 + 1e-3, 0.5)); cam.moves.append(mv_volta)
        cam.travessias += [(a0, a0 + D, "suave"), (b0, b0 + Dv, "suave")]
        cam.lados.sort(); cam.moves.sort()
        linhas, t_ini, t_fala = self._linhas(spec, max(self.cursor, a - 0.4))
        self.cursor = t_ini + QF
        t_min = a0 + 0.45 * D                          # nenhuma linha antes da câmera chegar perto do pouso
        t_ult = max(l[0] for l in self._curtas(linhas))
        # o bloco (preso ao cenário) chega com a câmera e sai voando no meio da volta (antes de ficar cortado na borda);
        # a última linha fica pelo menos 0,25 s
        t_fim = max(b0 + 0.5 * Dv, min(max(t_ult, t_min) + 0.25, b0 + 0.65 * Dv))
        self.reqs.append(dict(linhas=linhas, t_ini=max(t_ini, a0 + 0.7 * D), t_fala=t_fala, tipo="bloco", lado=lado,
                              t_fim=t_fim, icone=None, cam_fixa=True, chicote_ini=a0, chicote_D=D, corte_ida=ca,
                              corte_volta=cb, mv_volta=mv_volta, t_min_linhas=t_min, t_ref=a0 + D, t_rosto=(a0 + D, b0)))
        self.chicotes += [(a0, a0 + D), (b0, b0 + Dv)]
        cam.chicotes += [(a0, a0 + D), (b0, b0 + Dv)]
        self.som(a0 + D / 2, "whoosh", 2.8); self.som(b0 + Dv / 2, "whoosh", 2.0)    # whoosh suave no meio de cada movimento

    def recorte(self, a, b, spec):                     # compatibilidade com os roteiros: virou destaque de câmera
        return self.destaque(a, b, spec)

    def cta(self, spec="Contact the person | _who shared_ | THIS VIDEO | for more information.", icone_nome="doc"):
        dur = B.n_quadros(self.n) / B.FPS
        t0, t1 = self.F(spec, tipo="pilha", t_fim=dur + 1)
        rq = self.reqs[-1]                             # o CTA é frase própria: sempre com maiúscula, igual nos 18
        l0 = rq["linhas"][0]                           # (a fala pode emendar: 'first, contact the person')
        cap = lambda s: next((s[:i] + s[i].upper() + s[i + 1:] for i, ch in enumerate(s) if ch.isalpha()), s)
        itens = [(cap(l0[5][0][0]), l0[5][0][1])] + list(l0[5][1:])
        rq["linhas"][0] = (l0[0], cap(l0[1]), l0[2], l0[3], l0[4], itens)
        self.icone(icone_nome, t0 + 0.6, dur + 0.1, 540, 900, 170)
        return t0

    @staticmethod
    def _dividir_n(itens, maxc):
        txt = " ".join(d for d, _ in itens)
        if len(txt) <= maxc or len(itens) < 2: return [itens]
        ln = lambda xs: len(" ".join(d for d, _ in xs))
        oks = [k for k in range(1, len(itens)) if ln(itens[:k]) > 3 and ln(itens[k:]) > 3   # nada de "be" sozinho
               and _corte_ok(itens, k)]
        if not oks: return [itens]
        k = min(oks, key=lambda k: (max(ln(itens[:k]), ln(itens[k:])), -k))
        return Diretor._dividir_n(itens[:k], maxc) + Diretor._dividir_n(itens[k:], maxc)

    def _curtas(self, linhas, maxc=12):
        """linhas do bloco lateral em pedaços de 1-2 palavras (edit-falando: 'quebre em linhas CURTAS para o corpo ficar
        grande'). Destaque de até 2 palavras fica inteiro ('Living Benefits' nunca quebra)."""
        out = []
        for t, txt, est, tam, cor, itens in linhas:
            if est == "serif":                         # destaque: até 2 palavras inteiro; 3+ em 2 linhas grandes
                partes = [itens] if len(itens) <= 2 else self._dividir_n(itens, max(4, len(txt) // 2 + 1))
                if len(itens) == 2 and len(txt) > 11:  # 2 palavras longas na coluna estreita viram a MENOR linha
                    partes = [[itens[0]], [itens[1]]]  # do bloco ("Más importantes"): uma por linha
            else:
                partes = self._dividir_n(itens, maxc)
            for p in partes:
                out.append((p[0][1], " ".join(d for d, _ in p), est, tam, cor, p))
        return out

    # ------------------------------------------------------------ fecho: tipologia, câmera, posições
    def _rosto(self, t0, t1):
        R = self.R
        # fora das telas cheias e dos movimentos do destaque (ali o letreiro já está saindo; o zoom do chicote
        # infla o rosto e mandaria a pilha para o bloco lateral)
        cx = [caixa_rosto(R, t) for t in [t0 + k * 2 * QF for k in range(max(1, int((t1 - t0) / (2 * QF))))]
              if not any(c.ativo(t) for c in R.cenas) and not any(ca <= t <= cb for ca, cb in self.chicotes)]
        if not cx: return None
        return (min(c[0] for c in cx), min(c[1] for c in cx), max(c[2] for c in cx), max(c[3] for c in cx))
