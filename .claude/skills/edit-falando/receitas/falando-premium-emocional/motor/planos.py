# Resumo dos planos para escrever o roteiro (rode de dentro do projeto):
#   python <skill>/motor/planos.py
# -> cada plano: tempo exato do corte (M.CORTES), aberto/fechado, posicao/tamanho do rosto, e as falas dentro dele.
import json
import numpy as np
import config
import motor as M

def main():
    d = json.load(open(config.caminho('faces.json')))
    fs = [f for f in d['faces'] if f['cx'] is not None]
    tr = json.load(open(config.caminho('transcricao.json'), encoding='utf-8'))
    pal = [(w['ini'], w['p']) for s in tr for w in s['palavras']]
    print(f'duracao {M.N_QUADROS / M.FPS:.3f}s  fps {float(M.FPS):.3f}  fonte {M.SW}x{M.SH}')
    for k in range(len(M.CORTES) - 1):
        a, b = M.CORTES[k], M.CORTES[k + 1]
        qa, qb = int(round(a * M.FPS)), int(round(b * M.FPS))
        ws = [f['w'] for f in fs if qa <= f['i'] < qb]; xs = [f['cx'] for f in fs if qa <= f['i'] < qb]
        w = float(np.median(ws)) if ws else 0; x = float(np.median(xs)) if xs else 0
        tipo = 'FECHADO' if w / M.SH > 0.38 else 'aberto'
        fala = ' '.join(f'{p}@{t:.2f}' for t, p in pal if a - 0.05 <= t < b - 0.05)
        print(f'\nS{k:<2} {a:8.3f} - {b:8.3f}  ({b - a:4.1f}s)  {tipo:7}  rosto x={x / M.SW:.2f} w={w / M.SH:.2f}')
        print('    ' + fala)

if __name__ == '__main__':
    main()
