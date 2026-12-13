# Biblioteca de cenas (plano curto)

Cada trecho da fala vira uma cena gráfica pelo **sentido**. Você não escreve código: escreve `PASTA/cenas.json`, só com dados (o tipo da cena, onde ela começa, textos curtos, números e a palavra de cada batida). O montador da skill confere o plano, pega a variante que o sorteio deu para cada cena e monta tudo com os 25 blocos prontos, nas cores e fontes do estilo sorteado.

`td cenas --campos` mostra esta tabela no terminal (`td cenas --campos numero` mostra só um tipo).

## O arquivo

```json
{
 "cenas": [
  {"tipo": "pessoa", "secao": "Clone", "antes": {"bloco": "equalizador", "ate": "clone", "rotulo": "Voz clonada", "cheia": true}, "destaque": "avatar"},
  {"tipo": "atencao", "de": "mas a grande", "momento": "conteúdo", "rotulo": "Retenção"},
  {"tipo": "comparacao", "de": "então será", "a": "Perfeito", "b": "Imperfeito", "momento": "não", "resultado": "Alcance"},
  {"tipo": "numero", "de": "por exemplo", "valor": 100, "sufixo": "%", "rotulo": "Feito por IA", "cheia": true, "flash": true}
 ]
}
```

O `td cenas --esboco` já escreve uma cena por frase, com o `de` e a fala ao lado (`_fala`, só para ler). Você preenche o `tipo` e os dados, junta ou quebra cenas pelo sentido (3 a 6 s cada) e apaga o que não usar.

## Tempo

| Escreva | Quer dizer |
|---|---|
| `"clone"` | início da palavra falada (procurada dentro da cena; acento e maiúscula não importam) |
| `"mas a grande"` | início da sequência de palavras (use 2 ou 3 para não errar) |
| `"avatar#2"` | a 2ª vez que a palavra aparece na cena |
| `"clone+0.2"`, `"clone-0.1"` | a palavra mais ou menos uns segundos |
| `4.98` (número, sem aspas) | segundos do vídeo |
| `"+1.5"` | 1,5 s depois do início da cena |
| `"fim"`, `"fim-0.4"` | fim da cena (a palavra falada "fim" é `"fim#1"`) |

Se a palavra não estiver na fala, o `td cenas` diz qual é a fala daquele trecho. Copie como está em `palavras.txt` (número falado como dígito: `"100"`).

## Campos de toda cena

| Campo | O que faz |
|---|---|
| `tipo` | `numero`, `comparacao`, `processo`, `ferramenta`, `pessoa`, `abstrato`, `atencao`; `extra` (um bloco solto, com `bloco`); `fecho` (cartão de comentário) |
| `de` | onde a cena começa (a 1ª começa em 0). A cena vai até o `de` da seguinte |
| `secao` | nome curto no rodapé do painel ("01 · CLONE"); até 12 letras. Sem isso, sai do próprio dado |
| `campo` | cor chapada: `escuro`, `claro`, `sec`, `acento`. Sem isso, alterna escuro e claro (o `fecho` vai no acento) |
| `troca` | campo escuro vira o outro escuro (`sec`) numa batida. Sem isso, a troca entra sozinha (no bloco extra ou na batida da cena); `false` desliga |
| `cheia` | tomada de tela cheia no momento forte: `true` (1,6 s), um número (duração) ou `["de", "ate"]`. Use em 2 ou 3 cenas (número do gancho, nome, prova) |
| `flash` | flash branco no momento forte: `true` ou força de 0,1 a 1 |
| `antes` / `depois` | um bloco extra antes ou depois do principal, na mesma cena: `{"bloco": "equalizador", "ate": "clone", "rotulo": "Voz"}` ou `{"bloco": "numero-gigante", "de": "100", "texto": "100%"}`. Aceita `cheia` e `flash` |
| `variante` | força uma variante do tipo. Só se precisar: o normal é a do sorteio |

Tudo o mais o montador faz sozinho: troca A/B do enquadramento de baixo em cada cena, seções do rodapé, tomadas de tela cheia centralizadas no que o bloco ocupa, cor da legenda na tela cheia (lê em qualquer campo), flashes, janelas de movimento rápido (premium) e os efeitos sonoros de cada bloco.

## Os tipos

Os dados são do **tipo**, não da variante: qualquer variante sorteada sai dos mesmos dados. Textos têm limite de letras e de palavras (o `td cenas` recusa o que passar). Em cima nunca vai a frase falada.

### numero (porcentagem, contagem, resultado, preço, prazo)
Variantes: contador-grade-onda (grade em onda e o número subindo), anel-progresso (anel que enche), barras-crescendo (barras com a última em destaque).

| Campo | |
|---|---|
| `valor` (obrigatório) | o número falado. O da tela tem de ser igual ao da fala |
| `sufixo`, `prefixo` | `"%"`, `"x"`, `"k"`; `"R$"`, `"+"` (até 4 e 3 letras) |
| `casas` | casas decimais (0 a 2). Sem isso, as do valor (`2.5` sai "2,5") |
| `chega` | quando o número chega. Sem isso, a palavra do número na fala da cena; se ela não existir, o `td cenas` acusa |
| `sobe` | quando começa a subir |
| `rotulo`, `nota` | o que o número mede, até 22 letras e 3 palavras |
| `serie`, `nomes` | barras: valores em ordem (o último vira o valor) e rótulo de cada barra  |

