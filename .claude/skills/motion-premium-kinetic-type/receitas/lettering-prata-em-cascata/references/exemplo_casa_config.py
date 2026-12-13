# Config Ronny1 do projeto de exemplo "Compramos uma casa para destruir".
# Rodar:  PROJETO=<pasta do projeto> python ../scripts/ronny1.py all exemplo_casa_config.py
# Tempos em segundos da timeline de saida (o arquivo base comeca em 0).
import os
PROJ = os.environ.get("PROJETO", os.getcwd())   # pasta do projeto
SRC = os.path.join(PROJ, "RENDERS", "FONTES BASE COMPRAMOS UMA CASA.mp4")
OUTDIR = os.path.join(PROJ, "EDIT")
NAME = "COMPRAMOS UMA CASA EDIT"
START, END = 0.0, 926 / 24          # o base tinha preto + take alternativo depois de 38,6 s

# trilha: o drop (grave entra em 10,02 s na musica) cai no corte pro b-roll da casa (2,917 s)
MUSIC = dict(file=OUTDIR + "/ASSETS/musica.wav",   # formato do MUSIC em lettering-prata-em-cascata.md
             offset=10.02 - 2.917, gain_db=-5.5, duck_db=-6.0, fade_out=0.7)

# trechos sem rosto (b-roll): o zoom ancora no centro em vez do rosto
BROLL = [(2.917, 6.583), (10.875, 13.792)]

# camera: (inicio, duracao, zoom_de, zoom_para) com easy ease, ancorado no rosto
CAM = [
    (0.00, 0.70, 1.22, 1.00),   # abre o hook vindo de perto
    (0.95, 0.45, 1.00, 1.16),   # punch em "450 mil"
    (2.92, 3.66, 1.00, 1.12),   # b-roll casa/escavadeira: push lento
    (6.58, 0.60, 1.20, 1.00),   # volta pro rosto vindo de perto
    (9.95, 0.40, 1.00, 1.20),   # "terreno"
    (10.88, 2.91, 1.00, 1.10),  # aereo: push lento
    (13.79, 0.75, 1.22, 1.00),  # "onde nao sobra lote vazio"
    (16.30, 0.60, 1.00, 1.10),  # "comprar"
    (17.62, 0.28, 1.10, 1.28),  # "demolir" punch
    (18.60, 0.70, 1.28, 1.04),  # "devolver"
    (21.05, 0.40, 1.04, 1.18),  # "maior"
    (23.10, 0.80, 1.18, 1.00),
    (25.20, 1.20, 1.00, 1.08),  # "isso tem um nome" push lento
    (26.42, 0.30, 1.08, 1.26),  # "URBAN INFILL"
    (27.70, 0.60, 1.26, 1.00),
    (28.85, 0.50, 1.00, 1.14),  # "coragem"
    (30.40, 0.30, 1.14, 1.30),  # "450 mil"
    (32.35, 0.65, 1.30, 1.00),
    (33.55, 0.40, 1.00, 1.14),  # "segue"
    (34.75, 0.60, 1.14, 1.02),
    (36.80, 0.55, 1.02, 1.20),  # "nova"
]

# motion de icones: casa velha sobe -> quebra em "demolir" -> casa nova se monta em "devolver no lugar"
MOTIONS = [
    dict(bg_in=16.28, out=21.70, center=(0.50, 0.47), width=560,
         a=dict(icon="old_house", t=16.32, enter="bottom"),
         break_t=17.70,
         b=dict(icon="new_house", t=18.60, enter="assemble"),
         sparkle=20.50, grow=21.18, exit="down"),
]

