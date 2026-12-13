# Transcricao com tempo por palavra (faster-whisper).
#   python <skill>/motor/transcrever.py [idioma=pt] ["termos que o whisper deve acertar"] [--modelo small|medium|large-v3]
# Modelo: o que o kit instalou (ZIMKIT_WHISPER: medium no leve, large-v3 no completo), lido da pasta do kit,
# sem download. Fora do kit: small no leve, large-v3 no completo (baixa na 1a vez).
# Dispositivo: GPU NVIDIA (float16) so no completo e se houver; senao CPU int8 (Mac sempre CPU).
# Trocar sem mexer no modo: --modelo medium, ou a variavel EDIT_WHISPER=medium.
# -> transcricao.json e palavras.txt (cada frase com palavra@tempo, para escrever o roteiro e para o corte)
import os, sys, json, glob, subprocess, argparse, time
# a saida direta do fim (os._exit) faz o multiprocessing reclamar de semaforo; o aviso nao importa
os.environ['PYTHONWARNINGS'] = 'ignore::UserWarning'
import config

def _dlls_cuda_windows():
    """faster-whisper (ctranslate2) precisa achar cuBLAS/cuDNN no Windows: usa os do torch e os do pip nvidia-*"""
    if os.name != 'nt': return
    dirs = []
    try:
        import torch; dirs.append(os.path.join(os.path.dirname(torch.__file__), 'lib'))
    except Exception: pass
    import site
    for sp in site.getsitepackages():
        dirs += glob.glob(os.path.join(sp, 'nvidia', '*', 'bin'))
    for d in dirs:
        if os.path.isdir(d):
            os.add_dll_directory(d); os.environ['PATH'] = d + os.pathsep + os.environ['PATH']

def _tem_cuda():
    if os.environ.get('EDIT_GPU', '1') == '0': return False
    if os.environ.get('ZIMKIT_WHISPER_DISPOSITIVO'):            # o verificador do kit ja testou
        return os.environ['ZIMKIT_WHISPER_DISPOSITIVO'] == 'cuda'
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception:
        return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('idioma', nargs='?', default='pt')
    ap.add_argument('termos', nargs='?', default='')
    ap.add_argument('--modelo', default=None, help='small, medium ou large-v3 (padrao: o do modo)')
    a = ap.parse_args()
    modelo = a.modelo or config.PERFIL['whisper']
    wav = config.caminho('audio16k.wav')
    t0 = time.time()
    subprocess.run([config.FF, '-v', 'error', '-y', '-i', config.SRC, '-ac', '1', '-ar', '16000', wav], check=True)
    _dlls_cuda_windows()
    from faster_whisper import WhisperModel
    gpu = _tem_cuda() and config.MODO == 'completo'
    local = config.whisper_local(modelo)
    print(f'whisper {modelo} na {"GPU" if gpu else "CPU"} (modo {config.MODO})'
          f'{"" if local != modelo else "; na 1a vez o modelo e baixado"}', flush=True)

    def rodar(usar_gpu):
        m = WhisperModel(local, device='cuda' if usar_gpu else 'cpu', compute_type='float16' if usar_gpu else 'int8')
        segs, info = m.transcribe(wav, language=a.idioma, word_timestamps=True, vad_filter=True,
                                  initial_prompt=a.termos or None)
        res = []
        for s in segs:                          # a transcricao acontece aqui (o erro de GPU tambem)
            ws = [{'p': w.word.strip(), 'ini': round(w.start, 3), 'fim': round(w.end, 3)} for w in (s.words or [])]
            res.append({'ini': round(s.start, 3), 'fim': round(s.end, 3), 'texto': s.text.strip(), 'palavras': ws})
            print(f"[{s.start:.2f}-{s.end:.2f}] {s.text.strip()}", flush=True)
        return res
    try:
        out = rodar(gpu)
    except Exception as e:
        if not gpu: raise
        print(f'AVISO: a GPU falhou no Whisper ({str(e)[:120]}); refazendo na CPU.', flush=True)
        out = rodar(False)
    with open(config.caminho('palavras.txt'), 'w', encoding='utf-8') as fp:
        for s in out:
            fp.write(f"[{s['ini']:.2f}-{s['fim']:.2f}] " + ' '.join(f"{w['p']}@{w['ini']:.2f}" for w in s['palavras']) + '\n')
    # transcricao.json = lista de frases {ini, fim, texto, palavras: [{p, ini, fim}]} (formato que o cortar.py le)
    json.dump(out, open(config.caminho('transcricao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # termos e carimbo do video ficam guardados: o cortar.py usa os mesmos termos e confere a versao do bruto
    json.dump({'fonte': os.path.basename(config.SRC), 'fonte_mtime': os.path.getmtime(config.SRC), 'modelo': modelo,
               'idioma': a.idioma, 'termos': a.termos, 'segundos': round(time.time() - t0, 1)},
              open(config.caminho('transcricao_info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    np_ = sum(len(s['palavras']) for s in out)
    print(f'{len(out)} frases, {np_} palavras em {time.time() - t0:.1f} s -> palavras.txt, transcricao.json')
    if not np_:
        print('AVISO: nenhuma fala encontrada. Confira se o video tem audio.')

if __name__ == '__main__':
    main()
    # no Mac o ctranslate2 as vezes derruba o Python ao fechar (depois de gravar tudo); sai direto
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(0)
