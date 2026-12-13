# Demo v6, parte C: notas de referência

Comp principal **PART_C** em `part.ecproj`: 1920x1080, 60 fps, 10.30 s (618 quadros), sem áudio.
Tempo local = timeline − 18.20.
Custo observado: 4 quadros cheios renderizados em paralelo levaram ~20 s no total (motion blur 32 amostras + DOF + vidro fosco), na mesma faixa das outras partes.

## Arquivos
- `gerar.jsx`: as 2 cenas e a montagem do PART_C (corte seco em 4.40, fade preto 9.90–10.30).
- `part_lib.jsx`: cópia do lib da part-b (rig de câmera com tremor, digitação, cursor, sequências Blender com time remap, `pillTyped`), com um acréscimo: `pillRig(..., wx)` aceita deslocamento do âncora no mundo, para a pílula morar na estação 1 do canvas.
- Usa sem alterar `receitas/kinetic-preto-e-dourado/engine/lib.jsx` + `receitas/kinetic-preto-e-dourado/engine/lib_v3b.jsx` + `receitas/kinetic-preto-e-dourado/reference/demo-v6-source/layout.jsx`.
- `run.sh` gera `part.ecproj` (+ `gerar.log` com o QC de margem/sobreposição). `qc.sh` renderiza os quadros de QC (`--max-side 960`) em `qc/` e monta `contact.jpg`.

## Cenas (precomps com a duração da parte, cortadas por in/out no PART_C)
| t local | comp | tema | o que acontece |
|---|---|---|---|
| 0.00–4.40 | C1_PERCEBE | claro | Canvas contínuo com duas estações. **Estação 1** (sem style frame, mesmo kit e luz do SF_07): entra saindo do whip da part-b. O cursor dourado digita "E ninguém". "percebe" sobe com mola e tremor de câmera, e o toro de vidro 3D (sequência Blender `glass`, girando) chega do fundo com mola, com rack focus para ele e de volta. A pílula de vidro clara nasce e o cursor digita "que é IA,". Punch-in no "IA,", depois a câmera recua para o quadro aberto. O backspace apaga "IA," (as letras sobem e desfocam como fantasmas) e o toro recua e some: ninguém percebe. **Travelling + órbita** de 2400 px (2.14–2.62, com motion blur e vidros de primeiro plano cruzando) até a **estação 2 = SF_07**: o cursor digita "porque tem", "direção" sobe com mola e tremor, "e" e "qualidade" entram palavra a palavra com dolly-out, depois "de" e "verdade.". O sublinhado dourado se desenha, a câmera assenta no enquadramento exato do SF_07 e sai num whip para a direita. |
| 4.40–10.30 | C2_CTA | escuro | SF_08B. Câmera colada: o cursor digita "Quer aprender a criar um motion assim?" palavra a palavra, com a câmera acompanhando. No "assim?" a câmera recua e orbita, e o iPhone 3D (sequência Blender `iphone`, girando 8→45) chega com mola pesada pela esquerda. "Comenta" sobe com mola. Push-in na pílula de vidro visionOS: o cursor digita "MOTION" e, no fim da palavra (7.36), o botão dourado afunda 6%, solta uma onda dourada e um flash, com tremor. "aqui" e "embaixo" entram, e o chevron dourado chega e quica. Grande recuo + órbita até o enquadramento do SF_08B (8.20). Depois segura com dolly-in lento, deriva viva e light sweep no iPhone. Fade para preto 9.90–10.30. |

DOF e motion blur (shutter 270°, chave ligada nas camadas das precomps e no PART_C) em todas as cenas. Os vidros de primeiro plano levam desfoque extra (bokeh) e somem nos close-ups. O QC automático (margem ≥120 px, zero sobreposição de textos, objeto 3D sem encostar em texto) dá ok nas duas estações do C1 e no C2.

