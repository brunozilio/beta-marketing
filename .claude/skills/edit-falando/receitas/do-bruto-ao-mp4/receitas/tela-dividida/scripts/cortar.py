#!/usr/bin/env python3
"""Corte do bruto: tira pausas longas e falsos começos antes de criar o projeto.

1) td cortar --video bruto.mp4 --sugerir [--termos "Marca,Nome"] [--inicio 0 --fim 60]
   Transcreve (modelo medium, rápido), mostra o que manter e o falso começo tirado, e grava
   <bruto>_cortes_sugeridos.json ao lado do vídeo com a lista "manter" já sem pausas acima de 0,35 s e sem
   frase repetida (falso começo: quando uma frase começa igual à seguinte, fica só a segunda). As frases e as
   palavras com o tempo ficam só no JSON. Leia, ajuste se precisar.
2) td cortar --video bruto.mp4 --manter <bruto>_cortes_sugeridos.json --saida PASTA/cortado.mp4
   ou --manter "0-5.36,7.4-12.9". Corta no quadro exato, com 8 ms de fade no áudio em cada emenda.
   Vídeo HDR (iPhone) sai convertido para cores normais (SDR bt709). Com o JSON do passo 1, grava também
   PASTA/cortado_palavras.json (as palavras no tempo do vídeo cortado), e o td novo usa essa transcrição
   em vez de transcrever de novo.
"""
import argparse
import json
import os
import subprocess
import re
import sys
import numpy as np
import comum
import hdr

PAUSA = 0.35          # pausa maior que isso sai
ANTES, DEPOIS = 0.08, 0.14

def ler_audio(video, ini, fim, sr=16000):
    corte = ['-ss', str(ini)] + (['-to', str(fim)] if fim else [])
    pcm = subprocess.run([comum.FFMPEG, '-v', 'error'] + corte + ['-i', video, '-vn', '-af', 'aresample=async=1:first_pts=0',
                          '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768

def ilhas_de_fala(x, sr=16000):
    """Trechos com voz pela energia (10 ms). Não depende da transcrição, que costuma engolir pausas e repetições."""
    hop = sr // 100
    k = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1)) + 1e-7)
    fala = np.percentile(db, 95)
    lim = max(-55.0, fala - 32)
    v = db > lim
    ilhas, i = [], 0
    while i < k:
        if v[i]:
            j = i
            while j < k and v[j]:
                j += 1
            ilhas.append([i / 100, j / 100]); i = j
        else:
            i += 1
    junt = []
    for a, b in ilhas:                                                         # buraco curto (respiro entre sílabas) não separa
        if junt and a - junt[-1][1] < PAUSA:
            junt[-1][1] = b
        else:
            junt.append([a, b])
    return [il for il in junt if il[1] - il[0] >= 0.15]

def transcrever(video, ini, fim, modelo, termos=''):
    x = ler_audio(video, ini, fim)
    m, nome, _ = comum.whisper(modelo)
    ctx = ('Transcrição de um vídeo, com pontuação. Nomes e termos: ' + ', '.join(t.strip() for t in termos.split(',') if t.strip()) + '.') if termos else None
    out = []
    for a, b in ilhas_de_fala(x):
        i0, i1 = int(max(0, a - 0.1) * 16000), int((b + 0.1) * 16000)
        segs, _ = m.transcribe(x[i0:i1], language='pt', word_timestamps=True, beam_size=5, initial_prompt=ctx)
        ws = [{'w': w.word.strip(), 'a': round(w.start + i0 / 16000 + ini, 3), 'b': round(w.end + i0 / 16000 + ini, 3)}
              for s in segs for w in s.words if w.word.strip()]
        out.append({'a': round(a + ini, 3), 'b': round(b + ini, 3), 'texto': ' '.join(w['w'] for w in ws), 'palavras': ws})
    return out, nome

