# Passo 4 do podcast inteiro: limpeza. Encolhe silencios longos, tira o antes/depois e (opcional) vicios
# e trechos que voce mandar tirar. Nao mexe em video: grava edl.json com o que fica.
#
#   kit py limpar.py [--silencio 1.0] [--respiro 0.45] [--vicios] [--de 00:45] [--ate 58:10]
#                    [--tirar "12:30-13:10"]... [--tirar-arquivo tirar.json]
#
# Podcast respira mais que reels: o padrao so encolhe pausa acima de 1 s, e deixa 0,45 s.
# Nos cortes (cortes.py) a mesma funcao roda apertada (0,45 s -> 0,15 s), como no edit falando.
import argparse, re, json, os
import numpy as np
import comum as C

VICIOS = {'é', 'eh', 'éé', 'ééé', 'hã', 'ã', 'ãh', 'ah', 'ahn', 'hum', 'hm', 'hmm', 'uh', 'um', 'uhm', 'erm', 'er'}

def norm(p):
    return re.sub(r'[^\wà-úÀ-Ú]+', '', p.lower())

def fala_e_palavras():
    masks = np.load(C.caminho('rostos', 'mascaras.npy'))
    fala = C.intervalos(masks.any(axis=0))
    trans = C.ler_json('transcricao.json', []) or []
    palavras = [w for f in trans for w in f['palavras']]
    # a fala vale pela energia; palavra transcrita fora dela (fala baixa) tambem conta
    fala = C.uniao(list(fala) + [(w['ini'], w['fim']) for w in palavras])
    return fala, palavras

def manter(ini, fim, fala, palavras, silencio, respiro, vicios=False, tirar=(), inicio_fica=0.15, fim_fica=0.6):
    """trechos [(a, b)] que ficam entre ini e fim, e a lista do que saiu"""
    sai = []
    falas = [(max(a, ini), min(b, fim)) for a, b in fala if b > ini and a < fim]
    if not falas:
        return [], [{'tipo': 'sem_fala', 'de': ini, 'ate': fim}]
    cauda, ataque = respiro * 0.45, respiro * 0.55
    fica = []
    a0 = max(ini, falas[0][0] - inicio_fica)
    if a0 - ini > 0.05:
        sai.append({'tipo': 'inicio', 'de': round(ini, 2), 'ate': round(a0, 2)})
    cur = [a0, falas[0][1]]
    for a, b in falas[1:]:
        pausa = a - cur[1]
        if pausa > silencio:
            fica.append((cur[0], cur[1] + cauda))
            sai.append({'tipo': 'silencio', 'de': round(cur[1] + cauda, 2), 'ate': round(a - ataque, 2)})
            cur = [a - ataque, b]
        else:
            cur[1] = b
    b_fim = min(fim, cur[1] + fim_fica)
    fica.append((cur[0], b_fim))
    if fim - b_fim > 0.05:
        sai.append({'tipo': 'fim', 'de': round(b_fim, 2), 'ate': round(fim, 2)})
    # vicios isolados (com pausa antes e depois) e trechos mandados tirar
    tira = [(a, b, 'manual', '') for a, b in tirar]
    if vicios:
        for i, w in enumerate(palavras):
            if not (ini <= w['ini'] < fim) or norm(w['p']) not in VICIOS:
                continue
            antes = palavras[i - 1]['fim'] if i > 0 else -1e9
            depois = palavras[i + 1]['ini'] if i + 1 < len(palavras) else 1e9
            if w['ini'] - antes > 0.12 and depois - w['fim'] > 0.12:
                tira.append((w['ini'] - 0.04, w['fim'] + 0.04, 'vicio', w['p']))
    for a, b, tipo, txt in sorted(tira):
        novo = []
        for x, y in fica:
            if b <= x or a >= y:
                novo.append((x, y)); continue
            if a > x:
                novo.append((x, a))
            if b < y:
                novo.append((b, y))
        fica = novo
        sai.append({'tipo': tipo, 'de': round(a, 2), 'ate': round(b, 2), **({'texto': txt} if txt else {})})
    fica = [(round(x, 3), round(y, 3)) for x, y in fica if y - x >= 0.08]
    return fica, sai

def faixas_de(textos):
    out = []
    for t in textos:
        if '-' not in t:
            raise SystemExit(f'--tirar precisa ser inicio-fim (veio "{t}")')
        a, b = t.split('-', 1)
        out.append((C.seg(a), C.seg(b)))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--silencio', type=float, default=1.0)
    ap.add_argument('--respiro', type=float, default=0.45)
    ap.add_argument('--vicios', action='store_true')
    ap.add_argument('--de', default=None, help='comeca aqui (tira o papo antes de comecar)')
    ap.add_argument('--ate', default=None, help='termina aqui')
    ap.add_argument('--tirar', action='append', default=[], help='"mm:ss-mm:ss" trecho que sai')
    ap.add_argument('--tirar-arquivo', default=None, help='json [["12:30", "13:10"], ...]')
    a = ap.parse_args()
    proj = C.precisa('projeto.json', 'ingerir.py')
    C.precisa('falantes.json', 'falantes.py')
    fala, palavras = fala_e_palavras()
    tirar = faixas_de(a.tirar)
    if a.tirar_arquivo:
        tirar += [(C.seg(x), C.seg(y)) for x, y in json.load(open(a.tirar_arquivo, encoding='utf-8'))]
    ini = C.seg(a.de) if a.de else 0.0
    fim = C.seg(a.ate) if a.ate else proj['duracao']
    fica, sai = manter(ini, fim, fala, palavras, a.silencio, a.respiro, a.vicios, tirar)
    dur = sum(b - x for x, b in fica)
    C.gravar_json('edl.json', {'trechos': fica, 'saiu': sai, 'duracao': round(dur, 3),
                               'parametros': {'silencio': a.silencio, 'respiro': a.respiro, 'vicios': a.vicios,
                                              'de': ini, 'ate': fim, 'tirar': tirar}})
    por = {}
    for s in sai:
        por.setdefault(s['tipo'], [0, 0.0])
        por[s['tipo']][0] += 1
        por[s['tipo']][1] += s['ate'] - s['de']
    nomes = {'silencio': 'pausas longas', 'inicio': 'antes de comecar', 'fim': 'depois do fim', 'vicio': 'vicios',
             'manual': 'trechos que voce mandou tirar'}
    print(f'Fica {C.hms(dur)} de {C.hms(proj["duracao"])} ({len(fica)} trechos). Saiu:')
    for k, (n, s) in por.items():
        print(f'  {nomes.get(k, k)}: {n}x, {s:.1f} s')

if __name__ == '__main__':
    main()
