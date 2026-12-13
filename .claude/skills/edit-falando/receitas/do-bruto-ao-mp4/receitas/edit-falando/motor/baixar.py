# Baixa um arquivo de audio de um link (ex.: o "assetUrl" que a Epidemic Sound devolve) para dentro do projeto,
# ja em WAV 48 kHz. Funciona igual no Mac e no Windows (sem curl). Rode de dentro da pasta do projeto.
#   python <skill>/motor/baixar.py "LINK" musica/trilha.wav
#   python <skill>/motor/baixar.py "LINK" sfx/boom.wav
import os, sys, ssl, time, subprocess, urllib.request, urllib.error
import config

def main():
    if len(sys.argv) < 3:
        raise SystemExit('Uso: baixar.py "LINK" destino.wav (ex.: musica/trilha.wav ou sfx/boom.wav)')
    url, destino = sys.argv[1], config.caminho(sys.argv[2])
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + '.baixando'
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        ctx = ssl.create_default_context()
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'edit-falando/1.0'})
        with urllib.request.urlopen(req, timeout=120, context=ctx if url.startswith('https') else None) as r, \
                open(tmp, 'wb') as f:
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b)
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit(f'Nao consegui baixar ({e}). O link da Epidemic expira em poucos minutos: peca o download de novo.')
    # converte para WAV 48 kHz 24 bits (o mix le qualquer formato, mas assim o nome .wav fica verdadeiro)
    r = subprocess.run([config.FF, '-v', 'error', '-y', '-i', tmp, '-ar', '48000', '-c:a', 'pcm_s24le', destino])
    os.remove(tmp)
    if r.returncode != 0:
        raise SystemExit('O arquivo baixado nao e um audio valido.')
    dur = subprocess.run([config.FFPROBE, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', destino],
                         capture_output=True, text=True).stdout.strip()
    print(f'{sys.argv[2]}: {float(dur or 0):.2f} s ({time.time() - t0:.1f} s)')

if __name__ == '__main__':
    main()
