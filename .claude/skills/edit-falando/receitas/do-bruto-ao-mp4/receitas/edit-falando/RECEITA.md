> Receita do kit `do-bruto-ao-mp4` (edit-falando). `RAIZ` é o caminho absoluto da pasta `do-bruto-ao-mp4/`, dois níveis acima desta receita: defina antes dos comandos. O lançador `KIT` é `"$HOME/.edit-falando/kit"` (Windows: `& "$env:USERPROFILE\.edit-falando\kit.cmd"`).

# Edit falando premium

Um motor em Python faz o trabalho pesado (corte, câmera, letreiros, recorte da pessoa, telas cheias, B-roll, mixagem, montagem). Você decide o que fica e escreve um arquivo só por vídeo, o `roteiro.py`, e confere o resultado por imagens antes e depois do render.

Quem pede costuma ser leigo. Fale simples, sem jargão e sem mostrar comandos (a não ser que peçam). Diga o que está fazendo em uma frase por etapa e avise antes do que demora (transcrição e render).

## 0. Como rodar cada comando

Tudo passa pelo lançador do kit, que já traz Python, ffmpeg e os modelos certos. Nunca chame `python`, `pip`, `curl` ou `ffmpeg` direto e nunca instale nada dentro da skill.

| Sistema | Lançador (chamado de `KIT` abaixo) |
|---|---|
| Mac | `"$HOME/.edit-falando/kit"` |
| Windows (o Claude Code roda os comandos no Git Bash) | `"$HOME/.edit-falando/kit"` |
| Windows, só se o terminal for o PowerShell | `& "$env:USERPROFILE\.edit-falando\kit.cmd"` |

Os scripts ficam em `$RAIZ/receitas/edit-falando/motor/` e trabalham na **pasta do projeto**, que é a pasta que a pessoa abriu no Claude (o diretório atual). Nunca use `cd` para sair dela. Caminhos sempre entre aspas.

O Claude Code pede permissão para rodar os programas do kit. Na primeira vez, diga à pessoa em uma frase: "vou pedir permissão para rodar os programas do kit; clique em Permitir (pode marcar para não perguntar de novo)".

Primeiro passo de toda edição: `KIT verificar --rapido`. A última linha tem de ser `PRONTO: modo leve` ou `PRONTO: modo completo`. Se vier `FALTA ALGO`, siga o que a linha diz (em geral `KIT reparar`) e só continue depois do `PRONTO`.

Se a pasta já tem `src/bruto.mp4`, o vídeo já foi começado: siga a seção "Continuar de onde parou" antes de refazer qualquer coisa.

## 1. Pedidos que a pessoa costuma fazer

| A pessoa diz | Você faz |
|---|---|
| "edita esse vídeo" / "edita meu bruto" / "transforma em reels" | o fluxo inteiro da seção 2 |
| "corta as pausas e os erros desse vídeo" | só passos 1 a 4 e entrega `src/cortado.mp4` (ou segue o fluxo, se ela quiser o edit) |
| "deixa mais respirado" / "cortou demais" | `cortar.py propor --respiro 0.3` (ou `--silencio 0.8`) e aplicar de novo |
| "tira os 'ééé' e 'hã'" | `cortar.py propor --vicios` (ou `aplicar --com` nos ids de vício) |
| "põe B-roll de dinheiro e de cidade" / "acha imagens pra quando eu falo de viagem" | passo 5 (Pexels) |
| "põe uma trilha calma" / "trilha mais animada" | passo 6 (Epidemic ou Artlist), refaz mix e montagem |
| "troca o som do whoosh" / "som de notificação quando eu falo da mensagem" | passo 6, efeitos por vaga |
| "a legenda escreveu meu nome errado" | corrige o texto no `roteiro.py`, render só dos trechos afetados (`--so`), mix e montagem |
| "o som tá alto" / "abaixa a música" | `TRILHA_DB` ou `ajuste_db` no roteiro, refaz só mix e montagem (segundos) |
| "faz igual o último, com esse vídeo novo" | o fluxo inteiro; o padrão é o mesmo |
| "continua de onde parou" | seção "Continuar de onde parou" |
| "instala o modo completo" | `KIT completo` (baixa mais uns 5 GB no Mac ou 10 GB no Windows e pode passar de 20 min; avise antes). Só em Mac Apple Silicon com 16 GB ou PC com NVIDIA; o comando recusa nos outros |
| "troca o fundo" / "põe um objeto na minha mão" | `KIT efeitos --help`. Se responder que os efeitos não vêm nesta versão do kit, diga isso à pessoa em uma frase |

