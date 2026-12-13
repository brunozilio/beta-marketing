# Padrão de motion (referências e medidas)

O padrão de motion design vem de 5 vídeos de referência escolhidos pelo dono do perfil. As folhas de quadros ficam em
`.claude/skills/tela-dividida/receitas/tela-dividida-premium/assets/referencias/` (sheet1..5 = um quadro por segundo;
strip_* = 10 quadros por segundo nas transições; ver `receitas/tela-dividida-premium/ARQUIVOS-FALTANDO.md`). Os vídeos são dos autores: use como
estudo, nunca republique.

| Folha | Referência | O que levar |
|---|---|---|
| sheet1, strip_1 | <site de referência>/ho-ba-f3f0e9 | Creme + terracota; texto digitado; a frase se desfaz em pedaços com linhas radiais puxando para um ponto e o logo se monta dos fragmentos (~1,4 s); interface refeita em componentes em 3D leve. Pedido do dono: "quebre os prints em componentes e ícones para animar cada um". |
| sheet2, strip_2 | <site de referência>/zheke-38deff (Kinetic type) | Um conceito por batida (~0,45 s). Cor chapada nova a cada corte (laranja, cobalto, creme, preto). Grotesca ultrapesada. Bola laranja que amassa e estica. Borrão direcional forte nas entradas. |
| sheet3, strip_3 | <site de referência>/ndhabarde11-f155b4 (vertical) | Microtexto de vinheta nos cantos (tempo, seção). Grade de pontos que nasce do centro e muda de forma em onda (círculo → quadrado → cruz → X) com atraso pela distância: f(d,t) = ease(t − 0,3·d). Partículas formando formas. Cartão de interface com +312%. |
| sheet4 | <site de referência>/elliot-garreffa-f334bc (Muse) | Interface clara refeita em componentes, cursor, linha que acende no hover, cartões que se espalham e alinham, sombras suaves. |
| sheet5, strip_5 | <site de referência>/quickdesignio-dd93d0 | Preto + verde-limão. Grade de cartões em 3D virando um a um com contador junto (01 → 12). Grade de pixels dissolvendo. Gráfico com linha brilhante. Serifa itálica + grotesca na mesma linha. |

## Gramática que vale para todo vídeo

- **Batida manda.** A trilha costuma ter 100 a 128 BPM. Meça a fase (ver `receitas/tela-dividida-premium/references/audio.md`) e ponha as trocas
  de cor e as entradas fortes em batidas. A fala manda no conteúdo; a batida manda no acento.
- **Um fio condutor** (bola, quadrado ou anel, sorteado) nasce de trás da cabeça, sobe, vira o elemento
  de cada cena (agulha, pingo, botão, ponto central da grade, nó da esteira) e mergulha de volta antes do
  corte. Ele tem física: estica na direção da velocidade, amassa no pouso, quica.
- **Nada aparece do nada:** cada peça sai do fio, é empurrada por ele ou vira com o pouso dele.
- **Física de mola:** passa do ponto e volta (outBack, elástico no impacto). Sem quique de desenho animado.
- **Borrão de movimento:** 8 subquadros em todo quadro, 16 nas janelas rápidas (`rapidos` no projeto).
- **Câmera ataca e assenta** a cada cena (translateY 90 px + escala 1,1 → 1 com decaimento exponencial)
  e deriva 2 % até a próxima.
- **Profundidade:** fundo chapado, conteúdo, cabeça recortada por cima. Camadas 3D quando o assunto pede.
- **Microtexto de vinheta:** perfil no canto, tempo correndo com REC, nome da seção embaixo, cantoneiras.
- **Letra (quando houver):** sobe pela curva de 7 quadros [0, .11, .54, .81, .92, .97, .99, 1] (a 30 fps),
  com blur desenhado que some com o movimento; sai só com blur e opacidade em 0,1 s. Entra 1 a 2 quadros
  antes da sílaba.

## Proibido
- Frases em cima repetindo a legenda; cartões de vidro com degradê e brilho; orbe de vidro como fio
  (ficou "IA"); Sora, Manrope, Instrument Serif; texto todo do mesmo tamanho; transição borrada no corte.
