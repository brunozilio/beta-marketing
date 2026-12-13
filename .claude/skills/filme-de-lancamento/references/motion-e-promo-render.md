# Motion e promo: render e som

Pegadinhas medidas de cada motor de motion e o som do motion. A régua está em
`.claude/skills/filme-de-lancamento/references/motion-e-promo.md`; as receitas em
`.claude/skills/filme-de-lancamento/references/motion-e-promo-receitas.md`; a infraestrutura de render local na skill
`render-local`.

## 1. Escolha do motor

- **HyperFrames** (HTML + GSAP, pela skill de terceiro `hyperframes`, se estiver instalada; o contrato essencial está na
  seção 2): lançamento de produto, explicativo de app, legendas, recorte de talking head, reel na
  batida. Sai em H.264: terminar com a exportação final da casa.
- **Remotion**: quando o vídeo precisa ser um template re-renderizável (licença própria, não aberta: uso interno).
- **motion** (`motion-cli`, sem tela): motion em camadas no estilo After Effects sobre o material (máscaras,
  logo 3D de vidro, nível do demo-motion v6).
- **Motor canvas/HTML por tempo** com Playwright (receitas `cortes-de-live`, `edicao-premium-3d`, tela dividida,
  kit-reel): `window.renderFrame(t)` puro, sem animação CSS, vídeo como sequência de JPG trocada por `img.src` + `await
  img.decode()`.
- **Blender** headless (Cycles): heróis de vidro e cromo, letras 3D, logo 3D; render na GPU local (Metal no Mac, CUDA/OptiX no PC).
- Skills de terceiros `motion-design` e `gsap-timeline`, se estiverem instaladas, para tempo e gosto; sem elas, valem as
  leis de `motion-e-promo.md`. Lista e links em `.claude/skills/direcao-de-video/references/ferramentas-de-terceiros.md`.

## 2. HyperFrames: contrato e pegadinhas

- Contrato: todo elemento com tempo tem `class="clip"`, `data-start` e `data-duration`; uma timeline pausada por
  composição registrada em `window.__timelines`; nada de `Date.now()`, `Math.random()` sem semente, rede, timers ou
  `repeat: -1`; nunca animar `display`, `visibility` ou `autoAlpha` num `.clip`; transformar só por GSAP; mídia nunca com
  `play`, `pause` ou `seek`; todo `<audio>` com `id`; caminhos `assets/…`; gradação, grão e blur em footage via
  `npx hyperframes media-treatment`, nunca filtro CSS. Conteúdo dentro de 90% do quadro (ação) e texto em 80% (título).
  Filme acima de ~15 s que conta algo leva música e som nas ações.
- Fluxo: `npx hyperframes check --json`, `snapshot --review`, `REVIEW.md`; render só depois que a pessoa aprova a prévia
  ou pede o arquivo. O `check` também cobra linha de texto ≥ ~0,5 s + 0,3 s por palavra, última linha ≥ 2 s e tweens da
  mesma propriedade sem sobreposição. A skill de terceiro envia telemetria de uso.
- Versões: nunca 0.9.19 a 0.9.22 (o fade-in some quando um `set` vem antes do tween); render em pedaços sem diferença de
  borda a partir da 0.9.40; sorteio fixo no render a partir da 0.9.25; o render se recupera do navegador derrubado
  refazendo só os quadros que faltam.
- Motion blur (v0.9.41): o modo filter só amacia giro e zoom; o modo capture risca giro de verdade mas deixa fantasma em
  texto com zoom; transform 3D (perspective, rotationY, z) não gera desfoque nenhum: use x, y, scale e rotation 2D; um
  `<video>` com `data-start` não pode ficar dentro de wrapper com `data-start`. `data-motion-blur-phase="0"` faz a palavra
  chegar mais nítida antes do pouso.
- Medido num promo de 15 s: `filter: drop-shadow()` em texto com `background-clip:text` sai como retângulo (fazer
  a sombra com `text-shadow` num pseudo-elemento duplicado); blur grande de `text-shadow` é cortado pela caixa (sombra
  longa por extrusão + blurs de até ~14 px e folga de padding); `filter: blur()` acima de ~20 px em imagem que gira deixa
  emendas (assar o gaussiano offline em PNG com alfa pré-multiplicado); o motion blur nativo desenha cada objeto que se
  move pela própria caixa (desligar nos planos de vidro, fundo e objetos com sombra grande); blend em camadas grandes que
  se movem faz retalhos; os impactos da trilha caíram ~0,33 s depois da grade de batidas (abrir a cena no pico do chicote
  e assentar no impacto real); SFX com `data-start = evento − peak_offset_sec`. Render de 15 s 1080p30 com motion blur ≈ 2
  min com `--workers 2`.