## 2. O que perguntar antes (só o que não dá para descobrir)

0. Se a pessoa disse só "edita esse vídeo", sem o formato: ela quer o edit falando (tela inteira, letreiros em volta dela) ou a tela dividida (motion em cima, ela embaixo)? Tela dividida: siga a receita `../tela-dividida/RECEITA.md`.
1. Qual é o arquivo do vídeo. O app não anexa vídeo: o arquivo tem de estar numa pasta do computador; peça o caminho ou o nome dentro da pasta aberta.
2. Nomes próprios, marcas e termos da fala, com a grafia certa (o Whisper erra nome). Se a pessoa não souber, siga e marque as palavras duvidosas para ela conferir no fim.
3. Se quer trilha e B-roll. Trilha: pelo conector da Epidemic Sound (ferramentas `SearchRecordings`, `SearchSoundEffects`) ou pelo conector da Artlist, o que a pessoa tiver conectado no Claude; sem nenhum dos dois, sai sem trilha e com os efeitos do kit. B-roll: só com a chave grátis do Pexels (passo 5).

Não pergunte sobre cores, fontes, níveis de som, cortes de câmera ou estilo: o padrão já está decidido.

## 3. Fluxo de um vídeo

A pasta do projeto é a pasta aberta no Claude: um vídeo por pasta. O vídeo pronto sai em `saida/` dentro dela. Se a pessoa abriu uma pasta qualquer (Downloads, Área de Trabalho) ou a pasta já tem outro vídeo editado (`src/bruto.mp4` de outro bruto), peça que ela crie uma pasta só para este vídeo, ponha o bruto lá e abra essa pasta no Claude (`KIT pasta-projetos` mostra onde o kit sugere criar). Não trabalhe fora da pasta aberta: cada leitura fora dela vira um pedido de permissão.

**1. Projeto** (normaliza o vídeo: fps constante, rotação, áudio alinhado, HDR do iPhone, .mov/.mp4/.m4v/.mkv):
```
KIT py "$RAIZ/receitas/edit-falando/motor/novo_projeto.py" "BRUTO.mov" .
```

**2. Transcrição do bruto** (o segundo argumento são os termos que o Whisper deve acertar):
```
KIT py "$RAIZ/receitas/edit-falando/motor/transcrever.py" pt "Nomes, Marcas, termos da pessoa"
```

**3. Proposta de corte** (não mexe no vídeo):
```
KIT py "$RAIZ/receitas/edit-falando/motor/cortar.py" propor
```
Ele acha fala e silêncio pela energia do áudio e lista o que sai em `cortes_propostos.json`, com o texto que sai e as palavras antes e depois de cada corte:
- `silencio`: pausa acima de 0,45 s vira respiro de 0,15 s. `inicio` e `fim`: sobra antes da primeira palavra e depois da última (ficam 0,12 s e 0,6 s).
- `falso_comeco` e `tomada_repetida`: a pessoa começou, parou e falou de novo. Fica sempre a **última tomada completa**. Onde o Whisper "engoliu" a repetição, o script transcreve cada trecho de novo, sozinho (a linha "transcritos de novo" mostra isso).
- `vicio` ("ééé", "hã", "hum", "tipo" e "né" soltos) e `som_sem_fala`: opcionais, vêm com `"aplicar": false`.

**Você aprova** (a pessoa não precisa ver a lista, só o resumo):
- `silencio`, `inicio`, `fim` e os de confiança `alta`: aplique.
- Confiança `media`: leia `texto_que_sai`, `antes` e `depois`. Se for repetição de propósito ("Não. Não é isso."), desligue.
- Leia `palavras.txt` inteiro (ainda com os tempos do bruto): se a pessoa refez uma frase com outras palavras, o script não percebe. Acrescente no json `{"tipo": "manual", "de": 12.30, "ate": 14.05, "aplicar": true}` (tempos do bruto: do início da tomada ruim até o início da boa).
- Vícios: ligue se atrapalham o ritmo e a pessoa não pediu para manter.

