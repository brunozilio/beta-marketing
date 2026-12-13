# Caminhos e ferramentas da máquina. Todos os scripts importam daqui. Nada de caminho fixo espalhado.
# Ordem de prioridade: variável de ambiente > local.json (na raiz da área de trabalho) > padrão.
#   SHOWREEL_HOME  área de trabalho (motor/, projects/, scripts/, blender/, assets/). Padrão: a pasta acima de scripts/
#   SHOWREEL_MEDIA mídia pesada por projeto (aroll, recortes, áudio, b3d...). Padrão: <HOME>/media
#   PY_GPU         Python com torch (CUDA, MPS no Mac ou CPU) + torchaudio + sam2 + onnxruntime (recorte e alinhamento forçado)
#   PY_MP          Python com mediapipe (rosto). Pode ser o mesmo do PY_GPU se o mediapipe instalar nele
#   BLENDER        executável do Blender 5.x (Cycles em OptiX/CUDA/Metal). Padrão: blender no PATH ou o Blender.app no Mac
#   RVM_MODEL      rvm_resnet50_fp32.onnx
#   ELEVENLABS_API_KEY / EPIDEMIC_API_KEY  só em variável de ambiente (nunca em arquivo da skill)
import os, json, shutil, sys

HOME = os.path.abspath(os.environ.get('SHOWREEL_HOME') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')).replace('\\', '/')
_loc = {}
_p = os.path.join(HOME, 'local.json')
if os.path.exists(_p):
    _loc = json.load(open(_p, encoding='utf-8'))

def get(key, default=None):
    v = os.environ.get(key.upper()) or _loc.get(key.lower()) or default
    return os.path.expanduser(v).replace('\\', '/') if isinstance(v, str) else v

MEDIA = get('showreel_media', os.path.join(HOME, 'media')).rstrip('/')
PY_GPU = get('py_gpu', sys.executable)
PY_MP = get('py_mp', PY_GPU)
BLENDER = get('blender', 'blender' if shutil.which('blender') or not os.path.exists('/Applications/Blender.app/Contents/MacOS/Blender')
              else '/Applications/Blender.app/Contents/MacOS/Blender')
_ACERVO = next((os.path.join(q, 'acervo') for q in [os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * k)) for k in range(1, 9)] if os.path.isdir(os.path.join(q, '.claude'))), os.path.expanduser('~/acervo'))
RVM_MODEL = get('rvm_model', os.path.join(_ACERVO, 'modelos', 'rvm_resnet50_fp32.onnx'))   # acervo/modelos
SCRIPTS = HOME + '/scripts'
SFX_DIR = HOME + '/assets/sfx'
TRILHAS = MEDIA + '/_trilhas'

def media(pid):          # pasta de mídia do projeto
    return f'{MEDIA}/{pid}/'

def proj(pid):           # pasta do storyboard (scenes.js, config.json)
    return f'{HOME}/projects/{pid}/'

if __name__ == '__main__':   # `python sr.py` mostra a configuração; `python sr.py sh` imprime export p/ bash
    if len(sys.argv) > 1 and sys.argv[1] == 'sh':
        for k, v in dict(SHOWREEL_HOME=HOME, SHOWREEL_MEDIA=MEDIA, PY_GPU=PY_GPU, PY_MP=PY_MP, BLENDER=BLENDER, RVM_MODEL=RVM_MODEL).items():
            print(f'export {k}="{v}"')
    else:
        for k in ('HOME', 'MEDIA', 'PY_GPU', 'PY_MP', 'BLENDER', 'RVM_MODEL', 'SFX_DIR', 'TRILHAS'):
            print(f'{k:9s} {globals()[k]}')
        print('ELEVENLABS_API_KEY', 'ok' if os.environ.get('ELEVENLABS_API_KEY') else 'FALTA (transcrição)')
        print('EPIDEMIC_API_KEY  ', 'ok' if os.environ.get('EPIDEMIC_API_KEY') else 'falta (só p/ baixar trilha por script)')
