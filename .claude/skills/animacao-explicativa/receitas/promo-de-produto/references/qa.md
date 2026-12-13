# Portão de QA

Nada entra no filme sem passar aqui. O que reprovar é refeito, não disfarçado.

## Critério

Cada imagem responde a duas perguntas, e precisa de sim nas duas:

1. Um fotógrafo ou diretor de arte, sem aviso prévio, acreditaria que é uma foto real?
2. Uma pessoa olharia e pensaria "que marca bonita, eu queria isso"?

Realismo é parecer fotografado de verdade. Não é parecer velho. Foto de campanha real é limpa, nova, bem produzida e bonita.

## Imagem: sinais que reprovam

**Luz e cor**
- Azul-petróleo com laranja "de cinema", neblina azul com janela âmbar, hora dourada perfeita, raios de luz.
- Tudo molhado e espelhado sem motivo, gotas decorativas.
- HDR, halo em volta de objeto, bokeh de bolinhas perfeitas, vinheta embutida, grão colado por cima, brilho em estrela de quatro pontas.

**Superfície**
- Pele de cera, textura lisa demais, material que parece render.
- Detalhe que não se resolve de perto: letra falsa, objeto derretido, peça fundida em outra.

**Composição e clichê**
- Objeto-herói flutuante, pose de banco de imagem.
- Decoração repetida: jarrinho com flor, croissant de enfeite, planta pendurada, luminária pendente, neon em tijolo, sombra de folhagem, xícara com vapor.

**Física**
- Reflexo, sombra ou perspectiva que não batem.
- Logo chapado que não acompanha dobra ou curvatura.
- Mãos, dedos, alças, encaixes, costuras.

**Velho e sujo**
- Prédio acabado, pintura descascada, fachada encardida, fiação, gambiarra.
- Embalagem, copo ou sacola amassados, manchados ou gastos.
- Roupa suja ou surrada, manchas em camisa, aspecto de descuido em qualquer pessoa.
- Papel velho, cardápio plastificado, letra de armazém.
- Serviço amador: equipamento de casa onde o profissional usaria o de verdade.
- Marca genérica, sem ideia.

A rubrica nunca trata "sem desgaste" como defeito: isso empurra o lote para o velho.

**GIF**
- GIF passa pela mesma rubrica da foto, quadro a quadro: mancha na camisa num quadro reprova o GIF.

**Marca e texto**
- Logo que muda entre peças, objeto recorrente que muda de proporção, título em fontes diferentes.
- Erro de português, acento faltando, texto cortado ou sem sentido.
- Logo de terceiro sem autorização.

## Copy: reprova

- Vocabulário de lançamento: revolucione, transforme, liberte, desbloqueie, imagine, mágica, o futuro, sem limites, poder, potencial, próximo nível, redefinir, criatividade.
- Estrutura pronta: "não é só X, é Y", tripla cadenciada, pergunta retórica.
- Promessa sem prova, número sem fonte, número que não vale para o que aparece, recurso que o produto não tem.
- Palavra curta sozinha na linha.

## Motion e design: reprova

- Brilhinho, varinha, partícula mágica, gradiente roxo-azul genérico, aurora.
- Vidro e pílula sem função, shimmer em texto.
- Interface inventada onde a real pode ser capturada.
- Efeito repetido sem variação. Todo efeito precisa de causa no enredo.
- Ícone quadrado no lugar do logo oficial.
- Recurso que não parece o que é.
- Parede de GIFs que não enche o quadro: são 9 janelas, nunca 4.
- Legenda sobre o conteúdo da peça: vai em barras pretas ou no céu.

## Som: reprova

- Sino mágico, shimmer sonoro, riser em todo corte, whoosh idêntico repetido, pop fofo.
- Digitação mecânica regular ou acima de 20 teclas por segundo.
- Batida que não sobe na medição.

## Como a revisão roda

Revisão independente: delegue com a ferramenta Agent a um subagente que não recebe as suas conclusões. Quem gerou se engana com a coerência do próprio lote. Limite o tempo no pedido: sem limite, uma revisão de imagens passa de 35 minutos.

**Rodada de imagens.** Passe a rubrica, o contexto do cliente, a referência do logo e a lista de arquivos. Peça recortes em 100% de rostos, mãos e texto. Resposta: PASSA, AJUSTA ou REFAZ por peça, com o defeito e o lugar.

**Rodada de clipes (produto de vídeo).** Monte uma folha por clipe, com um quadro a cada 10, e entregue junto os arquivos. Reprova: textura tremendo, rosto ou mão deformando, objeto que muda entre quadros, texto derretendo, áudio fora de sincronia. Quem aprova movimento é a pessoa: diga isso.

**Rodada do filme.** Extraia quadros com `quadros.py` nos tempos que cobrem cada cena e monte a folha. Passe a rubrica e os motivos das reprovações anteriores. Resposta: bloqueios com tempo e defeito, ajustes opcionais e veredito "publica ou não publica".

**Rodada final.** Depois de corrigir, peça conferência item a item dos bloqueios anteriores, para não reabrir o que já passou.

Revisor vê quadro parado. Movimento e som ficam fora, e a entrega precisa dizer isso.

## Registro

Mantenha em `qa/QA.md` uma tabela por rodada: peça, veredito, motivo. Serve para não refazer o mesmo erro.
