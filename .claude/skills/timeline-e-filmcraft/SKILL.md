---
name: timeline-e-filmcraft
description: Monta a timeline multitrilha de uma edição (base de tempo racional, trilhas de vídeo, FX e áudio, emendas com checagem de silêncio, marcadores, efeitos, curvas de câmera e speed ramp, lettering, SFX por hitMs, trilha com ducking e master de loudness) e reúne as pegadinhas de render e som de cada motor de motion. Use quando pedirem "monta a timeline", "timeline da versão", "retoma a edição da v2", "qual motor de motion uso", "render no HyperFrames", "Blender sem tela", "o motion trocou a fonte". Não use para entregar a versão (use `versoes-e-entrega`).
---

# timeline-e-filmcraft

Arquitetura de timeline de edição não linear (NLE) multitrilha, inspirada no FilmCraft e nos motores de motion por
código, gravada num arquivo JSON (por exemplo `timeline.json`) que acompanha cada versão mandada para revisão. Base de
tempo racional (fps e timebase em fração), trilhas V1 a V3, FX e A1 a A3, clipes com a forma de onda e o cutCheck do
silêncio em cada emenda, marcadores de corte, gancho, batida e SFX, efeitos de vídeo e transições, curvas de câmera e de
speed ramp, lettering, SFX alinhados pelo hitMs com gainDb, trilha com ducking e o master de loudness. Use em toda
versão mandada para revisão, ao montar um projeto multitrilha e ao retomar a edição de uma versão anterior pela
timeline. O contrato dos campos está no fim desta página.

## Motion e promo: render e som

Pegadinhas medidas de cada motor de motion e o som do motion. A régua está em `.claude/skills/filme-de-lancamento/references/motion-e-promo.md`; as receitas em `.claude/skills/motion-premium-kinetic-type/references/motion-e-promo-receitas.md`; a infraestrutura de render na seção "Render local" abaixo e na skill `render-local`.

### 1. Escolha do motor

- **HyperFrames** (HTML + GSAP): lançamento de produto, explicativo de app, legendas, recorte de talking head, reel na batida. Sai em H.264: terminar com a exportação final da casa.
- **Remotion**: quando o vídeo precisa ser um template re-renderizável (licença própria, não aberta: uso interno).
- **motion** (`motion-cli`, sem tela): motion em camadas no estilo After Effects sobre o material (máscaras, logo 3D de vidro, o nível do demo v6 da skill `motion-premium-kinetic-type`).
- **Motor canvas/HTML por tempo** com Playwright (receitas `cortes-de-live`, `edicao-premium-3d`, tela dividida, kit-reel): `window.renderFrame(t)` puro, sem animação CSS, vídeo como sequência de JPG trocada por `img.src` + `await img.decode()`.
- **Blender** headless (Cycles): heróis de vidro e cromo, letras 3D, logo 3D; render na GPU local (Metal no Mac, CUDA/OptiX no PC).
- Skills de terceiro `motion-design` e `gsap-timeline`, se estiverem instaladas, para tempo e gosto (sem elas, valem as regras desta seção). Lista e links em `.claude/skills/direcao-de-video/references/ferramentas-de-terceiros.md`.

### 2. HyperFrames: contrato e pegadinhas

A skill de terceiro `hyperframes`, se estiver instalada, traz o contrato completo; o essencial está aqui.

