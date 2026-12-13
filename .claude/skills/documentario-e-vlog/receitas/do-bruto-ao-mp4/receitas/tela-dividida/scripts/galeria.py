#!/usr/bin/env python3
"""Galeria das variantes: uma foto de cada variante de cena (e dos blocos extras) em cada estilo, numa folha só.

Uso: td galeria --projeto PASTA --saida galeria.jpg [--estilos todos|id,id] [--tela-cheia] [--momentos]

PASTA é qualquer projeto já criado com td novo (a galeria usa a gravação e a fala dele; não mexe em nada lá:
monta uma cópia em PASTA/out/galeria). Cada variante entra com textos no tamanho máximo que o plano aceita,
para ver se algo quebra, sobrepõe ou passa da área do painel. Metade das cenas em campo escuro e metade em
claro (invertendo de um estilo para o outro). --tela-cheia faz a mesma folha com as tomadas de tela cheia
(quadro inteiro, com as linhas da zona segura). --momentos guarda também uma folha por estilo com 3 instantes
de cada variante (entrando, na batida, depois). Serve para conferir um estilo novo antes de liberar.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import numpy as np
import cv2
import comum

D = 3.4                                   # duração de cada cena na galeria
FORTE = 1.8                               # a batida de cada cena, depois do início
INSTANTES = (0.75, FORTE + 0.05, 2.75)    # entrando, na batida, depois (a folha principal usa o último)

# dados de teste no limite do que o plano aceita (tipos.js)
DADOS = {
    'contador-grade-onda': {'tipo': 'numero', 'valor': 1250, 'prefixo': 'R$', 'rotulo': 'Faturamento do mês', 'nota': 'Base de 2026', 'chega': '+1.8'},
    'anel-progresso': {'tipo': 'numero', 'valor': 2.5, 'sufixo': 'x', 'rotulo': 'Mais alcance', 'chega': '+1.8'},
    'dois-retratos-igual': {'tipo': 'comparacao', 'a': 'Com roteiro', 'b': 'Improvisado', 'momento': '+1.8'},
    'duas-ondas-sobrepostas': {'tipo': 'comparacao', 'a': 'Voz original', 'b': 'Voz clonada', 'momento': '+1.8', 'sinal': '≠'},
    'toggle-sem-efeito': {'tipo': 'comparacao', 'a': 'Perfeito', 'b': 'Imperfeito', 'assunto': 'Avatar', 'resultado': 'Retenção', 'momento': '+2.2'},
    'esteira-icones': {'tipo': 'processo', 'etapas': [{'nome': 'Roteiro', 'em': '+0.3'}, {'nome': 'Gravação', 'em': '+0.8'}, {'nome': 'Edição longa', 'em': '+1.3'}, {'nome': 'Publicação', 'em': '+1.8'}]},
    'cartoes-empilhando': {'tipo': 'processo', 'etapas': [{'nome': 'Roteiro', 'em': '+0.4'}, {'nome': 'Gravação', 'em': '+1.1', 'sub': 'no celular mesmo'}, {'nome': 'Publicação', 'em': '+1.8', 'sub': 'três por semana'}]},
    'checklist-acendendo': {'tipo': 'processo', 'titulo': 'Toda semana', 'etapas': [{'nome': 'Roteiro', 'em': '+0.5'}, {'nome': 'Gravação', 'em': '+0.9'}, {'nome': 'Edição longa', 'em': '+1.4'}, {'nome': 'Publicação', 'em': '+1.8'}]},
    'interface-componentes': {'tipo': 'ferramenta', 'nome': 'Editor Avançado', 'acao': 'Exportar', 'digitado': 'corta pausas e repetições', 'momento': '+1.9'},
    'janela-site-rolando': {'tipo': 'ferramenta', 'nome': 'Meu site', 'site': 'assets/site.png', 'dominio': 'exemplo.com.br/servicos'},
    'grade-cartoes-virando': {'tipo': 'ferramenta', 'nome': 'Variações', 'quantos': 12, 'momento': '+1.8'},
    'retrato-meio-tom': {'tipo': 'pessoa', 'rotulo': 'Rastreio do rosto'},
    'recorte-com-moldura': {'tipo': 'pessoa', 'rotulo': 'Rastreio do rosto'},
    'mosaico-de-quadros': {'tipo': 'pessoa', 'destaque': '+1.8'},
    'camadas-3d': {'tipo': 'abstrato', 'texto': '100%', 'palavras': ['Ideia', 'Roteiro', 'Gravação', 'Postagem'], 'momento': '+2.4'},
    'muro-tipografico': {'tipo': 'abstrato', 'texto': '1M', 'palavras': ['Ideia', 'Roteiro', 'Gravação'], 'rotulo': 'Visualizações', 'momento': '+1.8'},
    'implosao-raios': {'tipo': 'abstrato', 'texto': '100%', 'palavras': ['Ideia', 'Vídeo'], 'rotulo': 'Zero ao post', 'momento': '+1.8'},
    'editor-de-curvas': {'tipo': 'abstrato', 'texto': 'Já', 'palavras': ['Ideia', 'Roteiro', 'Vídeo'], 'momento': '+1.2'},
    'mapa-de-calor': {'tipo': 'atencao', 'rotulo': 'Atenção nos segundos', 'momento': '+1.8'},
    'zoom-no-cartao': {'tipo': 'atencao', 'rotulo': 'Atenção nos segundos', 'momento': '+2.0'},
    'colchetes-de-foco': {'tipo': 'atencao', 'rotulo': 'Atenção nos segundos', 'momento': '+1.8'},
    'equalizador': {'tipo': 'extra', 'bloco': 'equalizador', 'rotulo': 'Voz original'},
    'numero-gigante': {'tipo': 'extra', 'bloco': 'numero-gigante', 'texto': '7x', 'rotulo': 'Mais alcance', 'entra': '+1.8'},
    'cta': {'tipo': 'fecho', 'palavra': 'ROTEIRO', 'pergunta': 'Comenta que eu mando', 'digita': '+1.0'},
}

def site_falso(f):
    """Página inventada (só formas) para a janela de site, quando o projeto não tem assets/site.png."""
    h, w = 2400, 1280
    img = np.full((h, w, 3), 250, np.uint8)
    cv2.rectangle(img, (0, 0), (w, 90), (40, 36, 30), -1)
    for i in range(4):
        cv2.rectangle(img, (760 + i * 120, 36), (850 + i * 120, 54), (200, 200, 200), -1)
    cv2.rectangle(img, (0, 90), (w, 760), (230, 120, 70), -1)
    cv2.rectangle(img, (90, 260), (900, 330), (255, 255, 255), -1)
    cv2.rectangle(img, (90, 360), (700, 410), (255, 235, 220), -1)
    cv2.rectangle(img, (90, 480), (380, 560), (40, 36, 30), -1)
    for r in range(3):
        for c in range(3):
            x, y = 90 + c * 380, 860 + r * 480
            cv2.rectangle(img, (x, y), (x + 340, y + 420), (235, 235, 238), -1)
            cv2.rectangle(img, (x, y), (x + 340, y + 220), ((60 + 60 * c) % 255, 140, (200 - 50 * r) % 255), -1)
            cv2.rectangle(img, (x + 24, y + 250), (x + 300, y + 278), (90, 90, 96), -1)
            cv2.rectangle(img, (x + 24, y + 300), (x + 240, y + 320), (170, 170, 176), -1)
    cv2.imwrite(f, img)

def preparar(F, G):
    """Cópia do projeto-fonte só com o que a página lê; quadros por link, fala e voz repetidas para cobrir a galeria."""
    shutil.rmtree(G, ignore_errors=True)
    for d in ('dados', 'scene', 'assets', 'out'):
        os.makedirs(os.path.join(G, d), exist_ok=True)
    os.makedirs(os.path.join(G, 'frames'), exist_ok=True)
    src = os.path.join(F, 'frames', 'av')
    try:
        os.symlink(src, os.path.join(G, 'frames', 'av'))
    except OSError:
        shutil.copytree(src, os.path.join(G, 'frames', 'av'))
    for f in ('index.html', 'nucleo.js', 'blocos.js', 'tipos.js', 'montador.js'):
        shutil.copy(os.path.join(comum.SKILL, 'assets', 'template', 'scene', f), os.path.join(G, 'scene', f))
    open(os.path.join(G, 'scene', 'cenas.js'), 'w').write("'use strict';\n")
    for d in ('fonts', 'icones'):
        shutil.copytree(os.path.join(comum.SKILL, 'assets', d), os.path.join(G, 'assets', d), dirs_exist_ok=True)
    if os.path.exists(os.path.join(F, 'assets', 'site.png')):
        shutil.copy(os.path.join(F, 'assets', 'site.png'), os.path.join(G, 'assets', 'site.png'))
    else:
        site_falso(os.path.join(G, 'assets', 'site.png'))
    pj = comum.ler_projeto(F)
    n = len(DADOS)
    pj.update({'dur': round(n * D, 3), 'modo': 'rapido', 'cabeca_atravessa': False, 'secoes': [], 'telaCheia': [], 'flashes': [], 'rapidos': []})
    json.dump(pj, open(os.path.join(G, 'dados', 'projeto.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    env = open(os.path.join(F, 'dados', 'env.js'), encoding='utf-8').read()
    ev = json.loads(env[env.index('['):env.rindex(']') + 1])
    rep = (ev * (int(n * D * 100 / max(1, len(ev))) + 2))[:int(n * D * 100) + 200]
    open(os.path.join(G, 'dados', 'env.js'), 'w').write('window.ENV=' + json.dumps(rep) + ';\n')
    pal = json.load(open(os.path.join(F, 'dados', 'palavras.json'), encoding='utf-8'))      # a fala repetida: legenda em toda cena
    dur0 = max(1.0, comum.ler_projeto(F)['dur'])
    tl = [{'w': w['w'], 'a': round(w['a'] + k * dur0, 3), 'b': round(w['b'] + k * dur0, 3)} for k in range(int(n * D / dur0) + 2) for w in pal]
    open(os.path.join(G, 'dados', 'palavras.js'), 'w', encoding='utf-8').write('window.PALAVRAS=' + json.dumps([w for w in tl if w['a'] < n * D], ensure_ascii=False) + ';\n')

def plano(k_estilo, cheia):
    cenas = []
    for i, (var, d) in enumerate(DADOS.items()):
        c = dict(d)
        if c['tipo'] not in ('extra', 'fecho'):
            c['variante'] = var
        if i:
            c['de'] = round(i * D, 3)
        c['secao'] = var.split('-')[0][:12]
        if c['tipo'] == 'fecho':
            c['campo'] = ['acento', 'escuro', 'claro'][k_estilo % 3]
        else:
            c['campo'] = ['escuro', 'claro'][(i + k_estilo) % 2]
            if k_estilo % 2:
                c['troca'] = False                       # metade dos estilos mostra o escuro sem a troca para o sec
        if var == 'colchetes-de-foco' and k_estilo % 2:
            c['alvo'], c['texto'] = 'texto', 'Gancho'
        if cheia:
            c['cheia'] = ['+1.0', '+3.0']                # a mesma janela em todas, para a foto cair dentro
        cenas.append(c)
    return {'cenas': cenas}

def miniatura(img, larg, guias):
    h, w = img.shape[:2]
    m = cv2.resize(img, (larg, int(round(larg * h / w))), interpolation=cv2.INTER_AREA)
    if guias:
        for y, cor in ((60, (90, 200, 90)), (1340, (60, 60, 255)), (1480, (60, 60, 255))):
            if y < h:
                yy = int(y * m.shape[0] / h)
                cv2.line(m, (0, yy), (larg, yy), cor, 1)
    return m

def rotulo(img, txt, x, y, esc=0.5, cor=(235, 235, 235)):
    cv2.putText(img, txt, (x, y), cv2.FONT_HERSHEY_SIMPLEX, esc, cor, 1, cv2.LINE_AA)

def folha(celulas, linhas, colunas, saida, titulo):
    """celulas[(linha, coluna)] = imagem; linhas e colunas são os nomes."""
    ex = next(iter(celulas.values()))
    ch, cw = ex.shape[:2]
    L, gap, topo = 230, 6, 64
    W = L + len(colunas) * (cw + gap)
    H = topo + len(linhas) * (ch + gap)
    out = np.full((H, W, 3), 22, np.uint8)
    rotulo(out, titulo, 10, 26, 0.6)
    for j, c in enumerate(colunas):
        rotulo(out, c, L + j * (cw + gap) + 6, 54, 0.55)
    for i, l in enumerate(linhas):
        y = topo + i * (ch + gap)
        rotulo(out, l, 8, y + ch // 2, 0.5)
        for j in range(len(colunas)):
            img = celulas.get((i, j))
            if img is not None:
                x = L + j * (cw + gap)
                out[y:y + img.shape[0], x:x + img.shape[1]] = img
    cv2.imwrite(saida, out, [cv2.IMWRITE_JPEG_QUALITY, 86])
    print('folha:', saida, f'({W}x{H})')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projeto', required=True); ap.add_argument('--saida', required=True)
    ap.add_argument('--estilos', default='todos'); ap.add_argument('--tela-cheia', action='store_true')
    ap.add_argument('--momentos', action='store_true')
    a = ap.parse_args()
    F = comum.pasta_projeto(a.projeto)
    G = os.path.join(F, 'out', 'galeria')
    est_todos = json.load(open(os.path.join(comum.SKILL, 'assets', 'estilos.json'), encoding='utf-8'))
    estilos = est_todos['estilos'] if a.estilos == 'todos' else [e for e in est_todos['estilos'] if e['id'] in a.estilos.split(',')]
    if not estilos:
        comum.parar('nenhum estilo com esse nome')
    nd = comum.node()
    if not nd:
        comum.parar('Node não encontrado (td verificar)')
    envn = dict(os.environ, FFMPEG=comum.FFMPEG)
    nm = comum.pasta_playwright()
    if nm:
        envn['TD_NODE_MODULES'] = nm
    preparar(F, G)
    nomes = list(DADOS)
    t0 = time.time()
    fios, trans = est_todos['fios'], est_todos['transicoes']
    for modo in (['split', 'cheia'] if a.tela_cheia else ['split']):
        cel, cel_mom = {}, {}
        for k, e in enumerate(estilos):
            open(os.path.join(G, 'scene', 'estilo.js'), 'w', encoding='utf-8').write(
                'window.ESTILO = ' + json.dumps({**e, 'fio': fios[k % len(fios)], 'transicao': 'seco'}, ensure_ascii=False) + ';\n')
            json.dump(plano(k, modo == 'cheia'), open(os.path.join(G, 'cenas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            insts = INSTANTES if a.momentos else INSTANTES[-1:]
            ts = [round(i * D + x, 3) for i in range(len(nomes)) for x in insts]
            out = os.path.join(G, 'out', f'{modo}_{e["id"]}')
            shutil.rmtree(out, ignore_errors=True)
            r = subprocess.run([nd, os.path.join(comum.AQUI, 'render.mjs'), '--projeto', G, '--stills', ','.join(map(str, ts)), '--out', out],
                               env=envn, capture_output=True, text=True)
            msgs = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('ERRO', 'AVISO')) and not any(x in l for x in ('tomada(s) de tela cheia', 'tomadas de tela cheia', 'um bloco só', 'mesmo lado', 'coladas'))]
            for l in msgs:
                print(f'[{e["id"]}] {l}')
            if r.returncode not in (0, 4):
                comum.avisar(f'estilo {e["id"]}: a página falhou\n{r.stderr[-800:]}')
            for i in range(len(nomes)):
                for jx, x in enumerate(insts):
                    f = os.path.join(out, 't' + f'{round(i * D + x, 3):.2f}'.zfill(6) + '.png')
                    img = cv2.imread(f)
                    if img is None:
                        continue
                    if modo == 'split':
                        m = miniatura(img[:960], 324, False)
                    else:
                        m = miniatura(img, 216, True)
                    if jx == len(insts) - 1:
                        cel[(i, k)] = m
                    cel_mom[(e['id'], i, jx)] = m
            print(f'estilo {e["id"]} ({modo}): {len(ts)} fotos em {time.time() - t0:.0f} s')
        nome = a.saida if modo == 'split' else os.path.splitext(a.saida)[0] + '_tela_cheia.jpg'
        folha(cel, nomes, [e['id'] for e in estilos], nome,
              'Galeria das variantes ' + ('(painel de cima)' if modo == 'split' else '(tela cheia; verde = y 60, vermelho = zona segura 1340 e 1480)'))
        if a.momentos:
            for e in estilos:
                cm = {(i, jx): cel_mom[(e['id'], i, jx)] for i in range(len(nomes)) for jx in range(len(INSTANTES)) if (e['id'], i, jx) in cel_mom}
                folha(cm, nomes, ['entrando', 'na batida', 'depois'], os.path.join(os.path.dirname(os.path.abspath(nome)), f'galeria_{modo}_{e["id"]}_momentos.jpg'), f'{e["id"]}: 3 instantes')
    print(f'galeria pronta em {time.time() - t0:.0f} s')

if __name__ == '__main__':
    main()
