# Gera um podcast de teste com gabarito: 2 pessoas, 2 cameras fechadas, 1 aberta, 1 microfone por pessoa.
# Cameras desencontradas no tempo (pre-roll diferente), vazamento entre microfones, fala sobreposta e silencios.
#   kit py gerar_podcast_sintetico.py <bruto_A> <bruto_B> <pasta_saida>
import os, sys, json, subprocess
import numpy as np

FF = os.environ.get('FFMPEG', 'ffmpeg')
SR = 48000
FPS = 30
A_SRC, B_SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, '_tmp'); os.makedirs(TMP, exist_ok=True)

# (quem, inicio no bruto, duracao); 'S' = silencio, 'AB' = os dois juntos (A_ini, B_ini, dur)
ROTEIRO = [('A', 0.0, 10.0), ('S', 0, 1.5), ('B', 0.0, 12.0), ('A', 10.0, 6.0), ('B', 12.0, 2.0),
           ('A', 16.0, 14.0), ('AB', (30.0, 14.0), 3.0), ('S', 0, 2.5), ('B', 17.0, 23.0), ('A', 33.0, 7.5),
           ('S', 0, 1.0)]
PRE = {'camA': 1.3, 'camB': -0.8, 'wide': 2.0}       # camera ligada antes (+) ou depois (-) do gravador

def audio(path):
    r = subprocess.run([FF, '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()

def wav(path, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', path],
                   input=x.tobytes(), check=True)

xa, xb = audio(A_SRC), audio(B_SRC)
xa /= np.abs(xa).max() + 1e-9; xb /= np.abs(xb).max() + 1e-9
total = sum(r[2] for r in ROTEIRO)
N = int(total * SR)
voz_a = np.zeros(N, np.float32); voz_b = np.zeros(N, np.float32)
# trechos de video por camera: (t_timeline, dur, fonte_t0, tocar?)
plano = {'A': [], 'B': []}
gabarito = []
t = 0.0
for quem, ini, dur in ROTEIRO:
    i0 = int(t * SR); n = int(dur * SR)
    if quem in ('A', 'AB'):
        a0 = ini[0] if quem == 'AB' else ini
        voz_a[i0:i0 + n] += xa[int(a0 * SR):int(a0 * SR) + n][:n]
        plano['A'].append((t, dur, a0, True))
        gabarito.append({'pessoa': 'A', 'ini': round(t, 2), 'fim': round(t + dur, 2)})
    else:
        plano['A'].append((t, dur, None, False))
    if quem in ('B', 'AB'):
        b0 = ini[1] if quem == 'AB' else ini
        voz_b[i0:i0 + n] += xb[int(b0 * SR):int(b0 * SR) + n][:n]
        plano['B'].append((t, dur, b0, True))
        gabarito.append({'pessoa': 'B', 'ini': round(t, 2), 'fim': round(t + dur, 2)})
    else:
        plano['B'].append((t, dur, None, False))
    t += dur

rng = np.random.default_rng(7)
ruido = lambda: (rng.standard_normal(N) * 10 ** (-62 / 20)).astype(np.float32)
mic_a = 0.5 * voz_a + 0.5 * 10 ** (-18 / 20) * voz_b + ruido()     # vazamento do outro a -18 dB
mic_b = 0.5 * voz_b + 0.5 * 10 ** (-18 / 20) * voz_a + ruido()
wav(os.path.join(OUT, 'micA.wav'), mic_a)
wav(os.path.join(OUT, 'micB.wav'), mic_b)
scratch = 0.35 * (voz_a + voz_b) + ruido() * 4                        # audio de referencia da camera

def video_cam(nome, src, trechos, filtro, pre):
    """monta a camera fechada: toca o bruto quando a pessoa fala, congela o ultimo quadro quando escuta"""
    partes = []
    ultimo = 0.0
    if pre > 0:
        trechos = [(-pre, pre, None, False)] + trechos
    for k, (tt, dur, s0, toca) in enumerate(trechos):
        p = os.path.join(TMP, f'{nome}_{k:02d}.mp4')
        if toca:
            cmd = [FF, '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-t', f'{dur:.3f}', '-i', src,
                   '-vf', f'{filtro},fps={FPS}', '-an']
            ultimo = s0 + dur - 0.05
        else:
            cmd = [FF, '-v', 'error', '-y', '-ss', f'{max(0, ultimo):.3f}', '-i', src,
                   '-vf', f'{filtro},fps={FPS},trim=end_frame=1,tpad=stop_mode=clone:stop_duration={dur:.3f}', '-an']
        cmd += ['-frames:v', str(int(round(dur * FPS))), '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '20',
                '-pix_fmt', 'yuv420p', p]
        subprocess.run(cmd, check=True)
        partes.append(p)
    lista = os.path.join(TMP, f'{nome}.txt')
    open(lista, 'w').write(''.join(f"file '{p}'\n" for p in partes))
    mudo = os.path.join(TMP, f'{nome}_mudo.mp4')
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', mudo], check=True)
    return mudo

def com_audio(mudo, pre, saida):
    """poe o audio de referencia com o mesmo desencontro da camera"""
    if pre >= 0:
        x = np.concatenate([np.zeros(int(pre * SR), np.float32), scratch])
    else:
        x = scratch[int(-pre * SR):]
    w = os.path.join(TMP, os.path.basename(saida) + '.wav'); wav(w, x)
    subprocess.run([FF, '-v', 'error', '-y', '-i', mudo, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', saida], check=True)

fA = 'scale=1920:1080'
fB = 'crop=1080:608:0:760,scale=1920:1080'
camA = video_cam('camA', A_SRC, plano['A'], fA, PRE['camA'])
# camera B ligou 0,8 s DEPOIS do gravador: corta o comeco
tB = [(t, d, s, k) for (t, d, s, k) in plano['B']]
camB_full = video_cam('camB', B_SRC, tB, fB, 0)
camB = os.path.join(TMP, '_corte.mp4')
subprocess.run([FF, '-v', 'error', '-y', '-ss', str(-PRE['camB']), '-i', camB_full, '-c:v', 'libx264', '-preset',
                'ultrafast', '-crf', '20', camB], check=True)
com_audio(camA, PRE['camA'], os.path.join(OUT, 'camA.mp4'))
com_audio(camB, PRE['camB'], os.path.join(OUT, 'camB.mp4'))
# aberta: os dois lado a lado (a partir das fechadas, alinhadas no tempo do gravador), com pre-roll de 2 s
wide_mudo = os.path.join(TMP, 'wide_mudo.mp4')
subprocess.run([FF, '-v', 'error', '-y', '-ss', str(PRE['camA']), '-i', camA, '-i', camB_full,
                '-filter_complex', '[0]scale=960:540[a];[1]scale=960:540[b];[a][b]hstack,pad=1920:1080:0:270,'
                f'tpad=start_mode=clone:start_duration={PRE["wide"]}',
                '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '20', '-pix_fmt', 'yuv420p', wide_mudo], check=True)
com_audio(wide_mudo, PRE['wide'], os.path.join(OUT, 'wide.mp4'))
json.dump({'duracao': round(total, 2), 'desencontro_camera': PRE, 'falas': gabarito,
           'nota': 'camA/wide ligaram antes do gravador (+s), camB depois (-s). Microfones comecam no 0.'},
          open(os.path.join(OUT, 'gabarito.json'), 'w'), indent=1)
print('ok', round(total, 2), 's')
