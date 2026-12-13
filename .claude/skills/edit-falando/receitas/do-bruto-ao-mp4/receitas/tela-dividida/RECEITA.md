> Receita do kit `do-bruto-ao-mp4` (edit-falando). `RAIZ` é o caminho absoluto da pasta `do-bruto-ao-mp4/`, dois níveis acima desta receita. O lançador `KIT` é `"$HOME/.edit-falando/kit"` (Windows: `& "$env:USERPROFILE\.edit-falando\kit.cmd"`).
>
> O lançador `td` (e `td.cmd`) e a pasta `assets/` (estilos, modelo de cena, fontes, ícones, vagas de som, perfil modelo) não estão nesta cópia da receita, só `scripts/` e `references/`. Sem eles a receita não roda: avise a pessoa e peça o kit completo antes de começar.

# Tela dividida

Vídeo 1080x1920. Embaixo, a pessoa falando, quadro a quadro, sem faixa preta do lado. Em cima, motion gráfico que **mostra** o assunto de cada frase. A legenda entra palavra por palavra, sem caixa, branca com a palavra falada na cor de destaque do perfil. Moldura de gravação no topo (arroba, tempo com REC, cantoneiras, nome da seção).

Quem pede costuma ser leigo. Fale simples, sem jargão e sem mostrar comandos (a não ser que peçam). Diga o que está fazendo em uma frase por etapa e avise antes do que demora.

## 0. Como rodar cada comando

Tudo passa pelo lançador da skill, que usa o ambiente do kit (Python, ffmpeg, Node, Chromium e modelos certos). Nunca chame `python3`, `pip`, `node` ou `ffmpeg` direto e nunca instale nada dentro da skill.

| Sistema | Lançador (chamado de `TD` abaixo) |
|---|---|
| Mac | `"$RAIZ/receitas/tela-dividida/td"` |
| Windows (o Claude Code roda os comandos no Git Bash) | `"$RAIZ/receitas/tela-dividida/td"` |
| Windows, só se o terminal for o PowerShell | `& "$RAIZ/receitas/tela-dividida\td.cmd"` |

Caminhos sempre entre aspas. Cada comando imprime no fim quanto tempo levou.

O Claude Code pede permissão para rodar os programas do kit. Na primeira vez, diga à pessoa em uma frase: "vou pedir permissão para rodar os programas do kit; clique em Permitir (pode marcar para não perguntar de novo)".

Primeiro passo de toda edição: `TD verificar`. A última linha tem de ser `PRONTO: modo rápido` ou `PRONTO: modo rápido e premium`. Se vier `FALTA ALGO`, siga o que a linha diz (em geral, rodar o instalador do kit de novo) e só continue depois do `PRONTO`.

## 1. Antes de começar

**Perfil (só na primeira vez).** Se o `TD verificar` avisar `perfil: @seuperfil`, pergunte o @ e o nome que vão no vídeo e rode `TD perfil --arroba @perfil --nome "Nome"`. Se a pessoa não tiver @ (ou não quiser mostrar), rode `TD perfil --hud nao`: o vídeo sai sem a moldura de gravação e o cartão final sai sem @. Sem uma das duas coisas, o `td novo` para e pede. Opcionais: `--destaque "#RRGGBB"` (cor da palavra falada, padrão azul `#6383EA`), `--acento "#RRGGBB"` (cor da marca no lugar do acento de cada estilo, só se passar no contraste). O perfil vale para todos os vídeos.

**Perguntas (só o que não dá para descobrir):**
1. Qual é o arquivo do vídeo (o app não anexa vídeo: peça o caminho ou o nome dentro da pasta aberta).
2. Nomes próprios, marcas e termos da fala, com a grafia certa (a transcrição erra nome). Vão em `--termos`.
3. Se tem palavra de comentário para o fim ("Comenta X que eu te mando Y"). Se tiver, a última cena é o cartão de comentário.

