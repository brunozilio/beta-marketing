# Corte do bruto: tira silencios longos, falsos comecos e frases repetidas (fica a ultima tomada completa).
# Rode de dentro da pasta do projeto, DEPOIS do transcrever.py no bruto.
#
#   python <skill>/motor/cortar.py propor [--silencio 0.45] [--respiro 0.15] [--vicios]
#       Analisa a fala e grava cortes_propostos.json (lista legivel: o que sai, por que, o texto em volta).
#       Nao mexe no video. Leia a lista, ajuste se precisar e so depois aplique.
#   python <skill>/motor/cortar.py aplicar [--sem 3,5] [--com 7] [--retranscrever]
#       Aplica os cortes com "aplicar": true. --sem/--com ligam ou desligam cortes pelo id, sem editar o json.
#       Grava src/cortado.mp4 (quadro exato, audio com micro fade de 10 ms em cada emenda),
#       src/cortes_do_corte.json, transcricao.json e palavras.txt com os tempos novos, cortes.json (cada emenda
#       vira um corte de plano) e faces.json. A partir dai todo o motor usa o video cortado.
#   python <skill>/motor/cortar.py desfazer
#       Volta a usar o bruto inteiro (apaga o cortado e restaura a transcricao do bruto).
#
# Como acha os cortes:
#   - Fala x silencio pela ENERGIA do audio (tempo exato), nao pelos tempos do Whisper (que erram 0,1 a 0,3 s e
#     esticam palavra por cima de pausa).
#   - Silencio acima de --silencio (0,45 s) vira respiro de --respiro (0,15 s): sobra 0,07 s depois da ultima
#     palavra e 0,08 s antes da proxima. Respiracao e ruido baixo dentro da pausa saem junto.
#   - Falso comeco e frase repetida: o Whisper costuma "engolir" a repeticao e esticar o tempo das palavras.
#     Onde isso acontece, cada trecho de fala e transcrito de novo SOZINHO. Um trecho que e o comeco do
#     seguinte (falso comeco) ou quase igual a ele (tomada repetida) sai; fica a ULTIMA tomada completa.
#   - Vicios longos ("ééé", "hã", "hum", "tipo" e "né" soltos) e sons sem fala: propostos com "aplicar": false
#     (opcionais); --vicios liga todos.
#   - Comeco: fica 0,12 s antes da primeira palavra. Fim: fica 0,6 s depois da ultima (o video escurece no fim).
import os, sys, json, re, time, shutil, argparse, subprocess, unicodedata, difflib
# a saida direta do fim (os._exit) faz o multiprocessing reclamar de semaforo; o aviso nao importa
os.environ['PYTHONWARNINGS'] = 'ignore::UserWarning'
from fractions import Fraction
import numpy as np
import config

SR_ANALISE = 16000
HOP = 0.01                       # janela de energia: 10 ms
CAUDA, ATAQUE = 0.07, 0.08       # o respiro de 0,15 s: depois da ultima palavra / antes da proxima
FADE = 0.010                     # micro fade nas emendas do audio (sem estalo)
INICIO_FICA, FIM_FICA = 0.12, 0.60
VICIOS = {'é', 'eh', 'éé', 'ééé', 'hã', 'ã', 'ãh', 'ah', 'ahn', 'hum', 'hm', 'hmm', 'uh', 'tipo', 'né', 'ne', 'éh'}

PROPOSTA = 'cortes_propostos.json'
ANALISE = os.path.join('src', 'analise_corte.json')

# ------------------------------------------------------------------ utilidades
def norm(p):
    """palavra para comparar: minuscula, sem acento e sem pontuacao"""
    p = unicodedata.normalize('NFKD', p.lower())
    p = ''.join(c for c in p if not unicodedata.combining(c))
    return re.sub(r'[^0-9a-z%]+', '', p)

def norm_vicio(p):
    return re.sub(r'[^\wà-úÀ-Ú]+', '', p.lower())

def ler_json(p, padrao=None):
    try:
        return json.load(open(config.caminho(p), encoding='utf-8'))
    except Exception:
        return padrao

