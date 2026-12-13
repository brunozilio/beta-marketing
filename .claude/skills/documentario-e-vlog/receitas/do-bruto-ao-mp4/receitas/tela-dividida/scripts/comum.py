"""Peças comuns dos scripts da tela dividida: caminhos, ffmpeg, perfil, vagas de som e pesos do SAM.

Nada aqui depende de qual Python está no PATH: o lançador `td` escolhe o Python certo e chama
`scripts/td.py`, que importa este módulo.
"""
import json
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(AQUI)
# dados que valem entre vídeos (perfil, histórico do sorteio): dentro do kit instalado, ou ~/.edit-falando/dados/tela-dividida
CASA = os.path.expanduser(os.environ.get('TELA_DIVIDIDA_CASA') or (os.path.join(os.environ['ZIMKIT_HOME'], 'dados', 'tela-dividida') if os.environ.get('ZIMKIT_HOME') else '~/.edit-falando/dados/tela-dividida'))
KIT_MODO = os.environ.get('ZIMKIT_MODO', '')                              # leve ou completo (instalador do kit)
MODOS = ('rapido', 'premium')

def avisar(msg):
    print('AVISO: ' + msg, file=sys.stderr, flush=True)

def parar(msg):
    sys.exit('ERRO: ' + msg)

def exigir_assets():
    """A pasta assets/ (estilos, modelo de cena, fontes, vagas de som) não vem nesta cópia do kit: para cedo e diz onde pôr."""
    d = os.path.join(SKILL, 'assets')
    if not os.path.isfile(os.path.join(d, 'estilos.json')):
        parar(f'falta a pasta assets/ da tela dividida (estilos.json, template/, fontes, vagas_sfx.json, perfil-modelo.json). '
              f'Ela não está nesta cópia do kit: coloque a pasta assets/ do kit completo em {d} e rode de novo.')

# ── ffmpeg e ffprobe ───────────────────────────────────────────────────
def _pastas_bin():
    pastas = [os.environ.get('TD_FFMPEG_DIR', ''), os.path.join(SKILL, 'bin'),
              os.path.join(SKILL, '..', '..', 'bin'), os.path.join(SKILL, '..', '..', 'comum', 'bin'),
              os.path.expanduser('~/.edit-falando/bin'), '/opt/homebrew/bin', '/usr/local/bin']
    return [os.path.abspath(p) for p in pastas if p]

def binario(nome):
    """Caminho do ffmpeg/ffprobe: o do kit (variável FFMPEG/FFPROBE), o PATH, depois as pastas do kit e do Homebrew"""
    e = os.environ.get(nome.upper())
    if e and os.path.isfile(e):
        return e
    p = shutil.which(nome)
    if p:
        return p
    for d in _pastas_bin():
        for n in (nome, nome + '.exe'):
            c = os.path.join(d, n)
            if os.path.isfile(c) and os.access(c, os.X_OK):
                return c
    return None

def preparar_path():
    """Põe a pasta do ffmpeg no PATH deste processo (o node e os filhos herdam)."""
    ff = binario('ffmpeg')
    if ff:
        d = os.path.dirname(ff)
        if d not in os.environ.get('PATH', '').split(os.pathsep):
            os.environ['PATH'] = d + os.pathsep + os.environ.get('PATH', '')
    return ff

FFMPEG = preparar_path() or 'ffmpeg'
FFPROBE = binario('ffprobe') or 'ffprobe'

def sh(*a, **kw):
    return subprocess.run([str(x) for x in a], capture_output=True, text=True, check=True, **kw).stdout

