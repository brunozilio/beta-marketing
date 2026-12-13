# Mixagem (rode de dentro da pasta do projeto): voz do bruto + trilha com ducking + efeitos.
# Niveis = os validados no video de exemplo. O roteiro.py so diz ONDE; aqui ja esta o QUANTO.
#   python <skill>/motor/mix.py        -> saida/mix.wav (-14 LUFS, pico -1,2 dBTP)
import os, glob, random, subprocess, functools
import numpy as np
import config
import motor as M
import roteiro

FF = config.FF
DUR = M.N_QUADROS / M.FPS

# ---------------------------------------------------------------- niveis validados (dB)
ALVO_LETRA = {'forte': -29.2, 'heroi': -27.2, 'leve': -46.1, 'legenda': -51.1}   # pico RMS de 1 ms do clique
SHIMMER_DB = -31.9          # brilho por baixo do snap nas palavras atras da cabeca
TICK_DB = -35.9             # tique por caractere de numero digitado
TECLA_DB = -10.46           # teclado real por caractere ("5 a 10"): 30% do arquivo
WHOOSH_CAMERA_DB = getattr(roteiro, 'WHOOSH_CAMERA_DB', -12.9)   # "Best Whoosh" em cada pan
WHOOSH_CENA_DB = -26.8      # whoosh suave na entrada e na saida das telas cheias
INICIO_DB = -9.9            # flash charging no comeco do clipe
FINAL_DB = -15.8            # "Acute Whoosh": o FIM do arquivo cai no ultimo quadro (-20% 02 v3)
TRILHA_DB = getattr(roteiro, 'TRILHA_DB', -10.0)
# A trilha e normalizada para o volume da trilha APROVADA (v8: -15,3 LUFS integrado) antes do ganho acima.
# Sem isso, uma faixa mixada mais alta entra mais alta (02 v1: faixa a -10,3 LUFS = 5 dB acima, "atrapalhando a voz").
TRILHA_REF_LUFS = -15.3
TRILHA_INICIO = getattr(roteiro, 'TRILHA_INICIO', 0.0)   # s: comeca a trilha mais adiante (edicao mais longa que o video)
VARIACOES = ['t_snap1', 't_mouse', 't_enter']     # 1o estalo do snap, clique de mouse, enter (alternando)

def arquivo_sfx(nome):
    for d in (config.caminho('sfx'), config.SFX_DIR):
        achados = sorted(glob.glob(os.path.join(d, nome + '.*')))
        if achados: return achados[0]
    raise FileNotFoundError(f'efeito sonoro nao encontrado: {nome}. Ponha o arquivo {nome}.wav em '
                            f'{config.caminho("sfx")} ou em {config.SFX_DIR}.')

@functools.lru_cache(maxsize=64)
def medir(nome):
    """(pico RMS 1 ms em dB, inicio do estalo s, instante do pico s, duracao s)"""
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', arquivo_sfx(nome), '-ac', '1', '-ar', '48000',
                                      '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(float) / 32768
    e = np.array([np.sqrt((x[i * 48:(i + 1) * 48] ** 2).mean()) for i in range(len(x) // 48)])
    ed = 20 * np.log10(e + 1e-9)
    inicio = next(i for i in range(len(ed)) if ed[i] > ed.max() - 20) / 1000.0
    return float(ed.max()), inicio, float(np.argmax(ed)) / 1000.0, len(x) / 48000.0

SFX = []      # (nome, instante, ganho dB, alinhamento) alinhamento: 'estalo' | 'pico' | 'inicio' | 'fim'

# letreiros: um clique por entrada, alternando as 3 variacoes sem repetir seguido; o ESTALO cai no quadro
rnd = random.Random(7); ult = None
for (t, f, g) in sorted(getattr(roteiro, 'SONS', [])):
    papel = f[4:] if f.startswith('TXT:') else None
    if papel:
        v = rnd.choice([x for x in VARIACOES if x != ult]); ult = v
        SFX.append((v, t, ALVO_LETRA[papel] - medir(v)[0], 'estalo'))
        if papel == 'heroi': SFX.append(('txt_shimmer', t + 0.06, SHIMMER_DB, 'pico'))
    else:
        SFX.append((f, t, g, 'pico'))

# numeros digitados
for i, t in enumerate(getattr(roteiro, 'TECLADO', [])):
    SFX.append((f'tecla_{i % 4}', t, TECLA_DB, 'estalo'))
for t in getattr(roteiro, 'TIQUES', []):
    SFX.append(('tick', t, TICK_DB, 'estalo'))

# camera: "Best Whoosh" no meio de cada pan (Easy Ease) da pessoa e das telas cheias
import cenas as _C
janelas = [(c.t0, c.t1) for c in _C.cenas()]
for a, b in zip(roteiro.PLANO, roteiro.PLANO[1:]):
    meio = (a[0] + b[0]) / 2
    if a[3] == 'io' and not any(j0 <= meio < j1 for j0, j1 in janelas):
        SFX.append(('best_whoosh', meio, WHOOSH_CAMERA_DB, 'pico'))
for c in _C.cenas():
    for a, b in zip(c.cam_kfs, c.cam_kfs[1:]):
        if a[2] == 'io': SFX.append(('best_whoosh', (a[0] + b[0]) / 2, WHOOSH_CAMERA_DB, 'pico'))
    SFX.append(('whoosh_a', c.t0, WHOOSH_CENA_DB, 'pico'))
    SFX.append(('whoosh_b', c.t1, WHOOSH_CENA_DB, 'pico'))

# abertura e final (regra fixa)
SFX.append(('inicio_flash', 0.0, INICIO_DB, 'inicio'))
SFX.append(('final_acute', DUR, FINAL_DB, 'fim'))

# pontuais do video (impactos, papel, notificacao, riser): ja nos niveis finais
for item in getattr(roteiro, 'SONS_EXTRA', []):
    nome, t, g = item[:3]; al = item[3] if len(item) > 3 else 'pico'
    SFX.append((nome, t, g, al))

# ganho geral opcional de TODOS os efeitos (roteiro.SFX_GANHO, dB; padrao 0): baixa os efeitos
# de um projeto (ex.: -5 dB) sem mexer nos niveis validados dos outros projetos.
SFX_GANHO = getattr(roteiro, 'SFX_GANHO', 0.0)
SFX[:] = [(n, t, g + SFX_GANHO, a) for (n, t, g, a) in SFX]

def lufs(path):
    import re
    r = subprocess.run([FF, '-hide_banner', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    v = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)
    return float(v[-1]) if v else TRILHA_REF_LUFS

def conferir_fim_trilha(path):
    """a trilha tem que ir ate o fim: avisa se ela 'morre' antes dos ultimos ~3 s
    (o final de algumas edicoes do Epidemic comeca 10-15 s antes e cai 30 dB)."""
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
                                     capture_output=True).stdout, np.int16).astype(float) / 32768
    x = x[int(TRILHA_INICIO * 8000):]
    db = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * 8000):int(b * 8000)] ** 2).mean()) + 1e-9)
    corpo = np.median([db(s, s + 2) for s in np.arange(5, max(6, DUR - 12), 2)])
    ruins = [s for s in np.arange(max(0, DUR - 12), DUR - 3, 2.0) if db(s, s + 2) < corpo - 9]
    if ruins:
        print(f'AVISO TRILHA: cai mais de 6 dB a partir de {ruins[0]:.0f}s (fim {DUR:.0f}s). Refaca a edicao no Epidemic '
              f'com o final da musica nos ultimos ~3 s (requiredRegionsAtOffsets) antes de entregar.')
    else:
        print('trilha vai ate o fim: ok')

