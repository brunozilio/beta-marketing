# Roteiro do projeto. O Claude preenche a partir de palavras.txt e cortes.json, seguindo o SKILL.md.
# Tempos = inicio da palavra falada (palavras.txt). Tudo que nao for usado pode ficar vazio.
import letreiros as L
import cenas as C
import documentos as D
import motor as M
from motor import Letreiro, Digita, Guia, BRANCO, ACENTO

TRILHA = 'musica/trilha.wav'      # trilha na duracao exata do video; None = sem trilha (so voz e efeitos)
TRILHA_DB = -10.0                 # -10 = trilha ~16 dB abaixo da voz durante a fala (ducking automatico)

# ------------------------------------------------------------------ camera
# Base pronta a partir de cortes.json: cada plano entra parado no corte (corte seco) e deriva devagar; nas emendas
# do corte do bruto (jump cut) o zoom alterna 1,00 / 1,12. o = posicao do rosto na largura (0.70 rosto a direita /
# 0.30 a esquerda / 0.50 centro / 0.82-0.87 palavra serifada ao lado do rosto); numero, lista ou {plano: o}.
# Movimentos dentro de um plano: L.pan(PLANO, t, o=...) (pan ~1 s) ou L.pan(PLANO, t, z=..., dur=0.7) (empurrao).
# Video vertical: o e ignorado; use so empurroes.
PLANO = L.plano_base(o=0.70)
L.iniciar(PLANO)
TECLADO, TIQUES = [], []          # instantes de som de tecla / tique, para numeros digitados

# ------------------------------------------------------------------ letreiros (texto do comeco ao fim)
# L.leg_auto(t0, t1)                                    legenda corrida automatica da fala (palavras.txt)
# L.leg([(t, 'texto'), ...], fim)                       a mesma legenda escrita a mao (1 a 3 palavras, troca seca)
# L.forte(t0, t1, 'palavra')                            palavra que carrega o sentido da frase
# L.bloco(t_ref, L.ZE_X, 720, [(t, 'txt', 'light'|'bold'|'serif', tam[, ACENTO]), ...], fim)   x=None: automatico
# L.heroi(t_ref, t_peq, 'linha pequena', t_grande, 'palavra.', fim)      plano aberto, camera o=0.82
# L.capa(t_ref, t_peq, 'linha', t_grande, 'palavra', fim, lado='esq'|'dir')  plano fechado, alternar lados
# TECLADO = L.digita(t0, t1, '5 a 10')                  numero digitado (som de tecla)
# L.nome(t0, t1, 'Nome', 'Cargo', 'Empresa')            lower third

# ------------------------------------------------------------------ telas cheias (opcional)
# Mesa vista de cima com documentos gerados (D.recibo, D.contrato, D.conversa, D.planilha, D.carta).
# Ver o exemplo no SKILL.md. B-roll: C.CenaClipe(t0, t1, 'broll/nome.mp4', inicio=0.0) (baixe com broll.py);
# a legenda corrida continua por cima.
CENAS = []
DOCUMENTOS = {}                   # {'meu_recibo': lambda: D.recibo(valor='R$ 2.300,00')} -> ('doc', 'meu_recibo')

# ------------------------------------------------------------------ sons pontuais (opcional)
# (vaga, t[, ajuste_db[, alinhamento]]). Vagas: boom, riser, notif, papel (lista completa em vagas.py).
# Cliques de letra, whooshes de camera e de tela cheia, inicio e fim sao automaticos.
SONS_EXTRA = []

ELEMENTOS, SONS = L.finalizar([(c.t0, c.t1, getattr(c, 'manter_legenda', False)) for c in CENAS])
