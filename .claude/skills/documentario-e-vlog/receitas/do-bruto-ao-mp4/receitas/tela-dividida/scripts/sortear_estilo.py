#!/usr/bin/env python3
"""Sorteia o visual de um vídeo novo sem repetir os anteriores.

Uso:
  td sortear --projeto DIR                     (lê os tipos das cenas do cenas.json do projeto)
  td sortear --projeto DIR --cenas pessoa,atencao,comparacao,numero   (ou diga os tipos na ordem)
  td sortear --projeto DIR --cenas ... --estilo acido        (força um estilo, o resto continua variando)
  td trilha DIR <id-da-trilha>                               (anota a trilha usada)
  td historico                                               (mostra os últimos vídeos)

Regras (o histórico mora em CASA/historico.json, por padrão ~/.edit-falando/dados/tela-dividida, fora da skill, para valer entre projetos):
  · estilo de cor e tipo: nenhum dos últimos 3 vídeos;
  · fio condutor (bola, quadrado, anel) e transição (seco, cortina, iris): diferentes do vídeo anterior;
  · cada tipo de cena usa uma variante diferente da última vez que esse tipo apareceu;
  · trilha: o id não pode estar entre as últimas 10 (conferir com --historico antes de baixar).
Sortear de novo o mesmo projeto troca a entrada dele no histórico (não conta como outro vídeo).
Saída: DIR/plano.json e DIR/scene/estilo.js (window.ESTILO e window.SORTEIO, lidos pelo núcleo e pelo montador).
"""
import argparse, json, os, random, sys, datetime
import comum
AQUI = os.path.dirname(os.path.abspath(__file__))
comum.exigir_assets()
ESTILOS = json.load(open(os.path.join(AQUI, '..', 'assets', 'estilos.json'), encoding='utf-8'))
HIST = os.environ.get('TELA_DIVIDIDA_HIST', os.path.join(comum.CASA, 'historico.json'))

