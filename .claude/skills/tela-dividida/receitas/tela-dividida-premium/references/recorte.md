# Recorte da pessoa

## Como a cena usa o recorte
- O vídeo inteiro do avatar fica na metade de baixo, como fundo (`#av`).
- Por cima, num canvas, só a **cabeça recortada** (`cut/*.webp`) é desenhada até ~50 px abaixo da emenda,
  com fade. Assim a cabeça atravessa a linha e o motion de cima passa por trás dela.
- Abaixo da emenda vale o vídeo original: nada de recorte por cima do corpo (a cor recolorida da borda apareceria).
- O canvas tem o mesmo filtro CSS do vídeo (contraste e saturação), para a cabeça casar com o resto.
- A emenda é uma linha fina sem brilho, atrás da cabeça. **Brilho na emenda vaza para a testa** e vira
  "uma linha passando no meu rosto".

## Passo a passo
1. `receitas/tela-dividida-premium/scripts/roto.py`: SAM 2.1 (large) no vídeo inteiro com caixa e pontos derivados do rosto. ~2,8 s por quadro no
   M1 Pro (MPS); em CUDA bem mais rápido.
2. **Microfone**: o SAM deixa o microfone e o peito acima dele de fora. Abra um quadro, ache a caixa do
   microfone e rode com `--mic "x0,y0,x1,y1"` (máscara fixa, a câmera do avatar não se mexe). O
   `receitas/tela-dividida-premium/scripts/refinar_recorte.py` soma o microfone e fecha o buraco do peito.
3. `receitas/tela-dividida-premium/scripts/refinar_recorte.py`: limita a cabeça a uma elipse que acompanha o topo do cabelo em cada quadro (mais
   justa do lado da cadeira/capuz, `--lado-justo`), aperta a borda 1 a 2 px e traz a cor dos fios de dentro
   (sem o azul do fundo grudado). É o recorte padrão.

## O que não serve
- **Filtro guiado** (guided filter) na borda: com cabelo e cortina no mesmo tom, espalha um halo escuro.
- **RVM (Robust Video Matting)**: puro, cria névoa escura em volta e pega a cadeira; com níveis e a elipse
  fica firme, mas pior que o padrão.
- **SAM só na região da cabeça** (recorte 440x440 em volta da cabeça): borda ~3x mais fina, segue o topete;
  ficou como opção. Se o cabelo incomodar num fundo claro, teste isso antes de qualquer outra coisa.

## Fundo claro
Cena com campo `claro` mostra qualquer defeito do recorte. Antes do render, monte um antes e depois da
cabeça sobre a cor clara do estilo, ampliado 1,5x, em 4 momentos.
