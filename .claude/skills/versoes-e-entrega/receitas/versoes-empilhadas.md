# Versão empilhada no Frame.io

Sobe ao Frame.io a versão corrigida de um vídeo como V2 empilhada sobre o original, mantendo todos os comentários da
versão anterior.

## Quando usar

Depois de uma correção, quando a pessoa ou o cliente pedem a versão nova e querem manter visíveis as notas do original.

## Passo a passo

1. Pegue com a pessoa o link do projeto no Frame.io.
2. Abra o Frame.io no navegador (Claude in Chrome) e entre na conta.
3. Vá ao projeto e depois à **pasta** onde está o vídeo original. Nunca suba na raiz do projeto. (Na área de conteúdo, um
   clique numa pasta só a seleciona: aperte Enter para abrir.)
4. Suba a versão nova nessa mesma pasta (botão Upload Asset da barra de conteúdo). O mesmo nome de arquivo serve.
5. Espere o upload terminar (o painel Uploads mostra "Uploaded") e recarregue a pasta para o arquivo novo aparecer.
6. Empilhe. Dois jeitos:
   - **Sem arrastar (funciona no navegador controlado pelo agente):** marque as caixas dos DOIS arquivos (original e novo),
     abra o painel AI Assistant à direita ("What should we do with these assets?") e escreva:
     `Create a version stack from these 2 selected files: the <date> file as version 1 and the <date> file as version 2 (current).`
     Ele prepara "Create version stack" e pede Allow/Deny: leia o texto preparado e clique em Allow. O menu "More…" de
     seleção em lote não tem opção de pilha, e o menu do arquivo e o visualizador não têm "upload new version".
   - **À mão:** na visão de lista da pasta, arraste o arquivo novo e solte sobre o card do original ("Solte para adicionar
     versão"). O Frame.io cria a versão 2.
7. Confira: recarregue a pasta. Um card com o selo "V2", a data mais nova, tocando; os comentários do original continuam na
   V1.

## Armadilhas

- **Subir na raiz:** subir na raiz do projeto em vez da pasta do vídeo quebra o empilhamento. Sempre na mesma pasta do
  original.
- **Arrastar na visão de cards:** arrastar e soltar não funciona na visão principal de cards do projeto. Use a visão de
  lista da pasta.
- **Status perdido:** o status do original ("Approved", "Scheduled") pode não passar para a V2. Avise quem marcou;
  reaplique só se pedirem.
- **`_v2` no nome é cosmético:** o versionamento do Frame.io não depende do nome do arquivo.
- **Conector do Frame.io que recusa com "not linked to an Adobe ID":** use o navegador.
- **Navegador compartilhado:** se outro trabalho usa o mesmo navegador ao mesmo tempo, as páginas pulam; faça estes passos
  quando nenhum outro trabalho estiver no navegador.

## Conferência

Depois de recarregar: o card mostra V2; a versão original toca e mantém todos os comentários; a V2 toca sem erro.
