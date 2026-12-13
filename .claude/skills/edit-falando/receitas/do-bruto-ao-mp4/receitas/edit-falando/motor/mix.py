# Mixagem (rode de dentro da pasta do projeto): voz do video + trilha com ducking (opcional) + efeitos.
# O roteiro.py so diz ONDE; aqui ja esta o QUANTO. Cada efeito e levado ao nivel absoluto da sua vaga
# (vagas.py: pico de 1 ms nos cliques, sonoridade K de 100 ms nos sons longos) antes da normalizacao final,
# entao trocar a biblioteca de sons (pack padrao, Epidemic, arquivo proprio) nao muda o equilibrio.
# A voz e levada a -15 LUFS antes da cadeia, para o peso dos efeitos nao depender do microfone.
#   python <skill>/motor/mix.py        -> saida/mix.wav (-14 LUFS, pico -1,2 dBTP)
# Sem trilha (musica/trilha.wav ausente ou TRILHA = None no roteiro): mixa so voz e efeitos e avisa.
# Vaga sem arquivo: o efeito e pulado e aparece na lista do fim.
import os, glob, random, subprocess, functools, re, json
import numpy as np
import config
import vagas as V
import motor as M
import roteiro

FF = config.FF
DUR = M.N_QUADROS / M.FPS

# ---------------------------------------------------------------- niveis (dB)
VOZ_LUFS = -15.0            # a voz e levada a este volume antes da cadeia: o equilibrio voz x efeitos nao depende
                            # do microfone (celular baixo ou camera alta saem iguais)
TRILHA_LUFS_REF = -14.0     # TRILHA_DB do roteiro e relativo a uma trilha medida em -14 LUFS
TRILHA_DB = getattr(roteiro, 'TRILHA_DB', -10.0)   # -10 = trilha ~16 dB abaixo da voz na fala (com o ducking)

def arquivo_sfx(nome):
    for d in config.pastas_sfx():
        achados = sorted(glob.glob(os.path.join(d, nome + '.*')))
        achados = [a for a in achados if os.path.splitext(a)[1].lower() in ('.wav', '.mp3', '.aif', '.aiff', '.flac', '.m4a', '.ogg')]
        if achados: return achados[0]
    return None

# filtro de ponderacao K (BS.1770) a 48 kHz: o mesmo do pack padrao (kit/sfx/gerador/nivel.py)
_KB1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
_KA1 = [1.0, -1.69065929318241, 0.73248077421585]
_KB2 = [1.0, -2.0, 1.0]
_KA2 = [1.0, -1.99004745483398, 0.99007225036621]

@functools.lru_cache(maxsize=64)
def medir(path):
    """(pico RMS 1 ms em dBFS, inicio do estalo s, instante do pico s, duracao s, pico de sonoridade K 100 ms em LUFS)"""
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '2', '-ar', '48000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    st = np.frombuffer(raw, np.int16).astype(float).reshape(-1, 2) / 32768
    x = st.mean(axis=1)
    n = len(x) // 48
    if n == 0: return -120.0, 0.0, 0.0, len(x) / 48000.0, -120.0
    e = np.sqrt((x[:n * 48].reshape(n, 48) ** 2).mean(axis=1))
    ed = 20 * np.log10(e + 1e-9)
    inicio = int(np.argmax(ed > ed.max() - 20)) / 1000.0
    # sonoridade K em janelas de 100 ms, passo de 10 ms
    from scipy.signal import lfilter
    y = lfilter(_KB2, _KA2, lfilter(_KB1, _KA1, st, axis=0), axis=0)
    pw = (y ** 2).sum(axis=1)
    w = 4800
    if len(pw) < w: pw = np.pad(pw, (0, w - len(pw)))
    c = np.concatenate([[0.0], np.cumsum(pw)])
    ms = (c[w::480] - c[:-w:480][:len(c[w::480])]) / w
    k100 = float(-0.691 + 10 * np.log10(ms.max() + 1e-12))
    return float(ed.max()), inicio, float(np.argmax(ed)) / 1000.0, len(x) / 48000.0, k100

def lufs(path):
    """volume integrado (LUFS) da primeira faixa de audio do arquivo, ou None"""
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0', '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True)
    v = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)
    try:
        x = float(v[-1]); return x if x > -70 else None
    except Exception:
        return None

# ---------------------------------------------------------------- eventos: (vaga, instante, alvo absoluto dB, alinhamento)
# alinhamento: 'estalo' (inicio do transiente no instante) | 'pico' | 'inicio' | 'fim' (fim do arquivo no instante)
SFX = []

