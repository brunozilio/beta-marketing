# Cortes do podcast: trechos curtos verticais (9:16) para Reels, Shorts e TikTok.
#
# Voce (Claude) le conversa.txt, escolhe os trechos e escreve cortes.json:
#   [{"id": 1, "titulo": "nome curto do corte", "ini": "12:03.4", "fim": "13:10.0",
#     "chamada": "texto do topo (opcional)", "tirar": [["12:30.0", "12:41.5"]], "nota": "por que funciona"}]
# Tempos no relogio do podcast (os de conversa.txt e palavras.txt).
#
#   kit py cortes.py conferir                       encaixa inicio e fim nas palavras e mostra o texto de cada corte
#   kit py cortes.py render [--ids 1,3] [--vicios] [--cor "#FFD84D"] [--sem-legenda] [--caixa-alta] [--videotoolbox]
#        -> saida/cortes/<id>_<titulo>.mp4 (1080x1920, legenda queimada, -14 LUFS) e .srt
#   kit py cortes.py premium --ids 2               bruto 16:9 do corte (so quem fala, limpo, sem legenda) para
#        o acabamento premium da receita edit-falando -> saida/cortes/<id>_<titulo>_bruto16x9.mp4
#
# Enquadramento: segue quem fala (camera fechada da pessoa; sem ela, recorte 9:16 do plano aberto no rosto);
# duas pessoas falando juntas = tela dividida em cima e embaixo, legenda na emenda.
import os, re, json, argparse, unicodedata
import numpy as np
import comum as C
import vistas as V
import limpar as L
import planejar as P
import render as R

H = C.HOP
W9, H9 = 1080, 1920

def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^0-9A-Za-z]+', '_', s).strip('_').lower()[:40] or 'corte'

def ler_cortes():
    cs = C.ler_json('cortes.json')
    if not cs:
        raise SystemExit('Falta cortes.json (lista de cortes escrita a partir do conversa.txt).')
    for k, c in enumerate(cs):
        c.setdefault('id', k + 1)
        c['_ini'], c['_fim'] = C.seg(c['ini']), C.seg(c['fim'])
        c['_tirar'] = [(C.seg(a), C.seg(b)) for a, b in c.get('tirar', [])]
    return cs

def palavras():
    trans = C.ler_json('transcricao.json', []) or []
    ws = []
    for f in trans:
        for w in f['palavras']:
            ws.append(dict(w, pessoa=f['pessoa']))
    return sorted(ws, key=lambda w: w['ini'])

def encaixar(c, ws):
    """inicio no comeco da 1a palavra (-0,12 s), fim no fim da ultima (+0,3 s)"""
    dentro = [w for w in ws if w['ini'] >= c['_ini'] - 0.25 and w['fim'] <= c['_fim'] + 0.25]
    if not dentro:
        return None
    return round(dentro[0]['ini'] - 0.12, 2), round(dentro[-1]['fim'] + 0.3, 2), dentro

def conferir(a):
    cs, ws = ler_cortes(), palavras()
    fal = C.precisa('falantes.json', 'falantes.py')
    nomes = {p['id']: p['nome'] for p in fal['pessoas']}
    fala, todas = L.fala_e_palavras()
    vistos = []
    for c in cs:
        e = encaixar(c, ws)
        if not e:
            print(f"#{c['id']} {c.get('titulo', '')}: NENHUMA PALAVRA entre {c['ini']} e {c['fim']}. Confira os tempos.")
            continue
        ini, fim, dentro = e
        fica, _ = L.manter(ini, fim, fala, todas, 0.45, 0.15, False, c['_tirar'], 0.12, 0.3)
        dur = sum(b - x for x, b in fica)
        quem = sorted({nomes.get(w['pessoa'], w['pessoa']) for w in dentro})
        txt = ' '.join(w['p'] for w in dentro)
        pal = txt.split()
        print(f"#{c['id']} {c.get('titulo', '')} | {C.hms(ini)}-{C.hms(fim)} | {dur:.0f} s depois da limpeza | "
              f"{', '.join(quem)}")
        print(f"   comeca: {' '.join(pal[:14])}")
        print(f"   termina: {' '.join(pal[-14:])}")
        antes = [w for w in ws if w['fim'] <= ini + 0.12]
        if antes and ini + 0.12 - antes[-1]['fim'] < 0.25 and antes[-1]['p'][-1:] not in '.?!':
            print('   AVISO: comeca no meio de uma frase')
        if pal and pal[-1][-1:] not in '.?!':
            print('   AVISO: termina sem ponto final (confira se a ideia fechou)')
        if dur < 15 or dur > 90:
            print(f'   AVISO: {dur:.0f} s (o bom e entre 20 e 75 s)')
        for v in vistos:
            if min(fim, v[1]) - max(ini, v[0]) > 1:
                print(f'   AVISO: repete trecho do corte #{v[2]}')
        vistos.append((ini, fim, c['id']))
        c['ini'], c['fim'] = ini, fim
    limpos = [{k: v for k, v in c.items() if not k.startswith('_')} for c in cs]
    C.gravar_json('cortes.json', limpos)
    print('\ncortes.json atualizado com inicio e fim encaixados nas palavras.')

