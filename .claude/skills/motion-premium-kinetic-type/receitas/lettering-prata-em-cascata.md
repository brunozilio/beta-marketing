# Lettering prata em cascata (motor Ronny1)

Pacote de edição para vertical falado: lettering prata/vermelho em cascata + zooms com easy ease + motion de
ícones com fundo borrado + trilha + teclado + stems + alpha. As medidas do estilo estão em
`receitas/lettering-prata-em-cascata/references/estilo_cau.md`; um projeto aprovado inteiro, como config, em
`receitas/lettering-prata-em-cascata/references/exemplo_casa_config.py` (copie e adapte: é o jeito mais rápido de
acertar o formato).

O motor é `receitas/lettering-prata-em-cascata/scripts/ronny1.py`. Você escreve um **config.py** por vídeo (o
editorial: o que vira lettering, onde entram os zooms e os motions, qual música) e o motor faz o resto. O trabalho que
importa é o editorial.

## Ambiente
```
D=.claude/skills/motion-premium-kinetic-type/receitas/lettering-prata-em-cascata
PY="$D/.venv/bin/python"
R1="$D/scripts/ronny1.py"
```
- Venv próprio (numpy, pillow, opencv headless, faster-whisper, av). Se não existir:
  `python3 -m venv "$D/.venv"` e
  `"$D/.venv/bin/pip" install numpy pillow opencv-python-headless faster-whisper "av<14"`.
- Sem GPU, a transcrição cai sozinha para o modelo medium na CPU.
- ffmpeg e ffprobe do PATH. Rode em segundo plano com log; render longo segue a skill `render-local`.

## Fluxo
1. **Olhe o vídeo base** (folha de contato a cada 2 s; a skill `estudar-referencia` faz isso). Bases exportadas do
   Premiere costumam ter preto e takes extras depois da edição: ache o fim real (`END`) e os trechos de b-roll
   (`BROLL`, onde não há rosto). Se a pessoa mandou uma referência nova, estude-a quadro a quadro antes e
   compare com `receitas/lettering-prata-em-cascata/references/estilo_cau.md`.
2. **Transcreva:** `$PY $D/scripts/transcribe.py BASE.mp4 <EDIT>/_work/transcricao.json --end <END>` → texto com
   tempo por palavra.
3. **Crie a pasta `<projeto>/EDIT/` e escreva `EDIT/config.py`** (formato abaixo).
4. **Música:** busque pelo MCP da Epidemic Sound, se estiver conectado (`SearchRecordings`, `vocals:false`, duração >
   vídeo, clima do assunto), e baixe o WAV para `EDIT/ASSETS/`; sem o MCP, peça a trilha à pessoa. Rode
   `$PY $R1 drop musica.wav` para ver onde o grave entra e alinhe esse drop com um corte forte (o primeiro corte pro b-roll funciona bem): `offset = t_drop_musica - t_corte_video`.
5. **Confira:** `$PY $R1 check config.py` (zona segura) e `$PY $R1 preview config.py 1.6,4.6,10.2,...` → leia
   `EDIT/_work/preview.jpg`. Pegue quadros no meio das entradas, nos punch-ins e no motion. Ajuste e repita.
6. **Gere:** `$PY $R1 all config.py` (áudio → vídeo + alpha → letterings em fundo preto). ~10 min para 40 s na
   4060 Ti, rode em background.
7. **QC no arquivo final:** tira quadro a quadro de uma entrada de lettering e de um punch-in, e quadros com as
   faixas do HUD pintadas por cima (topo 220 px, base 400 px, coluna de botões à direita) para provar a margem.

## config.py
```python
SRC = r"<.../RENDERS/BASE.mp4>"; OUTDIR = r"<.../EDIT>"; NAME = "NOME EDIT"
START, END = 0.0, 38.583
MUSIC = dict(file=OUTDIR + "/ASSETS/musica.wav", offset=7.10, gain_db=-5.5, duck_db=-6.0, fade_out=0.7)
BROLL = [(2.917, 6.583)]
CAM = [(0.00, 0.70, 1.22, 1.00),          # (inicio, duracao, zoom_de, zoom_para), easy ease
       (0.95, 0.45, 1.00, 1.16)]           # punch na palavra forte
MOTIONS = [dict(bg_in=16.28, out=21.70, a=dict(icon="old_house", t=16.32, enter="bottom"), break_t=17.70,
                b=dict(icon="new_house", t=18.60, enter="assemble"), sparkle=20.50, grow=21.18, exit="down")]
BLOCKS = [dict(y=TOP, end=3.55, lines=[
    ("small", "white", [("Nós", 0.05), ("pagamos", 0.14)]),
    ("big", "silver", [("450", 0.62), ("MIL", 1.14)]),
    ("smallbi", "white", [("dólares", 2.18), ("nessa", 2.52), ("casa", 3.28)])])]
```
- `TOP`, `MID`, `LOW` já existem no config (acima da cabeça / centro / peito). O motor empurra qualquer bloco
  para dentro da zona segura do Instagram e estreita os blocos de baixo para não passarem sob os botões.