**4. Aplicar o corte**:
```
KIT py "$RAIZ/receitas/edit-falando/motor/cortar.py" aplicar [--sem 3,5] [--com 7]
```
`--sem` desliga e `--com` liga cortes pelo id, sem editar o json. Ele grava `src/cortado.mp4` (quadro exato, áudio com micro fade de 10 ms em cada emenda, sem estalo), atualiza `palavras.txt` e `transcricao.json` com os tempos novos, grava `cortes.json` (cada emenda vira um corte de plano) e `faces.json`, e imprime, plano a plano, onde o rosto fica na saída e quanto sobra de cada lado (use essa tabela para decidir onde cabe texto). A partir daqui todo o motor usa o vídeo cortado. Para voltar ao bruto inteiro: `cortar.py desfazer`. Diga à pessoa quanto saiu (ex.: "tirei 9,8 s: duas pausas longas e um começo repetido").

Sem corte nenhum (vídeo já editado): pule 3 e 4 e rode `detectar_cortes.py` e `rastrear_rosto.py`.

**5. B-roll** (opcional, passo seguinte na seção 6). Só rode se a pessoa pediu B-roll; sem pedido, pule este passo inteiro (nada de `broll.py buscar` "só para ver").

**6. Trilha e efeitos pelo conector da Epidemic ou da Artlist** (opcional, seção 7).

**7. Roteiro**: escreva `roteiro.py` (seção 4). Leia só `palavras.txt`, `cortes.json` e a tabela do rosto. Modelo comentado em `$RAIZ/receitas/edit-falando/referencias/exemplo_roteiro.py`; todas as funções e parâmetros em `$RAIZ/receitas/edit-falando/referencias/api-roteiro.md`. Não abra os arquivos do motor (`letreiros.py`, `cenas.py`, `documentos.py`): são grandes e gastam o limite do plano da pessoa.

**8. Stills de teste** nos momentos-chave (um por tratamento: legenda, bloco, palavra atrás da cabeça, tela cheia, B-roll) e OLHE cada um antes do render:
```
KIT py "$RAIZ/receitas/edit-falando/motor/render.py" quadros 1.2 4.6 9.0 12.4
```
Saem em `teste/q_*.jpg`. Corrigir aqui custa segundos; depois do render, minutos. Leia também os `AVISO:` que o roteiro imprime (bloco que mudou de lado, capa que trocou de lado, jump cut que ganhou zoom, B-roll que recebeu legenda automática).

**9. Recorte da pessoa** (só no modo completo; no leve o comando avisa e sai): `KIT py "$RAIZ/receitas/edit-falando/motor/roto_sam2.py" auto`

**10. Render**: `KIT py "$RAIZ/receitas/edit-falando/motor/render.py" video`. Avise antes quanto deve levar (seção 8). Refazer só alguns trechos: `--so 0 240` (quadro inicial de cada trecho de 120).

**11. Mix**: `KIT py "$RAIZ/receitas/edit-falando/motor/mix.py"` grava `saida/mix.wav` em -14 LUFS.

**12. Montar**: `KIT py "$RAIZ/receitas/edit-falando/motor/montar.py" nome_v1` grava `saida/nome_v1.mp4` (H.264, leve para postar). No Mac, `--videotoolbox` é mais rápido. `--master` guarda também a versão pesada.

**13. Conferir antes de entregar** (obrigatório): `KIT py "$RAIZ/receitas/edit-falando/motor/conferir.py" saida/nome_v1.mp4` e olhe `teste/cortes.jpg` e `teste/folha.jpg`.

Entregue dizendo onde está o arquivo final (na pasta `saida`, dentro da pasta que a pessoa abriu), o que saiu no corte e o que a pessoa deve conferir (grafia de nomes duvidosos). Com B-roll, passe também os créditos de `broll/CREDITOS.txt` para a descrição do post.

Ajuste só de som: refaça 11 e 12 (segundos, sem render). Ajuste de texto: stills, render com `--so` nos trechos afetados, 11 e 12. Mudou o corte: refaça do passo 4 em diante (os tempos mudam e o roteiro precisa ser revisto).

## Continuar de onde parou

