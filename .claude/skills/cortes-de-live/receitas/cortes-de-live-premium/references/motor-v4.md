# Motor: roteiro, mundos, cenas, tipografia

Motor = `ed/engine.js` (canvas 1080×1920, 30 fps) carregado por `ed/index.html?s=<S>` com `spec_<S>.js`. O `render.mjs` abre N páginas Chromium na GPU e pede cada quadro com **subquadros** (motion blur real: `SUB=6` sempre, `SUBF=12` nos trechos `FAST`: whips, entradas de cena). O `build.py` monta `spec_<S>.js` a partir do roteiro `sb_<S>.py` + `<NAME>.words.json` e marca sozinho os trechos FAST.

Identidade (mistura das referências do pedido: "He never raised his voice" + CINEMA + theeditroom EDITORIAL, cores do print da marca):
- **Paleta:** navy `#091D45`, ink `#0B1631`, deep `#040C22`, azul `#289FE7`, gelo `#95CFF3`, branco; papel off-white.
- **Fontes** (em `ed/fonts`): Inter 800 (key/grotesca), Inter itálico 800 (B), Gambetta itálico 600 (S/serifa de destaque), Sentient 500 (lead/serifa pequena e subtítulos), Geist Mono (kicker, rodapé de papel).
- **Acabamento sempre ligado:** grão, vinheta no escuro, aberração cromática sutil e brilho piscando nos primeiros 0,25 s das letras-chave, blur→nítido e cinza→cor na entrada de toda palavra, soft-light azul no vídeo, halation no plate cheio.

## Campos do roteiro `sb_<S>.py`

```python
NAME = "S2_sem_dinheiro_em_7_anos"   # cortes/<NAME>_BASE.mp4 e ed/<NAME>.words.json
DUR = 81.033; NFRAMES = 2431          # duração da base e nº de quadros (= quadros em fr_p/<NAME>)
FOCUS = [540, 860]
TRACK = "S2_melatonin"                # ed/music/<TRACK>.wav
MUSIC_OFFSET = -4.768                 # s: a faixa começa em t=offset (negativo = pula o início da faixa). Ajuste para uma batida forte cair no FIM DA PAUSA
FIX = {28.62: "401(k)s"}              # corrige a grafia da palavra mais próxima desse tempo
AUTO_PANS = True                      # pans suaves alternados no plate cheio (a cada 2 frases em "full"); ou PANS = [[t, 0.5±0.06], ...]
ZOOMS = [[0, 1.0], [1.84, 1.1], ...]  # zoom do vídeo full por tempo (punch-in de 1.08–1.12 nas frases fortes, volta a 1.0 depois)
PHRASES = {...}; BG = [...]; WHIPS = [...]; VIDEO = [...]; SCENES = [...]; SFX = [...]
IMAGES = {"chave": "assets/arquivo.png"}   # opcional; por padrão toda imagem de ed/assets vira IMG[<nome do arquivo>]
```

Rode `python build.py <S>` e **leia a saída**: cada frase com `palavra[estilo]`. Tempos colam na palavra mais próxima (±0,12 s), então copie os tempos de `<NAME>.words.txt`.

## PHRASES: o lockup tipográfico

Chave = tempo da 1ª palavra da frase; a frase vai até a próxima chave. Cada palavra entra no seu tempo (palavra a palavra, ~30 ms antes da fala).

