"""Bases dos 3 shorts, cada corte cravado no waveform (envelope 15 ms + limiar local).

Trecho = (inicio da 1a palavra, inicio da ultima palavra), tempos da live (large-v3).
Regras de borda:
  SAIDA  = 1o ponto em que o envelope cai abaixo do limiar depois do meio da ultima palavra
           (o Whisper marca o fim cedo), estendido ate +50 ms enquanto continuar silencioso.
  ENTRADA = ultimo ponto silencioso antes do ataque da 1a palavra (janela ate +120 ms depois
           do inicio marcado, porque o Whisper as vezes marca adiantado), recuado ate 50 ms
           enquanto continuar silencioso. Sem silencio: menor vale da janela.
  Dentro do trecho: pausa entre palavras >= 0,25 s com vale real => corta (respiro/pausa).
  Tudo e ajustado a quadro inteiro (30 fps): entrada para tras, saida para frente, so se o
  quadro ajustado continuar em silencio; senao, o outro sentido.
REMOVER = trechos tirados a mao depois de olhar o espectrograma (vicio/gaguejo).
Uso (na pasta do projeto): python cortar.py   -> cortes.json + resumo/avisos por short.
"""
import json
import numpy as np
import wav

import os, sys
sys.path.insert(0, wav.D)
import plano_cortes as PL   # <projeto>/plano_cortes.py: PAUSA, REMOVER, SHORTS (ver exemplo/plano_cortes.py)

FPS = getattr(PL, "FPS", 30)
PAUSA = PL.PAUSA            # silencio real do falante (room tone) usado na pausa depois do gancho
REMOVER = list(getattr(PL, "REMOVER", []))   # trechos tirados a mao (vicio, gaguejo, "right?" sobrando)
SHORTS = PL.SHORTS

H = wav.HOP
X = wav.load()
ENV = wav.envelope(X)
PAL = [w for w in wav.palavras() if w[2].lower().strip(",.?!") not in ("uh", "um", "hmm")]
_thr = {}

