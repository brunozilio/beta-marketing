# Estudo: "soletra" (lettering sobre a pessoa falando)

## Ficha
- 1080x1920, **30 fps**, 65,9 s, HEVC. Áudio AAC 44,1 kHz.
- Tipo: vídeo de loja (tecido jeans) com apresentador sentado à mesa, inserts de celular com calculadora e **cartões azuis** com numeral gigante ("1", "2").
- 12 cortes (10,9 por minuto), plano médio de 5,5 s. Mas o vídeo parece bem mais rápido do que isso, porque **a câmera digital nunca para** (zoom e pan feitos na edição) e o texto troca a cada palavra.
- A tela inteira tem cantos arredondados com margem branca e uma logo pequena no canto superior direito (branca, ~60% de opacidade, ~75 px). Os cantos provavelmente vieram da forma como o arquivo foi exportado; não precisa copiar.

---

## 1. Movimento de câmera (medido)
Deslocamento e escala da imagem medidos quadro a quadro (rastreamento de pontos). Todos os movimentos são **digitais**, feitos na edição sobre um plano fixo, provavelmente gravado em 4K e recortado.

### 1.1 O pan lateral (1,60 a 2,67 s)
- A imagem anda **504 px para a esquerda** (47% da largura) em 32 quadros (1,07 s): a câmera vai da esquerda para a direita, saindo do bloco "O tecido mais barato" e chegando no bloco "pode sair", que já estava esperando do outro lado.
- Curva de velocidade (px por quadro): 2, 3, 4, 5, 6, 8, 10, 12, 14, 17, 23, 30, 41, 53, **58 (pico em 2,10)**, 48, 37, 28, 22, 17, 14, 11, 9, 7, 6, 5, 4, 3, 3, 1, 1, 0.
- Ou seja: **aceleração em 15 q, desaceleração em 17 q**, com rabo longo. É um easy ease forte nos dois lados (influência ~80%), um pouco mais longo na saída.
- Motion blur horizontal visível nos quadros rápidos (2,03 a 2,17).
- Junto com o pan, um zoom-out leve de 2%.
- **Sem overshoot**: a velocidade nunca troca de sinal no fim. A câmera para, não volta.

### 1.2 O recuo com recentralização (4,27 a 5,40 s)
- A escala da imagem vai de **~172% para 100%** (fator 0,58) em 34 q, e ao mesmo tempo a imagem desce para a direita (+186 px em x, -313 px em y): a câmera abre e recentraliza a pessoa.
- Pico de velocidade em 4,57 (10 q depois do início) e depois **desaceleração longa de ~25 q**. Entrada rápida, saída bem lenta (curva tipo exponencial).
- O bloco de texto encolhe e se move junto com a imagem: ele está preso no plano.

### 1.3 Todo plano novo entra apertado e abre
| Corte | Recuo medido | Duração | Curva |
|---|---|---|---|
| 0,00 (abertura) | ~25% | 0,07 a 0,80 | já começa andando, ease-out |
| 6,63 (shorts na mão) | ~37% | 6,67 a 7,63 | ease-out |
| 10,20 (cartão "1") | ~41% | 10,27 a 10,87 | ease-out, revela o numeral |
| 16,53 (calculadora) | ~31% | 16,60 a 17,30 | ease-out |
| 22,80 (cartão "2") | contínuo | 22,87 a 23,60+ | ease-out longo |
| 47,07 (calculadora) | ~33% | 47,23 a 47,93 | ease-out |
| 53,87 (volta à pessoa) | forte | 53,90 a 55,03 | começa na velocidade máxima no quadro do corte e desacelera por 35 q |

Regra: **o corte cai no meio de um zoom-out que já está em movimento** e desacelera até parar. Nunca um plano parado.

### 1.4 Push-in de ênfase
- 60,57 a 61,03: aproximação lenta de ~30% em 15 q, antes do fecho.

---

## 2. Transições
| Tempo | Tipo | Detalhe |
|---|---|---|
| 1,60-2,67 | pan lateral | ver 1.1; o texto da esquerda sai com o cenário |
| 6,53-6,60 | **whip vertical** | 1 q de zoom blur no plano antigo, 2 q de borrão vertical forte, plano novo entra em 6,63 já abrindo |
| 10,13-10,20 | whip + clarão | borrão + clarão ciano/branco por 2 q, entra o cartão "1" |
| 12,63-12,67 | **flash P&B** | 1 q do cartão dessaturado e clareado, 1 q do plano novo em **preto e branco com contraste alto**, depois cor normal |
| 15,60 | jump cut seco | mesmo enquadramento, outro tamanho |
| 16,53 | corte seco para insert | a legenda pequena continua por cima do corte |
| 22,77-22,80 | whip + clarão branco | clarão branco à esquerda e borrão vertical por 2 q |
| 53,87 | **flash P&B** | igual ao de 12,67, num quadro só |