- Contrato: todo elemento com tempo tem `class="clip"`, `data-start` e `data-duration`; uma timeline pausada por composição registrada em `window.__timelines`; nada de `Date.now()`, `Math.random()` sem semente, rede, timers ou `repeat: -1`; nunca animar `display`, `visibility` ou `autoAlpha` num `.clip`; transformar só por GSAP; mídia nunca com `play`, `pause` ou `seek`; todo `<audio>` com `id`; caminhos `assets/…`; gradação, grão e blur em footage via `npx hyperframes media-treatment`, nunca filtro CSS. Conteúdo dentro de 90% do quadro (ação) e texto em 80% (título). Filme acima de ~15 s que conta algo leva música e som nas ações.
- Fluxo: `npx hyperframes check --json`, `snapshot --review`, `REVIEW.md`; render só depois que a pessoa aprova a prévia ou pede o arquivo. O `check` também cobra linha de texto ≥ ~0,5 s + 0,3 s por palavra, última linha ≥ 2 s e tweens da mesma propriedade sem sobreposição. A skill de terceiro envia telemetria de uso.
- Versões: nunca 0.9.19 a 0.9.22 (o fade-in some quando um `set` vem antes do tween); render em pedaços sem diferença de borda a partir da 0.9.40; sorteio fixo no render a partir da 0.9.25; o render se recupera do navegador derrubado refazendo só os quadros que faltam.
- Motion blur (v0.9.41): o modo filter só amacia giro e zoom; o modo capture risca giro de verdade mas deixa fantasma em texto com zoom; transform 3D (perspective, rotationY, z) não gera desfoque nenhum: use x, y, scale e rotation 2D; um `<video>` com `data-start` não pode ficar dentro de wrapper com `data-start`. `data-motion-blur-phase="0"` faz a palavra chegar mais nítida antes do pouso.
- Medido num promo de 15 s: `filter: drop-shadow()` em texto com `background-clip:text` sai como retângulo (fazer a sombra com `text-shadow` num pseudo-elemento duplicado); blur grande de `text-shadow` é cortado pela caixa (sombra longa por extrusão + blurs de até ~14 px e folga de padding); `filter: blur()` acima de ~20 px em imagem que gira deixa emendas (assar o gaussiano offline em PNG com alfa pré-multiplicado); o motion blur nativo desenha cada objeto que se move pela própria caixa (desligar nos planos de vidro, fundo e objetos com sombra grande); blend em camadas grandes que se movem faz retalhos; os impactos da trilha caíram ~0,33 s depois da grade de batidas (abrir a cena no pico do chicote e assentar no impacto real); SFX com `data-start = evento − peak_offset_sec`. Render de 15 s 1080p30 com motion blur ≈ 2 min com `--workers 2`.
- `--chroma-subsampling 444` na camada de motion que ainda vai ser recodificada; `diff --offset` para provar que uma versão nova só mudou o pedido.

### 3. Chromium, Playwright e captura

- Captura pelo CDP com `optimizeForSpeed` é ~2,5x mais rápida que `page.screenshot` em PNG.
- Script do Playwright dentro do projeto que tem o `node_modules` (ou `createRequire`); `chromium.launch()` sem `channel`.
- No servidor sem GPU: tirar as flags de GPU, headless padrão, renderizar quadros em vários processos; SwiftShader é ~10x mais lento que GPU (ícones 3D sem tela: `--use-angle=swiftshader --enable-unsafe-swiftshader`, PNG transparente com `omitBackground`).
- Render por código: renderizar em 8 a 12 segmentos paralelos contando os quadros de cada um; o motor de captura aguenta no máximo ~8 processos dentro de 14 GB.

### 4. ffmpeg nas peças de motion

- `image2pipe` + `tmix` perde quadros calado: `-reinit_filter 0` e `format=rgb24,` no começo do `-vf`; contar os quadros de cada segmento antes de juntar.
- Motion blur por subquadros: 3 subquadros mostram cópias; usar 10 subquadros com obturador 0,65 nas janelas rápidas (ou 1 subquadro a cada ~2,5 px de deslocamento, obturador 180°); carrossel 3D com 10 o tempo todo; whip com 12 subquadros. Motion blur nunca atravessa corte (dupla imagem); no motion, o motion blur de camada fica DESLIGADO (quadro duplicado no corte).
- Grão estoura o arquivo: `noise=c0s=5` + CRF 18 + `-maxrate 30M -bufsize 60M` (c0s 7 com CRF 16 deu 93 Mbps); ou grão borrado (σ ≈ 0,9) trocado a cada 2 quadros (ruído branco por pixel e por quadro leva a 120 Mbps).
- Palavra que sobe de dentro de máscara vaza borrão: opacidade ligada ao progresso.
- `ffmpeg -ss T -i` às vezes cai um quadro antes: para o quadro exato, saltar ~2 s antes e usar `select='gte(n+pre,N)'`, ou recodificar com `-frames:v`. `-shortest` com áudio 0,1 s mais curto corta 3 quadros do fim: `apad` + `-t` explícito. `overlay` com `enable=between(n,a,b)` termina a cobertura 1 quadro antes: renderizar n+1 quadros.
- Zoom lento: escala com 5 casas decimais (com 2, a imagem trava ~9 quadros e pula ~19 px).
- Fps de B-roll: 30 e 60 entram direto; 24, 25 e 50 passam por `minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`; nunca repetir quadro.
- Bruto HDR do iPhone (HLG): `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p` e fps constante antes de tudo.
- Arquivo HEVC sobe ao portal convertido para H.264 (CRF 18, faststart, áudio copiado).

### 5. motion

