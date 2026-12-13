# Confere se a maquina esta pronta para o edit falando (rode depois de instalar). Nao precisa de projeto.
#   python <skill>/motor/verificar.py
# Termina em "TUDO PRONTO, modo leve" ou "TUDO PRONTO, modo completo" (ou diz o que falta).
import os, sys, subprocess, shutil, glob
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
os.environ.setdefault('EDIT_PROJETO', os.path.expanduser('~'))
ok = True

def linha(nome, bom, info='', obrigatorio=True):
    global ok
    if obrigatorio: ok &= bool(bom)
    marca = 'OK ' if bom else ('X  ' if obrigatorio else '-  ')
    print(f"[{marca}] {nome}{(': ' + info) if info else ''}")

print(f'Python {sys.version.split()[0]} em {sys.executable}')
linha('Python 3.10 a 3.12', (3, 10) <= sys.version_info[:2] <= (3, 12), 'o MediaPipe 0.10.14 so tem versao ate o 3.12')
import config
ff = config.FF if (os.path.isabs(config.FF) and os.path.exists(config.FF)) or shutil.which(config.FF) else None
linha('ffmpeg', ff, ff or 'nao encontrado (o instalador do kit coloca um)')
if ff:
    fil = subprocess.run([ff, '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    enc = subprocess.run([ff, '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
    linha('ffmpeg: filtros scdet, loudnorm, sidechaincompress, ebur128',
          all(f' {x} ' in fil for x in ('scdet', 'loudnorm', 'sidechaincompress', 'ebur128')))
    linha('ffmpeg: codificador libx264', 'libx264' in enc)
    linha('ffmpeg: conversao de HDR do celular (zscale, tonemap)', ' zscale ' in fil and ' tonemap ' in fil,
          'opcional', obrigatorio=False)
fp = shutil.which(config.FFPROBE) or (config.FFPROBE if os.path.exists(config.FFPROBE) else None)
linha('ffprobe', fp, fp or 'nao encontrado')

for mod in ('numpy', 'cv2', 'PIL', 'mediapipe', 'faster_whisper'):
    try:
        m = __import__(mod); linha(mod, True, getattr(m, '__version__', ''))
    except Exception as e:
        linha(mod, False, str(e)[:90])

# modo completo: torch + SAM 2.1 + pesos + GPU (opcionais)
completo_ok = True
try:
    import torch
    dev = config.dispositivo()
    linha('torch', True, f'{torch.__version__}, GPU: {dev}', obrigatorio=False)
    completo_ok &= dev in ('cuda', 'mps')
except Exception:
    linha('torch', False, 'nao instalado (so o modo completo usa)', obrigatorio=False); completo_ok = False
try:
    import sam2  # noqa
    linha('SAM 2.1', True, '', obrigatorio=False)
except Exception:
    linha('SAM 2.1', False, 'nao instalado (so o modo completo usa)', obrigatorio=False); completo_ok = False
pesos = [p for p in glob.glob(os.path.join(config.MODELOS_DIR, 'sam2.1_hiera_*.pt')) if os.path.getsize(p) > 1e8]
linha('pesos do SAM 2.1', bool(pesos), ', '.join(os.path.basename(p) for p in pesos) or config.MODELOS_DIR, obrigatorio=False)
completo_ok &= bool(pesos)

for d in ('assets/fontes',):
    p = os.path.join(config.SKILL, d)
    n = len([x for x in os.listdir(p) if x.endswith('.ttf')]) if os.path.isdir(p) else 0
    linha(d, n >= 5, f'{n} fontes')

import vagas as V
achadas = [v for v in V.VAGAS if any(glob.glob(os.path.join(d, v + '.*')) for d in config.pastas_sfx()[1:])]
linha('pack padrao de efeitos sonoros', len(achadas) == len(V.VAGAS),
      f'{len(achadas)} de {len(V.VAGAS)} vagas (sem o pack, os efeitos vem da Epidemic ou ficam de fora)', obrigatorio=False)

print(f'\nRAM {config.ram_gb():.0f} GB, {os.cpu_count()} nucleos, processos de render: {config.workers_seguros()}')
print(f'modo configurado: {config.MODO}' + ('' if config.MODO == 'leve' or completo_ok else
                                             '  (AVISO: faltam pecas do modo completo acima)'))
if ok:
    print(f'\nTUDO PRONTO, modo {config.MODO}')
    if config.MODO == 'leve':
        print('Modo leve: transcricao rapida na CPU, recorte da pessoa pelo MediaPipe, motion blur mais curto.')
else:
    print('\nFALTA ALGO: veja as linhas com X')