Outros pedidos: "troca o fundo" ou "põe um objeto na minha mão": `"$HOME/.edit-falando/kit" efeitos --help` (se responder que os efeitos não vêm nesta versão do kit, diga isso à pessoa em uma frase). "Instala o modo premium": `"$HOME/.edit-falando/kit" completo` (baixa mais uns 5 GB no Mac ou 10 GB no Windows e pode passar de 20 min; avise antes; o comando recusa sozinho em máquina que não aguenta). "Continua de onde parou": seção "Continuar de onde parou".
4. Modo: **rápido** (padrão) ou **premium** (só se o `verificar` disser que o premium está disponível e a pessoa quiser esperar mais). Explique a diferença em uma frase:

| Modo | O que muda | Tempo de máquina medido (MacBook Pro M1 Pro 16 GB, render com 2 processos, máquina ocupada) |
|---|---|---|
| rápido | a cabeça recortada atravessa a emenda (recorte leve do MediaPipe, sem placa de vídeo); 4 subquadros de borrão por quadro | recorte ~2 a 6 s por segundo de vídeo; render ~11 s (16:9) a ~23 s (vertical, rosto grande) por segundo de vídeo |
| premium | o mesmo desenho, com a cabeça recortada pelo SAM 2.1 (fios de cabelo mais finos); 8 a 16 subquadros | ~20 a 25 min para 19 s: recorte de ~2,1 s por quadro (SAM 1,7 s + refino 0,4 s) e render ~3x mais longo |

Nos dois modos a cabeça atravessa a emenda (é a assinatura do formato) e a legenda fica **abaixo do queixo**, na faixa dos reels aprovados (caixa entre y 1340 e 1480, as linhas vermelhas da folha), nunca sobre rosto, testa ou cabelo. O `td novo` escolhe o enquadramento nesta ordem: primeiro as regras duras (a cabeça sobe no máximo 300 px acima da emenda, alvo ~160; os olhos ficam pelo menos 80 px abaixo dela), depois o tamanho do rosto (~360 a 420 px), e por último a altura da legenda dentro da faixa. Em cada plano o núcleo confere queixo e olhos pelo rosto medido e, se a pessoa chegou perto da câmera, ajusta o plano só o quanto as regras duras deixam. Gravação em pé colada no rosto: a gravação diminui e as laterais que sobram recebem a borda da própria gravação esticada, desfocada e escurecida; o `td novo` avisa e o melhor é gravar a um braço de distância. Se nem assim der para cumprir as regras duras, o `td novo` para e explica (`--forcar-enquadramento` segue mesmo assim, avisando).

## 2. Fluxo

Tudo fica dentro da pasta que a pessoa abriu no Claude (o diretório atual): nunca use `cd` nem crie projeto fora dela, porque cada acesso fora vira um pedido de permissão. A pasta do vídeo é uma subpasta dela, com nome curto, sem acento e sem espaço (ex.: `td-dicas`), chamada de `PASTA` abaixo; o vídeo pronto sai em `PASTA/out/`. Se a pessoa abriu uma pasta qualquer (Downloads, Área de Trabalho), sugira criar uma pasta só para os vídeos (`"$HOME/.edit-falando/kit" pasta-projetos` mostra onde o kit sugere) e abrir essa no Claude.

**1. Cortar o bruto.** `TD cortar --video "bruto.mp4" --sugerir --termos "Marca,Nome"` mostra o que manter e o falso começo tirado, e grava `bruto_cortes_sugeridos.json` (tira pausas acima de 0,35 s e falso começo: frase que começa igual à seguinte fica só a segunda). Confira o fim (frase cortada no meio, "é isso", tosse) e ajuste o JSON se precisar. Depois: `TD cortar --video "bruto.mp4" --manter "bruto_cortes_sugeridos.json" --saida "PASTA/cortado.mp4"` (cria a PASTA; vídeo HDR do iPhone sai com as cores normais). Ele grava também `PASTA/cortado_palavras.json`, e o `td novo` usa essa transcrição em vez de transcrever de novo. Se o vídeo já vier editado, pule.