Conversa nova (acabou o limite do plano, o computador dormiu, a pessoa voltou outro dia): não refaça nada antes de olhar o que já existe na pasta. O próximo passo é o da primeira linha cujo arquivo **não** existe:

| Se não existe | Próximo passo |
|---|---|
| `src/bruto.mp4` | passo 1 (projeto) |
| `transcricao.json` | passo 2 (transcrição) |
| `cortes_propostos.json` | passo 3 (proposta de corte) |
| `src/cortado.mp4` | passo 4: leia o resumo do `cortes_propostos.json` e aplique |
| `roteiro.py` escrito (o passo 1 cria só o modelo: se fora dos comentários não há nenhum `L.leg`, `L.leg_auto` ou `L.forte`, ele ainda não foi escrito) | passos 5 a 7: B-roll e trilha se a pessoa quis (veja `broll/` e `musica/`), depois o roteiro |
| `saida/trechos/t00000.mp4` (e um `tNNNNN.mp4` a cada 120 quadros até o fim) | passos 8 a 10. Render que parou no meio: rode só os trechos que faltam ou que estão com 0 byte, com `--so` e o número do nome do arquivo (`t00240.mp4` é `--so 240`) |
| `saida/mix.wav` | passo 11 |
| `saida/<nome>.mp4` | passo 12, e depois o 13 |

Para saber em que ponto está, liste os arquivos (sem abrir os grandes). Releia só `palavras.txt` e o `roteiro.py` se for mexer nele.

## 4. Como escrever o roteiro.py

Assinaturas de tudo em `$RAIZ/receitas/edit-falando/referencias/api-roteiro.md` (não abra o motor). Tempo de tudo = início da palavra falada em `palavras.txt`. Confira a grafia de cada palavra que for para a tela.

**Câmera (`PLANO`)**: comece sempre pela base pronta e acrescente os movimentos.
```python
PLANO = L.plano_base(o=0.70)                  # ou o={0: 0.70, 1: 0.50, 3: 0.30} por plano
PLANO = L.pan(PLANO, 3.60, o=0.84)            # pan easy ease de ~1 s dentro do plano
PLANO = L.pan(PLANO, 14.55, z=1.22, dur=0.7)  # empurrao (o movimento do vertical)
L.iniciar(PLANO)
```
- `plano_base`: cada plano entra parado no corte (**corte seco**: sem zoom de entrada, sem borrão, sem flash) e deriva devagar (zoom +0,03). Nas emendas do corte (jump cut no mesmo enquadramento) o zoom alterna entre 1,00 e 1,12, e o corte parece troca de câmera. Se um movimento deixar o zoom igual dos dois lados de uma emenda, `L.iniciar` corrige sozinho e avisa.
- `o` = posição do rosto na largura: 0,70 (rosto à direita, bloco à esquerda), 0,30 (rosto à esquerda, bloco à direita), 0,82 a 0,87 (palavra serifada ao lado do rosto), 0,50 centralizado. No vertical o `o` é ignorado.
- `L.pan(PLANO, t, o=..., z=..., dur=...)`: só pan lateral (horizontal, 1,0 a 1,2 s) ou empurrão (z +0,08 a +0,12, ~0,7 s, numa frase forte). Motion blur e whoosh são automáticos. O rosto nunca sai do quadro: a trava do motor não deixa. Não force.
- Formato manual, se precisar: lista de `(t, o, z, ease)`; no instante de um corte, dois keyframes (o 1º fecha o plano anterior, o 2º abre o novo).

