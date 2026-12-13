# EXEMPLO de roteiro.py no padrao (fala ficticia, so para mostrar o formato; os tempos nao valem para outro video).
# Video horizontal, 19,0 s, 3 planos: cortes em 7.20 e 13.40 (de cortes.json). Plano 2 tem tela cheia de mesa.
# palavras.txt ficticio:
#   [0.00-3.90] Durante@0.00 tres@0.42 anos@0.66 eu@0.98 achei@1.10 que@1.40 o@1.52 problema@1.62 da@2.10 minha@2.22
#               empresa@2.48 era@2.96 vender@3.12 pouco.@3.52
#   [4.10-7.00] Ate@4.10 que@4.40 eu@4.52 abri@4.64 a@4.98 planilha@5.06 e@5.70 vi@5.82 o@5.98 que@6.08 estava@6.20
#               acontecendo@6.42 de@6.80 verdade.@6.88
#   [7.30-10.40] Eu@7.30 faturava@7.42 bem,@7.96 mas@8.30 o@8.52 dinheiro@8.60 sumia@9.10 no@9.48 meio@9.60 do@9.84
#                caminho.@9.94
#   [10.60-13.20] Trinta@10.60 por@10.96 cento@11.10 ia@11.46 embora@11.58 em@11.98 custo@12.10 que@12.50 ninguem@12.62 via.@12.96
#   [13.50-16.00] Hoje@13.50 eu@13.80 olho@13.92 esse@14.20 numero@14.40 toda@14.86 segunda-feira.@15.10
#   [16.20-18.40] E@16.20 foi@16.32 isso@16.50 que@16.80 mudou@16.92 tudo.@17.40
import letreiros as L
import cenas as C
import documentos as D
from motor import BRANCO, ACENTO

TRILHA = 'musica/trilha.wav'
TRILHA_DB = -10.0

# camera: keyframe parado no inicio de cada plano; deriva 'lin'; pans 'io' de ~1 s antes de cada bloco lateral.
# Forma curta (recomendada no SKILL.md): PLANO = L.plano_base(o={0: 0.70, 1: 0.50, 2: 0.30}) e depois
# PLANO = L.pan(PLANO, 3.00, o=0.84) e PLANO = L.pan(PLANO, 15.90, o=0.50). A lista abaixo e o formato manual.
PLANO = [
    (0.00, 0.70, 1.00, 'lin'), (3.00, 0.70, 1.02, 'io'), (4.10, 0.84, 1.03, 'lin'),     # bloco a esquerda -> heroi
    (7.20, 0.50, 1.00, 'lin'), (10.60, 0.50, 1.04, 'lin'),                              # plano fechado
    (13.40, 0.30, 1.00, 'lin'), (15.90, 0.30, 1.02, 'io'), (16.90, 0.50, 1.03, 'lin'), (19.0, 0.50, 1.05, 'lin'),
]
L.iniciar(PLANO)

# plano 1 (aberto): legenda -> bloco lateral -> palavra atras da cabeca
L.leg([(0.00, 'Durante')], 0.40)
TECLADO = L.digita(0.40, 0.98, '3 anos')                 # numero falado vira algarismo, digitado
L.leg([(0.98, 'eu achei que')], 1.52)
L.bloco(1.60, L.ZE_X, 760, [(1.52, 'o problema da', 'light', 66), (2.48, 'minha empresa', 'bold', 110),
                            (3.12, 'era vender pouco', 'serif', 120, ACENTO)], 4.05)
L.heroi(5.00, 4.10, 'até que eu abri a', 5.02, 'planilha.', 7.20)

# plano 2 (fechado): legenda, capa atras da cabeca, e a tela cheia com a planilha
L.leg([(7.30, 'Eu faturava bem,'), (8.30, 'mas o dinheiro')], 9.08)
L.capa(9.20, None, None, 9.06, 'sumia', 10.55, lado='esq')
L.leg([(9.48, 'no meio do caminho.')], 10.55)

planilha = C.Camada(('doc', 'planilha'), C.pose_kf([(10.60, (760, 2700, 10, 0.70, 1), 'out'),
                                                    (11.05, (760, 1380, -3, 0.70, 1), 'lin'),
                                                    (13.40, (762, 1376, -2.6, 0.70, 1), 'lin')]),
                    marca_texto=[('total', 12.10, 0.45)], z=2)
recibo = C.Camada(('doc', 'recibo'), C.pose_kf([(10.60, (230, 2200, -14, 0.52, 1), 'lin'),
                                                (13.40, (234, 2196, -13.6, 0.52, 1), 'lin')]), z=1)
alvo = planilha.marca_mundo(12.2, 'total')
camC = [(10.60, (760, 1380, 0.90), 'lin'), (11.70, (760, 1380, 0.93), 'io'),
        (12.50, (alvo[0], alvo[1] + 100, 1.25), 'lin'), (13.40, (alvo[0], alvo[1] + 96, 1.27), 'lin')]
txC = [C.TextoCena(10.56, 11.50, '30%', 'bold', 230, 540, 420),
       C.TextoCena(11.50, 13.40, 'ia embora', 'serif', 150, 540, 400, cor=C.OURO)]
CENAS = [C.Cena(10.60, 13.40, camC, [recibo, planilha], txC)]

# plano 3 (aberto): bloco a direita, legenda, fecho em serifa
L.bloco(13.55, L.ZD_X, 700, [(13.50, 'hoje eu olho', 'light', 66), (14.40, 'esse número', 'bold', 120)], 14.84)
L.leg([(14.86, 'toda segunda-feira.')], 15.90)
L.leg([(16.20, 'E foi isso')], 16.92)
L.forte(16.90, 19.0, 'que mudou tudo.', 'serif', 170, ACENTO)

TIQUES = []
SONS_EXTRA = [('boom', 5.02, -2), ('boom', 9.06, -3), ('papel', 10.62, 0, 'inicio'), ('riser', 16.40, -2),
              ('boom', 16.90, -2)]

ELEMENTOS, SONS = L.finalizar([(c.t0, c.t1, getattr(c, 'manter_legenda', False)) for c in CENAS])