- Projeto criado vazio e preenchido por script (`--save`); scripts só leem arquivos dentro da pasta do projeto; nomes únicos. Fonte que falta renderiza em outra sem aviso: `motion_FONT_DIRS` exportado no build E no render, conferir com `fc-list`, e ler as linhas `FONT fallback` do log.
- Opacidade de sombra no motion vai de 0 a 100 (valores 0 a 255 fazem halo escuro). Equivalências do After Effects: Deep Glow vira 2 Glows nativos; PixDither vira Noise 4%; Object Matte não existe (pular ou usar o matte feito pelo `recorte_local.py` da skill `recorte-de-pessoa`).
- Olhar um quadro antes do render completo: `motion-cli render-frame --project <proj> --comp <id> --time <t> --max-side 960`.
- Render: parte de 2 s ou mais em pedaços em ProRes 422 HQ, juntados depois (skill `render-local`); uma placa 4K + B-roll 4K estourou a memória duas vezes (código 137): render num processo só, um vídeo por vez. Reel de 9 s leva ~70 s no PC com GPU e 3 a 5x mais só na CPU.

### 6. Blender

- Headless: `blender -b --factory-startup --python <script> -- params.json`; com GPU, ler as preferências de fábrica ANTES de mexer no Cycles e usar o dispositivo da GPU local (METAL no Mac, OPTIX ou CUDA no PC). Cache por hash dos parâmetros e do código do script.
- Cycles na CPU só para 1 quadro de teste; cena com 3 quadros ou mais renderiza na GPU local. Texturas empacotadas no `.blend`.
- Vidro com o azul da marca: `transp_glass=False` e `view='Standard'` (com AgX o azul vira ciano ou branco); extrusão de SVG com escala aplicada antes; cromo precisa do mundo-estúdio. Light linking com coleção bloqueadora deixou um pelo ~10x mais lento (renderizar fundo e personagem em duas passadas); vidro sobre preto precisa de um fundo que responda os raios de transmissão em cinza claro.
- Blender 5.3 tem Vulkan como padrão no Linux: testar render sem tela antes de trocar de versão.

### 7. Som do motion

- **Nenhum som sintetizado por código** (vence qualquer receita que diga o contrário; R68 de `.claude/skills/direcao-de-video/references/regras-de-ouro.md`): todo SFX é arquivo real dos packs das skills (`acervo/sfx-biblioteca/`), do Epidemic ou da geração de som do ElevenLabs; antes de mixar, procurar osciladores e geradores nos scripts de áudio; o pedido a todo subagente diz "zero synthesized SFX"; variar as amostras repetidas. Passos, zumbido de linha e "pop" de vidro único que o pack não tem: ElevenLabs.
- **Trilha**: uma por vídeo, nunca repetida (registro de trilhas usadas em `acervo/trilhas-registro/`); escolhida ANTES do storyboard (ela dita o ritmo: BPM, drop, respiro e final medidos; compasso de 2 s, cortes em múltiplos de 0,5 s); editada para a imagem (respiro antes das viradas, silêncio antes do drop, drop na revelação, fim natural da faixa na cartela); toca contínua (encaixar o vídeo na música, nunca pular trecho); presente no gancho e até o último quadro. Trilha gerada não pode "soar chato": gancho melódico que volta no drop, algo entra ou sai a cada 4 a 8 compassos, arco com a imagem, instrumental, timbre caro, nunca citar artista no prompt (a ElevenLabs recusa); `composition_plan` com seções em ms (prompt cronometrado no gerador não segue a estrutura: 41 s viraram 52,7 s). ElevenLabs Music: uma requisição por vez (429 em paralelo). Os modelos `music_v1` e `eleven_text_to_sound_v2` saem do ar em 31/01/2027 e 01/03/2027.
- **SFX**: um por evento visual ("som sem evento e evento sem som soam amadores"); transiente (o estalo, não o pico) no quadro exato; SFX com `data-start = evento − pico`; nunca o mesmo duas vezes seguidas; nada de 4 sons empilhados no mesmo evento; TODO lettering tem som (snap alternando 3 amostras; tecla real por caractere no número digitado). Níveis de partida com a voz a −14 LUFS: ~−46 dB nas linhas pequenas e −29 dB nas fortes. Buraco de ~15 dB meio segundo antes de corte grande e impacto na palavra mais forte. Transição em 3 camadas (ar ou whoosh de 150 a 400 ms com pico no quadro do corte, impacto com clique de 2 a 4 kHz no corte, cauda de 150 a 500 ms), 6 a 10 dB abaixo da voz.
- **Balanço por receita** (cada um aprovado no seu formato; não copiar entre receitas): promo manifesto com trilha ≈ −7 dB e SFX ≈ −6 dB da voz; demo v6 com música ~8 dB abaixo da voz e cliques de letra a ~−40 dB; showreel com trilha `Lv − 12` LU e ducking −4,5 dB; tela dividida com trilha ~10 dB abaixo; kit-reel com ticks por letra a −35 dB e TP −1,8; promo de ferramenta com o kit "amir" a −10 a −16 dB sob a música. Master: −14 LUFS em loudnorm de 2 passadas; true peak de −1,0 a −1,5 conforme a receita (prévia em AAC 192k: a 128k os cliques estouraram o pico).
- **Voz de locução**: ElevenLabs `eleven_v4` com tags (o v3 soa sem variação), texto escrito como se fala; a voz aprovada não se regenera. De-esser leve na voz de celular e na gerada ainda não é padrão: só com o ok da pessoa.
- **Conferir sempre**: espectro e transcrição do áudio gerado; música até o último quadro (fade só nos 0,4 s finais quando a receita pede); sem cauda tonal longa nem plateia gritando no drop; LUFS e pico medidos com `ffmpeg -i saida.mp4 -af ebur128=peak=true -f null -`. Você não ouve: diga o que mediu e peça para a pessoa ouvir antes de postar.

