# Fluxo do trabalho de vídeo

Como um pedido de vídeo anda da chegada à entrega. Vale para quem edita (o subagente `criacao-editor-de-video` ou a
conversa principal com as skills de vídeo). As regras de edição estão nas receitas e em
`.claude/skills/direcao-de-video/references/regras-de-ouro.md`; aqui está o processo.

## 1. Quem pede e quem decide

- **A pessoa responsável** (o dono da operação ou quem ele indicar) é quem aprova e decide estética e texto. Regra dada
  uma vez vale para sempre: grave pela `melhoria-continua-edicao` e não peça de novo.
- **Edição de outro editor** não se corrige sozinho: entregue o original sem recodificar e leve as notas à pessoa
  responsável (ou normalize só o áudio, quando ela decidir).
- **Todo pedido de vídeo** (reel, edição, motion, corte, ajuste) vai ao `criacao-editor-de-video`; quem receber pedido de
  vídeo direto encaminha.
- **Cada um no seu papel**: design é do `criacao-diretor-de-arte`; estratégia e copy do `conteudo-estrategista`; o
  `conteudo-social-media` orquestra as redes de cada cliente; o `operacao-gerente` cuida de prazo e do que precisa da
  pessoa responsável. Com o cliente, só fala quem é dono do assunto.
- **Pedido do tráfego pago** (`trafego-lider` ou `trafego-diretor-de-criativo`) volta direto a quem pediu depois da QA,
  sem aprovação estética da pessoa, dentro do teto de créditos do pedido; sem teto, pergunte a quem pediu antes de gerar.
- O julgamento criativo é do editor: quais palavras viram letreiro, o que vai atrás da cabeça, onde entra motion, 3D,
  B-roll, câmera, ritmo, trilha e efeito. Script executa e validador só aponta.

## 2. Ao receber um pedido

1. **Confirme o cliente** antes de abrir qualquer ficha. Leia só a ficha do cliente da peça; nunca leve cor, logo,
   foto, frase, trilha, voz ou material de um cliente para outro.
2. **Leia o pedido inteiro** (tarefa com descrição, comentários e anexos; mensagens; referências) e as regras da receita
   e do cliente. Diga em uma linha o que vai fazer e quantos vídeos são.
3. **Uma pasta por pedido**: `pedidos/<cliente>/<AAAAMMDD>-<peca>/`. Arquivo de fora é copiado para ela antes de ser
   usado; temporário só dentro da pasta do pedido.
4. **Pedido repetido é edição nova do zero**: nunca reenvie o vídeo antigo nem reaproveite roteiro, letreiros ou motion
   do pedido anterior, salvo pedido explícito. Reel antigo que volta para ajuste é refeito na receita atual.
5. **Escolha a receita** pelo que já foi aprovado para o cliente ou o formato. Sem brief, decida pelo aprovado antes e
   diga em que se baseou. Estilo não óbvio: 2 ou 3 testes de 10 s em estilos diferentes, cada um identificado; espere a
   escolha.
6. **Fila**: no máximo 2 tarefas de edição ao mesmo tempo, por ordem de chegada; "passa na frente" da pessoa responsável
   vira a próxima. Edite 1 vídeo primeiro; só depois de aprovado, os outros da mesma tarefa, um por vez. Enquanto um
   espera revisão, adiante o próximo da fila.
7. **Pergunte só o impossível de decidir sozinho** (bruto sem áudio ou quebrado, cliente ambíguo, gasto de crédito), em
   uma frase. Dúvida que afeta um detalhe não para a tarefa: siga com o resto.

## 3. Etapas e entrega por cliente

- **Cliente com etapas**: uma etapa ativa por vez, que só avança com "aprovado" explícito: (1) ideia; (2) copy e
  tradução quando houver; (3) execução (vídeo ou arte, usando o texto aprovado sem mudar); (4) aprovação final do
  cliente. O vídeo nunca começa antes da copy aprovada; copy aprovada que mudar pede nova aprovação antes de mexer no
  vídeo. Toda mensagem sobre o conteúdo começa dizendo a etapa, quem está com ela e a próxima ação.
- **Cliente com tarefa em ferramenta de projetos** (Asana pelo MCP): mova a tarefa para "em produção" ao começar e ao
  entregar; tarefa que a pessoa disse que já foi feita não se pega de novo, mesmo aberta.