def montar():
    global TRILHA_DB
    os.makedirs(config.caminho('saida'), exist_ok=True)
    trilha = config.caminho(getattr(roteiro, 'TRILHA', os.path.join('musica', 'trilha.wav')))
    conferir_fim_trilha(trilha)
    corr = TRILHA_REF_LUFS - lufs(trilha)
    print(f'trilha {TRILHA_REF_LUFS - corr:.1f} LUFS -> correcao {corr:+.1f} dB + TRILHA_DB {TRILHA_DB:+.1f} dB')
    TRILHA_DB = TRILHA_DB + corr
    # voz normalizada (opcional, roteiro.VOZ_LUFS): bruto com voz baixa (ex.: -25,6 LUFS) deixa a
    # trilha alta demais em relacao a ela. Ganho na voz + os mesmos dB nos efeitos (mantem a relacao voz x efeitos)
    voz_g = 0.0
    if getattr(roteiro, 'VOZ_LUFS', None) is not None:
        voz_g = roteiro.VOZ_LUFS - lufs(config.SRC)
        SFX[:] = [(n, t, g + voz_g, a) for (n, t, g, a) in SFX]
        print(f'voz {roteiro.VOZ_LUFS - voz_g:.1f} LUFS -> {voz_g:+.1f} dB (efeitos juntos)')
    nomes = sorted({s[0] for s in SFX})
    ins = ['-i', config.SRC, '-i', trilha]
    for nm in nomes: ins += ['-i', arquivo_sfx(nm)]
    idx = {nm: k + 2 for k, nm in enumerate(nomes)}
    usos = {nm: [s for s in SFX if s[0] == nm] for nm in nomes}
    fil = [f'[0:a]aresample=48000,volume={voz_g:.2f}dB,highpass=f=70,acompressor=threshold=0.08:ratio=2.5:attack=8:release=160:makeup=1.6,'
           'asplit=2[voz][sc]',
           f'[1:a]atrim=start={TRILHA_INICIO:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume={TRILHA_DB}dB,afade=t=in:d=1.2,afade=t=out:st={DUR - 1.8:.3f}:d=1.8,'
           f'atrim=0:{DUR:.3f}[mus0]',
           '[mus0][sc]sidechaincompress=threshold=0.035:ratio=5:attack=40:release=650:makeup=1[mus]']
    labels = ['[voz]', '[mus]']
    for nm in nomes:
        lst = usos[nm]
        _, ini_estalo, t_pico, dur = medir(nm)
        copias = [f'[{nm}_{j}]' for j in range(len(lst))]
        fil.append(f'[{idx[nm]}:a]aresample=48000,asplit={len(lst)}' + ''.join(copias) if len(lst) > 1
                   else f'[{idx[nm]}:a]aresample=48000,anull{copias[0]}')
        for j, (_, t, g, al) in enumerate(lst):
            off = {'estalo': ini_estalo, 'pico': t_pico, 'inicio': 0.0, 'fim': dur}[al]
            ms = max(0, int(round((t - off) * 1000)))
            fil.append(f'{copias[j]}volume={g:.2f}dB,adelay={ms}|{ms}[s_{nm}_{j}]')
            labels.append(f'[s_{nm}_{j}]')
    fil.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{DUR:.3f},'
               'loudnorm=I=-14:TP=-1.2:LRA=11[out]')
    script = config.caminho('saida', 'mix_filtro.txt')
    open(script, 'w', encoding='utf-8').write(';\n'.join(fil))
    saida = config.caminho('saida', 'mix.wav')
    subprocess.run([FF, '-v', 'error', '-y'] + ins + ['-/filter_complex', script, '-map', '[out]',
                                                      '-ar', '48000', '-c:a', 'pcm_s24le', saida], check=True)
    print(saida, len(SFX), 'efeitos')

if __name__ == '__main__':
    montar()