# letterings: (estilo, cor, [(palavra, tempo_da_fala), ...]); estilos small|smallbi|big|bigi; cores white|silver|red
DUR = END - START
BLOCKS = [
    dict(y=TOP, end=3.55, lines=[
        ("small", "white", [("Nós", 0.05), ("pagamos", 0.14)]),
        ("big", "silver", [("450", 0.62), ("MIL", 1.14)]),
        ("smallbi", "white", [("dólares", 2.18), ("nessa", 2.52), ("casa", 3.28)]),
    ]),
    dict(y=MID, end=6.40, lines=[
        ("small", "white", [("E", 3.78), ("vai", 4.26)]),
        ("big", "red", [("DEMOLIR", 4.52)]),
    ]),
    dict(y=TOP, end=7.55, lines=[
        ("small", "white", [("Parece", 5.62)]),
        ("bigi", "silver", [("loucura", 6.16)]),
    ]),
    dict(y=LOW, end=10.80, lines=[
        ("small", "white", [("Não", 8.38), ("foi", 8.72), ("a", 9.10), ("casa,", 9.28)]),
        ("big", "silver", [("TERRENO", 10.05)]),
    ]),
    dict(y=MID, end=13.55, lines=[
        ("small", "white", [("Um", 10.94), ("bairro", 11.02)]),
        ("big", "silver", [("nobre", 11.38)]),
        ("smallbi", "white", [("e", 11.92), ("consolidado", 11.98)]),
    ]),
    dict(y=TOP, end=15.35, lines=[
        ("small", "white", [("Onde", 13.62), ("não", 13.90), ("sobra", 14.16)]),
        ("bigi", "silver", [("lote", 14.64), ("vazio", 14.98)]),
    ]),
    dict(y=TOP, end=17.55, lines=[
        ("small", "white", [("Comprar", 16.38), ("a", 16.70), ("casa", 16.92)]),
        ("big", "silver", [("antiga", 17.10)]),
    ]),
    dict(y=LOW, end=19.90, lines=[
        ("big", "red", [("DEMOLIR", 17.70)]),
        ("smallbi", "white", [("e", 18.44), ("devolver", 18.64)]),
    ]),
    dict(y=TOP, end=21.62, lines=[
        ("small", "white", [("Uma", 20.06), ("casa", 20.28), ("nova,", 20.52)]),
        ("big", "silver", [("maior", 21.20)]),
    ]),
    dict(y=LOW, end=22.85, lines=[
        ("small", "white", [("com", 21.70), ("projeto", 22.00)]),
        ("bigi", "silver", [("autoral", 22.30)]),
    ]),
    dict(y=TOP, end=25.05, lines=[
        ("small", "white", [("Para", 22.96), ("as", 23.16), ("famílias", 23.36)]),
        ("smallbi", "white", [("que", 24.02), ("querem", 24.18), ("morar", 24.50), ("aqui", 24.80)]),
    ]),
    dict(y=TOP, end=27.62, lines=[
        ("small", "white", [("Isso", 25.24), ("tem", 25.70), ("um", 25.94), ("nome", 26.04)]),
        ("big", "silver", [("URBAN", 26.50), ("INFILL", 27.06)]),
    ]),
    dict(y=TOP, end=29.80, lines=[
        ("small", "white", [("Você", 28.28), ("teria", 28.62)]),
        ("bigi", "silver", [("coragem?", 28.94)]),
    ]),
    dict(y=LOW, end=32.30, lines=[
        ("small", "white", [("De", 29.46), ("demolir", 29.50), ("uma", 29.88), ("casa", 30.00), ("de", 30.28)]),
        ("big", "red", [("450", 30.48), ("MIL", 31.00)]),
        ("smallbi", "white", [("dólares?", 31.80)]),
    ]),
    dict(y=TOP, end=34.30, lines=[
        ("small", "white", [("Comenta", 32.56), ("aí", 33.04), ("e", 33.22), ("me", 33.54)]),
        ("big", "silver", [("SEGUE", 33.64)]),
    ]),
    dict(y=TOP, end=36.40, lines=[
        ("small", "white", [("Essa", 34.80), ("casa", 35.00)]),
        ("bigi", "silver", [("virando", 35.30), ("outra", 35.78)]),
    ]),
    dict(y=TOP, end=DUR + 1, lines=[
        ("small", "white", [("Uma", 36.48), ("casa", 36.68)]),
        ("big", "silver", [("nova", 36.92)]),
    ]),
]