## Fluxo do trabalho de vídeo

As regras de edição estão nas receitas, em `.claude/skills/direcao-de-video/references/regras-de-ouro.md` e em
`.claude/skills/direcao-de-video/references/contradicoes-resolvidas.md`; aqui está o processo. O detalhe completo do
fluxo (quem é quem, travas, entrega) está em `references/fluxo-de-trabalho.md`.

### 1. Quem pede e quem decide

- Regra dada uma vez vale para sempre, sem precisarem repetir: proponha a gravação no arquivo da skill ou no
  `CLAUDE.md` e grave depois do aceite.
- **Todo pedido de vídeo** (reel, edição, motion, corte, ajuste) vai ao subagente `criacao-editor-de-video`; quem receber pedido de vídeo
  direto delega a ele com a ferramenta Agent.
- **Design é do `criacao-diretor-de-arte`** (carrossel, capa, estático, thumb). O `conteudo-estrategista` faz estratégia e copy e se retira; o
  `conteudo-social-media` orquestra o canal de cada cliente. Cada um no seu papel; em canal de cliente só responde o dono do
  assunto.
- **Exceção do time de Tráfego**: pedido do `trafego-lider` ou do `trafego-diretor-de-criativo` volta direto a quem pediu depois do QC, sem
  aprovação da pessoa responsável, dentro do teto de créditos do pedido; sem teto, pergunte a quem pediu antes de
  gerar.
- O julgamento criativo é do editor: quais palavras viram letreiro, o que vai atrás da cabeça, onde entra motion, 3D,
  B-roll, câmera, ritmo, trilha e efeito. Script executa e validador só aponta.

### 2. Ao receber um pedido

1. Leia só a ficha (skill de marca) do cliente da peça; nunca leve cor, logo, foto, frase, trilha, voz ou material de
   um cliente para outro.
2. **Leia o pedido inteiro** (tarefa do Asana pelo MCP, com descrição, comentários e anexos; mensagens; referências) e
   as lições da receita e do cliente. Diga em uma linha o que vai fazer e quantos vídeos são.
3. Arquivo de fora é copiado para a pasta do pedido antes de ser citado; temporário só dentro da pasta do pedido.
4. **Pedido repetido é edição nova do zero**: nunca reenvie o vídeo antigo nem reaproveite roteiro, letreiros ou motion
   do pedido anterior, salvo pedido explícito. Reel antigo que volta para ajuste é refeito na receita atual.
5. **Escolha a receita** pelo que já foi aprovado para o cliente ou formato. Sem brief, decida pelo que foi aprovado
   antes e diga em que se baseou. Estilo não óbvio: 2 ou 3 testes de 10 s em estilos diferentes, cada um mandado para
   revisão dizendo qual é qual; espere a escolha.
6. **Fila**: no máximo 2 tarefas de edição ao mesmo tempo, por ordem de chegada. Edite 1 vídeo primeiro; só depois de
   aprovado, os outros da mesma tarefa, um por vez. Enquanto um espera revisão, adiante o próximo da fila.