def remapear(frases, manter, fps):
    """Leva as palavras do tempo da gravação para o tempo do vídeo cortado (mesmas emendas do aplicar)."""
    trechos, t = [], 0.0
    for a, b in manter:
        a = round(a * fps) / fps; b = round(b * fps) / fps
        trechos.append((a, b, t)); t += b - a
    palavras, novas_frases = [], []
    for f in frases:
        ws = []
        for w in f.get('palavras', []):
            meio = (w['a'] + w['b']) / 2
            tr = next((x for x in trechos if x[0] <= meio < x[1]), None)
            if tr is None:
                continue
            a0, b0, off = tr
            ws.append({'w': w['w'], 'a': round(off + max(w['a'], a0) - a0, 3), 'b': round(off + min(w['b'], b0) - a0, 3)})
        if ws:
            palavras += ws
            palavras[-1]['fim_trecho'] = 1
            novas_frases.append({'a': ws[0]['a'], 'b': ws[-1]['b'], 'texto': ' '.join(w['w'] for w in ws)})
    return palavras, novas_frases, round(t, 3)

def norm(w):
    return re.sub(r'[^\wà-ú]', '', w.lower())

def sugerir(ilhas):
    """Mantém cada trecho de fala com folga curta; tira o falso começo (trecho que começa igual ao seguinte)."""
    manter, removidos = [], []
    for i, il in enumerate(ilhas):
        nx = ilhas[i + 1] if i + 1 < len(ilhas) else None
        p1 = [norm(w['w']) for w in il['palavras']]
        if nx and p1:
            p2 = [norm(w['w']) for w in nx['palavras']]
            n = min(len(p1), 3)
            if len(p2) > len(p1) and n >= 1 and p1[:n] == p2[:n] and (il['b'] - il['a']) < (nx['b'] - nx['a']):
                removidos.append(il['texto'])
                continue
        if not p1 and il['b'] - il['a'] < 0.6:                                 # ruído curto sem palavra
            continue
        a, b = round(max(0, il['a'] - ANTES), 3), round(il['b'] + DEPOIS, 3)
        if manter and a <= manter[-1][1]:
            manter[-1][1] = b; manter[-1][2] += ' ' + il['texto']
        else:
            manter.append([a, b, il['texto']])
    return manter, removidos

def fps_do_video(video):
    info = comum.ffprobe_json(video)
    vs = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    if vs is None:
        comum.parar(f'o arquivo não tem vídeo: {video}')
    from fractions import Fraction
    try:
        fps = float(Fraction(vs.get('avg_frame_rate', '30/1')))
    except (ValueError, ZeroDivisionError):
        fps = 0
    dur = float(info.get('format', {}).get('duration') or vs.get('duration') or 0)
    return (fps if 1 < fps < 241 else 30.0), vs, dur

