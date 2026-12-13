# Passo 5 do podcast inteiro: plano de cameras (quem aparece em cada momento) sobre o que ficou na limpeza.
#
#   kit py planejar.py [--saida 1920x1080] [--turno 1.0] [--plano-min 1.8] [--longo 16] [--sem-abertura]
#
# Regras (edicao de podcast classica):
#   - abre no plano aberto (3 s), se houver um;
#   - troca para quem fala quando a pessoa fala sozinha por mais de --turno s (interjeicao curta nao troca);
#   - dois ou mais falando juntos por 0,8 s ou mais: plano aberto (sem aberto: lado a lado);
#   - a troca acontece 0,1 s antes da fala (o olho chega junto com a voz);
#   - nenhum plano menor que --plano-min s;
#   - fala longa (> --longo s): entra o aberto ou a reacao de quem escuta (1,5 a 2,5 s), alternando;
#   - emenda da limpeza no meio de um plano: a emenda vira troca de camera se houver uma por perto; senao
#     o plano ganha um zoom de 8% (pulo disfarcado, como no jump cut do edit falando).
# -> plano.json (pecas para o render) e o resumo na tela. Confira com: render.py folha
import argparse
import numpy as np
import comum as C
import vistas as V

H = C.HOP

def rotulos_concat(masks, fica):
    """rotulo de cada 10 ms do que FICA, em ordem de saida: k (uma pessoa), -2 (varias), -1 (silencio)"""
    idx = np.concatenate([np.arange(int(round(a / H)), int(round(b / H))) for a, b in fica])
    idx = idx[idx < masks.shape[1]]
    m = masks[:, idx]
    cnt = m.sum(axis=0)
    lab = np.where(cnt == 0, -1, np.where(cnt > 1, -2, np.argmax(m, axis=0)))
    return lab.astype(int), idx

def corridas(lab):
    out = []
    i = 0
    while i < len(lab):
        j = i
        while j < len(lab) and lab[j] == lab[i]:
            j += 1
        out.append([i, j, int(lab[i])])
        i = j
    return out

