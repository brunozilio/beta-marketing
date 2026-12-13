# Vagas de efeito sonoro: cada som do edit tem um NOME fixo. O arquivo pode vir de qualquer lugar
# (Epidemic na conta do usuario, pack padrao do kit, arquivo do proprio usuario): o mix acha pelo nome
# da vaga (ordem em config.pastas_sfx) e leva cada som ao NIVEL ABSOLUTO da vaga antes da normalizacao final.
# Assim trocar a biblioteca de sons nao muda o equilibrio da mixagem.
#
# Duas medidas (as mesmas do pack padrao, kit/sfx/vagas.json):
#   'pico' = pico do RMS em janelas de 1 ms, em dBFS (sons de transiente: cliques, teclas, tiques).
#            alvo = o nivel de referencia da vaga (pico do arquivo + ganho de referencia).
#   'k100' = pico de sonoridade ponderada K em janelas de 100 ms, em LUFS (sons longos: whooshes, boom, riser...).
#            Timbres diferentes no mesmo pico de 1 ms soavam de -9 a +14 dB diferentes; com a sonoridade
#            casada, qualquer arquivo fica no volume percebido do som de referencia.
# Os arquivos do pack padrao ja vem nesses niveis (ganho ~0). Arquivo baixado da Epidemic recebe o ganho
# que falta para chegar no mesmo lugar.
# Para os cliques de letra o alvo depende do papel do letreiro (ALVO_LETRA).
# busca = termo sugerido para achar o som no MCP da Epidemic (SearchSoundEffects), em ingles (conferidas).
#
#   python <skill>/motor/vagas.py            lista as vagas e onde cada arquivo foi encontrado (rode no projeto)

ALVO_LETRA = {'forte': -29.2, 'heroi': -27.2, 'leve': -46.1, 'legenda': -51.1}

VAGAS = {
    # vaga            medida  alvo pico  alvo k100  uso                                               busca sugerida
    't_snap1':      {'medida': 'pico', 'alvo': None, 'k100': None, 'uso': 'clique de entrada de letreiro (1 de 3, alternando)', 'busca': 'snap click short'},
    't_mouse':      {'medida': 'pico', 'alvo': None, 'k100': None, 'uso': 'clique de entrada de letreiro (2 de 3)', 'busca': 'mouse click'},
    't_enter':      {'medida': 'pico', 'alvo': None, 'k100': None, 'uso': 'clique de entrada de letreiro (3 de 3)', 'busca': 'keyboard enter key'},
    'txt_shimmer':  {'medida': 'k100', 'alvo': -53.8, 'k100': -49.5, 'uso': 'brilho sob palavra atras da cabeca (0,06 s depois do clique)', 'busca': 'glass shimmer whoosh soft'},
    'tick':         {'medida': 'pico', 'alvo': -58.0, 'k100': None, 'uso': 'tique por caractere de numero (TIQUES)', 'busca': 'ui click tick simple'},
    'tecla_0':      {'medida': 'pico', 'alvo': -27.2, 'k100': None, 'uso': 'tecla real por caractere de numero digitado (1 de 4)', 'busca': 'single keystroke desktop keyboard'},
    'tecla_1':      {'medida': 'pico', 'alvo': -27.2, 'k100': None, 'uso': 'tecla real (2 de 4)', 'busca': 'single keystroke desktop keyboard'},
    'tecla_2':      {'medida': 'pico', 'alvo': -27.2, 'k100': None, 'uso': 'tecla real (3 de 4)', 'busca': 'single keystroke desktop keyboard'},
    'tecla_3':      {'medida': 'pico', 'alvo': -27.2, 'k100': None, 'uso': 'tecla real (4 de 4)', 'busca': 'single keystroke desktop keyboard'},
    'best_whoosh':  {'medida': 'k100', 'alvo': -14.9, 'k100': -19.7, 'uso': 'pan de camera (pico no meio do movimento)', 'busca': 'fast short whoosh'},
    'whoosh_a':     {'medida': 'k100', 'alvo': -41.6, 'k100': -43.3, 'uso': 'entrada de tela cheia', 'busca': 'soft whoosh'},
    'whoosh_b':     {'medida': 'k100', 'alvo': -35.1, 'k100': -42.1, 'uso': 'saida de tela cheia', 'busca': 'soft swoosh'},
    'inicio_flash': {'medida': 'k100', 'alvo': -25.6, 'k100': -30.3, 'uso': 'primeiro quadro do video', 'busca': 'camera flash charging'},
    'final_acute':  {'medida': 'k100', 'alvo': -21.0, 'k100': -26.4, 'uso': 'fim do video (o FIM do arquivo cai no ultimo quadro)', 'busca': 'short acute whoosh'},
    'boom':         {'medida': 'k100', 'alvo': -17.2, 'k100': -20.8, 'uso': 'impacto grave nas palavras atras da cabeca (SONS_EXTRA; use ajuste 0 a -6)', 'busca': 'cinematic deep boom impact'},
    'riser':        {'medida': 'k100', 'alvo': -33.5, 'k100': -30.0, 'uso': 'subida antes de virada emocional (SONS_EXTRA)', 'busca': 'dramatic riser swell'},
    'notif':        {'medida': 'k100', 'alvo': -33.8, 'k100': -43.6, 'uso': 'mensagem citada na fala (SONS_EXTRA)', 'busca': 'notification message alert'},
    'papel':        {'medida': 'k100', 'alvo': -28.3, 'k100': -32.5, 'uso': 'papel na mesa nas telas cheias (SONS_EXTRA)', 'busca': 'paper envelope handle'},
}
CLIQUES = ['t_snap1', 't_mouse', 't_enter']
ALVO_SOM_PROPRIO = -30.0      # som fora da lista (arquivo do usuario em <projeto>/sfx): pico 1 ms de partida
SILENCIO_DB = -70.0           # arquivo mais baixo que isso e tratado como mudo (placeholder): sem ganho

def medida(vaga):
    v = VAGAS.get(vaga)
    return v['medida'] if v else 'pico'

def alvo(vaga, papel=None):
    """nivel alvo da vaga na medida dela (dBFS de pico 1 ms, ou LUFS K de 100 ms)"""
    if vaga in CLIQUES:
        return ALVO_LETRA[papel or 'forte']
    v = VAGAS.get(vaga)
    if not v: return ALVO_SOM_PROPRIO
    return v['k100'] if v['medida'] == 'k100' else v['alvo']

if __name__ == '__main__':
    import os, glob
    import config
    for nome, v in VAGAS.items():
        achado = None
        for d in config.pastas_sfx():
            ach = sorted(glob.glob(os.path.join(d, nome + '.*')))
            if ach: achado = ach[0]; break
        nivel = 'por papel' if v['alvo'] is None else (f"{v['k100']:.1f} LUFS" if v['medida'] == 'k100'
                                                        else f"{v['alvo']:.1f} dB")
        print(f"{nome:13s} {nivel:>10s}  {'OK  ' + achado if achado else 'FALTA'}   busca: {v['busca']}")
