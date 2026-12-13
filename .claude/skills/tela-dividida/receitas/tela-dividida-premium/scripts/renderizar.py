#!/usr/bin/env python3
"""Render final: divide em pedaços paralelos, confere a contagem de quadros, junta, põe grão e o áudio.

Uso: python3 renderizar.py --projeto DIR [--pedacos 6] [--nome v1]
Precisa de DIR/out/mix.wav (scripts/mix.py). Saída: DIR/out/<nome>.mp4 (1080x1920, -14 LUFS já no mix).
Referência: 33 s com borrão forte levaram ~30 min em 6 pedaços num M1 Pro (8 núcleos).
"""
import argparse, json, os, subprocess, sys, re
AQUI = os.path.dirname(os.path.abspath(__file__))

def quadros(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-map', '0:v', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'frame=\s*(\d+)', r); return int(m[-1]) if m else 0

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--projeto', required=True)
    ap.add_argument('--pedacos', type=int, default=max(2, min(8, (os.cpu_count() or 4) - 2))); ap.add_argument('--nome', default='video')
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto)); pj = json.load(open(os.path.join(P, 'dados/projeto.json')))
    dur, fps, n = pj['dur'], pj['fps'], pj['quadros']
    seg = os.path.join(P, 'out', 'seg_' + a.nome); os.makedirs(seg, exist_ok=True)
    cortes = [round(dur * i / a.pedacos * fps) / fps for i in range(a.pedacos + 1)]
    procs = [subprocess.Popen(['node', os.path.join(AQUI, 'render.mjs'), '--projeto', P, '--from', str(cortes[i]), '--to', str(cortes[i + 1]), '--out', os.path.join(seg, f's{i}.mp4')],
                              stdout=open(os.path.join(seg, f's{i}.log'), 'w'), stderr=subprocess.STDOUT) for i in range(a.pedacos)]
    for p in procs: p.wait()
    tot = sum(quadros(os.path.join(seg, f's{i}.mp4')) for i in range(a.pedacos))
    print(f'{tot} quadros (esperado {n})')
    if tot != n: sys.exit('contagem de quadros não bate: confira os logs em ' + seg)
    open(os.path.join(seg, 'lista.txt'), 'w').write(''.join(f"file 's{i}.mp4'\n" for i in range(a.pedacos)))
    bruto = os.path.join(seg, 'bruto.mp4'); final = os.path.join(P, 'out', a.nome + '.mp4')
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(seg, 'lista.txt'), '-c', 'copy', bruto], check=True)
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', bruto, '-i', os.path.join(P, 'out/mix.wav'), '-filter:v', 'noise=c0s=4:c0f=t:allf=t',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-maxrate', '24M', '-bufsize', '48M', '-pix_fmt', 'yuv420p',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                    '-movflags', '+faststart', '-t', str(dur), final], check=True)
    print('pronto:', final)

if __name__ == '__main__':
    main()
