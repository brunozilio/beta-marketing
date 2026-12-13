# Acha os cortes do bruto e confirma o QUADRO EXATO de cada um com o mesmo leitor do render. -> cortes.json
#   python <skill>/motor/detectar_cortes.py [limiar=10]
# Por que confirmar: o tempo do scdet arredondado ou o salto rapido do ffmpeg erram 1 quadro em parte dos cortes,
# e a camera trocava de enquadramento 1 quadro antes da imagem (flick). Aqui o quadro e medido, nao calculado.
import sys, re, json, subprocess
import numpy as np
import config

def main():
    lim = sys.argv[1] if len(sys.argv) > 1 else '10'
    v = config.info_video(); fps = float(v['fps'])
    r = subprocess.run([config.FF, '-hide_banner', '-i', config.SRC, '-an', '-vf',
                        f'scale=480:-2,scdet=threshold={lim},metadata=print:file=-', '-f', 'null', '-'],
                       capture_output=True, text=True)
    tempos = [float(x) for x in re.findall(r'lavfi\.scd\.time=([\d.]+)', r.stdout + r.stderr)]
    import render                                   # leitor exato (ler)
    quadros = []
    for t in tempos:
        nc = int(round(t * fps)); n0 = max(1, nc - 4)
        fr = [f.astype(np.float32).mean(axis=2)[::8, ::8] for f in render.ler(n0 - 1, 9)]
        d = [np.abs(fr[i] - fr[i - 1]).mean() for i in range(1, len(fr))]
        q = n0 + int(np.argmax(d))
        if not quadros or q - quadros[-1] > 6: quadros.append(q)
    json.dump({'quadros': quadros, 'fps': str(v['fps']), 'limiar': lim}, open(config.caminho('cortes.json'), 'w'), indent=1)
    print(f'{len(quadros)} cortes:', ', '.join(f'{q} ({q / fps:.2f}s)' for q in quadros))

if __name__ == '__main__':
    main()