**Letreiros: texto do começo ao fim, variando o tratamento a cada ~5 s.** Nunca dois tratamentos no mesmo lugar ao mesmo tempo (legenda e palavra forte disputam o peito).
- `L.leg_auto(t0, t1)`: legenda corrida montada sozinha da fala (blocos de 1 a 3 palavras, nunca termina em artigo ou preposição, nunca atravessa corte). Use nos trechos sem outro letreiro.
- `L.leg([(t, 'texto'), ...], fim)`: a mesma legenda escrita à mão (para corrigir grafia ou juntar palavras do seu jeito).
- `L.forte(t0, t1, 'palavra')`: a palavra que carrega o sentido, sobe com desfoque. Comece 1 a 5 quadros antes da sílaba.
- `L.bloco(t_ref, L.ZE_X ou L.ZD_X ou None, y, [(t, 'txt', 'light'|'bold'|'serif', tam[, ACENTO]), ...], fim)`: lock-up lateral. `None` escolhe o lado com espaço; sem espaço, vai para cima da cabeça ou para a faixa do peito.
- `L.heroi(...)` (plano aberto, rosto em 0,82) e `L.capa(..., lado='esq'|'dir')` (plano fechado e vertical): palavra em serifa dourada **atrás da cabeça**. Abuse (4 a 5 por minuto). Na capa, a palavra fica na altura da testa, num canto, nunca cruzando os olhos; se o lado pedido não tiver fundo livre, ela troca de lado sozinha. Por cima da pessoa aparece só o contorno fino (~1 px): é automático, não engrosse.
- `TECLADO = L.digita(t0, t1, '30%')`: número digitado (número falado vira algarismo). Mais de um: `TECLADO += L.digita(...)`.
- `L.nome(t0, t1, 'Nome', 'Cargo', 'Empresa')`: lower third, a única coisa abaixo da boca.
- **Zona segura**: nada abaixo de y 1340 de 1920 nem acima de y 240 (interface do Reels e do TikTok). Exceção só o nome.
- Legenda segue o que a pessoa fala. Termos de marca: sempre com a grafia que ela informou e sem quebrar a expressão em dois blocos.
- Tipografia, cores e fontes já estão no motor. Não troque. Não acrescente promessa, número ou afirmação que a pessoa não falou.

**Telas cheias** (lista `CENAS`, opcional): B-roll (seção 6) e mesa com documentos (seção 5). Entram e saem em corte seco; 1 a 3 por minuto no máximo.

**Sons pontuais**: `SONS_EXTRA = [(vaga, t), (vaga, t, ajuste_db), (vaga, t, ajuste_db, 'inicio'|'pico'|'fim'|'estalo')]` com `boom` (impacto grave na palavra atrás da cabeça, ajuste 0 a -6), `riser` (antes de virada emocional), `notif` (mensagem citada), `papel` (papel na mesa). Cliques de letra, whooshes de câmera e de tela cheia, início e fim são automáticos.

Trilha: `TRILHA = 'musica/trilha.wav'` (ou `None`, sem trilha) e `TRILHA_DB = -10.0`.

Últimas linhas obrigatórias do roteiro:
```python
CENAS = [...]                     # telas cheias e B-roll (pode ser [])
ELEMENTOS, SONS = L.finalizar([(c.t0, c.t1, getattr(c, 'manter_legenda', False)) for c in CENAS])
```

Números por trás de cada regra: `$RAIZ/receitas/edit-falando/referencias/gramatica-motion.md`.

## 5. Mesa com documentos (tela cheia opcional)

Mesa off-white vista de cima, com documentos gerados em código e marca fictícia, nos trechos em que a história fica concreta.
- Documentos prontos em `motor/documentos.py`: `recibo`, `contrato`, `conversa` (print de conversa), `planilha`, `carta`. Cada um tem marcas para marca-texto e para mirar a câmera (lista no topo do arquivo). Para mudar textos: `DOCUMENTOS = {'meu': lambda: D.recibo(valor='R$ 2.300,00')}` e use `('doc', 'meu')`. Nunca imitar marca, banco, app ou jornal real; valores sensíveis ficam desfocados.
- Recorte próprio: PNG com fundo transparente em `assets/` do projeto e `('png', 'nome')`.
- Estrutura: `C.Cena(t0, t1, cam_kfs, [C.Camada(...), ...], [C.TextoCena(...), ...])`. Veja a cena do exemplo e a tabela em `api-roteiro.md`.

## 6. B-roll do Pexels (opcional)

Precisa da chave **grátis** da pessoa no Pexels. Sem ela, `broll.py` explica como criar (2 minutos em pexels.com/api) e sai sem erro: o vídeo sai normal, só sem B-roll. Quando a pessoa colar a chave no chat, grave com `KIT pexels-chave "CHAVE"` (o kit guarda no arquivo dele; nada de mexer em perfil de terminal ou variável do sistema) e nunca repita a chave na resposta.