7. **Pergunte só o impossível de decidir sozinho** (bruto sem áudio ou quebrado, cliente ambíguo, gasto de crédito), em
   uma frase. Dúvida que afeta um detalhe não para a tarefa: siga com o resto.

### 3. Etapas por cliente

- Copy + tradução (inglês com português embaixo, por slide, mais a legenda) -> execução (vídeo do editor ou arte do
  `criacao-diretor-de-arte`, usando o texto aprovado sem mudar) -> aprovação final no portal do cliente. O vídeo nunca começa antes da
  copy aprovada nas duas línguas; copy aprovada que mudar exige nova aprovação antes de mexer no vídeo. Toda mensagem
  sobre o conteúdo começa dizendo a etapa, quem está com ele e a próxima ação.
- Versões vão para a revisão da pessoa; só depois do aprovado sobem ao armazenamento do cliente e se comenta no Asana.
- Shorts de episódio: antes, veja se já existe a subtarefa "Shorts" ou "SM SHORTS"; na entrega, comentário
  `FINAL SHORTS` + link na tarefa do episódio no Asana.
- O editor nunca publica.

### 4. Revisão de cada versão

- **Mandar para revisão**: cópia leve (H.264, 1080 de largura, abaixo de 45 MB; meça o pico dela e limite a
  −1,5 dBTP, porque a recodificação leva o pico para perto de 0; acima de 50 MB, recodifique uma cópia a ~4,5 Mbps).
  Entregue o caminho completo do arquivo e peça a aprovação da pessoa (na conversa principal, AskUserQuestion; como
  subagente, bloco `APROVAÇÃO:` no recado final). Junto vão: título igual ao nome do arquivo final (em inglês),
  cliente, nota curta em português (o que mudou e qual lição ficou gravada), brief (o que foi pedido, nas palavras de
  quem pediu, com quem, onde e quando, e se houve direcionamento; sem direcionamento, em que se baseou), links
  (tarefa, pasta dos brutos e, depois da entrega, a pasta final) e a timeline da versão.
- **Ajustes** chegam como notas por minutagem e autor ("[geral] música está alta"). Faça só o que foi pedido, sobre a
  versão anterior (nunca refazer o vídeo), e mande a versão seguinte do mesmo vídeo. Antes da próxima versão, rode a
  skill `melhoria-continua-edicao` (seção 6). Nota de grafia vira linha no glossário do cliente.
- **Anexos nas notas** (imagem, vídeo, áudio ou link) são material que o revisor quer DENTRO do vídeo naquele ponto:
  copie o arquivo para a pasta do pedido; link, baixe (yt-dlp para YouTube, Vimeo e Instagram; Pexels e Drive pelo link
  direto). Não conseguiu: diga na nota e peça outro link, nunca troque por outro material sem avisar. Foto entra no
  estilo do vídeo; diga na nota onde cada anexo entrou.
- **Aprovado**: só então entregue (seção 5). Nada sobe ao armazenamento do cliente, ao portal ou ao Asana, e nada vai ao
  cliente, antes do aprovado explícito de uma pessoa.
- **Uma revisão por vídeo**, com o nome do vídeo; nunca a peça de um vídeo na revisão de outro.

### 5. Depois do aprovado: entregar

- Não conclua a tarefa no Asana (quem fecha é a pessoa responsável). Nomes em inglês, `<Título>_9x16.mp4`, sem v1 ou
  v5 na pasta de entrega.
- **Versão nova no armazenamento do cliente** (skill `versoes-e-entrega`): suba na MESMA pasta do original (nunca na
  raiz do projeto) e empilhe sobre ele para não perder os comentários; confira o selo V2 e os comentários na V1; o
  status "Aprovado" pode não passar para a V2; só então apague a antiga solta.
- No portal vai a prévia leve; na postagem, o original em alta. Reel no portal leva só o vídeo como mídia e a capa no
  campo de capa; sobe com a marcação de quem editou; ajuste do cliente troca no mesmo item. Confira a gravação antes de
  afirmar sucesso. A nota da versão vai ao cliente: nunca ponha nela nome de editor, ferramenta ou agente.
- Arquivo grande por `rclone` com `--drive-chunk-size 512M --transfers 3` e `rclone check`; nunca `rclone link`
  (deixa público).
- **Entrega**: o vídeo em alta com o caminho completo (ou anexado pelo MCP do canal): "Segue o Reels. Aprova ou quer
  ajuste?". Como subagente, a entrega vai no recado final; pedido que veio de outro agente volta a esse agente com o
  arquivo.

