#!/usr/bin/env python3
"""Mixagem: voz do avatar + trilha (Epidemic) + efeitos nos tempos da cena.

Uso: python3 mix.py --projeto DIR [--trilha DIR/out/trilha.wav]
Eventos em DIR/dados/sfx.json: [[tempo, "nome", dB, "ancora"], ...]
  nome = arquivo de assets/sfx sem extensão (snap, click, enter, whoosh, fim, holo, ativa, pop, pop2,
         clique, certo, estalo, impacto, boom, reverso) ou "quique" / "tique" (sintetizados);
  ancora = "onset" (transiente no tempo, padrão), "pico" (pico no tempo: whoosh), "fim" (termina no tempo:
           reverso antes do impacto, whoosh do último quadro), "ini".
Níveis que funcionaram (ele aprovou): voz -15 LUFS; trilha a -25 LUFS antes do ducking suave
(uns 10 dB abaixo da voz; a -32 ela sumiu e ele reclamou); letreiros -27 a -34 dB; whoosh -22; impacto -15 a -20.
Final -14 LUFS, pico -1,5 dB, completado até o último quadro (sem isso o -shortest come os últimos quadros).
"""
import argparse, json, os, subprocess, numpy as np
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000

def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--projeto', required=True); ap.add_argument('--trilha')
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto)); pj = json.load(open(os.path.join(P, 'dados/projeto.json')))
    dur = pj['dur']; N = int(dur * SR); fx = np.zeros((N, 2), np.float32); cache = {}
    def amostra(nome):
        if nome == 'quique':
            t = np.arange(int(0.12 * SR)) / SR; fr = 160 * np.exp(-t * 18) + 60; v = (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30)).astype(np.float32); return np.stack([v, v], 1)
        if nome == 'tique':
            t = np.arange(int(0.03 * SR)) / SR; v = (np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 180) * 0.5).astype(np.float32); return np.stack([v, v], 1)
        if nome not in cache:
            f = next(os.path.join(SKILL, 'assets/sfx', x) for x in os.listdir(os.path.join(SKILL, 'assets/sfx')) if os.path.splitext(x)[0] == nome)
            x = load(f)
            if nome == 'snap':                                  # o arquivo tem 3 estalos: só o primeiro
                e = np.abs(x).mean(1); i = int(np.argmax(e > e.max() * 0.3)); x = x[:i + int(0.2 * SR)]
            cache[nome] = x
        return cache[nome]
    for ev in json.load(open(os.path.join(P, 'dados/sfx.json'))):
        t, nome, db = ev[0], ev[1], ev[2]; anc = ev[3] if len(ev) > 3 else 'onset'
        x = amostra(nome); e = np.abs(x).mean(1)
        off = {'onset': int(np.argmax(e > e.max() * 0.3)), 'pico': int(np.argmax(np.convolve(e, np.ones(2400) / 2400, 'same'))), 'fim': len(x), 'ini': 0}[anc]
        i0 = int(t * SR) - off; s0, s1 = max(0, i0), min(N, i0 + len(x))
        if s1 > s0: fx[s0:s1] += x[s0 - i0:s1 - i0] * 10 ** (db / 20)
    sfx = os.path.join(P, 'out/sfx.f32'); fx.tofile(sfx)
    trilha = a.trilha or os.path.join(P, 'out/trilha.wav')
    fc = ('[0:a]aresample=48000,pan=stereo|c0=c0|c1=c1,loudnorm=I=-15:TP=-2:LRA=9,asplit=2[v][vk];'
          f'[1:a]loudnorm=I=-25:TP=-6,atrim=0:{dur}[m];[m][vk]sidechaincompress=threshold=0.06:ratio=2.5:attack=30:release=400:makeup=1[md];'
          '[v][md][2:a]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11')
    tmp = os.path.join(P, 'out/mix_tmp.wav')
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', os.path.join(P, 'avatar.mp4'), '-i', trilha, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', sfx,
                    '-filter_complex', fc, '-ar', str(SR), tmp], check=True)
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp, '-af', f'apad=whole_dur={dur}', '-t', str(dur), '-ar', str(SR), os.path.join(P, 'out/mix.wav')], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(P, 'out/mix.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print([l.strip() for l in r.splitlines() if 'I:' in l or 'Peak:' in l][-2:])

if __name__ == '__main__':
    main()
