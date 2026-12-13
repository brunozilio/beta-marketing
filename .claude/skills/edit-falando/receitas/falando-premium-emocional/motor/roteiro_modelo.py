# Roteiro do projeto (o Claude preenche a partir de palavras.txt e cortes.json, seguindo o SKILL.md).
# Exemplo completo e validado: <skill>/exemplos/<video-de-exemplo>/roteiro.py
import letreiros as L
import cenas as C
import motor as M
from motor import Letreiro, Digita, Guia, BRANCO, ACENTO

TRILHA = 'musica/trilha.wav'      # trilha do Epidemic editada para a duracao exata do video
TRILHA_DB = -10.0                 # trilha ~16 dB abaixo da voz durante a fala (ducking automatico)

# ------------------------------------------------------------------ camera
# Um keyframe no INICIO de cada plano (tempo do corte, de cortes.json) entrando parado:
#   (t, o, z, ease)  o = posicao do rosto na largura (0.70 rosto a direita / 0.30 a esquerda / 0.50 centro;
#   0.82-0.87 para palavra serifada ao lado do rosto), z = zoom (1.00 a ~1.06, deriva lenta), ease 'lin' ou 'io'.
# Pans entre blocos: keyframe 'io' de ~1,0-1,2 s antes do novo bloco. Planos fechados: o=0.50 (a trava de
# cabeca centraliza sozinha se o rosto nao couber).
PLANO = [
    (0.00, 0.70, 1.00, 'lin'), (5.00, 0.70, 1.03, 'lin'),
]

L.iniciar(PLANO)
TECLADO, TIQUES = [], []          # instantes de som de teclado (30%) / tique, para numeros digitados

# ------------------------------------------------------------------ letreiros (texto do comeco ao fim)
# L.leg([(t, 'texto'), ...], fim)                       base, 1 a 3 palavras, troca seca
# L.forte(t0, t1, 'palavra')                            palavra que carrega o sentido da frase
# L.bloco(t_ref, L.ZE_X, 720, [(t, 'txt', 'light'|'bold'|'serif', tam[, ACENTO]), ...], fim)
# L.heroi(t_ref, t_peq, 'linha pequena', t_grande, 'palavra.', fim)      plano aberto, camera o=0.82
# L.capa(t_ref, t_peq, 'linha', t_grande, 'palavra', fim, lado='esq'|'dir')  plano fechado, alternar lados
# TECLADO = L.digita(t0, t1, '5 a 10')                  numero digitado (som de teclado)
# L.nome(t0, t1, 'Nome', 'Cargo', 'Empresa')            lower third

# ------------------------------------------------------------------ telas cheias (opcional)
CENAS = []

# ------------------------------------------------------------------ sons pontuais (opcional)
SONS_EXTRA = []                   # ('boom', t, -18.9) etc. Cliques de letra, whooshes, inicio e fim sao automaticos.

ELEMENTOS, SONS = L.finalizar([(c.t0, c.t1) for c in CENAS])
