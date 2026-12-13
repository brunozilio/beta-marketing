# Passo 2 do podcast: quem fala quando, e onde cada pessoa aparece em cada camera.
#
#   kit py falantes.py [--fps 10] [--nomes "Carlos,Ana"]
#
# Rostos: MediaPipe Face Mesh em cada camera (fps baixo), rostos agrupados por posicao; abertura da boca
#   (labios 13/14 sobre a altura do rosto) vira "atividade de labio".
# Com microfone por pessoa: fala = energia de cada microfone, dominante sobre os outros (o vazamento fica
#   ~15 a 20 dB abaixo). Cada rosto e ligado ao microfone cuja fala combina com o mexer dos labios.
# Sem microfone por pessoa: fala = energia do audio mestre; quem fala = o rosto que mais mexe os labios.
#   O mesmo rosto em duas cameras (fechada e aberta) vira uma pessoa so (os labios mexem juntos).
# -> falantes.json (pessoas, vistas, segmentos) e rostos/<camera>.npz (caixa e boca de cada rosto, para enquadrar)
import os, sys, argparse, time, warnings
os.environ.setdefault('GLOG_minloglevel', '2'); os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
warnings.filterwarnings('ignore')
import numpy as np
from multiprocessing import Pool
import comum as C

LAB_SUP, LAB_INF, TESTA, QUEIXO = 13, 14, 10, 152

