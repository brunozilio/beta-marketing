# Configuracao comum: caminhos, ffmpeg, modo (leve x completo), GPU e dados do video.
# Funciona em Windows, Mac e Linux. Os scripts rodam DE DENTRO da pasta do projeto (cwd)
# e moram na pasta motor/ da skill.
import os, sys, json, shutil, subprocess
from fractions import Fraction

# menos ruido do MediaPipe/TensorFlow no terminal
os.environ.setdefault('GLOG_minloglevel', '2'); os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
import warnings
warnings.filterwarnings('ignore', category=UserWarning, module='google.protobuf')

# mensagens em portugues nunca derrubam o script num console que nao entende acento
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors='replace')
    except Exception: pass

MOTOR = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(MOTOR)
ASSETS = os.path.join(SKILL, 'assets')
FONTES_DIR = os.path.join(ASSETS, 'fontes')
PROPS_DIR = os.path.join(ASSETS, 'props')          # opcional: recortes PNG proprios (com origem registrada)
# pesos do SAM 2.1 (modo completo): EDIT_MODELOS, ou a pasta do kit (ZIMKIT_SAM2_DIR), ou <skill>/modelos
def exigir_fonte(p):
    """assets/fontes nao vem nesta copia do kit: para cedo dizendo o arquivo que falta e onde por."""
    if not os.path.isfile(p):
        raise SystemExit(f'ERRO: falta a fonte {os.path.basename(p)}. Coloque os arquivos de fonte (InterTight, '
                         f'InstrumentSerif, LibreBaskerville) em {FONTES_DIR} e rode de novo.')
    return p
_ACERVO = next((os.path.join(q, 'acervo') for q in [os.path.abspath(os.path.join(MOTOR, *['..'] * k)) for k in range(1, 10)] if os.path.isdir(os.path.join(q, '.claude'))), '')
_MODELOS_LOCAL = os.path.join(SKILL, 'modelos')
# pesos do SAM 2.1: EDIT_MODELOS/ZIMKIT_SAM2_DIR, senão <receita>/modelos, senão acervo/modelos
MODELOS_DIR = os.environ.get('EDIT_MODELOS') or os.environ.get('ZIMKIT_SAM2_DIR') or (
    _MODELOS_LOCAL if os.path.isdir(_MODELOS_LOCAL) or not _ACERVO else os.path.join(_ACERVO, 'modelos'))

PROJ = os.path.abspath(os.environ.get('EDIT_PROJETO', os.getcwd()))
if PROJ not in sys.path:
    sys.path.insert(0, PROJ)          # para importar o roteiro.py do projeto (inclusive nos processos filhos)

def caminho(*p):
    return os.path.join(PROJ, *p)

# ---------------------------------------------------------------- video de trabalho
# novo_projeto.py grava src/bruto.mp4 (ja normalizado). ENCAIXE DO CORTE: o cortar.py grava
# src/cortado.mp4 e, quando ele existe, todo o resto do motor passa a usar o cortado.
def fonte_atual():
    c = caminho('src', 'cortado.mp4')
    return c if os.path.exists(c) else caminho('src', 'bruto.mp4')

SRC = fonte_atual()
SRC_ORIGINAL = caminho('src', 'bruto.mp4')

# ---------------------------------------------------------------- efeitos sonoros (vagas)
# Cada som tem um nome de VAGA fixo (lista em vagas.py). O mix procura o arquivo da vaga nesta ordem:
#   1. <projeto>/sfx/<vaga>.*        (o que o Claude baixou da Epidemic ou o usuario colocou)
#   2. $EDIT_SFX_PACK/<vaga>.*       (pasta escolhida pelo usuario ou pelo instalador)
#   3. <skill>/sfx/vagas/<vaga>.*    (pack padrao copiado para dentro da skill pelo instalador)
#   4. <kit>/sfx/vagas/<vaga>.*      (pack padrao no layout do kit: kit/skills/edit-falando -> kit/sfx/vagas)
#   5. $ZIMKIT_HOME/sfx/vagas/<vaga>.* (pack padrao instalado dentro da pasta do kit)
def pastas_sfx():
    ps = [caminho('sfx')]
    if os.environ.get('EDIT_SFX_PACK'): ps.append(os.environ['EDIT_SFX_PACK'])
    ps.append(os.path.join(SKILL, 'sfx', 'vagas'))
    ps.append(os.path.join(os.path.dirname(os.path.dirname(SKILL)), 'sfx', 'vagas'))
    if os.environ.get('ZIMKIT_HOME'): ps.append(os.path.join(os.environ['ZIMKIT_HOME'], 'sfx', 'vagas'))
    return ps