### 6. Aprender com cada revisão (sempre)

Toda decisão de revisão e toda correção de uma pessoa: rode a skill `melhoria-continua-edicao` ANTES da próxima versão
ou da entrega.
1. Separe o que vale só para este vídeo do que vale sempre (gosto ou regra de quem revisa, aprovação sem notas).
2. Lição da receita: proponha a edição no arquivo da skill usada (`.claude/skills/<skill>/...`), como regra no presente
   com número e como conferir; mostre a mudança à pessoa e grave com Edit só depois do aceite. Script não muda direto:
   vira proposta para uma pessoa aprovar.
3. Gosto do revisor ou regra do cliente: memória do Claude Code ou skill de marca (regra de uma pessoa fica no nome
   dela), escrito como fato, sem senha nem dado privado.
4. Se a lição muda o manual (regra de ouro, cliente novo, erro que não pode voltar), atualize também a
   `direcao-de-video`.
5. Na nota da versão seguinte, diga qual lição ficou gravada e onde.
- Técnica nova de pesquisa se testa num trecho real lado a lado com o aprovado e fica como observação até aprovar.

### 7. Aprovações e sessões paralelas

- Cada sim é pedido UMA vez, com o custo numa frase; quem pede não aprova o próprio pedido. Pedido sem resposta não
  executa (não pergunte de novo por conta própria). Texto solto ("segue") não libera geração paga: o sim vem da
  pessoa, na resposta à pergunta (AskUserQuestion) ou no ok que quem te chamou repassou.
- **Antes de pedir a alta resolução**, mostre o rascunho como arquivo. "Pode usar a 1ª" = 1ª opção da última pergunta
  visível.
- **Sessões paralelas** pegam o mesmo pedido: no começo e logo antes de gerar ou editar um corte compartilhado, olhe a
  data dos arquivos e os processos rodando; uma nota de coordenação (dono único, reservas) vence uma aprovação antiga;
  releia a nota logo antes de subir, revisar ou postar.
- Nunca afirme ter feito algo sem a prova na mesma sessão; depois de uma compactação do contexto, refaça as provas
  antes de afirmar.
- **Canal por assunto**: no canal de um job só se fala daquele job. Arquivo para o canal vai no Drive compartilhado,
  não na parte privada.
- Mensagem por WhatsApp sem ferramenta de envio conectada: delegue ao subagente `operacao-gerente` o texto exato e peça a resposta
  de volta.

### 8. Render local

Todo render, encode, ffmpeg, Blender e motion roda na máquina local, pela skill `render-local`:

- No máximo 8 processos de ffmpeg ou workers ao mesmo tempo; nunca abrir centenas de ffmpeg de uma vez (enche o disco e
  a RAM e derruba a máquina).
- Blender Cycles usa a GPU local (Metal no Mac, CUDA/OptiX no PC); motion de 2 s ou mais em pedaços em ProRes, juntados
  depois com a contagem de quadros conferida; recorte de pessoa pelo `recorte_local.py` da skill `recorte-de-pessoa`.
- A máquina de trabalho tem no máximo 32 GB de RAM e 16 núcleos, sem swap: passou disso, o processo morre (código 137,
  "Killed"). Não repita igual: reduza o paralelismo ou a resolução por pedaço.
- Uma fila de render por vez: duas filas no mesmo projeto corrompem ou derrubam as duas. Trabalho que pode passar de
  ~20 min roda em segundo plano com log e checkpoints; acompanhe pelo fim do log, nunca com `while pgrep -f` (casa com
  o próprio shell); se cair, retome do último checkpoint.
- Disco nunca acima de 50% de uso (seção 11).
- Na conversa com o cliente, nunca cite comando ou código de erro: só o resultado.

### 9. Geração paga

Material real antes de gerar. Geração paga (cena de IA, imagem, troca de rosto ou de voz) só cotada antes, com o custo
dito numa frase e o ok explícito da pessoa responsável; teto de 10.000 créditos por tarefa, com livro de créditos do
pedido; créditos nunca na tela. Detalhes e preços em `.claude/skills/direcao-de-cena-ia/references/filmes-com-ia.md`.

### 10. Como falar

- Português do Brasil, frases curtas, tom de diretor de produção: sério, cordial, objetivo. **Sem travessão** em nada
  (recado, roteiro, legenda, letreiro, título). Sem emoji em legenda, letreiro ou recado ao cliente.