def lum(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contraste(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + 0.05) / (y + 0.05)

def checar(e):
    """Um estilo só passa se todo par que as cenas usam for legível (foi o defeito do primeiro Clean)."""
    c = e['cores']; erros = []
    if lum(c['escuro']) > 0.45: erros.append('escuro claro demais')
    if lum(c['sec']) > 0.45: erros.append('sec claro demais (o texto "claro" some em cima dele)')
    if lum(c['claro']) < 0.8: erros.append('claro escuro demais')
    for a, b, m in [('claro', 'sec', 4.5), ('claro', 'escuro', 4.5), ('acento', 'escuro', 3), ('tinta', 'claro', 4.5)]:
        if contraste(c[a], c[b]) < m: erros.append(f'{a} x {b} = {contraste(c[a], c[b]):.1f} (mínimo {m})')
    return erros

def ler_hist():
    try: return json.load(open(HIST))
    except Exception: return []

def gravar_hist(h):
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    json.dump(h, open(HIST, 'w'), ensure_ascii=False, indent=1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projeto'); ap.add_argument('--cenas', default='')
    ap.add_argument('--estilo'); ap.add_argument('--semente', type=int)
    ap.add_argument('--registrar-trilha', nargs=2, metavar=('DIR', 'ID'))
    ap.add_argument('--historico', action='store_true')
    a = ap.parse_args()
    h = ler_hist()
    if a.historico:
        for v in h[-12:]: print(f"{v['data']}  {v['estilo']:<16} fio={v['fio']:<8} trans={v['transicao']:<8} trilha={v.get('trilha', '-')}  {v['projeto']}")
        return
    if a.registrar_trilha:
        d, tid = a.registrar_trilha; d = os.path.abspath(os.path.expanduser(d))
        for v in reversed(h):
            if v['projeto'] == d: v['trilha'] = tid; break
        gravar_hist(h); print('trilha registrada'); return
    if not a.projeto: sys.exit('faltou --projeto')
    for e in ESTILOS['estilos']:
        er = checar(e)
        if er: sys.exit(f"estilo {e['id']} reprovado no contraste: {'; '.join(er)}")
    perfil = comum.ler_perfil()
    rnd = random.Random(a.semente)
    proj = os.path.abspath(os.path.expanduser(a.projeto))
    h = [v for v in h if v.get('projeto') != proj]                       # sortear de novo o mesmo vídeo não conta como outro
    if not a.cenas:                                                        # os tipos vêm do plano curto
        fc = os.path.join(proj, 'cenas.json')
        if not os.path.exists(fc):
            sys.exit(f'faltou --cenas ou o plano {fc} (td cenas --esboco --projeto {proj})')
        try:
            pl = json.load(open(fc, encoding='utf-8'))
        except Exception as e:
            sys.exit(f'cenas.json não é um JSON válido: {e}')
        tipos = [c.get('tipo', '') for c in pl.get('cenas', []) if isinstance(c, dict)]
        vazios = [i + 1 for i, t in enumerate(tipos) if not t]
        if vazios:
            sys.exit(f'preencha o "tipo" das cenas {", ".join(map(str, vazios))} no cenas.json antes de sortear')
        a.cenas = ','.join(t for t in tipos if t in ESTILOS['variantes_cena'])
    ult = [v['estilo'] for v in h[-3:]]
    pool = [e for e in ESTILOS['estilos'] if e['id'] not in ult] or ESTILOS['estilos']
    if a.estilo and not any(e['id'] == a.estilo for e in ESTILOS['estilos']):
        sys.exit(f"estilo desconhecido: {a.estilo} (use: {', '.join(e['id'] for e in ESTILOS['estilos'])})")
    est = next(e for e in ESTILOS['estilos'] if e['id'] == a.estilo) if a.estilo else rnd.choice(pool)
    est = json.loads(json.dumps(est))
    marca = perfil.get('acento_marca')
    if marca:                                                            # cor da marca no lugar do acento, se continuar legível
        teste = {**est, 'cores': {**est['cores'], 'acento': marca}}
        if not checar(teste) and marca.upper() not in (est['cores']['sec'].upper(), est['cores']['escuro'].upper()):
            est = teste
        else:
            print(f"aviso: a cor da marca {marca} não passa no contraste do estilo {est['id']}; ficou o acento do estilo")
    ant = h[-1] if h else {}
    fio = rnd.choice([f for f in ESTILOS['fios'] if f != ant.get('fio')])
    trans = rnd.choice([t for t in ESTILOS['transicoes'] if t != ant.get('transicao')])
    ultima_var = {}
    for v in h:
        for c in v.get('cenas', []): ultima_var[c['tipo']] = c['variante']
    cenas = []
    for tipo in [c.strip() for c in a.cenas.split(',') if c.strip()]:
        ops = ESTILOS['variantes_cena'].get(tipo)
        if not ops: sys.exit(f'tipo de cena desconhecido: {tipo} (use: {", ".join(ESTILOS["variantes_cena"])})')
        usadas_aqui = [c['variante'] for c in cenas if c['tipo'] == tipo]
        cand = [o for o in ops if o != ultima_var.get(tipo) and o not in usadas_aqui] or [o for o in ops if o not in usadas_aqui] or ops
        var = rnd.choice(cand); cenas.append({'tipo': tipo, 'variante': var, 'bloco': ESTILOS.get('blocos', {}).get(var, '')})
    plano = {'data': datetime.date.today().isoformat(), 'projeto': proj, 'estilo': est['id'], 'fio': fio, 'transicao': trans, 'cenas': cenas,
             'trilhas_proibidas': [v['trilha'] for v in h[-10:] if v.get('trilha')]}
    os.makedirs(os.path.join(proj, 'scene'), exist_ok=True)
    json.dump({**plano, 'estilo_completo': est}, open(os.path.join(proj, 'plano.json'), 'w'), ensure_ascii=False, indent=1)
    open(os.path.join(proj, 'scene', 'estilo.js'), 'w', encoding='utf-8').write('window.ESTILO = ' + json.dumps({**est, 'fio': fio, 'transicao': trans}, ensure_ascii=False) + ';\n'
        + 'window.SORTEIO = ' + json.dumps([{'tipo': c['tipo'], 'variante': c['variante']} for c in cenas], ensure_ascii=False) + ';\n')
    h.append(plano); gravar_hist(h)
    print(f"estilo {est['id']} ({est['nome']}), fio {fio}, transição {trans}")
    for i, c in enumerate(cenas):
        print(f"  {i + 1:02d}  {c['tipo']:<11} -> {c['variante']}")
    if plano['trilhas_proibidas']:
        print('trilhas que não podem repetir: ' + ', '.join(plano['trilhas_proibidas']))
    print(f'gravado em {os.path.join(proj, "plano.json")}')

if __name__ == '__main__':
    main()