def pecas_do_corte(proj, fal, masks, fica, W, H_, vertical=True):
    pessoas = fal['pessoas']
    fica = [(round(x / H) * H, round(y / H) * H) for x, y in fica]
    lab, idx = P.rotulos_concat(masks, fica)
    lab = P.suavizar_rotulos(lab, 0.8, 0.8)
    rs = [[x, y, l] for x, y, l in P.corridas(lab)]
    for k in range(1, len(rs)):
        d = min(6, (rs[k - 1][1] - rs[k - 1][0]) // 2)
        rs[k - 1][1] -= d; rs[k][0] -= d
    k = 1
    while k < len(rs):
        if (rs[k][1] - rs[k][0]) * H < 1.2:
            rs[k - 1][1] = rs[k][1]; rs.pop(k)
        else:
            k += 1
    m = []
    for r in rs:
        if m and m[-1][2] == r[2]:
            m[-1][1] = r[1]
        else:
            m.append(r)
    rs = m
    emendas = set((np.where(np.diff(idx) != 1)[0] + 1).tolist())
    abertos = V.abertos(proj, fal)
    asp = W / H_

    def vista_de(l, ini, fim):
        if l >= 0:
            p = pessoas[l]
            v = V.melhor_vista(proj, p, ini, fim)
            if v:
                return 'um', [(v['fonte'], V.recorte(proj, v, ini, fim, asp, 0.20 if vertical else 0.30, H_))], p['id']
        if l == -2 and vertical:
            vs = [V.melhor_vista(proj, p, ini, fim) for p in pessoas]
            vs = [v for v in vs if v][:2]
            if len(vs) == 2:
                return 'pilha', [(v['fonte'], V.recorte(proj, v, ini, fim, W / (H_ / 2), 0.36, H_ / 2)) for v in vs], \
                    'todos'
        for fid in abertos:
            if V.cobre(proj, fid, ini, fim):
                f = V.fonte(proj, fid)
                if vertical:
                    fw, fh = f['video']['w'], f['video']['h']
                    h = fh; w = int(h * asp // 2 * 2)
                    return 'um', [(fid, [int((fw - w) / 2 // 2 * 2), 0, w, h])], 'todos'
                return 'um', [(fid, None)], 'todos'
        for p in pessoas:
            v = V.melhor_vista(proj, p, ini, fim)
            if v:
                return 'um', [(v['fonte'], V.recorte(proj, v, ini, fim, asp, 0.20 if vertical else 0.30, H_))], p['id']
        raise SystemExit(f'Nenhuma camera cobre {C.hms(ini)}-{C.hms(fim)}.')

    pecas, zoom_alt = [], {}
    for x, y, l in rs:
        if y <= x:
            continue
        ini, fim = idx[x] * H, idx[y - 1] * H + H
        layout, fontes, quem = vista_de(l, ini, fim)
        cortes = [x] + sorted(e for e in emendas if x < e < y) + [y]
        chave = tuple(f for f, _ in fontes)
        for j in range(len(cortes) - 1):
            i0, i1 = cortes[j], cortes[j + 1]
            if j == 0:
                zoom_alt[chave] = 1.0
            else:
                zoom_alt[chave] = 1.12 if zoom_alt.get(chave, 1.0) == 1.0 else 1.0
            pecas.append({'saida_ini': round(i0 * H, 3), 'dur': round((i1 - i0) * H, 3),
                          'ini': round(idx[i0] * H, 3), 'fim': round(idx[i1 - 1] * H + H, 3), 'layout': layout,
                          'fontes': [{'fonte': f, 'recorte': r} for f, r in fontes], 'zoom': zoom_alt[chave],
                          'quem': quem, 'motivo': 'fala', 'novo_plano': j == 0})
    return pecas

def fonte_legenda():
    """Inter Tight ExtraBold como fonte fixa (o libass nao escolhe peso em fonte variavel)"""
    pasta = C.pasta('cache', 'fontes')
    arq = os.path.join(pasta, 'ZimLegenda-ExtraBold.ttf')
    if not os.path.exists(arq):
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        f = TTFont(os.path.join(C.FONTES_DIR, 'InterTight.ttf'))
        f = instancer.instantiateVariableFont(f, {'wght': 800})
        nm = f['name']
        for nid, val in ((1, 'ZimLegenda'), (2, 'Regular'), (4, 'ZimLegenda'), (6, 'ZimLegenda'), (16, 'ZimLegenda'),
                         (17, 'Regular')):
            nm.setName(val, nid, 3, 1, 0x409)
        f.save(arq)
    return 'ZimLegenda'

def cor_ass(hexa):
    h = hexa.lstrip('#')
    return f'&H00{h[4:6]}{h[2:4]}{h[0:2]}&'.upper()

def legenda_ass(pecas, ws, saida, cor='#FFD84D', caixa_alta=False, chamada=None):
    fonte = fonte_legenda()
    def ts(t):
        cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
        return f'{h}:{m:02d}:{s:02d}.{cs:02d}'
    dur = sum(p['dur'] for p in pecas)
    # fala sobreposta: a legenda segue quem ja estava falando (palavra do outro no meio dela sai da legenda)
    ws = sorted(ws, key=lambda w: w['ini'])
    limpas, atual = [], None
    for i, w in enumerate(ws):
        if atual and w['pessoa'] != atual:
            if any(x['pessoa'] == atual and abs(x['ini'] - w['ini']) < 0.6 for x in ws[max(0, i - 6):i + 6]):
                continue
        limpas.append(w); atual = w['pessoa']
    ws = limpas
    # palavras no tempo do video
    vs = []
    for w in ws:
        t = R.tempo_saida(pecas, w['ini'])
        if t is None:
            continue
        f = R.tempo_saida(pecas, max(w['ini'], w['fim'] - 0.01)) or t + 0.25
        vs.append({'p': w['p'].upper() if caixa_alta else w['p'], 'ini': t, 'fim': max(f, t + 0.08),
                   'pessoa': w['pessoa']})
    grupos = []
    for w in vs:
        g = grupos[-1] if grupos else None
        txt = ' '.join(x['p'] for x in g) if g else ''
        quebra = (g is None or len(g) >= 3 or w.get('pessoa') != g[-1].get('pessoa') or len(txt) + len(w['p']) > 16 or w['ini'] - g[-1]['fim'] > 0.35
                  or g[-1]['p'][-1:] in '.?!,')
        if quebra:
            grupos.append([w])
        else:
            g.append(w)
    def y_de(t):
        p = next((p for p in pecas if p['saida_ini'] <= t < p['saida_ini'] + p['dur']), None)
        return 960 if p and p['layout'] == 'pilha' else 1250
    eventos = []
    for gi, g in enumerate(grupos):
        fim_g = g[-1]['fim'] + 0.15
        if gi + 1 < len(grupos):
            fim_g = min(fim_g + 0.25, grupos[gi + 1][0]['ini'])
        for i, w in enumerate(g):
            a0 = g[0]['ini'] if i == 0 else w['ini']
            b0 = g[i + 1]['ini'] if i + 1 < len(g) else fim_g
            if b0 <= a0:
                continue
            partes = []
            for j, x in enumerate(g):
                partes.append(f"{{\\c{cor_ass(cor)}}}{x['p']}{{\\c&H00FFFFFF&}}" if j == i else x['p'])
            pop = '\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)' if i == 0 else ''
            eventos.append(f"Dialogue: 0,{ts(a0)},{ts(b0)},Leg,,0,0,0,,{{\\an5\\pos(540,{y_de(a0)}){pop}}}" +
                           ' '.join(partes))
    if chamada:
        eventos.insert(0, f"Dialogue: 1,{ts(0)},{ts(dur)},Chamada,,0,0,0,,{{\\an8\\pos(540,250)}}{chamada}")
    with open(saida, 'w', encoding='utf-8') as fp:
        fp.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W9}
PlayResY: {H9}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,{fonte},76,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H66000000&,0,0,0,0,100,100,-1,0,1,5,2,5,60,60,0,1
Style: Chamada,{fonte},72,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H66000000&,0,0,0,0,100,100,-1,0,1,6,2,8,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
        fp.write('\n'.join(eventos) + '\n')

def render(a, premium=False):
    proj = C.precisa('projeto.json', 'ingerir.py')
    fal = C.precisa('falantes.json', 'falantes.py')
    masks = np.load(C.caminho('rostos', 'mascaras.npy'))
    cs, ws = ler_cortes(), palavras()
    fala, todas = L.fala_e_palavras()
    ids = {int(x) for x in a.ids.split(',')} if a.ids else None
    C.pasta('saida', 'cortes')
    W, H_ = (1920, 1080) if premium else (W9, H9)
    fps = 30.0
    enc = R.codificador(a.videotoolbox, 18, fps)
    for c in cs:
        if ids and int(c['id']) not in ids:
            continue
        e = encaixar(c, ws)
        if not e:
            print(f"#{c['id']}: sem palavras no trecho; pulei."); continue
        ini, fim, dentro = e
        if premium:      # o edit falando corta de novo do jeito dele: aqui so tira o grosso
            fica, _ = L.manter(ini, fim, fala, todas, 1.0, 0.45, False, c['_tirar'], 0.3, 0.6)
        else:
            fica, _ = L.manter(ini, fim, fala, todas, 0.45, 0.15, a.vicios, c['_tirar'], 0.12, 0.3)
        pecas = pecas_do_corte(proj, fal, masks, fica, W, H_, vertical=not premium)
        nome = f"{c['id']}_{slug(c.get('titulo', 'corte'))}" + ('_bruto16x9' if premium else '')
        print(f"#{c['id']} {c.get('titulo', '')}: {sum(p['dur'] for p in pecas):.1f} s, "
              f"{sum(1 for p in pecas if p['novo_plano'])} planos", flush=True)
        pasta = C.caminho('cache', f'pecas_corte_{nome}')
        if os.path.isdir(pasta) and C.ler_json(f'cache/corte_{c["id"]}.json', {}).get('pecas') != pecas:
            import shutil; shutil.rmtree(pasta)
        arqs = R.render_pecas(proj, pecas, W, H_, fps, pasta, enc, f'#{c["id"]} ')
        C.gravar_json(f'cache/corte_{c["id"]}.json', {'pecas': pecas, 'ini': ini, 'fim': fim})
        video = C.caminho('cache', f'{nome}_video.mp4')
        R.colar(arqs, video)
        wav = C.caminho('cache', f'{nome}_audio.wav')
        R.audio_pecas(pecas, wav, -14.0)
        final = C.caminho('saida', 'cortes', f'{nome}.mp4')
        ass = None
        if not premium and not a.sem_legenda:
            ass = C.caminho('cache', f'{nome}.ass')
            legenda_ass(pecas, dentro, ass, a.cor, a.caixa_alta, c.get('chamada'))
        R.juntar(video, wav, final, ass, enc if ass else None)
        if not premium:
            R.srt(pecas, C.caminho('saida', 'cortes', f'{nome}.srt'), max_chars=32, max_dur=2.5)
        print(f'   -> saida/cortes/{nome}.mp4', flush=True)
    V.avisar_ampliacao()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('acao', choices=['conferir', 'render', 'premium'])
    ap.add_argument('--ids', default=None)
    ap.add_argument('--vicios', action='store_true')
    ap.add_argument('--cor', default='#FFD84D', help='cor da palavra falada na legenda')
    ap.add_argument('--sem-legenda', action='store_true')
    ap.add_argument('--caixa-alta', action='store_true')
    ap.add_argument('--videotoolbox', action='store_true')
    a = ap.parse_args()
    if a.acao == 'conferir':
        conferir(a)
    else:
        render(a, premium=a.acao == 'premium')

if __name__ == '__main__':
    main()
