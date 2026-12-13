# Marca e fotografia

O filme vende um modelo de imagem. Se a imagem parecer IA, a tese cai. Se parecer velha, a marca cai. As duas coisas precisam estar certas ao mesmo tempo.

## Marca

Três coisas, nesta ordem:

1. **Uma ideia que cabe numa frase.** BRUMA: o sol atravessando a névoa da manhã.
2. **Uma cor.** Azul cobalto #0B2FA8 sobre branco. Foto, tipografia e objetos giram em torno dela.

Depois: slogan curto ("Acorde devagar."), uma fonte de título para todas as peças e objetos recorrentes bem definidos.

## Logo

- Peça o logo em SVG real pelo modelo. Gere pelo menos 4 opções, renderize com `svg2png.mjs` e olhe.
- Símbolo e palavra podem vir de chamadas separadas. A melhor palavra saiu de um prompt que descrevia a construção letra por letra: "b é uma haste alta com um anel perfeito; r é uma haste com um quarto de arco; u é um meio anel com duas hastes; m são três hastes unidas por dois meios anéis iguais; a é um anel perfeito com uma haste à direita". Traço grosso, letras juntas.
- Proíba o óbvio no prompt: "sem xícara, sem grão, sem vapor, sem folha, sem degradê, sem sombra, sem contorno".
- Monte lockup horizontal e vertical. Confira o `viewBox`: o `u` do exemplo passava 2 unidades e saía cortado.
- Anote na entrega se o lockup é junção de duas saídas.

## Referências na plataforma de geração

- Um logo por referência. Prancha com vários logos foi copiada inteira em sacola, parede e lata.
- Horizontal para bordado, parede, cardápio. Vertical para lata, copo, sacola, cartaz.
- Título com fonte fixa: renderize a frase numa imagem e peça "a tipografia exata da segunda imagem". Sem isso, a mesma frase saiu em três fontes.
- Padrão gráfico: gere o módulo por código e passe como referência (azulejo). Pedido por texto, o padrão derrete.
- Objeto recorrente: passe a foto aprovada como referência, "idêntica, com a mesma proporção, tampa e etiqueta".

## Direção de foto

Pense em campanha real fotografada com produção, não em foto de celular e não em render.

**Peça:** "Fotografia de campanha", "fotografia de arquitetura para revista, verticais paralelas", lente real (50 mm, 85 mm, lente longa), sol duro ou luz suave de janela, um único gesto, muito espaço, materiais nomeados (granilite, concreto aparente claro, reboco, aço escovado, esmalte, papel de algodão).

**Feche com:** "Foto real, não render: pele verdadeira, tecido verdadeiro, lente real, cor natural, sem HDR, sem vinheta. Tudo novo, limpo e profissional: nada gasto, nada amassado, nada sujo."

**Evite pedir:** desgaste, celular, ruído, fiação, bagunça. Essa foi a direção reprovada.

**Proíba quando couber:** plantas, flores, pendentes, tijolo, madeira escura, vapor, sombra de folhagem, comida decorativa, carros, fios, outras marcas.

## Receitas que funcionaram

- **Embalagem:** objeto sobre bloco de concreto claro, parede da cor da marca, sol duro de lado, sombra longa recortada, câmera na altura do objeto, lente longa.
- **Copo na mão:** "mão de unhas curtas e limpas", copo rígido, parede de reboco branco sob sol, sombra nítida da mão e do copo, lente de 85 mm.
- **Profissional em ação:** gesto real do ofício (encaixar o porta-filtro), olhando para o trabalho, do quadril para cima, equipamento profissional novo, "sem manchas de sol na parede".
- **Pessoa na rua:** de perfil, andando, sem olhar para a câmera, roupa bem passada, muro branco, sombra dela no muro.
- **Fachada antes:** edifício novo com grande parede cega, sem letreiro, sem pessoas, frontal, céu limpo. A parede vazia é a tela do reveal.
- **Interior:** diga o tamanho ("pé-direito de 4 metros", "tamanho real de loja"), senão vira aeroporto.
- **Cartão:** "impressão offset plana e limpa, sem relevo e sem textura nas letras". Pedir relevo gerou couro riscado e bisel.
- **Outdoor:** câmera baixa, só céu, painel e mastro. Fundo distante sai com cara de pintura, e sombra no chão sai impossível.
- **Cartaz:** painel em parede de concreto, pessoa passando levemente borrada. Pedir avenida arborizada trouxe sombra de folhagem e pose.
- **Macro de bordado:** "pontos do bordado nítidos e regulares, trama da lona visível". Bom fecho para sequência de logo travado.

## Copy na imagem

Texto exato entre linhas no prompt, com acentos. Evite pergunta retórica e tripla cadenciada. Boa frase de prova: "Manhã é só depois do café." tem quatro acentos e cabe em três linhas.

## Lote

Dispare todas as peças em uma mensagem. Falha por tempo devolve o crédito: repita só a peça que falhou. Fila da plataforma: 4 imagens por minuto.
