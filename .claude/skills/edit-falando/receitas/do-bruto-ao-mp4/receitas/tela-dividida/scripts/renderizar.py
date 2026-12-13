#!/usr/bin/env python3
"""Render final: divide em pedaços paralelos, confere a contagem de quadros, junta, põe grão e o áudio.

Uso: td render --projeto DIR [--nome v1] [--pedacos N]
Precisa de DIR/out/mix.wav (td mix). Saída: DIR/out/<nome>.mp4 (1080x1920, H.264, -14 LUFS já no mix).
Pedaços: padrão = o que a máquina aguenta (núcleos - 2 e 1 pedaço a cada 3 GB de memória). Cada pedaço é
um Chromium + um FFmpeg. Duas edições renderizando ao mesmo tempo derrubam as duas: uma por vez.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import comum

def memoria_gb():
    try:
        if sys.platform == 'darwin':
            return int(subprocess.run(['sysctl', '-n', 'hw.memsize'], capture_output=True, text=True).stdout) / 2 ** 30
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30
    except Exception:
        return 8

def quadros(f):
    r = subprocess.run([comum.FFMPEG, '-hide_banner', '-i', f, '-map', '0:v', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'frame=\s*(\d+)', r); return int(m[-1]) if m else 0

def main():
    padrao = max(1, min(comum.cpu() - 2, int(memoria_gb() // 3), 6))
    ap = argparse.ArgumentParser(); ap.add_argument('--projeto', required=True)
    ap.add_argument('--pedacos', type=int, default=padrao); ap.add_argument('--nome', default='video')
    ap.add_argument('--sub', type=int, help='força o número de subquadros por quadro')
    a = ap.parse_args()
    P = comum.pasta_projeto(a.projeto); pj = comum.ler_projeto(P)
    comum.checar_plano_json(P)
    if not os.path.exists(os.path.join(P, 'out', 'mix.wav')):
        comum.parar('falta out/mix.wav: rode td mix --projeto ' + P)
    nd = comum.node()
    if not nd:
        comum.parar('Node não encontrado (td verificar)')
    env = dict(os.environ, FFMPEG=comum.FFMPEG)
    nm = comum.pasta_playwright()
    if nm:
        env['TD_NODE_MODULES'] = nm
    if os.path.exists(os.path.join(P, 'cenas.json')):                       # plano com erro não vira 30 min de render
        r = subprocess.run([nd, os.path.join(comum.AQUI, 'render.mjs'), '--projeto', P, '--checar'], env=env, capture_output=True, text=True)
        if r.returncode:
            print((r.stdout + r.stderr).strip(), file=sys.stderr)
            comum.parar('o plano de cenas tem erro (acima): corrija o cenas.json e rode td cenas --projeto ' + P)
    dur, fps, n = pj['dur'], pj['fps'], pj['quadros']
    if pj.get('cabeca_atravessa') and comum.recortes_faltando(P, pj):          # a cabeça atravessa: sem recorte a emenda sairia reta
        if pj.get('modo') == 'premium' and pj.get('recorte_metodo') != 'leve':
            comum.parar('falta o recorte da cabeça (cut/): rode td recorte --projeto ' + P + ' (ou --leve, sem SAM)')
        print('falta o recorte da cabeça: rodando o recorte leve antes do render')
        if subprocess.run([sys.executable, os.path.join(comum.AQUI, 'recorte.py'), '--projeto', P]).returncode:
            comum.parar('o recorte leve falhou (veja acima)')
        pj = comum.ler_projeto(P)
    seg = os.path.join(P, 'out', 'seg_' + a.nome); os.makedirs(seg, exist_ok=True)
    k = max(1, min(a.pedacos, n // 15))
    cortes = [round(n * i / k) / fps for i in range(k + 1)]
    print(f'modo {pj.get("modo", "rapido")}: {n} quadros em {k} pedaços paralelos')
    t0 = time.time()
    extra = ['--sub', str(a.sub)] if a.sub else []
    procs = [subprocess.Popen([nd, os.path.join(comum.AQUI, 'render.mjs'), '--projeto', P, '--from', f'{cortes[i]:.6f}', '--to', f'{cortes[i + 1]:.6f}', '--out', os.path.join(seg, f's{i}.mp4')] + extra,
                              stdout=open(os.path.join(seg, f's{i}.log'), 'w'), stderr=subprocess.STDOUT, env=env) for i in range(k)]
    for p in procs:
        p.wait()
    t_quadros = time.time() - t0
    tot = sum(quadros(os.path.join(seg, f's{i}.mp4')) for i in range(k))
    print(f'{tot} quadros (esperado {n}) em {t_quadros:.0f} s')
    if tot != n:
        comum.parar('contagem de quadros não bate: confira os logs em ' + seg)
    open(os.path.join(seg, 'lista.txt'), 'w').write(''.join(f"file 's{i}.mp4'\n" for i in range(k)))
    bruto = os.path.join(seg, 'bruto.mp4'); final = os.path.join(P, 'out', a.nome + '.mp4')
    t1 = time.time()
    subprocess.run([comum.FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(seg, 'lista.txt'), '-c', 'copy', bruto], check=True)
    subprocess.run([comum.FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-i', bruto, '-i', os.path.join(P, 'out/mix.wav'), '-filter:v', 'noise=c0s=4:c0f=t:allf=t',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow' if pj.get('modo') == 'premium' else 'medium', '-crf', '18', '-maxrate', '24M', '-bufsize', '48M', '-pix_fmt', 'yuv420p',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                    '-movflags', '+faststart', '-t', str(dur), final], check=True)
    t_final = time.time() - t1
    nf = quadros(final)
    pj = comum.ler_projeto(P)
    pj.setdefault('tempos_s', {})[f'render_{a.nome}'] = {'quadros_paralelos_s': round(t_quadros, 1), 'pedacos': k, 'juntar_e_codificar_s': round(t_final, 1)}
    comum.gravar_projeto(P, pj)
    print(f'pronto: {final} ({nf} quadros; quadros {t_quadros:.0f} s + final {t_final:.0f} s)')
    if nf != n:
        comum.avisar(f'o arquivo final tem {nf} quadros, esperado {n}')

if __name__ == '__main__':
    main()
