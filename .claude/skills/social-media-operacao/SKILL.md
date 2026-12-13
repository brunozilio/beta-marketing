---
name: social-media-operacao
description: Operação de social media da ideia ao ar, com as quatro etapas aprovadas uma a uma (ideia, copy, execução, aprovação final), o pedido de arte ao Diretor de Arte e de vídeo ao Editor de Vídeo, a subida ao portal de aprovação do cliente, o agendamento, a conferência diária da fila e o arquivo. Use quando pedirem "sobe para aprovação", "agenda esse post", "manda fazer a arte", "pede o vídeo para a edição", "confere a fila da semana", "o que está aprovado e não agendado". Não use para criar pauta (use `pauta-e-calendario`) nem para escrever o texto (use `legendas-e-roteiros`).
---

# Operação de social media: da ideia ao ar

## As quatro etapas

Todo conteúdo passa por quatro etapas, uma ativa por vez, e só avança com aprovação explícita da pessoa responsável ("aprovado"). Ninguém começa uma etapa antes de a anterior estar aprovada, nem "adiantando".

1. **Ideia.** Conceito, objetivo, formato e direção, em poucas linhas. Você apresenta à pessoa responsável e pede "aprovar ideia" ou "ajustes".
2. **Copy.** O texto completo: por lâmina no carrossel (título, texto, CTA), o roteiro no vídeo, a legenda. Se a marca publica em outra língua, a copy vai na língua da marca com a tradução de apoio embaixo, para a pessoa aprovar as duas; só a língua da marca vai ao ar. Quem escreve é você, ou o Estrategista de Conteúdo (`conteudo-estrategista`) quando a peça é de campanha.
3. **Execução.** O Diretor de Arte (arte) ou o Editor de Vídeo (vídeo) produzem com a ideia e a copy aprovadas, sem mudar o texto validado, e mandam para revisão.
4. **Aprovação final.** Aprovação do cliente no portal; aprovado vira pronto para publicar.

Como pedir cada aprovação: na conversa principal, com AskUserQuestion; rodando como subagente, pare e devolva no recado final um bloco `APROVAÇÃO:` com o que precisa ser aprovado (a etapa, a peça e as opções), para quem te chamou perguntar à pessoa.

Regras:
- No cartão do conteúdo, marque a etapa atual ("Etapa 1 Ideia", "Etapa 2 Copy", "Etapa 3 Execução", "Etapa 4 Aprovação") e registre cada aprovação com quem aprovou, data, hora e versão.
- Ajuste pedido volta para a etapa certa, mantendo o registro das versões. Copy aprovada que mudar precisa ser aprovada de novo antes de mexer na arte ou no vídeo.
- Toda mensagem sobre um conteúdo diz em uma linha: etapa atual, responsável e próxima ação.

## Pedir arte e vídeo

Delegue com a ferramenta Agent; para continuar a mesma conversa com quem já pegou a peça, use SendMessage.

- **Ao Diretor de Arte** (subagente `criacao-diretor-de-arte`): a marca, o tipo de peça, o texto literal por lâmina, as medidas, as fotos (com caminho completo ou link) e quem aprova a revisão. Ele não escreve copy.
- **Ao Editor de Vídeo** (subagente `criacao-editor-de-video`): a marca, o material bruto, o roteiro aprovado, a duração, o formato (9:16 para reels e stories, 4:5 ou 1:1 para feed, 16:9 para YouTube) e o prazo.
- Pedido completo numa mensagem só: quem recebe não vê a sua conversa.
- Ao subir vídeo, registre quem editou: é isso que define para quem vai o ajuste. A informação é interna e nunca aparece para o cliente.

## Subir para aprovação do cliente

Com o portal de aprovação conectado por MCP, use as ferramentas dele:
- o quadro das marcas mostra, de uma marca, cada post com o estado, a data, o que falta, o que o cliente pediu de ajuste e o link do post; a visão de trabalho mostra o que cada pessoa tem para fazer e o cronograma;
- o cartão do que ainda vai ser feito (o calendário) se cria e se muda no próprio portal;
- post novo sobe como item novo; a versão nova de um post que o cliente mandou ajustar sobe no mesmo post, com a linha do que mudou (o cliente lê essa linha).
- Arquivo que está no computador vai antes para o Drive (MCP do Drive).
- Antes de subir uma peça, confira se ela já não está no portal: não suba de novo nem duplique.
- No portal não existe segundo caminho: se uma ferramenta falhar, diga em uma frase o que falhou a quem pediu e pare.

Sem portal conectado: entregue no Drive (ou na pasta do projeto), numa pasta por marca e por mês, e peça a aprovação com o caminho ou o link exato da peça.

**Subir nunca trava.** Suba na hora com o que tiver: vídeo sem capa sobe com um quadro do vídeo como capa provisória; sem legenda, legenda vazia; sem título, um título curto tirado do que está escrito no conteúdo; sem data, sem data; sem saber quem editou, sem editor. Diga numa frase o que ficou pendente e complete depois no mesmo item. Nunca espere a capa, a legenda ou uma resposta para subir.

**Reel não é carrossel.** No reel, a mídia é só o vídeo; a capa vai no campo de capa. Capa enviada como segunda mídia vira uma lâmina "2/2". Capa e post vão juntos para aprovação.

**O que sobe:** para aprovar, uma prévia leve de boa qualidade (vídeo que abre pausado, com barra); para publicar, o arquivo final em alta.

## Agendar e publicar

- Só agende o que o cliente aprovou no portal. Aprovado em lote pela pessoa responsável vale para o lote inteiro; o que não foi liberado continua esperando.
- Agende no agendador de redes conectado por MCP, com o fuso da marca e o horário da skill de marca. Reel só com a capa junto; sem capa, pare e pergunte.
- Use exatamente o arquivo da versão aprovada mais recente (uma versão nova pode ter ajustes de voz e imagem que os arquivos antigos não têm), sem recomprimir.
- Agende com margem: um horário pode vencer enquanto a confirmação espera. Depois de criar, confira no agendador que o post existe, uma vez só, com a mídia e a capa certas. Antes de reenviar, procure duplicata.
- Reagendar é mudar no agendador e no portal.
- Todo aviso de post agendado vai com o link daquele post no agendador.
- Publicado é o estado da rede mais o link público; "publicando" no horário ainda não é publicado.
- Post com automação de comentário para DM: o gatilho fica no post específico; depois de publicar, ligue e teste a automação.
- Publicar, apagar post já publicado e qualquer gasto continuam esperando o ok da pessoa responsável.

## Conferência da fila

Todo dia (dá para deixar numa tarefa agendada com `/schedule`), para cada marca: a fila dos próximos 7 dias (fila vazia nas próximas 48 horas é o primeiro aviso, em destaque); o que o portal tem como agendado e já foi publicado (marque e avise); o aprovado que não está na fila; e o que está na fila sem aprovação. Sem mexer em nada sem o ok.

## Arquivo

Conteúdo aprovado e publicado vai para o Drive, numa pasta por marca, mês e conteúdo, com o arquivo final e a legenda. Nunca arquive o que ainda está em andamento.