def ffprobe_json(arq):
    return json.loads(sh(FFPROBE, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', arq))

# ── projeto ────────────────────────────────────────────────────────────
def pasta_projeto(p):
    return os.path.abspath(os.path.expanduser(p))

def ler_projeto(P):
    f = os.path.join(P, 'dados', 'projeto.json')
    if not os.path.exists(f):
        parar(f'não achei {f}. Crie o projeto primeiro com: td novo --video ... --projeto {P}')
    return json.load(open(f, encoding='utf-8'))

def gravar_projeto(P, pj):
    json.dump(pj, open(os.path.join(P, 'dados', 'projeto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(P, 'dados', 'projeto.js'), 'w', encoding='utf-8').write('window.PROJETO = ' + json.dumps(pj, ensure_ascii=False) + ';\n')

MOTIVOS_JSON = [('Expecting value', 'falta um valor (vírgula sobrando antes de ] ou }?)'),
                ('Expecting property name enclosed in double quotes', 'nome de campo sem aspas duplas, ou vírgula sobrando antes de }'),
                ("Expecting ',' delimiter", 'falta uma vírgula entre dois itens'), ("Expecting ':' delimiter", 'falta os dois-pontos depois do nome do campo'),
                ('Unterminated string', 'aspas abertas e não fechadas'), ('Invalid control character', 'quebra de linha dentro de um texto'),
                ('Extra data', 'sobrou coisa depois do fim do arquivo (uma chave } a mais?)')]

def checar_plano_json(P):
    """O plano curto (cenas.json) tem de ser JSON válido; o erro sai com linha e coluna, em português."""
    f = os.path.join(P, 'cenas.json')
    if not os.path.exists(f):
        return False
    try:
        json.load(open(f, encoding='utf-8'))
    except json.JSONDecodeError as e:
        motivo = next((m for k, m in MOTIVOS_JSON if e.msg.startswith(k)), e.msg)
        linha = e.doc.splitlines()[e.lineno - 1] if e.lineno - 1 < len(e.doc.splitlines()) else ''
        parar(f'o cenas.json não é um JSON válido na linha {e.lineno}, coluna {e.colno}: {motivo}.\n  {linha.strip()[:120]}\n'
              'JSON só aceita aspas duplas, sem comentário e sem vírgula depois do último item.')
    return True

# ── perfil (quem publica) ──────────────────────────────────────────────
PERFIL_PADRAO = os.path.join(CASA, 'perfil.json')

def ler_perfil(caminho=None):
    """Perfil de quem publica. Ordem: --perfil, CASA/perfil.json, modelo do kit."""
    modelo = json.load(open(os.path.join(SKILL, 'assets', 'perfil-modelo.json'), encoding='utf-8'))
    f = os.path.expanduser(caminho) if caminho else PERFIL_PADRAO
    dados = {}
    if os.path.exists(f):
        dados = json.load(open(f, encoding='utf-8'))
    elif caminho:
        parar(f'perfil não encontrado: {f}')
    out = {k: v for k, v in modelo.items() if not k.startswith('_')}
    for k, v in dados.items():
        if k.startswith('_'):
            continue
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = {**out[k], **v}
        else:
            out[k] = v
    out['_origem'] = f if os.path.exists(f) else 'modelo do kit (rode: td perfil)'
    return out

# ── vagas de efeito sonoro ─────────────────────────────────────────────
EXT_AUDIO = ('.wav', '.mp3', '.aif', '.aiff', '.flac', '.m4a', '.ogg')

def vagas():
    return json.load(open(os.path.join(SKILL, 'assets', 'vagas_sfx.json'), encoding='utf-8'))

def pastas_sfx(P=None):
    """Onde procurar o arquivo de cada vaga, nesta ordem."""
    ps = []
    if P:
        ps.append(os.path.join(P, 'sfx'))                                  # sons do próprio comprador (Epidemic etc.)
    if os.environ.get('TD_SFX_DIR'):
        ps.append(os.environ['TD_SFX_DIR'])
    ps.append(os.path.join(CASA, 'sfx'))                                   # sons pessoais, valem para todo projeto
    if os.environ.get('ZIMKIT_HOME'):
        ps.append(os.path.join(os.environ['ZIMKIT_HOME'], 'sfx', 'vagas'))  # pack do kit instalado (o instalador copia)
    ps += [os.path.join(SKILL, '..', '..', 'sfx', 'vagas'),                # pack no layout do kit baixado (kit/sfx/vagas)
           os.path.join(SKILL, 'assets', 'sfx', 'vagas'),                  # pack copiado para dentro da skill
           os.path.join(SKILL, 'assets', 'sfx')]
    return [os.path.abspath(p) for p in ps]

def achar_sfx(nome, P=None):
    """Arquivo para a vaga `nome` (ou um dos apelidos dela). Devolve (caminho, pasta) ou (None, None)."""
    tab = vagas().get('vagas', {})
    nomes = [nome] + tab.get(nome, {}).get('apelidos', [])
    for pasta in pastas_sfx(P):
        if not os.path.isdir(pasta):
            continue
        arqs = os.listdir(pasta)
        for n in nomes:
            for a in arqs:
                base, ext = os.path.splitext(a)
                if base == n and ext.lower() in EXT_AUDIO:
                    return os.path.join(pasta, a), pasta
    return None, None

# ── pesos do SAM 2.1 (só modo premium) ─────────────────────────────────
PESOS = {'l': 'sam2.1_hiera_large.pt', 'b+': 'sam2.1_hiera_base_plus.pt'}

def pastas_pesos():
    ps = [os.environ.get('ZIMKIT_SAM2_DIR', ''), os.environ.get('SAM2_CKPT', ''), os.path.join(CASA, 'modelos'), os.path.join(SKILL, 'modelos'),
          os.path.join(SKILL, '..', '..', 'modelos'), '~/.edit-falando/modelos'] + \
         [os.path.join(q, 'acervo', 'modelos') for q in [os.path.abspath(os.path.join(SKILL, *['..'] * k)) for k in range(1, 10)]
          if os.path.isdir(os.path.join(q, '.claude'))][:1]
    return [os.path.abspath(os.path.expanduser(p)) for p in ps if p]

def achar_pesos(modelo='l', pasta=None):
    nome = PESOS[modelo]
    for d in ([os.path.abspath(os.path.expanduser(pasta))] if pasta else []) + pastas_pesos():
        f = os.path.join(d, nome)
        if os.path.exists(f):
            return f
    return None

# ── node e playwright ──────────────────────────────────────────────────
def node():
    if os.environ.get('ZIMKIT_NODE') and os.path.exists(os.environ['ZIMKIT_NODE']):
        return os.environ['ZIMKIT_NODE']
    return shutil.which('node') or next((p for p in ['/opt/homebrew/bin/node', '/usr/local/bin/node'] if os.path.exists(p)), None)

def pasta_playwright():
    """Pasta node_modules que tem o playwright (a do kit primeiro)."""
    ps = [os.path.join(AQUI, 'node_modules'), os.environ.get('ZIMKIT_NODE_MODULES', ''), os.environ.get('NODE_PATH', '').split(os.pathsep)[0],
          os.environ.get('TD_NODE_MODULES', ''), os.path.join(CASA, 'node_modules'),
          os.path.join(SKILL, '..', '..', 'comum', 'node_modules')]
    for p in ps:
        if p and os.path.isdir(os.path.join(p, 'playwright')):
            return os.path.abspath(p)
    return None

def cpu():
    return os.cpu_count() or 4

def recortes_faltando(P, pj):
    """True quando a pasta cut/ não tem um recorte para cada quadro (a cabeça não atravessaria a emenda)."""
    d = os.path.join(P, 'cut')
    n = len([f for f in os.listdir(d) if f.endswith('.webp')]) if os.path.isdir(d) else 0
    return n < int(pj.get('quadros', 0)) or not pj.get('recorte_caixa')

# ── transcrição (faster-whisper) ───────────────────────────────────────
def whisper(nome=None):
    """Modelo, dispositivo e tipo. Com o kit instalado usa o modelo local dele (sem baixar nada).

    nome=None usa o modelo ativo do kit. Com um nome ('medium', 'large-v3'), usa esse se o kit tiver a
    pasta dele (modelos/whisper-<nome>); senão, o ativo. Fora do kit, baixa o modelo pelo nome.
    """
    from faster_whisper import WhisperModel
    caminho = os.environ.get('ZIMKIT_WHISPER_PATH')
    if nome and os.environ.get('ZIMKIT_WHISPER_DIR'):
        alt = os.path.join(os.environ['ZIMKIT_WHISPER_DIR'], 'whisper-' + nome)
        if os.path.isdir(alt):
            caminho = alt
        else:
            nome = None
    if caminho and os.path.isdir(caminho):
        nome = os.path.basename(caminho).replace('whisper-', '')
    nome = nome or os.environ.get('ZIMKIT_WHISPER') or 'medium'
    disp = os.environ.get('ZIMKIT_WHISPER_DISPOSITIVO')
    if not disp:
        disp = 'cpu'
        if KIT_MODO != 'leve':
            try:
                import torch
                if torch.cuda.is_available():
                    disp = 'cuda'
            except Exception:
                pass
    alvo = caminho if caminho and os.path.isdir(caminho) else nome
    try:
        return WhisperModel(alvo, device=disp, compute_type='float16' if disp == 'cuda' else 'int8'), nome, disp
    except Exception:
        if disp == 'cpu':
            raise
        return WhisperModel(alvo, device='cpu', compute_type='int8'), nome, 'cpu'

def premium_disponivel():
    """O modo premium precisa de torch + sam2 + pesos. No kit em modo leve eles não existem."""
    if KIT_MODO == 'leve':
        return False, 'o kit foi instalado no modo leve (sem SAM). Para usar o premium, instale o modo completo: kit completo'
    try:
        import importlib.util
        if not importlib.util.find_spec('torch') or not importlib.util.find_spec('sam2'):
            return False, 'faltam torch e sam2 (modo premium)'
    except Exception:
        return False, 'faltam torch e sam2 (modo premium)'
    if not achar_pesos(os.environ.get('ZIMKIT_SAM2_MODELO', 'large') == 'base_plus' and 'b+' or 'l') and not achar_pesos('b+'):
        return False, 'pesos do SAM 2.1 não encontrados'
    return True, ''