# ------------------------------------------------------------------ rostos
def analisar_camera(args):
    """roda num processo separado: (fonte, fps, saida) -> resumo"""
    f, fps, saida = args
    nulo = os.open(os.devnull, os.O_WRONLY)
    os.dup2(nulo, 2)                     # o MediaPipe escreve log tecnico direto no stderr
    import mediapipe as mp
    v = f['video']
    larg = 640
    alt = int(round(v['h'] * larg / v['w'] / 2) * 2)
    cmd = [C.FF, '-v', 'error', '-i', f['arquivo'], '-vf', f'fps={fps},scale={larg}:{alt}', '-f', 'rawvideo',
           '-pix_fmt', 'rgb24', '-']
    import subprocess
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 7)
    tam = larg * alt * 3
    malha = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=4, refine_landmarks=False,
                                            min_detection_confidence=0.5, min_tracking_confidence=0.5)
    quadros = []          # por amostra: lista de (cx, cy, w, h, boca)
    while True:
        buf = pr.stdout.read(tam)
        if len(buf) < tam:
            break
        img = np.frombuffer(buf, np.uint8).reshape(alt, larg, 3)
        r = malha.process(img)
        rostos = []
        for lm in (r.multi_face_landmarks or []):
            pts = np.array([(p.x, p.y) for p in lm.landmark])
            x0, y0 = pts.min(axis=0); x1, y1 = pts.max(axis=0)
            hf = np.linalg.norm(pts[TESTA] - pts[QUEIXO]) * alt
            boca = np.linalg.norm((pts[LAB_SUP] - pts[LAB_INF]) * [larg, alt]) / max(hf, 1e-6)
            rostos.append(((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, boca))
        quadros.append(rostos)
    pr.wait()
    n = len(quadros)
    # agrupa por posicao (rastreio simples: rosto mais perto do ultimo centro do grupo)
    grupos = []           # cada um: {'c': [cx, cy], 'amostras': {i: tupla}}
    for i, rs in enumerate(quadros):
        livres = list(range(len(grupos)))
        for r in sorted(rs, key=lambda r: -r[3]):
            melhor, dmin = None, 0.18
            for g in livres:
                d = np.hypot(r[0] - grupos[g]['c'][0], (r[1] - grupos[g]['c'][1]) * 0.6)
                if d < dmin:
                    melhor, dmin = g, d
            if melhor is None:
                grupos.append({'c': [r[0], r[1]], 'amostras': {i: r}})
            else:
                g = grupos[melhor]
                g['amostras'][i] = r
                g['c'] = [0.8 * g['c'][0] + 0.2 * r[0], 0.8 * g['c'][1] + 0.2 * r[1]]
                livres.remove(melhor)
    # junta grupos parecidos que nunca aparecem juntos e descarta rostos raros (reflexo, foto na parede)
    def mediana(g):
        a = np.array(list(g['amostras'].values()))
        return np.median(a[:, 0]), np.median(a[:, 1]), np.median(a[:, 3])
    grupos.sort(key=lambda g: -len(g['amostras']))
    final = []
    for g in grupos:
        mx, my, mh = mediana(g)
        alvo = None
        for h in final:
            hx, hy, hh = mediana(h)
            juntos = len(set(g['amostras']) & set(h['amostras']))
            if np.hypot(mx - hx, my - hy) < 0.30 and juntos <= 0.03 * min(len(g['amostras']), len(h['amostras'])):
                alvo = h; break
        if alvo:
            for i, r in g['amostras'].items():
                if i not in alvo['amostras'] or r[3] > alvo['amostras'][i][3]:
                    alvo['amostras'][i] = r
        else:
            final.append(g)
    final = [g for g in final if len(g['amostras']) >= max(3, 0.05 * n)]
    final.sort(key=lambda g: mediana(g)[0])           # esquerda para a direita
    caixa = np.full((len(final), n, 4), np.nan, np.float32)
    boca = np.full((len(final), n), np.nan, np.float32)
    for k, g in enumerate(final):
        for i, r in g['amostras'].items():
            caixa[k, i] = r[:4]; boca[k, i] = r[4]
    np.savez_compressed(saida, caixa=caixa, boca=boca, fps=fps, w=v['w'], h=v['h'])
    return {'fonte': f['id'], 'amostras': n, 'rostos': len(final)}

def atividade_labio(boca, fps):
    """quanto os labios mexem: desvio da abertura numa janela de ~0,5 s (0 sem rosto)"""
    b = np.nan_to_num(boca, nan=np.nan)
    d = np.abs(np.diff(b, prepend=b[:1]))
    d = np.where(np.isnan(d), 0.0, d)
    k = max(3, int(round(fps * 0.5)))
    act = np.convolve(d, np.ones(k) / k, mode='same')
    presente = ~np.isnan(boca)
    return act, presente

def para_grade(serie, fps, offset, n_grade, hop=C.HOP):
    """serie amostrada no tempo da camera -> grade de 10 ms do podcast (interpolacao do vizinho)"""
    t = np.arange(n_grade) * hop - offset
    idx = np.clip(np.round(t * fps).astype(int), 0, len(serie) - 1)
    out = serie[idx].astype(np.float32)
    fora = (t < 0) | (t > (len(serie) - 1) / fps)
    if out.dtype == bool:
        out[fora] = False
    else:
        out[fora] = np.nan
    return out

# ------------------------------------------------------------------ fala
def fala_microfones(proj, n):
    dbs = []
    for fx in proj['faixas']:
        x = C.ler_audio(C.caminho('audio', f'faixa_{fx["id"]}.wav'))
        db = C.energia_db(x)[:n]
        dbs.append(np.pad(db, (0, n - len(db)), constant_values=-120))
    dbs = np.array(dbs)
    masks = []
    for i in range(len(dbs)):
        thr, _, _ = C.limiar(dbs[i])
        outros = np.delete(dbs, i, axis=0).max(axis=0) if len(dbs) > 1 else np.full(n, -120.0)
        m = (dbs[i] > thr) & (dbs[i] >= outros - 6.0)
        masks.append(C.suavizar(m, juntar=0.35, minimo=0.25))
    return np.array(masks)

def vad_mestre(n):
    x = C.ler_audio(C.caminho('audio', 'mestre16.wav'))
    db = C.energia_db(x)[:n]
    db = np.pad(db, (0, n - len(db)), constant_values=-120)
    thr, _, _ = C.limiar(db)
    return C.suavizar(db > thr, juntar=0.35, minimo=0.2)

def segmentos(masks, ids):
    """mascaras por pessoa -> [{ini, fim, pessoas}] sem sobreposicao (cada trecho com o conjunto de quem fala)"""
    n = masks.shape[1]
    chave = np.zeros(n, np.int64)
    for i in range(len(ids)):
        chave |= masks[i].astype(np.int64) << i
    out = []
    i = 0
    while i < n:
        j = i
        while j < n and chave[j] == chave[i]:
            j += 1
        if chave[i]:
            out.append({'ini': round(i * C.HOP, 2), 'fim': round(j * C.HOP, 2),
                        'pessoas': [ids[k] for k in range(len(ids)) if chave[i] >> k & 1]})
        i = j
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fps', type=float, default=10.0, help='amostras por segundo na analise de rosto')
    ap.add_argument('--nomes', default='', help='nomes das pessoas, da esquerda para a direita (sem microfone)')
    a = ap.parse_args()
    proj = C.precisa('projeto.json', 'ingerir.py')
    t0 = time.time()
    n = int(round(proj['duracao'] / C.HOP))
    cams = [f for f in proj['fontes'] if f['video']]
    C.pasta('rostos')
    print(f'Lendo rostos em {len(cams)} camera(s) a {a.fps:g} quadros/s...', flush=True)
    tarefas = [(f, a.fps, C.caminho('rostos', f'{f["id"]}.npz')) for f in cams]
    with Pool(min(len(tarefas), C.workers(4))) as pool:
        res = pool.map(analisar_camera, tarefas)
    for r in res:
        print(f"  {r['fonte']}: {r['rostos']} rosto(s) em {r['amostras']} amostras", flush=True)

    # vistas: cada rosto de cada camera, com a atividade de labio na grade do podcast
    vistas = []
    for f in cams:
        d = np.load(C.caminho('rostos', f'{f["id"]}.npz'))
        for k in range(d['boca'].shape[0]):
            act, pres = atividade_labio(d['boca'][k], a.fps)
            cx = d['caixa'][k]
            med = np.nanmedian(cx, axis=0)
            vistas.append({'fonte': f['id'], 'rosto': k, 'presenca': round(float(pres.mean()), 3),
                           'caixa': [round(float(z), 4) for z in med],
                           'act': para_grade(act, a.fps, f['offset'], n),
                           'pres': para_grade(pres, a.fps, f['offset'], n)})
    for v in vistas:
        v['fechado'] = v['caixa'][3] > 0.28          # rosto grande no quadro = plano fechado

    def corr(x, y):
        ok = ~np.isnan(x) & ~np.isnan(y)
        if ok.sum() < 200 or np.std(x[ok]) < 1e-9 or np.std(y[ok]) < 1e-9:
            return 0.0
        return float(np.corrcoef(x[ok], y[ok])[0, 1])

    if proj['faixas']:
        modo = 'microfones'
        masks = fala_microfones(proj, n)
        pessoas = [{'id': fx['id'], 'nome': fx['nome'], 'vistas': []} for fx in proj['faixas']]
        for v in vistas:
            cs = [corr(v['act'], masks[i].astype(np.float32)) for i in range(len(pessoas))]
            i = int(np.argmax(cs))
            v['corr'] = round(cs[i], 3)
            if cs[i] > 0.08:
                pessoas[i]['vistas'].append(v)
        # a mesma camera nao pode ter o mesmo rosto em duas pessoas, nem duas pessoas no mesmo rosto: ok pelo argmax
    else:
        modo = 'labios'
        vad = vad_mestre(n)
        cand = [v for v in vistas if v['presenca'] > 0.25]
        # junta vistas de cameras diferentes que mexem os labios juntas (mesma pessoa)
        grupos = []
        for v in sorted(cand, key=lambda v: -v['presenca']):
            melhor, cmax = None, 0.35
            for g in grupos:
                if any(w['fonte'] == v['fonte'] for w in g):
                    continue
                c = np.mean([corr(v['act'], w['act']) for w in g])
                if c > cmax:
                    melhor, cmax = g, c
            if melhor is None:
                grupos.append([v])
            else:
                melhor.append(v)
        # ordem: da esquerda para a direita no plano mais aberto em que aparecem
        def chave(g):
            abertos = [w for w in g if not w['fechado']]
            return (abertos or g)[0]['caixa'][0]
        grupos.sort(key=chave)
        nomes = [s.strip() for s in a.nomes.split(',') if s.strip()]
        pessoas = [{'id': f'p{k + 1}', 'nome': nomes[k] if k < len(nomes) else f'Pessoa {k + 1}', 'vistas': g}
                   for k, g in enumerate(grupos)]
        if not pessoas:
            pessoas = [{'id': 'p1', 'nome': nomes[0] if nomes else 'Pessoa 1', 'vistas': []}]
        # pontuacao por pessoa: atividade de labio normalizada (z), a melhor vista de cada momento
        score = np.full((len(pessoas), n), -np.inf, np.float32)
        for i, p in enumerate(pessoas):
            for v in p['vistas']:
                x = v['act'].copy()
                ok = ~np.isnan(x) & vad
                if ok.sum() < 50:
                    continue
                z = (x - np.nanmedian(x[ok])) / (np.nanstd(x[ok]) + 1e-9)
                z = np.where(np.isnan(z), -np.inf, z)
                score[i] = np.maximum(score[i], z)
        # suaviza 0,4 s e escolhe o maior so onde ha fala
        k = 40
        sm = np.array([np.convolve(np.where(np.isfinite(s), s, -3), np.ones(k) / k, mode='same') for s in score])
        quem = np.argmax(sm, axis=0) if len(pessoas) > 1 else np.zeros(n, int)
        masks = np.zeros((len(pessoas), n), bool)
        for i in range(len(pessoas)):
            masks[i] = vad & (quem == i)
            masks[i] = C.suavizar(masks[i], juntar=0.3, minimo=0.4)

    for i, p in enumerate(pessoas):
        p['fala_s'] = round(float(masks[i].sum() * C.HOP), 1)
        for v in p['vistas']:
            v.pop('act', None); v.pop('pres', None)
    segs = segmentos(masks, [p['id'] for p in pessoas])
    qualquer = C.intervalos(masks.any(axis=0))
    C.gravar_json('falantes.json', {'modo': modo, 'fps_rosto': a.fps, 'pessoas': pessoas, 'segmentos': segs,
                                    'fala': qualquer})
    np.save(C.caminho('rostos', 'mascaras.npy'), masks)

    print(f'\nQuem fala ({modo}), {time.time() - t0:.0f} s:')
    for p in pessoas:
        vs = ', '.join(f"{v['fonte']}#{v['rosto']}{' fechado' if v['fechado'] else ''}" for v in p['vistas']) or \
            'NENHUMA CAMERA (confira)'
        print(f"  {p['nome']} ({p['id']}): fala {C.hms(p['fala_s'])} | aparece em: {vs}")
    sobre = sum(s['fim'] - s['ini'] for s in segs if len(s['pessoas']) > 1)
    print(f'  {len(segs)} trechos de fala, {sobre:.1f} s com mais de uma pessoa ao mesmo tempo')
    sem = [f['id'] for f in cams if not any(v['fonte'] == f['id'] for p in pessoas for v in p['vistas'])]
    if sem:
        print(f'  camera(s) sem pessoa ligada: {", ".join(sem)} (plano aberto sem rosto claro, ou detalhe)')

if __name__ == '__main__':
    main()