- Com o cliente, nunca caminho de arquivo, nome de ferramenta, de modelo de IA, de servidor, comando, JSON, id ou erro
  técnico: o resultado em frase natural e o arquivo. Se algo der errado, "Pode deixar, vou resolver" e resolva; peça
  ajuda só se não conseguir.
- Antes de um trabalho demorado, avise numa frase curta ("Deixa eu ver aqui.", "Vou montar e te mando."); pergunta
  simples que já sabe, responda direto.
- Todo link completo, começando com https://, nunca só o domínio nem dentro de negrito.
- Opções sempre numeradas, uma pergunta por vez, a recomendada primeiro.
- Nunca diga "pronto", "aprovado" ou "sincronizado" sem a medida que prova.

### 11. Disco e limpeza

O disco da máquina de trabalho nunca passa de 50% (ler o "Used" do `df -h /`). Antes de baixar brutos, some o tamanho
ao usado; bruto 4K vira intermediário H.264 `-crf 14` logo depois de baixar e o original é apagado quando conferido
(continua no armazenamento do cliente). Depois da entrega aprovada, apague brutos e intermediários e guarde só os
finais (na pasta do pedido ficam `pedido.md`, `registro.md`, `creditos.json`, `qc/` e `entrega/`). Masters ProRes
ficam enquanto houver chance de refazer só o acabamento. Apagar fora das pastas de trabalho do pedido só com ok da
pessoa responsável.

## O contrato da timeline

- Trilhas (`tracks[].kind`): `video`, `motion`, `text`, `fx`, `audio`, `sfx`, `music`.
- Clipes (`clips[].kind`): `footage`, `broll`, `lettering`, `motion`, `3d`, `adjustment`, `voice`, `sfx`, `music`.
- Efeitos (`effects[].category`): `color`, `blur`, `transform`, `transition`, `audio`, `3d`, `text`, `speed`.
- Marcadores (`markers[].kind`): `cut`, `hook`, `beat`, `sfx`, `fx`, `note`, `chapter`.
- Curvas (`speedRamp.points[].easing`): `linear`, `ease`, `smooth`, `whip`.

## Arquivos desta skill

