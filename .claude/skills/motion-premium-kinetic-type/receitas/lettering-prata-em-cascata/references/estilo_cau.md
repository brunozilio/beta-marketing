# Estilo de referência (CAU), medido quadro a quadro

Referência: vídeo CAU (2160x3840, 30 fps, 2:20).

## Ritmo da referência
- 6,4 cortes/min, plano médio 8,8 s. Quem dá ritmo não são os cortes, são os letterings (quase o tempo todo
  tem um na tela), os punch-ins e os motions de ícone.

## Lettering
- **Linha pequena:** Helvetica Neue Medium, branca, ~1/3 da altura de caixa-alta da grande. Às vezes Bold Italic
  (ex.: "de *cobrança de crédito*").
- **Linha grande:** Helvetica Neue Heavy ou Heavy Italic, tracking apertado, degradê vertical:
  - prata: branco no topo → `#ececec` no meio → `#8a8a8c` no pé (padrão);
  - vermelho (palavra de impacto: "pecado", ""): `#ff4e4e` → `#e81824` → `#96000e`.
- Sombra escura suave pra baixo + halo escuro largo: é o que faz o branco ler sobre céu claro. Sem isso, a linha
  pequena some em fundo nublado.
- Blocos de 1 a 3 linhas, centralizados, espaçamento apertado (~0,2 do corpo maior entre as linhas).
- Posições: acima da cabeça (céu), sobre o peito, ou no centro quando é b-roll.

## Animação do texto (medida em quadros a 30 fps)
- **Entrada letra a letra em cascata:** ~1 quadro por letra (0,032 s). Cada letra entra de ~155% de escala,
  com blur e levemente abaixo/à direita, e assenta em ~0,3 s com ease out forte. Cada palavra começa no tempo
  em que é falada (2 quadros antes).
- **Saída:** o bloco inteiro desfoca e some em ~0,25 s (com leve escala pra cima). A troca de palavra grande
  (ex.: "Novos impostos" → "Novos regras") é saída + entrada no mesmo lugar.

## Câmera
- Punch-ins de 1,0 → 1,15–1,30 nas palavras fortes (~0,3–0,5 s), zoom-out de abertura 1,2 → 1,0 depois de corte,
  push lento nos b-rolls. Tudo com easy ease (in e out). Ancorado no rosto.

## Ícones
- Brancos, chapados, com leve sombreado (branco → cinza claro) e sombra suave.
- Enquanto o ícone está na tela o fundo desfoca (e, com céu branco, escurece ~20%).
- Na referência eles entram voando de fora com motion blur (~10 quadros). O padrão é outro: **o primeiro ícone
  entra de baixo pra cima com ease out, o último sai pra baixo com ease in.**
- A referência usa estilhaço (o número quebra em cacos): é o `break_t` do motion.

## Áudio
- Música sem voz, ~11 LU abaixo da voz, abaixando ~6 dB enquanto há fala. O drop casa com um corte.
- Uma tecla de teclado por palavra (até 4 teclas nas palavras grandes, 2 nas pequenas), espaçadas ~55 ms.
- Motion: whoosh na entrada/saída do ícone, quebra com destroços no estilhaço, brilho no "novo".
- Mix final -14 LUFS, pico -1 dBTP; a voz passa por um limitador leve (a original batia em 0 dBFS).
