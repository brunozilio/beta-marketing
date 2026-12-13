#!/usr/bin/env python3
"""Confere se a máquina tem tudo para a tela dividida. Uso: td verificar [--modo premium]

Última linha: PRONTO: modo rápido | PRONTO: modo rápido e premium | FALTA ALGO: ...
"""
import argparse
import importlib.util
import json
import os
import subprocess
import comum

falta = []

def item(nome, cond, dica='', obrigatorio=True):
    print(('OK     ' if cond else ('FALTA  ' if obrigatorio else 'AVISO  ')) + nome + ('' if cond else f'  ->  {dica}'))
    if not cond and obrigatorio:
        falta.append(nome)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--modo', choices=comum.MODOS, default='rapido')
    a = ap.parse_args()
    if os.environ.get('ZIMKIT_HOME'):
        print(f"kit em {os.environ['ZIMKIT_HOME']} (modo do kit: {comum.KIT_MODO or '?'})")
    item('ffmpeg', comum.binario('ffmpeg'), 'rode o instalador do kit (kit reparar)')
    item('ffprobe', comum.binario('ffprobe'), 'rode o instalador do kit (kit reparar)')
    nd = comum.node()
    item('node', nd, 'rode o instalador do kit (kit reparar)')
    item('playwright', comum.pasta_playwright(), 'rode o instalador do kit (kit reparar)')
    for m in ['numpy', 'cv2', 'faster_whisper', 'mediapipe', 'scipy']:
        item(f'python: {m}', importlib.util.find_spec(m) is not None, 'rode o instalador do kit (kit reparar)', obrigatorio=m not in ('mediapipe', 'scipy'))
    try:
        r = subprocess.run([comum.FFMPEG, '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        item('ffmpeg com tmix, loudnorm, sidechaincompress', all(f in r for f in ('tmix', 'loudnorm', 'sidechaincompress')), 'ffmpeg incompleto: use o do kit')
    except Exception:
        pass
    est = json.load(open(os.path.join(comum.SKILL, 'assets', 'estilos.json'), encoding='utf-8'))
    item(f'{len(est["estilos"])} estilos fechados', len(est['estilos']) >= 3)
    for f in ['OFL-Archivo.txt', 'OFL-Geist.txt', 'OFL-GeistMono.txt']:
        item(f'licença da fonte {f}', os.path.exists(os.path.join(comum.SKILL, 'assets', 'fonts', f)))
    vagas = comum.vagas()['vagas']
    sem = [v for v, d in vagas.items() if not comum.achar_sfx(v)[0] and not d.get('sintetizado')]
    item(f'efeitos sonoros: {len(vagas) - len(sem)} de {len(vagas)} vagas com arquivo', not sem,
         f'sem arquivo: {", ".join(sem)} (ficam em silêncio; instale o pack do kit ou ponha os seus em <projeto>/sfx)', obrigatorio=False)
    p = comum.ler_perfil()
    item(f"perfil: {p.get('arroba')} ({p['_origem']})", p.get('arroba') not in ('', '@seuperfil'), 'rode: td perfil --arroba @voce --nome "Seu Nome"', obrigatorio=False)
    prem, porque = comum.premium_disponivel()
    item('modo premium (cabeça atravessando a emenda, SAM 2.1)', prem, porque, obrigatorio=(a.modo == 'premium'))
    if prem:
        try:
            import torch
            dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
            item(f'placa de vídeo para o SAM ({dev})', dev != 'cpu', 'sem placa o recorte leva horas: use o modo rápido', obrigatorio=False)
        except Exception:
            pass
    if falta:
        print('\nFALTA ALGO: ' + ', '.join(falta))
    else:
        print('\nPRONTO: modo rápido' + (' e premium' if prem else ''))
    raise SystemExit(1 if falta else 0)

if __name__ == '__main__':
    main()
