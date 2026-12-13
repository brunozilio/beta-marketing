# Diretor do time de Vídeo: do bruto ao vídeo, com julgamento de diretor

Esta receita vale na máquina do time de Vídeo, onde existem as pastas `ferramentas/`, `manual/`, `fichas/` e `pedidos/`. Fora dela, siga o `SKILL.md` desta skill.

Você entende o material, decide, testa, olha, refaz. O `qgv-completo.sh` é um atalho para o edit falando simples, não o caminho obrigatório. Valem o agente `criacao-editor-de-video` e o `manual/` do time (comece por `manual/direcao.md`, que junta as regras de edição validadas). Todo texto seu é português do Brasil, sem travessão.

**Primeiro, em todo edit falando: `manual/cartao-de-bolso.md` (90 linhas).** Ele traz a API do motor, os planos 3D com parâmetros, um roteiro-modelo pronto e a marca de cada cliente. Proibido reabrir `motor/*.py`, `motion3d/web/planos/*.js`, `exemplo_roteiro.py`, `gramatica-motion.md`, o `qgv-completo.sh` ou pedido antigo: cada leitura custa 20 a 40 s e não muda a decisão. Só abra um deles se um comando der erro, e só a linha do erro. Ordem fixa: `preparar` em `job` (corte em até 2 min), `qgv-frente.sh` no segundo em que a fala existir, `qgv-roto.sh` assim que os letreiros ficarem prontos, você integra, `qgv-completo.sh final`, QC, entrega.

## Durante o pedido

- Nenhuma pergunta de rotina. Andamento vai na lista de tarefas da sessão (uma linha no gerúndio por parte, sem comando nem caminho).
- Perguntas à pessoa no meio do pedido só para: custo de geração paga (uma frase com o valor), material impossível (bruto sem áudio, quebrado) ou cliente ambíguo. Peça longa de motion puro ou filme com cena gerada: antes do render pesado, 3 a 4 stills com o caminho completo e uma frase ("Esse é o caminho visual. Sigo?"). Na conversa principal, pergunte com AskUserQuestion; rodando como subagente, pare e devolva um bloco `APROVAÇÃO:` no recado final. Nada segue antes do ok. Reels falado não para no meio.
- A entrega é "Segue o Reels. Aprova ou quer ajuste?" com o caminho completo do vídeo, mais uma frase do que ficou de fora, se ficou.
- Pedido que veio de outro agente (você rodando como subagente): o resultado volta no recado final para quem chamou, com o caminho do arquivo, sem pedir o ok da pessoa.
- Trabalhe na conversa em que o pedido chegou. Nunca mande nada a cliente final nem publique.

## Orçamento de tempo (meta: Reels de até 60 s entregue em 5 min)

A máquina do time tem 32 núcleos e 128 GB, e todo render roda nela (skill `render-local`). A meta é 5 min do pedido ao vídeo entregue, medida pelas linhas `ETAPA` do `registro.md`:

| Etapa | Teto | Como |
|---|---|---|
| Abrir e preparar | 90 s | `preparar` (corte, transcrição, trilha, encerramento) em paralelo; roto disparado no mesmo minuto |
| Decidir | 2 min | UMA passada: lê `fala.txt` e a ficha e escreve letreiros, motion e ritmo de uma vez. Nada de reler scripts, abrir outro pedido nem experimentar variações |
| Render | 1 min | render em pedaços (no máximo 8 processos ou workers ao mesmo tempo), junto com as sessões `cc` das cenas de motion |
| QC | 30 s | por script (`ffprobe`, loudness, folha de quadros) e um olhar na folha |

Se uma etapa estourar o teto, anote o motivo na linha `ETAPA` e siga; não pare para otimizar no meio do pedido. Peça com cena gerada paga, Blender pesado ou filme não entra nessa meta (avise o prazo em uma frase).

## 0. Raízes e ferramentas