def aplicar(video, manter, saida):
    fps, vs, dur = fps_do_video(video)
    if dur:
        fora = [f'{a:g}-{b:g}' for a, b in manter if a >= dur - 0.05]
        if fora:
            comum.parar(f'o vídeo tem {dur:.2f} s e estes trechos do "manter" começam depois do fim: {", ".join(fora)}')
        manter = [[a, min(b, dur)] for a, b in manter]
    sdr = hdr.filtros_sdr(vs)
    pos = (',' + ','.join(sdr)) if sdr else ''
    partes, fc = [], []
    for i, (a, b) in enumerate(manter):
        a = round(a * fps) / fps; b = round(b * fps) / fps                   # emenda no quadro exato
        d = b - a
        fc.append(f'[0:v]trim=start={a:.5f}:end={b:.5f},setpts=PTS-STARTPTS{pos}[v{i}];'
                  f'[0:a]atrim=start={a:.5f}:end={b:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.008):.5f}:d=0.008[a{i}];')
        partes.append(f'[v{i}][a{i}]')
    fc.append(''.join(partes) + f'concat=n={len(manter)}:v=1:a=1[v][a]')
    pasta = os.path.dirname(os.path.abspath(saida))
    try:
        os.makedirs(pasta, exist_ok=True)
    except OSError as e:
        comum.parar(f'não consegui criar a pasta {pasta} ({e})')
    r = subprocess.run([comum.FFMPEG, '-v', 'error', '-y', '-i', video, '-filter_complex', ''.join(fc), '-map', '[v]', '-map', '[a]',
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', f'{fps:.5f}']
                       + hdr.COR_SAIDA +
                       ['-c:a', 'pcm_s16le' if saida.endswith('.mov') else 'aac', '-b:a', '320k', saida],
                       capture_output=True, text=True)
    if r.returncode != 0:
        erro = (r.stderr or '').strip().splitlines()
        print('\n'.join(erro[-3:])[-600:], file=sys.stderr)
        comum.parar('o ffmpeg não conseguiu cortar (veja a linha acima). Confira se o vídeo abre e se os tempos do '
                    '"manter" estão dentro da duração dele')
    if not os.path.exists(saida) or os.path.getsize(saida) < 1000:
        comum.parar('o ffmpeg terminou mas o vídeo cortado saiu vazio. Confira os tempos do "manter"')
    tot = sum(b - a for a, b in manter)
    print(f'cortado: {len(manter)} trechos, {tot:.2f} s -> {saida}')
    return fps

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--sugerir', action='store_true')
    ap.add_argument('--manter', help='"a-b,c-d" em segundos, ou o arquivo cortes_sugeridos.json')
    ap.add_argument('--saida'); ap.add_argument('--inicio', type=float, default=0); ap.add_argument('--fim', type=float)
    ap.add_argument('--whisper', default='medium', help='modelo para achar as frases (medium basta; se o kit não tiver, usa o ativo)')
    ap.add_argument('--termos', default='', help='nomes e marcas que a transcrição deve acertar, separados por vírgula')
    a = ap.parse_args()
    if not os.path.exists(a.video):
        comum.parar(f'vídeo não encontrado: {a.video}')
    if a.sugerir:
        frases, modelo = transcrever(a.video, a.inicio, a.fim, a.whisper, a.termos)
        if not frases:
            comum.parar('não achei fala no trecho')
        manter, removidos = sugerir(frases)
        print('MANTER (tempo na gravação; pausas acima de %.2f s cortadas):' % PAUSA)
        for m in manter:
            print(f'  {m[0]:7.2f} a {m[1]:7.2f}  {m[2]}')
        if removidos:
            print('\nFALSO COMEÇO REMOVIDO:')
            for r in removidos:
                print('  ' + r)
        out = os.path.splitext(a.video)[0] + '_cortes_sugeridos.json'
        json.dump({'video': os.path.abspath(a.video), 'manter': [[m[0], m[1]] for m in manter], 'texto': [m[2] for m in manter],
                   'removidos': removidos, 'whisper': modelo, 'termos': a.termos, 'idioma': 'pt',
                   'frases': [{k: f[k] for k in ('a', 'b', 'texto', 'palavras')} for f in frases]},
                  open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if a.fim and frases[-1]['b'] >= a.fim - 0.3:
            comum.avisar(f'o último trecho encosta no fim pedido ({a.fim} s): a palavra pode estar cortada no meio. Ajuste o último "manter" no JSON')
        print(f'\nsugestão em {out}  ({sum(b - a for a, b, _ in manter):.2f} s de fala mantida)')
        return
    if not a.manter or not a.saida:
        comum.parar('use --sugerir, ou --manter ... --saida arquivo.mp4')
    sug = None
    if a.manter.endswith('.json'):
        if not os.path.exists(a.manter):
            comum.parar(f'arquivo não encontrado: {a.manter} (rode antes: td cortar --video ... --sugerir)')
        sug = json.load(open(a.manter, encoding='utf-8'))
        manter = sug['manter']
    else:
        try:
            manter = [[float(x) for x in p.split('-')] for p in a.manter.split(',') if p.strip()]
        except ValueError:
            comum.parar('use --manter "inicio-fim,inicio-fim" em segundos (ex.: "0-5.3,7.4-12") ou o arquivo _cortes_sugeridos.json')
    if not manter or any(len(m) != 2 or m[1] <= m[0] for m in manter):
        comum.parar('cada trecho do "manter" precisa de início e fim, com o fim depois do início')
    fps = aplicar(a.video, manter, a.saida)
    if sug and sug.get('frases') and all('palavras' in f for f in sug['frases']):
        palavras, frases, dur = remapear(sug['frases'], manter, fps)
        arq = os.path.splitext(a.saida)[0] + '_palavras.json'
        json.dump({'video': os.path.abspath(a.saida), 'tamanho': os.path.getsize(a.saida), 'duracao': dur,
                   'whisper': sug.get('whisper'), 'termos': sug.get('termos', ''), 'idioma': sug.get('idioma', 'pt'),
                   'palavras': palavras, 'frases': frases}, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(f'transcrição guardada para o td novo: {arq} ({len(palavras)} palavras)')

if __name__ == '__main__':
    main()
