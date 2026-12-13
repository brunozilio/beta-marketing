#!/usr/bin/env python3
"""Cria ou ajusta o perfil de quem publica (vale para todos os vídeos).

Uso: td perfil                                   (mostra o perfil atual; cria a partir do modelo se não existir)
     td perfil --arroba @meuperfil --nome "Meu Nome" [--destaque "#6383EA"] [--texto "#ECF6FB"] [--acento "#FF5A1F"]
     td perfil --acento nenhum                    (volta a usar o acento de cada estilo)
     td perfil --tela-cheia igual                 (legenda parada na mesma altura nas tomadas de tela cheia)
     td perfil --hud nao                          (sem a moldura de gravação)
     td perfil --faixa 1340,1480                  (alturas entre as quais fica a caixa da legenda, sempre abaixo do queixo)
     td perfil --contorno "#RRGGBB"               (contorno fino opcional em volta da cabeça recortada; padrão: nenhum)
"""
import argparse
import json
import os
import re
import comum

HEX = re.compile(r'^#[0-9A-Fa-f]{6}$')

def cor(v):
    if not HEX.match(v):
        comum.parar(f'cor inválida: {v} (use o formato #RRGGBB)')
    return v.upper()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arroba'); ap.add_argument('--nome')
    ap.add_argument('--destaque'); ap.add_argument('--texto'); ap.add_argument('--acento')
    ap.add_argument('--tela-cheia', choices=['abaixo', 'igual'], help='legenda nas tomadas de tela cheia: desce até o fim da faixa (abaixo) ou fica na mesma altura (igual)')
    ap.add_argument('--faixa', help='"topo,base": a caixa da legenda fica entre estas alturas (padrão 1340,1480, a faixa dos reels aprovados; abaixo de 1480 a interface do Reels cobre)')
    ap.add_argument('--contorno', help='cor do contorno fino da cabeça recortada (#RRGGBB) ou "nenhum"')
    ap.add_argument('--hud', choices=['sim', 'nao'], help='moldura de gravação (arroba, tempo com REC, cantoneiras)')
    a = ap.parse_args()
    f = comum.PERFIL_PADRAO
    if os.path.exists(f):
        p = json.load(open(f, encoding='utf-8'))
    else:
        p = json.load(open(os.path.join(comum.SKILL, 'assets', 'perfil-modelo.json'), encoding='utf-8'))
        print(f'perfil novo criado a partir do modelo: {f}')
    p.setdefault('legenda', {})
    if a.arroba:
        p['arroba'] = a.arroba if a.arroba.startswith('@') else '@' + a.arroba
    if a.nome:
        p['nome'] = a.nome
    if a.destaque:
        p['legenda']['destaque'] = cor(a.destaque)
    if a.texto:
        p['legenda']['texto'] = cor(a.texto)
    if a.tela_cheia:
        p['legenda']['tela_cheia'] = a.tela_cheia
    if a.faixa:
        try:
            f0, f1 = [int(v) for v in a.faixa.replace(' ', '').split(',')]
        except ValueError:
            comum.parar('use --faixa topo,base (ex.: 1340,1480)')
        if not (1100 <= f0 < f1 <= 1560 and f1 - f0 >= 90):
            comum.parar('a faixa precisa ficar entre 1100 e 1560, com pelo menos 90 px de altura (ex.: 1340,1480)')
        p['legenda']['faixa'] = [f0, f1]
    for velho in ('limite_y', 'limite_y_premium', 'posicao'):                 # campos antigos: a legenda agora vai sempre abaixo do queixo
        p['legenda'].pop(velho, None)
    if a.contorno:
        p['contorno_recorte'] = None if a.contorno.lower() in ('nenhum', 'null', 'none', '') else cor(a.contorno)
    if a.hud:
        p['hud'] = a.hud == 'sim'
    if a.acento:
        p['acento_marca'] = None if a.acento.lower() in ('nenhum', 'null', 'none', '') else cor(a.acento)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    json.dump(p, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    ver = comum.ler_perfil()
    print(json.dumps({k: v for k, v in ver.items() if not k.startswith('_')}, ensure_ascii=False, indent=2))
    print(f'salvo em {f}')

if __name__ == '__main__':
    main()