def thr_em(t):
    k = int(t // 2)
    if k not in _thr:
        piso, fala, _ = wav.limiar(ENV, k * 2 + 1)
        _thr[k] = piso + 0.28 * (fala - piso)
    return _thr[k]

def e(t):
    return ENV[min(max(int(round(t / H)), 0), len(ENV) - 1)]

def runs(t0, t1, folga=0.0):
    """trechos continuos com envelope abaixo do limiar (silencio real) entre t0 e t1."""
    res, ini = [], None
    t = t0
    while t <= t1:
        q = e(t) < thr_em(t) + folga
        if q and ini is None:
            ini = t
        if not q and ini is not None:
            res.append((ini, t)); ini = None
        t += H
    if ini is not None:
        res.append((ini, t1))
    return res

def dentro_de_palavra(a, b):
    """o trecho cai no miolo de alguma palavra (protege palavra fraca)."""
    return any(w[0] + 0.04 < b and a < w[1] - 0.04 and (min(b, w[1]) - max(a, w[0])) > 0.6 * (b - a)
               for w in PAL if w[0] < b + 1 and w[1] > a - 1)

def vizinho(w, passo):
    i = PAL.index(w) + passo
    return PAL[i] if 0 <= i < len(PAL) else None

def saida(w):
    lo = w[0] + 0.6 * (w[1] - w[0])
    nx = vizinho(w, 1)
    hi = w[1] + 0.7 if nx is None else min(w[1] + 0.7, nx[0] + 0.4 * (nx[1] - nx[0]))
    hi = max(hi, lo + 0.05)
    for r0, r1 in runs(lo, hi):
        if r1 - r0 >= 0.10 or r1 >= hi - H:
            return r0 + min(0.04, (r1 - r0) / 2), True
    a, b = int(lo / H), int(hi / H)
    return (a + int(np.argmin(ENV[a:b]))) * H, False

def entrada(w):
    hi = w[0] + 0.15
    pv = vizinho(w, -1)
    lo = w[0] - 0.7 if pv is None else max(w[0] - 0.7, pv[0] + 0.6 * (pv[1] - pv[0]))
    lo = min(lo, hi - 0.05)
    rs = [r for r in runs(lo, hi) if r[1] - r[0] >= 0.06 or r[0] <= lo + H]
    if rs:
        r0, r1 = rs[-1]
        return r1 - min(0.04, (r1 - r0) / 2), True
    a, b = int(lo / H), int(hi / H)
    return (a + int(np.argmin(ENV[a:b]))) * H, False

def quadro(t, sentido):
    fl, ce = np.floor(t * FPS) / FPS, np.ceil(t * FPS) / FPS
    pref, alt = (fl, ce) if sentido == "in" else (ce, fl)
    return pref if e(pref) < thr_em(pref) + 3 else alt

def subtrair(pecas, rem):
    out = []
    for p0, p1 in pecas:
        cur = [(p0, p1)]
        for r0, r1 in rem:
            nxt = []
            for a, b in cur:
                if r1 <= a or r0 >= b:
                    nxt.append((a, b))
                else:
                    if r0 > a: nxt.append((a, r0))
                    if r1 < b: nxt.append((r1, b))
            cur = nxt
        out += [c for c in cur if c[1] - c[0] >= 0.06]
    return out

def montar(tr):
    a, b = tr[:2]
    fix_in, fix_out = (tr[2], tr[3]) if len(tr) == 4 else (None, None)
    ws = [w for w in PAL if a - 0.05 <= w[0] <= b + 0.05]
    avisos = []
    ini, ok = entrada(ws[0])
    if not ok:
        avisos.append(f"entrada no menor vale (sem silencio) antes de '{ws[0][2]}' {ws[0][0]:.2f}")
    fim, ok = saida(ws[-1])
    if not ok:
        avisos.append(f"saida no menor vale (sem silencio) depois de '{ws[-1][2]}' {ws[-1][1]:.2f}")
    # pausas e respiros internos: silencio >= 0,22 s, ou trecho quieto (respiro) >= 0,22 s
    # num buraco entre palavras; deixa 40 ms de folga de cada lado
    rem = []
    rr = []
    for r in runs(ini + 0.05, fim - 0.05):
        if rr and r[0] - rr[-1][1] < 0.04:
            rr[-1] = (rr[-1][0], r[1])
        else:
            rr.append(r)
    for r0, r1 in rr:
        if r1 - r0 >= 0.22:
            rem.append((r0 + 0.06, r1 - 0.04))
    for w1, w2 in zip(ws, ws[1:]):
        if w2[0] - w1[1] >= 0.22:
            for r0, r1 in runs(w1[1], w2[0] + 0.1, folga=10):
                if r1 - r0 >= 0.22 and not dentro_de_palavra(r0, r1):
                    rem.append((r0 + 0.06, r1 - 0.04))
    if fix_in is not None: ini = fix_in
    if fix_out is not None: fim = fix_out
    if ws[0][0] - ini > 0.35:
        avisos.append(f"ENTRADA MUITO ANTES de '{ws[0][2]}' ({ws[0][0] - ini:.2f}s) - pode pegar palavra anterior")
    if fim - ws[-1][1] > 0.6:
        avisos.append(f"SAIDA MUITO DEPOIS de '{ws[-1][2]}' ({fim - ws[-1][1]:.2f}s)")
    pecas = subtrair([(ini, fim)], sorted(rem) + REMOVER)
    res = []
    for p0, p1 in pecas:
        q0 = p0 if (fix_in is not None and abs(p0 - fix_in) < 1e-6) else quadro(p0, "in")
        q1 = p1 if (fix_out is not None and abs(p1 - fix_out) < 1e-6) else quadro(p1, "out")
        res.append([round(q0, 4), round(q1, 4)])
    res = [r for r in res if r[1] - r[0] >= 0.06]
    return res, " ".join(w[2] for w in ws), avisos

def ruido_sem_palavra(pecas):
    """energia de fala sem palavra atribuida (possivel 'ãh', respiro, gaguejo)."""
    achados = []
    for p0, p1 in pecas:
        a, b = int(p0 / H), int(p1 / H)
        run = None
        for i in range(a, b):
            t = i * H
            coberto = any(w[0] - 0.06 <= t <= w[1] + 0.12 for w in PAL if w[0] < p1 + 1 and w[1] > p0 - 1)
            alto = ENV[i] > thr_em(t) + 6
            if alto and not coberto:
                run = t if run is None else run
            else:
                if run is not None and t - run >= 0.10:
                    achados.append((round(run, 2), round(t, 2)))
                run = None
    return achados

def main():
    plano = {}
    for nome, sp in SHORTS.items():
        hook, cont, txt, avisos = [], [], {"hook": [], "conteudo": []}, []
        for parte, lista in (("hook", hook), ("conteudo", cont)):
            for tr in sp[parte]:
                s, t, av = montar(tr)
                lista += s; txt[parte].append(t); avisos += av
        d = lambda L: sum(b - a for a, b in L)
        p = round(round((PAUSA[1] - PAUSA[0]) * FPS) / FPS, 4)
        pausa = [[round(np.floor(PAUSA[0] * FPS) / FPS, 4), round(np.floor(PAUSA[0] * FPS) / FPS + p, 4)]]
        ruido = ruido_sem_palavra(hook + cont)
        plano[nome] = {"hook": hook, "pausa": pausa, "conteudo": cont, "texto": txt,
                       "dur": [round(d(hook), 2), p, round(d(cont), 2), round(d(hook) + p + d(cont), 2)],
                       "avisos": avisos, "energia_sem_palavra": ruido}
        print(f"\n== {nome}: hook {d(hook):.1f}s + pausa {p:.2f}s + conteudo {d(cont):.1f}s = "
              f"{d(hook) + p + d(cont):.1f}s | {len(hook) + len(cont)} pedacos")
        for a in avisos:
            print("  AVISO:", a)
        for r in ruido:
            print("  ENERGIA SEM PALAVRA:", r)
    json.dump(plano, open(wav.D + "/cortes.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    main()