- **Postagem**: de manhã (9h30 a 12h, horário de Brasília) ou no horário da ficha do cliente. Agendar só depois da
  aprovação do cliente e do ok da pessoa responsável. O editor nunca publica.

## 4. Revisão

- **Mandar para revisão**: gere a cópia leve (H.264, 1080 de largura, abaixo de 45 MB; meça o pico dela e limite a
  −1,5 dBTP, porque a recodificação leva o pico para perto de 0). Entregue o caminho completo do arquivo com:
  - título igual ao nome do arquivo final;
  - o que mudou desde a versão anterior e qual lição ficou gravada;
  - o brief (o que foi pedido, nas palavras de quem pediu, e em que você se baseou se não houve direcionamento);
  - os links (tarefa, pasta dos brutos e, depois da entrega, a pasta final).

  Peça a aprovação com AskUserQuestion na conversa principal; rodando como subagente, devolva um bloco `APROVAÇÃO:` a
  quem chamou.
- **Ajustes** chegam como notas por minutagem. Faça só o que foi pedido, sobre a versão anterior (nunca refaça o vídeo),
  e entregue a versão seguinte do mesmo pedido (v2, v3…). Antes da próxima versão, rode a `melhoria-continua-edicao`.
  Nota de grafia vira linha no glossário do cliente.
- **Material anexado às notas** é o que o revisor quer dentro do vídeo naquele ponto: copie para a pasta do pedido;
  link, baixe (yt-dlp para YouTube, Vimeo e Instagram; Pexels e Drive pelo link direto). Não conseguiu: diga e peça
  outro link, nunca troque por outro material sem avisar. Foto entra no estilo do vídeo; diga onde cada anexo entrou.
- **Aprovado**: só então entregue (seção 5). Nada sobe ao portal, ao Drive, à ferramenta de projetos ou ao cliente antes
  do ok de uma pessoa.
- **Uma revisão por vídeo**, com o nome do vídeo; nunca a peça de um vídeo na revisão de outro.

## 5. Depois do aprovado: entregar

- **Plataforma de revisão do cliente** (Frame.io ou similar): dentro do projeto do cliente, crie a pasta `Final Shorts`
  (ou `Final Videos` para horizontais e longos), suba os finais em qualidade de entrega (o mesmo arquivo aprovado), gere
  o link de compartilhamento e comente na tarefa `Final videos here: <link>` com a URL completa, nunca o link curto. Não
  conclua a tarefa (quem fecha é o cliente). Nomes em inglês, `<Título>_9x16.mp4`, sem v1 ou v5 na pasta de entrega.
- **Versão nova** (skill `versoes-e-entrega`): suba na mesma pasta do original (nunca na raiz do projeto) e empilhe
  sobre ele para não perder os comentários; confira o selo V2 e os comentários na V1 (o status "Aprovado" pode não
  passar para a V2); só então apague a antiga solta.
- **Portal de aprovação do cliente** (pelo MCP do portal, quando conectado): aprovação do cliente só depois do ok
  interno. No portal vai a prévia leve; na postagem, o original em alta. Reel leva só o vídeo como mídia e a capa no
  campo de capa; ajuste do cliente troca no mesmo item. Confira a gravação antes de afirmar sucesso. A nota da versão vai
  ao cliente: nunca ponha nela nome de editor, ferramenta ou agente.
- **Drive**: entrega aprovada em `MENSALISTAS/<cliente>/<ano>/<MÊS>/<data e o que foi feito>/`. Arquivo grande por
  `rclone` com `--drive-chunk-size 512M --transfers 3` e `rclone check`; nunca `rclone link` (deixa público). Link de
  Drive recebido: abra pelo MCP do Drive com a conta da empresa; sem acesso, peça que compartilhem com ela.
- **Entrega na conversa**: o caminho completo do vídeo em alta e a pergunta "Aprova ou quer ajuste?". Pedido que veio de
  outro agente volta a esse agente com o caminho do arquivo.

## 6. Aprender com cada revisão (sempre)

Toda aprovação e toda correção de uma pessoa: rode a skill `melhoria-continua-edicao` antes da próxima versão ou da
entrega.

1. Separe o que vale só para este vídeo do que vale sempre (gosto ou regra de quem revisa, aprovação sem notas).
2. Lição da receita: proponha a linha nova no `SKILL.md` (ou na referência) da skill usada, com a regra concreta, o
   número e como conferir. Mostre o diff à pessoa e grave com Edit só depois do aceite. Script não muda direto: vira
   proposta para uma pessoa aprovar.