def eh_pack(caminho_arquivo):
    """True se o arquivo veio do pack padrao (e nao da pasta sfx/ do projeto)"""
    return os.path.abspath(os.path.dirname(caminho_arquivo)) != os.path.abspath(caminho('sfx'))

# ---------------------------------------------------------------- avisos
_AVISADOS = set()

def aviso(msg):
    """imprime o aviso uma vez so e so no processo principal (o render abre varios processos, e cada um
    executa o roteiro.py de novo: sem isso o mesmo aviso aparece repetido)"""
    try:
        import multiprocessing as _mp
        if _mp.current_process().name != 'MainProcess': return
    except Exception:
        pass
    if msg in _AVISADOS: return
    _AVISADOS.add(msg)
    print('AVISO:', msg, flush=True)

# ---------------------------------------------------------------- ffmpeg
FF = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or 'ffmpeg'
FFPROBE = os.environ.get('FFPROBE') or shutil.which('ffprobe') or \
    (os.path.join(os.path.dirname(FF), 'ffprobe' + ('.exe' if os.name == 'nt' else '')) if os.path.isabs(FF) else 'ffprobe')

def ffmpeg_tem(encoder):
    try:
        r = subprocess.run([FF, '-hide_banner', '-encoders'], capture_output=True, text=True)
        return encoder in r.stdout
    except Exception:
        return False

def ffmpeg_tem_filtro(nome):
    try:
        r = subprocess.run([FF, '-hide_banner', '-filters'], capture_output=True, text=True)
        return f' {nome} ' in r.stdout
    except Exception:
        return False

# ---------------------------------------------------------------- maquina
def ram_gb():
    """memoria RAM total em GB (sem dependencia extra)"""
    try:
        if sys.platform == 'darwin':
            return int(subprocess.run(['sysctl', '-n', 'hw.memsize'], capture_output=True, text=True).stdout) / 2**30
        if os.name == 'nt':
            import ctypes
            class MS(ctypes.Structure):
                _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong),
                            ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                            ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                            ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                            ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]
            m = MS(); m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys / 2**30
        for ln in open('/proc/meminfo'):
            if ln.startswith('MemTotal'): return int(ln.split()[1]) / 2**20
    except Exception:
        pass
    return 8.0

def dispositivo():
    """'cuda' (NVIDIA), 'mps' (Mac Apple Silicon) ou 'cpu'. EDIT_GPU=0 desliga a GPU."""
    if os.environ.get('EDIT_GPU', '1') == '0':
        return 'cpu'
    try:
        import torch
        if torch.cuda.is_available(): return 'cuda'
        if getattr(torch.backends, 'mps', None) and torch.backends.mps.is_available(): return 'mps'
    except Exception:
        pass
    return 'cpu'

def _sam_instalado():
    try:
        import importlib.util
        if importlib.util.find_spec('sam2') is None or importlib.util.find_spec('torch') is None: return False
    except Exception:
        return False
    return os.path.exists(os.path.join(MODELOS_DIR, 'sam2.1_hiera_large.pt')) or \
        os.path.exists(os.path.join(MODELOS_DIR, 'sam2.1_hiera_base_plus.pt'))

# ---------------------------------------------------------------- modo leve x completo
# Uma escolha so: EDIT_MODO=leve|completo. Rodando pelo lancador do kit (kit py ...), ele ja vem com o modo
# que o instalador escolheu (EDIT_MODO e ZIMKIT_MODO). Sem variavel, vale <skill>/config_maquina.json
# ({"modo": "leve"}); sem nada disso, decide pela maquina.
def modo():
    for var in ('EDIT_MODO', 'ZIMKIT_MODO'):
        m = (os.environ.get(var) or '').strip().lower()
        if m in ('leve', 'completo'): return m
    try:
        m = json.load(open(os.path.join(SKILL, 'config_maquina.json'), encoding='utf-8')).get('modo', '')
        if m in ('leve', 'completo'): return m
    except Exception:
        pass
    dev = dispositivo()
    if _sam_instalado() and (dev == 'cuda' or (dev == 'mps' and ram_gb() >= 15)):
        return 'completo'
    return 'leve'

