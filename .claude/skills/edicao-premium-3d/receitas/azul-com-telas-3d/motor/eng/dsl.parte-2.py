    def _montar(self, rq):
        cam, t, fim = self.R.cam, rq["t_ini"], rq["fim"]
        linhas = rq["linhas"]
        rc = self._rosto(*rq.get("t_rosto", (t, fim)))   # destaque: rosto só no trecho parado (sem os chicotes)
        tref = rq.get("t_ref", t)                        # layout no quadro já pousado
        if rq["tipo"] == "bloco":
            linhas = self._curtas(linhas)
            if rq.get("t_min_linhas") is not None:     # destaque: nenhuma linha antes da câmera chegar
                linhas = [(max(l[0], rq["t_min_linhas"]),) + tuple(l[1:]) for l in linhas]
            linhas, pref = self._sem_palavra_solta(linhas, "bloco")
            esq = rq["lado"] == "esq"
            x, W = (G.ZE_X, G.ZW) if esq else (G.ZD_X, G.ZW)
            if rc is not None:                         # coluna nunca encosta no rosto
                if esq: W = min(W, rc[0] - 30 - x)
                else:
                    x = max(x, rc[2] + 30); W = min(W, G.SZ_DIR - x)
            W = max(220, W)
            tmp = G.bloco(cam, tref, x, 0, linhas, fim, guias=False, largura=W)
            nl = self._chave_maior(linhas, tmp, tipo="bloco")   # chave menor que o apoio: quebra e refaz o encaixe
            if nl:
                linhas = nl; tmp = G.bloco(cam, tref, x, 0, linhas, fim, guias=False, largura=W)
            top = min(e.ext[1] for e in tmp); bot = max(e.ext[3] for e in tmp)
            alvo = ((rc[1] + rc[3]) / 2 + 0.05 * (rc[3] - rc[1])) if rc is not None else 960
            y0 = alvo - (top + bot) / 2
            y0 = max(y0, G.SZ_TOPO + 60 - top); y0 = min(y0, G.SZ_BASE - 40 - bot)
            els = G.bloco(cam, tref, x, y0, linhas, fim, guias=False, largura=W)    # sem filetes
            els = self._aplicar_prefixos(els, pref, "bloco")
        elif rq["tipo"] == "pilha":                    # com emblema a chave ainda encolhe para abrir espaço: quebra
            linhas = self._quebrar_chaves(linhas, maxc=10 if rq["icone"] is not None else 15)   # antes ("Medical Issues,")
            linhas, pref = self._sem_palavra_solta(linhas)
            fech = cam.zoom(t) >= 1.40
            yb, esc = (1400 if fech else 1330), 1.0
            if len(linhas) == 1 and G.medir(linhas[0][1], linhas[0][2], int(linhas[0][3]))[0] > self.W_PILHA:
                linhas = self._partir2(linhas[0]) or linhas          # linha única comprida: 2 linhas
            xc, larg = 540, self._larg_pilha(linhas)   # nunca de borda a borda
            if rq["icone"] is not None:                # emblema à direita da chave: o bloco abre espaço e o
                larg, xc = 640, 540 - (150 + 22) / 2   # conjunto (texto + emblema) fica centrado
            nl = self._chave_maior(linhas, G.pilha(cam, linhas, fim, y_base=yb, x=xc, ancora="tela", largura=larg))
            if nl: linhas = nl                         # chave menor que o apoio: quebra antes de posicionar
            for _ in range(12):
                ls = [(a, b, c, d * esc) + tuple(r) for a, b, c, d, *r in linhas]
                els = G.pilha(cam, ls, fim, y_base=yb, x=xc, ancora="tela", largura=larg)
                bx = (min(e.ext[0] for e in els), min(e.ext[1] for e in els), max(e.ext[2] for e in els),
                      max(e.ext[3] for e in els))
                if rc is None or not _cruza(bx, rc): break
                if yb < 1470: yb = min(1470, yb + (rc[3] + 30 - bx[1]))
                else: esc *= 0.9
            els = self._aplicar_prefixos(els, pref, "pilha")
            self._hierarquia(els)
        else:                                          # forte
            l = linhas[0]
            y = 1300 if cam.zoom(t) >= 1.40 else 1235
            if rc is not None: y = max(y, rc[3] + 30 + 0.75 * 150)
            els = G.forte(cam, l[0], fim, l[1], estilo=l[2], tam=150 if l[2] != "light" else 110, cor=l[4], y=min(y, 1470),
                          maxw=self.W_PILHA + 60)
        self._sons_txt(els)
        ic = rq["icone"]
        if ic is not None: self._encaixar_icone(els, ic, rq["tipo"])
        return els

    def _encaixar_icone(self, els, ic, tipo):
        """emblema vira uma 'palavra' do bloco: entra no vão do fim de uma linha, do tamanho das
        maiúsculas dela, sem tocar as vizinhas. Prefere linha de apoio com mais vão (a chave fica intacta); na pilha
        (centrada) a linha anda para a esquerda e (linha + emblema) fica centrado. Sem vão: a chave encolhe."""
        txt = [e for e in els if isinstance(e, G.Letreiro)]
        x0 = min(e.ext[0] for e in txt); x1 = max(e.ext[2] for e in txt); Wb = x1 - x0
        GAP = 16

        def caixa(e, sz, dx=0.0):
            cx, cy = e.x_esq + dx + e.w + GAP + sz / 2, e.y - 0.365 * e.tam
            return cx, cy, (cx - sz / 2, cy - sz / 2, cx + sz / 2, cy + sz / 2)

        def livre(e, bx):
            """sem encostar na TINTA das outras linhas (a caixa da linha inteira barrava por causa da perna do y)"""
            for o in txt:
                if o is e: continue
                tp, bt, cols, ox = G._perfil(o.txt, o.estilo, int(round(o.tam)))
                x0o = int(round(o.x_esq - ox))
                a_, b_ = int(bx[0]) - x0o, int(bx[2]) - x0o
                a_, b_ = max(0, a_), min(len(cols), b_)
                if b_ <= a_: continue
                c = cols[a_:b_]
                if not c.any(): continue
                y0i, y1i = o.y + tp[a_:b_][c].min(), o.y + bt[a_:b_][c].max()
                if not (y1i + 4 <= bx[1] or bx[3] + 4 <= y0i): return False
            return True

        rows = [o for o in txt if not getattr(o, "eh_prefixo", False)]      # prefixo ('to') não recebe emblema
        for e in sorted(rows, key=lambda e: (e.estilo == "serif", -(Wb - e.w))):
            sz = min(150, max(70, 0.73 * e.tam))          # do tamanho das maiúsculas da linha
            if Wb - (e.w + getattr(e, "pw", 0.0)) < sz + GAP: continue
            dx = -(sz + GAP) / 2 if tipo != "bloco" else 0.0
            cx, cy, bx = caixa(e, sz, dx)
            if livre(e, bx):
                if dx:
                    for o in (e, getattr(e, "prefixo", None)):
                        if o is not None: o.x_esq += dx; o.ext = (o.ext[0] + dx, o.ext[1], o.ext[2] + dx, o.ext[3])
                ic.larg, ic.cx, ic.cy = int(sz), cx, cy
                ic._preso = True
                return
        # sem vão: com a chave em 2+ linhas, uma linha de chave abre espaço ("Buy a 🏠" / "Home?"); com a chave numa
        # linha só ela não encolhe (deixaria de ser a maior) e quem abre espaço é a linha de apoio
        # vizinha (bold antes de light). O emblema tem a altura das maiúsculas da linha (já encolhida) e as linhas
        # reempilham: sem vão em cima da linha que encolheu.
        chaves = [o for o in rows if o.estilo == "serif"]
        apoio = [o for o in rows if o.estilo != "serif"]
        e = max(rows, key=lambda e: (e.estilo == "serif", e.tam))
        if tipo == "bloco" and len(chaves) == 1 and apoio:     # pilha centrada: a chave abre espaço
            ch = chaves[0]
            sz_ch = min(150, max(70, 0.73 * ch.tam))
            k_ch = (Wb - GAP - sz_ch) / max(1, ch.w)
            if k_ch < 0.85 or ch.tam * k_ch < max(o.tam for o in apoio):
                e = min(apoio, key=lambda o: (o.estilo == "light", abs(o.y - ch.y)))
        tam0, w0, pw = e.tam, e.w, getattr(e, "pw", 0.0)
        if tipo != "bloco" and e.estilo == "serif":
            # pilha: o _montar já reservou ~172 px à direita do bloco para o emblema -> a chave NÃO encolhe; o emblema
            # entra no fim dela, nesse espaço (encolhida, ficaria menor que a linha de apoio)
            sz = max(70, min(150, 0.73 * e.tam))
            if e.x_esq + e.w + GAP + sz <= G.SZ_DIR:
                ic.larg = int(sz)
                ic.cx, ic.cy = e.x_esq + e.w + GAP + sz / 2, e.y - 0.365 * e.tam
                ic._preso = True
                return
        k = max(0.6, min(1.0, (Wb - GAP - pw) / max(1.0, w0 + 0.73 * tam0)))   # linha + emblema = largura do bloco
        e.tam *= k; e.w *= k
        sz = max(70, min(150, 0.73 * e.tam))
        if tipo != "bloco":
            e.x_esq = x0 + pw
            if getattr(e, "prefixo", None) is not None:
                e.prefixo.x_esq = x0; self._ext(e.prefixo)
        self._ext(e)
        if e.estilo == "serif":                        # a chave encolheu pelo emblema: nenhuma linha de apoio fica maior
            xc = (x0 + x1) / 2                         # que ela
            for o in rows:
                if o is e or o.estilo == "serif" or o.tam <= e.tam: continue
                f = e.tam / o.tam; o.tam = e.tam; o.w *= f
                if tipo != "bloco": o.x_esq = xc - o.w / 2
                self._ext(o)
        self._reempilhar(txt, tipo)
        ic.larg = int(sz)
        ic.cx, ic.cy = e.x_esq + e.w + GAP + sz / 2, e.y - 0.365 * e.tam
        ic._preso = True

    def _consolidar_trocas(self):
        """troca seca de câmera (punch ou lado instantâneo) a 1-4 quadros DEPOIS de outro evento (corte, borda de cena
        ou outra troca) vai para esse evento: uma troca só, sem 1-4 quadros num enquadramento intermediário
        (ex.: volta do B-roll em 4,85 + punch do letreiro em 4,902). Trocas dentro dos movimentos do destaque
        ficam (a janela ali é interpolada)."""
        cam, R, lim = self.R.cam, self.R, 4.5 * QF
        em_trav = lambda t: any(tv[0] - 1e-3 <= t <= tv[1] for tv in cam.travessias)
        ancoras = sorted(set(cam.cortes[1:-1]) | {c.t0 for c in R.cenas} | {c.t1 for c in R.cenas})
        trocas = sorted([(tp, 0, (tp, f)) for tp, f in cam.punches] +
                        [(ld[0], 1, ld) for ld in cam.lados if ld[1] - ld[0] < 0.01])
        punches, lados = [], []
        for t, tipo, x in trocas:
            ant = [a for a in ancoras if 0 < t - a <= lim]
            novo = t if em_trav(t) or not ant else max(ant)
            if tipo == 0:                              # a troca mais nova manda no instante
                punches = [p for p in punches if abs(p[0] - novo) > 1e-6] + [(novo, x[1])]
            else:
                lados = [l for l in lados if abs(l[0] - novo) > 1e-6] + [(novo, novo + 1e-3) + tuple(x[2:])]
            ancoras = sorted(ancoras + [novo])
        cam.punches = sorted(punches)
        cam.lados = sorted([ld for ld in cam.lados if ld[1] - ld[0] >= 0.01] + lados)

    def _contraste_destaque(self, rq):
        """corte colado num movimento do destaque precisa trocar de enquadramento, senão o rosto pula parado.
        Ida saindo de um corte: o plano novo abre diferente do anterior. Volta pousando antes de um corte: o pouso é o
        enquadramento de antes do destaque, trocado se o plano seguinte abrir igual."""
        cam = self.R.cam
        a0, b0 = rq["chicote_ini"], rq["mv_volta"][0]

        def igual(c):
            z0, z1 = cam.zoom(c - QF), cam.zoom(c + 1e-3)
            return abs(z1 / z0 - 1) < 0.12 and abs(cam.o_de(c + 1e-3) - cam.o_de(c - QF)) < 0.1

        ca, cb = rq.get("corte_ida"), rq.get("corte_volta")
        if ca is not None and igual(ca):
            cam.fator_plano[cam.plano_de(ca + 1e-3)] = 1.0 if cam.zoom(ca - QF) / cam.zb > 1.15 else 1.30
        kb = cam.plano_de(b0)
        f = cam.fator(a0 - 1e-3)[0] if cam.plano_de(a0 - 1e-3) == kb else cam.fator_plano[kb]
        if cb is not None:
            f_prox = cam.fator(cb + 1e-3)[0]
            if abs(f - f_prox) < 0.12 and abs(cam.o_de(cb + 1e-3) - 0.5) < 0.1:
                f = 1.30 if f_prox < 1.15 else 1.0
        novo = rq["mv_volta"][:2] + (f,) + rq["mv_volta"][3:]
        cam.moves = sorted(novo if mv is rq["mv_volta"] else mv for mv in cam.moves)
        rq["mv_volta"] = novo
        for c in (ca, cb):
            if c is not None and igual(c): print(f"AVISO destaque: corte {c:.2f}s sem troca de enquadramento")

    def _encostar_cenas(self):
        """tela cheia nunca deixa 1-4 quadros de outro take antes/depois (regra frame-sobrando-tela-cheia): começo até
        4 quadros DEPOIS de um corte volta para o corte; fim até 4 quadros ANTES de um corte vai até o corte (os tempos
        do roteiro têm 2 casas e caem 1 quadro depois do corte). Transições e cena colada andam juntas."""
        R, cs = self.R, self.R.cam.cortes[1:-1]

        def mover(x, t0):
            if isinstance(x, C.Transicao):
                x.t1 = t0 + x.D / B.FPS
                x.dir = os.path.join(B.pasta(self.n), f"trans_{int(round(t0 * B.FPS)):05d}")
            x.t0 = t0
        for c in [x for x in R.cenas if not isinstance(x, C.Transicao)]:
            k = next((k for k in cs if 1e-6 < c.t0 - k <= 4.5 * QF), None)
            if k is not None:
                for x in [x for x in R.cenas if isinstance(x, C.Transicao) and abs(x.t0 - c.t0) < 1e-6]: mover(x, k)
                c.t0 = k
            k = next((k for k in cs if 1e-6 < k - c.t1 <= 4.5 * QF), None)
            if k is not None:
                for x in [x for x in R.cenas if x is not c and abs(x.t0 - c.t1) < 1e-6]: mover(x, k)
                c.t1 = k

    def fim(self):
        R = self.R
        dur = B.n_quadros(self.n) / B.FPS
        self._encostar_cenas()
        for rq in self.reqs:                           # letreiro comum não nasce no meio de um chicote: entra no pouso
            if rq.get("cam_fixa"): continue
            for (ca, cb) in self.chicotes:
                if ca - 1e-6 <= rq["t_ini"] < cb - 0.3 * (cb - ca):
                    rq["t_ini"] = cb - 0.3 * (cb - ca)
        reqs = sorted(self.reqs, key=lambda r: r["t_ini"])
        for k, rq in enumerate(reqs):                  # cada letreiro fica até o próximo (máx. 1,5 s depois da fala)
            prox = reqs[k + 1]["t_ini"] - QF if k + 1 < len(reqs) else dur
            if k + 1 < len(reqs) and reqs[k + 1].get("chicote_ini") is not None:
                nx = reqs[k + 1]                       # sai junto com a arrancada do movimento (sem quadro morto antes);
                lim = nx["chicote_ini"] + 0.35 * nx["chicote_D"]           # se a ida sai de um corte, sai no corte
                prox = min(prox, nx["corte_ida"] if nx.get("corte_ida") is not None else lim)
            rq["fim"] = rq["t_fim"] if rq["t_fim"] is not None else min(rq["t_fala"] + 1.5, prox)
            for c in R.cenas:
                if rq["t_ini"] < c.t0 < rq["fim"]: rq["fim"] = c.t0
        ult = None                                     # tipologia: troca de tipo como no edit-falando
        for rq in reqs:
            if self.texto_no_fundo:                    # blusa rosa: azul e branco não leem em cima dela ->
                rq["tipo"] = "bloco"                   # todo letreiro vira bloco lateral sobre o jardim, com a
            elif rq["tipo"] is None:                   # câmera jogando o rosto para o outro lado
                ls = rq["linhas"]
                # o nome do produto não vai para o bloco lateral: na coluna estreita ele quebra em 'Living / Benefits'
                # -> pilha, com o produto numa linha só
                prod = any(self._produto(l[1]) for l in ls)
                cabe = (len(self._curtas(ls)) <= 5 and all(len(l[1]) <= 15 for l in ls if l[2] == "serif")
                        and not prod)
                if len(ls) == 1 and len(ls[0][1].split()) <= 3: tp = "forte"
                elif cabe: tp = "bloco"
                else: tp = "pilha"
                if tp == "bloco" and ult == "bloco" and rq is not reqs[0]:
                    tp = "pilha" if len(ls) > 1 else "forte"
                if tp == "forte" and len(ls[0][5]) > 1 and G.medir(ls[0][1], ls[0][2], 150)[0] > self.W_PILHA + 60:
                    duas = self._partir2(ls[0])        # frase comprida de borda a borda -> 2 linhas centradas
                    if duas: rq["linhas"], tp = duas, "pilha"
                if tp == "pilha":
                    ls = rq["linhas"] = self._partir_longas(rq["linhas"], W=640 if rq["icone"] is not None else None)
                    # não cabe sob o queixo: bloco lateral (coluna alta ao lado do rosto); até 8 linhas
                    if len(self._curtas(ls)) <= 8 and self._pilha_alta(rq, ls) and not prod: tp = "bloco"
                rq["tipo"] = tp
            ult = rq["tipo"]
        o_atual, prev_fim, prev_rq = 0.5, 0.0, None    # câmera: rosto para o lado oposto ao bloco (o=0.70/0.30)
        for rq in reqs:
            if rq.get("cam_fixa"):                     # destaque: a câmera já foi marcada (chicote ida e volta)
                o_atual, prev_fim, prev_rq = 0.5, rq["fim"], rq
                continue
            bloco = rq["tipo"] == "bloco"
            if bloco and rq["lado"] is None:
                rq["lado"] = "esq" if self.k_lado % 2 == 0 else "dir"; self.k_lado += 1
            o = (0.78 if rq["lado"] == "esq" else 0.22) if bloco else 0.5
            ini = rq["t_ini"]
            # início do plano atual: corte, punch ou volta de cena (aí a troca pode ser seca, sem o espectador ver)
            ps = max([c for c in R.cam.cortes if c <= ini + 1e-6] + [p_[0] for p_ in R.cam.punches if p_[0] <= ini]
                     + [c.t1 for c in R.cenas if c.t1 <= ini + 1e-6])
            precisa_zoom = bloco and R.cam.zoom(ini) < 1.42
            if abs(o - o_atual) > 1e-3 or precisa_zoom:
                a, b = max(ini - 0.85, prev_fim, ps), ini - 0.05
                if b - a >= 0.45 and prev_fim <= a:    # pan 'io' com o quadro livre (letreiro anterior já saiu)
                    if abs(o - o_atual) > 1e-3: R.cam.lados = sorted(R.cam.lados + [(a, b, o)])
                    if precisa_zoom: R.cam.moves = sorted(R.cam.moves + [(a, b - a, 1.50 / R.cam.zb)])
                else:                                  # sem tempo: troca seca (vira um punch, padrão jump cut)
                    ti = max(prev_fim, ps)
                    if prev_rq is not None and ps < prev_fim <= ps + 0.5:
                        # o letreiro anterior passa do corte e a troca vem 2-4 quadros depois dele (o quadro
                        # piscaria em 2 enquadramentos): a troca vai PARA o corte e o letreiro sai nele
                        prev_rq["fim"] = ti = ps
                    if abs(o - o_atual) > 1e-3: R.cam.lados = sorted(R.cam.lados + [(ti, ti + 1e-3, o)])
                    if precisa_zoom: self.punch(ti, 1.50 / R.cam.zb)
                o_atual = o
            prev_fim, prev_rq = rq["fim"], rq
        self._consolidar_trocas()
        for rq in reqs:                                # destaque: todo corte vizinho dos movimentos troca de enquadramento
            if rq.get("cam_fixa"): self._contraste_destaque(rq)
        for rq in reqs:
            R.elementos += self._montar(rq)
        if self.alertas > 1: print(f"AVISO: {self.alertas} destaques vermelhos (máximo 1 por vídeo)")
        N_Q = B.n_quadros(self.n)
        R.efeitos.append(lambda img, t: img * max(0.0, min(1.0, (N_Q - 1 - t * B.FPS) / 8)))
        return finalizar(R)