- `--chroma-subsampling 444` na camada de motion que ainda vai ser recodificada; `diff --offset` para provar que uma versão
  nova só mudou o pedido.

## 3. Chromium, Playwright e captura

- Captura pelo CDP com `optimizeForSpeed` é ~2,5x mais rápida que `page.screenshot` em PNG.
- Script do Playwright dentro do projeto que tem o `node_modules` (ou `createRequire`); `chromium.launch()` sem `channel`.
- No servidor sem GPU: tirar as flags de GPU, headless padrão, renderizar quadros em vários processos; SwiftShader é ~10x
  mais lento que GPU (ícones 3D sem tela: `--use-angle=swiftshader --enable-unsafe-swiftshader`, PNG transparente com
  `omitBackground`).
- Render por código: renderizar em 8 a 12 segmentos paralelos contando os quadros de cada um; o motor de captura aguenta
  no máximo ~8 processos dentro de 14 GB.

## 4. ffmpeg nas peças de motion

- `image2pipe` + `tmix` perde quadros calado: `-reinit_filter 0` e `format=rgb24,` no começo do `-vf`; contar os quadros
  de cada segmento antes de juntar.
- Motion blur por subquadros: 3 subquadros mostram cópias; usar 10 subquadros com obturador 0,65 nas janelas rápidas (ou
  1 subquadro a cada ~2,5 px de deslocamento, obturador 180°); carrossel 3D com 10 o tempo todo; whip com 12 subquadros.
  Motion blur nunca atravessa corte (dupla imagem); no motion em camadas, o motion blur de camada fica
  DESLIGADO (quadro duplicado no corte).
- Grão estoura o arquivo: `noise=c0s=5` + CRF 18 + `-maxrate 30M -bufsize 60M` (c0s 7 com CRF 16 deu 93 Mbps); ou grão
  borrado (σ ≈ 0,9) trocado a cada 2 quadros (ruído branco por pixel e por quadro leva a 120 Mbps).
- Palavra que sobe de dentro de máscara vaza borrão: opacidade ligada ao progresso.
- `ffmpeg -ss T -i` às vezes cai um quadro antes: para o quadro exato, saltar ~2 s antes e usar `select='gte(n+pre,N)'`,
  ou recodificar com `-frames:v`. `-shortest` com áudio 0,1 s mais curto corta 3 quadros do fim: `apad` + `-t` explícito.
  `overlay` com `enable=between(n,a,b)` termina a cobertura 1 quadro antes: renderizar n+1 quadros.
- Zoom lento: escala com 5 casas decimais (com 2, a imagem trava ~9 quadros e pula ~19 px).
- Fps de B-roll: 30 e 60 entram direto; 24, 25 e 50 passam por `minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`;
  nunca repetir quadro.
- Bruto HDR do iPhone (HLG): `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
  e fps constante antes de tudo.
- Arquivo HEVC sobe ao portal convertido para H.264 (CRF 18, faststart, áudio copiado).

## 5. motion

- Projeto criado vazio e preenchido por script (`--save`); scripts só leem arquivos dentro da pasta do projeto; nomes
  únicos. Fonte que falta renderiza em outra sem aviso: `motion_FONT_DIRS` exportado no build E no render, conferir
  com `fc-list`, e ler as linhas `FONT fallback` do log (fonte trocada entre versões vira nota de revisão).
- Opacidade de sombra no motion vai de 0 a 100 (valores 0 a 255 fazem halo escuro). Equivalências do After
  Effects: Deep Glow vira 2 Glows nativos; PixDither vira Noise 4%; Object Matte não existe (pular ou usar o matte feito
  pelo `recorte_local.py` da skill `recorte-de-pessoa`).
- Olhar um quadro antes do render completo: `motion-cli render-frame --project <proj> --comp <id> --time <t>
  --max-side 960`.
- Render: parte de 2 s ou mais em pedaços em ProRes 422 HQ, juntados depois (skill `render-local`); uma placa 4K +
  B-roll 4K estourou a memória duas vezes (código 137): render num processo só, um vídeo por vez. Reel de 9 s leva
  ~70 s no PC com GPU e 3 a 5x mais só na CPU.

## 6. Blender

- Headless: `blender -b --factory-startup --python <script> -- params.json`; com GPU, ler as preferências de fábrica ANTES
  de mexer no Cycles e usar o dispositivo da GPU local (METAL no Mac, OPTIX ou CUDA no PC). Cache por hash dos parâmetros
  e do código do script.
- Cycles na CPU só para 1 quadro de teste; cena com 3 quadros ou mais renderiza na GPU local. Texturas empacotadas no
  `.blend`.
- Vidro com o azul da marca: `transp_glass=False` e `view='Standard'` (com AgX o azul vira ciano ou branco); extrusão de
  SVG com escala aplicada antes; cromo precisa do mundo-estúdio. Light linking com coleção bloqueadora deixou um pelo ~10x
  mais lento (renderizar fundo e personagem em duas passadas); vidro sobre preto precisa de um fundo que responda os raios
  de transmissão em cinza claro.
- Blender 5.3 tem Vulkan como padrão no Linux: testar render sem tela antes de trocar de versão.

## 7. Som do motion

- **Nenhum som sintetizado por código** (R68 em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`; vence
  qualquer receita que diga o contrário):
  todo SFX é arquivo real dos packs das skills, do Epidemic ou da geração de som do ElevenLabs; antes de mixar, procurar
  osciladores e geradores nos scripts de áudio; brief de todo ajudante diz "zero synthesized SFX"; variar as amostras
  repetidas. Passos, zumbido de linha e "pop" de vidro único que o pack não tem: ElevenLabs.
