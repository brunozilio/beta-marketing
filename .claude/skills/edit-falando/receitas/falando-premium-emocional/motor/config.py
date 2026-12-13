# Configuracao comum: caminhos, ffmpeg, GPU e dados do video. Funciona em Windows, Mac e Linux.
# Os scripts rodam DE DENTRO da pasta do projeto (cwd) e moram na pasta motor/ da skill.
import os, sys, json, shutil, subprocess
from fractions import Fraction

MOTOR = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(MOTOR)
ASSETS = os.path.join(SKILL, 'assets')
FONTES_DIR = os.path.join(ASSETS, 'fontes')
SFX_DIR = os.path.join(ASSETS, 'sfx')
PROPS_DIR = os.path.join(ASSETS, 'props')
_ACERVO = next((os.path.join(q, 'acervo') for q in [os.path.abspath(os.path.join(MOTOR, *['..'] * k)) for k in range(1, 10)] if os.path.isdir(os.path.join(q, '.claude'))), '')
_MODELOS_LOCAL = os.path.join(SKILL, 'modelos')
# pesos do SAM 2.1: EDIT_MODELOS, senão <receita>/modelos, senão acervo/modelos
MODELOS_DIR = os.environ.get('EDIT_MODELOS') or (_MODELOS_LOCAL if os.path.isfile(os.path.join(_MODELOS_LOCAL, 'sam2.1_hiera_large.pt')) or not _ACERVO
                                                 else os.path.join(_ACERVO, 'modelos'))

PROJ = os.path.abspath(os.environ.get('EDIT_PROJETO', os.getcwd()))
if PROJ not in sys.path:
    sys.path.insert(0, PROJ)          # para importar o roteiro.py do projeto (inclusive nos processos filhos)

def caminho(*p):
    return os.path.join(PROJ, *p)

SRC = caminho('src', 'bruto.mp4')

# ---------------------------------------------------------------- ffmpeg
FF = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or 'ffmpeg'

def ffmpeg_tem(encoder):
    try:
        r = subprocess.run([FF, '-hide_banner', '-encoders'], capture_output=True, text=True)
        return encoder in r.stdout
    except Exception:
        return False

# ---------------------------------------------------------------- GPU
def dispositivo():
    """'cuda' (NVIDIA), 'mps' (Mac) ou 'cpu'. EDIT_GPU=0 desliga."""
    if os.environ.get('EDIT_GPU', '1') == '0':
        return 'cpu'
    try:
        import torch
        if torch.cuda.is_available(): return 'cuda'
        if getattr(torch.backends, 'mps', None) and torch.backends.mps.is_available(): return 'mps'
    except Exception:
        pass
    return 'cpu'

# ---------------------------------------------------------------- video
def info_video(path=None):
    """largura, altura, fps (fracao), numero de quadros. Cacheado em video.json do projeto."""
    path = path or SRC
    cache = caminho('video.json')
    if os.path.exists(cache):
        d = json.load(open(cache))
        if d.get('src') == os.path.abspath(path) and d.get('mtime') == os.path.getmtime(path):
            d['fps'] = Fraction(d['fps']); return d
    import cv2
    cap = cv2.VideoCapture(path)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = Fraction(cap.get(cv2.CAP_PROP_FPS)).limit_denominator(1001)
    n = 0
    while cap.grab(): n += 1                      # conta exata (o metadado de contagem pode mentir)
    cap.release()
    d = {'src': os.path.abspath(path), 'mtime': os.path.getmtime(path), 'largura': w, 'altura': h,
         'fps': str(fps), 'quadros': n}
    json.dump(d, open(cache, 'w'), indent=1)
    d['fps'] = fps
    return d