### comparacao (A contra B, antes e depois, importa ou não)
Variantes: dois-retratos-igual (o rosto nítido e pixelado com "=" ou "≠"), duas-ondas-sobrepostas (as duas linhas da voz se juntam; com "≠" se separam), toggle-sem-efeito (uma chave liga e desliga e o gráfico embaixo não muda; com "≠" sobe).

`a`, `b` (obrigatórios, até 12 letras), `momento` (a palavra da resposta), `sinal` (`"="` ou `"≠"`), `assunto` (o que liga e desliga, no toggle), `resultado` (nome do gráfico do toggle).

### processo (etapas, passo a passo)
Variantes: esteira-icones (trilho com ícone 3D e um painel por etapa), cartoes-empilhando (um cartão por etapa), checklist-acendendo.

`etapas` (obrigatório): 2 a 4, cada uma só o nome (`"Gravar"`) ou `{"nome": "Gravar", "em": "gravei", "icone": "claquete", "sub": "no celular"}`. Sem `em`, a etapa entra na palavra da fala que começa igual ("Gravar" acha "gravei") ou em intervalos iguais. Ícones: `claquete`, `timeline`, `check`, `mic`, `avatar` (sem isso, escolhido pelo nome). `titulo`: título do checklist.

### ferramenta (app, site, IA)
Variantes: interface-componentes (cartão de interface com campo, botão e cursor), janela-site-rolando (navegador com a página rolando), grade-cartoes-virando (12 cartões virando com contador).

`nome` (obrigatório, até 16 letras), `acao` (botão), `digitado` (até 26 letras), `momento` (o clique), `site` (imagem do `td capturar-site`, ex.: `"assets/site.png"`; só página pública, sem login; sem ela a janela vira a interface), `dominio`, `quantos` (total da grade).

### pessoa (rosto, avatar, você)
Variantes: retrato-meio-tom (o rosto em pontos), recorte-com-moldura (rosto em cantoneiras com varredura), mosaico-de-quadros (3x3 da própria gravação).

`rotulo` (até 22 letras), `destaque` (mosaico: quando o quadro do meio ganha contorno).

### abstrato (ideia, conceito)
Variantes: camadas-3d (planos que se separam), muro-tipografico (muro de letras e o texto batendo no meio), implosao-raios (as palavras são puxadas para um ponto e o texto nasce dele), editor-de-curvas (curva que muda e fecha no texto).

`texto` (obrigatório: número ou palavra de impacto, até 5 letras), `palavras` (obrigatório: 2 a 4 palavras do conceito, até 10 letras cada), `momento` (a batida), `rotulo`.

### atencao (foco, retenção)
Variantes: mapa-de-calor (celular com manchas que convergem), zoom-no-cartao (grade que aproxima e o rosto enche o painel), colchetes-de-foco (cantoneiras abraçam o rosto ou uma palavra e o resto desfoca).

`momento` (a palavra do foco), `rotulo`, `alvo` (`"rosto"` ou `"texto"`) e `texto` (colchetes com alvo texto, até 8 letras).

## Extras (fora do sorteio)

Como cena (`"tipo": "extra", "bloco": "..."`) ou dentro de `antes`/`depois`:

| Bloco | Uso | Campos |
|---|---|---|
| `equalizador` | voz, áudio, gancho falado | `rotulo` |
| `numero-gigante` | gancho com número ou palavra curta | `texto` (obrigatório, até 5 letras), `rotulo`, `entra`, `destaque` (`true`: na cor de acento) |
| `cta` | fecho "comenta X que eu te mando Y". Já é o `"tipo": "fecho"` | `palavra` (obrigatório), `pergunta`, `digita` |

## Ligando as cenas

- O gancho: a 1ª cena já mexe antes de 0,5 s; um `antes` com equalizador ou número gigante em tela cheia segura o começo.
- Uma cena por ideia, 3 a 6 s. Cena longa em campo claro pede um `antes` ou `depois` (o `td cenas` avisa).
- Dois tipos iguais no mesmo vídeo saem com variantes diferentes (o sorteio cuida).
- Mudou a ordem ou o tipo das cenas depois de sortear: rode `td sortear` de novo (o mesmo vídeo não conta duas vezes no histórico).

## Ajuste fino (raro)

O que o plano não cobre vai em `PASTA/scene/cenas.js`, que roda depois do montador, com os blocos de `blocos.js` (`B.numeroGigante(scenes[2], { t0: 9.1, t1: 9.9, texto: '3x' })`). Use só quando não houver campo que resolva.

## Conferir um estilo novo

`td galeria --projeto PASTA --saida galeria.jpg --tela-cheia` faz uma foto de cada variante em cada estilo, com textos no tamanho máximo, metade em campo escuro e metade em claro. Estilo novo só entra depois de passar por ela.
