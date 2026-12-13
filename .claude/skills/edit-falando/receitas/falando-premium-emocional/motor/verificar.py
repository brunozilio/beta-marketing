# Confere se a maquina esta pronta (rode depois de instalar). Nao precisa de projeto.
#   editpy <skill>/motor/verificar.py
import os, sys, subprocess, shutil, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
ok = True

def linha(nome, bom, info=''):
    global ok
    ok &= bool(bom)
    print(f"[{'OK ' if bom else 'X  '}] {nome}{(' - ' + info) if info else ''}")

print(f'Python {sys.version.split()[0]} em {sys.executable}')
ff = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
linha('ffmpeg', ff, ff or ('instale: brew install ffmpeg' if sys.platform == 'darwin'
                          else 'instale: winget install Gyan.FFmpeg' if os.name == 'nt' else 'instale o ffmpeg'))
if ff:
    enc = subprocess.run([ff, '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
    fil = subprocess.run([ff, '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    linha('ffmpeg: filtros scdet/loudnorm/sidechaincompress', all(x in fil for x in ('scdet', 'loudnorm', 'sidechaincompress')))
    hw = 'h264_videotoolbox' if sys.platform == 'darwin' else 'h264_nvenc'
    print(f"      encoder de hardware {hw}: {'sim' if hw in enc else 'nao'} (opcional)")

for mod in ('numpy', 'cv2', 'PIL', 'mediapipe', 'faster_whisper', 'sam2', 'torch'):
    try:
        m = __import__(mod); linha(mod, True, getattr(m, '__version__', ''))
    except Exception as e:
        linha(mod, False, str(e)[:90])

try:
    import torch
    cuda = torch.cuda.is_available()
    mps = not cuda and getattr(torch.backends, 'mps', None) is not None and torch.backends.mps.is_available()
    if mps:
        linha('GPU', True, 'Apple Silicon (MPS)')
    else:
        linha('GPU CUDA', cuda, torch.cuda.get_device_name(0) if cuda else 'torch sem CUDA: reinstale com --index-url .../cu124')
    if cuda or mps:
        dev = 'cuda' if cuda else 'mps'
        sinc = torch.cuda.synchronize if cuda else torch.mps.synchronize
        x = torch.randn(4096, 4096, device=dev); sinc(); t = time.time()
        for _ in range(20): x = x @ x * 1e-3
        sinc(); print(f'      teste de GPU: {20 * 2 * 4096 ** 3 / (time.time() - t) / 1e12:.1f} TFLOPS')
except Exception as e:
    linha('GPU', False, str(e)[:90])

skill = os.path.dirname(AQUI)
for m in ('sam2.1_hiera_large.pt',):
    sys.path.insert(0, AQUI); import config
    p = os.path.join(config.MODELOS_DIR, m)
    linha(f'pesos {m}', os.path.exists(p) and os.path.getsize(p) > 1e8, p)

for d in ('assets/fontes', 'assets/sfx', 'assets/props'):
    p = os.path.join(skill, d)
    linha(d, os.path.isdir(p) and len(os.listdir(p)) > 0, f'{len(os.listdir(p)) if os.path.isdir(p) else 0} arquivos')

print('\nTUDO PRONTO' if ok else '\nFALTA ALGO: veja as linhas com X')
