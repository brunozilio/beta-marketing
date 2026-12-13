# Regras: texto, lettering e legenda (R20 a R42)

Parte das regras de ouro (`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Receita e ficha do cliente
mandam quando dizem outra coisa; conflitos em `.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`.

---

**R20. Nenhum texto ou ícone na frente da boca, nenhum.**
Proteger o rosto inteiro (testa até abaixo do queixo, mais margem) durante todo o tempo do elemento, já com a câmera
virtual (zoom, punch). Se encosta, empurrar para baixo do queixo; se não cabe até a zona segura, reduzir o corpo ou ir
para o lado. Nada cruza os olhos. Nome e cargo (lower third) são a única coisa abaixo da boca, e nunca cobrem a boca.

**R21. Zona segura do vertical 1080×1920.**
Padrão da casa: texto principal entre y 240 e 1340 (preferir do centro para cima), legenda até y 1480, nada acima de 240
nem abaixo de 1480, exceto nome e cargo (faixa 1370 a 1565). Verticais de cliente com interface de rede à direita (exemplo): topo 250, esquerda 70, direita até
x 1025 entre y 250 e 1110 e até x 887 entre 1110 e 1500 (coluna de curtir e comentar), base 1500; texto centralizado
abaixo de y 1110 fica com o centro em x 478. Look de motion: nada nos 25% de baixo, 110 px das laterais,
blocos até 55% da largura. A ficha do cliente manda quando fixa outra altura (legenda no peito em y 1640). Imagem e
recorte podem passar da zona; texto não.

**R22. Nunca palavra solta.**
Nenhuma linha com uma única palavra de até 4 letras (I, a, the, to, or, and, my, that, so, e, de, com…) e nenhum
letreiro inteiro de uma palavra curta ("are", "So.", "."). Ela junta com a linha vizinha, vira prefixo da palavra-chave
na mesma linha ("to circumvent") ou sai do letreiro se for só conector. Quebra automática nunca isola palavra curta;
chave de duas palavras com uma curta não quebra. Exceção: termo-chave grande e colorido sozinho de propósito. Checagem
automática ANTES do render; só renderiza com zero.

**R23. Letreiro é exatamente o que a pessoa fala.**
Sem pular nem trocar palavra, na ordem e no tempo da fala: cada cena traz TODAS as palavras faladas nela (só saem gaguejo
e falso começo). Trecho duvidoso se confirma em 2 transcrições. Quando o falante erra a gramática, a legenda pode limpar.

**R24. Grafia conferida na fonte oficial.**
Nome e cargo do site do cliente; marca como o cliente escreve ("Adaptiv", sem "e"); placa de nome como o cliente pede.
Grafia corrigida pela pessoa vira linha no glossário do cliente com "(data)". Palavra errada na tela reprova.

**R25. Tempo do letreiro por alinhamento forçado.**
Tempo de cada palavra pelo MMS_FA sobre o texto da transcrição, na voz final, nunca pelos tempos do Whisper ou do Scribe
(adiantam até 0,7 s). Legenda e linha pequena entram no início exato da palavra; palavra forte e bloco, 1 a 5 quadros
antes da sílaba; nada aparece antes de ser dito; stagger por palavra no tempo da fala, nunca em intervalo fixo. O MMS_FA
também erra: as bordas de corte seguem a forma de onda e o letreiro se confere.

**R26. Tempo de leitura.**
"Lettering muito rápido" é o que mais incomoda a pessoa. Letreiro não troca no lugar nem some logo depois da última
palavra: a última palavra fica pelo menos 0,45 a 0,5 s parada antes de a câmera ir; lower third pelo menos 3,6 s; régua de
2 palavras por segundo (até 20 caracteres por segundo) e última frase do vídeo com 2 s ou mais. Legenda e gráfico terminam
quando a frase termina.

**R27. Texto só aparece depois que a câmera chega nele.**
Nada de letreiro durante pan nem cortado na borda. Letreiro que atravessa um corte termina no corte ou fica preso à tela
(não pula com a câmera); quando o lockup passa de um corte, a troca de lado vai para o corte e o lockup acaba ali.

**R28. Encaixe tipográfico.**
Todo texto de 2 a 5 linhas é uma caixa: linhas da mesma largura, entrelinha óptica apertada, palavras conectadas como
lockup de logotipo. As chaves de uma frase ganham o mesmo tamanho fechando a largura do bloco; tail curto (até 2 palavras)
vai na mesma linha e baseline da chave, em serifa. Linhas curtas de 1 a 2 palavras. Nunca legenda solta com tamanhos
aleatórios; nunca tudo do mesmo tamanho.

**R29. Termo-chave em bold ou serifa, e é a maior linha.**
Seguro de vida, Benefício em Vida, policy, morte, câncer, dinheiro, família, nomes: bold ou serifa, nunca light; light só
nas ligações; apoio até 0,80 a 0,85 da chave. O destaque vai na palavra de SENTIDO ("Most people", "they go to retire"),
nunca em conector ("for", "and", "the").

**R30. Produto e termo do cliente inteiros, numa linha.**
"Benefício em Vida" / "Living Benefit": singular, B e V (L e B) maiúsculos, grande, inteiro numa linha, nunca quebrado nem
no bloco lateral. Termo-produto entra inteiro, no mesmo bloco e na mesma animação; procurar todas as ocorrências depois da
transcrição.

**R31. Sem travessão nem meia-risca, sem emoji.**
Em nada que vai para a tela, legenda, título, roteiro ou chat. Fala interrompida vira só a frase limpa. Use vírgula,
dois-pontos, ponto ou parênteses.

**R32. Um tratamento por frase, variando ao longo do vídeo.**
Ou letreiro destacado ou legenda, nunca destaque completado por legenda. Tratamento novo a cada 5 s no máximo; dois
tratamentos nunca no mesmo lugar ao mesmo tempo. No edit falando, texto do começo ao fim (nenhum trecho de mais de 2,5 s
sem texto fora das telas cheias). Régua de densidade do edit falando: 117 entradas em 119 s, cerca de uma por segundo.

**R33. Frase longa, lista e enumeração.**
Frase longa vira 2 a 3 linhas equilibradas em corpo grande, nunca uma linha comprida e pequena nem de borda a borda
(pilha até 760 px). Lista falada: um item por linha, bold, entrando um a um. Enumeração emocional: um lettering só que se
monta palavra a palavra.

**R34. Cor do texto.**
Nunca colorir letra a letra. Texto é cor sólida ou degradê contínuo na frase inteira; palavra de acento inteira na cor da
marca pode. Degradê só entre cores vizinhas (matiz até 50°, ou neutro claro esquentando), nunca entre complementares
(azul e laranja); degradê de marca só o da marca.

**R35. Tipografia.**
Sans + acento em serifa itálica na mesma baseline, nunca só serifa; números na sans, na cor de acento. Tracking negativo
nos pesos grandes: bold −0,040 em, medium −0,028, light itálico −0,018, serifa itálica −0,012. Fonte do sistema nunca;
fonte da ficha do cliente ou do motor da receita (padrão do edit falando: Inter Tight + Instrument Serif itálica
champanhe `#F2D6A0`).

**R36. A fonte não muda entre versões.**
Ajuste nunca troca a fonte do texto principal. No motion, exportar `motion_FONT_DIRS` no build E no render e
ler as linhas `FONT fallback`: o fallback para outra serifa é esperado; cair numa fonte sem serifa é erro.

**R37. Legibilidade sem penumbra escura.**
Halo na cor da própria letra em 2 camadas (interna 3% do corpo a 65%, externa 32% a 26%), nunca sombra escura atrás.
Texto atrás da pessoa: por cima dela só o contorno fino de ~1 px na saída 1080×1920, 85%, sem glow (contorno de 4 px com
brilho fica grosso demais). Exceção: branco sobre céu claro (estilo CAU da skill `motion-premium-kinetic-type`) precisa de sombra e halo
escuro largo para ler. Palavra azul do look Lee: sombra navy fraquíssima, nunca drop shadow exagerado.

**R38. Texto sobre B-roll e legenda sempre legíveis.**
Nunca em cima de rosto do B-roll (usar a posição de cima). Branco sobre B-roll claro não lê: escolher plano escuro ou
trocar o clipe. Legenda nunca mascarada atrás de microfone ou objeto; drop shadow quando
a cor de destaque não lê; trocar o ângulo só depois que a legenda termina; lower third nunca aparecendo atrás do blur.

**R39. Com legenda embaixo, em cima é imagem.**
A metade de cima mostra o assunto (gráfico, tela real, objeto, motion), nunca repete a frase da legenda; no máximo um
rótulo de 1 a 2 palavras ou um número.

**R40. Legenda corrida.**
Blocos de 1 a 3 palavras quebrando na pontuação; nunca termina em artigo, preposição ou número solto; nunca atravessa
corte; segue o que a pessoa fala, não o roteiro; some quando entra letreiro grande; nunca texto em cima e embaixo ao mesmo
tempo. Todo número falado vira algarismo digitado (100 ms por caractere, tecla real de teclado), com o símbolo colado
("100%", "R$50").

**R41. Referência "igual" se traça; nada de fonte parecida.**
Quando o cliente manda imagem de lettering e pede igual, vetorizar e modelar a partir dela. Com referência de degradê,
copiar só o degradê, nunca a fonte da imagem.

**R42. Nada inventado na tela.**
Só o que a pessoa falou ou o cliente aprovou por escrito: nenhum dado, número, frase, nome ou promessa a mais. Número só
real (de terceiro, com "Fonte:" na tela). Texto do cliente é literal: não reescrever nem corrigir sem ok. Copy aprovada
não muda sem nova aprovação. Nunca pôr a ideia ou o nome do criador de referência na legenda ou na tela.
