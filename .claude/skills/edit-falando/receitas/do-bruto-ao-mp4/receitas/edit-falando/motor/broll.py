# B-roll do Pexels (banco de videos gratis, uso comercial permitido) com a chave GRATIS do proprio usuario.
# Rode de dentro da pasta do projeto.
#
#   python <skill>/motor/broll.py buscar "termo em ingles" [--n 6] [--min 3] [--horizontal]
#       Lista os candidatos (vertical primeiro, resolucao e duracao boas) e grava broll/candidatos/<termo>.jpg
#       com uma miniatura numerada de cada um: OLHE a folha antes de escolher (lugar e assunto certos).
#   python <skill>/motor/broll.py baixar ID --nome dinheiro [--x 0.5] [--inicio 0] [--dur 4] [--rapido]
#       Baixa o video ID do Pexels, recorta para 9:16 (1080x1920) no fps do projeto, sem som -> broll/dinheiro.mp4.
#       --x: onde fica o recorte num video deitado (0 = esquerda, 0,5 = centro, 1 = direita).
#       Credito, link e licenca vao para broll.json e broll/CREDITOS.txt (para a descricao do post).
#   python <skill>/motor/broll.py auto "termo" --nome dinheiro       busca e baixa o melhor candidato de uma vez
#   python <skill>/motor/broll.py creditos                           imprime os creditos de todos os clipes
# No roteiro: C.CenaClipe(t0, t1, 'broll/dinheiro.mp4', inicio=0.0) na lista CENAS.
#
# Chave: variavel PEXELS_API_KEY (ou o arquivo pexels_chave.txt em $ZIMKIT_HOME/dados/edit-falando/).
# Sem chave, o script explica como criar e sai sem erro (o video sai normal, so sem B-roll).
# Cache: broll/cache/ guarda as buscas e os arquivos originais (buscar de novo nao gasta pedido nem download).
# Fps: clipe com fps igual ou maior que o do projeto so perde quadros; menor (24 -> 30) e interpolado (minterpolate,
# mais lento; --rapido repete quadros). Nunca camera lenta: o clipe roda sempre a 1,0x.
import os, sys, json, re, time, hashlib, argparse, subprocess, urllib.request, urllib.parse, urllib.error, ssl
from fractions import Fraction
import config

API = os.environ.get('PEXELS_API_BASE', '(link)').rstrip('/')
UA = 'edit-falando/1.0 (+(link))'
LICENCA = ('Licenca Pexels: uso gratis, inclusive comercial; pode editar; credito nao e obrigatorio, mas o Pexels '
           'pede quando possivel. Nao pode: vender o clipe sem alteracao, sugerir que alguem do video apoia '
           'voce ou sua marca, mostrar pessoa reconhecivel de forma ofensiva.')
LICENCA_URL = '(link)'
SAIDA_W, SAIDA_H = 1080, 1920

SEM_CHAVE = """Para buscar B-roll eu preciso da sua chave GRATIS do Pexels (banco de videos gratuito, uso comercial permitido).
Como criar (uns 2 minutos):
  1. Entre em (link) e clique em "Get Started" (crie a conta gratis, se nao tiver).
  2. Responda o formulario curto (ex.: projeto "Edicao dos meus videos", uso pessoal) e copie a chave que aparece.
  3. Cole no chat do Claude: "minha chave do Pexels e COLE_A_CHAVE". O Claude guarda a chave no kit para voce.
Sem a chave o video sai normal, so sem B-roll.
(Para o Claude: grave com o comando  kit pexels-chave CHAVE  e nunca repita a chave na resposta.)"""

# ------------------------------------------------------------------ chave e pedidos
def chave():
    k = (os.environ.get('PEXELS_API_KEY') or '').strip()
    if k: return k
    if os.environ.get('ZIMKIT_HOME'):
        p = os.path.join(os.environ['ZIMKIT_HOME'], 'dados', 'edit-falando', 'pexels_chave.txt')
        try:
            k = open(p, encoding='utf-8').read().strip()
            if k: return k
        except OSError:
            pass
    return None

def _ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()