def gravar_json(p, d):
    json.dump(d, open(config.caminho(p), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def audio(path, sr, canais=1):
    """audio do video como float32 (amostras x canais)"""
    r = subprocess.run([config.FF, '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', str(canais), '-ar', str(sr),
                        '-f', 'f32le', '-'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit('Nao consegui ler o audio do video: ' + r.stderr.decode(errors='replace')[:300])
    x = np.frombuffer(r.stdout, np.float32)
    return x.reshape(-1, canais) if canais > 1 else x

def energia_db(x):
    h = int(SR_ANALISE * HOP)
    n = len(x) // h
    e = np.sqrt((x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(axis=1))
    return 20 * np.log10(e + 1e-9)

def limiar(db):
    """fala acima do limiar: 8 dB acima do ruido de fundo ou 30 dB abaixo da fala alta (o que for maior)"""
    piso = float(np.percentile(db, 5)); ref = float(np.percentile(db, 95))
    thr = max(piso + 8.0, ref - 30.0)
    thr = min(thr, ref - 15.0)
    return thr, piso, ref

def ilhas(db, thr, pausa_min=0.2, min_ilha=0.06):
    """trechos de fala pela energia: [(ini, fim, pico_db)], juntando buracos menores que pausa_min"""
    voz = db > thr
    runs = []
    i, n = 0, len(voz)
    while i < n:
        if voz[i]:
            j = i
            while j < n and voz[j]: j += 1
            runs.append([i, j]); i = j
        else:
            i += 1
    junt = []
    for a, b in runs:
        if junt and (a - junt[-1][1]) * HOP < pausa_min:
            junt[-1][1] = b
        else:
            junt.append([a, b])
    return [(a * HOP, b * HOP, float(db[a:b].max())) for a, b in junt if (b - a) * HOP >= min_ilha]

# ------------------------------------------------------------------ transcricao do bruto
def transcricao_do_bruto():
    """frases do BRUTO (lista do transcrever.py). Depois de um corte aplicado, usa a copia guardada."""
    info = ler_json('transcricao_info.json', {}) or {}
    bruto = config.SRC_ORIGINAL
    mt = os.path.getmtime(bruto)
    if info.get('fonte', 'bruto.mp4') == 'bruto.mp4' and os.path.exists(config.caminho('transcricao.json')):
        frases = ler_json('transcricao.json', [])
        if info.get('fonte_mtime') and abs(info['fonte_mtime'] - mt) > 1:
            raise SystemExit('transcricao.json e de outra versao do bruto: rode transcrever.py de novo.')
        shutil.copy2(config.caminho('transcricao.json'), config.caminho('transcricao_bruto.json'))
        shutil.copy2(config.caminho('transcricao_info.json'), config.caminho('transcricao_bruto_info.json')) \
            if os.path.exists(config.caminho('transcricao_info.json')) else None
        return frases, info
    if os.path.exists(config.caminho('transcricao_bruto.json')):
        binfo = ler_json('transcricao_bruto_info.json', {}) or {}
        if binfo.get('fonte_mtime') and abs(binfo['fonte_mtime'] - mt) > 1:
            raise SystemExit('A transcricao guardada e de outra versao do bruto: rode cortar.py desfazer e '
                             'transcrever.py de novo.')
        return ler_json('transcricao_bruto.json', []), binfo
    raise SystemExit('Falta a transcricao do bruto: rode transcrever.py antes do cortar.py.')

def modelo_whisper():
    nome = config.PERFIL['whisper']
    from faster_whisper import WhisperModel
    disp = os.environ.get('ZIMKIT_WHISPER_DISPOSITIVO', 'cpu') if config.MODO == 'completo' else 'cpu'
    try:
        return WhisperModel(config.whisper_local(nome), device=disp, compute_type='float16' if disp == 'cuda' else 'int8')
    except Exception:
        return WhisperModel(config.whisper_local(nome), device='cpu', compute_type='int8')

def transcrever_trecho(m, x, ini, fim, idioma, termos):
    """transcreve so um trecho de fala, sozinho (sem o contexto que faz o Whisper engolir a repeticao)"""
    a = max(0, int((ini - 0.10) * SR_ANALISE)); b = min(len(x), int((fim + 0.10) * SR_ANALISE))
    seg = np.ascontiguousarray(x[a:b], dtype=np.float32)
    if len(seg) < SR_ANALISE * 0.15: return []
    segs, _ = m.transcribe(seg, language=idioma, word_timestamps=True, vad_filter=False,
                           condition_on_previous_text=False, initial_prompt=termos or None)
    off = a / SR_ANALISE
    out = []
    for s in segs:
        for w in (s.words or []):
            p = w.word.strip()
            if p: out.append({'p': p, 'ini': round(w.start + off, 3), 'fim': round(w.end + off, 3)})
    return out

# ------------------------------------------------------------------ analise
def sobrepoe(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))

def analisar(args):
    frases, info = transcricao_do_bruto()
    idioma = info.get('idioma', 'pt'); termos = info.get('termos', '')
    x = audio(config.SRC_ORIGINAL, SR_ANALISE)
    vb = config.info_video(config.SRC_ORIGINAL)
    dur = vb['quadros'] / float(vb['fps'])                    # duracao do VIDEO (o audio pode ter alguns ms a menos)
    db = energia_db(x)
    thr, piso, ref = limiar(db)
    ilh = ilhas(db, thr, pausa_min=0.2)
    palavras = [dict(w, f=k) for k, s in enumerate(frases) for w in s.get('palavras', [])]

    # --- onde o Whisper se perdeu: palavra atravessando pausa, palavra no silencio, trecho de fala sem palavra
    def ilhas_da(w):
        return [k for k, (a, b, _) in enumerate(ilh) if sobrepoe(w['ini'], w['fim'], a, b) > 0.03]
    # (palavra que comeca cedo ou termina tarde dentro da pausa e normal no Whisper e nao conta)
    suspeitas = set()
    for w in palavras:
        ks = ilhas_da(w)
        d = max(1e-3, w['fim'] - w['ini'])
        dentro = sum(sobrepoe(w['ini'], w['fim'], ilh[k][0], ilh[k][1]) for k in ks)
        atravessa = [k for k in ks if sobrepoe(w['ini'], w['fim'], ilh[k][0], ilh[k][1]) >= 0.08]
        pausa = (ilh[atravessa[-1]][0] - ilh[atravessa[0]][1]) if len(atravessa) >= 2 else 0
        if pausa >= 0.3 or (d > 0.15 and dentro < 0.02):
            suspeitas.add(w['f'])
    usadas = set()
    for w in palavras:
        usadas.update(ilhas_da(w))
    for k, (a, b, pk) in enumerate(ilh):
        if k not in usadas and b - a >= 0.35 and pk >= ref - 12:          # fala que o Whisper nao escreveu
            for s_i, s in enumerate(frases):
                if s.get('palavras') and sobrepoe(a - 0.6, b + 0.6, s['ini'], s['fim']) > 0:
                    suspeitas.add(s_i)
    # regiao a transcrever de novo: frases suspeitas + ilhas que encostam nelas (fecho)
    regioes = []
    for s_i in sorted(suspeitas):
        s = frases[s_i]
        a, b = s['ini'], s['fim']
        mudou = True
        while mudou:
            mudou = False
            for (ia, ib, _) in ilh:
                if sobrepoe(a - 0.05, b + 0.05, ia, ib) > 0 and (ia < a or ib > b):
                    a, b = min(a, ia), max(b, ib); mudou = True
        if regioes and a <= regioes[-1][1] + 0.05:
            regioes[-1][1] = max(regioes[-1][1], b)
        else:
            regioes.append([a, b])
    retranscritas = []
    if regioes:
        t0 = time.time()
        m = modelo_whisper()
        novas = []
        for a, b in regioes:
            trechos = [(ia, ib) for (ia, ib, _) in ilh if sobrepoe(a, b, ia, ib) > 0]
            for ia, ib in trechos:
                ws = transcrever_trecho(m, x, ia, ib, idioma, termos)
                if ws:
                    novas.append({'ini': ws[0]['ini'], 'fim': ws[-1]['fim'], 'texto': ' '.join(w['p'] for w in ws),
                                  'palavras': ws, 'retranscrita': True})
            retranscritas.append({'de': round(a, 2), 'ate': round(b, 2), 'trechos': len(trechos)})
        # troca as frases da regiao pelas novas (uma por trecho de fala)
        def na_regiao(s):
            meio = (s['ini'] + s['fim']) / 2
            return any(a - 0.05 <= meio <= b + 0.05 for a, b in regioes)
        frases = sorted([s for s in frases if not na_regiao(s)] + novas, key=lambda s: s['ini'])
        print(f'{len(regioes)} trecho(s) onde o Whisper juntou repeticoes: transcritos de novo, um a um '
              f'({time.time() - t0:.1f} s)', flush=True)
    palavras = [dict(w, f=k) for k, s in enumerate(frases) for w in s.get('palavras', [])]
    return {'dur': dur, 'thr': thr, 'piso': piso, 'ref': ref, 'ilhas': ilh, 'frases': frases,
            'palavras': palavras, 'retranscritas': retranscritas}

def propor(args):
    t_ini = time.time()
    an = analisar(args)
    dur, ilh, palavras, ref = an['dur'], an['ilhas'], an['palavras'], an['ref']
    sil_min, resp = args.silencio, args.respiro
    cauda = resp * CAUDA / (CAUDA + ATAQUE); ataque = resp - cauda

    # palavras de cada trecho de fala (pelo meio da palavra)
    trechos = []
    for (a, b, pk) in ilh:
        ws = [w for w in palavras if a - 0.06 <= (w['ini'] + w['fim']) / 2 <= b + 0.06]
        trechos.append({'ini': a, 'fim': b, 'pico': pk, 'ws': ws})
    # som fraco e sem palavra (respiracao, ruido, estalo de boca) conta como silencio
    falas = [t for t in trechos if t['ws'] or (t['pico'] >= ref - 12 and t['fim'] - t['ini'] >= 0.15)]
    cortes = []

    def contexto(t, lado):
        meio = lambda w: (w['ini'] + w['fim']) / 2
        if lado == 'antes':
            ws = [w['p'] for w in palavras if meio(w) <= t][-5:]
            return ('...' + ' '.join(ws)) if ws else '(comeco)'
        ws = [w['p'] for w in palavras if meio(w) >= t][:5]
        return (' '.join(ws) + '...') if ws else '(fim)'

    def novo(tipo, de, ate, aplicar, motivo, texto='', confianca='alta'):
        de, ate = max(0.0, de), min(dur, ate)
        if ate - de < 0.04: return
        cortes.append({'tipo': tipo, 'de': round(de, 3), 'ate': round(ate, 3), 'tira_s': round(ate - de, 2),
                       'aplicar': bool(aplicar), 'confianca': confianca, 'motivo': motivo, 'texto_que_sai': texto,
                       'antes': contexto(de, 'antes'), 'depois': contexto(ate, 'depois')})

    if not falas:
        print('Nenhuma fala encontrada no audio: nada a cortar.')
    else:
        # comeco e fim
        if falas[0]['ini'] > INICIO_FICA + 0.25:
            novo('inicio', 0.0, falas[0]['ini'] - INICIO_FICA, True,
                 f'{falas[0]["ini"]:.2f} s antes da primeira palavra; ficam {INICIO_FICA:.2f} s')
        if dur - falas[-1]['fim'] > FIM_FICA + 0.3:
            novo('fim', falas[-1]['fim'] + FIM_FICA, dur, True,
                 f'{dur - falas[-1]["fim"]:.2f} s depois da ultima palavra; ficam {FIM_FICA:.2f} s para o fim escurecer')
        # silencios longos
        for a, b in zip(falas, falas[1:]):
            gap = b['ini'] - a['fim']
            if gap >= sil_min:
                novo('silencio', a['fim'] + cauda, b['ini'] - ataque, True,
                     f'pausa de {gap:.2f} s vira respiro de {resp:.2f} s')
        # falsos comecos e tomadas repetidas: compara o comeco de cada trecho com o(s) anterior(es)
        removidos = set()
        com_fala = [k for k, t in enumerate(falas) if t['ws']]
        for pos, i in enumerate(com_fala):
            wi = [norm(w['p']) for w in falas[i]['ws']]
            wi = [w for w in wi if w]
            if not wi: continue
            achou = None
            for volta in (1, 2, 3):                      # o falso comeco pode ter 1 a 3 trechos (com pausas no meio)
                if pos - volta < 0: break
                js = com_fala[pos - volta:pos]
                if any(j in removidos for j in js): break
                if falas[i]['ini'] - falas[js[0]]['ini'] > 15: break
                wj = [w for w in (norm(x['p']) for j in js for x in falas[j]['ws']) if w]
                if not wj: continue
                prefixo = len(wj) <= len(wi) and wj[:-1] == wi[:len(wj) - 1] and \
                    (wj[-1] == wi[len(wj) - 1] or (len(wj[-1]) >= 2 and wi[len(wj) - 1].startswith(wj[-1])))
                razao = difflib.SequenceMatcher(None, wj, wi).ratio()
                parecido = wj[0] == wi[0] and min(len(wj), len(wi)) >= 4 and razao >= 0.85
                if prefixo or parecido:
                    achou = (js, prefixo, razao, wj)
            if achou:
                js, prefixo, razao, wj = achou
                j0 = js[0]
                k0 = com_fala.index(j0)
                antes = falas[com_fala[k0 - 1]] if k0 > 0 else None
                ult = falas[js[-1]]
                if antes:
                    de = falas[j0]['ini'] - min(cauda, (falas[j0]['ini'] - antes['fim']) / 2)
                    ate = falas[i]['ini'] - min(ataque, (falas[i]['ini'] - ult['fim']) / 2)
                else:                                # a tomada ruim abre o video: corta do comeco
                    de = 0.0
                    ate = falas[i]['ini'] - min(INICIO_FICA, (falas[i]['ini'] - ult['fim']) / 2)
                txt = ' '.join(x['p'] for j in js for x in falas[j]['ws'])
                if prefixo and len(wj) < len(wi):
                    tipo, mot = 'falso_comeco', f'comeco repetido logo depois ({falas[i]["ini"]:.2f} s); fica a ultima tomada'
                else:
                    tipo, mot = 'tomada_repetida', f'a mesma frase de novo em {falas[i]["ini"]:.2f} s; fica a ultima tomada'
                conf = 'media' if (len(wj) == 1 or (not prefixo and razao < 0.95)) else 'alta'
                novo(tipo, de, ate, True, mot, txt, conf)
                removidos.update(js)
        # tomada final incompleta (o trecho e o comeco do ANTERIOR, que ja estava completo): sai o incompleto
        for pos in range(1, len(com_fala)):
            i, j = com_fala[pos], com_fala[pos - 1]
            if i in removidos or j in removidos: continue
            wi = [w for w in (norm(x['p']) for x in falas[i]['ws']) if w]
            wj = [w for w in (norm(x['p']) for x in falas[j]['ws']) if w]
            if 1 <= len(wi) < len(wj) and len(wi) >= 2 and wi[:-1] == wj[:len(wi) - 1] and \
                    (wi[-1] == wj[len(wi) - 1] or wj[len(wi) - 1].startswith(wi[-1])):
                nx = falas[com_fala[pos + 1]] if pos + 1 < len(com_fala) else None
                de = falas[i]['ini'] - min(cauda, (falas[i]['ini'] - falas[j]['fim']) / 2)
                ate = (nx['ini'] - min(ataque, (nx['ini'] - falas[i]['fim']) / 2)) if nx else falas[i]['fim'] + 0.05
                novo('falso_comeco', de, ate, True, 'repete o comeco da frase anterior e para no meio',
                     ' '.join(x['p'] for x in falas[i]['ws']), 'media')
                removidos.add(i)
        # vicios longos e sons sem palavra (opcionais)
        for k, t in enumerate(falas):
            if not t['ws']:
                if t['fim'] - t['ini'] <= 1.5:
                    pre = falas[k - 1]['fim'] if k else 0.0
                    pos_ = falas[k + 1]['ini'] if k + 1 < len(falas) else dur
                    novo('som_sem_fala', t['ini'] - min(cauda, (t['ini'] - pre) / 2),
                         t['fim'] + min(ataque, (pos_ - t['fim']) / 2), args.vicios,
                         'som sem palavra (hesitacao, tosse ou ruido); opcional', '(sem palavra)', 'media')
                continue
            for n_w, w in enumerate(t['ws']):
                v = norm_vicio(w['p'])
                d = w['fim'] - w['ini']
                sozinho = len(t['ws']) == 1
                de_v, ate_v = w['ini'] - 0.02, w['fim'] + 0.02
                # "ééé" que abre o trecho, colado na palavra seguinte: o Whisper encurta o tempo dele (marcou 0,32 s
                # num "ééé" de 0,84 s). O tamanho real vai do comeco do trecho de fala ate a palavra seguinte, e o
                # corte encosta no da pausa de antes e deixa o ataque antes da palavra (sobra o respiro normal).
                if v in VICIOS and n_w == 0 and not sozinho:
                    prox = t['ws'][1]['ini']
                    if prox - t['ini'] > d:
                        d = prox - t['ini']
                        de_v, ate_v = t['ini'] - ataque, prox - ataque
                if v in VICIOS and (d >= 0.35 or sozinho) and (v not in ('é', 'tipo', 'né', 'ne') or sozinho or d >= 0.45):
                    novo('vicio', de_v, ate_v, args.vicios,
                         f'"{w["p"]}" de {d:.2f} s; opcional', w['p'], 'media')

    # pausa colada num falso comeco ou numa tomada repetida entra nesse corte (um corte so, mais facil de ler)
    fortes = [c for c in cortes if c['tipo'] in ('falso_comeco', 'tomada_repetida') and c['aplicar']]
    resto = []
    for c in cortes:
        alvo = next((f for f in fortes if c['tipo'] == 'silencio' and c['de'] <= f['ate'] + 0.1
                     and c['ate'] >= f['de'] - 0.1), None)
        if alvo is None:
            resto.append(c); continue
        alvo['de'] = round(min(alvo['de'], c['de']), 3); alvo['ate'] = round(max(alvo['ate'], c['ate']), 3)
        alvo['tira_s'] = round(alvo['ate'] - alvo['de'], 2)
        alvo['antes'] = contexto(alvo['de'], 'antes'); alvo['depois'] = contexto(alvo['ate'], 'depois')
        if '(com as pausas' not in alvo['motivo']: alvo['motivo'] += ' (com as pausas em volta)'
    cortes = resto
    cortes.sort(key=lambda c: c['de'])
    for k, c in enumerate(cortes, 1): c['id'] = k
    cortes = [{'id': c.pop('id'), **c} for c in cortes]
    tira = uniao([(c['de'], c['ate']) for c in cortes if c['aplicar']])
    total_tira = sum(b - a for a, b in tira)
    v = config.info_video(config.SRC_ORIGINAL)
    prop = {
        'COMO_USAR': ('Confira cada corte (texto_que_sai, antes, depois). Para nao aplicar um corte, mude "aplicar" '
                      'para false; para incluir um opcional, true. Pode ajustar "de" e "ate" (segundos do bruto) ou '
                      'acrescentar cortes {"tipo": "manual", "de": 12.3, "ate": 14.0, "aplicar": true}. '
                      'Depois: cortar.py aplicar.'),
        'video': 'src/bruto.mp4', 'fps': str(v['fps']), 'duracao_bruto_s': round(an['dur'], 2),
        'duracao_depois_s': round(an['dur'] - total_tira, 2),
        'regras': {'silencio_min_s': sil_min, 'respiro_s': resp, 'limiar_fala_db': round(an['thr'], 1),
                   'vicios_ligados': bool(args.vicios)},
        'trechos_retranscritos': an['retranscritas'],
        'cortes': cortes,
    }
    gravar_json(PROPOSTA, prop)
    an_salvar = {'bruto_mtime': os.path.getmtime(config.SRC_ORIGINAL), 'frases': an['frases'],
                 'ilhas': [[round(a, 3), round(b, 3)] for a, b, _ in ilh], 'limiar_db': an['thr']}
    gravar_json(ANALISE, an_salvar)

    print(f'\nPROPOSTA DE CORTES ({PROPOSTA}): bruto {an["dur"]:.1f} s -> {an["dur"] - total_tira:.1f} s '
          f'(sai {total_tira:.1f} s)')
    print(f'{"id":>3} {"tipo":16s} {"de":>7s} {"ate":>7s} {"sai":>6s}  {"aplica":6s}  o que sai / em volta')
    for c in cortes:
        txt = f'"{c["texto_que_sai"]}"  ' if c['texto_que_sai'] else ''
        print(f'{c["id"]:>3} {c["tipo"]:16s} {c["de"]:7.2f} {c["ate"]:7.2f} {c["tira_s"]:5.2f}s  '
              f'{"sim" if c["aplicar"] else "nao":6s}  {txt}{c["antes"][-38:]} | {c["depois"][:38]}')
    print('\nLeia palavras.txt e a lista. Ajuste cortes_propostos.json se precisar (ou use --sem/--com no aplicar).')
    print(f'Para aplicar: cortar.py aplicar   (analise em {time.time() - t_ini:.1f} s)')

# ------------------------------------------------------------------ aplicar
def uniao(intervalos):
    out = []
    for a, b in sorted(intervalos):
        if b <= a: continue
        if out and a <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out

def mapear(t, trechos_s, borda='meio'):
    """tempo do bruto -> tempo do cortado (None se cair num pedaco que saiu)"""
    acc = 0.0
    for a, b in trechos_s:
        if a - 1e-6 <= t <= b + 1e-6:
            return acc + min(max(t, a), b) - a
        acc += b - a
    return None

def aplicar(args):
    t_ini = time.time()
    prop = ler_json(PROPOSTA)
    if not prop:
        raise SystemExit('cortes_propostos.json nao existe: rode cortar.py propor antes.')
    an = ler_json(ANALISE)
    if not an or abs(an.get('bruto_mtime', 0) - os.path.getmtime(config.SRC_ORIGINAL)) > 1:
        raise SystemExit('A analise do corte e de outra versao do bruto: rode cortar.py propor de novo.')
    sem = {int(x) for x in re.split(r'[,\s]+', args.sem or '') if x.strip().isdigit()}
    com = {int(x) for x in re.split(r'[,\s]+', args.com or '') if x.strip().isdigit()}
    v = config.info_video(config.SRC_ORIGINAL)
    fps = Fraction(v['fps']); N = v['quadros']; dur = N / fps
    escolhidos = []
    for c in prop.get('cortes', []):
        cid = c.get('id')
        ligado = (bool(c.get('aplicar', True)) or cid in com) and cid not in sem
        if not ligado: continue
        try:
            de, ate = float(c['de']), float(c['ate'])
        except Exception:
            print(f'AVISO: corte {cid} sem "de"/"ate" validos; ignorado.'); continue
        if ate <= de: print(f'AVISO: corte {cid} com "ate" antes de "de"; ignorado.'); continue
        escolhidos.append((max(0.0, de), min(float(dur), ate)))
    # em quadros: o corte comeca no 1o quadro inteiro depois de "de" e termina no ultimo antes de "ate"
    # (nunca come o respiro); pedacos mantidos com menos de 3 quadros saem junto
    cortes_q = []
    for de, ate in uniao(escolhidos):
        qa = int(np.ceil(de * fps - 1e-6)); qb = int(np.floor(ate * fps + 1e-6))
        if de <= 1e-6: qa = 0
        if ate >= float(dur) - 0.12: qb = N            # 'fim' do bruto: vai ate o ultimo quadro
        if qb > qa: cortes_q.append([qa, qb])
    cortes_q = uniao(cortes_q)
    # pedaco mantido com menos de 0,2 s (um piscar entre dois cortes) sai junto; o fim do bruto cola no ultimo corte
    minimo = max(3, int(np.ceil(0.2 * fps)))
    manter, pos = [], 0
    for qa, qb in cortes_q:
        if qa - pos >= minimo: manter.append([pos, qa])
        pos = qb
    if N - pos >= minimo: manter.append([pos, N])
    if not manter:
        raise SystemExit('Os cortes tiram o video inteiro. Confira cortes_propostos.json.')
    total_q = sum(b - a for a, b in manter)

    # ---- audio: corta na amostra exata do quadro e faz micro fade de 10 ms em cada emenda
    SR = 48000
    au = audio(config.SRC_ORIGINAL, SR, canais=2)
    amostra = lambda q: int(round(q * SR / fps))
    nf = int(FADE * SR)
    rampa = np.linspace(0, 1, nf, dtype=np.float32)[:, None]
    pedacos = []
    for k, (qa, qb) in enumerate(manter):
        p = au[amostra(qa):amostra(qb)].copy()
        alvo = amostra(qb) - amostra(qa)
        if len(p) < alvo: p = np.vstack([p, np.zeros((alvo - len(p), 2), np.float32)])
        if k > 0 and len(p) > 2 * nf: p[:nf] *= rampa
        if k < len(manter) - 1 and len(p) > 2 * nf: p[-nf:] *= rampa[::-1]
        pedacos.append(p)
    tmp = config.caminho('src', '_audio_cortado.f32')
    np.ascontiguousarray(np.vstack(pedacos), dtype=np.float32).tofile(tmp)

    # ---- video: so os quadros mantidos, numeracao continua (quadro exato)
    sel = '+'.join(f'between(n,{a},{b - 1})' for a, b in manter)
    filtro = config.caminho('src', '_filtro_corte.txt')
    open(filtro, 'w', encoding='utf-8').write(f"[0:v]select='{sel}',setpts=N/FRAME_RATE/TB[v]")
    saida = config.caminho('src', 'cortado.mp4')
    g = int(round(float(fps) * 2))
    cmd = [config.FF, '-v', 'error', '-y', '-i', config.SRC_ORIGINAL, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp,
           '-/filter_complex', filtro, '-map', '[v]', '-map', '1:a', '-fps_mode', 'passthrough',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-g', str(g), '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-c:a', 'aac', '-b:a', '320k', '-ar', str(SR), '-movflags', '+faststart', saida]
    print(f'Cortando: {len(manter)} pedacos, {N} -> {total_q} quadros ({float(dur):.2f} -> {float(total_q / fps):.2f} s)',
          flush=True)
    r = subprocess.run(cmd)
    for f in (tmp, filtro):
        try: os.remove(f)
        except OSError: pass
    if r.returncode != 0 or not os.path.exists(saida):
        raise SystemExit('O corte falhou (veja a mensagem do ffmpeg acima).')
    config.SRC = saida
    vc = config.info_video(saida)
    if vc['quadros'] != total_q:
        print(f'AVISO: o cortado tem {vc["quadros"]} quadros e deveria ter {total_q}.')

    emendas, acc = [], 0
    for a, b in manter[:-1]:
        acc += b - a; emendas.append(acc)
    trechos_s = [[float(a / fps), float(b / fps)] for a, b in manter]
    gravar_json(os.path.join('src', 'cortes_do_corte.json'),
                {'quadros': emendas, 'trechos': [[round(a, 4), round(b, 4)] for a, b in trechos_s],
                 'trechos_quadros': manter, 'fps': str(fps), 'origem': 'cortar.py',
                 'removido_s': round(float((N - total_q) / fps), 3)})

    # ---- transcricao com os tempos novos (palavras da analise, ja sem as repeticoes)
    ilhas = [tuple(x) for x in an.get('ilhas', [])]
    novas = []
    for s in an['frases']:
        ws = []
        for w in s.get('palavras', []):
            # a palavra fica se a parte FALADA dela (o pedaco com voz, pela energia) ficou: o Whisper estica a
            # palavra para dentro das pausas, entao nem o meio nem a sobra de tempo dizem onde ela esta
            fala = [(max(w['ini'], a), min(w['fim'], b)) for a, b in ilhas if sobrepoe(w['ini'], w['fim'], a, b) > 0]
            fala = fala or [(w['ini'], w['fim'])]
            total = sum(b - a for a, b in fala)
            fica = sum(sobrepoe(a, b, x, y) for a, b in fala for x, y in trechos_s)
            if total <= 0 or fica < 0.5 * total: continue
            melhor = max(trechos_s, key=lambda ab: sum(sobrepoe(a, b, ab[0], ab[1]) for a, b in fala))
            # depois de uma pausa o Whisper poe o inicio da palavra dentro do silencio e a legenda entraria antes
            # da voz: o inicio vai para onde a voz comeca (3 centesimos antes), nunca para depois do fim da palavra
            ini_voz = min(fala[0][0] - 0.03, w['fim'] - 0.05)
            ini = mapear(max(w['ini'], ini_voz, melhor[0]), trechos_s); fim = mapear(min(w['fim'], melhor[1]), trechos_s)
            ws.append({'p': w['p'], 'ini': round(ini, 3), 'fim': round(max(fim, ini + 0.02), 3)})
        if ws:
            novas.append({'ini': ws[0]['ini'], 'fim': ws[-1]['fim'], 'texto': ' '.join(w['p'] for w in ws), 'palavras': ws})
    json.dump(novas, open(config.caminho('transcricao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(config.caminho('palavras.txt'), 'w', encoding='utf-8') as fp:
        for s in novas:
            fp.write(f"[{s['ini']:.2f}-{s['fim']:.2f}] " + ' '.join(f"{w['p']}@{w['ini']:.2f}" for w in s['palavras']) + '\n')
    binfo = ler_json('transcricao_bruto_info.json', {}) or {}
    gravar_json('transcricao_info.json', {'fonte': 'cortado.mp4', 'fonte_mtime': os.path.getmtime(saida),
                                          'modelo': binfo.get('modelo'), 'idioma': binfo.get('idioma', 'pt'),
                                          'termos': binfo.get('termos', ''), 'origem': 'tempos do bruto remapeados pelo cortar.py'})
    print(f'cortado: src/cortado.mp4 ({vc["quadros"]} quadros), {len(emendas)} emendas; '
          f'palavras.txt com os tempos novos', flush=True)

    py = sys.executable
    passos = []
    if args.retranscrever:
        passos.append(['transcrever.py', binfo.get('idioma', 'pt'), binfo.get('termos', '')])
    passos += [['detectar_cortes.py'], ['rastrear_rosto.py']]
    for p in passos:
        r = subprocess.run([py, os.path.join(config.MOTOR, p[0])] + p[1:], cwd=config.PROJ)
        if r.returncode != 0:
            raise SystemExit(f'{p[0]} falhou depois do corte; rode de novo a mao.')
    print(f'corte aplicado em {time.time() - t_ini:.1f} s. Proximo passo: o roteiro (le palavras.txt e cortes.json).')

def desfazer(args):
    for f in (os.path.join('src', 'cortado.mp4'), os.path.join('src', 'cortes_do_corte.json'), 'cortes.json', 'faces.json'):
        try: os.remove(config.caminho(f))
        except OSError: pass
    if os.path.exists(config.caminho('transcricao_bruto.json')):
        shutil.copy2(config.caminho('transcricao_bruto.json'), config.caminho('transcricao.json'))
        if os.path.exists(config.caminho('transcricao_bruto_info.json')):
            shutil.copy2(config.caminho('transcricao_bruto_info.json'), config.caminho('transcricao_info.json'))
        frases = ler_json('transcricao.json', [])
        with open(config.caminho('palavras.txt'), 'w', encoding='utf-8') as fp:
            for s in frases:
                fp.write(f"[{s['ini']:.2f}-{s['fim']:.2f}] " + ' '.join(f"{w['p']}@{w['ini']:.2f}" for w in s['palavras']) + '\n')
    print('Voltou para o bruto inteiro. Rode detectar_cortes.py e rastrear_rosto.py de novo.')

def main():
    ap = argparse.ArgumentParser(description='Corte do bruto (silencios, falsos comecos, tomadas repetidas).')
    ap.add_argument('acao', choices=['propor', 'aplicar', 'desfazer'])
    ap.add_argument('--silencio', type=float, default=0.45, help='pausa minima que vira respiro (s)')
    ap.add_argument('--respiro', type=float, default=0.15, help='pausa que fica no lugar (s)')
    ap.add_argument('--vicios', action='store_true', help='propoe os vicios e sons sem fala ja ligados')
    ap.add_argument('--sem', help='ids que NAO entram (ex.: 3,5)')
    ap.add_argument('--com', help='ids opcionais que entram (ex.: 7)')
    ap.add_argument('--retranscrever', action='store_true', help='depois do corte, transcreve o cortado de novo')
    a = ap.parse_args()
    {'propor': propor, 'aplicar': aplicar, 'desfazer': desfazer}[a.acao](a)

if __name__ == '__main__':
    main()
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(0)                 # o ctranslate2 as vezes derruba o Python ao fechar no Mac (depois de gravar tudo)