## Eventos SFX (t_local | tipo | descrição)
Principais (~1/s, os que importam):
```
0.00 | whoosh_soft | chegada saindo do whip da part-b (câmera desacelera 0.00–0.30)
0.24 | key         | "E ninguém" digitado (E 0.24 · ninguém 0.40–0.65)
0.56 | boom        | "percebe" sobe com mola + tremor de câmera
0.68 | glass       | toro de vidro 3D chega do fundo com mola
0.70 | whoosh_soft | câmera recua + rack focus para o toro (0.70–1.12)
1.08 | pop         | pílula de vidro nasce com mola
1.14 | key         | "que é IA," digitado (que 1.14 · é 1.36 · IA, 1.54)
1.54 | hit         | punch-in no "IA," + tremor (câmera 1.20–1.54)
1.62 | whoosh_soft | câmera recua para o quadro aberto (1.62–1.92)
1.94 | backspace   | apaga "IA,": 1.94, 2.00, 2.06
1.96 | swish       | toro recua para o fundo e some (1.94–2.54)
2.14 | whoosh      | travelling + órbita até a estação 2 (2.14–2.62, pico ~2.38)
2.20 | key         | "porque tem" digitado (porque 2.20 · tem 2.34)
2.56 | hit         | "direção" sobe com mola + tremor
3.04 | swish       | "e" entra
3.24 | pop         | "qualidade" sobe com mola (dolly-out 2.80–3.30)
3.66 | swish       | "de" entra
3.88 | swish       | "verdade." entra
3.98 | shimmer     | sublinhado dourado se desenha (3.98–4.34) + câmera assenta no SF_07
4.22 | whoosh      | whip para a direita (pico em 4.40)
4.40 | sub         | CORTE SECO claro→escuro
4.44 | key         | pergunta digitada (Quer 4.44 · aprender 4.56 · a 4.96 · criar 5.16 · um 5.32 · motion 5.56 · assim? 5.82)
5.80 | whoosh_soft | câmera recua e orbita (5.80–6.30)
5.86 | glass       | iPhone 3D chega com mola pesada, girando
6.44 | hit         | "Comenta" sobe com mola + tremor leve
6.50 | whoosh_soft | push-in na pílula (6.50–6.90)
6.66 | glass       | pílula de vidro nasce com mola
6.76 | key         | "MOTION" digitado (6.76 · 6.815 · 6.87 · 6.925 · 6.98 · 7.035) + tremor
7.36 | tap         | botão dourado afunda 6% (toque)
7.36 | haptic      | onda dourada + flash + tremor
7.40 | whoosh      | grande recuo + órbita até o enquadramento do SF_08B (7.36–8.20)
7.42 | pop         | "aqui" entra
7.78 | pop         | "embaixo" entra
7.92 | tick        | chevron chega e começa a quicar (quiques a cada ~0.92 s a partir de 8.52)
8.20 | chime       | CTA assenta (cartão final)
8.50 | shimmer     | light sweep atravessa o iPhone (8.50–9.40)
9.90 | sub         | fade final para preto (9.90–10.30)
```
Teclas individuais, se quiser um clique por letra (0.03–0.04 s por letra a partir do início da palavra; "MOTION" 0.055 s):
- 0.24 E · 0.40 ninguém · 1.14 que · 1.36 é · 1.54 IA, · 2.20 porque · 2.34 tem
- 4.44 Quer · 4.56 aprender · 4.96 a · 5.16 criar · 5.32 um · 5.56 motion · 5.82 assim? · 6.76 MOTION

## Armadilhas
- Fantasmas do backspace com 30% de opacidade, subindo e desfocando rápido (escuros e parados não leem). Backspace
  espaçado (~0,06 s por letra) e o movimento seguinte só depois dele.
- Objeto que recua com paralaxe pode aparecer cortado na borda: faça-o sumir por completo enquanto recua.
- Vidros de primeiro plano com cara de bokeh: z −650, escondidos nos close-ups e com desfoque extra de 30 px
  (`bokeh()`).
- Pergunta do CTA digitada com a câmera perto (720), para não ficar pequena.
- Confira os enquadramentos de repouso contra os style frames e, no fim, quadros em resolução cheia nos momentos
  críticos.

## Observações
- C1 é um canvas claro único com duas estações (um travelling no lugar do corte). Fica B3 escuro → C1 claro → corte seco → C2 escuro, e a alternância claro/escuro se mantém nas emendas.
- "IA," é digitado e depois apagado pelo backspace. A ideia é o "ninguém percebe": a IA apaga o próprio rastro. A palavra fica na tela de 1.54 a 1.94 (inteira) e é falada de 1.54 a 2.10. Se preferir que "IA," fique, basta tirar o bloco `BS` em `gerar.jsx`.
- Todas as palavras da fala aparecem na tela, cada uma no seu tempo. A pergunta do CTA é texto pequeno de apoio digitado. "motion" aparece na pergunta e, em caixa alta, na pílula.
- O iPhone entra no "assim?" (5.86) e mostra a tela do GrokBOT, a mesma do SF_08B. Só aparece inteiro no recuo de 7.40–8.20.
- Os textos das pílulas são camadas 2D (vidro fosco = camada de ajuste com máscara) que seguem a câmera por um null preso a um âncora 3D via `toComp`, como na part-a e na part-b.
- O quadro 0.00–0.10 é quase vazio (chegada do whip da part-b, só o cursor). É intencional: emenda no blur do corte.
