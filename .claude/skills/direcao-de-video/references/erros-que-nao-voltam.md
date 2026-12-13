# Erros que não podem voltar

Cada item: o erro, a regra que o evita (códigos R em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`, C em
`.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`) e a checagem de QA que o pega antes da pessoa ou
do cliente. Se um erro desta lista voltar, a lição era fraca: reescreva a regra mais concreta e ponha a checagem na QA da
skill (skill `melhoria-continua-edicao`). A numeração é citada por outras skills: não renumere.

## Corte e sincronia
1. **Palavra cortada pela marca do Whisper.** O "primeiro silêncio depois da palavra" pode ser pausa no meio da frase.
   Regra: R01, R03, R04. QA: `onda.py` 1 s depois de cada borda, retranscrição de cada trecho, espectrograma das bordas de
   risco (`risco.py`, `qa_bordas.py`).
2. **Retranscrição ignorada como "erro do Whisper".** Palavra faltando na retranscrição é palavra cortada. Regra: R08. QA:
   toda diferença na retranscrição se resolve pela forma de onda antes de entregar.
3. **Alinhamento forçado que mente.** Palavras comidas nas emendas passam pelo alinhamento. Regra: R03, R08. QA: palavra
   "reference-only" confirmada com `ouvir_trechos.py` na voz final e no bruto.
4. **Corte de pausa que come fim de palavra.** Regra: R03 (250 ms de silêncio real no fim). QA: conferir se a voz volta em
   até 250 ms depois de cada corte.
5. **Sobra da frase anterior no começo do corte** ("right?"). Regra: R05. QA: medir os primeiros 0,5 s de todo trecho.
6. **Short acabando antes do fecho.** Regra: R12. QA: ler a transcrição além do último trecho; conferir o fim de todos.
7. **Reel terminando com a sílaba da frase seguinte.** Regra: R13. QA: `qa_fim.py` em todo reel.
8. **Deriva de lip sync por trim em segundos.** +1 quadro por item soma 10 quadros num vlog. Regra: R16. QA:
   `check_items()`, `verify_sync.py` (≤ 5 ms), lip sync no início, meio e fim.
9. **Offset de áudio do iPhone perdido** (−721 ms). Regra: R19. QA: `sync_check.py` (boca × energia da voz), aceitar −40 a
   +60 ms.
10. **MISFRAME e flick no corte.** `-ss` antes do `-i` entrega o quadro anterior em toda troca de câmera; tempo de corte
    arredondado dá flick de 1 quadro; rampa de 1 ms pisca; `-shortest` corta 4 quadros. Regra: R16, R43. QA: `misframe.py`,
    `checa_corpo.py` (0), `conferir.py` ("flick nos cortes: nenhum").
11. **Rodada de alterações que vira filme novo.** Remontar o filme numa rodada de ajuste é reprovado. Regra: R102. QA:
    comparar a versão anterior e a nova antes de mandar.

## Texto e lettering
12. **Palavra curta sozinha numa linha** ("I"). Um caso obriga re-render de lote inteiro. Regra: R22. QA: `qa_solta.py` /
    `palavra.mjs` com zero antes do render.
13. **Texto na frente da boca ou do rosto.** Regra: R20. QA: `qa_boca.py`, `qa_rosto.py`, folha de quadros de cada letreiro
    já com a câmera.
14. **Lettering rápido demais.** Letreiro trocando no lugar e saindo junto com o deslize da câmera. Regra: R26. QA:
    `qa_tempo_letreiros.py <job.json> 0.6 0.45`.
15. **Fonte trocada entre versões.** Render sem `motion_FONT_DIRS` cai em outra fonte sem aviso. Regra: R36. QA: ler as
    linhas `FONT fallback` do build e conferir 2 a 3 palavras grandes contra a V1.
16. **Degradê saindo cinza chapado.** O Ramp cai fora da palavra e o glow esconde na folha. Regra: R37 e a receita Lee. QA:
    `qa_rampa.py` antes de todo render.
17. **Letreiro diferente da fala ou fora do tempo.** Regra: R23, R25. QA: `qa_texto_fala.py`.
18. **Nome errado na tela.** Regra: R24. QA: grafia de todo nome conferida no site do cliente e no glossário.
19. **Nome do produto quebrado** (partido ou no bloco lateral). Regra: R30. QA: `textos_qa.py` (produto partido).
20. **Contorno grosso e glow escuro.** Contorno de 4 px com brilho sobre a pessoa e penumbra escura atrás da letra são
    reprovados. Regra: R37. QA: zoom a 100% nos textos atrás da cabeça.

## Câmera, motion e imagem
21. **Jump cut close→close com 15% de zoom.** Regra: R44. QA: `jump_cuts.py`, `revisao.py`.
22. **Cara de HTML.** Cards, chips, fonte de sistema, mundo azul chapado, pessoa recortada o vídeo inteiro. Regra: R50. QA:
    pausar em 5 pontos e perguntar "parece página web?".
23. **Recorte de cabelo feio** e halo de recorte o vídeo todo. Regra: R52. QA: borda do recorte em tamanho real em cada
    momento com algo atrás.
24. **Motion cobrindo takes reais** (detector de IA, carimbos, cards, enquete). Regra: R53.
25. **Plano parado, glow estourado, quadro duplicado e destaque vazio.** Palavra pequena sob o queixo, trechos sem
    letreiro, quadro duplicado no corte, destaque em conector ("for"). Regra: R29, R47, R54. QA: cada corte quadro a quadro;
    glow conferido no quadro da palavra grande.
26. **Cabeça cortada pelo crop.** Regra: R46. QA: folha com a cabeça inteira (testa e cabelo) em todas as cenas;
    `medir_rostos.py`.
27. **Blur card com o rosto desfocado.** Regra: R61. QA: o rosto tem de ler no quadro mais desfocado de cada card.
28. **Congelado do fim com quadro anterior, 3D atravessando corte, PNG velho de 3D.** Regra: R57, R58. QA: olhar o último
    segundo e cada corte com 3D por perto.
29. **"Coroa", glow atrás da cabeça e obturador atravessando corte.** Objeto 3D apoiado no cabelo; pessoa em dobro no
    corte. Regra: R54, R58. QA: zoom nos heróis perto da cabeça e quadro a quadro nas transições.
30. **Pans tímidos e desfoque.** Regra: R47, C22.
31. **Rosto saindo do quadro e câmera suavizada atravessando corte.** Regra: R43, R46.
32. **B-roll de fundo preto com objeto pequeno.** Fica vazio no 9:16. Regra: R38 (escolher plano cheio).
33. **Edição "ruim de propósito".** Arial com contorno e emoji são reprovados; LOG só no começo e numa volta, nunca o
    tempo todo. Regra: R50.
34. **Freeze e destruição falsa em CG.** Regra: R57, R131.

## Áudio
35. **Sinos e subs sintetizados por código.** Soam como efeito padrão de máquina. Regra: R68. QA: procurar osciladores nos
    scripts de áudio; mix que só aceita nomes de arquivos reais.
36. **SFX inventados quando a referência é nomeada.** Shimmer "parece um címbalo"; pop "cara de jogo". Regra: R69, C13.
    QA: lista de arquivos e níveis igual à da receita citada.
37. **Música alta.** É a nota mais repetida ("voz muito baixa, trilha muito alta"). Regra: R64. QA: `trilha_vs_voz.py`,
    nível dos primeiros 3 a 10 s contra o vídeo aprovado.
38. **Trilha acabando antes, pausa dramática antes do CTA, gancho sem música.** Regra: R66. QA: `mix.py` (`AVISO TRILHA`),
    envelope da trilha em janelas de 1 s, `conferir_fim`.
39. **Trilha sumindo** (a −32 LUFS na tela dividida). Regra: R64. QA: trilha ~10 dB abaixo da voz na tela dividida, medida.
40. **True peak acima de −1.** Regra: R63, R77. QA: medir o TP no arquivo final, depois do AAC.
41. **Prévia em AAC 128k estourando o pico** (de −1,9 para +0,3 dBTP). Regra: R77.
42. **Cauda tonal longa e TTS que soletra "IA".** Regra: R73, R74. QA: `qc.py tails`; ouvir siglas; escrever "iá".
43. **Pitch shift para rejuvenescer voz.** Nunca. Regra: R73.
44. **SFX fora do golpe** em filme gerado. Regra: R76. QA: spotting refeito pela ação.

## Cor
45. **Re-render de cor sem prints.** Roll-off por canal descolore as altas e parece mais estourado. Regra: R80, R83. QA:
    prints A|B com acabamento antes de qualquer render de cor.
46. **Anamórfico 1.33x não detectado.** Sai espremido e chapado. Regra: R84. QA: squeeze check obrigatório por câmera.
47. **LUT sem remap de entrada em HEVC full range.** Sai mais chapado que o print. Regra: R84. QA: render do short 01
    comparado à receita (≤ ~2/255).
48. **Casar câmeras pelo quadro inteiro.** A janela faz a câmera parecer +0,5 stop quando a pele está +0,15. Regra: R81.
49. **Grão por empilhar ajuste sobre LUT.** Regra: R82.
50. **FX3 girada forçada a 16:9.** Esmaga e parece anamórfico. Regra: R84.

## Fluxo, entrega e infra
51. **Centenas de ffmpeg em paralelo na máquina.** 249 processos, 67 GB e carga 390 derrubam a máquina local. Regra: R117,
    R118. QA: contar processos antes de soltar paralelismo; no máximo 8 processos de ffmpeg ou workers ao mesmo tempo.
52. **Duas filas de render nos mesmos arquivos.** Corrompem o vídeo. Regra: R98 (uma fila de render por vez por projeto).
53. **motion morto por memória (código 137).** Placa 4K + B-roll 4K estouram a memória. Regra: R118 (reduzir o paralelismo ou
    a resolução por pedaço, nunca repetir igual).
54. **Render em 4K e nomes de arquivo em português na agência.** Regra: R92, R95.
55. **Entrega antes da aprovação e correção do vídeo de outro editor.** Regra: R105, R107.
56. **Reel antigo remendado no look velho.** Regra: R97.
57. **Reel subido como carrossel.** Capa como segunda mídia faz o portal mostrar "2/2". Regra: R100.
58. **Capa na revisão de outro vídeo e entrega escrita no meio do trabalho.** Regra: R100, R113.
59. **Disclaimer só no fim** quando a ficha pede o vídeo inteiro (EPN: 25% de opacidade). Regra: ficha do cliente.
60. **`alvos.json` velho depois de mudar os cortes.** A câmera segue a pessoa errada. Regra: R48.
61. **Pasta temporária de uma produção apagada.** O filme tem de ser reconstruído. Regra: R121.
62. **QA automático como motivo para mudar estrutura.** Um QA de "realismo" ou de "pausas" não autoriza cortar cenas que
    ninguém pediu. Regra: R102.
63. **Fio claro de 1 px.** Dois planos encostados para escurecer um lado deixam um fio. Regra: escurecer com um plano só.
    QA: `qa_visual.py` (bordas retas e fios).
64. **Fade-in sumindo no HyperFrames 0.9.19 a 0.9.22.** Um `set` antes do tween apaga a entrada. Regra: usar a 0.9.23 ou
    mais nova.
