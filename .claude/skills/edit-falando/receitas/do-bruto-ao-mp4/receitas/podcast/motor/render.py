# Render do podcast: monta as pecas do plano.json (inteiro) ou de um corte, mixa o audio e junta.
#
#   kit py render.py folha [--max 48]            folha de contato com um quadro de cada plano -> teste/plano.jpg
#   kit py render.py inteiro NOME [--previa 60] [--videotoolbox] [--crf 18]
#   kit py render.py capitulos                   capitulos.json ([{"t": "12:30", "titulo": "..."}], tempo do
#        podcast) -> saida/capitulos.txt no tempo do video final, pronto para a descricao do YouTube
#        -> saida/NOME.mp4 (H.264 + AAC, -14 LUFS) e saida/NOME.srt (legenda para o YouTube)
#
# Cada peca e renderizada sozinha, com quadro exato (busca precisa + numero fixo de quadros) e em paralelo;
# depois as pecas sao coladas sem recompressao. O audio sai do audio mestre, com micro fade de 10 ms em cada
# emenda (sem estalo), e e normalizado em duas passadas.
import os, sys, json, argparse, time, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import comum as C

TONEMAP = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,' \
          'zscale=t=bt709:m=bt709:r=tv,format=yuv420p'

def cadeia(fonte, recorte, zoom, W, H, fps):
    v = fonte['video']
    fs = []
    if v.get('hdr'):
        fs.append(TONEMAP)
    if recorte:
        x, y, w, h = recorte
        fs.append(f'crop={w}:{h}:{x}:{y}')
    if zoom and abs(zoom - 1) > 1e-3:
        fs.append(f'crop=trunc(iw/{zoom}/2)*2:trunc(ih/{zoom}/2)*2:(iw-iw/{zoom})/2:(ih-ih/{zoom})*0.4')
    fs.append(f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}')
    fs.append(f'fps={fps:g},setsar=1,format=yuv420p')
    return ','.join(fs)

def comando_peca(proj, peca, W, H, fps, n_quadros, saida, enc, extra_vf=None):
    """ffmpeg de uma peca: layout um / lado (lado a lado) / pilha (um em cima do outro)"""
    fontes = {f['id']: f for f in proj['fontes']}
    cmd = [C.FF, '-v', 'error', '-y']
    for fx in peca['fontes']:
        f = fontes[fx['fonte']]
        t = max(0.0, peca['ini'] - f['offset'])
        cmd += ['-ss', f'{t:.3f}', '-i', f['arquivo']]
    lay = peca['layout']
    z = peca.get('zoom', 1.0)
    if lay == 'um':
        fx = peca['fontes'][0]
        fc = f"[0:v]{cadeia(fontes[fx['fonte']], fx['recorte'], z, W, H, fps)}[v]"
    elif lay == 'lado':
        a, b = peca['fontes'][:2]
        fc = (f"[0:v]{cadeia(fontes[a['fonte']], a['recorte'], z, W // 2, H, fps)}[a];"
              f"[1:v]{cadeia(fontes[b['fonte']], b['recorte'], z, W - W // 2, H, fps)}[b];[a][b]hstack[v]")
    elif lay == 'pilha':
        a, b = peca['fontes'][:2]
        fc = (f"[0:v]{cadeia(fontes[a['fonte']], a['recorte'], z, W, H // 2, fps)}[a];"
              f"[1:v]{cadeia(fontes[b['fonte']], b['recorte'], z, W, H - H // 2, fps)}[b];[a][b]vstack[v]")
    else:
        raise SystemExit(f'layout desconhecido: {lay}')
    if extra_vf:
        fc = fc[:-3] + f'[v0];[v0]{extra_vf}[v]'
    cmd += ['-filter_complex', fc, '-map', '[v]', '-an', '-frames:v', str(n_quadros)]
    cmd += enc + [saida]
    return cmd

def codificador(videotoolbox=False, crf=18, fps=30):
    if videotoolbox:
        return ['-c:v', 'h264_videotoolbox', '-b:v', '18M', '-maxrate', '24M', '-bufsize', '36M', '-profile:v', 'high',
                '-g', str(int(fps * 2))]
    return ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high',
            '-g', str(int(fps * 2)), '-threads', '4']

def render_pecas(proj, pecas, W, H, fps, pasta, enc, rotulo=''):
    os.makedirs(pasta, exist_ok=True)
    jobs = []
    for k, p in enumerate(pecas):
        f0 = int(round(p['saida_ini'] * fps))
        f1 = int(round((p['saida_ini'] + p['dur']) * fps))
        if f1 <= f0:
            continue
        saida = os.path.join(pasta, f'p{k:05d}.mp4')
        jobs.append((saida, comando_peca(proj, p, W, H, fps, f1 - f0, saida, enc)))
    t0 = time.time()
    feitos = [0]

    def um(job):
        saida, cmd = job
        if not (os.path.exists(saida) and os.path.getsize(saida) > 1000):
            C.rodar(cmd)
        feitos[0] += 1
        if feitos[0] % 20 == 0 or feitos[0] == len(jobs):
            print(f'  {rotulo}{feitos[0]}/{len(jobs)} pecas ({time.time() - t0:.0f} s)', flush=True)
        return saida
    with ThreadPoolExecutor(C.workers(4)) as ex:
        arqs = list(ex.map(um, jobs))
    return arqs

