# Base do motor de podcast: caminhos do projeto, ffmpeg, leitura de audio, energia, json.
# O projeto e a pasta atual (ou PODCAST_PROJETO). Tudo que o motor grava fica dentro dela.
import os, sys, json, shutil, subprocess
import numpy as np

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

MOTOR = os.path.dirname(os.path.abspath(__file__))
RECEITA = os.path.dirname(MOTOR)
SKILL = os.path.dirname(os.path.dirname(RECEITA))
FONTES_DIR = os.path.join(SKILL, 'receitas', 'edit-falando', 'assets', 'fontes')
PROJ = os.path.abspath(os.environ.get('PODCAST_PROJETO', os.getcwd()))

FF = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or 'ffmpeg'
FFPROBE = os.environ.get('FFPROBE') or shutil.which('ffprobe') or 'ffprobe'
MODO = os.environ.get('ZIMKIT_MODO', 'leve')

SR = 16000            # analise e transcricao
SR_MESTRE = 48000     # audio de saida
HOP = 0.01            # janela de energia: 10 ms

def caminho(*p):
    return os.path.join(PROJ, *p)

def pasta(*p):
    d = caminho(*p)
    os.makedirs(d, exist_ok=True)
    return d

def ler_json(nome, padrao=None):
    try:
        with open(caminho(nome), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return padrao

def gravar_json(nome, d):
    p = caminho(nome)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)

def precisa(nome, passo):
    d = ler_json(nome)
    if d is None:
        raise SystemExit(f'Falta {nome}: rode {passo} antes.')
    return d

def hms(t):
    t = max(0.0, float(t))
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}' if h >= 1 else f'{int(m):02d}:{s:05.2f}'

def seg(t):
    """'1:02:03.5', '02:03.5', '123.5' -> segundos"""
    if isinstance(t, (int, float)):
        return float(t)
    partes = [float(x) for x in str(t).strip().replace(',', '.').split(':')]
    s = 0.0
    for x in partes:
        s = s * 60 + x
    return s

def rodar(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, **kw)
    if r.returncode != 0:
        raise SystemExit('ffmpeg falhou:\n' + ' '.join(map(str, cmd))[:400] + '\n' + r.stderr.decode(errors='replace')[-1500:])
    return r