```python
K, Kb, Sv, L = "k", "b", "s", "l"; A = {"acc": True}
PHRASES = {
  0.00: {"y": 1300, "st": {0.96: K, 1.22: K}},
  1.84: {"y": 1240, "st": {2.46: {"st": "K"}, 2.70: L, 2.82: {"st": "K"}, 3.16: {"st": "B"}}, "exitT": 3.86},
  10.80: {"y": 1300, "st": {12.94: K, 13.26: Kb}, "min_t": 11.12},   # nada entra antes do fim da pausa
}
```
- Estilos por palavra (`st`): `k`/`K` = **key** grotesca 800 (branca no escuro, navy no claro); `b`/`B` = key itálica 800 **azul**; `s`/`S` = key em **serifa itálica Gambetta** (gelo no escuro, azul no claro); `l` = força lead; `{"acc": True}` = lead em itálico Sentient azul (acento numa palavra pequena). Sem `st`: stopwords viram lead, o resto `n` (lead normal). Maiúscula ou minúscula dá o mesmo estilo; a maiúscula sobe o teto do tamanho da key.
- **Encaixe automático:** as keys de uma frase ganham o MESMO tamanho, calculado para fechar a largura do bloco (100–250 px; `kmax`/`kmin` ajustam); lead curto (≤ 2 palavras, ≤ 7 letras) gruda na mesma linha da key ("If they **start taking money**"); linhas coladas com entrelinha justa.
- `y` = centro vertical do bloco (1240–1400 no vídeo cheio, ~860 quando o vídeo some); acima de y 1110 centraliza em x 547, abaixo em x 478 (safe zone). `x`, `align: "left"`, `maxW`, `lead` (tamanho da lead, 52) se precisar.
- `exitT` = quando o bloco sai (blur + sobe); `t1`; `min_t`; `drop: [t]` tira palavras; `skip: True` não desenha a frase.
- **Regra:** a key é a palavra de SENTIDO da frase ("**Most people** … *they go to retire*"), 1–3 por frase. Não destacar conectivo nem palavra que não fecha no bloco.

## Mundos (BG) e câmera (WHIPS)

`BG = [[t, "navy"|"light"|"black"], ...]`: troca o mundo no tempo. Toda troca vem com um whip no mesmo tempo:
`WHIPS = [{"t": 2.40, "dir": "up"|"down"|"left"|"right", "d": 760, "zoom": .1}]`: a câmera inteira chicoteia (expo in 0,14 s / out 0,4 s) com blur de 12 subquadros. Use `d: 900` nos laterais.
- **navy**: gradiente radial azul + grade de pontos. Base do vídeo cheio.
- **light**: mesa off-white com a sombra de folhagem `gobo` (POR CIMA de tudo, inclusive papéis e objetos): mundo dos papéis e objetos.
- **black**: spot central + brilho azul embaixo: objeto herói (ampulheta, cartola), anel/odômetro.
- `flip` (cena): alterna light/black **a cada batida** da trilha entre t0 e t1 (o mix soma um click em cada batida): para contraste de duas palavras (save × spend).

Ritmo aprovado: o mundo muda a cada 2–7 s; nunca 15 s no mesmo estado.

## VIDEO: o falante

`VIDEO = [{"t": 0, "mode": "full"}, {"t": 2.40, "mode": "hide", "from": "full", "tr": 0}, ...]`
- `full`: plate grande `fr_p` com pan suave, gradiente escuro embaixo (onde fica o lockup).
- `hide`: some (as cenas tomam a tela). `from` = de qual modo some.
- `card` / `mini` / `circle`: janela com cantos, sombra física e brilho de vidro; quadro `fr_w`. `rect: {"x","y","w","h","r"}` sobrescreve. Card aprovado: `{"x": 284, "y": 250, "w": 512, "h": 640, "r": 40}`; círculo: `{"x": 335, "y": 355, "w": 410, "h": 410, "r": 205}`: confira no still que o **rosto inteiro** aparece.
- `tr` = duração da transição (0 = corte seco, usado junto do whip). Voltar a `full` depois de outro modo dá punch-in desfocado automático (112→100 %, blur 10→0).
- Extras: `defocus: True` (rack focus 0→16 px + push 5 %: para imagem parada), `dim`, `dimNavy`.

## SCENES: catálogo (todas com `t0`, `t1`)