---

## 3. Lettering: as três camadas

| Camada | Fonte (estilo) | Uso | Animação |
|---|---|---|---|
| **Palavra forte** | grotesca bold/medium, tracking apertado (Helvetica Neue Bold, Neue Haas Grotesk Display ou SF Pro Display Semibold) | "mais", "barato", "conta:", "short.", "marca" | sobe + desfoque (ver 4.1) |
| **Palavra de ligação** | a mesma grotesca em **light oblíqua** (Helvetica Neue Light Italic) | "O tecido", "mais caro", "Olha só essa", "o metro," | desfoque + fade no lugar |
| **Destaque emocional** | **serifa itálica de alto contraste** (estilo Didone: Playfair Display Italic, Editorial New Italic) em ciano | "produção.", "barato" (41,6) | sobe + desfoque, com glow ciano |
| Legenda corrida | grotesca bold pequena (~40 px de altura de caixa alta), branca | 1 a 3 palavras no centro do peito | troca seca de 1 q |
| Preço | grotesca bold em **neon** amarelo ou verde | "R$18,20", "R$11,83", "R$850" | digitado caractere por caractere (ver 4.3) |
| Numeral do cartão | a mesma serifa itálica Didone, gigante (~1.300 px de altura) | "1", "2" | revelado pelo zoom-out da câmera |

### Cores medidas
- Branco do texto `#f9fbfd`, com glow que clareia o fundo à volta até ~`#3a485b`.
- Ciano do destaque `#2ed8e4` (núcleo até `#40e8f5`).
- Amarelo neon `#f4fb24` (núcleo até `#faff4e`), halo `#727932` a `#bcc552`.
- Verde neon `#58ff2b` (núcleo até `#8fff65`).
- Cartão azul-marinho `#192a46`; numeral `#4369a8`.

### Glow (o "efeito de letra")
Todo texto tem **duas camadas de brilho**: um halo curto e forte colado na letra (~4 a 8 px) e um halo largo e fraco (~60 a 100 px) que clareia o fundo atrás do bloco. É esse halo largo que faz parecer que há uma "placa" cinza translúcida atrás de "O tecido mais barato". Não há caixa: é só o glow.

### Composição
- Abertura: blocos de 3 a 4 linhas alinhados à esquerda, ocupando um lado da tela, enquanto a pessoa fica do outro lado. O lado muda a cada bloco (esquerda, depois direita).
- Linhas de enquadramento (só na abertura): duas linhas horizontais finas (~2 px), acima e abaixo do bloco, e uma vertical à esquerda. Cada linha nasce na borda da tela com um **brilho pontudo** (tipo reflexo de lente afinando). As linhas passam **atrás da pessoa**.
- Depois da abertura: legenda centralizada na altura do peito (y ≈ 1.180 de 1.920), e as palavras fortes aparecem grandes no mesmo eixo.
- **O texto fica atrás da mão** quando ela passa na frente (0,53 a 1,00 s): há rotoscopia da mão e da pessoa.
- O texto está **preso no plano**: encolhe e se move junto com o zoom e o pan.

---

## 4. Animação das letras (quadro a quadro)

### 4.1 Palavra forte: sobe com desfoque
Medido pelos pixels (centro vertical da palavra, em px da tela):

| Quadro | "conta:" | "short." | "marca" | "mais" (41,2) |
|---|---|---|---|---|
| 1 | 1054 | 1041 | 962 | 956 |
| 2 | 1047 | 1037 | 958 | 952 |
| 3 | 1020 | 1010 | 931 | 922 |
| 4 | 1003 | 994 | 915 | 896 |
| 5 | 996 | 987 | 908 | 888 |
| 6 | 993 | 984 | 903 | |
| 7 | 992 | 983 | | |
| final | 991 | 982 | | |

- **Começa ~60 px abaixo** do lugar final (≈3% da altura da tela), **totalmente desfocada** (desfoque de ~15 a 20 px) e um pouco apagada.
- **Quadro 1 a 2 quase parado**, depois anda rápido: percorre ~80% do caminho em 3 quadros e assenta em mais 2 a 3. Total de ~6 q (200 ms).
- O desfoque some junto com o movimento: nítida no quadro 4 ou 5.
- O brilho sobe junto (de ~229 para ~246 de luminância): é fade de opacidade ou de glow.
- **Tamanho constante**: altura e largura não mudam. Não há escala.
- **Não há bounce real**: a palavra não passa do ponto e volta. A sensação de pulo vem do quadro parado no início seguido do arranque forte, do desfoque sumindo de uma vez e do brilho subindo. Se quiser um bounce de verdade na sua identidade, é um acréscimo (overshoot de 5 a 8 px por 2 q), não algo que esteja aqui.

