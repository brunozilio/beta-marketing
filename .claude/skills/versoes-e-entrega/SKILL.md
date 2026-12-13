---
name: versoes-e-entrega
description: Leva o vídeo editado da versão pronta à entrega aprovada, com cópia leve de revisão, pedido de aprovação à pessoa, ajustes por minutagem como versão nova do mesmo pedido, subida ao portal de aprovação do cliente, entrega no Drive e versão nova empilhada no Frame.io sem perder comentários. Use quando o vídeo estiver pronto para revisão ou quando disserem "manda para revisão", "ajusta em 0:12", "sobe a v2 no Frame.io", "entrega o final", "sobe no portal", "manda o link do Drive". Não use para editar o vídeo (use `direcao-de-video`).
---

# Versões e entrega

## 1. Mandar para revisão

- Toda versão de vídeo passa pela revisão de uma pessoa antes de sair. Gere a cópia de revisão (H.264, até 1080 de largura, abaixo de 45 MB, pico medido e limitado a −1,5 dBTP; R94) e entregue o caminho completo dela e do final, com: o título como o time chama o vídeo, o cliente, uma ou duas linhas do que é ou do que mudou, o pedido nas palavras de quem pediu e a direção dada (ou "sem direção: mesmo look do aprovado X"), e os links (tarefa, material bruto, pasta de entrega).
- Peça a revisão: na conversa principal, com AskUserQuestion ("Segue o Reels. Aprova ou quer ajuste?"); rodando como subagente, devolva no recado final um bloco `APROVAÇÃO:` com o caminho do arquivo e o que precisa ser aprovado, para quem te chamou perguntar à pessoa.
- Para pessoas, uma frase curta, sem nome de ferramenta nem termo técnico, mais o caminho completo do arquivo. Nunca diga "pronto" sem o arquivo.

## 2. Ajustes

- As notas chegam por segundo da versão vista, com texto ou voz. Para cada nota: o tempo, as palavras da pessoa e quem resolve.
- Converta o tempo da versão vista para o tempo da montagem atual; mudou o corte, gere a tabela de-para e reescreva o que dependia dos tempos.
- Mude só o que foi pedido e o que o pedido quebrou em volta, teste com stills e gere a versão seguinte (número simples: 1, 2, 3).
- **A próxima versão continua o MESMO pedido** (mesma pasta, número seguinte), nunca um pedido novo.
- Nota ambígua ("deixa mais dinâmico"): proponha 2 ou 3 leituras numeradas e pergunte qual.
- Antes da próxima versão, rode a skill `melhoria-continua-edicao`: nota que vale para os próximos vídeos ("sempre faz assim") vira proposta de lição; grafia corrigida vai para o glossário da marca.
- Ajuste só de som não renderiza a imagem.

## 3. Aprovação do cliente e entrega

- **Aprovado pelo time** com o portal de aprovação do cliente ligado: a peça segue para o portal quando uma pessoa do time mandar subir. Vídeo vai com a capa no campo de capa, nunca como segunda mídia; capa é do agente `criacao-diretor-de-arte`.
- **Sem portal**: entregue a versão final em alta no Drive do cliente e avise na conversa com o link.
- **Nunca publique, agende ou mande ao cliente final** por conta própria: um humano decide. Antes de qualquer ação externa, confira o que já foi feito (já subiu? já existe a pasta?) para não duplicar.
- Link do Drive (pasta ou arquivo): use o MCP do Google Drive, não o navegador. Sem acesso, peça que compartilhem a pasta com a conta conectada.
- Pedido que veio de outro agente: o resultado volta para ele no recado final, com o caminho do arquivo.
- Nomes de arquivo no padrão da marca (idioma, numeração, tema; R95).

## 4. Frame.io: versão nova sem perder comentários

1. Ache a pasta do vídeo original no projeto (nunca a raiz do projeto).
2. Suba a versão nova nessa mesma pasta, com o mesmo nome se quiser (o "_v2" no nome é cosmético; o versionamento do Frame.io é independente). Espere o upload terminar e recarregue a pasta.
3. Empilhe como versão: arrastando o arquivo novo sobre o card do original na visão de lista, ou selecionando os dois e pedindo ao assistente do Frame.io para criar a pilha de versões (leia o que ele vai fazer antes de permitir).
4. Confira: um card com "V2", a data mais nova, tocando; os comentários do original continuam na V1. O status do original (aprovado, agendado) pode não passar para a V2: avise quem marcou.
5. Só depois apague uma cópia antiga solta, se houver (ela fica um tempo na lixeira). Navegador compartilhado: faça esses passos quando nenhum outro trabalho estiver usando o mesmo navegador.

Passo a passo detalhado no navegador: `receitas/versoes-empilhadas.md`.

## 5. Depois de aprovado

- Guarde a versão aprovada na pasta de entregas do pedido, sem apagar nada do pedido.
- Estilo novo aprovado entra na biblioteca de estilos (GIF numerado de ~6 s, amostra, receita).
- Registre no registro do pedido o que foi entregue, onde e o que ficou pendente.
- Relatório curto: o que entrou, o que mudou, o que não foi verificado (som, movimento) e créditos gastos, se houve.

## Arquivos desta skill

- `receitas/fluxo-da-tarefa.md`: do pedido à entrega aprovada (receber, trabalhar, conferir, entregar e aprovar)
- `receitas/versoes-empilhadas.md`: subir a versão corrigida ao Frame.io e empilhar como V2 sem perder comentários
- `references/capas-e-thumbnails.md`: formatos de capa e thumbnail, capas já aprovadas e como subir reel com capa no portal
- `references/fluxo-de-trabalho.md`: quem pede e quem decide, etapas por cliente, revisão, ajuste, aprovação e postagem
- `references/erros-que-nao-voltam.md`: erros numerados com a regra que os evita e a checagem de QA
- `references/regras/qa-e-entrega.md`: detalhe das regras de QA e entrega (R87 a R100)
- `references/regras/fluxo-aprovacao-comunicacao.md`: detalhe das regras de fluxo, aprovação e comunicação (R101 a R116)
- `scripts/folha.sh`: `folha.sh NN [n_quadros]`, QA de texto e folha de stills espalhados
- `scripts/stills.sh`: `stills.sh NN SAIDA t1 t2 ...`, folha com os quadros pedidos (4 por linha)
- `scripts/qa_boca.py`: confere, a cada 2 quadros, que nenhum letreiro encosta na boca e no queixo (com a câmera virtual)
- `scripts/qa_texto.py`: confere em todos os quadros que cada texto está inteiro na tela (margem 24 px) e fora do rosto
- `scripts/qa_texto_fala.py`: confere que cada letreiro entra quando a primeira palavra dele é falada (±0,6 s)
- `scripts/revisar_texto.py`: monta o roteiro do projeto e aponta problemas de texto
