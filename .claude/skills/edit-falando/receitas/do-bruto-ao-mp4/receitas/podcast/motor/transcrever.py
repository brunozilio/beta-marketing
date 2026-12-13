# Passo 3 do podcast: transcricao com tempo por palavra e o nome de quem falou cada palavra.
#
#   kit py transcrever.py [idioma=pt] ["termos que o whisper deve acertar"] [--modelo large-v3|medium|small]
#
# -> transcricao.json (falas: {ini, fim, pessoa, nome, texto, palavras: [{p, ini, fim}]}),
#    conversa.txt (para ler: "[mm:ss] Nome: texto", um paragrafo por vez de fala),
#    palavras.txt (palavra@tempo, para achar o tempo exato de um corte)
import os, sys, argparse, time, glob
os.environ['PYTHONWARNINGS'] = 'ignore::UserWarning'
import numpy as np
import comum as C

def _dlls_cuda_windows():
    if os.name != 'nt':
        return
    import site
    dirs = []
    try:
        import torch
        dirs.append(os.path.join(os.path.dirname(torch.__file__), 'lib'))
    except Exception:
        pass
    for sp in site.getsitepackages():
        dirs += glob.glob(os.path.join(sp, 'nvidia', '*', 'bin'))
    for d in dirs:
        if os.path.isdir(d):
            os.add_dll_directory(d)
            os.environ['PATH'] = d + os.pathsep + os.environ['PATH']

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('idioma', nargs='?', default='pt')
    ap.add_argument('termos', nargs='?', default='')
    ap.add_argument('--modelo', default=None)
    a = ap.parse_args()
    proj = C.precisa('projeto.json', 'ingerir.py')
    fal = C.precisa('falantes.json', 'falantes.py')
    masks = np.load(C.caminho('rostos', 'mascaras.npy'))
    pessoas = fal['pessoas']
    t0 = time.time()
    _dlls_cuda_windows()
    tr = C.Transcritor(a.modelo)
    dur = proj['duracao']
    onde = {'mlx': 'placa do Mac', 'cuda': 'placa NVIDIA'}.get(tr.disp, 'CPU')
    print(f'Whisper {tr.nome} na {onde}: {C.hms(dur)} de audio, deve levar uns '
          f'{max(1, round(dur * tr.velocidade() / 60))} min', flush=True)
    # transcreve trecho a trecho, ja sabendo de quem e cada trecho (sem o Whisper "engolir" a troca de pessoa).
    # Com microfone por pessoa, cada trecho sai do microfone dela (limpo, e a fala sobreposta tambem entra).
    mestre = C.ler_audio(C.caminho('audio', 'mestre16.wav'))
    faixa = {}
    for fx in proj.get('faixas', []):
        faixa[fx['id']] = C.ler_audio(C.caminho('audio', f'faixa_{fx["id"]}.wav'))
    trechos = []
    for k, p in enumerate(pessoas):
        iv = C.intervalos(masks[k])
        grupo = []
        for a0, b0 in iv:
            if grupo and (a0 - grupo[-1][1] < 1.0) and (b0 - grupo[0][0] < 28):
                grupo[-1] = (grupo[-1][0], b0)
            else:
                grupo.append((a0, b0))
        trechos += [(a0, b0, k) for a0, b0 in grupo if b0 - a0 >= 0.3]
    trechos.sort()
    palavras = []
    ultimo = time.time()
    for j, (a0, b0, k) in enumerate(trechos):
        x = faixa.get(pessoas[k]['id'], mestre)
        i0 = max(0, int((a0 - 0.15) * C.SR)); i1 = min(len(x), int((b0 + 0.15) * C.SR))
        seg_x = np.ascontiguousarray(x[i0:i1], dtype=np.float32)
        for w in tr.palavras(seg_x, a.idioma, a.termos, i0 / C.SR):
            w['k'] = k; w['t'] = j
            palavras.append(w)
        if time.time() - ultimo > 20:
            print(f'  ... {C.hms(b0)} de {C.hms(dur)} ({j + 1}/{len(trechos)} trechos)', flush=True)
            ultimo = time.time()

    # agrupa em falas: dentro de cada trecho (uma pessoa so), quebra em pausa > 1,2 s ou ~60 palavras.
    # Fala sobreposta fica em linhas separadas, cada uma com a sua pessoa (nada de palavra intercalada).
    falas = []
    for w in palavras:
        f = falas[-1] if falas else None
        nova = (f is None or w['t'] != f['t'] or w['ini'] - f['palavras'][-1]['fim'] > 1.2 or
                (len(f['palavras']) >= 60 and f['palavras'][-1]['p'][-1:] in '.?!'))
        if nova:
            falas.append({'k': w['k'], 't': w['t'], 'palavras': []})
        falas[-1]['palavras'].append({'p': w['p'], 'ini': w['ini'], 'fim': w['fim']})
    falas.sort(key=lambda f: f['palavras'][0]['ini'])
    out = []
    for f in falas:
        p = pessoas[f['k']]
        ws = f['palavras']
        out.append({'ini': ws[0]['ini'], 'fim': ws[-1]['fim'], 'pessoa': p['id'], 'nome': p['nome'],
                    'texto': ' '.join(w['p'] for w in ws), 'palavras': ws})
    C.gravar_json('transcricao.json', out)
    C.gravar_json('transcricao_info.json', {'modelo': tr.nome, 'motor': tr.disp, 'idioma': a.idioma, 'termos': a.termos,
                                            'segundos': round(time.time() - t0, 1)})
    with open(C.caminho('conversa.txt'), 'w', encoding='utf-8') as fp:
        fp.write(f'# Podcast {C.hms(dur)} | ' + ', '.join(f"{p['nome']} ({p['id']})" for p in pessoas) + '\n')
        fp.write('# [inicio] Nome: fala. Tempos no relogio do podcast (os mesmos do cortes.json).\n\n')
        for f in out:
            fp.write(f"[{C.hms(f['ini'])}] {f['nome']}: {f['texto']}\n")
    with open(C.caminho('palavras.txt'), 'w', encoding='utf-8') as fp:
        for f in out:
            fp.write(f"[{f['ini']:.2f}-{f['fim']:.2f} {f['pessoa']}] " +
                     ' '.join(f"{w['p']}@{w['ini']:.2f}" for w in f['palavras']) + '\n')
    print(f'{len(out)} falas, {len(palavras)} palavras em {time.time() - t0:.0f} s -> conversa.txt, palavras.txt')
    if not palavras:
        print('AVISO: nenhuma fala encontrada. Confira o audio (ingerir.py) e o idioma.')

if __name__ == '__main__':
    main()
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(0)