def pedir(url, k, binario=False, destino=None):
    req = urllib.request.Request(url, headers={'Authorization': k, 'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=60, context=_ctx() if url.startswith('https') else None) as r:
            if destino:
                tmp = destino + '.parcial'
                with open(tmp, 'wb') as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        f.write(b)
                os.replace(tmp, destino)
                return destino
            dados = r.read()
            return dados if binario else json.loads(dados.decode('utf-8'))
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise SystemExit('O Pexels recusou a chave (erro %d). Copie a chave de novo em '
                             '(link) e cole no chat do Claude (ele grava com: kit pexels-chave CHAVE).' % e.code)
        if e.code == 429:
            raise SystemExit('Limite de pedidos do Pexels atingido (200 por hora). Espere um pouco e tente de novo; '
                             'os clipes ja baixados continuam em broll/.')
        raise SystemExit(f'O Pexels respondeu com erro {e.code}. Tente de novo em alguns minutos.')
    except urllib.error.URLError as e:
        raise SystemExit(f'Sem conexao com o Pexels ({e.reason}). Confira a internet e tente de novo.')

def pasta(*p):
    d = config.caminho('broll', *p)
    os.makedirs(d, exist_ok=True)
    return d

def slug(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] or 'clipe'

def fps_projeto():
    try:
        return config.info_video()['fps']
    except SystemExit:
        return Fraction(30)

# ------------------------------------------------------------------ escolha
def melhor_arquivo(v, fps_alvo):
    """arquivo do video que serve para 1080x1920 sem ser enorme: o menor que cobre a saida; senao o maior"""
    fs = [f for f in v.get('video_files', []) if (f.get('file_type') or 'video/mp4') == 'video/mp4'
          and f.get('width') and f.get('height') and f.get('link')]
    if not fs: return None
    def cobre(f):
        w, h = f['width'], f['height']
        esc = max(SAIDA_W / w, SAIDA_H / h)                # escala para cobrir 1080x1920
        return esc <= 1.0001
    bons = [f for f in fs if cobre(f)]
    if bons:
        bons.sort(key=lambda f: (f['width'] * f['height'], -(f.get('fps') or 0)))
        return bons[0]
    return max(fs, key=lambda f: f['width'] * f['height'])

def pontuar(v, ordem, fps_alvo, min_dur):
    f = melhor_arquivo(v, fps_alvo)
    if f is None: return None
    w, h = v.get('width') or f['width'], v.get('height') or f['height']
    s = 0.0
    if h > w * 1.2: s += 3                                   # em pe
    elif h >= w * 0.95: s += 1
    esc = max(SAIDA_W / f['width'], SAIDA_H / f['height'])
    if esc <= 1.0001: s += 2                                 # resolucao cobre a saida sem ampliar
    elif esc > 1.6: s -= 2                                   # ia ficar mole
    if (v.get('duration') or 0) >= max(min_dur, 4): s += 1
    if (f.get('fps') or 0) >= float(fps_alvo) - 0.5: s += 1
    s -= ordem * 0.05                                        # desempate: a ordem de relevancia do Pexels
    return s, f

def buscar_api(termo, k, n, horizontal=False, novo=False):
    q = {'query': termo, 'per_page': max(n * 3, 15), 'size': 'medium'}
    if not horizontal: q['orientation'] = 'portrait'
    url = f'{API}/videos/search?' + urllib.parse.urlencode(q)
    h = hashlib.sha1(url.encode()).hexdigest()[:12]
    cache = os.path.join(pasta('cache'), f'busca_{h}.json')
    if os.path.exists(cache) and not novo:
        return json.load(open(cache, encoding='utf-8')), True
    d = pedir(url, k)
    json.dump(d, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    return d, False

def candidatos(termo, k, n=6, min_dur=3.0, horizontal=False, novo=False):
    d, do_cache = buscar_api(termo, k, n, horizontal, novo)
    vids = d.get('videos', [])
    if not vids and not horizontal:                          # quase nada em pe: tenta deitado (recorta)
        d, do_cache = buscar_api(termo, k, n, True, novo); vids = d.get('videos', [])
    fa = fps_projeto()
    out = []
    for i, v in enumerate(vids):
        if (v.get('duration') or 0) < min_dur: continue
        r = pontuar(v, i, fa, min_dur)
        if r: out.append((r[0], v, r[1]))
    out.sort(key=lambda x: -x[0])
    for v in vids:                                           # guarda os detalhes para o baixar nao pedir de novo
        json.dump(v, open(os.path.join(pasta('cache'), f'video_{v["id"]}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return out[:n], do_cache

def folha(termo, cands, k):
    """miniaturas numeradas de cada candidato numa imagem (para o Claude olhar antes de escolher)"""
    try:
        import numpy as np, cv2
    except Exception:
        return None
    ims = []
    for i, (s, v, f) in enumerate(cands, 1):
        url = v.get('image') or ((v.get('video_pictures') or [{}])[0].get('picture'))
        im = None
        if url:
            p = os.path.join(pasta('cache'), f'mini_{v["id"]}.jpg')
            try:
                if not os.path.exists(p): pedir(url, k, destino=p)
                im = cv2.imread(p)
            except SystemExit:
                im = None
        if im is None: im = np.zeros((480, 270, 3), np.uint8)
        h = 480; w = max(1, int(im.shape[1] * h / im.shape[0]))
        im = cv2.resize(im, (w, h))
        if w > 480: x0 = (w - 480) // 2; im = im[:, x0:x0 + 480]
        cv2.rectangle(im, (0, 0), (im.shape[1], 38), (0, 0, 0), -1)
        cv2.putText(im, f'{i}  id {v["id"]}  {v.get("duration", 0)}s  {f["width"]}x{f["height"]}', (8, 26),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        ims.append(im)
    if not ims: return None
    linhas = [np.hstack(ims[j:j + 3]) for j in range(0, len(ims), 3)]
    L = max(l.shape[1] for l in linhas)
    linhas = [np.pad(l, ((0, 0), (0, L - l.shape[1]), (0, 0))) for l in linhas]
    out = os.path.join(pasta('candidatos'), f'{slug(termo)}.jpg')
    cv2.imwrite(out, np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return out

# ------------------------------------------------------------------ baixar e preparar
def video_por_id(vid, k):
    p = os.path.join(pasta('cache'), f'video_{vid}.json')
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    v = pedir(f'{API}/videos/videos/{vid}', k)
    json.dump(v, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return v

def sondar(path):
    r = subprocess.run([config.FFPROBE, '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,avg_frame_rate,r_frame_rate:format=duration', '-of', 'json', path],
                       capture_output=True, text=True)
    d = json.loads(r.stdout or '{}')
    s = (d.get('streams') or [{}])[0]
    def fr(x):
        try: n, m = x.split('/'); return Fraction(int(n), int(m)) if int(m) else None
        except Exception: return None
    return {'w': s.get('width'), 'h': s.get('height'), 'fps': fr(s.get('avg_frame_rate', '')) or fr(s.get('r_frame_rate', '')),
            'dur': float((d.get('format') or {}).get('duration') or 0)}

def preparar(orig, saida, x=0.5, inicio=0.0, dur=None, rapido=False):
    """recorta para 1080x1920 no fps do projeto, sem som, H.264 com quadro-chave a cada 1 s (leitura rapida)"""
    fa = fps_projeto()
    info = sondar(orig)
    fc = info['fps'] or fa
    x = min(1.0, max(0.0, float(x)))
    vf = [f'scale={SAIDA_W}:{SAIDA_H}:force_original_aspect_ratio=increase:flags=lanczos',
          f'crop={SAIDA_W}:{SAIDA_H}:(iw-{SAIDA_W})*{x:.3f}:(ih-{SAIDA_H})/2', 'setsar=1']
    if float(fc) < float(fa) - 0.5 and not rapido:
        vf.append(f'minterpolate=fps={fa.numerator}/{fa.denominator}:mi_mode=mci:mc_mode=aobmc:vsbmc=1')
        modo_fps = f'interpolado de {float(fc):.3f} para {float(fa):.3f} fps (minterpolate)'
    else:
        vf.append(f'fps={fa.numerator}/{fa.denominator}')
        modo_fps = f'{float(fc):.3f} -> {float(fa):.3f} fps' + (' (quadros repetidos, --rapido)' if float(fc) < float(fa) - 0.5 else '')
    vf.append('format=yuv420p')
    cmd = [config.FF, '-v', 'error', '-y']
    if inicio > 0: cmd += ['-ss', f'{inicio:.3f}']
    cmd += ['-i', orig]
    if dur: cmd += ['-t', f'{dur:.3f}']
    cmd += ['-an', '-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
            '-g', str(int(round(float(fa)))), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-movflags', '+faststart', saida]
    t0 = time.time()
    r = subprocess.run(cmd)
    if r.returncode != 0 or not os.path.exists(saida):
        raise SystemExit('Nao consegui preparar o clipe (veja a mensagem do ffmpeg acima).')
    fim = sondar(saida)
    esc = max(SAIDA_W / max(1, info['w'] or 1), SAIDA_H / max(1, info['h'] or 1))
    return {'original': {'largura': info['w'], 'altura': info['h'], 'fps': str(fc), 'duracao_s': round(info['dur'], 2)},
            'fps': modo_fps, 'ampliacao': round(esc, 2), 'duracao_s': round(fim['dur'], 2),
            'segundos_para_preparar': round(time.time() - t0, 1)}

def registrar(entrada):
    p = config.caminho('broll.json')
    try: d = json.load(open(p, encoding='utf-8'))
    except Exception: d = {'licenca': LICENCA, 'licenca_url': LICENCA_URL, 'clipes': []}
    d['clipes'] = [c for c in d.get('clipes', []) if c.get('arquivo') != entrada['arquivo']] + [entrada]
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(pasta(), 'CREDITOS.txt'), 'w', encoding='utf-8') as f:
        f.write('B-roll deste video (Pexels, ' + LICENCA_URL + '):\n')
        for c in d['clipes']:
            f.write(f'- Video de {c.get("autor") or "autor do Pexels"} no Pexels: {c.get("pagina")}\n')
    return d

def baixar(vid, nome, k, x=0.5, inicio=0.0, dur=None, rapido=False, termo=''):
    v = video_por_id(vid, k)
    f = melhor_arquivo(v, fps_projeto())
    if f is None:
        raise SystemExit(f'O video {vid} do Pexels nao tem arquivo mp4 para baixar.')
    orig = os.path.join(pasta('cache'), f'pexels_{v["id"]}_{f.get("id", "x")}.mp4')
    t0 = time.time()
    do_cache = os.path.exists(orig)
    if not do_cache:
        print(f'baixando o video {v["id"]} ({f["width"]}x{f["height"]}, {f.get("fps") or "?"} fps)...', flush=True)
        pedir(f['link'], k, destino=orig)
    t_baixar = time.time() - t0
    dur = dur if dur else min(float(v.get('duration') or 8), 8.0)          # so o que a cena usa (preparar e mais rapido)
    saida_rel = os.path.join('broll', f'{slug(nome)}.mp4')
    prep = preparar(orig, config.caminho(saida_rel), x, inicio, dur, rapido)
    u = v.get('user') or {}
    entrada = {'arquivo': saida_rel.replace(os.sep, '/'), 'fonte': 'Pexels', 'id': v['id'], 'pagina': v.get('url'),
               'autor': u.get('name'), 'autor_url': u.get('url'), 'licenca': LICENCA, 'licenca_url': LICENCA_URL,
               'termo': termo, 'baixado_em': time.strftime('%Y-%m-%d %H:%M'), 'arquivo_pexels': f.get('id'),
               'recorte': {'x': x, 'inicio_s': inicio, 'dur_s': dur}, 'do_cache': do_cache,
               'segundos_para_baixar': round(t_baixar, 1), **prep}
    registrar(entrada)
    amp = prep['ampliacao']
    onde = 'cache' if do_cache else f'{t_baixar:.1f} s para baixar'
    print(f'{saida_rel}: {prep["duracao_s"]:.1f} s, 1080x1920, {prep["fps"]}'
          f'{"" if amp <= 1.0001 else f", ampliado {amp}x"} | {u.get("name") or "autor"} no Pexels '
          f'({onde}, {prep["segundos_para_preparar"]:.1f} s para preparar)')
    if prep['ampliacao'] > 1.5:
        print('AVISO: o clipe foi ampliado mais de 1,5x e pode ficar mole. Prefira um candidato em pe ou maior.')
    return entrada

# ------------------------------------------------------------------ comandos
def main():
    ap = argparse.ArgumentParser(description='B-roll do Pexels com a chave gratis do usuario.')
    ap.add_argument('acao', choices=['buscar', 'baixar', 'auto', 'creditos'])
    ap.add_argument('alvo', nargs='?', help='termo (buscar/auto) ou id do Pexels (baixar)')
    ap.add_argument('--nome', help='nome do arquivo em broll/ (ex.: dinheiro)')
    ap.add_argument('--n', type=int, default=6)
    ap.add_argument('--min', type=float, default=3.0, help='duracao minima do clipe (s)')
    ap.add_argument('--horizontal', action='store_true', help='aceita video deitado (recortado para 9:16)')
    ap.add_argument('--novo', action='store_true', help='ignora a busca guardada no cache')
    ap.add_argument('--x', type=float, default=0.5, help='posicao do recorte num video deitado (0 a 1)')
    ap.add_argument('--inicio', type=float, default=0.0)
    ap.add_argument('--dur', type=float, default=None, help='segundos guardados do clipe (padrao: ate 8; use a duracao da cena + 1 s)')
    ap.add_argument('--rapido', action='store_true', help='sem interpolacao de fps (repete quadros)')
    a = ap.parse_args()

    if a.acao == 'creditos':
        try:
            d = json.load(open(config.caminho('broll.json'), encoding='utf-8'))
        except Exception:
            print('Nenhum B-roll baixado neste projeto.'); return
        for c in d.get('clipes', []):
            print(f'Video de {c.get("autor") or "autor do Pexels"} no Pexels: {c.get("pagina")}')
        return
    k = chave()
    if not k:
        print(SEM_CHAVE)
        return
    if not a.alvo:
        raise SystemExit('Falta o termo de busca (ou o id do video).')
    if a.acao == 'baixar':
        if not a.nome: raise SystemExit('Use --nome para dar nome ao arquivo (ex.: --nome dinheiro).')
        baixar(a.alvo, a.nome, k, a.x, a.inicio, a.dur, a.rapido)
        return
    cands, do_cache = candidatos(a.alvo, k, a.n, a.min, a.horizontal, a.novo)
    if not cands:
        print(f'Nada no Pexels para "{a.alvo}" com {a.min:.0f} s ou mais. Tente outro termo, em ingles e concreto '
              f'(ex.: "counting money", "city street night").')
        return
    if a.acao == 'buscar':
        print(f'Candidatos para "{a.alvo}"{" (busca do cache)" if do_cache else ""}:')
        print(f'{"n":>2} {"id":>10} {"forma":7s} {"dur":>5s} {"arquivo":>11s} {"fps":>5s}  autor')
        for i, (s, v, f) in enumerate(cands, 1):
            forma = 'em pe' if f['height'] > f['width'] * 1.2 else ('deitado' if f['width'] > f['height'] * 1.2 else 'quadrado')
            print(f'{i:>2} {v["id"]:>10} {forma:7s} {v.get("duration", 0):>4}s {f["width"]:>5}x{f["height"]:<5} '
                  f'{(f.get("fps") or 0):5.1f}  {(v.get("user") or {}).get("name", "")}')
        fl = folha(a.alvo, cands, k)
        if fl: print(f'\nMiniaturas: {os.path.relpath(fl, config.PROJ)} (olhe antes de escolher)')
        print('Para baixar: broll.py baixar ID --nome NOME')
        return
    s, v, f = cands[0]
    baixar(v['id'], a.nome or slug(a.alvo), k, a.x, a.inicio, a.dur, a.rapido, termo=a.alvo)

if __name__ == '__main__':
    main()