### 4.2 Palavra de ligação e destaque
- "mais caro", "Olha só essa", "na": surgem **no lugar**, de desfocadas para nítidas em 3 a 4 q, com fade. Deslocamento pequeno ou nenhum.
- "sua" (4,10): surge menor e abaixo à direita e cresce até o lugar em 4 q (a única com escala visível).
- "produção." (4,27): sobe com desfoque como a palavra forte, em ciano, nítida em 4 q.
- "O tecido" (0,17): entra **deslizando da esquerda** ~20 px, com desfoque horizontal, nítida em 4 q. Logo depois a linha horizontal se desenha da esquerda para a direita em 3 q (0,27 a 0,33) e a vertical em 2 q (0,47 a 0,50).

### 4.3 Preço digitado (neon)
- **Um caractere a cada 3 quadros (100 ms)**: R em 11,23, $ em 11,33, 1 em 11,43, 8 em 11,53, vírgula em 11,63, 2 em 11,73, 0 em 11,83.
- Cada caractere nasce com **~25% do tamanho, preso na linha de base**, e cresce para cima: 25% → 55% → 70% → 80% nos primeiros 4 q (medido pela altura do "R": 25, 57, 71, 82 px).
- Por isso no começo os caracteres parecem espaçados ("R $ 1"): os recém-nascidos ainda estão pequenos.
- Enquanto digita, **o preço inteiro cresce devagar**, uns 40% em 1 s (a altura do "R" continua subindo até 116 px).
- A legenda de apoio ("o metro,", "por peça.", "de diferença.") entra embaixo quando o número fecha, em light oblíqua, com desfoque de 3 a 4 q.
- Amarelo nos cartões azuis; verde sobre a calculadora.

### 4.4 Saídas e trocas
- Legenda pequena: **troca seca** de 1 q ("O primeiro" vira "custa" em 10,80; "Já" vira "o segundo" em 23,17).
- Bloco grande: some em **desfoque de 2 a 3 q** (5,30 a 5,37; "Um custo de" em 19,43 a 19,47).
- Nos whips, o texto vai junto com o borrão do plano.

### 4.5 Sincronia com a fala
| Palavra | Aparece | Falada | Diferença |
|---|---|---|---|
| na | 3,93 | 3,94 | 0 |
| sua | 4,10 | 4,16 | -2 q |
| produção. | 4,27 | 4,42 | -5 q |
| conta: | 6,00 | 6,16 | -5 q |
| short. | 9,47 | 9,50 | -1 q |
| O primeiro | 10,20 | 10,40 | -6 q |
| custa | 10,80 | 10,80 | 0 |
| barato (41) | 41,63 | 41,68 | -1 q |

Regra: a legenda pequena entra **na palavra**; a palavra forte **começa a animar 1 a 5 q antes**, para estar nítida exatamente quando é dita.

---

## 5. Receita para replicar (After Effects)
1. **Comp** 1080x1920, 30 fps. Grave ou use o material em 4K para ter margem de zoom digital.
2. **Câmera digital**: em cada plano, comece em 125% a 170% e abra até 100% em 20 a 35 q, com o corte caindo já no movimento (keyframe de saída com influência de 85 a 90%, entrada quase linear).
3. **Pan lateral entre blocos de texto**: deslocamento de ~45% da largura em 30 a 32 q, easy ease de ~80% nos dois lados, motion blur ligado (180°). Os dois blocos vivem no plano, um de cada lado; a câmera vai de um para o outro.
4. **Rotoscopia** da pessoa (Roto Brush) para o texto e as linhas ficarem atrás dela e da mão.
5. **Tipografia**: grotesca bold (forte), a mesma em light oblíqua (ligação), serifa itálica Didone em ciano `#2ed8e4` (destaque emocional).
6. **Glow em duas camadas** em todo texto: Glow com raio de ~6 px e intensidade alta, mais um segundo Glow com raio de 80 px e intensidade baixa.
7. **Animator da palavra forte**: posição Y de +60 px para 0, Gaussian Blur de 20 para 0, opacidade de 80% para 100%. 6 q no total, com o 1º quadro quase parado e o resto em ease-out forte. Sem escala e sem overshoot.
8. **Palavra de ligação**: só blur de 15 para 0 e opacidade de 0 para 100% em 3 a 4 q, no lugar.
9. **Preço neon**: text animator por caractere, escala de 25% para 100% com âncora na linha de base, um caractere a cada 3 q; o grupo inteiro com escala lenta de 100% para 140% enquanto digita. Glow forte na cor (amarelo `#f4fb24` ou verde `#58ff2b`).
10. **Cartão**: fundo `#192a46`, numeral em serifa itálica `#4369a8` com ~1.300 px de altura, revelado por zoom-out da câmera em 18 q.
11. **Transições**: whip vertical de 3 q (zoom blur + directional blur), clarão branco ou ciano de 2 q, flash P&B de 1 q na volta para a pessoa, jump cut seco.
12. **Sincronia**: legenda pequena na palavra; palavra forte começando 1 a 5 q antes.
