# Armadilhas

| Sintoma | Causa | Conserto |
|---|---|---|
| "Texto repetido" | Frases em cima iguais à legenda | Em cima só gráfico; ver `receitas/tela-dividida-premium/references/biblioteca-cenas.md` |
| "Cara de IA" | Sora, Instrument Serif, degradê com brilho, vidro | Estilos fechados de `receitas/tela-dividida-premium/assets/estilos.json` |
| Linha atravessando o rosto | Brilho (box-shadow) da emenda vazando para baixo | Emenda sem brilho e atrás da cabeça recortada |
| Halo azul e mancha ao lado da cabeça no fundo claro | Borda do SAM em baixa resolução, cadeira colada | `receitas/tela-dividida-premium/scripts/refinar_recorte.py` (elipse justa no lado da cadeira) |
| Microfone sumiu do recorte | SAM separa o microfone | `roto.py --mic` |
| Trilha inaudível | Trilha a -32 LUFS + ducking forte | -25 LUFS antes do ducking suave (`receitas/tela-dividida-premium/scripts/mix.py`) |
| Vídeo termina 3 quadros antes | Áudio 0,1 s mais curto + `-shortest` | `apad` até a duração e `-t` explícito |
| Retrato em meio-tom vazio | Desenhou no canvas antes do quadro carregar | `DEPOIS.push(() => ...)` |
| Bola escondida atrás dos cartões | Elemento criado antes das cenas | O núcleo reanexa o fio no fim (`ready`) |
| Cursor aparecendo em outras cenas | Cursor fora da cena | Cursor dentro de `scene.r` |
| Ícone com quadrado em volta | JPG com fundo preto e `mix-blend-mode: screen` | PNG com alfa (`receitas/tela-dividida-premium/assets/icones`) |
| Barras e número invisíveis | Paleta com `sec` claro e formas em `claro` | Sorteio reprova; cenas usam `claro` sobre `sec` |
| Palavras grudadas ("muitagentefala") | Espaço com a fonte do pai (16 px) | Fonte da linha aplicada no container também |
| Título some depois do brilho | `background-position` com 2 valores e 1 camada | Uma posição por camada |
| Círculo do avatar só com o olho | Escala alta no `cropFace` | ~0,27 para um círculo de 110 px |
| Legenda em cima da barba | Pílula alta demais | Topo em ~1394 (acima de 1480) |
| Avatar travando | Esticar clipe ou converter 25 → 30 fps | Render na cadência da fonte, quadro exato (`avFrame`) |
| Render lento demais | 16 subquadros em tudo | 8 no geral e 16 só nas janelas `rapidos` |
| Contagem de quadros errada | tmix reiniciando no image2pipe | `-reinit_filter 0` (já no render.mjs) e conferir no `receitas/tela-dividida-premium/scripts/renderizar.py` |
| SAM estoura a memória em vídeo longo (16 GB) | `init_state` carrega cada quadro 1024x1024 em float32 (12,6 MB) | `receitas/tela-dividida-premium/scripts/roto.py` roda em blocos de 300 quadros, o bloco seguinte parte da máscara final do anterior; retoma blocos prontos |
| `receitas/tela-dividida-premium/scripts/novo_projeto.py` cai em "detectMultiScale !empty" | OpenCV 5 do pip sem os arquivos haarcascade | cópia do classificador em `receitas/tela-dividida-premium/assets/` e o script usa ela quando falta |
| O fio não mergulhava atrás da cabeça antes do corte | `TROCAS` calculado no núcleo antes de o `cenas.js` criar as cenas (lista vazia) | `TROCAS` calculado no primeiro quadro |
| Render lento | `page.screenshot` com PNG comprimido | captura pelo CDP com `optimizeForSpeed` (mesmos pixels, ~2,5x mais rápido) |
| Avatar 1080p com cabeça grande no quadro: queixo cai na legenda ou cabeça enorme em cima | escala calibrada em 720p e pé do vídeo preso ao fim do quadro | `escala` ~0,95/0,99 e `"folga": true` no projeto: o pé do vídeo sobe e termina em degradê para preto; conferir olhos ~70 px abaixo da emenda e barba acima de 1394 |
| Refinar recorte em 1080p leva quase 1 h | quadro inteiro em float | `refinar_recorte.py --linhas 760` processa só a faixa da cabeça (o resto fica transparente), retoma o que já existe; ~13 min para 1544 quadros |
| Contador do HUD passava de 00:00:59 | só segundos | minutos no tempo; `"rotuloTempo": ""` no projeto tira o "REC" |
