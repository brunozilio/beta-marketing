---
name: motion-editorial-papel
description: Faz motion editorial de papel estilo Vox sobre clipe já cortado com áudio congelado, ancorando cada evento numa palavra dita, com objetos físicos gerados sem texto, recorte com alfa, texto e anotação desenhados por código, cutaway e overlay, e a variante papel editorial em tela cheia. Use quando pedirem "motion estilo Vox", "colagem editorial", "papel com fita e recorte", "motion de papel em cima do clipe", "mostra a prova e aponta o detalhe". Não use para tipografia cinética preta e dourada (use `motion-premium-kinetic-type`) nem para vlog longo (use `documentario-e-vlog`).
---
# Motion editorial de papel

O áudio é congelado: não dá para reescrever a fala, então tudo se ancora no que foi dito e em quando foi dito.

## Regra-mãe

**Mostrar uma prova, apontar o detalhe, concluir, nesta ordem.** Movimento acompanha raciocínio. Nada se mexe só para "dar dinâmica".

## Ordem de execução (cada etapa tem uma trava)

| # | Etapa | Saída | Trava |
|---|---|---|---|
| 1 | Ancorar | tabela palavra para quadro | transcrição palavra a palavra existe |
| 2 | Escolher frases | tabela entra / não entra, com motivo | cada escolha tem justificativa escrita |
| 3 | Gerar objetos | imagem crua por objeto | zero texto de IA, zero sombra embutida |
| 4 | Recortar | PNG com alfa | borda conferida a 200% |
| 5 | Compor | 4 estados por cena | estados coerentes |
| 6 | Entradas, saídas, transições | um plano por cena | entrada e saída definidas |
| 7 | Legenda | sequência da duração total | nenhuma palavra dita fica de fora |
| 8 | Render e montagem | master | duração, cadência e áudio idênticos à fonte |

## 1. Ancorar

Todo evento visual se trava numa palavra, com tolerância de ±3 quadros. Elemento que entra fora da palavra vira enfeite: o espectador não liga uma coisa à outra. Sem transcrição com tempo por palavra, pare e produza uma.

## 2. Escolher as frases

Entra a frase que tem **objeto**; não entra a que só tem conceito.

| Entra | Não entra |
|---|---|
| substantivo concreto ou unidade de medida | piada lateral, aparte |
| a instrução ou o payoff do clipe | o que já foi ilustrado por outra cena |
| número verificável | número que o falante estima ou corrige ("sei lá") como dado limpo |
| | grandiloquência sem objeto ("primeira vez na história") |

Número dito por entrevistado só vira gráfico limpo se for verificável; estimativa vira marcador manual ou não entra. **Varie o registro, não só o objeto**: três cenas seguidas de "mesa + objeto + fita" leem como a mesma cena. **Densidade**: 30 a 40% do clipe coberto por motion (abaixo de 20% fica parado; acima de 50% o rosto some), pelo menos 1,5 s de rosto entre cenas. Escreva a tabela dos que ficaram de fora, com o motivo.

## 3. Gerar os objetos

IA de imagem entra só para objetos físicos e fotografias, nunca para vídeo e nunca para texto. Um prompt por objeto, isolado, vista de cima, luz difusa uniforme, sempre com: sem sombra projetada no fundo, sem texto, letras, números, logo ou marca, sem brilho, neon, degradê ou cara polida de IA.

- Fundo pelo maior afastamento de luminância do objeto: papel e objeto claro em cinza médio; objeto escuro em cinza claro; chroma só como último recurso (contamina a borda, que neste estilo é a matéria: fibra de papel rasgado, metal fosco). Pedir "fundo transparente" não funciona.
- Relógio e mostrador: peça sem números, só tracinhos, e desenhe os ponteiros você mesmo.

## 4. Recortar

Preenchimento a partir das bordas com tolerância escolhida por varredura (o platô em que aumentar não remove mais nada), depois a faixa da sombra, depois o fundo encapsulado (miolo de clipe de papel). Tolerância relativa ao vizinho escorre por degradê e come o interior: reprovada.

## 5. Compor