1. Escolha 1 a 3 momentos por minuto em que a fala cita algo concreto (lugar, objeto, ação). Termo de busca em **inglês** e concreto ("counting money", "city street night", "person typing laptop").
2. `KIT py "$RAIZ/receitas/edit-falando/motor/broll.py" buscar "counting money"`: lista candidatos (em pé primeiro) e grava `broll/candidatos/<termo>.jpg` com uma miniatura numerada de cada. **Olhe a folha** e escolha a imagem do lugar e do assunto exatos da fala. Nada de pessoa reconhecível em contexto que a constranja, nem marca em destaque.
3. `KIT py "$RAIZ/receitas/edit-falando/motor/broll.py" baixar ID --nome dinheiro --dur 4`: baixa, recorta para 9:16, no fps do projeto, sem som. `--dur` = duração da cena + 1 s (preparar fica mais rápido). Clipe deitado: `--x 0.3` muda onde recorta. `auto "termo" --nome x` faz busca e download de uma vez.
4. No roteiro: `C.CenaClipe(t0, t1, 'broll/dinheiro.mp4', inicio=0.0)` na lista `CENAS`. A cena tem a mesma gradação da pessoa, um zoom lento e a **legenda corrida por cima** (se você não puser legenda naquele trecho, `L.finalizar` põe a automática e avisa). Os outros letreiros saem durante o B-roll. Entre e saia num corte ou numa pausa, de 1,5 a 3 s.
5. Clipe sempre a 1,0x: se o trecho for mais longo que o clipe, use dois clipes. Nunca câmera lenta.

Créditos e licença ficam em `broll.json` e `broll/CREDITOS.txt`. A licença do Pexels permite uso comercial e edição; não permite revender o clipe sem alteração nem sugerir que alguém do vídeo apoia a pessoa ou a marca. Buscas e arquivos ficam em `broll/cache/` (repetir não gasta pedido; o limite grátis é 200 pedidos por hora).

## 7. Som: trilha e efeitos

**Efeitos por vaga.** Cada som tem um nome de vaga. O mix procura o arquivo primeiro em `<projeto>/sfx/<vaga>.wav` e depois no pack do kit, e leva cada um ao nível aprovado da vaga, seja qual for a origem. Lista, nível e busca sugerida de cada vaga: `KIT py "$RAIZ/receitas/edit-falando/motor/vagas.py"` (rode no projeto). Vaga sem arquivo: o efeito é pulado e listado no fim do mix.

**Pela Epidemic Sound** (só se a pessoa tiver a conta conectada no Claude; a licença é a da assinatura dela):
- Trilha: `SearchRecordings` com `query.term` no clima da fala e `filter.vocals: false`; escolha uma faixa; `EditRecording` com `targetDurationMs` = duração do vídeo cortado em ms (`video.json`: quadros ÷ fps × 1000), `forceDuration: true`, `downloadAudioFormat: WAV`, `skipStems: true`; `PollEditRecordingJob` até `COMPLETED`; `DownloadRecordingEdit` devolve um link. Baixe com `KIT py "$RAIZ/receitas/edit-falando/motor/baixar.py" "LINK" musica/trilha.wav`. O ápice da trilha perto do pico emocional da fala.
- Trocar um efeito: `SearchSoundEffects` com a busca da vaga, `DownloadSoundEffect` (WAV) e `KIT py "$RAIZ/receitas/edit-falando/motor/baixar.py" "LINK" sfx/<vaga>.wav`. O volume se acerta sozinho.
- Os links expiram em minutos: baixe logo depois de pedir.

**Pela Artlist** (só se a pessoa tiver o conector da Artlist ligado no Claude; a licença é a da assinatura dela):
- Trilha: busque no catálogo pelo clima da fala, sem vocal, e mostre 2 ou 3 opções com a prévia para a pessoa escolher. Se o conector entregar o arquivo, baixe com `KIT py "$RAIZ/receitas/edit-falando/motor/baixar.py" "LINK" musica/trilha.wav`; se não entregar, peça para a pessoa baixar a escolhida no site da Artlist e salvar em `musica/trilha.wav` dentro do projeto. O mix corta e ajusta o volume.
- Se a pessoa preferir, o conector também gera uma música original (gasta os créditos de IA da conta dela; avise antes).

Sem Epidemic e sem Artlist: `TRILHA = None` (ou o arquivo que a pessoa der em `musica/trilha.wav`) e os efeitos do pack do kit.

