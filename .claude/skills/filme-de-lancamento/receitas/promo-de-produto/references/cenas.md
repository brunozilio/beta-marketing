# Mapa das cenas

`motor/cenas.js` é o filme aprovado com a marca-exemplo BRUMA. Cada cena abaixo prova um diferencial. Para outro produto, mantenha o movimento e troque o que a cena prova. Uma cena sem prova sai, com a receita de `references/motor.md`.

Depois da cena do GIF, tudo anda `D` (4 batidas). `desenha` e `postAt` já descontam `D`: as funções depois do GIF continuam escritas nos tempos antigos.

| Tempo no filme | Função | Papel no enredo | No exemplo | O que trocar |
|---|---|---|---|---|
| 0,0–2,3 | `s_abertura` | Quem lança e o quê | Lockup da marca, slam "GPT 2.6", "agora na plataforma", 5 ícones | Nome em `titulo`, ícones em `filme/a/icones-vidro.png`, com os recortes `cx` |
| 2,3–3,72 | `s_nome` | Entrada mínima | "Comece com um nome." + anel | A frase |
| 3,72–9,82 | `s_ui`, `mao` | Mostra o produto real | Digita, escolhe proporção e qualidade, clica | Captura e medidas, ver abaixo |
| 9,48–10,53 | `s_pixels` | Pedido vira marca | Pixels convergem para o logo | Nada: usa `logoCanvas` e a proporção de `LOGO` |
| 10,53–13,3 | `s_logo` | Vetor | Logo, âncoras e "Vetor de verdade."; mergulho no disco vira céu | `marca.js`, ponto do mergulho (`207, 118`), cor `CEU` |
| 13,3–18,78 | `s_fachada`, `desenhaRiscos` | Marcação | Riscos vermelhos, "Riscou, mudou.", reveal em mosaico, câmera desce | Fotos, `tracos.json`, `PRAZO` |
| 18,78–21,51 | `s_trava` | Consistência | Palavra travada no centro em 5 peças | `TRAVA`, medido com `mede_logo.py` |
| 21,51–24,24 | `s_cardapio` | Texto | Cardápio e cartão, "Cada acento no lugar." | Peças e enquadramento |
| 24,24–26,96 | `s_outdoor` | Resolução | Abre colado na letra e recua, "4K, até no outdoor." | Foco inicial `x, y` |
| 26,96–29,69 | `s_antesDepois`, `s_alterna` | Edição precisa | Dois cartões, depois alternância na etiqueta | Peças, recortes `c0/c1`, frase do pedido |
| 29,69–34,51 | `s_gif` | Formato | Palavra com janelas, GIF de reação, parede de 9 loops | Loops, tempos `HIT`, `G0`, `PAREDE`, `REPETE` |
| 34,51–37,42 | `s_arvore` | Soma | "Do nome" → três peças → "a uma marca inteira." | `dest`, com recorte `ox` |
| 37,42–38,78 | `s_minutos` | Pausa de grave | "12 peças, uma só marca." + anel | A frase. Número só se valer para o que aparece |
| 38,78–42,87 | `s_mural` | Volume | Parede curva com as 12 peças | `MURAL`, `RECORTE` |
| 42,87–46,35 | `s_fim` | Assinatura | Clarão, lockup da marca, GPT 2.6, "disponível agora", fade | Nome. Não acrescente cartão |

Nas cenas com legenda sobre foto, `faixas()` põe barras pretas: legenda não fica sobre o conteúdo da peça. Na fachada a legenda fica no céu, presa à câmera.

## Interface (`s_ui`)

`capturar_ui.mjs` grava `vazio`, `digitado`, `menu_p`, `menu_p_h`, `depois_p`, `menu_q`, `menu_q_h`, `final` em 6×, além de `tipo.json`, `clip.json`, `janela.json` e `gerar.json`. `carregar()` lê `clip.json` e `janela.json` sozinho.

Medidas a conferir em `cenas.js`, em pixels CSS da captura:

