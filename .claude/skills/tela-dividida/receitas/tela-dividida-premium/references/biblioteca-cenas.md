# Biblioteca de cenas

Cada trecho da fala vira uma cena gráfica pelo **sentido**. O sorteio escolhe a variante; aqui está como
desenhar cada uma. "No exemplo" = já existe em
`.claude/skills/tela-dividida/receitas/tela-dividida-premium/assets/template/scene/cenas.js` (copie o bloco e troque
tempos, posições e o que for do assunto; ver `receitas/tela-dividida-premium/ARQUIVOS-FALTANDO.md`). As outras você escreve com as mesmas peças do
núcleo.

Peças do núcleo: `scene(a, b, [[t, cor], ...])`, `entra(el, t, t0, tSai, dy)`, `camera(sc, t)`,
`pulo(t, t0, t1, de, para, altura)`, `O(x, y, r, op, cor)`, `brackets/placeBrk`, `rotulo`, `svgEl`,
`desenha(path, p)`, `setAv(img, t)` + `cropFace(img, escala, cx, cy)`, `envAt(t)` (voz de 0 a 1),
`NUM/TIT/UI/MONO`, `COR.*`, `DEPOIS.push(fn)` para desenhar em canvas depois do quadro carregar.

Tudo dentro da metade de cima (1080x960). A cabeça ocupa o centro de baixo (x 330-750, y > 800):
coloque o conteúdo em y 60-790 e use essa área para o fio nascer e mergulhar.

## numero (porcentagem, contagem, resultado)
- **contador-grade-onda** (no exemplo, cena D): grade 9x8 que nasce do centro; a onda muda as formas
  enquanto o número sobe; no alvo a grade gira e implode; corte para outra cor.
- **anel-progresso**: anel com marcações de minuto; o fio percorre o anel e o arco acompanha; número no
  centro em NUM; no 100 % onda de choque (anel que cresce e some).
- **barras-crescendo**: 5 a 7 barras sobem uma a uma com outBack, a última na cor de acento com o fio
  pousando no topo; rótulo mono do eixo.

## comparacao (A contra B, antes e depois, "importa ou não")
- **dois-retratos-igual** (no exemplo, cena C): o mesmo rosto nítido e pixelado lado a lado, "=" entra na resposta.
- **toggle-sem-efeito** (no exemplo, cena C): o cursor liga e desliga um botão e o gráfico ao lado não muda.
- **duas-ondas-sobrepostas** (no exemplo, começo da cena A): duas linhas da voz que se aproximam até virar uma.

## processo (etapas, "criado, editado, finalizado")
- **esteira-icones** (no exemplo, cena E): trilho com nós, o fio pula de nó em nó na palavra, ícone 3D
  de vidro da etapa à esquerda e um componente da etapa à direita (miniaturas, linha do tempo, exportação).
- **cartoes-empilhando**: um cartão por etapa entra de baixo e empilha com leve rotação; o anterior encolhe.
- **checklist-acendendo**: lista de 3 a 4 itens; o fio passa e cada caixinha se preenche com o check desenhado.

## ferramenta (app, site, IA, "isso aqui foi feito com")
- **interface-componentes** (no exemplo, cartões claros da cena C): refaça a tela em componentes (cartão, botão,
  campo, gráfico), nunca o print cru. Cursor que clica de verdade.
- **janela-site-rolando**: janela de navegador (barra com 3 pontos e o domínio em mono) com a página inteira
  rolando por baixo. Capture só sites públicos, sem login, escondendo o banner de cookie (nunca aceitar):
  `page.screenshot({ fullPage: true })` com Playwright e anime a rolagem por código.
- **grade-cartoes-virando** (no exemplo, cena B): 12 cartões, o fio pousa e cada pouso vira um; contador.

## pessoa (avatar, rosto, "você", clone)
- **retrato-meio-tom** (no exemplo, fim da cena A): pontos do rosto ao vivo, maior onde é escuro, só dentro
  do recorte, contraste esticado; nasce do centro em onda.
- **recorte-com-moldura**: o rosto recortado (cut/*.webp) dentro de cantoneiras que se fecham, com linha de
  varredura descendo e rótulo mono de rastreio.
- **mosaico-de-quadros**: 3x3 do próprio avatar em momentos diferentes (setAv com t − k·0,4), entrando em
  cascata.

## abstrato (ideia, conceito, "no fim", "nem percebeu")
- **camadas-3d** (no exemplo, cena G): os planos do vídeo (fundo, avatar, voz, edição) separam em 3D, um por batida.
- **muro-tipografico** (no exemplo, fundo da cena G): linhas de texto repetido correndo em sentidos opostos, opacidade baixa.
- **implosao-raios** (no exemplo, fim da cena G): tudo é puxado para um ponto com linhas radiais, flash, e
  o número final nasce do ponto com elástico.
- **editor-de-curvas** (no exemplo, cena F): curva de animação desenhando, alças puxam e a curva muda; o fio
  corre a curva.

## atencao (foco, "as pessoas prestam atenção em", retenção)
- **zoom-no-cartao** (no exemplo, cena B): aproxima num cartão, o resto sai de foco, e na palavra ele enche a tela.
- **mapa-de-calor**: celular com o feed e manchas de calor que vagam e convergem para o conteúdo.
- **colchetes-de-foco**: cantoneiras que saem do fio e abraçam o elemento, o resto desfoca 5 px.

## Ligando as cenas
- Cores de cada cena: comece com uma e troque na batida dentro da cena se ela passar de ~3 s.
- Alterne claro e escuro entre cenas vizinhas; o campo `claro` no meio do vídeo descansa o olho.
- O enquadramento de baixo troca (A/B) em todo corte de cena; nunca no meio do movimento.
