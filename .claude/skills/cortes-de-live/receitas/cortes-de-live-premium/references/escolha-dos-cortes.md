# Escolha dos cortes (portão 1)

Padrão do pedido: analise a live inteira; ela pode render 6, 10 ou 15 shorts, mas a entrega são os **3 campeões**, os que de fato vão performar em social media. Cada um abre com um **gancho muito forte**, o falante **pausa 1,5 a 2 s** e começa o conteúdo que entrega aquele gancho. Uns **90 s, 100 no máximo** (tamanho de Reel). Primeiro vão só os cortes, **sem edição nenhuma**, para validar.

## Como achar os campeões

1. Leia `transcricao_segmentos.txt` inteiro, em blocos. Marque cada **ideia completa** (começo, desenvolvimento, fecho), com o tempo.
2. Liste 8–15 candidatos. Para cada um anote: tese em uma linha, a frase-gancho mais forte (pode estar no meio ou no fim do trecho), duração, e se a ideia fecha sozinha sem contexto.
3. Ranqueie pelo que performa:
   - **número/choque concreto** ("you could be losing upwards of half of your money", "out of money in 7 years", "94% in 1945");
   - **inimigo ou vilão claro** (o "Uncle Sam" que criou o 401k);
   - **curiosidade/segredo** ("how millionaires pay zero tax");
   - **utilidade prática** no fim (o que fazer:, IUL, "refinance your finances");
   - funciona **fora de contexto** (nada de "como eu disse antes").
4. Escolha 3 com teses **diferentes** (sem repetir a mesma fala em dois shorts).

Exemplo para calibrar (live sobre impostos): **S1 "Uncle Sam 401k"** (gancho: perder metade do milhão em impostos → quem criou o 401k, sementes × colheita, alíquota histórica 94%), **S2 "Out of Money in 7 Years"** (gancho: o americano médio fica sem dinheiro 7 anos depois de se aposentar → guardar × gastar, renda 100% tax-free, e IUL), **S3 "Tax-Free Millionaires"** (gancho: milionários que não pagam um centavo → o sistema, o monstro dos impostos, "refinance your finances", gancho repetido no fim em loop).

## Estrutura de cada short

| bloco | duração | regra |
| --- | --- | --- |
| GANCHO | 4–10 s | 1–2 trechos. A frase mais forte daquele assunto, **mesmo que venha de depois** na live. Começa na palavra de impacto, sem "so", "and", "right?" sobrando antes. |
| PAUSA | ~1,7 s | O falante calado (room tone real do mesmo microfone, achado em `pausas.txt`). O motor põe a CAPA nesse trecho. |
| CONTEÚDO | 60–80 s | A explicação que entrega o gancho, na ordem que faz sentido (pode reordenar trechos). Termina no **fecho** da ideia. |

Total: 75–90 s (ex.: 89, 81 e 76 s).

## O fecho é obrigatório

Corte que acaba do nada, sem concluir o raciocínio, reprova. Ex.: terminar em "That's in America." quando a ideia só fecha logo depois ("…we're in a lower tax environment… higher taxes today than ever before").
- Leia **além** do último trecho escolhido, até o falante mudar de assunto.
- Se passar de 90 s, corte no **meio** (exemplos repetidos, digressão), nunca o fim.
- Se o fecho natural for a frase do gancho, repita o gancho no fim (o S3 virou loop).

## Como apresentar à pessoa

Tabela curta para cada short: nome (vira `cortes/<nome>_BASE.mp4`, ex. `S1_tio_sam_401k`), gancho (citação, em inglês), o que o conteúdo cobre, duração estimada e **por que vai performar**. Depois de validado, as bases (portão 2) vão sem edição nenhuma.

Os nomes internos podem ser em português; os **entregáveis do cliente seguem o idioma dele (em inglês, quando ele pede)**.