Níveis: voz em -15 LUFS antes da cadeia, trilha ~16 dB abaixo da voz na fala (ducking), final -14 LUFS e pico -1,2 dBTP. Se pedirem ajuste, mexa em `TRILHA_DB` ou no `ajuste_db` e refaça mix e montagem. Comece sempre baixando.

## 8. Modo leve e modo completo

O instalador escolhe pela máquina; `KIT modo` mostra, `KIT modo leve` ou `KIT modo completo` troca (completo só se estiver instalado). Para instalar o completo: `KIT completo` (baixa mais uns 5 GB no Mac ou 10 GB no Windows e pode passar de 20 min; avise antes; recusa sozinho em máquina que não aguenta).

| | Leve (qualquer máquina) | Completo (Apple Silicon 16 GB ou NVIDIA) |
|---|---|---|
| Transcrição | Whisper medium na CPU | Whisper large-v3 |
| Texto atrás da cabeça | recorte pelo MediaPipe (borda mais macia) | recorte SAM 2.1 (borda precisa), passo 9 |
| Motion blur | até 4 subquadros | até 16 |
| Gradação | CPU | GPU |
| Processos de render | até 4, limitado pela memória | até 10 |

Referência medida (MacBook Pro M1 Pro 16 GB, modo leve, 2 processos, com outros programas rodando): bruto de 40,7 s com pausas e falso começo virou um MP4 final de 31 s em 3,5 a 4 min de máquina (transcrição ~15 s, corte ~20 s, render ~1 min e 50 s, montagem ~30 s), fora o tempo de escrever o roteiro. Para 1 minuto de vídeo final, conte de 6 a 10 min de máquina no leve. Avise a pessoa antes do render.

## 9. Checklist de entrega

- [ ] Corte: nenhuma pausa longa sobrando, nenhuma palavra comida no começo ou no fim de frase, nenhuma tomada repetida.
- [ ] `teste/cortes.jpg`: quadro antes e depois de cada corte sem borrão, duplicação ou pulo; nas emendas o zoom muda.
- [ ] Rosto inteiro em todos os planos; nenhuma palavra cruzando os olhos ou centralizada na cabeça.
- [ ] Nada fora da zona segura (exceto o nome); nome não cobre a boca.
- [ ] B-roll com a legenda por cima, a 1,0x, do assunto certo; créditos passados para a pessoa.
- [ ] Grafia de nomes e marcas como a pessoa informou; palavras duvidosas apontadas para ela.
- [ ] `conferir.py`: quadros iguais ao esperado, vídeo e áudio com a mesma duração, -14 LUFS, pico até -1 dBFS.

## 10. Problemas conhecidos

- **"faces.json foi feito para outro vídeo"** ou **"palavras.txt foi feito com bruto.mp4"**: o corte mudou e algo ficou velho. Rode `cortar.py aplicar` de novo (ele refaz tudo) ou `detectar_cortes.py` e `rastrear_rosto.py`.
- **O corte comeu o fim de uma palavra**: aumente o respiro (`propor --respiro 0.2`) ou ajuste `de`/`ate` daquele corte no json e aplique de novo.
- **Pulo na troca de plano**: rode `detectar_cortes.py` de novo (ele mede o quadro exato com o mesmo leitor do render).
- **Plano sem rosto** (mão na frente, objeto): a câmera segura a última posição conhecida e o `L.iniciar` avisa. Evite texto atrás da cabeça nesse plano.
- **Texto atrás sem recorte no modo completo**: rode `roto_sam2.py auto` depois de mudar o roteiro.
- **Duas pessoas no vídeo**: o motor segue um rosto só (o mais nítido). Avise a pessoa.
- **B-roll mole**: o clipe foi ampliado mais de 1,5x (o `broll.py` avisa). Escolha um candidato em pé ou maior.
- **Memória**: renderize um vídeo de cada vez. Se a máquina travar, `render.py video --workers 2`.
- **Sem algum som**: o mix pula o efeito e lista as vagas que faltaram. `KIT verificar` diz se o pack do kit está completo; para trazer de volta, `KIT reparar` (usa a pasta do kit baixado, se ela ainda existir) ou o instalador rodado de novo a partir do zip.