Aprovadas (use estas):
| tipo | para quê | parâmetros principais |
| --- | --- | --- |
| `paper` | documento na mesa (plano, extrato, orçamento) com **marca-texto na fala** | `x,y,w,h,rot`, `from`/`out` (down/up/left/right), `kicker`, `title`, `sub`, `rows: [{"l": rótulo, "v": valor, "hl": t_do_marca-texto, "col", "big": True, "hlCol"}]`, `footer`, `stamp: {"t","text","x","y","col"}`, `drift`, `scale` |
| `obj` | objeto 3D recortado que **cai** com mola, sombra de contato + projetada | `img` (`*_cut`), `x,y,size`, `from: "drop"`, `din`, `dout`, `rot`, `sweep` (brilho varrendo no tempo), `to: {"t","x","y","s"}`, `exit: "down"`, `shadow: False`, `glow: False` |
| `cover` | **capa da pausa**, sem foto | `y`, `kicker` (mono), `l1` (serifa), `l2` (itálico grande azul/gelo), `s1`, `s2` |
| `lower` | lower third nome + cargo (início do conteúdo) | `name`, `role`, `x`, `y` (420 = topo, fora do lockup) |
| `kin` | palavras gigantes sem caixa (contraste, siglas) | `items: [{"t","text","x","y","size","col","glow","font": "s","sub","subT","subDy","rule": t, "swap": {"t","i","ch","col"}}]`: `swap` troca uma letra ("Got→Get") |
| `odo` | número contando | `x,y,from,to,ta,tb,prefix,suffix,fmt: "raw",size,label,col` |
| `ring` | anel de porcentagem | `cx,cy,r,lw,keys: [[t, pct]], dur, restCol, tags: [{"t","text","x","y","sub"}]` |
| `chart` | curva crescendo (juros compostos) | `box: [x,y,w,h]`, `xr`, `yr`, `pts`, `draw: [t0,t1]`, `xlabels`, `ylabels`, `marks: [{"t","at","label","sub","size","dx","dy"}]`, `zoom: {"t","at","s","y"}` |
| `label` | rótulo pequeno sob objeto | `text,x,y,font,strong,col,ls,align` |
| `sparks` | brilhos em cruz | `pts: [{"x","y","r","d"}]` |
| `flash` | clarão de transição | `a`, `top: True` |
| `flip` | ver Mundos | `a`, `b` |
| `bill` | nota/cartão "$1,000,000" que racha ao meio | `ts` (tempo do racho), `y`, `text`, `caption` |
| `swoosh` | arco suave de fundo | `cy`, `r`, `back: True` (desenha atrás do vídeo) |

Antigas: **evite** (têm cara de HTML): `tiles` (painéis com número), `asset` com `card: True` (imagem em card branco), qualquer caixa/pílula de UI. `asset` sem card (`floor: True` no preto = spot + reflexo) e `timeline` ainda servem com moderação.

Camadas: `back: True` desenha atrás do vídeo; `top: True` por cima de tudo (fora da câmera).

## Assets

- **Objetos 3D**: ferramenta de geração de imagem conectada por MCP (Muse Images 1.0, `muse-image-1`; sem ela, peça os objetos à pessoa), 1 objeto isolado por imagem, centralizado, fundo liso claro, render de estúdio, material da paleta (azul `#289FE7`, vidro, cromo, branco). Ex. aprovados (em `ed/assets`): ampulheta de vidro com moedas azuis, pilha de moedas azuis, broto saindo de moedas, troféu, cartola do Tio Sam. Depois `recortar_assets.py` (BiRefNet GPU) → `<nome>_cut.png`; vidro/aba transparente: `--cor`.
- **gobo.jpg**: sombra de folhagem (Muse) usada no mundo claro: já vem no motor.
- Papéis (`paper`) são desenhados pelo motor: não gere imagem de documento.

## Checagem visual antes do render

`node render.mjs <S> stills t1,t2,...` em: entrada (+0,15 s) e meio de cada cena, cada troca de mundo (±0,1 s), capa, lower third, último segundo. Leia os JPGs de `cap/` e confira: nada fora da safe zone, rosto inteiro no card/círculo, key certa, palavras sem sobrepor objeto, nenhum quadro "vazio" > 0,6 s, nada com cara de UI.
