#!/usr/bin/env python3
"""Mixagem: voz + trilha (opcional) + efeitos por vaga nos tempos da cena.

Uso: td mix --projeto DIR [--trilha arquivo.wav] [--sem-trilha] [--sem-auto]
Eventos: os que as cenas anotaram sozinhas (cada bloco chama som(...); o mix lê da página e grava
dados/sfx_auto.json) mais os que você puser à mão em DIR/dados/sfx.json, no mesmo formato:
[[tempo, "vaga", ganho_db, "ancora"], ...]. Para desligar os automáticos: --sem-auto.
  vaga   = nome de assets/vagas_sfx.json (whoosh, quique, tique, clique, click, enter, snap, estalo, certo,
           pop, pop2, holo, ativa, impacto, boom, reverso, digita, fim)
  ganho  = dB em relação ao nível de referência da vaga (0 = referência; -4 = mais baixo). Pode ser null.
  ancora = "onset" (transiente no tempo), "pico" (pico no tempo: whoosh), "fim" (termina no tempo:
           reverso antes do impacto, fim no último quadro) ou "ini". Sem âncora vale a da vaga.
Arquivo de cada vaga: <projeto>/sfx/, depois o pack do kit (ver vagas_sfx.json). Sem arquivo = silêncio + aviso.
Trilha: out/trilha.wav (ou --trilha). Sem trilha, sai voz + efeitos.
Níveis aprovados: voz -15 LUFS; trilha -25 LUFS antes de um ducking suave (fica ~10 dB abaixo da voz;
a -32 ela some); final -14 LUFS, pico -1,5 dB, completado até o último quadro.
"""
import argparse
import json
import os
import subprocess
import numpy as np
import comum

SR = 48000
_KB1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
_KA1 = [1.0, -1.69065929318241, 0.73248077421585]
_KB2 = [1.0, -2.0, 1.0]
_KA2 = [1.0, -1.99004745483398, 0.99007225036621]

