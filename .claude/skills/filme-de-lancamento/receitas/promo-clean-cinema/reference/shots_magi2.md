# Planos do lançamento MAGI-2 (prompts que funcionaram)

Todos gerados na plataforma de geração da agência pelo MCP `gerar_video`: `motor: "magi2"`, `resolucao: "1080p"`, `proporcao: "16:9"`,
`modo: "text_to_video"`, `direcao_de_arte: false`, `segundos: 4-6`, `chave_de_idempotencia: "<projeto>-sNN-<nome>"`.
O 16:9 é recortado pelo centro para 1:1 (ou 9:16): **composição centralizada em todo prompt**.
Custo: 106 créditos/s (4 s = 424, 5 s = 530). Demora ~3-6 min cada; mande todos em paralelo e acompanhe com
`consultar_geracao` (não repita o pedido).

Estrutura de todo prompt: **assunto + ação simples + câmera lenta + lente anamórfica + película + grade + "centered composition"**.

## Ato 1: arquivo P&B (problema)
Sufixo P&B: `Kodak Double-X 35mm, heavy organic grain, gate weave, soft halation, crushed blacks, creamy highlights, gentle vignette, centered composition, anamorphic lens`.

| id | uso | prompt (resumo do que foi mandado) |
|---|---|---|
| s01 | "Equipes enormes" | 1950s film studio soundstage, black-and-white archival 35mm newsreel. Huge crew around a vintage studio camera on a towering crane, grips push the dolly, director in a fedora points, fresnel lights through smoke and haze. Slow crane rise revealing the scale. |
| s02 | (3 quadros) | Extreme close-up B&W: wooden clapperboard, hand snaps it shut, chalk dust in a hard beam. **O giz vira texto ilegível: use 3-5 quadros só.** |
| s03 | "Meses de filmagem" | B&W projection booth, metal film reel spinning on a carbon-arc projector, beam through thick smoke, film through sprockets, flicker. Slow push in. |
| s04 | "Fazer cinema… caro" | B&W lone filmmaker from behind in a vast empty old theater, velvet seats, silhouette small against a huge flickering screen, dust in the beam. Static locked-off wide, symmetrical. |
| s05 | "orçamento de estúdio" | B&W close-up from above: hand with fountain pen writing dollar figures on a production budget ledger, desk lamp hard light, coffee cup at frame edge. |

## Atos 2-4: cor moderna (virada e promessa)
Sufixo cor: `Shot on 35mm anamorphic lens, oval bokeh, horizontal (blue) lens flare, Kodak Vision3 500T (noite) / 250D (dia) grain, teal and amber grade, shallow depth of field, centered composition`.

| id | uso | prompt |
|---|---|---|
| s06 | "o preço continuou" / "um quarto do preço" (ao contrário) | Macro vintage mechanical flip counter, brass and black wheels rolling rapidly, dramatic side light, dark background. |
| s07 | "Aí veio a IA" | Close-up young filmmaker's face at night lit by a screen, moving images reflected in her eyes and glasses, she leans in amazed. Slow push in. |
| s08 | "A imagem ficou incrível" | Lone astronaut in white suit walking across rippled dunes at golden hour, long shadow, low sun with strong anamorphic flare, haze, slow lateral tracking. |
| s09 | "Até 30 segundos" | Aerial drone long take following a vintage red convertible on a winding coastal cliff road at sunset, waves below, smooth tracking from behind. |
| s10 | "1080p" | Extreme macro of a human eye, iris fibers in detail, neon skyline reflected on the cornea, pupil slowly contracts. |
| s11 | "diálogo" | Woman in a car at night, rain on the window, red/blue neon on her face, she turns and softly whispers a short line. |
| s13 | "trilha" | A cellist alone on a dark stage under a single hard spotlight, haze, bow moving slowly, eyes closed. Slow push in. |
| s15 | "do vertical ao 21:9" | Lone rider on a dark horse crossing an endless white salt flat at dawn, mirror-like water, pastel sky, very wide, slow lateral tracking. |
| s16 | "Imagine cada ideia" | Screenwriter at night opens a deep drawer stuffed with old screenplays, warm tungsten lamp, lifts one with quiet hope. |
| s17 | "finalmente na tela" (sem texto) | Packed theater audience from the front, faces lit by the screen, friends smiling in awe, one laughs and grabs her friend's arm, projector beam through haze. Slow push in. |
| s18 | fundo do fecho | Slow flight just above a sea of clouds at night under moonlight, Earth curvature with a thin red/blue atmospheric line, stars. Very slow drift. |
| s19 | "efeito" (substituiu a taça) | Hand strikes a match in the dark, it ignites with real smoke and sparks, close-up. **Ação física simples, crível.** |
| s21 | rajada | Steam train (substituiu a taça na rajada de 10 s). |
| s22 | "Primeiro e último quadro" | **Modo first+last frame do MAGI-2**: primeiro quadro = wide da bailarina de vermelho num salão (ff/wide.png, tirado do s14); último = close realista do rosto dela gerado no Nano Banana Pro. O MAGI-2 anima o giro + dolly até o close. |

## O que NÃO funcionou (reprovado)
- **s12 taça de cristal explodindo**: destruição rápida é o ponto fraco do MAGI-2 → parece CG ("ficou fake").
- **s14 bailarina parada → gira → parada, com freeze**: o congelamento no fim ficou estranho. Use first+last frame real e corte ainda em movimento.
- Texto dentro da imagem (claquete, telas, placas) sai como rabisco: só em 2-5 quadros, ou recorte para fora.
