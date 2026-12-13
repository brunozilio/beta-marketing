# Texto e legenda

## Onde pode ter texto (1080x1920)
- **Zona segura:** nada abaixo de y ≈ 1340 (a interface do Reels/TikTok cobre). Margem do Instagram: nada acima de y 240 nem abaixo de 1480. Preferir o centro e para cima.
- **Exceção:** nome e cargo (lower third) abaixo da boca, faixa y 1370 a 1565.
- Legenda dos cortes de podcast: centro em y 1250; na tela dividida (duas pessoas), na emenda (y 960).
- Com legenda passando, **a metade de cima não repete a fala**: vira gráfico, tela real, asset ou motion. Texto em cima só pontual, 1 a 2 palavras.

## Tipografia
- Fontes que funcionaram: **Inter Tight** (sans) + **Instrument Serif Italic** (destaque). Helvetica padrão fica solta demais.
- Tracking negativo: bold −0,04 em, itálico light −0,018 em, serifa −0,012 em. Entrelinha apertada nos lock-ups, medida pelo desenho real das letras (entrelinha óptica).
- Número digitado caractere por caractere (100 ms por caractere).

## Animação de letra (padrão premium)
- **Entrada:** sobe 60 px (40 px em linha de bloco), sem escala, em 7 quadros a 30 fps, curva `[0, .11, .54, .81, .92, .97, .99, 1]`. Blur desenhado `18px·(1−p)^1,3`. Opacidade 0,55 → 1 nos 4 primeiros quadros.
- **Stagger por palavra**, no início da palavra falada (por letra só em número). Palavra forte começa 1 a 5 quadros antes da sílaba.
- **Saída:** 3 quadros, blur 0 → 12 px, opacidade a 0, sem movimento.
- **Legibilidade sem penumbra escura:** halo na cor da própria letra, interna sigma max(2 px, 3% do corpo) a 65% e externa max(18 px, 32%) a 26%.

## Texto atrás da pessoa
- Abusar: serifa itálica na cor de destaque, atrás da cabeça. Plano fechado: na altura da testa, nunca cruzando os olhos, **nunca centralizada na cabeça** (só a ponta atravessa a lateral). Plano aberto: ao lado do rosto, com o fim entrando na cabeça.
- Por cima da pessoa aparece **só o contorno fino**: ~1 px na saída 1080x1920 (desenhado em 3x e reduzido com INTER_AREA), sem glow, opacidade ~85%. Nunca grosso.

## Enquadramento 16:9 → 9:16
- O rosto **nunca sai do quadro**: a câmera trava a cabeça (com orelhas, ~1,24x a largura do rosto). Plano fechado em que a cabeça não cabe: rosto centralizado. Não deslocar o rosto para abrir espaço para texto.

## Peças da marca própria da agência
- Degradê na letra só o da marca (100deg, #ffffff → #e0e7ff 35% → #c7d2fe 62% → #818cf8), e na frase inteira.
- Interface mínima, sem números de crédito na tela, sem ícone de brilho.