def load(p):
    r = subprocess.run([comum.FFMPEG, '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)

def nivel_1ms(x):
    m = x.mean(1); k = len(m) // 48
    return float(20 * np.log10(np.sqrt((m[:k * 48].reshape(k, 48) ** 2).mean(1)).max() + 1e-9)) if k else -200.0

def pico_k100(x):
    """Pico de sonoridade ponderada K (BS.1770) em janelas de 100 ms, passo 10 ms."""
    try:
        from scipy.signal import lfilter
    except ImportError:
        return None
    y = lfilter(_KB2, _KA2, lfilter(_KB1, _KA1, x, axis=0), axis=0)
    p = (y ** 2).sum(1); w = 4800
    if len(p) < w:
        p = np.pad(p, (0, w - len(p)))
    c = np.concatenate([[0.0], np.cumsum(p)])
    ms = (c[w::480] - c[:-w:480][:len(c[w::480])]) / w
    return float(-0.691 + 10 * np.log10(ms.max() + 1e-12))

def sintetizado(nome):
    if nome == 'quique':
        t = np.arange(int(0.12 * SR)) / SR; fr = 160 * np.exp(-t * 18) + 60
        v = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30)
    else:                                                                        # tique
        t = np.arange(int(0.03 * SR)) / SR; v = np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 180)
    return np.stack([v, v], 1)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--projeto', required=True); ap.add_argument('--trilha')
    ap.add_argument('--sem-trilha', action='store_true'); ap.add_argument('--sem-auto', action='store_true')
    a = ap.parse_args()
    P = comum.pasta_projeto(a.projeto); pj = comum.ler_projeto(P)
    comum.checar_plano_json(P)
    VAGAS = comum.vagas()['vagas']
    dur = pj['dur']; N = int(round(dur * SR)); fx = np.zeros((N, 2)); cache = {}; faltam = set(); origem = {}

    def amostra(nome):
        if nome in cache:
            return cache[nome]
        v = VAGAS.get(nome)
        if v is None:
            comum.avisar(f'vaga desconhecida em sfx.json: {nome}'); cache[nome] = None; return None
        f, pasta = comum.achar_sfx(nome, P)
        if f:
            x = load(f); origem[nome] = f
        elif v.get('sintetizado'):
            x = sintetizado(nome); origem[nome] = 'sintetizado'
        else:
            faltam.add(nome); cache[nome] = None; return None
        if len(x) == 0:
            cache[nome] = None; return None
        k = pico_k100(x) if v.get('medida') == 'sonoridade_k100' and v.get('sonoridade_alvo_k100_lufs') is not None else None
        g = (v['sonoridade_alvo_k100_lufs'] - k) if k is not None else (v['nivel_alvo_dbfs'] - nivel_1ms(x))
        cache[nome] = x * 10 ** (g / 20)                                         # no nível de referência da vaga
        return cache[nome]

    eventos = []
    if not a.sem_auto:
        fauto = os.path.join(P, 'dados', 'sfx_auto.json')
        nd = comum.node()
        env = dict(os.environ, FFMPEG=comum.FFMPEG)
        nm = comum.pasta_playwright()
        if nm:
            env['TD_NODE_MODULES'] = nm
        r = subprocess.run([nd or 'node', os.path.join(comum.AQUI, 'render.mjs'), '--projeto', P, '--sons', fauto], env=env, capture_output=True, text=True)
        if r.returncode or not os.path.exists(fauto):
            comum.avisar('não consegui ler os sons das cenas (erro na página?): ' + (r.stderr or r.stdout).strip()[-400:])
        else:
            eventos += json.load(open(fauto, encoding='utf-8'))
    fsfx = os.path.join(P, 'dados', 'sfx.json')
    if os.path.exists(fsfx):
        eventos += json.load(open(fsfx, encoding='utf-8'))
    if not eventos:
        comum.avisar('nenhum efeito sonoro: mix só com voz e trilha')
    for ev in eventos:
        t, nome = float(ev[0]), ev[1]
        g = ev[2] if len(ev) > 2 and ev[2] is not None else 0.0
        x = amostra(nome)
        if x is None:
            continue
        anc = ev[3] if len(ev) > 3 and ev[3] else VAGAS[nome].get('ancora', 'onset')
        e = np.abs(x).mean(1)
        off = {'onset': int(np.argmax(e > e.max() * 0.3)), 'pico': int(np.argmax(np.convolve(e, np.ones(2400) / 2400, 'same'))), 'fim': len(x), 'ini': 0}.get(anc, 0)
        i0 = int(round(t * SR)) - off; s0, s1 = max(0, i0), min(N, i0 + len(x))
        if s1 > s0:
            fx[s0:s1] += x[s0 - i0:s1 - i0] * 10 ** (g / 20)
    for v in sorted(faltam):
        comum.avisar(f'vaga "{v}" sem arquivo: ficou em silêncio (ponha {v}.wav em {os.path.join(P, "sfx")} ou instale o pack do kit)')
    sfx = os.path.join(P, 'out', 'sfx.f32'); fx.astype(np.float32).tofile(sfx)
    trilha = None if a.sem_trilha else (a.trilha or next((c for c in [os.path.join(P, 'out', 'trilha.wav'), os.path.join(P, 'trilha.wav')] if os.path.exists(c)), None))
    voz = os.path.join(P, 'voz.wav')
    tmp = os.path.join(P, 'out', 'mix_tmp.wav')
    if trilha:
        fc = ('[0:a]aresample=48000,pan=stereo|c0=c0|c1=c1,loudnorm=I=-15:TP=-2:LRA=9,asplit=2[v][vk];'
              f'[1:a]aresample=48000,loudnorm=I=-25:TP=-6,atrim=0:{dur}[m];[m][vk]sidechaincompress=threshold=0.06:ratio=2.5:attack=30:release=400:makeup=1[md];'
              '[v][md][2:a]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11')
        ins = ['-i', voz, '-i', trilha, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', sfx]
    else:
        fc = ('[0:a]aresample=48000,pan=stereo|c0=c0|c1=c1,loudnorm=I=-15:TP=-2:LRA=9[v];'
              '[v][1:a]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11')
        ins = ['-i', voz, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', sfx]
    subprocess.run([comum.FFMPEG, '-hide_banner', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', fc, '-ar', str(SR), tmp], check=True)
    subprocess.run([comum.FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp, '-af', f'apad=whole_dur={dur}', '-t', str(dur), '-ar', str(SR), os.path.join(P, 'out', 'mix.wav')], check=True)
    os.remove(tmp); os.remove(sfx)
    r = subprocess.run([comum.FFMPEG, '-hide_banner', '-i', os.path.join(P, 'out', 'mix.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    linhas = [l.strip() for l in r.splitlines() if l.strip().startswith(('I:', 'Peak:'))]
    print(f'{len(eventos)} efeitos, {len(origem)} vagas com som' + (f', {len(faltam)} em silêncio' if faltam else '') + (', com trilha' if trilha else ', sem trilha'))
    for k, f in sorted(origem.items()):
        print(f'  {k:8s} <- {f}')
    print('medida final:', ' | '.join(linhas[-2:]))

if __name__ == '__main__':
    main()
