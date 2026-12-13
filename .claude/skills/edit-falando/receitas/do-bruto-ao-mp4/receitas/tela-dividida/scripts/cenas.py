#!/usr/bin/env python3
"""Plano curto de cenas (cenas.json): esboço, conferência e tabela de campos.

Uso:
  td cenas --esboco --projeto PASTA        escreve PASTA/cenas.json com uma cena por frase da fala ("de" e "_fala" prontos)
  td cenas --projeto PASTA                 confere o plano e mostra o resumo (tempos, variantes, telas cheias, avisos)
  td cenas --campos [tipo]                 mostra os campos de cada tipo de cena (ou de um tipo) com exemplo

O plano é só dados: o tipo de cada cena, onde ela começa, textos curtos, números e a palavra de cada batida.
O montador (assets/template/scene/montador.js) monta tudo com os blocos prontos, nas cores e fontes do estilo sorteado.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import comum

TIPOS_JS = os.path.join(comum.SKILL, 'assets', 'template', 'scene', 'tipos.js')

def tabela():
    txt = open(TIPOS_JS, encoding='utf-8').read()
    return json.loads(txt[txt.index('{'):txt.rindex('}') + 1])

def mostrar_campos(tipo):
    T = tabela()
    def linhas(campos, recuo='  '):
        for k, sp in campos.items():
            lim = []
            if sp.get('obrig'):
                lim.append('obrigatório')
            if sp.get('max'):
                lim.append(f"até {sp['max']} letras")
            if sp.get('palavras'):
                lim.append(f"até {sp['palavras']} palavra(s)")
            if sp.get('opcoes'):
                lim.append(' | '.join(sp['opcoes']))
            print(f"{recuo}{k:<10} {sp['t']:<7} {'; '.join(lim):<34} {sp.get('diz', '')}")
            if isinstance(sp.get('item'), dict):
                linhas(sp['item'], recuo + '    ')
    if not tipo or tipo == 'cena':
        print('CAMPOS DE TODA CENA')
        linhas(T['cena'])
        print()
    for k, t in T['tipos'].items():
        if tipo and tipo != k:
            continue
        print(f"{k.upper()}: {t['quando']}\n  variantes (o sorteio escolhe): {', '.join(t['variantes'])}")
        linhas(t['campos'])
        print('  exemplo: ' + json.dumps(t['exemplo'], ensure_ascii=False) + '\n')
    for k, t in T['extras'].items():
        if tipo and tipo not in (k, 'extra', 'extras', 'fecho'):
            continue
        nota = '; o tipo "fecho" já usa este' if k == 'cta' else ''
        print(f'EXTRA {k}: {t["quando"]}  (tipo "extra" com "bloco": "{k}", ou dentro de "antes"/"depois"{nota})')
        linhas(t['campos'])
        print()
    if tipo and tipo not in T['tipos'] and tipo not in T['extras'] and tipo not in ('cena', 'extra', 'extras', 'fecho'):
        comum.parar(f"tipo desconhecido: {tipo} (use: {', '.join(list(T['tipos']) + list(T['extras']))})")
    print(T['_leia'])

def esboco(P):
    f = os.path.join(P, 'cenas.json')
    if os.path.exists(f):
        comum.parar(f'{f} já existe: edite ele (ou apague para gerar o esboço de novo)')
    pal = json.load(open(os.path.join(P, 'dados', 'palavras.json'), encoding='utf-8'))
    pj = comum.ler_projeto(P)
    segs = []
    for l in open(os.path.join(P, 'frases.txt'), encoding='utf-8'):
        m = re.match(r'\s*([\d.]+)\s+a\s+([\d.]+)\s+(.*)', l)
        if m:
            segs.append([float(m.group(1)), float(m.group(2)), m.group(3).strip()])
    # frase longa (> 6,5 s) vira duas na vírgula mais perto do meio; frase curta (< 1,5 s) junta com a seguinte
    # cada palavra vai para uma frase só: a última que começou até ela
    por_seg = [[] for _ in segs]
    for w in pal:
        k = max([i for i, sg in enumerate(segs) if sg[0] <= w['a'] + 0.05] or [0])
        por_seg[k].append(w)
    partes = []
    for (a, b, t), ws in zip(segs, por_seg):
        if b - a > 6.5 and len(ws) > 6:
            meio = (a + b) / 2
            cands = [i for i, w in enumerate(ws[:-2]) if i >= 2 and re.search(r'[,;:]$', w['w'])] or list(range(2, len(ws) - 2))
            i = min(cands, key=lambda k: abs(ws[k + 1]['a'] - meio))
            partes.append(ws[:i + 1]); partes.append(ws[i + 1:])
        else:
            partes.append(ws)
    juntas = []
    for ws in partes:
        if not ws:
            continue
        if juntas and (ws[-1]['b'] - ws[0]['a'] < 1.5 or juntas[-1][-1]['b'] - juntas[-1][0]['a'] < 1.5):
            juntas[-1] = juntas[-1] + ws
        else:
            juntas.append(ws)
    limpa = lambda s: re.sub(r'^[^\w%]+|[^\w%]+$', '', s)
    cenas = []
    for i, ws in enumerate(juntas):
        c = {'tipo': ''}
        if i:
            c['de'] = ' '.join(limpa(w['w']) for w in ws[:3] if limpa(w['w']))
        c['secao'] = ''
        c['_fala'] = ' '.join(w['w'] for w in ws)
        c['_tempo'] = f"{ws[0]['a']:.2f} a {ws[-1]['b']:.2f} s"
        cenas.append(c)
    doc = {'_leia': 'Plano curto deste vídeo. Em cada cena: tipo (numero, comparacao, processo, ferramenta, pessoa, abstrato, atencao, extra, fecho) '
                    'e os dados do tipo (td cenas --campos TIPO). Campos com _ são só para ler. Junte ou quebre cenas pelo sentido (3 a 6 s cada).',
           'cenas': cenas}
    json.dump(doc, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'esboço com {len(cenas)} cenas em {f} ({pj["dur"]:.1f} s de vídeo):')
    for i, c in enumerate(cenas):
        print(f"  {i + 1:02d}  {c['_tempo']:<16} {c['_fala'][:90]}")
    print('próximo: preencha tipo e dados de cada cena, rode td sortear --projeto PASTA e depois td cenas --projeto PASTA')

def checar(P):
    nd = comum.node()
    if not nd:
        comum.parar('Node não encontrado (td verificar)')
    if not comum.checar_plano_json(P):
        comum.parar(f'falta {os.path.join(P, "cenas.json")}: rode td cenas --esboco --projeto {P}')
    env = dict(os.environ, FFMPEG=comum.FFMPEG)
    nm = comum.pasta_playwright()
    if nm:
        env['TD_NODE_MODULES'] = nm
    r = subprocess.run([nd, os.path.join(comum.AQUI, 'render.mjs'), '--projeto', P, '--checar'], env=env)
    if r.returncode == 4:
        print('corrija o cenas.json e rode td cenas de novo', file=sys.stderr)
    return r.returncode

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projeto'); ap.add_argument('--esboco', action='store_true')
    ap.add_argument('--campos', nargs='?', const='', default=None)
    a = ap.parse_args()
    if a.campos is not None:
        mostrar_campos(a.campos)
        return
    if not a.projeto:
        comum.parar('faltou --projeto PASTA')
    P = comum.pasta_projeto(a.projeto)
    if a.esboco:
        esboco(P)
        return
    sys.exit(checar(P))

if __name__ == '__main__':
    main()