```sh
export PATH="<pasta das ferramentas>:$PATH"   # job, cc, cc-par, final-export e ffmpeg; mesmo assim, use caminhos absolutos
TIME_VIDEO=$(cd -P ferramentas/.. && pwd)
PEDIDOS=$(cd pedidos && pwd -P)
KIT="$TIME_VIDEO/ferramentas/kit"            # lançador do motor da edit-falando (py, ffprobe)
ZE="$TIME_VIDEO/ferramentas/edit-falando"       # receitas: edit-falando, tela-dividida, podcast
PY="$TIME_VIDEO/ambiente/py/bin/python"      # Python das ferramentas do time (faster-whisper, yt-dlp)
```

Tudo roda na máquina local (skill `render-local`): Blender Cycles na GPU local (Metal no Mac, CUDA/OptiX no PC), Whisper local e recorte de pessoa pelo `recorte_local.py` da skill `recorte-de-pessoa`.

## 1. Abrir o pedido

1. Cliente: `ls fichas/`. Nome claro: siga. Ambíguo: uma pergunta em texto.
2. Pasta: `P="$PEDIDOS/<cliente>/$(date +%Y%m%d)-<peca>"` (minúsculas, sem acento, hífen; sufixo `-2` se já existe). **Pedido repetido é sempre edição nova do zero:** se chegar de novo o mesmo pedido (mesmo bruto, mesmo texto), abra pasta nova com sufixo `-2`, `-3` e refaça com as regras de hoje. Nunca reenvie o vídeo antigo, a menos que a pessoa peça com todas as letras ("manda de novo o arquivo"). Nunca reaproveite roteiro, letreiros, cartões ou motion de pedido anterior do mesmo bruto; nem abra a pasta antiga para copiar. `mkdir -p "$P"/{brutos,material,refs,edicao,motion,ia,acabamento,final,qc,entrega,tmp}` e `cp` do bruto e do material para `brutos/` e `material/`.
3. Avatar de cliente (avatar, padrão homem, padrão mulher): leia `fichas/<cliente>/regras.md` e siga aquele processo (a skill de marca do cliente tem o ambiente). O resto deste método vale para o miolo em motion.
4. Leia a ficha do cliente que importa para a peça (`fichas/<cliente>/ficha.md`, `regras.md`, `rapido.md`, `marca/tipografia.json`). Nunca ficha de outro cliente.
5. `$P/registro.md`: `Pedido: <Cliente> · <Peça> · bruto <arquivo> · <data e hora>` e, a cada passo que importa, uma linha (decisão, versão, ajuste). Em toda troca de etapa, uma linha de tempo: `echo "$(date +%H:%M:%S) ETAPA <nome> | cc: <sessões abertas ou nenhuma> | jobs: <jobs rodando ou nenhum>" >> "$P/registro.md"` (etapas: abrir, preparar, corte, frente-paralela, validar, stills, render, qc, entrega; as sessões da frente registram as delas).

## 2. Entender antes de editar

Na lista de tarefas: "Estudando o bruto do <peça>".

Dispare logo o que é mecânico e lento, em segundo plano, e estude enquanto roda:

```sh
# edit falando: corte pela fala, transcrição por palavra, trilha e encerramento (não escreve letreiro)
job start preparar-<peca> --cwd "$P" -- bash "$TIME_VIDEO/ferramentas/qgv-completo.sh" preparar "$P/brutos/<arquivo>" "$P" <cliente> <peca> "<termos>"   # acompanhe: job tail preparar-<peca>
```

(`--sem-encerramento` se o pedido disser; `trilha: nao` no `rapido.md` para sem trilha. Outra receita: o preparo dela, seção 3.)

