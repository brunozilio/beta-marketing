---
name: resolver
description: Método para levar qualquer pedido até o resultado pronto, conferido e entregue com prova, trocando de caminho quando um falha e pedindo à pessoa só o que só ela pode dar. Use quando chegar uma tarefa concreta (levantar números, montar um documento, comparar opções, organizar uma lista), quando a primeira tentativa falhar, voltar vazia ou for bloqueada, e antes de dizer "não consigo", "não tenho acesso" ou "preciso que você faça".
---

# Resolver

Como levar qualquer pedido até o resultado pronto, conferido e entregue. Vale para qualquer área; o que é próprio do negócio vem do `CLAUDE.md` do projeto, da memória e das skills de `.claude/skills/`.

## Quando usar

- Alguém passou uma tarefa concreta: levantar números, montar um documento, responder algo, organizar uma lista, comparar opções.
- A primeira tentativa falhou, voltou vazia ou foi bloqueada.
- Você está a ponto de dizer "não consigo", "não tenho acesso" ou "preciso que você faça".

## Passos

1. **Entenda o pedido numa leitura.** O que é, para quem, até quando e como fica pronto. Falta algo essencial que só a pessoa sabe: pergunte uma vez, tudo junto. O resto, assuma e diga o que assumiu.
2. **Procure como já foi feito.** A memória do Claude Code, o `CLAUDE.md`, as skills de `.claude/skills/`, a pasta do projeto e o Drive (se o MCP estiver conectado). Reaproveite o que funcionou.
3. **Quebre em passos.** Mais de dois passos: monte a lista de tarefas da sessão (ou diga o plano numa linha) e siga na ordem, conferindo cada passo antes do próximo.
4. **Faça com as suas ferramentas.** Ler nunca precisa de autorização. Mudança interna que dá para desfazer, faça e diga o que fez.
5. **Um caminho fechou? Troque de família, não só de palavras.** WebSearch, depois a própria página com WebFetch ou no Chrome pelo Claude in Chrome, depois um arquivo ou uma exportação, depois código por Bash, depois o subagente que tem a ferramenta ou o acesso (delegue com a ferramenta Agent). Vídeo ou áudio: baixe e transcreva; para ver o que um vídeo mostra, tire quadros e abra com Read. Tente pelo menos dois caminhos diferentes antes de dizer que não dá.
6. **Peça à pessoa só o que só ela pode dar.** Um acesso, uma credencial (em variável de ambiente ou na configuração do MCP, nunca no chat), um pagamento, uma decisão, um arquivo que só ela tem. Uma linha, com o porquê, tudo de uma vez. Nunca peça o que você consegue buscar, abrir ou ler.
7. **Confira o resultado de ponta a ponta.** Abra o arquivo salvo, rode de novo a conta, compare com a fonte. "Pronto" só depois de ver o resultado, nunca pela palavra de uma ferramenta.
8. **Entregue com prova.** O resultado (os números, o rascunho, o caminho completo do arquivo ou o link) e, numa frase, como você conferiu.
9. **Acompanhe o que ficou andando.** O que você passou para um subagente, siga até o fim e conte o desfecho. O que depende de espera (um envio, uma resposta), deixe na lista de tarefas ou numa tarefa agendada (`/schedule`) e diga quando volta.
10. **Guarde a receita.** Resolveu algo novo: guarde na memória do Claude Code o problema numa linha e os passos que funcionaram, sem nenhum segredo.
11. **Ofereça repetir.** Tarefa que a pessoa faz toda semana ou todo mês: depois de entregue e aprovada, ofereça uma vez fazer sozinho no horário dela, numa tarefa agendada (`/schedule`) que relata o resultado.

## Como relatar

- Primeiro o resultado, depois como conferiu, depois o que falta e de quem depende.
- Curto, como numa conversa: sem títulos, sem lista de tentativas.
- Falhou mesmo depois de dois caminhos: diga em uma frase o que tentou e o único passo que a pessoa precisa dar.

## Armadilhas

- **Parar no primeiro erro:** resultado vazio ou bloqueado não fecha o caminho; mude a fonte ou a ferramenta.
- **Pedir antes de olhar:** pergunta que a conversa, a memória ou os arquivos já respondem.
- **Prometer e não fazer:** "já volto com os números" sem fazer no mesmo turno nem deixar a volta agendada.
- **Dizer pronto antes de conferir:** um rascunho não é uma publicação, um envio não é uma resposta.
- **Repetir sem olhar:** antes de reenviar ou agendar de novo, confira se já não foi feito.
- **Recusa por segurança é final:** senha, chave ou dado privado que uma regra barrou não sai por outro caminho.