# letreiros: um clique por entrada, alternando as 3 variacoes sem repetir seguido; o ESTALO cai no quadro
rnd = random.Random(7); ult = None
for item in sorted(getattr(roteiro, 'SONS', [])):
    t, f = item[0], item[1]
    papel = f[4:] if f.startswith('TXT:') else None
    if papel:
        v = rnd.choice([x for x in V.CLIQUES if x != ult]); ult = v
        SFX.append((v, t, V.alvo(v, papel), 'estalo'))
        if papel == 'heroi': SFX.append(('txt_shimmer', t + 0.06, V.alvo('txt_shimmer'), 'pico'))

# numeros digitados
for i, t in enumerate(getattr(roteiro, 'TECLADO', [])):
    SFX.append((f'tecla_{i % 4}', t, V.alvo('tecla_0'), 'estalo'))
for t in getattr(roteiro, 'TIQUES', []):
    SFX.append(('tick', t, V.alvo('tick'), 'estalo'))

# camera: whoosh no meio de cada movimento Easy Ease que muda de verdade o quadro (pessoa e telas cheias)
import cenas as _C
janelas = [(c.t0, c.t1) for c in _C.cenas()]
for a, b in zip(roteiro.PLANO, roteiro.PLANO[1:]):
    meio = (a[0] + b[0]) / 2
    muda = abs(b[2] - a[2]) > 0.02 or (not M.VERTICAL and abs(b[1] - a[1]) > 0.05)
    if a[3] == 'io' and muda and not any(j0 <= meio < j1 for j0, j1 in janelas):
        SFX.append(('best_whoosh', meio, V.alvo('best_whoosh'), 'pico'))
for c in _C.cenas():
    for a, b in zip(getattr(c, 'cam_kfs', []), getattr(c, 'cam_kfs', [])[1:]):
        if a[2] == 'io': SFX.append(('best_whoosh', (a[0] + b[0]) / 2, V.alvo('best_whoosh'), 'pico'))
    SFX.append(('whoosh_a', c.t0, V.alvo('whoosh_a'), 'pico'))
    SFX.append(('whoosh_b', c.t1, V.alvo('whoosh_b'), 'pico'))

# abertura e final (regra fixa)
SFX.append(('inicio_flash', 0.0, V.alvo('inicio_flash'), 'inicio'))
SFX.append(('final_acute', DUR, V.alvo('final_acute'), 'fim'))

# pontuais do video: SONS_EXTRA = [(vaga, t), (vaga, t, ajuste_db), (vaga, t, ajuste_db, alinhamento)]
# ajuste_db e relativo ao nivel padrao da vaga (ex.: ('boom', 24.8, +2) = boom 2 dB mais forte)
for item in getattr(roteiro, 'SONS_EXTRA', []):
    nome, t = item[0], item[1]
    aj = item[2] if len(item) > 2 else 0.0
    al = item[3] if len(item) > 3 else 'pico'
    SFX.append((nome, t, V.alvo(nome) + aj, al))

SFX = [s for s in SFX if -0.5 <= s[1] <= DUR + 0.5]