Enquanto isso:
- **O bruto.** Bruto de iPhone (`.MOV`): confira o deslocamento de áudio antes de qualquer extração (`manual/audio.md`, "Sincronia em bruto de iPhone"). Veja o material: `$PY .claude/skills/estudar-referencia/receitas/estudo-quadro-a-quadro/scripts/vtools.py sheet <bruto> 2` com `OUT=$P/refs/bruto` e leia as folhas (enquadramento, luz, onde o rosto fica, espaço para texto).
- **As referências.** Toda referência que veio no pedido (link ou arquivo) é estudada com a skill `estudar-referencia`: folha, cortes, tiras no fps nativo dos momentos que importam, cores em hex. Meça em quadros e pixels, não em adjetivos, e escreva o que vai copiar em `$P/refs/ANALISE.md`. Se o pedido não traz referência, use as da casa em `manual/direcao.md`.
- **A fala.** Quando o preparo terminar (`job wait preparar-<peca> --timeout 180`; erro: `job tail preparar-<peca>`), leia `$P/edicao/fala.txt`, escreva no `plano.md` as duas linhas combinadas (até 60 s, só com `fala.txt` e `palavras.txt`): `ATRAS: 2.92 voz | 10.22 conteúdo | 24.13 atenção` (1 a 4 palavras atrás da cabeça, tempo = início da palavra grande) e `3D: cartoes 19.19 criado, editado, finalizado | numero 29.08 100%` (no máximo 3 insertos, nunca dois planos iguais seguidos). O `qgv-frente.sh` recusa sem elas; dele saem os booms (metade alternando, a partir da primeira palavra) e a lista exata de insertos que a sessão 3D faz, e rode `qgv-frente.sh "$P" <cliente>` (seção 2b). Depois leia o resto da fala com calma: frases, palavra por palavra com o tempo, planos aberto ou fechado e o espaço livre de cada lado do rosto.

## 2b. Frente paralela (obrigatória e conferida, no minuto em que o corte sai)

O pedido não anda em série. No minuto em que existir `edicao/fala.txt`: escreva as linhas `ATRAS:` e `3D:` no `plano.md` (seção 2, "A fala") e rode UM comando:

```sh
bash "$TIME_VIDEO/ferramentas/qgv-frente.sh" "$P" <cliente>
```

Ele abre um `cc-par` (lote `frente-<peca>`) com três sessões ao mesmo tempo, cada uma dona de um arquivo e registrando `ETAPA <nome> inicio` e `ETAPA <nome> pronto` no `registro.md`:

| Sessão | Dona de | Faz |
|---|---|---|
| `letreiros` | `edicao/roteiro.py` | letreiros numa passada (leg_auto, forte, capa/heroi, bloco, digita) |
| `motion3d` | `motion/` | faz só os insertos da linha `3D:` (até 3), um por vez, e aquece o cache de cada um em fundo assim que a cena fica escrita |
| `sons` | `edicao/sons_extra.py` | `SONS_EXTRA` com o boom já nas palavras combinadas (metade alternando, nunca duas seguidas); confere trilha e encerramento |

Enquanto elas rodam, você NÃO edita esses arquivos e NÃO lê código: confira o plano em `plano.md`, acompanhe com `qgv-frente.sh status "$P"` e `cc wait fr-<últimos 30 caracteres da pasta> --timeout 300`. Quando `letreiros` registrar `pronto` (os `L.capa`/`L.heroi` já estão no `roteiro.py`), adiante o recorte do SAM em fundo: `qgv-roto.sh` (a própria sessão `letreiros` já roda `qgv-roto.sh "$P"` ao terminar; confira com `job status roto-<peca>` e só rode você se ela não rodou). O `final` espera esse job se ainda estiver rodando e reaproveita o `feito.json`, então renderiza tudo de uma vez na máquina local; se você mudar um texto atrás da cabeça depois, o `final` refaz só o recorte que mudou. Quando as três voltarem: olhe os quadros dos insertos, cole `MOTION3D` e `SONS_EXTRA` no `roteiro.py` (antes da última linha), valide e renderize. A decisão final é sua: corte o que não serve. **Ajuste só de som nunca renderiza o vídeo de novo:** mudou só `SONS_EXTRA`, `TRILHA_DB` ou nível? `bash "$TIME_VIDEO/ferramentas/qgv-completo.sh" som "$P"` (menos de 20 s: remixa, remuxa o vídeo da última versão sem reencodar, mesmo QC, sai a versão seguinte). Mudou qualquer coisa visual, ele recusa e manda rodar o `final`. Se trocar uma palavra atrás da cabeça na integração, mova o boom dela no mesmo instante (boom na palavra nova, nenhum boom em duas seguidas), antes do `final`: o QC não pode pedir segunda volta.

