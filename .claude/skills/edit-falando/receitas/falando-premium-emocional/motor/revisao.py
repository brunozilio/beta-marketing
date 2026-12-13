# Revisao final de um video pronto (rode de dentro do projeto):  python <skill>/motor/revisao.py saida/NOME.mp4
# Varre TODOS os quadros e procura:
#   - JUMP: mudanca brusca de imagem fora de um corte previsto (corte de camera ou entrada/saida de tela cheia)
#   - FLICK: duas mudancas bruscas seguidas (1 quadro errado)
#   - quadro duplicado/congelado longo, duracao diferente do bruto, falta de audio
#   - textos fora da safe zone (avisos do roteiro)
import sys, subprocess, io, contextlib
import numpy as np
import config
import motor as M

def diferencas(video):
    w, h = 90, 160
    r = subprocess.run([config.FF, '-v', 'error', '-i', video, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                       capture_output=True)
    q = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.abs(np.diff(q, axis=0)).mean(axis=(1, 2))           # d[i] = mudanca do quadro i para i+1
    d2 = np.abs(q[2:] - q[:-2]).mean(axis=(1, 2))             # d2[i] = quadro i contra i+2
    return q.shape[0], d, d2

def main():
    video = sys.argv[1]
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        import roteiro
    avisos = [l for l in saida.getvalue().splitlines() if 'safe zone' in l]
    import cenas as C
    previstos = set()
    for c in M.CORTES[1:-1]: previstos.add(int(round(c * M.FPS)))
    for cn in C.cenas():
        previstos.add(int(round(cn.t0 * M.FPS))); previstos.add(int(round(cn.t1 * M.FPS)))
    n, d, d2 = diferencas(video)
    # JUMP: mudanca grande e ISOLADA (os vizinhos sao calmos: nao e pan nem texto animado) fora de um corte previsto
    picos = [i + 1 for i in range(1, len(d) - 1) if d[i] > 12 and d[i] > 5 * max(d[i - 1], d[i + 1], 0.8)]
    jumps = [p for p in picos if not any(abs(p - e) <= 1 for e in previstos)]
    # FLICK: o quadro i+1 difere muito dos dois vizinhos, que sao parecidos entre si (1 quadro errado)
    flicks = [i + 1 for i in range(len(d2)) if min(d[i], d[i + 1]) > 8 and d2[i] < 0.35 * min(d[i], d[i + 1])]
    # FLICK no corte: logo depois da troca de plano a imagem muda de novo (1o quadro com o enquadramento errado)
    for p in sorted(previstos):
        if 2 <= p < len(d) - 1 and d[p] > max(0.20 * d[p - 1], 2.5 * d[p - 2] + 2) and d[p - 1] > 12:
            flicks.append(p)
    flicks = sorted(set(flicks))
    paradas, corrida = [], 0
    for i in range(len(d)):
        corrida = corrida + 1 if d[i] < 0.02 else 0
        if corrida == 36: paradas.append(i)
    r = subprocess.run([config.FF, '-hide_banner', '-i', video], capture_output=True, text=True).stderr
    tem_audio = 'Audio:' in r
    print(f'{video}: {n} quadros (bruto {M.N_QUADROS}), audio={"sim" if tem_audio else "NAO"}')
    print(f'  JUMP fora de corte previsto: {[(p, round(p / M.FPS, 2)) for p in jumps] or "nenhum"}')
    print(f'  FLICK: {[(p, round(p / M.FPS, 2)) for p in flicks] or "nenhum"}')
    print(f'  imagem parada > 1,5 s: {[round(p / M.FPS, 1) for p in paradas] or "nenhuma"}')
    print(f'  safe zone: {len(avisos)} aviso(s)' + ('' if not avisos else ' -> ' + '; '.join(a.strip() for a in avisos)))
    ok = not jumps and not flicks and tem_audio and n == M.N_QUADROS
    print('  RESULTADO:', 'OK' if ok else 'VER')

if __name__ == '__main__':
    main()