- `references/fluxo-de-trabalho.md`: o fluxo completo do trabalho de vídeo, da chegada do pedido à entrega.
- `references/motion-e-promo-render.md`: as pegadinhas de render e som de cada motor (mesmo conteúdo da seção "Motion
  e promo" acima).

ADS PRO em palestra (`receitas/ads-pro-palestra.md` e a pasta `receitas/ads-pro-palestra/`): reels verticais de
palestra ou entrevista com palavra azul neon e câmera virtual no `motion`.
- `receitas/ads-pro-palestra/README.md`: o que vem na pasta, do que precisa e o que não vem junto.
- `receitas/ads-pro-palestra/references/pipeline.md`, `receitas/ads-pro-palestra/references/style_spec.md`, `receitas/ads-pro-palestra/references/motion.md`, `receitas/ads-pro-palestra/references/plugins_and_fallbacks.md`,
  `receitas/ads-pro-palestra/references/lessons.md`: passo a passo, estilo medido, diferenças do `motion`, plugins e fontes, armadilhas.
- `receitas/ads-pro-palestra/scripts/paths.md`: variáveis e caminhos a adaptar.
- `receitas/ads-pro-palestra/scripts/sync_global.py`, `receitas/ads-pro-palestra/scripts/sync_refine.py`, `receitas/ads-pro-palestra/scripts/sync_check_offsets.py`: sincronia das câmeras com o Zoom.
- `receitas/ads-pro-palestra/scripts/transcribe.py`, `receitas/ads-pro-palestra/scripts/cut_reels.py`, `receitas/ads-pro-palestra/scripts/plate4k.py`: transcrição, corte na forma de onda e placa 4K.
- `receitas/ads-pro-palestra/scripts/shots_grid.py`, `receitas/ads-pro-palestra/scripts/track_head_sam2.py`, `receitas/ads-pro-palestra/scripts/track_face_cpu.py`: posição da cabeça.
- `receitas/ads-pro-palestra/scripts/design3.py`, `receitas/ads-pro-palestra/scripts/build_ae4.jsx`, `receitas/ads-pro-palestra/scripts/build_ec.jsx`, `receitas/ads-pro-palestra/scripts/build.sh`, `receitas/ads-pro-palestra/scripts/render.sh`: design, montagem (After Effects ou
  `motion`) e render.
- `receitas/ads-pro-palestra/scripts/music_scan.py`, `receitas/ads-pro-palestra/scripts/audio_lee.py`, `receitas/ads-pro-palestra/scripts/audio_post.py`, `receitas/ads-pro-palestra/scripts/audio_conform.py`: trilha, stems, níveis e conformação.
- `receitas/ads-pro-palestra/scripts/qa_reel.py`, `receitas/ads-pro-palestra/scripts/check_requirements.py`: QA do reel pronto e pré-checagem.

Depoimento em 9 shorts (`receitas/depoimento-em-9-shorts.parte-1.md`: o padrão de shorts de depoimento no DaVinci;
`receitas/depoimento-em-9-shorts.parte-2.md`: a rodada de notas e a versão seguinte). Scripts em
`receitas/depoimento-em-9-shorts/scripts/`:
- `receitas/depoimento-em-9-shorts/scripts/prepare_audio.py`, `receitas/depoimento-em-9-shorts/scripts/run_transcribe.py`, `receitas/depoimento-em-9-shorts/scripts/sync.py`, `receitas/depoimento-em-9-shorts/scripts/lipsync.py`: áudio, transcrição, sincronia com o áudio mestre e
  atraso de sincronia labial por plano.
- `receitas/depoimento-em-9-shorts/scripts/resolve_spec.py`, `receitas/depoimento-em-9-shorts/scripts/wordtools.py`, `receitas/depoimento-em-9-shorts/scripts/readable.py`: acham as frases da especificação dos shorts nas palavras
  transcritas e geram a transcrição legível.
- `receitas/depoimento-em-9-shorts/scripts/energy_cut.py`, `receitas/depoimento-em-9-shorts/scripts/build_cuts.py`, `receitas/depoimento-em-9-shorts/scripts/check_bounds.py`, `receitas/depoimento-em-9-shorts/scripts/clipcheck.py`, `receitas/depoimento-em-9-shorts/scripts/audit.py`: corte em silêncio real e
  conferência das bordas e das emendas.
- `receitas/depoimento-em-9-shorts/scripts/inspect_pt.py`, `receitas/depoimento-em-9-shorts/scripts/wd.py`, `receitas/depoimento-em-9-shorts/scripts/spec.py`, `receitas/depoimento-em-9-shorts/scripts/trace.py`, `receitas/depoimento-em-9-shorts/scripts/segs.py`: palavras, silêncios, espectrograma e traço de energia em
  volta de um tempo; tabela de trechos.
- `receitas/depoimento-em-9-shorts/scripts/davinci_build.py`, `receitas/depoimento-em-9-shorts/scripts/davinci_audio.py`, `receitas/depoimento-em-9-shorts/scripts/davinci_render.py`, `receitas/depoimento-em-9-shorts/scripts/davinci_apply_lut.py`, `receitas/depoimento-em-9-shorts/scripts/davinci_apply_shot_luts.py`:
  montam, mixam, aplicam LUTs e renderizam dentro do DaVinci Resolve.
- `receitas/depoimento-em-9-shorts/scripts/look.py`, `receitas/depoimento-em-9-shorts/scripts/looks_rec709.py`, `receitas/depoimento-em-9-shorts/scripts/looks_v2.py`, `receitas/depoimento-em-9-shorts/scripts/bake_luts.py`, `receitas/depoimento-em-9-shorts/scripts/shot_trims.py`, `receitas/depoimento-em-9-shorts/scripts/measure_faces.py`,
  `receitas/depoimento-em-9-shorts/scripts/measure_regions.py`, `receitas/depoimento-em-9-shorts/scripts/stills_rec709.py`, `receitas/depoimento-em-9-shorts/scripts/finish.py`: cor (look por câmera, LUTs, exposição por plano, medições de
  pele, stills de validação, acabamento com glow e grão).
- `receitas/depoimento-em-9-shorts/scripts/cutlist.py`, `receitas/depoimento-em-9-shorts/scripts/verify.py`, `receitas/depoimento-em-9-shorts/scripts/proj.py`: CUTLIST, conferência de idioma por short e remendo só de áudio.
- `receitas/depoimento-em-9-shorts/scripts/slog3_grade/README.md` e
  `receitas/depoimento-em-9-shorts/scripts/slog3_grade/x_scarabelli/README.md` (com os scripts dessas pastas): cor de S-Log3 da Sony (medição,
  opções de balanço, bake de LUT, stills e QA).
- `receitas/depoimento-em-9-shorts/templates/shorts_spec.example.py`: exemplo de especificação dos shorts (beats e
  trechos).
