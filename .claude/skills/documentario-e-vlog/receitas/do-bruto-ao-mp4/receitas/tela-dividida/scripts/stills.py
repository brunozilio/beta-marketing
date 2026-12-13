#!/usr/bin/env python3
"""Quadros soltos para revisar antes do render (segundos, não 30 minutos).

Uso: td stills --projeto PASTA --t 0.5,2,4.1 [--folha] [--saida PASTA/out/stills]
     td stills --projeto PASTA --cada 1.4 --folha          (um quadro a cada 1,4 s do vídeo inteiro)
"""
import argparse
import os
import shutil
import subprocess
import sys
import comum

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projeto', required=True); ap.add_argument('--t'); ap.add_argument('--cada', type=float)
    ap.add_argument('--folha', action='store_true'); ap.add_argument('--saida')
    a = ap.parse_args()
    P = comum.pasta_projeto(a.projeto); pj = comum.ler_projeto(P)
    comum.checar_plano_json(P)
    if a.cada:
        ts, t = [], 0.1
        while t < pj['dur']:
            ts.append(round(t, 2)); t += a.cada
    elif a.t:
        ts = [float(x) for x in a.t.split(',') if x.strip()]
    else:
        comum.parar('use --t 0.5,2,... ou --cada 1.4')
    if pj.get('cabeca_atravessa') and comum.recortes_faltando(P, pj):
        comum.avisar('o recorte da cabeça ainda não foi feito (td recorte --projeto ' + P + '): nos stills a cabeça aparece cortada na emenda')
    out = a.saida or os.path.join(P, 'out', 'stills')
    shutil.rmtree(out, ignore_errors=True)
    nd = comum.node()
    if not nd:
        comum.parar('Node não encontrado (td verificar)')
    env = dict(os.environ, FFMPEG=comum.FFMPEG)
    nm = comum.pasta_playwright()
    if nm:
        env['TD_NODE_MODULES'] = nm
    r = subprocess.run([nd, os.path.join(comum.AQUI, 'render.mjs'), '--projeto', P, '--stills', ','.join(str(x) for x in ts), '--out', out], env=env)
    if r.returncode:
        comum.avisar('a página ou o plano tem erro (veja acima): corrija o cenas.json antes do render')
    print(f'{len(ts)} quadros em {out}')
    if a.folha:
        subprocess.run([sys.executable, os.path.join(comum.AQUI, 'folha.py'), '--pasta', out])
    sys.exit(r.returncode)

if __name__ == '__main__':
    main()