def colar(arqs, saida):
    lista = saida + '.txt'
    with open(lista, 'w', encoding='utf-8') as fp:
        for a in arqs:
            fp.write("file '" + a.replace("'", "'\\''") + "'\n")
    C.rodar([C.FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', saida])
    os.remove(lista)

def audio_pecas(pecas, saida_wav, lufs=-14.0):
    """corta o audio mestre nas pecas (emendas com fade de 10 ms) e normaliza (duas passadas)"""
    x = C.ler_audio(C.caminho('audio', 'mestre48.wav'), sr=C.SR_MESTRE)
    sr = C.SR_MESTRE
    fade = int(0.010 * sr)
    # junta pecas continuas no tempo do podcast (troca de camera nao e emenda de audio)
    blocos = []
    for p in pecas:
        if blocos and abs(p['ini'] - blocos[-1][1]) < 0.002:
            blocos[-1][1] = p['fim']
        else:
            blocos.append([p['ini'], p['fim']])
    partes = []
    for a, b in blocos:
        y = x[int(round(a * sr)):int(round(b * sr))].copy()
        if len(y) > 2 * fade:
            r = np.linspace(0, 1, fade, dtype=np.float32)
            y[:fade] *= r; y[-fade:] *= r[::-1]
        partes.append(y)
    y = np.concatenate(partes) if partes else np.zeros(1, np.float32)
    bruto = saida_wav + '.bruto.wav'
    C.gravar_wav(bruto, y, sr)
    r = C.rodar([C.FF, '-hide_banner', '-i', bruto, '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json',
                 '-f', 'null', '-'])
    txt = r.stderr.decode(errors='replace')
    med = json.loads(txt[txt.rindex('{'):txt.rindex('}') + 1])
    af = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={med['input_i']}:measured_TP={med['input_tp']}:"
          f"measured_LRA={med['input_lra']}:measured_thresh={med['input_thresh']}:offset={med['target_offset']}:"
          f"linear=true,aresample={sr}")
    C.rodar([C.FF, '-v', 'error', '-y', '-i', bruto, '-af', af, '-c:a', 'pcm_s16le', saida_wav])
    os.remove(bruto)
    return len(y) / sr

def juntar(video, audio, saida, ass=None, enc=None):
    cmd = [C.FF, '-v', 'error', '-y', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a']
    if ass:
        fontes = C.caminho('cache', 'fontes')
        esc = ass.replace('\\', '/').replace(':', '\\:').replace("'", "\\'")
        fesc = fontes.replace('\\', '/').replace(':', '\\:').replace("'", "\\'")
        cmd += ['-vf', f"subtitles='{esc}':fontsdir='{fesc}'"] + (enc or codificador())
    else:
        cmd += ['-c:v', 'copy']
    cmd += ['-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', saida]
    C.rodar(cmd)

def tempo_saida(pecas, t):
    """tempo do podcast -> tempo do video (None se caiu fora)"""
    for p in pecas:
        if p['ini'] <= t < p['fim']:
            return p['saida_ini'] + (t - p['ini'])
    return None

def srt(pecas, saida, max_chars=42, max_dur=3.2):
    trans = C.ler_json('transcricao.json', []) or []
    linhas = []
    for f in trans:
        cur = None
        for w in f['palavras']:
            t = tempo_saida(pecas, w['ini'])
            if t is None:
                continue
            fim = tempo_saida(pecas, max(w['ini'], w['fim'] - 0.01)) or t + 0.3
            if cur and (len(cur['txt']) + len(w['p']) + 1 > max_chars or t - cur['ini'] > max_dur or t - cur['fim'] > 0.6):
                linhas.append(cur); cur = None
            if cur is None:
                cur = {'ini': t, 'fim': fim, 'txt': w['p']}
            else:
                cur['txt'] += ' ' + w['p']; cur['fim'] = fim
        if cur:
            linhas.append(cur)
    def ts(t):
        ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
    with open(saida, 'w', encoding='utf-8') as fp:
        for k, l in enumerate(linhas, 1):
            fp.write(f"{k}\n{ts(l['ini'])} --> {ts(max(l['fim'], l['ini'] + 0.5))}\n{l['txt']}\n\n")

def folha(plano, saida, maximo=48):
    from PIL import Image, ImageDraw
    proj = C.precisa('projeto.json', 'ingerir.py')
    W, H, fps = plano['saida']['w'], plano['saida']['h'], plano['saida']['fps']
    planos = [p for p in plano['pecas'] if p.get('novo_plano', True)][:maximo]
    tw = 360 if W >= H else 200
    th = int(tw * H / W)
    tmp = C.pasta('cache', 'folha')
    jobs = []
    for k, p in enumerate(planos):
        meio = dict(p, ini=p['ini'] + min(p['dur'] / 2, p['fim'] - p['ini'] - 0.05))
        arq = os.path.join(tmp, f'q{k:03d}.jpg')
        cmd = comando_peca(proj, meio, tw, th, fps, 1, arq, ['-q:v', '4'])
        jobs.append(cmd)
    with ThreadPoolExecutor(C.workers(6)) as ex:
        list(ex.map(C.rodar, jobs))
    cols = 6 if W >= H else 8
    rows = (len(planos) + cols - 1) // cols
    img = Image.new('RGB', (cols * tw, rows * (th + 22)), (20, 20, 20))
    d = ImageDraw.Draw(img)
    for k, p in enumerate(planos):
        q = Image.open(os.path.join(tmp, f'q{k:03d}.jpg'))
        x, y = (k % cols) * tw, (k // cols) * (th + 22)
        img.paste(q, (x, y))
        d.text((x + 4, y + th + 4), f"{C.hms(p['saida_ini'])} {p['motivo']} {p['quem']}"[:48], fill=(230, 230, 230))
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    img.save(saida, quality=85)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f'{len(planos)} planos -> {saida}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('acao', choices=['folha', 'inteiro', 'capitulos'])
    ap.add_argument('nome', nargs='?', default='podcast')
    ap.add_argument('--max', type=int, default=48)
    ap.add_argument('--previa', type=float, default=None, help='so os primeiros N segundos')
    ap.add_argument('--videotoolbox', action='store_true')
    ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--lufs', type=float, default=-14.0)
    a = ap.parse_args()
    plano = C.precisa('plano.json', 'planejar.py')
    if a.acao == 'folha':
        folha(plano, C.caminho('teste', 'plano.jpg'), a.max)
        return
    if a.acao == 'capitulos':
        caps = C.precisa('capitulos.json', 'escrever capitulos.json')
        linhas = []
        for c in sorted(caps, key=lambda c: C.seg(c['t'])):
            t = tempo_saida(plano['pecas'], C.seg(c['t']))
            if t is None:      # caiu num trecho cortado: vai para o comeco do proximo trecho que ficou
                t = next((p['saida_ini'] for p in plano['pecas'] if p['ini'] >= C.seg(c['t'])), None)
            if t is None:
                print(f"AVISO: {c['titulo']} ({c['t']}) caiu depois do fim; ficou de fora."); continue
            linhas.append([t, c['titulo']])
        if linhas:
            linhas[0][0] = 0.0          # o YouTube exige o primeiro capitulo em 0:00
        def mmss(t):
            t = int(t); h, r = divmod(t, 3600); m, s_ = divmod(r, 60)
            return f'{h}:{m:02d}:{s_:02d}' if h else f'{m:02d}:{s_:02d}'
        txt = '\n'.join(f'{mmss(t)} {nome}' for t, nome in linhas)
        C.pasta('saida')
        open(C.caminho('saida', 'capitulos.txt'), 'w', encoding='utf-8').write(txt + '\n')
        print(txt)
        if any(linhas[i + 1][0] - linhas[i][0] < 10 for i in range(len(linhas) - 1)):
            print('AVISO: o YouTube pede pelo menos 10 s entre capitulos.')
        return
    proj = C.precisa('projeto.json', 'ingerir.py')
    W, H, fps = plano['saida']['w'], plano['saida']['h'], plano['saida']['fps']
    pecas = plano['pecas']
    nome = a.nome
    if a.previa:
        pecas = [dict(p, dur=round(min(p['dur'], a.previa - p['saida_ini']), 3),
                      fim=round(p['ini'] + min(p['dur'], a.previa - p['saida_ini']), 3))
                 for p in pecas if p['saida_ini'] < a.previa]
        nome += '_previa'
    t0 = time.time()
    total = sum(p['dur'] for p in pecas)
    print(f'Render de {C.hms(total)} em {len(pecas)} pecas {W}x{H} {fps:g} fps...', flush=True)
    enc = codificador(a.videotoolbox, a.crf, fps)
    pasta = C.caminho('cache', f'pecas_{nome}')
    if os.path.isdir(pasta) and C.ler_json(f'cache/pecas_{nome}.json') != pecas:
        shutil.rmtree(pasta)                     # o plano mudou: pecas velhas nao servem
    arqs = render_pecas(proj, pecas, W, H, fps, pasta, enc)
    C.gravar_json(f'cache/pecas_{nome}.json', pecas)
    C.pasta('saida')
    video = C.caminho('cache', f'{nome}_video.mp4')
    colar(arqs, video)
    wav = C.caminho('cache', f'{nome}_audio.wav')
    audio_pecas(pecas, wav, a.lufs)
    final = C.caminho('saida', f'{nome}.mp4')
    juntar(video, wav, final)
    srt(pecas, C.caminho('saida', f'{nome}.srt'))
    print(f'Pronto em {time.time() - t0:.0f} s -> saida/{nome}.mp4 e saida/{nome}.srt')

if __name__ == '__main__':
    main()