**2. Criar o projeto.** `TD novo --video "PASTA/cortado.mp4" --projeto "PASTA" --modo rapido --termos "Marca,Nome"` (os mesmos termos do passo 1; termo novo faz transcrever de novo). Aceita vertical (1080x1920), horizontal (16:9) ou avatar. Normaliza o fps e o áudio (o iPhone começa o áudio depois do vídeo), converte vídeo HDR para cores normais, acha o rosto, enquadra a pessoa na metade de baixo sem faixa preta, decide a altura da legenda (abaixo do queixo, entre y 1340 e 1480) e grava a fala palavra por palavra (`frases.txt`, `palavras.txt`). Logo em seguida, comece o recorte da cabeça (passo 5) em segundo plano e faça os passos 3 e 4 enquanto ele roda.

**3. Plano de cenas (só dados).** `TD cenas --esboco --projeto "PASTA"` escreve `PASTA/cenas.json` com uma cena por frase (o `de` e a fala `_fala` já vêm prontos). Junte ou quebre as cenas pelo sentido (3 a 6 s cada) e, em cada uma, ponha o `tipo` (`numero`, `comparacao`, `processo`, `ferramenta`, `pessoa`, `abstrato`, `atencao`; `fecho` para "comenta X") e os dados curtos do tipo. Exemplo:
```json
{"cenas": [
 {"tipo": "pessoa", "secao": "Clone", "antes": {"bloco": "equalizador", "ate": "clone", "rotulo": "Voz clonada", "cheia": true}, "destaque": "avatar"},
 {"tipo": "atencao", "de": "mas a grande", "momento": "conteúdo", "rotulo": "Retenção"},
 {"tipo": "numero", "de": "por exemplo", "valor": 100, "sufixo": "%", "rotulo": "Feito por IA", "cheia": true, "flash": true}
]}
```
Tempos são a palavra falada entre aspas (`"clone"`, `"mas a grande"`, `"avatar#2"`) ou segundos sem aspas. Campos de cada tipo: `TD cenas --campos TIPO` ou `references/biblioteca-cenas.md`. Marque `"cheia": true` em 2 ou 3 cenas fortes (número do gancho, nome, prova). Nada de código: cores, fontes, enquadramento, seções, legenda na tela cheia, flashes e sons saem sozinhos.

Depois sorteie: `TD sortear --projeto "PASTA"` (lê os tipos do `cenas.json`; sai o estilo, o fio, a transição e a variante de cada cena). `--estilo id` força um estilo; o resto continua variando. Mudou tipo ou ordem das cenas: sorteie de novo.

Confira: `TD cenas --projeto "PASTA"`. Mostra cada cena com tempo, variante e cor do campo, as telas cheias e os avisos. `ERRO` precisa ser corrigido no `cenas.json` (o render não roda com erro); `AVISO` é sugestão.

**4. Trilha (opcional).** Se a pessoa tem o conector da Epidemic Sound ou da Artlist ligado no Claude, escolha uma faixa que não esteja em `trilhas_proibidas` do `plano.json`, editada para a duração exata, em `PASTA/out/trilha.wav`, e registre: `TD trilha "PASTA" <id>`. Passo a passo em `references/audio.md`. Sem trilha, o vídeo sai com voz e efeitos (fica bom). Nunca use música sem licença da própria pessoa.

**5. Recorte da cabeça (os dois modos).** `TD recorte --projeto "PASTA"`. Rode em segundo plano enquanto escreve o plano. No rápido é o recorte leve (MediaPipe, minutos); no premium, o SAM 2.1 (se houver microfone de mesa, olhe um quadro de `PASTA/frames/av/` e passe `--mic "x0,y0,x1,y1"`). Se esquecer, o `td render` do rápido faz o recorte leve antes. Nos trechos sem rosto o recorte some com rampa e a emenda fica reta só ali. Detalhes em `references/recorte.md`.

