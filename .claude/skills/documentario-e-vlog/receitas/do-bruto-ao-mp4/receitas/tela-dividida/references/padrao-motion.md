# Gramática de motion

Regras com número. O núcleo (`nucleo.js`), os blocos (`blocos.js`) e o montador do plano curto (`montador.js`) já fazem quase tudo isto; leia para escolher bem os tipos, as batidas e as telas cheias do `cenas.json` e para julgar a folha de quadros.

## Ritmo

- **A fala manda no conteúdo; a batida manda no acento.** Cada cena nasce de um trecho de fala (3 a 6 s). Com trilha, as trocas de cor e as entradas fortes caem na batida (100 a 128 BPM é o comum; medir a fase em `audio.md`).
- **Painel troca a cada ~1,8 s** (33 a 34 eventos por minuto): troca de cor, novo bloco, zoom, número batendo. Capítulo novo a cada 3 a 6 s, com o nome no rodapé do painel ("02 · ATENÇÃO").
- **Gancho:** primeira mudança visual antes de 0,5 s. O número ou a palavra do gancho entra batendo até ~1,7 s.
- **Tomadas de tela cheia:** 2 ou 3 por vídeo, de 1,5 a 2 s, nos pontos de maior peso (por volta de 6 %, 25 a 30 % e 60 % do vídeo). A pessoa some, o gráfico vai para o meio, a legenda continua.

## O fio condutor

- Uma forma só por vídeo (bola, quadrado ou anel, sorteada) nasce de trás da cabeça, sobe, vira o elemento de cada cena (agulha, pingo, botão, nó da esteira, centro da grade) e mergulha de volta antes do corte.
- **Nada aparece do nada:** cada peça sai do fio, é empurrada por ele ou vira com o pouso dele.
- Física: estica na direção da velocidade, amassa no pouso, quica de leve.

## Física e borrão

- **Mola:** passa do ponto e volta (curva `outBack`, elástico só no impacto). Sem quique de desenho animado.
- **Borrão de movimento de verdade:** cada quadro é a média de subquadros (4 no modo rápido; 8 no premium e 16 nas janelas rápidas). Número rolando até o valor fica borrado de propósito.
- **Chicote entre cenas:** 2 a 4 quadros de borrão direcional; o corte em si é seco.
- **Câmera ataca e assenta** a cada cena: sobe 90 px e sai de 1,1x para 1x com desaceleração exponencial, depois deriva 2 % até a próxima. Nunca flutua o tempo todo.

## Cor e forma

- **Cor chapada que troca na batida.** Cena vizinha alterna claro e escuro; o campo claro no meio do vídeo descansa o olho.
- Cor sempre por papel do estilo sorteado (`escuro`, `claro`, `acento`, `sec`, `extra`, `tinta`). O sorteio reprova paleta sem contraste.
- **Profundidade:** fundo chapado com grade de pontos, conteúdo, pessoa por cima (no premium, a cabeça passa por cima da emenda). Camadas em 3D quando o assunto pede.
- **Interface refeita em componentes** (cartão, botão, campo, gráfico, cursor que clica de verdade). Nunca print cru.

## Letra

- Em cima, texto só como número, rótulo mono de 1 a 3 palavras ou uma palavra de impacto rara. A legenda já carrega a fala.
- **Entrada:** sobe pela curva de 7 quadros `[0, .11, .54, .81, .92, .97, .99, 1]` (a 30 fps), com borrão desenhado que some junto com o movimento. Sem escala e sem quique. Sai só com borrão e opacidade em 0,1 s.
- Chega 1 a 2 quadros antes da sílaba, para estar nítida quando é dita.
- Fontes só as do estilo: Archivo (display, com largura variável), Geist (interface), Geist Mono (rótulos e moldura).

## Legenda

- 1 a 3 palavras por vez, ~52 px num quadro 1080x1920, sem caixa, branca, a palavra falada na cor de destaque do perfil (padrão azul `#6383EA`).
- Cada palavra entra com borrão de 2 quadros; o bloco sai com borrão de 2 quadros e o próximo entra no mesmo lugar.
- Sempre abaixo do queixo, com a caixa entre y 1340 e 1480 (faixa dos reels aprovados, centro em ~1434), também nas tomadas de tela cheia. Nunca sobre rosto, testa ou cabelo; a altura sai do rosto medido em cada plano.

## Moldura de gravação

Arroba do perfil no canto de cima, tempo `00:MM:SS:QQ · REC` correndo no fps real do vídeo, cantoneiras nos quatro cantos do painel, nome do capítulo no rodapé. Cara de bastidor ao vivo, não de modelo pronto.

## Som

Um efeito por coisa que acontece na tela, baixo, com o transiente no quadro exato. Trilha contínua ~10 dB abaixo da voz; final em -14 LUFS (`audio.md`).

## O que não fazer

Frase em cima repetindo a legenda; cartão de vidro com degradê e brilho; orbe brilhante como fio; fontes "de IA" (Sora, Manrope, serifa itálica fina); texto todo do mesmo tamanho; transição borrada no próprio corte; legenda com caixa colorida por palavra.
