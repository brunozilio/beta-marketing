# Enquadramento: de cada pessoa, em cada camera, qual recorte usar (16:9 do episodio ou 9:16 dos cortes).
# Recorte e sempre parado dentro de um plano (podcast e gente sentada: camera que passeia cansa),
# centrado no rosto daquele plano (mediana do rosto no trecho), com a cabeca no terco de cima.
import numpy as np
import comum as C

_CACHE = {}

def ler_falantes():
    if '_fal' not in _CACHE:
        _CACHE['_fal'] = C.precisa('falantes.json', 'falantes.py')
    return _CACHE['_fal']

def rostos(fonte_id):
    if fonte_id not in _CACHE:
        d = np.load(C.caminho('rostos', f'{fonte_id}.npz'))
        _CACHE[fonte_id] = {'caixa': d['caixa'], 'fps': float(d['fps'])}
    return _CACHE[fonte_id]

def fonte(proj, fid):
    return next(f for f in proj['fontes'] if f['id'] == fid)

def cobre(proj, fid, ini, fim):
    f = fonte(proj, fid)
    return f['video'] is not None and f['offset'] <= ini + 0.02 and f['offset'] + f['dur'] >= fim - 0.02

def rosto_no_trecho(proj, vista, ini, fim):
    """caixa mediana [cx, cy, w, h] (0..1) do rosto da vista no trecho do podcast; None se nao aparece"""
    f = fonte(proj, vista['fonte'])
    r = rostos(vista['fonte'])
    cx = r['caixa'][vista['rosto']]
    i0 = int(max(0, (ini - f['offset']) * r['fps']))
    i1 = int(max(i0 + 1, (fim - f['offset']) * r['fps']))
    trecho = cx[i0:i1]
    ok = ~np.isnan(trecho[:, 0])
    if ok.sum() >= max(1, 0.2 * len(trecho)):
        return [float(z) for z in np.nanmedian(trecho[ok], axis=0)]
    return list(vista['caixa']) if not any(np.isnan(vista['caixa'])) else None

def recorte(proj, vista, ini, fim, aspecto, alvo_rosto, saida_h):
    """retangulo [x, y, w, h] em pixels da fonte para o aspecto pedido (w/h), com o rosto ocupando
    ~alvo_rosto da altura. Nunca amplia mais que 2x a fonte. None = usar o quadro inteiro."""
    f = fonte(proj, vista['fonte'])
    W, H = f['video']['w'], f['video']['h']
    caixa = rosto_no_trecho(proj, vista, ini, fim)
    if caixa is None:
        return None
    cx, cy, fw, fh = caixa[0] * W, caixa[1] * H, caixa[2] * W, caixa[3] * H
    ux, uy, uw, uh = f['video'].get('util') or [0, 0, W, H]     # sem tarja preta (gravacao de Zoom etc.)
    # mais gente na mesma camera (mesa aberta, mosaico de Zoom): o recorte nao passa do meio do caminho
    # ate o rosto vizinho, para nao mostrar pedaco do outro
    vizinhos = [w['caixa'][0] * W for p in ler_falantes()['pessoas'] for w in p['vistas']
                if w['fonte'] == vista['fonte'] and w['rosto'] != vista['rosto']]
    esq = max([ux] + [(cx + v) / 2 for v in vizinhos if v < cx])
    dir_ = min([ux + uw] + [(cx + v) / 2 for v in vizinhos if v > cx])
    ux, uw = esq, dir_ - esq
    h = fh / alvo_rosto
    h = max(h, min(saida_h / 2.0, uh))        # no maximo 2x de ampliacao (se a imagem util deixar)
    h = min(h, uh, uw / aspecto)
    w = h * aspecto
    x = cx - w / 2
    y = cy - h * 0.38                         # rosto um pouco acima do meio (cabeca no terco de cima)
    x = min(max(ux, x), ux + uw - w)
    y = min(max(uy, y), uy + uh - h)
    par = lambda v: int(round(v / 2) * 2)
    amp = saida_h / h
    if amp > 2.5:
        AMPLIADOS.append((vista['fonte'], round(amp, 1)))
    return [par(x), par(y), par(w), par(h)]

AMPLIADOS = []

def avisar_ampliacao():
    if AMPLIADOS:
        pior = max(AMPLIADOS, key=lambda a: a[1])
        print(f'AVISO: {len(AMPLIADOS)} recorte(s) ampliados mais de 2,5x (pior: {pior[1]}x em {pior[0]}). '
              f'A imagem fica mole: prefira camera fechada da pessoa ou fonte 4K.')

def abertos_cache(proj):
    if '_ab' not in _CACHE:
        _CACHE['_ab'] = abertos(proj, ler_falantes())
    return _CACHE['_ab']

def melhor_vista(proj, pessoa, ini, fim, prefere_fechado=True):
    """a vista da pessoa que cobre o trecho: fechada (rosto maior) primeiro"""
    vs = [v for v in pessoa['vistas'] if cobre(proj, v['fonte'], ini, fim)]
    if not vs:
        return None
    # camera so dela (fechada) antes de recorte de plano aberto; depois o rosto maior
    multi = set(abertos_cache(proj))
    vs.sort(key=lambda v: (v['fonte'] in multi, -(v['fechado'] if prefere_fechado else 0), -v['caixa'][3],
                           -v['presenca']))
    return vs[0]

def abertos(proj, fal):
    """cameras que mostram mais de uma pessoa (ou nenhuma pessoa ligada): plano aberto"""
    por_fonte = {}
    for p in fal['pessoas']:
        for v in p['vistas']:
            por_fonte.setdefault(v['fonte'], set()).add(p['id'])
    out = []
    for f in proj['fontes']:
        if not f['video']:
            continue
        quem = por_fonte.get(f['id'], set())
        if len(quem) >= 2 or (not quem and len(fal['pessoas']) >= 1):
            out.append(f['id'])
    # o mais aberto primeiro: o que mostra mais gente
    out.sort(key=lambda fid: -len(por_fonte.get(fid, set())))
    return out