**6. Revisar por quadros antes do render** (espere o recorte do passo 5 terminar: sem ele, os stills mostram a cabeça sem atravessar a emenda e não dizem como o vídeo vai sair). `TD stills --projeto "PASTA" --cada 0.6 --folha` e abra `PASTA/out/stills/folha.jpg` (linhas vermelhas = y 1340 e 1480, a faixa da legenda). Confira a lista da seção 4 e os `AVISO`. Para olhar de perto: `TD stills --projeto "PASTA" --t 7.9,9.1`. Corrigir aqui (no `cenas.json`) custa segundos; depois do render, minutos.

**7. Som.** `TD mix --projeto "PASTA"`. Os efeitos vêm sozinhos: cada bloco anota os seus (pop, clique, tique do contador, impacto, whoosh na troca de cena, estalo na troca de cor) e o mix acerta o volume de cada vaga. Os arquivos são procurados em `PASTA/sfx/` (sons do próprio comprador, por exemplo da Epidemic, com o nome da vaga) e depois no pack do kit. Efeito extra à mão: `PASTA/dados/sfx.json`. Final em -14 LUFS.

**8. Render.** `TD render --projeto "PASTA" --nome v1 --pedacos 2` (em máquina de 8 GB, 2; com 16 GB e nada mais rodando, até 4). Avise a pessoa do tempo antes. Uma edição por vez.

**9. Conferir e entregar.** `TD folha --video "PASTA/out/v1.mp4"` e olhe a folha. Para ver de perto a borda do cabelo e a legenda: `TD folha --video "PASTA/out/v1.mp4" --detalhe` (recortes a 200 % em 6 momentos, ou `--t 1.2,4,7.5`). O render já confere quadros e duração. Entregue o caminho do MP4 (em `PASTA/out/`, dentro da pasta que a pessoa abriu) e diga em uma linha o estilo sorteado.

## Continuar de onde parou

Conversa nova (acabou o limite do plano, o computador dormiu, a pessoa voltou outro dia): não refaça nada antes de olhar o que já existe. Liste a pasta aberta e a `PASTA` do vídeo, sem abrir os arquivos grandes. O próximo passo é o da primeira linha cujo arquivo **não** existe:

| Se não existe | Próximo passo |
|---|---|
| `bruto_cortes_sugeridos.json` (ao lado do bruto) | passo 1, sugerir |
| `PASTA/cortado.mp4` | passo 1, aplicar o corte |
| `PASTA/dados/projeto.json` | passo 2 |
| `PASTA/cenas.json` | passo 3, esboço (e o recorte do passo 5 em segundo plano, se `PASTA/cut/` estiver vazia) |
| `PASTA/plano.json` | passo 3, sortear e conferir |
| arquivos em `PASTA/cut/` | passo 5 (o recorte) |
| `PASTA/out/stills/folha.jpg` | passo 6 |
| `PASTA/out/mix.wav` | passo 7 |
| `PASTA/out/v1.mp4` | passo 8 (render que parou no meio: rode de novo) |

Com `cenas.json` existente, leia só ele e o `frases.txt`; não releia os scripts nem as referências que já usou.

## 3. Regras que não se negociam

