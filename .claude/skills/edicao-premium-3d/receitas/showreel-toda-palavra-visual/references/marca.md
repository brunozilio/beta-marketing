# Usar o estilo com outra marca

O motor vem com a marca do primeiro cliente: símbolo de 6 pílulas, logo horizontal, paleta navy/azul/gelo e thumbs do canal.
Para outra marca, troque estes pontos e mantenha o resto do estilo. Os arquivos de marca, fontes e thumbs ficam nos assets do motor e nos projetos de exemplo (pasta de ativos), não nesta skill.

| O quê | Onde |
|---|---|
| Símbolo 2D em peças (para montar/desmontar) | `motor/assets/pecas/peca_1..N.png` + `pecas.json` (centro de cada peça no canvas 1200×1200). A classe `Symbol` (kit.js) assume 6 peças; ajuste `[1..6]` em `loadBrand()` |
| Símbolo inteiro com alfa | `motor/assets/simbolo3d-alfa-1200.png` |
| Logo horizontal | `motor/assets/logo-horizontal_3x.png` (+ `.svg`). As utilidades `logoParts` dividem símbolo e texto por proporção (`LW`, `LH`, `SPL` em `lib.js`/`c17lib.js`): recalcule para o logo novo |
| Símbolo 3D no Blender | `motor/assets/favicon.svg` (lido por `comum.simbolo()`). O `simbolo_vidro()` tem a geometria das 6 pílulas escrita à mão (`PECAS`): para outra marca, escreva a geometria nova ou use `simbolo()` extrudado do SVG com `mat_glass` |
| Paleta e degradês | `kit.js`: `C`, `GB` (branco→gelo), `GBLUE`; no Blender, a cor do núcleo em `simbolo_vidro` (`nucleo`) e `mat_emit` |
| Fontes | `motor/fonts/` + `FONTS` no `scenes.js` + `ST` no kit.js. Mantenha a lógica: sans light para a base e serifa itálica com degradê para o destaque. Use fontes de licença livre/comercial |
| Vídeos do canal (cards, parede, película) | `motor/assets/thumbs/th_00..NN.jpg`: folhas 1080×960 com 4×2 quadros 9:16 de vídeos reais do cliente. `THUMBS` em `util.js` = quantidade |
| Correção de transcrição | `prep.py`, regex que troca "Cláudio/Cloud" por "Claude": troque pelo nome da marca/produto |
| Luz "da marca" no quarto | o prompt do `relit_azul` usa a cor da marca (ver `placas-e-luz.md`) |
| UI do produto | o "terminal do Claude Code" (C001/C017) vira a UI real do produto novo. Use no máximo 2 momentos e sempre com profundidade |

Regra que vale para qualquer marca: símbolo e logo SEMPRE os oficiais, nunca redesenhados. Se só existir PNG, recorte as
peças a partir dele; não invente geometria.
