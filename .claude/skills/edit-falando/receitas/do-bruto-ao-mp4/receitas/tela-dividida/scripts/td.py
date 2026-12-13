#!/usr/bin/env python3
"""Comando único da tela dividida. Use pelo lançador `td` (ele escolhe o Python certo).

  td verificar [--modo premium]                 confere a instalação
  td perfil [--arroba @x] [--nome "Nome"] [--destaque "#6383EA"] [--acento "#FF5A1F"]
            [--tela-cheia abaixo|igual] [--faixa 1340,1480] [--hud sim|nao]
  td cortar --video bruto.mp4 --sugerir         lista pausas e frases para decidir o corte
  td cortar --video bruto.mp4 --manter "0-5.3,7.4-12" --saida cortado.mp4
  td novo --video cortado.mp4 --projeto PASTA [--modo rapido|premium] [--termos "Marca,Nome"] [--inicio S] [--fim S]
  td cenas --esboco --projeto PASTA             escreve cenas.json com uma cena por frase (preencha tipo e dados)
  td cenas --campos [tipo]                      campos de cada tipo de cena, com exemplo
  td sortear --projeto PASTA [--estilo id]      sorteia estilo, fio, transição e a variante de cada cena (lê o cenas.json)
  td cenas --projeto PASTA                      confere o plano e mostra o resumo
  td historico | td trilha PASTA <id-da-trilha>
  td recorte --projeto PASTA [--leve] [--mic "x0,y0,x1,y1"] [--modelo l|b+]   recorte da cabeça (rápido: MediaPipe; premium: SAM 2.1)
  td stills --projeto PASTA --t 0.5,2,4.1 [--folha]   ou --cada 0.6 --folha
  td capturar-site --url https://... --saida PASTA/assets/site.png
  td mix --projeto PASTA [--trilha arquivo.wav] [--sem-trilha]
  td render --projeto PASTA --nome v1 [--pedacos 2]
  td folha --video PASTA/out/v1.mp4 [--cada 1.4] [--detalhe]
  td galeria --projeto PASTA --saida galeria.jpg [--estilos todos]   uma foto de cada variante em cada estilo (para conferir estilo novo)
"""
import os
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comum  # noqa: E402

PY = {
    'verificar': 'verificar.py', 'perfil': 'perfil.py', 'cortar': 'cortar.py', 'novo': 'novo_projeto.py',
    'sortear': 'sortear_estilo.py', 'recorte': 'recorte.py', 'mix': 'mix.py', 'render': 'renderizar.py',
    'folha': 'folha.py', 'stills': 'stills.py', 'cenas': 'cenas.py', 'galeria': 'galeria.py',
}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'ajuda'):
        print(__doc__)
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'historico':
        cmd, args = 'sortear', ['--historico']
    elif cmd == 'trilha':
        cmd, args = 'sortear', ['--registrar-trilha'] + args
    t0 = time.time()
    if cmd not in ('verificar', 'cortar', 'folha', 'capturar-site'):
        comum.exigir_assets()
    if cmd == 'capturar-site':
        nd = comum.node()
        if not nd:
            comum.parar('Node não encontrado (td verificar)')
        env = dict(os.environ)
        nm = comum.pasta_playwright()
        if nm:
            env['TD_NODE_MODULES'] = nm
        r = subprocess.run([nd, os.path.join(AQUI, 'capturar_site.mjs')] + args, env=env).returncode
    elif cmd in PY:
        r = subprocess.run([sys.executable, os.path.join(AQUI, PY[cmd])] + args).returncode
    else:
        comum.parar(f'comando desconhecido: {cmd}\n{__doc__}')
    print(f'[td {cmd}: {time.time() - t0:.1f} s]', file=sys.stderr)
    sys.exit(r)

if __name__ == '__main__':
    main()