MODO = modo()
_PERFIS = {
    #            transcricao                     recorte   gradacao  motion blur
    'leve':     {'whisper': 'small',    'sam': False, 'gpu': False, 'mb_max': 4},
    'completo': {'whisper': 'large-v3', 'sam': True,  'gpu': True,  'mb_max': 16},
}
PERFIL = dict(_PERFIS[MODO])
# modelo do Whisper: EDIT_WHISPER (troca manual) > o que o kit instalou (ZIMKIT_WHISPER) > o do modo
PERFIL['whisper'] = os.environ.get('EDIT_WHISPER') or os.environ.get('ZIMKIT_WHISPER') or PERFIL['whisper']
if os.environ.get('EDIT_MB_MAX'): PERFIL['mb_max'] = max(1, int(os.environ['EDIT_MB_MAX']))

def whisper_local(nome):
    """pasta local do modelo do Whisper instalado pelo kit (nada de download), ou o proprio nome
    (o faster-whisper baixa na 1a vez) quando o modelo nao esta na pasta do kit"""
    if nome == os.environ.get('ZIMKIT_WHISPER') and os.path.isdir(os.environ.get('ZIMKIT_WHISPER_PATH', '')):
        return os.environ['ZIMKIT_WHISPER_PATH']
    d = os.path.join(os.environ.get('ZIMKIT_WHISPER_DIR', ''), f'whisper-{nome}')
    if os.environ.get('ZIMKIT_WHISPER_DIR') and os.path.isdir(d):
        return d
    return nome

def sam_modelo():
    """'l' (large, melhor) ou 'b+' (base_plus, mais rapido): EDIT_SAM > o que o kit instalou > large"""
    m = (os.environ.get('EDIT_SAM') or '').strip().lower()
    if m in ('l', 'b+'): return m
    return 'b+' if os.environ.get('ZIMKIT_SAM2_MODELO', '').lower() in ('base_plus', 'b+') else 'l'

def usa_gpu_na_imagem():
    """gradacao na GPU so no modo completo e se houver GPU"""
    return PERFIL['gpu'] and dispositivo() != 'cpu'

# memoria medida por processo de render (M1 Pro, fonte 1080p): ver RELATORIO.md do kit
MEM_POR_PROCESSO_GB = float(os.environ.get('EDIT_MEM_PROCESSO', '1.1'))

def workers_seguros():
    """processos de render que cabem na maquina sem travar: nucleos - 2, limitado pela RAM
    (deixa ~4 GB para o sistema e o Claude; no leve, no maximo 1 processo a cada 3 GB, como pede o kit)
    e por um teto do modo. EDIT_WORKERS=N fixa o numero."""
    if os.environ.get('EDIT_WORKERS', '').isdigit():
        return max(1, int(os.environ['EDIT_WORKERS']))
    n = os.cpu_count() or 4
    por_ram = int(max(1.0, ram_gb() - 4.0) // MEM_POR_PROCESSO_GB)
    if MODO == 'leve':
        por_ram = min(por_ram, int(ram_gb() // 3))
    teto = 4 if MODO == 'leve' else 10
    w = max(1, min(n - 2, por_ram, teto))
    if usa_gpu_na_imagem() and dispositivo() == 'cuda':
        w = min(w, int(os.environ.get('EDIT_WORKERS_GPU', '10')))   # cada processo abre um contexto CUDA (~0,5 GB)
    return w

# ---------------------------------------------------------------- video
def info_video(path=None):
    """largura, altura, fps (fracao), numero de quadros. Cacheado em video.json do projeto."""
    path = path or SRC
    if not os.path.exists(path):
        raise SystemExit(f'Video nao encontrado: {path}\nCrie o projeto antes com novo_projeto.py.')
    cache = caminho('video.json')
    if os.path.exists(cache):
        try:
            d = json.load(open(cache))
            if d.get('src') == os.path.abspath(path) and d.get('mtime') == os.path.getmtime(path):
                d['fps'] = Fraction(d['fps']); return d
        except Exception:
            pass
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

def carimbo_fonte():
    """identidade do video de trabalho, gravada em faces.json e cortes.json para pegar arquivo velho"""
    return {'fonte': os.path.basename(SRC), 'fonte_mtime': os.path.getmtime(SRC) if os.path.exists(SRC) else 0}

def conferir_carimbo(d, arquivo, refazer):
    """avisa (e para) se o json foi feito para outro video (ex.: antes do corte)"""
    if 'fonte' not in d: return
    if d.get('fonte') != os.path.basename(SRC) or abs(d.get('fonte_mtime', 0) - os.path.getmtime(SRC)) > 1:
        raise SystemExit(f'{arquivo} foi feito para outro video ({d.get("fonte")}). Rode de novo: {refazer}')
