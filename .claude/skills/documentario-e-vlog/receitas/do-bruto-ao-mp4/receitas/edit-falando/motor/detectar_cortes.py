# Acha os cortes do video e confirma o QUADRO EXATO de cada um com o mesmo leitor do render. -> cortes.json
#   python <skill>/motor/detectar_cortes.py [limiar=10]
# Por que confirmar: o tempo do scdet arredondado ou o salto rapido do ffmpeg erram 1 quadro em parte dos cortes,
# e a camera trocava de enquadramento 1 quadro antes da imagem (flick). Aqui o quadro e medido, nao calculado.
# ENCAIXE DO CORTE: se o cortar.py gravou src/cortes_do_corte.json ({"quadros": [...]}, quadros do video cortado
# onde cada emenda comeca), essas emendas entram como cortes exatos. O scdet sozinho pega mal jump cut no
# mesmo enquadramento. Em cortes.json, "emendas_do_corte" sao os jump cuts e "cameras" as trocas de camera.
import os, sys, re, json, subprocess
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
        if len(fr) < 2: continue
        d = [np.abs(fr[i] - fr[i - 1]).mean() for i in range(1, len(fr))]
        quadros.append(n0 + int(np.argmax(d)))
    emendas = []
    p = config.caminho('src', 'cortes_do_corte.json')
    if os.path.basename(config.SRC) == 'cortado.mp4' and os.path.exists(p):
        emendas = [int(q) for q in json.load(open(p)).get('quadros', []) if 0 < int(q) < v['quadros']]
    # junta tudo; cortes a menos de 6 quadros viram um so (a emenda do corte, que e exata, ganha)
    todos = sorted(set(emendas) | set(quadros))
    final = []
    for q in todos:
        if final and q - final[-1] <= 6:
            if q in emendas and final[-1] not in emendas: final[-1] = q
            continue
        final.append(q)
    final = [q for q in final if 0 < q < v['quadros']]
    # emenda do corte = jump cut no mesmo enquadramento (L.plano_base alterna o zoom nela para disfarcar);
    # corte que so o scdet viu = troca de camera de verdade (o enquadramento ja muda sozinho)
    cameras = [q for q in final if q not in emendas]
    out = {'quadros': final, 'fps': str(v['fps']), 'limiar': lim, 'emendas_do_corte': emendas, 'cameras': cameras}
    out.update(config.carimbo_fonte())
    json.dump(out, open(config.caminho('cortes.json'), 'w'), indent=1)
    print(f'{len(final)} cortes ({len(emendas)} do corte do bruto):',
          ', '.join(f'{q} ({q / fps:.2f}s)' for q in final) or 'nenhum')

if __name__ == '__main__':
    main()