- **Trilha**: uma por vídeo, nunca repetida (registro de trilhas usadas em `acervo/trilhas-registro/`); escolhida
  ANTES do storyboard (ela dita o ritmo: BPM, drop, respiro e final medidos; compasso de 2 s, cortes em múltiplos de 0,5
  s); editada para a imagem (respiro antes das viradas, silêncio antes do drop, drop na revelação, fim natural da faixa na
  cartela); toca contínua (encaixar o vídeo na música, nunca pular trecho); presente no gancho e até o último quadro.
  Trilha gerada não pode "soar chato": gancho melódico que volta no drop, algo entra ou sai a cada 4 a 8 compassos, arco
  com a imagem, instrumental, timbre caro, nunca citar artista no prompt (a ElevenLabs recusa); `composition_plan` com
  seções em ms (prompt cronometrado no gerador não segue a estrutura: 41 s viraram 52,7 s). ElevenLabs Music: uma
  requisição por vez (429 em paralelo). Os modelos `music_v1` e `eleven_text_to_sound_v2` saem do ar em 31/01/2027 e
  01/03/2027.
- **SFX**: um por evento visual ("som sem evento e evento sem som soam amadores"); transiente (o estalo, não o pico) no
  quadro exato; SFX com `data-start = evento − pico`; nunca o mesmo duas vezes seguidas; nada de 4 sons empilhados no
  mesmo evento; TODO lettering tem som (snap alternando 3 amostras; tecla real por caractere no número digitado). Níveis de
  partida com a voz a −14 LUFS: ~−46 dB nas linhas pequenas e −29 dB nas fortes; na dúvida, mais baixo (os sons de letreiro costumam
  descer mais de 50% desses pontos de partida, e os outros 20%). Buraco de ~15 dB meio segundo antes de corte grande e
  impacto na palavra mais forte. Transição em 3 camadas (ar ou whoosh de 150 a 400 ms com pico no quadro do corte,
  impacto com clique de 2 a 4 kHz no corte, cauda de 150 a 500 ms), 6 a 10 dB abaixo da voz.
- **Balanço por receita** (cada um aprovado no seu formato; não copiar entre receitas): promo manifesto com trilha ≈ −7 dB
  e SFX ≈ −6 dB da voz; demo v6 com música ~8 dB abaixo da voz e cliques de letra a ~−40 dB; showreel com trilha `Lv − 12`
  LU e ducking −4,5 dB; tela dividida com trilha ~10 dB abaixo; kit-reel com ticks por letra a −35 dB e TP −1,8; promo de
  ferramenta com o kit "amir" a −10 a −16 dB sob a música. Master: −14 LUFS em loudnorm de 2 passadas; true peak de −1,0 a
  −1,5 conforme a receita (prévia em AAC 192k: a 128k os cliques estouraram o pico).
- **Voz de locução**: ElevenLabs `eleven_v4` com tags (o v3 soa sem variação), texto escrito como se fala; a voz
  aprovada não se regenera; de-esser leve na voz de celular e na gerada só com ok da pessoa (proposta ainda não aprovada).
- **Conferir sempre**: espectro e transcrição do áudio gerado; música até o último quadro (fade só nos 0,4 s finais quando
  a receita pede); sem cauda tonal longa nem plateia gritando no drop; LUFS e pico medidos com
  `ffmpeg -i saida.mp4 -af ebur128=peak=true -f null -`. O agente não ouve: dizer o que mediu e pedir para ouvir antes de
  postar.
