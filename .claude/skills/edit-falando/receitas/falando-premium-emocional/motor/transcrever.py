# Transcricao com tempo por palavra (faster-whisper large-v3; GPU NVIDIA em float16, senao CPU int8, como no Mac).
#   python <skill>/motor/transcrever.py [idioma=pt] ["termos que o whisper deve acertar"]
# -> transcricao.json e palavras.txt (cada frase com palavra@tempo, para escrever o roteiro)
import os, sys, json, glob, subprocess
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

def main():
    idioma = sys.argv[1] if len(sys.argv) > 1 else 'pt'
    termos = sys.argv[2] if len(sys.argv) > 2 else ''
    wav = config.caminho('audio16k.wav')
    subprocess.run([config.FF, '-v', 'error', '-y', '-i', config.SRC, '-ac', '1', '-ar', '16000', wav], check=True)
    _dlls_cuda_windows()
    from faster_whisper import WhisperModel
    gpu = config.dispositivo() == 'cuda'
    m = WhisperModel('large-v3', device='cuda' if gpu else 'cpu', compute_type='float16' if gpu else 'int8')
    print('whisper large-v3 em', 'GPU' if gpu else 'CPU', flush=True)
    segs, info = m.transcribe(wav, language=idioma, word_timestamps=True, vad_filter=True,
                              initial_prompt=termos or None)
    out = []
    with open(config.caminho('palavras.txt'), 'w', encoding='utf-8') as fp:
        for s in segs:
            ws = [{'p': w.word.strip(), 'ini': w.start, 'fim': w.end} for w in s.words]
            out.append({'ini': s.start, 'fim': s.end, 'texto': s.text.strip(), 'palavras': ws})
            linha = f"[{s.start:.2f}-{s.end:.2f}] " + ' '.join(f"{w['p']}@{w['ini']:.2f}" for w in ws)
            fp.write(linha + '\n'); print(linha, flush=True)
    json.dump(out, open(config.caminho('transcricao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
