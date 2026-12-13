# Passo 1 do podcast: le todo o material, descobre o que e camera e o que e microfone e sincroniza tudo pelo audio.
#
#   kit py ingerir.py ARQUIVOS_OU_PASTA... [--mic "Nome=arquivo[:canal]"]... [--ref arquivo] [--nome "Fonte=Nome"]
#
# - Arquivo so de audio (.wav, .mp3, .m4a...) = faixa de microfone. WAV com varios canais diferentes vira uma
#   faixa por canal. --mic forca uma faixa (inclusive um canal do audio de uma camera: --mic "Ana=cam1.mp4:1").
# - Video = camera. O audio da camera serve para sincronizar.
# - Referencia do tempo: o primeiro microfone (ou --ref); sem microfone, o video mais longo com audio.
# - Sincronia: envelope de energia (grosso, 10 ms) e depois a forma de onda (fino, < 1 ms).
# -> projeto.json, audio/mestre48.wav (saida), audio/mestre16.wav (analise), audio/faixa_<id>.wav
import os, sys, argparse, re, subprocess
import numpy as np
from scipy import signal
import comum as C

EXT_VIDEO = ('.mp4', '.mov', '.m4v', '.mkv', '.mts', '.mxf', '.avi', '.webm')
EXT_AUDIO = ('.wav', '.mp3', '.m4a', '.aac', '.flac', '.aif', '.aiff', '.ogg', '.opus')

def expandir(entradas):
    out = []
    for e in entradas:
        e = os.path.abspath(os.path.expanduser(e))
        if os.path.isdir(e):
            for n in sorted(os.listdir(e)):
                p = os.path.join(e, n)
                if os.path.isfile(p) and n.lower().endswith(EXT_VIDEO + EXT_AUDIO) and not n.startswith('.'):
                    out.append(p)
        elif os.path.isfile(e):
            out.append(e)
        else:
            raise SystemExit(f'Nao achei: {e}')
    vistos, uniq = set(), []
    for p in out:
        if p not in vistos:
            vistos.add(p); uniq.append(p)
    return uniq

def slug(s):
    s = re.sub(r'[^0-9A-Za-z]+', '_', os.path.splitext(os.path.basename(s))[0]).strip('_')
    return s[:24] or 'fonte'

def envelope(x, sr=C.SR):
    """energia em dB a cada 10 ms, sem a tendencia lenta (fica o desenho das silabas, bom para correlacionar)"""
    db = C.energia_db(x, sr)
    if len(db) == 0:
        return db
    piso = np.percentile(db, 10)
    db = np.maximum(db, piso)
    k = 100
    tend = np.convolve(db, np.ones(k) / k, mode='same')
    e = db - tend
    return (e - e.mean()) / (e.std() + 1e-9)

def correlacionar(ref, src, sr=C.SR):
    """offset (s) tal que t_ref = t_src + offset, e a confianca (pico em desvios-padrao)"""
    er, es = envelope(ref, sr), envelope(src, sr)
    if len(er) < 50 or len(es) < 50:
        return 0.0, 0.0
    c = signal.correlate(er, es, mode='full', method='fft')
    lags = signal.correlation_lags(len(er), len(es), mode='full')
    k = int(np.argmax(c))
    conf = float((c[k] - c.mean()) / (c.std() + 1e-9))
    grosso = lags[k] * C.HOP
    # fino: forma de onda num trecho de 30 s com fala, +-60 ms em volta do grosso
    n = int(30 * sr)
    db = C.energia_db(src, sr)
    if len(db) > 3000:
        win = 3000
        soma = np.convolve(db, np.ones(win), mode='valid')
        i0 = int(np.argmax(soma)) * int(sr * C.HOP)
    else:
        i0 = 0
    s_seg = src[i0:i0 + n]
    r0 = i0 + int(round(grosso * sr))
    m = int(0.06 * sr)
    a = max(0, r0 - m)
    r_seg = ref[a:r0 + len(s_seg) + m]
    if len(s_seg) > sr and len(r_seg) > len(s_seg):
        cc = signal.correlate(r_seg, s_seg, mode='valid', method='fft')
        j = int(np.argmax(np.abs(cc)))
        fino = (a + j - i0) / sr
        if abs(fino - grosso) < 0.08:
            return fino, conf
    return grosso, conf

def area_util(f):
    """retangulo sem tarja preta (cropdetect em 5 pontos do video); None se o quadro inteiro tem imagem"""
    v = f['video']
    caixas = []
    for k in range(5):
        t = f['dur'] * (k + 0.5) / 5
        r = subprocess.run([C.FF, '-hide_banner', '-ss', f'{t:.2f}', '-i', f['arquivo'], '-t', '2', '-vf',
                            'cropdetect=limit=24:round=2:reset=0', '-an', '-f', 'null', '-'], capture_output=True)
        m = re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)', r.stderr.decode(errors='replace'))
        if m:
            caixas.append([int(z) for z in m[-1]])
    if not caixas:
        return None
    w = max(c[0] for c in caixas); h = max(c[1] for c in caixas)
    x = min(c[2] for c in caixas); y = min(c[3] for c in caixas)
    if v.get('rot') and abs(v['rot']) % 180 == 90:
        return None
    if w >= v['w'] * 0.97 and h >= v['h'] * 0.97:
        return None
    return [x, y, w, h]

