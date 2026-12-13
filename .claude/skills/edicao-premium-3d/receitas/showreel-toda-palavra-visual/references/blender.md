# Heróis 3D no Blender

Os heróis são o "objeto real" que tira a cara de HTML: vidro e cromo iluminados com faixas de estúdio (softboxes só nos
reflexos), renderizados em Cycles na GPU (OptiX na NVIDIA, Metal no Mac) como sequências RGBA 1080×1080. No motor, viram um `Hero` no `L.behind`, entre o
quarto e a pessoa, com paralaxe e foco.

## Orçamento por vídeo
- ≤ 6 sequências, cada uma ≤ 72 quadros (3 s), 1080², `spp` ≤ 96 (≈ 0,5–5 s/quadro na RTX 4070 SUPER).
- **Teste 1 quadro primeiro** e olhe sobre fundo cinza. O último argumento de cada cena é `frame_teste`, que grava um PNG só.
- **Render SEMPRE pela trava:** `bash blender/b3d.sh <cena.py> <MEDIA>/<ID>/b3d/<nome> <args...>`. Ela serializa os renders na GPU quando há vários agentes.
- Depois do render: `python scripts/bbox_seq.py <MEDIA>/<ID>/b3d/<nome>` (para o `hero2.fit`).
- **Trocou um asset em lote** (ex.: o símbolo): confira a data de cada `b3d/<nome>` em todos os projetos. Pasta velha esquecida num projeto volta no render.

## Biblioteca (`receitas/showreel-toda-palavra-visual/blender/comum.py`)
| Função | Faz |
|---|---|
| `setup(res, spp, n, transp_glass, view)` | cena limpa, Cycles na GPU (OptiX, CUDA, Metal, HIP ou oneAPI, a primeira com dispositivo; senão CPU), mundo-estúdio procedural (faixa branca no horizonte: o cromo só fica bom com ele), filme transparente |
| `camera(loc, look, lens, dof)` | câmera |
| `area(...)`, `strip(nome, loc, look, w, h, força, cor)` | luzes; `strip` = softbox que só aparece no reflexo |
| `mat_chrome`, `mat_glass`, `mat_emit` | materiais |
| `texto(corpo, fonte, size, extrude, bevel)` | texto 3D (fontes em `blender/fontes/` da área de trabalho: Newsreader Display 300/500 Italic) |
| `simbolo(...)` | símbolo oficial extrudado do `motor/assets/favicon.svg` |
| `simbolo_vidro(largura, prof, nucleo)` | **o símbolo do SITE**: 6 pílulas de vidro separadas com núcleo azul emissivo. Devolve `(pivô, peças, emissão)` |
| `key`, `ease`, `render(out)` | keyframes, interpolação, render da animação |

## Cenas prontas
- **`simbolo_kit.py OUT [teste|-] N LAND LIGHT [S0 S1] [OFF]`:** o símbolo de vidro chega (pílulas linha a linha da profundidade até `LAND`), ACENDE no `LIGHT` (drop) e balança em 3D sem parar; giro de 360° opcional entre S0 e S1.
  - Use em todo "kit" / drop / logo. **Nunca cubo.**
- **`palavra3d.py OUT TEXTO [N] [cromo|vidro|cromo_azul] [fonte] [tam] [teste]`:** palavra ou número que entra girando e assenta com varredura de luz.
- **`cta_botao.py OUT N APARECE CLIQUE PULSO [teste]`:** botão de vidro em cápsula com seta, pressionado no clique (CTA de anúncio).
- **`cenas_exemplo/`:** cenas escritas para frases específicas. Copie a mais parecida e adapte:
  - íris de lente (`C017_iris`);
  - odômetro (`C017_odometro`);
  - "10" com carrossel de anos (`C001_dez`, `C002_anos`);
  - lâminas de vidro empilhando (`C001_regras`);
  - "24h" com aro (`C004_24h`);
  - película com quadros reais (`C005_pelicula` + `filme_tex.py`);
  - ampulheta (`C006_ampulheta`);
  - bússola (`C007_bussola`);
  - teclas J-K-L (`C007_teclas`).

## Notas de material e geometria
- **Cromo** precisa do mundo-estúdio do `setup` (já vem). Sem ele, fica cinza chapado.
- **Vidro com azul da marca:** `transp_glass=False` e `view='Standard'`. Com AgX/transparente, o azul vira ciano/branco.
- **Extrusão de SVG:** aplique a escala ANTES do `extrude` (a função `simbolo` já faz).
- **Objetos ligados à IDEIA da frase,** nunca ícone genérico (claquete NÃO).
- **Quadros do canal como textura:** `motor/assets/thumbs/th_XX.jpg` (folhas 4×2 com 8 quadros 9:16). Para a película, use quadros do próprio vídeo (`filme_tex.py`).

## No motor
```js
const iris = new Hero('iris', { n: 64, start: 14.05, size: 540 });            // b3d/iris/0000.png… começa em 14,05 s
// update:
const cy = Math.max(hair3(t) + 70, 520) - 150;                                  // folga explícita do cabelo
iris.show(t, t >= 14.05 && t < 16.62, 540, cy, -380, { par: 0.6, op: 1 - prog(t, 16.45, 16.62) });
```
- **Tamanho e altura:** o herói tem que caber entre a faixa da legenda (y ~230–420) e o cabelo (`hair3(t)`) no PIOR quadro do intervalo, com ≥ 30 px de folga dos dois lados. Se não couber, reduza o `size` (540–760 costuma servir) e/ou suba a legenda até y 235.
- **Câmera perto da pessoa (cabeça grande na tela):** o herói pode ficar na FRENTE da cabeça desfocada (rack focus no objeto), desde que não cubra olhos e rosto.
- **Reprise da mesma sequência:** use `HeroRemap` com outro mapa de tempo (ex.: o símbolo do drop volta no CTA e gira 360°).