- `chipP`, `chipQ`, `gerar`: centro dos botões, relativo ao clip.
- `menu('menu_p', x, y, w, h, ...)`: posição do menu dentro de `janela.json`.
- `x1 = PL(GEOM.ta.x + 380, ...)`: até onde o texto ainda não digitado é coberto. Pedido mais largo que isso pede número maior.

O pedido deve ter até 41 caracteres: são 2,05 s de digitação e o limite é 20 teclas por segundo. `mix.py` conta as teclas por `tipo.json`.

A câmera de `s_ui` foi feita para a barra horizontal de `<site da plataforma>/image`. Tela com outro formato, como o painel vertical de `<site da plataforma>/video`, pede refazer `camX`, `camY` e `z`, não só as medidas.

## Peças por nome

`FOTOS` lista o que `carregar()` procura em `assets/final/`. Ao renomear, atualize também `TRAVA`, `MURAL`, `RECORTE`, `dest` e os usos diretos: `IMG.cardapio`, `IMG.cartao`, `IMG.outdoor`, `IMG.lata`, `IMG['lata-escura']`, `IMG['fachada-antes']`, `IMG['fachada-depois']`.

| Nome | Assunto | Proporção | Tamanho |
|---|---|---|---|
| `fachada-antes` | Prédio sem marca, parede cega | 3:2 | 2496×1664 |
| `fachada-depois` | O mesmo, depois da marcação | 3:2 | 2496×1664 |
| `lata` | Produto com etiqueta | 4:5 | 1792×2240 |
| `lata-escura` | Mesma foto, só o texto da etiqueta muda | 4:5 | 1792×2240 |
| `copo` | Objeto na mão | 4:5 | 1792×2240 |
| `barista` | Profissional em ação | 3:2 | 2496×1664 |
| `sacola` | Pessoa andando com o produto | 4:5 | 1792×2240 |
| `avental` | Macro de bordado, com a palavra enorme | 3:2 | 2496×1664 |
| `xicara` | Produto de perto | 3:2 | 2496×1664 |
| `familia` | Família de produtos | 3:2 | 2496×1664 |
| `cartaz` | Cartaz em ambiente | 3:2 | 2496×1664 |
| `cardapio` | Peça com muito texto e acentos | 3:4 | 1728×2304 |
| `cartao` | Frase curta com acentos | 3:2 | 2496×1664 |
| `outdoor` | Painel em 4K | 16:9 | 3840×2160 |
| `balcao` | Interior com a marca grande | 3:2 | 2496×1664 |
| `anuncio` | Anúncio chapado | 4:5 | 1792×2240 |

A fachada em outro tamanho pede ajustar `hF` em `s_fachada`, o canvas de riscos (1248×832 em `carregar`) e `W, H` em `marcacao.mjs`. `tracos.json` ausente bloqueia o render final.

## GIF

Para cada GIF, extraia os quadros em `assets/gif/q/<nome>/001.png...` e registre nome e número de quadros em `GIFS`, no topo de `cenas.js`:

```bash
mkdir -p assets/gif/q/nome
ffmpeg -y -loglevel error -i assets/gif/nome.gif -fps_mode passthrough assets/gif/q/nome/%03d.png
```

`gq(nome, t, ini)` toca o loop em exatamente 2 batidas, sem importar quantos quadros ele tem. `G0` alinha o quadro da reação ao tempo forte: `G0 = batida - índice do quadro × 2b / n`. A partir de `REPETE`, os loops repetem uma semicolcheia, junto com a repetição da música em `mix.py`.

## Linguagem aprovada do filme-modelo

- Fundo azul-escuro com halftone nas cenas de texto, foto em tela cheia nas cenas de prova.
- Cena do GIF em azul cobalto chapado: único momento de cor cheia.
- Logo do produto no canto só até o mural. Sobre o mural ele some.
- Mergulho no disco do logo vira céu da fachada: a cor do logo muda para a do céu durante o zoom.
- Na fachada, a câmera segue a caneta e desce até a calçada antes do reveal.
- Logo travado termina em macro de bordado: quebra a escala de propósito.
