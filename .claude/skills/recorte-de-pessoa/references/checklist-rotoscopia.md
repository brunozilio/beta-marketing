# Checklist de QA — Rotoscopia RECORTE PERFEITO (`recorte-de-pessoa`)

Protocolo obrigatório de validação quadro a quadro **antes** de entregar ou compor qualquer vídeo usando `recorte/pessoa.mov` ou `recorte/pha/`.

---

## Ordem de Inspeção (não pule etapas)

0. **Etapa 0 — Auditoria automática (`recorte_util.py qa`):**
   ```bash
   python3 scripts/recorte_util.py qa base.mp4 recorte/ --cliques cliques.json [--cor-frente]
   ```
   Gera `recorte/qa_report.json` e `recorte/qa_erros.jpg`. `FAIL` (código de saída 2) bloqueia a entrega. `WARN` obriga a abrir o painel e justificar cada alerta (ex.: buraco fechado na máscara que é **vão real** de fundo entre braço e tronco; emenda de sub-plano com salto pequeno no pico do gesto). Use `--cor-frente` no `qa` se montou com `--cor-frente`.
   | Métrica (`qa_report.json`) | Leitura |
   |---|---|
   | `faltantes` | Precisa ser `[]`. Quadro faltando = FAIL. |
   | `buracos_internos.maior_buraco_erro_px` | Buraco no alfa sólido que os vizinhos cobrem com o vídeo **parado** ali = erro de recorte (WARN >= 0,02 % do quadro, FAIL >= 0,10 %). |
   | `buracos_internos.maior_vao_persistente_px` | Vão estável (fundo real entre braço/cabelo/pescoço) — confira no painel que é fundo mesmo. |
   | `salto_temporal.max_diff` / `quadro_max_diff` | `1 - IoU` entre quadros vizinhos; alto em ação rápida é normal. |
   | `salto_temporal.nao_explicado_max` | Pixels que trocaram pessoa/fundo **sem o vídeo mudar** (flicker real). WARN >= 0,012, FAIL >= 0,03. |
   | `mascaras[].pos_fora_da_mascara` / `neg_dentro_da_mascara` | Clique que o RecorteSAM ignorou ou negativo que caiu na pessoa/roupa. |
   | `meio_tom.fracao_media_pessoa` | Fração de borda suave; cair perto de zero em cabelo solto = alfa "binário", fios perdidos. |

1. **Etapa A — Cliques e máscara inicial do RecorteSAM 1.0 (`qa_erros.jpg` Seção A + `recorte/mask_NN.png`):**
   Confira cada `mask_NN.png` **antes mesmo de rodar `recorte_util.py montar`** — a Seção A desenha a máscara em ciano com contorno magenta, os `pos` (círculo verde), os `neg` (X vermelho) e a caixa sobre o quadro do clique. Para conferir só os cliques, rode `recorte_local.py --so-mascara` e `qa` na pasta.
   Se a máscara inicial perdeu uma manga, alça, mão ou **mecha solta**, ou capturou uma cadeira/intruso, **pare aqui**, corrija `cliques.json` e re-rode apenas o plano `NN` (`--so-planos NN`). Nenhum negativo pode ficar perto de mecha solta nem cair na roupa.

2. **Etapa B — Quadros críticos (`qa_erros.jpg` Seção B):**
   Os 4 quadros de maior salto temporal / buraco transitório: original | magenta | alfa. Emendas entre sub-planos aparecem aqui.

3. **Etapa C — Teste de halo em 4 fundos (`qa_erros.jpg` Seção C):**
   Pior região de borda com zoom 2.5x sobre verde `#78FF9B`, magenta `#FF00FF`, **preto** e **branco**. Halo claro de céu aparece no preto; halo escuro/marrom de fundo aparece no branco. Se aparecer, monte com `--cor-frente` (nunca `--niveis` em cabelo solto).

4. **Etapa D — Prancha de piores bordas (`recorte/folha.jpg`):**
   Olhe todos os 10 quadros e, principalmente, as colunas da direita (**zoom 2x na janela de 300 px com mais meio-tom**).

5. **Etapa E — Prévia em movimento sobre magenta (`recorte/previa.mp4`):**
   Assista em velocidade real e dê scrub **quadro a quadro** exatamente na janela onde o texto, o objeto 3D ou a emenda da tela dividida cruzam a pessoa. O magenta puro (`#FF00FF`) expõe instantaneamente qualquer buraco, vazamento de fundo ou piscada de 1 quadro.

---

## Os 5 Critérios Eliminatórios

Um plano só é **APROVADO** se passar em **todos os 5 critérios**:

| # | Critério Eliminatório | O que procurar em `mask_NN.png`, `folha.jpg` e `previa.mp4` | Ação corretiva se reprovar |
|---|---|---|---|
| **1** | **Zero buracos no corpo** | Pontos ou manchas magenta vazando dentro do rosto, tronco, alças, óculos, mãos em movimento rápido, testa sob lens flare ou área onde havia texto queimado (`maior_buraco_erro_px`). | Confirme que a entrada é o bruto limpo (sem legenda). Adicione `pos` no ponto que abriu buraco ou troque `"quadro"` para um quadro nítido sem motion blur. |
| **2** | **Nenhuma peça de roupa ou acessório sumindo** | Blusa de cor diferente, jaqueta, alça de regata/bolsa, boné, microfone de lapela ou fone piscando ou sumindo durante o plano. | Gere `grade.jpg` do quadro do clique e adicione 2–4 cliques `pos` cobrindo cada peça contrastante (alças, barra, punho, acessório). Re-rode com `--so-planos NN`. |
| **3** | **Vãos reais e bolsos sob cabelo abertos mostrando fundo** | Espaço entre braço e tronco, entre dedos abertos, entre pescoço e gola, ou bolsos de céu claro presos sob arcos de cabelo no topo da cabeça/coroa precisa mostrar o fundo magenta. | Adicione `neg` exatamente dentro do vão ou bolso de céu na `grade.jpg` do quadro de clique (mantendo `pos` nos fios arqueados acima) e, em bolsos sob arcos de cabelo em contraluz, reduza o sub-plano para `"erode": 3, "dilate": 5`, validando com `--so-mascara`. |
| **4** | **Fios de cabelo, barba e bordas íntegros** | Cabelo solto com meio-tom natural (sem pontas decepadas, sem degrau pixelado, sem névoa grossa nem halo verde de `_fgr.mp4`). | Remova `--niveis` se aplicado sobre cabelo solto; confirme montagem `fonte + alfa`; se houver halo de céu/fundo nos fios, monte com `--cor-frente`. Mecha amputada: positivos no próprio fio, zero negativos perto, sub-planos e `--recortesam-modelo large --max-size -1`. |
| **5** | **Zero contaminação após cortes ou intrusos** | Outra pessoa, cadeira, microfone de mesa ou o plano de câmera seguinte grudando na máscara. | Verifique se houve corte dentro de `[inicio, fim]` — se sim, divida em 2 itens no `cliques.json`. Para intruso no mesmo plano, adicione cliques `neg` e opcionalmente `"caixa": [x0, y0, x1, y1]`. |

---

## Regra Final de Entrega

> **Nunca entregue um plano com defeito visível na região de composição.** Re-rodar **apenas o plano reprovado** com `--so-planos` custa segundos na GPU e garante qualidade cinematográfica.