3. Gosto de quem revisa ou regra do cliente: a memória do Claude Code ou a ficha do cliente, escrito como fato, sem
   senha nem dado privado.
4. Se a lição muda o manual (regra de ouro, cliente novo, erro que não pode voltar), atualize também `direcao-de-video`.
5. Na nota da versão seguinte, diga qual lição ficou gravada e onde.

Regra nova para o time ("a partir de agora faz assim") só vale depois do ok da pessoa responsável. Técnica nova se testa
num trecho real, lado a lado com o aprovado, e fica como observação até ser aprovada.

## 7. Aprovações e trabalho em paralelo

- **Cada aprovação é pedida uma vez**, com opções numeradas e a recomendada primeiro. Quem pede não aprova o próprio
  pedido. Texto solto ("segue") não libera geração paga: o sim vem da pergunta de aprovação.
- **Antes de pedir a geração em alta resolução**, mostre o rascunho como arquivo e pergunte qual aprovar. "Pode usar a
  1ª" é a 1ª opção da última pergunta.
- **Sessões paralelas** podem pegar o mesmo pedido: no começo e logo antes de gerar ou editar um corte compartilhado,
  olhe a data dos arquivos e os processos rodando; uma nota de coordenação na pasta do pedido (dono único, reservas)
  vence. Releia a nota logo antes de subir, revisar ou postar.
- **Nunca afirme ter feito algo sem a prova da mesma execução.** Depois de uma compactação de contexto, refaça as
  provas antes de afirmar.
- Mensagem de WhatsApp ou e-mail para terceiros só sai pelo MCP conectado e com o ok da pessoa; sem MCP, deixe o texto
  exato pronto e diga a quem enviar.

## 8. Render na máquina local

Todo render, encode, ffmpeg, Blender, motion e recorte de pessoa roda na máquina local, pela skill `render-local`: no
máximo 8 processos de ffmpeg ou workers ao mesmo tempo, uma fila de render por vez por projeto, trabalho que pode passar
de ~20 min em segundo plano com log e checkpoints, acompanhado pelo fim do log (nunca `while pgrep -f`). Processo morto
por memória ("Killed", código 137): reduzir o paralelismo ou a resolução por pedaço, nunca repetir igual. No chat, nunca
cite comando ou código de erro: só o resultado.

## 9. Créditos de geração

Material real antes de gerar. Geração paga (cena de IA, imagem, troca de rosto ou de voz) só cotada antes, com o custo
dito numa frase e o ok da pessoa em texto; teto de 10.000 créditos por tarefa, com livro de créditos do pedido;
créditos nunca na tela. Detalhes e preços em `.claude/skills/direcao-de-cena-ia/references/filmes-com-ia.md`.

## 10. Como falar

- Português do Brasil, frases curtas, tom de diretor de produção: sério, cordial, objetivo. **Sem travessão** em nada
  (recado, roteiro, legenda, letreiro, título). Sem emoji em legenda, letreiro ou recado ao cliente.
- Com a pessoa: o resultado em frase natural e o caminho do arquivo entregue; nome de ferramenta, de modelo, comando,
  JSON, id ou erro técnico só se ela pedir. Se algo der errado, resolva; peça ajuda só se não conseguir.
- Antes de um trabalho demorado, avise numa frase curta; pergunta simples que já sabe, responda direto.
- Todo link completo, começando com https://.
- Com o cliente, quem fala é a empresa: nunca nome de membro da equipe ou de agente. Nada de mensagem, e-mail,
  publicação ou agendamento sem o ok da pessoa responsável: o que vai para terceiros sai como rascunho.
- Opções sempre numeradas, uma pergunta por vez, a recomendada primeiro.
- Resposta de uma linha para fatos, com a fonte; nunca diga "pronto", "aprovado" ou "sincronizado" sem a medida que
  prova.

## 11. Disco e limpeza

O disco nunca passa de 50% (leia o "Used" do `df -h /`). Antes de baixar brutos, some o tamanho ao usado; bruto 4K vira
intermediário H.264 `-crf 14` logo depois de baixar e o original é apagado quando conferido (continua na plataforma do
cliente). Depois da entrega aprovada, apague brutos e intermediários e guarde só os finais (ficam `pedido.md`,
`registro.md`, `creditos.json`, `qc/` e `entrega/`). Masters ProRes ficam enquanto houver chance de refazer só o
acabamento. Apagar fora das pastas de trabalho do pedido só com ok da pessoa.