def montar():
    os.makedirs(config.caminho('saida'), exist_ok=True)
    rel = {'voz': {}, 'trilha': None, 'efeitos': {}, 'vagas_sem_arquivo': [], 'vagas_mudas': []}

    # ---- voz
    lv = lufs(config.SRC)
    gv = 0.0 if lv is None else float(np.clip(VOZ_LUFS - lv, -20, 20))
    rel['voz'] = {'lufs_original': lv, 'ganho_db': round(gv, 2)}

    # ---- trilha (opcional)
    tr = getattr(roteiro, 'TRILHA', os.path.join('musica', 'trilha.wav'))
    trilha = config.caminho(tr) if tr else None
    if trilha and not os.path.exists(trilha):
        trilha = None
    if trilha is None:
        print('sem trilha (TRILHA = None no roteiro): mixando so voz e efeitos.' if not tr else
              f'AVISO: sem trilha ({tr} nao existe). Mixando so voz e efeitos.', flush=True)
    else:
        lt = lufs(trilha); dt = float(subprocess.run([config.FFPROBE, '-v', 'error', '-show_entries', 'format=duration',
                                                      '-of', 'csv=p=0', trilha], capture_output=True, text=True).stdout or 0)
        gt = TRILHA_DB if lt is None else TRILHA_LUFS_REF + TRILHA_DB - lt
        rel['trilha'] = {'arquivo': trilha, 'lufs': lt, 'ganho_db': round(gt, 2), 'duracao': round(dt, 2)}
        if dt < DUR - 0.5:
            print(f'AVISO: a trilha tem {dt:.1f} s e o video {DUR:.1f} s; ela acaba antes. Peca a trilha na '
                  f'duracao exata (EditRecording com forceDuration).', flush=True)

    # ---- efeitos: so os que tem arquivo
    usados = []
    for s in SFX:
        p = arquivo_sfx(s[0])
        if p is None:
            if s[0] not in rel['vagas_sem_arquivo']: rel['vagas_sem_arquivo'].append(s[0])
            continue
        usados.append(s + (p,))
    nomes = sorted({s[0] for s in usados})

    ins = ['-i', config.SRC]
    if trilha: ins += ['-i', trilha]
    base = 2 if trilha else 1
    for nm in nomes: ins += ['-i', next(s[4] for s in usados if s[0] == nm)]
    idx = {nm: k + base for k, nm in enumerate(nomes)}
    voz = (f'[0:a]aresample=48000,volume={gv:.2f}dB,highpass=f=70,'
           'acompressor=threshold=0.08:ratio=2.5:attack=8:release=160:makeup=1.6,'
           f'apad,atrim=0:{DUR:.3f}')
    if trilha:
        fil = [voz + ',asplit=2[voz][sc]',
               f'[1:a]aresample=48000,volume={rel["trilha"]["ganho_db"]:.2f}dB,afade=t=in:d=1.2,'
               f'afade=t=out:st={max(0.0, DUR - 1.8):.3f}:d=1.8,apad,atrim=0:{DUR:.3f}[mus0]',
               '[mus0][sc]sidechaincompress=threshold=0.035:ratio=5:attack=40:release=650:makeup=1[mus]']
        labels = ['[voz]', '[mus]']
    else:
        fil = [voz + '[voz]']
        labels = ['[voz]']
    for nm in nomes:
        lst = [s for s in usados if s[0] == nm]
        pico, ini_estalo, t_pico, dur, k100 = medir(lst[0][4])
        mudo = pico < V.SILENCIO_DB
        med = V.medida(nm)
        nivel = k100 if med == 'k100' else pico
        if mudo: rel['vagas_mudas'].append(nm)
        copias = [f'[{nm}_{j}]' for j in range(len(lst))]
        fil.append(f'[{idx[nm]}:a]aresample=48000,asplit={len(lst)}' + ''.join(copias) if len(lst) > 1
                   else f'[{idx[nm]}:a]aresample=48000,anull{copias[0]}')
        ganhos = []
        for j, (_, t, alvo_db, al, _p) in enumerate(lst):
            g = 0.0 if mudo else alvo_db - nivel                # leva o arquivo ao nivel absoluto da vaga
            off = {'estalo': ini_estalo, 'pico': t_pico, 'inicio': 0.0, 'fim': dur}[al]
            ms = max(0, int(round((t - off) * 1000)))
            fil.append(f'{copias[j]}volume={g:.2f}dB,adelay={ms}|{ms}[s_{nm}_{j}]')
            labels.append(f'[s_{nm}_{j}]'); ganhos.append(round(g, 1))
        rel['efeitos'][nm] = {'arquivo': lst[0][4], 'origem': 'pack padrao' if config.eh_pack(lst[0][4]) else 'projeto',
                              'medida': med, 'nivel_arquivo': round(nivel, 1), 'usos': len(lst),
                              'alvo': sorted({round(s[2], 1) for s in lst}), 'ganhos_db': sorted(set(ganhos))}
    fil.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{DUR:.3f},'
               'loudnorm=I=-14:TP=-1.2:LRA=11[out]')
    script = config.caminho('saida', 'mix_filtro.txt')
    open(script, 'w', encoding='utf-8').write(';\n'.join(fil))
    saida = config.caminho('saida', 'mix.wav')
    subprocess.run([FF, '-v', 'error', '-y'] + ins + ['-/filter_complex', script, '-map', '[out]',
                                                      '-ar', '48000', '-c:a', 'pcm_s24le', saida], check=True)
    json.dump(rel, open(config.caminho('saida', 'mix_relatorio.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{saida}: voz {"+" if gv >= 0 else ""}{gv:.1f} dB, {"com trilha" if trilha else "sem trilha"}, '
          f'{len(usados)} efeitos de {len(nomes)} vagas')
    if rel['vagas_sem_arquivo']:
        print('Vagas sem arquivo (efeito pulado):', ', '.join(rel['vagas_sem_arquivo']))
    if rel['vagas_mudas']:
        print('AVISO: vagas com arquivo mudo (placeholder?):', ', '.join(rel['vagas_mudas']))

if __name__ == '__main__':
    montar()