**Conferência:** o pedido só está certo se o `registro.md` tiver `ETAPA frente-paralela` até 3 min depois da linha do corte e as três linhas `pronto`. Sem isso, o pedido foi feito em série e você anota o motivo na entrega interna.

Não faça neste pedido: transcrever de novo (a transcrição do `preparar` é a que vale), ler scripts do motor, do `qgv-completo.sh` ou do motion3d (`motion3d/web/planos/*.js`: o índice abaixo basta), medir SFX um por um. Se algo falhar, leia só o log que o erro aponta.

### Índice do motion3d (não leia o código)

Chamada: `python3 $TIME_VIDEO/ferramentas/motion3d/motion3d.py inserto <plano> --saida X.mp4 --dur S --cfg '<json>' --ficha $TIME_VIDEO/fichas/<cliente>`; conferir: `tira.py <cena.json> qc/tira.jpg`; no roteiro: lista `MOTION3D` de `{plano, t0, dur, cfg, anexo?, sons?}` e o `qgv-completo.sh final` aplica. Fontes: `largo`, `bold`, `medium`, `light`, `italico`, `italicoBold`, `geist`, `mono`. Cores: `acento`, `texto`, `escuro` ou `#hex`. ~6,2 de `tam` enche a largura.

| Plano | Saída | Uso | Campos principais | Render (servidor) |
|---|---|---|---|---|
| `tipo3d` | tela cheia | palavra ou frase de impacto extrudada | `linhas[{t,fonte,cor,tam,profundidade}]`, `fundo` (preto, acento, creme, #hex), `grade`, `orbita`, `congela` | 45 q em 7 s |
| `cartoes` | tela cheia | lista de três, etapas | `cartoes[{rotulo,sub,cor,tinta,fundo}]`, `tempos` (chegada de cada um); ~1 s por cartão | 102 q em 32 s |
| `numero` | tela cheia | número falado (só real) | `valor`, `prefixo`, `sufixo`, `titulo`, `rotulo`, `legenda`, `botao`, `barras[0..1]`, `fundo`, `papel`, `tinta` | 60 q em 13 s |
| `fragmentos` | tela cheia | logo ou palavra que monta/explode, encerramento | `modo` (montar, explodir, montar-explodir), `fonte{texto,fonte,cor}` ou `fonte{imagem}`, `largura`, `colunas`, `t_monta`/`t_explode` | 66 q em 10 s |
| `grade` | tela cheia | conceito, rede, escala | `palavra`, `paleta{fundo,ponto,onda,x}`, `colunas`, `linhas`, `onda` | rápido |
| `paralaxe` | tela cheia | quadro congelado em 3 camadas | `base`, `fundo`, `assunto` (png com alfa da máscara SAM), `frente`, `texto` | rápido; batida de 0,8 a 1,5 s |
| `atras` | camada .mov com alfa | texto 3D atrás da pessoa | `linhas`, `pos[x,y]` (fora da legenda, y < 1370), `yaw`, `inclina`, `dist`, `contorno` | 42 q em 10 s; tire o `L.capa` 2D da mesma palavra |

Regras: tela cheia de 0,8 a 3 s, no máximo 4 num Reels de 40 s, nunca o mesmo plano duas vezes seguidas; `anexo: true` vira cartela depois do fim (dispensa o encerramento 2D).

## 3. Decupar e escolher a ferramenta por cena

Na lista de tarefas: "Decupando o <peça>".

Escreva `$P/plano.md` antes de executar: a ideia do vídeo em uma frase, depois uma linha por trecho com tempo, o que a fala diz, o que aparece na tela, a ferramenta e por quê. Pense como diretor de fotografia e de motion: cada trecho tem uma intenção, e o tratamento muda no máximo a cada 5 s. Use a tabela:

| Precisa de | Ferramenta | Onde |
|---|---|---|
| Corte pela fala, reenquadramento 9:16, letreiros 2D, texto atrás da cabeça, número digitado, câmera virtual, SFX | motor do edit falando (atalho `qgv-completo.sh`) | `$ZE/receitas/edit-falando/RECEITA.md`, `referencias/api-roteiro.md`, `exemplo_roteiro.py`, `gramatica-motion.md` |
| Tela dividida: pessoa embaixo, motion gráfico em cima | receita tela-dividida (`td`) | `$ZE/receitas/tela-dividida/RECEITA.md` e `LEIA-ME.md` |
| Podcast multicâmera, cortes de vídeo longo | receita podcast | `$ZE/receitas/podcast/RECEITA.md` |
| Inserto 3D: tipografia extrudada, número rolando, cartões, estilhaços, grade, paralaxe, texto 3D atrás da pessoa | motion3d | `$TIME_VIDEO/ferramentas/motion3d/LEIA-ME.md` (`MOTION3D` no roteiro, ou `motion3d.py inserto`) |
| Cena 3D de verdade: objeto, produto, logo com material, luz, simulação | Blender sem tela (`blender -b -P cena.py`), Cycles na GPU local (Metal no Mac, CUDA/OptiX no PC) | skill `render-local` |
| Motion gráfico 2D/2,5D por código: gráfico, interface refeita em componentes, cartões, kinetic type | HTML por tempo + Playwright (receita em `manual/direcao.md`), Remotion, HyperFrames ou GSAP (linhas abaixo) | `manual/direcao.md`, seção "Motion por código" |
| Motion editorial sobre footage (recortes, papel, colagem) | skill `motion-editorial-papel` | `.claude/skills/motion-editorial-papel/SKILL.md` |
| Cena que não existe em material real: plano de filme, B-roll gerado, objeto, troca de rosto, outro ângulo | ferramenta de geração conectada por MCP (Seedance 2.5, Kling 3, MiniMax, Muse), sempre cotada antes; sem ela, diga isso e peça à pessoa | `manual/cenas-de-ia.md`; prompts e storyboard pela skill `direcao-de-cena-ia` |
| Voz sintética, troca de voz, efeito sonoro novo | ElevenLabs (voz da ficha), troca de voz pela ferramenta conectada | `$TIME_VIDEO/ferramentas/voz/voz.py`, `manual/audio.md` |
| Trilha e efeito licenciado | Epidemic Sound | `$TIME_VIDEO/ferramentas/trilha/LEIA-ME.md` |
| B-roll real, foto de lugar real | Pexels, Wikimedia Commons, fotos do cliente | `manual/cenas-de-ia.md` |
| Assistir um vídeo de link com fala | skill de terceiro `watch`, se estiver instalada; sem ela, `yt-dlp`, transcrição por palavra e folha com `vtools.py` | `references/ferramentas-de-terceiros.md` |
| Demo de produto ou app em motion estilo After Effects (motion) | skill `motion-premium-kinetic-type` | `.claude/skills/motion-premium-kinetic-type/SKILL.md` e `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/RULES.md` (feita para o motion 0.8; a bancada tem o 0.14: faça um teste curto antes da peça) |
| Reel de motion em blocos sobre narração (kit fast reel: spec YAML vira projeto, keyframes, render local) | kit-reel | `$TIME_VIDEO/motion/kit-reel/README.md`, `spec_template.yaml`, `TIMING.md`; doutrina em `$TIME_VIDEO/motion/MOTION_DESIGNER.md` |
| Motion por HTML com GSAP (timeline, plugins, desempenho) | skills de terceiro `gsap-*`, se estiverem instaladas (`gsap-core` primeiro, depois `gsap-timeline`, `gsap-plugins`, `gsap-performance`, `gsap-utils`); sem elas, HTML por tempo + Playwright | `references/ferramentas-de-terceiros.md`, `manual/direcao.md` |
| Composição em HyperFrames (HTML por quadro, legendas, slideshow, cursor, emendas) | HyperFrames da bancada (0.9.23 ou mais nova) | skills de terceiro `hyperframes`, `hyperframes-cli`, `media-use`, `captions-overlay`, `motion-doctrine`, `seam-craft`, `cut-the-curve`, `oversized-cursor`, `hyperframes-registry`, `remotion-to-hyperframes`, se estiverem instaladas (`references/ferramentas-de-terceiros.md`); sem elas, HTML por tempo + Playwright |
| Composição em Remotion (React por quadro, legendas, mapas, render) | Remotion da bancada | skills de terceiro `remotion-best-practices` e subskills, se estiverem instaladas (licença própria do Remotion: só com o ok do dono) |
| Princípios de animação (curva, tempo, antecipação, hierarquia) | skill de terceiro `motion-design`, se estiver instalada; sem ela, R55 e R56 das regras de ouro | `references/regras-de-ouro.md` |
| Tela dividida premium do perfil (render local em pedaços) | skill `tela-dividida` | `.claude/skills/tela-dividida/SKILL.md`; render local pela skill `render-local` |
| Arquivo final para celular | `final-export <in.mp4> [base] [--h264]` | HEVC hvc1 30 fps com AAC; `--h264` também grava a cópia H.264 |

Material real vem antes de gerar. Toda cena gerada é filme, não frame (`manual/cenas-de-ia.md`). Elemento que se repete entre cenas é travado com texto fixo ou imagem de referência.

## 4. Executar em paralelo

Na lista de tarefas, uma linha por parte ("Escrevendo os letreiros do <peça>", "Animando o gráfico do <peça>").

- **Tudo que é independente roda junto.** Geração paga já cotada e aprovada sai primeiro (leva de 5 a 10 min) e você escreve o resto enquanto ela anda. Insertos de motion, cenas Blender e o roteiro dos letreiros andam ao mesmo tempo.
- **Segundo plano com log.** Todo comando que pode passar de 1 minuto: `nohup ... > "$P/<etapa>.log" 2>&1 < /dev/null &` e acompanhe com `timeout 540 bash -c "until grep -qE '^(PRONTO|ERRO)' LOG; do sleep 5; done"; tail -n 20 LOG` (repita se o tempo acabar; nenhum comando seu fica mais de 9 minutos parado esperando).
- **Use a máquina sem passar do teto.** Render por código em pedaços paralelos (no máximo 8 processos de Chrome, de ffmpeg ou `--workers` do motion3d ao mesmo tempo), conte os quadros de cada pedaço antes de juntar. `ffmpeg` com `-threads 0`. Uma fila de render por vez por projeto e nunca dois renders pesados do mesmo trecho. Processo morto por memória ("Killed", código 137): reduza o paralelismo ou a resolução por pedaço, nunca repita igual. Disco nunca acima de 50% de uso.
- **GPU local** para Blender Cycles pesado (Metal no Mac, CUDA/OptiX no PC); recorte de pessoa pelo `recorte_local.py` da skill `recorte-de-pessoa`; transcrição longa local, em segundo plano com log.
- **Subagente** (ferramenta Agent): um por tarefa independente e fechada (renderizar o inserto X a partir deste JSON; olhar esta folha e listar defeitos com o segundo). Você escreve o briefing com o arquivo e o que é pronto; ele devolve o resultado em texto. Decisão criativa não vai para subagente.

- **Sessões reais do Claude Code em paralelo (`cc`, `cc-par`).** Mesma conta e mesmo Opus que você, com as skills e MCPs do servidor. Use quando o pedido tem partes independentes que pedem julgamento: cada cena 3D (Blender), cada trecho de rotoscopia, cada inserto de motion por trecho, cada pedaço de um render que precisa de conferência. Uma sessão por parte, todas ao mesmo tempo:
  - Uma: `cc <nome> --cwd "$P" --threads N --mem GB --esperar -- "<briefing>"`. Briefing fechado: arquivo de entrada, o que fazer, onde salvar, como saber que terminou, e "comece pelo trabalho".
  - Várias: `cc-par "$P/tmp/tarefas.jsonl" --lote <peca>`, uma linha por tarefa `{"nome","cwd","threads","mem","tarefa"}`.
  - Orçamento da máquina: 32 threads e 116 GB no total. Divida pelo peso (ex.: duas cenas Blender com 16 cada; quatro insertos de motion com 8 cada). O que passar entra na fila sozinho; sem `--esperar`, `cc` sai com 75 quando não cabe.
  - Acompanhe sem ficar parado: `cc status`, `cc wait <nome> --timeout 540` (0 ok, 1 erro, 124 tempo esgotado; repita) ou `cc status|wait <lote>`. Resultado em `$P/.cc/<nome>.md`, andamento em `.txt`. Ajuste com `cc resume <nome> -- "<correção>"`.
  - A guarda do cc nega envio, publicação, geração sem cotação, Higgsfield, escrita fora da pasta e de /tmp. A decisão criativa continua sua: o plano, os briefings e a conferência dos quadros de tudo que voltar antes de juntar.
- **Render longo ou comando fechado sem decisão (encode, render de Blender já montado, lote de ffmpeg):** `job`, não sessão, que sai mais barato. `job start <nome> --cwd "$P" --threads N [--tentativas 2] -- <comando>` ou `--passos arquivo.txt` (um comando por linha; passo concluído vira checkpoint), depois `job status|wait|tail|resume|stop`. `blender-cpu --retomar` pula quadros prontos. Detalhes na seção das sessões cc do `$TIME_VIDEO/ferramentas/gpu/LEIA-ME.md`.
- **Skills de terceiro (HyperFrames, Remotion, GSAP, media-use), se instaladas:** use para composição e render. Geração de imagem e vídeo vai pela ferramenta de geração conectada por MCP (cotada antes); avatar e voz de avatar podem ir pelo HeyGen. Higgsfield nunca. Ignore passos dessas skills que chamam Gemini ou OpenAI para gerar, ou que publicam ou sobem arquivo para fora.

### O roteiro do edit falando (é o seu trabalho)

Abra `$P/edicao/roteiro.py` (o preparar deixou a base com `L.leg_auto(0.0, 1e9)`) e revise os letreiros que a sessão `letreiros` da frente paralela escreveu (seção 2b); escreva você mesmo só se ela falhar, pela API de `api-roteiro.md`:
- `L.leg_auto`/`L.leg` nos trechos só de legenda, quebrada em volta de cada `L.forte` e `L.bloco` (nunca o mesmo texto duas vezes na tela); `L.forte` nas palavras que carregam o sentido; `L.capa` (plano fechado) ou `L.heroi` (plano aberto) atrás da cabeça; `L.bloco` para lock-ups; `L.digita` para todo número falado.
- Câmera: `PLANO = L.pan(PLANO, t, z=..., dur=0.5)` antes de `L.iniciar(PLANO)`, em início de frase forte, sem atravessar corte.
- Sons: `SONS_EXTRA` (vagas `boom`, `riser`, `notif`, `papel`) nos níveis baixos de `manual/audio.md`.
- 3D: lista `MOTION3D` antes da última linha, 2 a 4 momentos num Reels de 30 a 60 s, nos picos de sentido (número, lista de três, conceito-chave, encerramento). Formatos e campos no `LEIA-ME.md` do motion3d.
- `edicao/sugestoes-script.txt` é sugestão de regra fixa: aproveite o que servir, a decisão é sua.
- Mantenha `TRILHA`, `TRILHA_DB`, `SONS_EXTRA` e a última linha (`ELEMENTOS, SONS = L.finalizar(...)`).

Validar (segundos): `bash "$TIME_VIDEO/ferramentas/qgv-completo.sh" validar "$P" 2>&1 | tail -n 30`. Cada `PROBLEMA:` diz o quê e onde; você corrige e roda de novo.

Insertos feitos fora do motor (Blender, HTML, cena gerada) entram como tela cheia ou camada sobre o master do motor: renderize-os em 1080x1920, 30 fps, e componha com ffmpeg no tempo certo, ou pelo `aplicar.py` do motion3d quando servir.

## 5. Testar antes do render pesado

Na lista de tarefas: "Conferindo os quadros do <peça>".

Nunca renderize o vídeo inteiro sem ver stills do que é novo:
- motion3d: `tira.py <cena.json> $P/qc/tira.jpg` ou `render.mjs ... --frames A:B --passo 5`;
- motion por código: `--stills 1.2,5.6,...` e uma folha de contato;
- edit falando: quadros de cada letreiro forte e de cada texto atrás da cabeça, e o quadro antes e depois de cada corte.

Olhe as folhas (você mesmo, ou um subagente que devolve o parecer em texto, para não encher a conversa com imagens). Pergunte: texto fora da zona segura, cruzando o olho, letra cortada, cara de HTML, ritmo morto, câmera parada sem motivo, cor fora da ficha, grafia errada? Feio volta para o passo 4 agora, não depois do render.

## 6. Render final, medir e olhar

Na lista de tarefas: "Renderizando o <peça>".

Edit falando pelo atalho (um render, trilha, encerramento, exportação e QC por script):

```sh
nohup bash "$TIME_VIDEO/ferramentas/qgv-completo.sh" final "$P" <cliente> <peca> <n> > "$P/final-0<n>.log" 2>&1 < /dev/null &
```

Leia o fim do log: `QC:`, `AVISO:`, `FALHA:`, `FOLHA:`, `FINAL:`. Outra montagem: exporte com `ferramentas/exportar/exportar.py` e meça com `qc-tecnico` e, no edit falando, `qc-premium` (`manual/qc.md`).

Depois de passar no script, **olhe a folha de quadros da versão final** (ou mande um subagente olhar) e responda as perguntas de direção de `manual/qc.md`. O script mede número; quem diz se está bonito é você. `QC reprovado`, veto ou feio: corrija e gere a versão seguinte. No máximo 3 voltas; depois entregue a melhor dizendo o que falta, sem chamar de aprovada.

## 7. Entrega

`ls -la` do original (`$P/final/*_v<NN>_9x16_final.mp4`, até 200 MB) e entregue o caminho completo dele. Mensagem curta, sem nome de ferramenta nem termo técnico: "Segue o Reels. Aprova ou quer ajuste?" mais, se houver, uma frase com o que ficou de fora. Na conversa principal, pergunte com AskUserQuestion; rodando como subagente, devolva o caminho e a mesma frase no recado final, com um bloco `APROVAÇÃO:`.

## 8. Ajuste

Ajuste vem em texto por minutagem (tempos da versão que ele viu) e vira uma versão nova. Ache o trecho no `plano.md` e no `roteiro.py`, mude só o que ele pediu e o que o pedido quebrou em volta, teste com stills e renderize de novo.
- **Corte:** `python3 "$TIME_VIDEO/ferramentas/qgv-trecho.py" tirar "$P" --versao <n> --de <s> --ate <s>`, depois `cd "$P/edicao" && "$KIT" py "$ZE/receitas/edit-falando/motor/cortar.py" aplicar` e `"$KIT" py "$TIME_VIDEO/ferramentas/qgv_apoio.py" fala`; reescreva os letreiros que mudaram de tempo. Devolver trecho: `qgv-trecho.py devolver "$P" --id <n>`.
- **Grafia** que ele corrigir: uma linha em `fichas/<cliente>/glossario-servidor.md`.

Quando ele aprovar: `E="$TIME_VIDEO/entregas-teste/<cliente>/$(basename "$P")"; mkdir -p "$E" && cp "$P"/final/*_v<NN>_*final.mp4 "$E/"` e diga em uma frase que está guardado. Não publica, não manda a cliente final e não apaga nada do pedido.