| Camada | Origem | Por quê |
|---|---|---|
| fundo, objetos, fotografias | IA de imagem | materialidade |
| todo texto | código, com a tipografia da marca | grafia garantida |
| toda anotação (círculo, seta, sublinhado, risco) | desenho procedural | precisa ser desenhável em progresso ("seta 40% desenhada") |
| sombra de contato, grão, vinheta | código | intensidade por camada |

Uma timeline por cena e quatro estados amostrados dela (início, meio, fim do último evento, saída). O estado "fim" cai depois do último evento, senão mostra texto pela metade.

## 6. Entrada, saída, transição

| Tipo | Entrada | Saída |
|---|---|---|
| cutaway (cobre o vídeo) | corte seco, herói já em voo no quadro 0 | alterne três saídas (deslizar, cortina, empurrar); corte seco sozinho lê como tranco e repetir a mesma vira tique |
| overlay (sobre o vídeo) | animada, com trajetória | volta por onde entrou, com fitas e anotações presas ao objeto |

Segure 8 a 18 quadros antes de qualquer saída; o melhor ponto de corte é o silêncio entre palavras. Continuidade honesta: o que amarra é o objeto herdado (o mesmo objeto voltando com outro estado).

## 7. Render

Montagem por sobreposição, nunca por corte e concatenação: cutaway são quadros opacos; overlay é RGBA e a imagem original nunca é reprocessada. Avalie cada quadro de saída no tempo real (sem converter cadência depois, que gera tremido). Grão borrado e "em dois" (troca a cada dois quadros): ruído por pixel a cada quadro estoura o bitrate. Verifique o master contra a fonte: duração, cadência, quadros e o hash do áudio.

## Variante "papel editorial" (vertical, tela cheia)

Papel claro com grão, uma camada técnica cinza (grade, medidas), objetos 3D em preto e branco (lupa, coluna, chave), letra condensada gigante, risco e elipse na cor de alerta da marca desenhados no tempo da fala.
- Som: whoosh com pico no quadro do corte e papel no salto; impacto grave diferente em cada palavra grande; estalos de letra alternando, um por linha, mais forte na linha grande; lápis riscando recortado no tempo do traço; sem prato; trilha mínima por baixo.
- **Com avatar ou pessoa falando**: as letras entram por cima do vídeo (brancas em fundo escuro, pretas em claro; risco e destaque sempre na cor de alerta); de repente o papel entra em tela cheia para explicar um conceito e volta; em alguns trechos vira tela dividida com o papel em cima. Meça a cabeça e posicione as letras acima sem sobrepor o rosto.

## Edição em lote

Substituição de texto que não encontra o padrão devolve o arquivo intacto, em silêncio. Depois de uma rodada de mudanças, confira por busca que cada padrão crítico entrou.

## Arquivos desta skill

- `references/motion-e-promo.md`: a régua de motion da casa (nada com cara de HTML), leis de movimento, catálogo de costuras, letra animada em números e como ler crítica vaga.
- `references/regras/texto-lettering-legenda.md`: regras de texto, lettering e legenda (R20 a R42) das regras de ouro.
- `scripts/motion_telas.py`: telas de motion clean e premium em papel off-white (bloco que se divide em placas, comparação com gráfico caindo e contador); cada tela recebe `t` e devolve o quadro 1080x1920.
- `scripts/papel_kit.py`: kit de telas de papel (papel que cai com física, animação "on twos" com boil de stop-motion, marcador que se desenha, fita adesiva, carimbo, odômetro, vídeo que vira polaroid na mesa); importa `motor`, `cenas` e `config` do motor do edit-falando (`EDIT_SKILL`, padrão `edit-falando/receitas/do-bruto-ao-mp4/receitas/edit-falando`) e roda de dentro da pasta do projeto; a fonte de marcador `Inkfree.ttf` e as Articulat CF do `motion_telas.py` não vêm com a skill (ponha em `acervo/fontes/`).

Receitas vizinhas e render: `.claude/skills/filme-de-lancamento/references/motion-e-promo-receitas.md` e `.claude/skills/filme-de-lancamento/references/motion-e-promo-render.md`.