def suavizar_rotulos(lab, turno, juntos):
    lab = lab.copy()
    # silencio continua o plano de quem falava
    ult = -1
    for i in range(len(lab)):
        if lab[i] == -1:
            lab[i] = ult
        else:
            ult = lab[i]
    if len(lab) and lab[0] == -1:
        prim = next((x for x in lab if x != -1), 0)
        lab[lab == -1] = prim
    for _ in range(3):
        rs = corridas(lab)
        mudou = False
        for k, (a, b, l) in enumerate(rs):
            minimo = juntos if l == -2 else turno
            if (b - a) * H < minimo and len(rs) > 1:
                viz = rs[k - 1][2] if k > 0 else rs[k + 1][2]
                lab[a:b] = viz
                mudou = True
        if not mudou:
            break
    return lab

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--saida', default='1920x1080')
    ap.add_argument('--fps', type=float, default=30.0)
    ap.add_argument('--turno', type=float, default=1.0)
    ap.add_argument('--juntos', type=float, default=0.8)
    ap.add_argument('--plano-min', type=float, default=1.8)
    ap.add_argument('--longo', type=float, default=16.0)
    ap.add_argument('--sem-abertura', action='store_true')
    a = ap.parse_args()
    W, Hh = [int(x) for x in a.saida.lower().split('x')]
    proj = C.precisa('projeto.json', 'ingerir.py')
    fal = C.precisa('falantes.json', 'falantes.py')
    edl = C.precisa('edl.json', 'limpar.py')
    masks = np.load(C.caminho('rostos', 'mascaras.npy'))
    pessoas = fal['pessoas']
    fica = [(round(x / H) * H, round(y / H) * H) for x, y in edl['trechos']]
    lab, idx = rotulos_concat(masks, fica)
    lab = suavizar_rotulos(lab, a.turno, a.juntos)
    ABERTO = -3
    abertos = V.abertos(proj, fal)

    # planos em indice de saida
    rs = [[x, y, l] for x, y, l in corridas(lab)]
    # antecipa a troca em 0,1 s
    for k in range(1, len(rs)):
        d = min(10, (rs[k - 1][1] - rs[k - 1][0]) // 2)
        rs[k - 1][1] -= d; rs[k][0] -= d
    # plano minimo
    k = 1
    while k < len(rs):
        if (rs[k][1] - rs[k][0]) * H < a.plano_min:
            rs[k - 1][1] = rs[k][1]; rs.pop(k)
        else:
            k += 1
    if len(rs) > 1 and (rs[0][1] - rs[0][0]) * H < a.plano_min:
        rs[1][0] = rs[0][0]; rs.pop(0)
    # junta vizinhos iguais
    m = []
    for r in rs:
        if m and m[-1][2] == r[2]:
            m[-1][1] = r[1]
        else:
            m.append(r)
    rs = m
    # abertura no plano aberto
    tem_aberto = bool(abertos) or sum(1 for p in pessoas if p['vistas']) >= 2
    if tem_aberto and not a.sem_abertura and rs and (rs[0][1] - rs[0][0]) * H > 3 + a.plano_min:
        rs = [[rs[0][0], rs[0][0] + 300, ABERTO]] + [[rs[0][0] + 300, rs[0][1], rs[0][2]]] + rs[1:]
    # fala longa: aberto e reacao alternados
    novo, alterna = [], 0
    for x, y, l in rs:
        dur = (y - x) * H
        if l >= 0 and dur > a.longo and (tem_aberto or len(pessoas) > 1):
            n_ins = int(dur // a.longo)
            passo = (y - x) // (n_ins + 1)
            cur = x
            for j in range(n_ins):
                meio = x + passo * (j + 1)
                ouvinte = [k2 for k2 in range(len(pessoas)) if k2 != l and pessoas[k2]['vistas']]
                if alterna % 2 == 0 and tem_aberto:
                    tipo, tam = ABERTO, 250
                elif ouvinte:
                    tipo, tam = -100 - ouvinte[alterna // 2 % len(ouvinte)], 170
                else:
                    tipo, tam = ABERTO, 250
                alterna += 1
                novo.append([cur, meio, l]); novo.append([meio, meio + tam, tipo])
                cur = meio + tam
            novo.append([cur, y, l])
        else:
            novo.append([x, y, l])
    rs = novo

    # emendas da limpeza (onde o tempo do podcast pula)
    emendas = set((np.where(np.diff(idx) != 1)[0] + 1).tolist())
    # emenda perto de uma troca (ate 1 s): a troca vai para a emenda
    for k in range(1, len(rs)):
        c = rs[k][0]
        perto = [e for e in emendas if abs(e - c) <= 100]
        if perto:
            e = min(perto, key=lambda e: abs(e - c))
            if rs[k - 1][0] + 60 < e < rs[k][1] - 60:
                rs[k - 1][1] = e; rs[k][0] = e

    def vista_de(l, ini, fim):
        """-> (layout, [(fonte, recorte)], quem, motivo)"""
        if l >= 0 or l <= -100:
            p = pessoas[l if l >= 0 else -100 - l]
            v = V.melhor_vista(proj, p, ini, fim)
            if v:
                f = V.fonte(proj, v['fonte'])
                mesma = abs(f['video']['w'] / f['video']['h'] - W / Hh) < 0.02
                rec = None if (v['fechado'] and mesma and v['fonte'] not in abertos) else \
                    V.recorte(proj, v, ini, fim, W / Hh, 0.30, Hh)
                return 'um', [(v['fonte'], rec)], p['id'], 'fala' if l >= 0 else 'reacao'
        for fid in abertos:
            if V.cobre(proj, fid, ini, fim):
                f = V.fonte(proj, fid)
                mesma = abs(f['video']['w'] / f['video']['h'] - W / Hh) < 0.02
                rec = None if mesma else [0, int((f['video']['h'] - f['video']['w'] * Hh / W) / 2 // 2 * 2),
                                          f['video']['w'], int(f['video']['w'] * Hh / W // 2 * 2)]
                return 'um', [(fid, rec)], 'todos', 'aberto'
        vs = [V.melhor_vista(proj, p, ini, fim) for p in pessoas]
        vs = [v for v in vs if v]
        if len(vs) >= 2:
            return 'lado', [(v['fonte'], V.recorte(proj, v, ini, fim, (W / 2) / Hh, 0.30, Hh)) for v in vs[:2]], \
                'todos', 'lado a lado'
        for f in proj['fontes']:
            if f['video'] and V.cobre(proj, f['id'], ini, fim):
                return 'um', [(f['id'], None)], '?', 'unica camera que cobre'
        raise SystemExit(f'Nenhuma camera cobre {C.hms(ini)}-{C.hms(fim)}.')

    pecas = []
    zoom_alt = {}
    for x, y, l in rs:
        if y <= x:
            continue
        ini, fim = idx[x] * H, idx[y - 1] * H + H
        layout, fontes, quem, motivo = vista_de(-2 if l == -2 else l, ini, fim)
        if l == -2 and motivo != 'aberto' and layout != 'lado':
            motivo = 'varios falando'
        cortes = [x] + sorted(e for e in emendas if x < e < y) + [y]
        chave = tuple(f for f, _ in fontes)
        for j in range(len(cortes) - 1):
            i0, i1 = cortes[j], cortes[j + 1]
            z = 1.0
            if j > 0:
                zoom_alt[chave] = 1.08 if zoom_alt.get(chave, 1.0) == 1.0 else 1.0
                z = zoom_alt[chave]
            else:
                zoom_alt[chave] = 1.0
            pecas.append({'saida_ini': round(i0 * H, 3), 'dur': round((i1 - i0) * H, 3),
                          'ini': round(idx[i0] * H, 3), 'fim': round(idx[i1 - 1] * H + H, 3),
                          'layout': layout, 'fontes': [{'fonte': f, 'recorte': r} for f, r in fontes],
                          'zoom': z, 'quem': quem, 'motivo': motivo, 'novo_plano': j == 0})
    total = round(len(idx) * H, 3)
    C.gravar_json('plano.json', {'saida': {'w': W, 'h': Hh, 'fps': a.fps}, 'duracao': total, 'pecas': pecas,
                                 'tipo': 'inteiro'})
    planos = [p for p in pecas if p['novo_plano']]
    nomes = {p['id']: p['nome'] for p in pessoas}
    print(f'{len(planos)} planos, {len(pecas)} pecas, {C.hms(total)} de video. Primeiros planos:')
    for p in planos[:25]:
        fn = '+'.join(f['fonte'] for f in p['fontes'])
        print(f"  {C.hms(p['saida_ini'])}  {p['motivo']:<14} {nomes.get(p['quem'], p['quem']):<14} {fn}"
              f"{' (recorte)' if any(f['recorte'] for f in p['fontes']) else ''}")
    if len(planos) > 25:
        print(f'  ... mais {len(planos) - 25}')
    tempo = {}
    for p in pecas:
        k = p['motivo']
        tempo[k] = tempo.get(k, 0) + p['dur']
    print('  tempo por tipo: ' + ', '.join(f'{k} {v:.0f} s' for k, v in tempo.items()))
    print(f'  media de {total / max(1, len(planos)):.1f} s por plano')
    V.avisar_ampliacao()

if __name__ == '__main__':
    main()
