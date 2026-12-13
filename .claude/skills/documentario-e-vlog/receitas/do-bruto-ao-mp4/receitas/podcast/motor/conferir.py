# Conferencia antes de entregar (obrigatoria): duracao de video x audio, loudness, quadros pretos,
# sincronia plano a plano (audio do video x audio da propria camera naquele trecho) e folha de contato.
#
#   kit py conferir.py saida/NOME.mp4 [--plano plano.json | --corte N]
#
# Sincronia: em ate 12 planos, corta o audio do video final e o audio que a CAMERA gravou no mesmo trecho e
# mede o desencontro. Acima de 40 ms (pouco mais de 1 quadro) = AVISO.
import os, sys, json, argparse
import numpy as np
from scipy import signal
import comum as C

def medir_lag(a, b, sr, janela=0.25):
    """quanto b esta atrasado em relacao a a (s), pela forma de onda"""
    if len(a) < sr or len(b) < sr:
        return None, 0
    n = min(len(a), len(b))
    a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    m = int(janela * sr)
    c = signal.correlate(b, a, mode='full', method='fft')
    lags = signal.correlation_lags(len(b), len(a), mode='full')
    ok = np.abs(lags) <= m
    c, lags = np.abs(c[ok]), lags[ok]
    k = int(np.argmax(c))
    forca = float(c[k] / (np.sqrt((a ** 2).sum() * (b ** 2).sum()) + 1e-9))
    return lags[k] / sr, forca

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--plano', default=None, help='plano.json do inteiro (padrao)')
    ap.add_argument('--corte', default=None, help='id do corte (usa cache/corte_<id>.json)')
    a = ap.parse_args()
    v = os.path.abspath(a.video)
    proj = C.precisa('projeto.json', 'ingerir.py')
    info = C.sondar(v)
    avisos = []
    r = C.rodar([C.FFPROBE, '-v', 'error', '-show_entries', 'stream=codec_type,duration', '-of', 'json', v])
    st = {s['codec_type']: float(s.get('duration', 0)) for s in json.loads(r.stdout)['streams']}
    print(f"Video {info['video']['w']}x{info['video']['h']} {info['video']['fps']:g} fps, "
          f"{C.hms(st.get('video', 0))} de imagem e {C.hms(st.get('audio', 0))} de audio")
    if abs(st.get('video', 0) - st.get('audio', 0)) > 0.1:
        avisos.append('video e audio com duracoes diferentes')
    r = C.rodar([C.FF, '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    txt = r.stderr.decode(errors='replace')
    lufs = float(txt.split('I:')[-1].split('LUFS')[0])
    pico = float(txt.split('Peak:')[-1].split('dBFS')[0])
    print(f'Loudness {lufs:.1f} LUFS, pico {pico:.1f} dBTP')
    if abs(lufs + 14) > 1.5:
        avisos.append(f'loudness fora do alvo (-14): {lufs:.1f}')
    r = C.rodar([C.FF, '-hide_banner', '-i', v, '-vf', 'blackdetect=d=0.3:pix_th=0.06', '-an', '-f', 'null', '-'])
    pretos = [l for l in r.stderr.decode(errors='replace').split('\n') if 'black_start' in l]
    if pretos:
        avisos.append(f'{len(pretos)} trecho(s) preto(s): ' + '; '.join(p.split('] ')[-1] for p in pretos[:3]))

    # sincronia por plano
    if a.corte:
        pecas = C.precisa(f'cache/corte_{a.corte}.json', 'cortes.py render')['pecas']
    else:
        pecas = C.precisa(a.plano or 'plano.json', 'planejar.py')['pecas']
    fontes = {f['id']: f for f in proj['fontes']}
    cands = [p for p in pecas if p['dur'] >= 2.0 and fontes[p['fontes'][0]['fonte']]['audio']]
    passo = max(1, len(cands) // 12)
    sr = C.SR
    piores = []
    for p in cands[::passo][:12]:
        f = fontes[p['fontes'][0]['fonte']]
        d = min(p['dur'] - 0.2, 8.0)
        sai = C.ler_audio(v, sr=sr, ini=p['saida_ini'] + 0.1, dur=d)
        cam = C.ler_audio(f['arquivo'], sr=sr, ini=p['ini'] + 0.1 - f['offset'], dur=d)
        lag, forca = medir_lag(sai, cam, sr)
        if lag is None or forca < 0.15:
            continue
        piores.append((abs(lag), lag, p))
    if piores:
        piores.sort(key=lambda x: -x[0])
        print(f'Sincronia em {len(piores)} planos: pior desencontro {piores[0][1] * 1000:+.0f} ms '
              f"(em {C.hms(piores[0][2]['saida_ini'])})")
        if piores[0][0] > 0.040:
            avisos.append(f"imagem e som desencontrados {piores[0][1] * 1000:+.0f} ms em "
                          f"{C.hms(piores[0][2]['saida_ini'])} ({piores[0][2]['fontes'][0]['fonte']})")
    else:
        print('Sincronia: sem audio de camera para comparar (so microfone) ou trechos curtos; confira no olho.')

    # folha: 12 quadros espalhados
    dur = st.get('video', 0)
    nome = os.path.splitext(os.path.basename(v))[0]
    folha = C.caminho('teste', f'folha_{nome}.jpg')
    os.makedirs(os.path.dirname(folha), exist_ok=True)
    larg = 320 if info['video']['w'] >= info['video']['h'] else 180
    C.rodar([C.FF, '-v', 'error', '-y', '-i', v, '-vf',
             f"fps={12 / max(dur, 1):.5f},scale={larg}:-2,tile=6x2", '-frames:v', '1', '-q:v', '4', folha])
    print(f'Folha de contato -> teste/folha_{nome}.jpg (olhe antes de entregar)')
    if avisos:
        for x in avisos:
            print('AVISO: ' + x)
    else:
        print('OK: nada fora do padrao')

if __name__ == '__main__':
    main()