- Estilos: `small` (Medium), `smallbi` (Bold Italic), `big` (Heavy), `bigi` (Heavy Italic). Cores: `white`,
  `silver`, `red`. O tamanho da linha grande se ajusta sozinho para caber.
- `end` é quando o bloco começa a sair (blur ~0,24 s). Deixe o próximo bloco na **outra** posição (TOP↔LOW) quando
  ele entra antes de o anterior terminar de sair, senão os dois se sobrepõem.
- Ícones prontos em `receitas/lettering-prata-em-cascata/scripts/motion.py`: `old_house`, `new_house`, `dollar_cycle`, `key`. Para outro assunto, desenhe
  um ícone novo ali com as mesmas funções de desenho (canvas 1000x1000, branco = cheio, preto = vazado) ou passe o
  caminho de um PNG com alpha. Mantenha chapado e legível em ~560 px de largura.

## Decisões editoriais (o que faz ficar bom)
- **Quase sempre há um lettering na tela**, um bloco por ideia (2–4 s): linha pequena com a frase de apoio,
  palavra grande com o conceito (número, verbo forte, nome). Vermelho só para choque/negativo ("DEMOLIR", valor
  em dinheiro), no máximo 3–4 vezes no vídeo, senão perde força.
- Hook: o número ou a frase-choque do começo vira o primeiro bloco, desde o quadro 0.
- **Zooms:** um movimento a cada 1–3 s. Punch-in curto (0,25–0,45 s) na palavra forte, volta mais lenta (0,6–0,8 s),
  zoom-out 1,2 → 1,0 logo depois de cada corte para o rosto, push lento (linear-ish) no b-roll. Não passe de ~1,30:
  a imagem do celular amolece.
- **Motion de ícones** quando a fala descreve uma transformação concreta (velho → novo, problema → solução,
  dinheiro entrando). Cada etapa no tempo da palavra: entrada na primeira menção, `break_t` no verbo
  ("demolir"), `b` no "devolver/no lugar", `sparkle` no "nova", `grow` no "maior". Os letterings continuam acima e
  abaixo do ícone.
- O fundo borrado escurece 20%; com céu branco isso é o que deixa o ícone branco legível.

## Entregas (a pessoa finaliza no Premiere e posta no Instagram)
Em `EDIT/`:
- `NOME.mp4`: final com mix.
- `STEMS/00_MIX_COMPLETO, 01_VOZ, 02_MUSICA (já com ducking), 03_SFX_TECLADO, 04_SFX_MOTION`: WAV 24-bit 48k,
  todos do tamanho do vídeo e alinhados, somam o mix.
- `ALPHA/LETTERINGS_ALPHA.mov` e `ALPHA/MOTION_ICONES_ALPHA.mov`: PNG com alpha, timeline inteira;
  `ALPHA/LETTERINGS_FUNDO_PRETO.mp4`: versão leve (a sombra some no preto; avise).
- `ASSETS/`: música e o que baixou.

## Pedidos que costumam vir no meio
- **"faz um motion ali em Xs … me entrega primeiro só essa parte"** → escreva o motion, `preview` nos momentos-chave,
  depois `$PY $R1 audio config.py` e `$PY $R1 range config.py a b` (trecho de ~7 s já com áudio) e mande esse
  arquivo antes de renderizar o resto.
- **"só o motion dos ícones com fundo preto"** → `$PY $R1 motion-black config.py a b`.
- **"cuidado com a margem do Instagram"** → já é padrão; rode `check` e mostre o QC com as faixas pintadas.
- **"letterings separados / alpha / não pesar"** → já sai em `ALPHA/`.
Entregue com o caminho completo de cada arquivo e peça a revisão da pessoa.

## Relato final
Em português, curto: o que entrou (letterings, zooms, música com nome/artista e onde cai o drop, motions), a lista
de arquivos e o que você **não** verificou. Você não ouve o áudio: diga o que mediu (LUFS da voz e da música, pico do
mix, alinhamento do drop e dos SFX) e peça para a pessoa ouvir antes de postar.