1. **Em cima é gráfico, não a frase.** A legenda já carrega a fala. Em cima só número, rótulo mono de 1 a 3 palavras, interface refeita, ícone, retrato, gráfico.
2. **Cada vídeo com outra cara.** Siga o sorteio (estilo sem repetir os 3 últimos, fio e transição diferentes do anterior, variante de cada tipo diferente da última vez, trilha fora das últimas 10).
3. **Gramática de motion da agência** (`references/padrao-motion.md`): troca na batida, cor chapada, física de mola, borrão de movimento, fio condutor que nasce de trás da cabeça e costura as cenas, nada aparece do nada.
4. **Só os estilos fechados** (`assets/estilos.json`). O plano só escolhe o papel do campo (`escuro`, `claro`, `sec`, `acento`); os blocos pegam cor por papel e fonte por função do estilo sorteado, e trocam sozinhos o acento que não lê naquele campo. Nada de outra fonte, degradê com brilho ou vidro.
5. **Legenda abaixo do queixo, na faixa dos reels aprovados** (caixa entre y 1340 e 1480, também na tela cheia; abaixo de 1480 a interface do Reels cobre), nunca sobre rosto, testa ou cabelo; sem caixa, 1 a 3 palavras por vez. A altura sai do rosto medido em cada plano, não é fixa.
6. **Painel troca a cada ~1,8 s.** Cena de mais de ~3 s leva troca de cor na batida (em campo escuro ela entra sozinha) ou um segundo bloco (`antes` ou `depois`).
7. **A cabeça atravessa a emenda nos dois modos**, só cabeça e pescoço (ombro, encosto e fundo ao lado do rosto nunca sobem), com fade até 50 px abaixo dela e sem contorno (`td perfil --contorno "#RRGGBB"` põe uma linha fina, se a pessoa pedir).

## 4. Lista de conferência (olhe a folha com ela)

- Nada em cima repete a fala.
- O fio nasce e mergulha atrás da cabeça a cada troca; nada surge do nada.
- Contraste: nada claro sobre `claro`, nada escuro sobre `escuro`.
- Legenda legível em todo quadro (na tela cheia a cor dela se ajusta ao campo; sem `AVISO` no stills), abaixo do queixo e entre as duas linhas vermelhas. `AVISO ... encosta nele` = a pessoa ficou perto demais da câmera naquele plano.
- Pessoa sem faixa preta do lado; a cabeça atravessa a emenda (topo do cabelo entre y ~735 e 850, olhos abaixo de y 1000) e o gráfico passa por trás dela. Laterais estendidas (rosto grande em gravação em pé): borda desfocada e escura, sem repetir rosto nem ombro.
- Borda da cabeça sem halo nem pedaço do fundo antigo (no `--detalhe`, a 200 %), nos dois modos; nos trechos sem rosto a emenda fica reta sem piscar.
- Tomadas de tela cheia com conteúdo no meio, não coladas no topo.
- Número na tela igual ao número falado (o `td cenas` acusa quando o valor não está na fala da cena).
- Premium: sem cadeira colada no fundo claro; microfone inteiro.
- Último quadro: a fala termina antes do fim do vídeo.

## 5. Onde está cada coisa

| Arquivo | Para quê |
|---|---|
| `references/biblioteca-cenas.md` | O plano curto: tipos de cena, dados de cada tipo, tempos, extras, o que sai sozinho |
| `references/padrao-motion.md` | A gramática de motion: ritmo, física, letras, borrão, moldura |
| `references/audio.md` | Vagas de efeito, trilha pelo conector da Epidemic ou da Artlist da própria pessoa, níveis |
| `references/recorte.md` | Recorte da cabeça: leve (rápido, MediaPipe) e SAM 2.1 (premium), microfone, fundo claro |
| `references/avatar.md` | Usar avatar (HeyGen ou outro) com a conta da própria pessoa |
| `references/armadilhas.md` | Defeitos conhecidos e o conserto de cada um |
| `references/instalacao.md` | O que o kit instala, modos, tempos medidos |
| `assets/estilos.json` | 5 estilos fechados, fios, transições, variantes de cena |
| `assets/perfil-modelo.json` | Campos do perfil (arroba, nome, cores da legenda, zona segura) |
| `assets/vagas_sfx.json` | Vagas de efeito sonoro e o nível de cada uma |
| `assets/template/scene/` | `index.html`, `nucleo.js`, `blocos.js` (os 25 blocos), `tipos.js` (campos do plano) e `montador.js` (plano vira cenas): não mexa sem motivo. `cenas.js`: ajuste fino opcional |
| `assets/fonts/`, `assets/icones/` | Archivo, Geist e Geist Mono (licença OFL junto) e ícones 3D com alfa |
| `scripts/` | Os comandos do `td` |