def sondar(arq):
    """{dur, video: {w, h, fps, rot} | None, audio: {canais, sr} | None}"""
    r = subprocess.run([FFPROBE, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', arq], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'Nao consegui abrir {arq}: ' + r.stderr.decode(errors='replace')[:300])
    d = json.loads(r.stdout)
    v = next((s for s in d.get('streams', []) if s.get('codec_type') == 'video'
              and not s.get('disposition', {}).get('attached_pic')), None)
    a = next((s for s in d.get('streams', []) if s.get('codec_type') == 'audio'), None)
    out = {'dur': float(d.get('format', {}).get('duration') or 0), 'video': None, 'audio': None}
    if v:
        num, den = (v.get('avg_frame_rate') or v.get('r_frame_rate') or '30/1').split('/')
        fps = float(num) / float(den or 1) if float(den or 1) else 30.0
        rot = 0
        for sd in v.get('side_data_list', []) or []:
            if 'rotation' in sd:
                rot = int(sd['rotation'])
        rot = int(v.get('tags', {}).get('rotate', rot) or rot)
        w, h = int(v['width']), int(v['height'])
        if abs(rot) % 180 == 90:
            w, h = h, w
        hdr = v.get('color_transfer') in ('arib-std-b67', 'smpte2084')
        out['video'] = {'w': w, 'h': h, 'fps': round(fps, 3), 'rot': rot, 'hdr': hdr}
    if a:
        out['audio'] = {'canais': int(a.get('channels', 1)), 'sr': int(a.get('sample_rate', 48000))}
    return out

def ler_audio(arq, sr=SR, canal=None, ini=None, dur=None):
    """audio como float32 mono. canal: indice do canal (None = mistura todos)"""
    cmd = [FF, '-v', 'error']
    if ini is not None:
        cmd += ['-ss', f'{max(0.0, ini):.3f}']
    if dur is not None:
        cmd += ['-t', f'{dur:.3f}']
    cmd += ['-i', arq, '-map', '0:a:0']
    if canal is not None:
        cmd += ['-af', f'pan=mono|c0=c{int(canal)}']
    else:
        cmd += ['-ac', '1']
    cmd += ['-ar', str(sr), '-f', 'f32le', '-']
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'Nao consegui ler o audio de {arq}: ' + r.stderr.decode(errors='replace')[:300])
    return np.frombuffer(r.stdout, np.float32).copy()

def gravar_wav(arq, x, sr):
    x = np.clip(np.asarray(x, np.float32), -1, 1)
    rodar([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', arq],
          input=x.tobytes())

def energia_db(x, sr=SR):
    h = int(sr * HOP)
    n = len(x) // h
    if n == 0:
        return np.zeros(0)
    e = np.sqrt((x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(axis=1))
    return 20 * np.log10(e + 1e-9)

def limiar(db):
    """fala acima do limiar: 8 dB acima do ruido de fundo ou 30 dB abaixo da fala alta (o que for maior)"""
    piso = float(np.percentile(db, 5))
    ref = float(np.percentile(db, 95))
    thr = max(piso + 8.0, ref - 30.0)
    thr = min(thr, ref - 15.0)
    return thr, piso, ref

def runs(mask):
    """[(i0, i1)] dos trechos True"""
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(np.int8))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def suavizar(mask, juntar=0.3, minimo=0.25, hop=HOP):
    """fecha buracos menores que `juntar` s e apaga ilhas menores que `minimo` s"""
    m = np.asarray(mask, bool).copy()
    for a, b in runs(~m):
        if a > 0 and b < len(m) and (b - a) * hop < juntar:
            m[a:b] = True
    for a, b in runs(m):
        if (b - a) * hop < minimo:
            m[a:b] = False
    return m

def intervalos(mask, hop=HOP):
    return [(round(a * hop, 3), round(b * hop, 3)) for a, b in runs(mask)]

def uniao(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]

def pasta_modelos():
    base = os.environ.get('ZIMKIT_WHISPER_DIR')
    return base or os.path.join(os.environ.get('ZIMKIT_HOME', os.path.expanduser('~/.edit-falando')), 'modelos')

class Transcritor:
    """Whisper com tempo por palavra, no motor mais rapido que a maquina tiver:
    Mac com chip Apple: MLX na placa (large-v3-turbo); NVIDIA: faster-whisper float16; senao CPU int8.
    PODCAST_WHISPER=cpu forca o faster-whisper; --modelo escolhe o modelo do faster-whisper."""

    def __init__(self, nome=None):
        self.mlx = None
        mlx_dir = os.path.join(pasta_modelos(), 'mlx-whisper-large-v3-turbo')
        if sys.platform == 'darwin' and not nome and os.environ.get('PODCAST_WHISPER') != 'cpu' \
                and os.path.isfile(os.path.join(mlx_dir, 'weights.safetensors')):
            try:
                import mlx_whisper  # noqa: F401
                self.mlx, self.nome, self.disp = mlx_dir, 'large-v3-turbo', 'mlx'
                return
            except Exception:
                pass
        from faster_whisper import WhisperModel
        nome = nome or os.environ.get('ZIMKIT_WHISPER') or ('large-v3' if MODO == 'completo' else 'medium')
        local = os.path.join(pasta_modelos(), f'whisper-{nome}')
        if not os.path.isdir(local):
            local = os.environ.get('ZIMKIT_WHISPER_PATH') or nome
        disp = os.environ.get('ZIMKIT_WHISPER_DISPOSITIVO', 'cpu')
        try:
            self.m = WhisperModel(local, device=disp, compute_type='float16' if disp == 'cuda' else 'int8')
        except Exception:
            disp = 'cpu'
            self.m = WhisperModel(local, device='cpu', compute_type='int8')
        self.nome, self.disp = nome, disp

    def velocidade(self):
        """segundos de processamento por segundo de audio (estimativa)"""
        return {'mlx': 0.06, 'cuda': 0.08}.get(self.disp, 1.4 if self.nome == 'large-v3' else 0.5)

    @staticmethod
    def _eco(texto, termos):
        """segmento que so repete os termos do prompt (alucinacao classica do Whisper em silencio)"""
        import re
        n = lambda t: re.sub(r'[^0-9a-zà-ú]+', ' ', str(t).lower()).split()
        t, p = n(texto), set(n(termos))
        return bool(t) and bool(p) and all(w in p for w in t)

    def palavras(self, x, idioma='pt', termos='', offset=0.0):
        """x: float32 mono 16 kHz. -> [{p, ini, fim}] (tempo somado ao offset)"""
        out = []
        if self.mlx:
            import mlx_whisper
            r = mlx_whisper.transcribe(np.ascontiguousarray(x, dtype=np.float32), path_or_hf_repo=self.mlx,
                                       language=idioma, word_timestamps=True, condition_on_previous_text=False,
                                       initial_prompt=termos or None, verbose=None)
            for s in r.get('segments', []):
                if (s.get('no_speech_prob', 0) > 0.8 and s.get('avg_logprob', 0) < -1.0) or \
                        self._eco(s.get('text', ''), termos):
                    continue
                for w in s.get('words', []) or []:
                    p = str(w['word']).strip()
                    if p:
                        out.append({'p': p, 'ini': round(w['start'] + offset, 3), 'fim': round(w['end'] + offset, 3)})
            return out
        segs, _ = self.m.transcribe(np.ascontiguousarray(x, dtype=np.float32), language=idioma, word_timestamps=True,
                                    vad_filter=False, condition_on_previous_text=False, initial_prompt=termos or None)
        for s in segs:
            if (s.no_speech_prob > 0.8 and s.avg_logprob < -1.0) or self._eco(s.text, termos):
                continue
            for w in (s.words or []):
                p = w.word.strip()
                if p:
                    out.append({'p': p, 'ini': round(w.start + offset, 3), 'fim': round(w.end + offset, 3)})
        return out

def workers(max_n=6):
    n = os.cpu_count() or 4
    return max(1, min(max_n, n - 2))