def canais_distintos(arq, canais):
    """True se os canais tem falas diferentes (um microfone por canal), nao so uma copia estereo"""
    if canais < 2:
        return False
    xs = [C.ler_audio(arq, canal=c, dur=600) for c in range(min(canais, 8))]
    es = [C.energia_db(x) for x in xs]
    n = min(len(e) for e in es)
    if n < 100:
        return False
    cors = []
    for i in range(len(es)):
        for j in range(i + 1, len(es)):
            a, b = es[i][:n], es[j][:n]
            if a.std() < 1 or b.std() < 1:
                continue
            cors.append(np.corrcoef(a, b)[0, 1])
    return bool(cors) and min(cors) < 0.75

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arquivos', nargs='+')
    ap.add_argument('--mic', action='append', default=[], help='Nome=arquivo[:canal]')
    ap.add_argument('--ref', default=None, help='arquivo que manda no tempo (padrao: o primeiro microfone)')
    ap.add_argument('--nome', action='append', default=[], help='Fonte=Nome da pessoa (para microfones)')
    a = ap.parse_args()

    arqs = expandir(a.arquivos)
    mics_forcados = []
    for m in a.mic:
        if '=' not in m:
            raise SystemExit(f'--mic precisa ser Nome=arquivo[:canal] (veio "{m}")')
        nome, resto = m.split('=', 1)
        canal = None
        mm = re.match(r'^(.*):(\d+)$', resto)
        if mm and not os.path.exists(resto):
            resto, canal = mm.group(1), int(mm.group(2))
        p = os.path.abspath(os.path.expanduser(resto))
        if not os.path.isfile(p):
            raise SystemExit(f'Nao achei o arquivo do microfone: {resto}')
        mics_forcados.append((nome.strip(), p, canal))
        if p not in arqs:
            arqs.append(p)
    nomes = dict(n.split('=', 1) for n in a.nome if '=' in n)

    fontes, faixas = [], []
    ids = set()
    for p in arqs:
        info = C.sondar(p)
        fid = slug(p)
        while fid in ids:
            fid += '_2'
        ids.add(fid)
        f = {'id': fid, 'arquivo': p, 'dur': round(info['dur'], 3), 'video': info['video'], 'audio': info['audio']}
        if not info['video'] and not info['audio']:
            print(f'AVISO: {os.path.basename(p)} nao tem video nem audio; ficou de fora.')
            continue
        fontes.append(f)
        forc = [m for m in mics_forcados if m[1] == p]
        if forc:
            for nome, _, canal in forc:
                faixas.append({'id': slug(nome), 'nome': nome, 'fonte': fid, 'canal': canal})
        elif not info['video'] and info['audio']:
            k = info['audio']['canais']
            if k >= 2 and canais_distintos(p, k):
                for c in range(k):
                    faixas.append({'id': f'{fid}_c{c + 1}', 'nome': nomes.get(f'{fid}:{c + 1}', f'{fid} canal {c + 1}'),
                                   'fonte': fid, 'canal': c})
            else:
                faixas.append({'id': fid, 'nome': nomes.get(fid, fid), 'fonte': fid, 'canal': None})
        elif info['video'] and info['audio'] and info['audio']['canais'] >= 2 and not mics_forcados:
            if canais_distintos(p, info['audio']['canais']):
                f['canais_distintos'] = True

    videos = [f for f in fontes if f['video']]
    for f in videos:
        u = area_util(f)
        if u:
            f['video']['util'] = u
    if not videos:
        raise SystemExit('Nenhum video no material: o podcast precisa de pelo menos uma camera.')
    com_audio = [f for f in fontes if f['audio']]
    if not com_audio:
        raise SystemExit('Nenhum arquivo tem audio: nao da para sincronizar nem cortar.')

    # referencia do tempo
    if a.ref:
        rp = os.path.abspath(os.path.expanduser(a.ref))
        ref = next((f for f in fontes if f['arquivo'] == rp), None)
        if not ref:
            raise SystemExit('--ref precisa ser um dos arquivos do material.')
    elif faixas:
        ref = next(f for f in fontes if f['id'] == faixas[0]['fonte'])
    else:
        ref = max((f for f in videos if f['audio']), key=lambda f: f['dur'], default=None)
        if ref is None:
            raise SystemExit('Nenhuma camera tem audio e nao ha microfone: nao da para sincronizar.')
    print(f'Referencia do tempo: {os.path.basename(ref["arquivo"])}', flush=True)

    sinais = {}
    def sinal(f):
        if f['id'] not in sinais:
            sinais[f['id']] = C.ler_audio(f['arquivo'])
        return sinais[f['id']]

    ref['offset'], ref['sync_conf'] = 0.0, 99.0
    x_ref = sinal(ref)
    mistura = x_ref.copy()
    pendentes = []
    for f in fontes:
        if f is ref:
            continue
        if not f['audio']:
            f['offset'], f['sync_conf'] = 0.0, 0.0
            print(f'AVISO: {os.path.basename(f["arquivo"])} nao tem audio; ficou alinhado no comeco (confira).')
            continue
        off, conf = correlacionar(x_ref, sinal(f))
        f['offset'], f['sync_conf'] = round(off, 4), round(conf, 1)
        if conf < 8:
            pendentes.append(f)
        else:
            # entra na mistura de referencia (ajuda microfones de lapela que quase nao vazam)
            xs = sinal(f)
            i0 = int(round(off * C.SR))
            a0, b0 = max(0, i0), min(len(mistura), i0 + len(xs))
            if b0 > a0:
                mistura[a0:b0] += xs[a0 - i0:b0 - i0] * (np.std(x_ref) / (np.std(xs) + 1e-9))
    for f in pendentes:
        off, conf = correlacionar(mistura, sinal(f))
        if conf > f['sync_conf']:
            f['offset'], f['sync_conf'] = round(off, 4), round(conf, 1)

    # janela do podcast: onde a referencia tem audio e pelo menos uma camera tem imagem
    v_ini = min(f['offset'] for f in videos)
    v_fim = max(f['offset'] + f['dur'] for f in videos)
    t0 = max(0.0, v_ini) if ref['audio'] else v_ini
    t1 = min(ref['dur'], v_fim)
    if t1 - t0 < 1:
        raise SystemExit('As cameras e a referencia nao se cruzam no tempo: confira a sincronia (--ref).')
    for f in fontes:
        f['offset'] = round(f['offset'] - t0, 4)
    dur = round(t1 - t0, 3)

    # audio mestre (saida) e faixas alinhadas
    C.pasta('audio')
    def alinhado(f, sr, canal=None):
        x = C.ler_audio(f['arquivo'], sr=sr, canal=canal)
        n = int(round(dur * sr))
        out = np.zeros(n, np.float32)
        i0 = int(round(f['offset'] * sr))
        a0, b0 = max(0, i0), min(n, i0 + len(x))
        if b0 > a0:
            out[a0:b0] = x[a0 - i0:b0 - i0]
        return out

    if faixas:
        soma48 = None
        for fx in faixas:
            f = next(z for z in fontes if z['id'] == fx['fonte'])
            x16 = alinhado(f, C.SR, fx['canal'])
            C.gravar_wav(C.caminho('audio', f'faixa_{fx["id"]}.wav'), x16, C.SR)
            x48 = alinhado(f, C.SR_MESTRE, fx['canal'])
            soma48 = x48 if soma48 is None else soma48 + x48
        mestre = soma48 / max(1.0, float(np.abs(soma48).max()) / 0.9)
    else:
        mestre = alinhado(ref, C.SR_MESTRE)
    C.gravar_wav(C.caminho('audio', 'mestre48.wav'), mestre, C.SR_MESTRE)
    C.rodar([C.FF, '-v', 'error', '-y', '-i', C.caminho('audio', 'mestre48.wav'), '-ac', '1', '-ar', str(C.SR),
             C.caminho('audio', 'mestre16.wav')])

    proj = {'duracao': dur, 'referencia': ref['id'], 'fontes': fontes, 'faixas': faixas,
            'nota': 'tempo do podcast = tempo do arquivo + offset'}
    C.gravar_json('projeto.json', proj)

    print(f'\nPodcast: {C.hms(dur)} | {len(videos)} camera(s), {len(faixas)} microfone(s)')
    for f in fontes:
        tipo = 'camera' if f['video'] else 'audio'
        extra = f" {f['video']['w']}x{f['video']['h']} {f['video']['fps']:g} fps" if f['video'] else ''
        if f['video'] and f['video'].get('hdr'):
            extra += ' HDR'
        if f['video'] and f['video'].get('util'):
            u = f['video']['util']
            extra += f' (imagem util {u[2]}x{u[3]}, o resto e tarja)'
        conf = '' if f is ref else (f" | sincronia: confianca {f['sync_conf']:.0f}" +
                                    (' BAIXA, CONFIRA' if f['sync_conf'] < 8 and f['audio'] else ''))
        quando = 'comeca junto' if abs(f['offset']) < 0.005 else \
            (f"comeca {f['offset']:.2f} s depois" if f['offset'] > 0 else f"comeca {-f['offset']:.2f} s antes")
        print(f"  {f['id']}: {tipo}{extra}, {C.hms(f['dur'])}, {quando}{conf}")
        if f.get('canais_distintos'):
            print(f"    os canais do audio dessa camera parecem ser microfones diferentes: se for, rode de novo "
                  f"com --mic \"Nome=...:0\" --mic \"Nome=...:1\"")
    for fx in faixas:
        print(f"  microfone {fx['id']}: {fx['nome']}")

if __name__ == '__main__':
    main()
