# Capas de reels e thumbnails

Capa e thumbnail são do design (o agente `criacao-diretor-de-arte` faz toda peça de design), mas o editor precisa saber o que foi aprovado
para entregar o quadro certo, conferir a capa da sua peça e não repetir erro. Quando o pedido for "faz a capa", confirme
com a pessoa se fica com o editor ou com o `criacao-diretor-de-arte`.

## 1. Formatos

- **Capa de Reels e Story**: 1080x1920; conteúdo entre y 250 e y 1670, laterais de 90 px, texto mínimo de 34 px; na
  Story, texto no terço do meio, nada importante nas faixas de interface. O Reels ainda mostra a capa recortada em 4:5
  no perfil: o título fica no 4:5 central com folga (60 px na capa aprovada).
- **Thumbnail do YouTube**: 1280x720; canto inferior direito livre (duração); 0 a 4 palavras enormes; uma ideia focal;
  miniatura e título se completam, não repetem; legível a 168x94 e em preto e branco.
- **Thumbnail de react** (padrão aceito): 1080x1350, tela dividida com quadros REAIS dos dois vídeos (conteúdo em cima,
  apresentador embaixo), sem recortar nem reposicionar; apresentador olhando para a lente, boca fechada e relaxada (nada de
  morder o lábio), com 3 a 5 candidatos comparados lado a lado; realce na ferramenta de geração só da nitidez do olhar e da expressão;
  cartão de vidro com título de 1 a 2 linhas e acentos de cor; logo num canto sem cobrir rosto; nenhuma legenda ou
  grafismo do vídeo atrás do cartão; correção de cor só na pele e documentada. Nunca gerar fundo nem quadro sintético.
- **Still de capa** exportado do vídeo: sempre limpo (sem texto, legenda, logo ou perfil), em PNG sem perda tirado com
  ffmpeg do próprio vídeo aprovado (os JPG do editor não têm mais resolução); nome `<cliente>_<peca>_capa_<segundo>s.png`.

## 2. O que já foi aprovado

- **Capa com história (Fontes)**: quadro do PRÓPRIO vídeo aprovado, sem
  espelhar; título = a frase escrita no fim do vídeo, nada inventado; Gotham Book 50 px espaçada + Gotham Black 116 px com
  degradê pêssego `#f2a774` → `#fff2e8`; véu preto na base; logo colorida sem fundo de 176 px; tudo no 4:5 central com 60
  px de folga. Com a família fica mais forte que só a casa.
- **Capa de imóvel com gente (exemplo)**: quadro com gente à mesa sob o lustre + a frase final do vídeo como
  título ("HAPPY" fina + "" em script), foto cheia, título no alto num ponto calmo da cena, sem endereço.
- **Casa em cinematográfico (exemplo)**: não repetir o formato da capa anterior da mesma casa (a fachada já estava em
  três); quadro da sala ao entardecer; texto literal da legenda aprovada (" ROAD / BUILT WITH / intention");
  título entre o lustre e o sofá; foto cheia. Molde do arco aprovado: vidro creme, monograma LXR, Poppins ExtraLight +
  fonte de destaque prata, endereço espaçado, logo. Outra capa aprovada: foto melhorada na ferramenta de geração (luz de fim de tarde, sem
  textura de IA), foto cheia, véu leve, "Luxury" em fonte de destaque grande + "BEGINS HERE" fina, endereço espaçado, logo
  pequeno.
- **Série de capas de imóvel**: céu, desenho diferente em cada capa; Montserrat em painel de vidro escuro sobre o chão; terceira linha em laranja; logo
  colorida sem fundo embaixo.
- **Padrão de capa da casa**: foto inteira, título em fonte bonita e maior, subtítulo em caixa alta menor (como
  "NO ASSEMBLY LINE"), destaque na mesma fonte de "NO SHORTCUTS".
- **Regra de cliente (exemplo)**: capa sobre degradê chapado é "cara de HTML": fundo de imagem com textura real (pedra, papel, luz) e
  objeto pousado com sombra.

## 3. Regras de capa e thumbnail

- **Texto da foto lê certo, mas a imagem nunca é espelhada** ("parece que é outra casa", disse o cliente; letra invertida é
  erro): desespelhar só as letras da placa ou da bandeira.
- **Uma revisão por vídeo**: cada reel tem a própria revisão de capa com o nome do vídeo e a própria legenda; nunca a capa
  de um vídeo na revisão de outro (vai parar no item errado do portal). As palavras de quem aprova (o cliente e os responsáveis da agência) valem
  mais que o plano repassado por outro agente.
- **Antes da capa**, conferir por sha256 que o vídeo é a versão aprovada; se o vídeo for refeito, conferir se o quadro da
  capa ainda existe. Os vídeos do Editor de Vídeo ficam na pasta do pedido.
- **Foto, render, casa, produto e pessoa do cliente nunca são redesenhados** pela IA (se ela mexer, recolar o original
  por código); rosto real em thumb = quadro REAL + design montado; sem travessão; sem ícone de brilho; logo nunca dentro
  de selo ou caixa; texto termina acima de 86% da altura; não repetir no slide o que o rodapé já mostra.
- **Assets de imagem** (sticker, objeto, textura): Meta Muse Images 1.0 pela ferramenta de geração conectada por MCP (10
  créditos em 2K); GPT Image só
  quando a pessoa pedir ou a peça tiver muito texto e o Muse falhar. Capa, story e thumbnail podem sair como "lâmina inteira
  por IA" (GPT Image 2.5) com o brand system do cliente, rodapé fixo por código e revisor crítico até nota 9; teto de 250
  créditos por capa ou thumb, cotado antes. Método de design: skill `direcao-de-arte`.
- **Capa da pausa nos cortes de live**: sem foto do falante, com título central estilizado (receita
  `cortes-de-live`); imagem parada nunca congelada seca.

## 4. Subir capa e reel no portal

- Reel não é carrossel: no portal vai só o vídeo como mídia e a capa no campo de capa (`--capa`), nunca como segunda mídia
  (senão aparece "2/2" como se fosse arte). A ferramenta do portal recusa reel com mais de um arquivo.
- Vídeo para aprovação vai leve; no agendamento vai sempre o original em alta. HEVC vira H.264 (CRF 18, faststart, áudio
  copiado) antes do portal, que não gera reprodução de HEVC. O reel sobe com `--editor` (sony), senão fica
  "missing: editor". Ajuste do cliente troca no MESMO item, nunca cria outro; listar os itens do cliente antes de subir para
  não duplicar.
- **Legenda por cliente**: há cliente só em inglês com hashtags (nunca a tradução); Fontes só em português.
- **A entrega vai na mensagem FINAL** com o caminho completo do arquivo e "Aprova ou quer ajuste?" (R113); versão feita
  por um subagente volta no recado final dele, com o caminho, para quem chamou entregar à pessoa.
