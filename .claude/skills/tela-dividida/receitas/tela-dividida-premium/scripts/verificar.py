#!/usr/bin/env python3
"""Confere se a máquina tem tudo para a tela dividida premium. Uso: python3 verificar.py"""
import importlib, os, shutil, subprocess, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(AQUI)
ok = True
def item(nome, cond, dica=''):
    global ok
    print(('OK   ' if cond else 'FALTA') + '  ' + nome + ('' if cond else f'  ->  {dica}'))
    ok &= bool(cond)
for b in ['ffmpeg', 'ffprobe', 'node']: item(b, shutil.which(b), 'ver references/instalacao.md')
item('playwright (scripts/node_modules)', os.path.isdir(os.path.join(AQUI, 'node_modules', 'playwright')), 'cd scripts && npm install && npx playwright install chromium')
for m in ['numpy', 'cv2', 'faster_whisper', 'torch', 'sam2']:
    try: importlib.import_module(m); item(f'python: {m}', True)
    except Exception: item(f'python: {m}', False, 'pip install (ver instalacao.md)')
ck = os.path.join(os.environ.get('TELA_DIVIDIDA_SAM2', os.path.expanduser('~/.cache/tela-dividida/sam2')), 'sam2.1_hiera_large.pt'); item('pesos SAM 2.1 large', os.path.exists(ck), f'baixar para {ck}')
try:
    import torch; dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    item(f'placa de vídeo para o SAM ({dev})', dev != 'cpu', 'sem GPU o SAM fica muito lento')
except Exception: pass
_est = os.path.join(SKILL, 'assets', 'estilos.json'); _sfx = os.path.join(SKILL, 'assets', 'sfx')
if os.path.exists(_est):
    est = json.load(open(_est))
    item(f'{len(est["estilos"])} estilos em assets/estilos.json', len(est['estilos']) >= 3)
else: item('assets/estilos.json', False, f'pôr em {_est} (ver ARQUIVOS-FALTANDO.md)')
item('efeitos sonoros', os.path.isdir(_sfx) and len(os.listdir(_sfx)) >= 15, f'pôr os 15 SFX em {_sfx} (ver ARQUIVOS-FALTANDO.md)')
print('\nTudo pronto.' if ok else '\nResolva o que falta antes do primeiro vídeo.')
