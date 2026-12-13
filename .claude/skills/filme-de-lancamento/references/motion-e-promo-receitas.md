# Motion e promo: as receitas

Cada receita aprovada de motion e de promo, com o que a distingue. A régua e as leis estão em
`.claude/skills/filme-de-lancamento/references/motion-e-promo.md`; o render e o som em
`.claude/skills/filme-de-lancamento/references/motion-e-promo-render.md`. Para usar uma receita, carregue a skill dela
com a ferramenta Skill: aqui está o resumo para escolher e para não repetir erro.

## Qual receita

| Pedido | Receita (skill) |
|---|---|
| filme de lançamento de produto ou recurso (~45 s, 16:9), "igual ao filme do GPT 2.6" | `filme-de-lancamento` (`.claude/skills/filme-de-lancamento/receitas/promo-de-produto.md`) |
| vídeo de divulgação de uma ferramenta do estúdio de IA da agência, "igual ao do Clone"; vídeo de marca de cliente no motor de motion da agência | `filme-de-lancamento` (`.claude/skills/filme-de-lancamento/receitas/promo-de-ferramenta.md`) |
| manifesto narrado com texto cinético, "promo clean", "igual ao lançamento do MAGI-2", estilo "wiive" | `filme-de-lancamento` (`.claude/skills/filme-de-lancamento/receitas/promo-clean-cinema.md`) |
| explicativo animado com personagem 3D que interage com a cena | `animacao-explicativa` |
| explainer de tipografia cinética, motion por cima de talking head no look preto e dourado, "igual ao demo/v6" | `motion-premium-kinetic-type` |
| vídeo vertical já polido pedindo motion "cinema" em que toda palavra vira visual (anúncio, VSL) | `edicao-premium-3d` |
| avatar ou gravação embaixo, motion em cima (vídeo diário do perfil, Reels em tela dividida) | `tela-dividida` (receita original) ou a receita de tela dividida da `edit-falando` (produtizada) |
| vídeo vertical já cortado com lettering prata, zooms, ícones com fundo desfocado e tecla de teclado por palavra | `motion-premium-kinetic-type` |
| colagem editorial estilo Vox sobre clipe já cortado | `motion-editorial-papel` |
| reel de motion por blocos parametrizados (mapa, número, manchete, rosto do avatar) | kit-reel do time (`acervo/qg-video/motion/kit-reel/`) |

## filme-de-lancamento: promo de produto (filme do GPT Image 2.6)

- O produto é o enredo: alguém pede algo simples e o filme constrói uma marca inteira; cada diferencial resolve a
  próxima etapa; cada cena é prova, não promessa. MP4 16:9 1920x1080 30 fps, ~45 s, −14 LUFS, pico −1 dBFS; peças de marca
  (logo vetor, 12 ou mais imagens, GIFs); registro de QA e nota honesta do que é composição.
- Fluxo: provar antes de escrever (tabela "Diferencial | Prova real | Cena | Existe no produto hoje?": sem prova a frase
  não entra; número na tela vale para o que aparece); marca com conceito (cabe numa frase, uma cor, referência cultural
  real); 5 imagens de teste (arquitetura, pessoa, produto, mão, gráfico) antes do lote; objeto recorrente aprovado vira
  referência das peças seguintes; interface real capturada; trilha escolhida antes do storyboard (88 BPM no modelo);
  folha de stills antes do render; zero palavras soltas; entrega em libx264 CRF 15 com tags bt709; QA independente do
  arquivo final; entregar dizendo o que precisa ser decidido antes de publicar, o que não foi conferido (movimento e
  som) e o custo; oferecer 9:16 depois. Custo de referência: ~5.000 créditos na plataforma de IA da agência + US$ 5 de API.
- Regras que mais derrubam: realismo é parecer fotografado de verdade, nunca velho (prédio acabado, embalagem amassada,
  avental sujo reprovam); serviço profissional (café é máquina de expresso); final no logo horizontal oficial (nunca
  ícone quadrado), sem cartão extra; recurso parece o que é (GIF é loop); sem número medido não há número; logo de
  terceiro só com autorização ("×" sugere parceria); efeito com causa.

## filme-de-lancamento: promo de ferramenta (padrão do vídeo do Clone)

- Só JavaScript + Playwright + FFmpeg; nada de After Effects nem vídeo gerado por IA no promo. Interface REAL capturada
  do site do produto (estados preenchidos injetados no DOM do próprio produto); identidade da agência (nunca a da Higgsfield);
  copy curta em PT-BR.
- Motion: zoom, câmera passeando, "a tela vai para trás", motion blur em todo movimento, "pump pump pump" nos cliques.
  Cartela: logo da agência montando + nome do estúdio pequeno + nome da ferramenta grande + "FERRAMENTA EXCLUSIVA" +
  `<site do produto>/<rota>`.
- Storyboard: 8 a 12 quadros-chave em folha ANTES de animar; grade de BPM (premium 100 a 118, hype até ~128); 25 a 32 s,
  16:9 1920x1080 30 fps: gancho (0 a 4 s) → interface voando → passos "01/02" → recurso especial → 3 pumps na batida →
  botão Gerar aceso + progresso → resultado (antes e depois na batida) → recuo da galeria + promessa → cartela.
- Checklist: uma ideia por plano; transições de continuidade, no máximo 2 cortes secos e 1 flash; até 8 a 10 SFX por 30
  s, cada um justificado; música presa ao corte; título nunca sobre interface carregada sem véu de profundidade; nada
  cortado na borda; um acento por vez (periwinkle `#818cf8` / índigo `#4f46e5`, nunca o lima da Higgsfield); só números
  reais do produto; nota honesta do que foi injetado.
- Vídeo de marca de cliente (motor Motion): escolher uma DIREÇÃO (Keynote clean, Editorial luxo, Hype, Produto na
  mão, Mini-filme) sem repetir a última do mesmo cliente; "Mistura" é a direção favorita; prompts de asset no Muse Images
  1.0; uma trilha única por vídeo, editada para a imagem (respiro antes das viradas, silêncio antes do drop, drop na
  revelação do logo, fim natural da faixa na cartela); fecho de logo em peças (símbolo cai com mola, barra desenha, nome
  sobe letra a letra com motion blur, tagline fecha o tracking, brilho passa), nunca em wipe; elementos de vidro e 3D na
  paleta do cliente entram da profundidade (z −700 → 0) com DOF. Fontes da agência: Sora, Manrope, Geist Mono; para cliente,
  uma dupla da biblioteca e nunca fonte sem os acentos do PT-BR.
- Som: nada sintetizado por código. Use o kit de SFX reais "amir" (swishes, pops, hits, cliques de UI, tick de contador)
  a −10 a −16 dB sob a música, Epidemic ou ElevenLabs.

## filme-de-lancamento: promo clean cinema (lançamento do MAGI-2)

- Manifesto narrado de 45 a 55 s (1:1 1080x1080 25 fps padrão, ou 9:16 ou 16:9), roteiro de 100 a 130 palavras em ~12
  falas: problema → virada irônica → "Até agora." → REVELAÇÃO → specs → comparação de preço → "Imagine…" → assinatura;
  uma palavra-chave em bold por frase; números por extenso na voz e em algarismo na tela; specs e preços conferidos no
  fornecedor. O motor reproduz o filme aprovado pixel a pixel: "o look não se reinventa, está no motor".
- Texto: Satoshi, tracking −3,5% do tamanho, creme `#EFE8D2` (nunca branco), ~4% da altura; bold só na palavra-chave;
  sem caixa nem sombra; cada palavra acende no lugar com bloom que assenta em ~5 quadros, 0 a 200 ms ANTES da fala;
  "quando a imagem diz, o texto se cala". Flash creme `#E5DAB7` de 1 a 2 quadros em toda troca de frase; negativo de 1
  quadro; light leak creme no canto inferior direito ~0,5 s antes de sair de um cartão; cartões escuros `#111314` com
  caligrafia fantasma (Great, 3 a 6%); UM único momento de letra gigante; moldura de cantos nas rajadas de specs;
  grão 0,0315 inclusive no texto; push-in lento (1,00 → 1,05) em todo plano. Fecho: logo bold no cartão, fundo de
  nuvens que revela de cima, "já disponível no" + URL datilografada; logo e URL até o último quadro, só 4 quadros
  escurecem.
- Imagens: MAGI-2 pela plataforma de IA da agência (`motor: "magi2"`, 1080p, 16:9, text_to_video, `direcao_de_arte: false`, 4 a 6 s, chave de
  idempotência única por plano), 18 a 22 planos em paralelo; olhar a folha de cada clipe (texto ilegível, CG falso, mãos).
- Som: voz ElevenLabs `eleven_v4` (grave, pt-BR; stability 0,55, similarity 0,8, style 0,2, seed fixa),
  silêncio cortado + `atempo 1.05`; trilha em 3 camadas geradas (bed −9 dB, pulse a partir da revelação −14, resolve no
  "drop" −5) com "respiração presa" entre "Até agora." e a revelação; sub-boom com pitch caindo em cada flash; snap em
  toda palavra que acende sozinha; som "desativar" em toda aparição do nome do produto; riser esticado para 3,0 s com pico
  no flash da revelação. Voz no topo, trilha ≈ −7 dB, SFX ≈ −6 dB da voz; final −14 LUFS / −1 dBTP.
- Regras do formato: destruição rápida fica falsa no motor (efeito = ação física simples e real); nada de freeze no
  "primeiro e último quadro" (do aberto para o close, rampa de velocidade, cortar ~1 s antes do fim ainda em movimento);
  TODO lettering tem SFX; o TTS lê "IA" soletrado (escrever "iá", 3 takes, escolher o de menor pausa); grão 0,0315; nada de
  cauda tonal longa nem plateia "Oh!" no drop; trilha até o último quadro; texto dentro de imagem gerada só por 2 a 5
  quadros.
- Referência "wiive" (manifesto 1080x1080, 44,5 s): 104 cortes/min (gancho ~220/min com rajadas de 2 a 5 quadros, meio
  0,2 a 1,5 s cortando na palavra, promessa 0,8 a 2,3 s); 5 atos de cor (P&B → arquivo colorido → frio → quente com
  película → assinatura escura); voz ~141 palavras/min com pausas de 0,5 a 0,9 s; pad de um acorde a ~−30 dB sob a voz,
  sub-boom 120 → 50 Hz em cada flash; o original está em −18,5 LUFS: mixar para −14. Análise completa:
  `.claude/skills/filme-de-lancamento/receitas/promo-clean-cinema/reference/ANALISE_referencia_wiive.md`.
- Adaptação "ergo" (1:1 25 fps 65 s): onze telas autorais em HTML/canvas capturadas quadro a quadro (nenhuma imagem
  gerada), carvão, creme e verde-sinal, Space Grotesk, uma única letra gigante, claims atribuídos ao fabricante, QA
  programático (quadros, sem congelamento ≥ 1 s, sem preto, −14,0 LUFS, −1,0 dBTP), master H.264 CRF 16 + AAC 320 e
  versão web 7 Mb/s; ajuste só de voz refaz só o áudio.

## motion-premium-kinetic-type (a referência da casa, preto e dourado)

- Explainer de tipografia cinética ou motion sobre talking head; 16:9 1920x1080, comps a 30 fps; export final HEVC
  libx265 CRF 18 `-tag:v hvc1` yuv420p + AAC 256k, faststart; duração = última fala, a música CORTA com a imagem.
- Tipo texturizado e pequeno: Host Grotesk ExtraBold 800 no impacto (tracking −34), Newsreader Italic nas palavras
  elegantes, Inter Tight 600 no apoio, mono para dados; tema escuro com degradê prata + bisel (1,1% da fonte) + sombra
  suave; tema claro com tinta quase preta; glow, vinheta e grão monocromático (0,30 no escuro, 0,18 no claro) sobre tudo.
- Entrada palavra a palavra: digitação letra a letra (0,035 a 0,045 s por letra) com cursor de acento que pisca e
  apaga com letras fantasma que sobem e desfocam a 30%; `wordIn` = fade de 0,10 a 0,14 s + deslize ou mola (~12% de
  overshoot) + blur sumindo em 0,22 s; palavras 1 a 5 quadros antes de ditas.
- Câmera 3D com pivô e dolly, foco animado, deriva constante; cena termina num whip e a próxima abre saindo de um whip
  (corte seco no pico some no motion blur). DOF ligado (abertura 110 a 120, íris de 8 lâminas); vidros flutuantes de
  Blender desfocados em primeiro plano e no fundo; motion blur em toda camada (obturador 270°, 32 amostras, inclusive
  precomps). Fundo claro e escuro alternando por cena; preto e branco + UMA cor de acento. Ritmo ~2 eventos por segundo,
  cenas de 2 a 4 s. Paleta original: GOLD `#D4A55A`, GOLD_HI `#F0CD8A`, GOLD_DEEP `#86602A`; paleta nova = trocar só os
  13 valores do arquivo de paleta.
- Regras da agência para todo vídeo: style frames PRIMEIRO (folha de keyframes cena a cena, esperar aprovação, nenhum
  render antes); nada sobre o rosto do apresentador (overlay entra rápido e SAI); termina na última fala, sem freeze nem
  cartão segurado; exposição e pele originais; nada de card, pílula ou caixa de vidro e nada de glare ou light sweep
  atravessando texto (só se pedirem); contorno de texto com UM traço externo só.
- Render na máquina local pelo `render.sh` (skill `render-local`): no máximo 8 processos ao mesmo tempo e uma fila de
  render por vez; render que pode passar de ~20 min roda em segundo plano com log e checkpoints, acompanhado pelo fim do
  log, nunca com `while pgrep -f` (casa com o próprio shell). A versão para Linux sem tela está em
  `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado/versao-servidor-linux/`.

## edicao-premium-3d (anúncios)

- Vídeo vertical já polido; 9:16 1080x1920, 24 fps, −14 LUFS, TP −1,2; variantes ADS (botão de vidro em cápsula,
  cursor, setas) e FEED (painel de comentários sem logo do Instagram, palavra digitada e publicada); VSL só 9:16 com
  planos de IA curtos.
- **Toda palavra falada aparece** ou leva um visual que a represente (o motor só passa com "palavras sem visual: []");
  cada frase ganha um "mundo" ligado ao significado (lâminas de vidro empilhando em "cada correção virou regra", íris
  que trava em "técnico", odômetro em "10 anos", bússola em "direção", ampulheta em "tempo"); nunca o mesmo truque duas
  vezes seguidas; elementos do próprio produto, nada de ícone genérico.
- Câmera 3D virtual sobre o vídeo original (push, órbita, rack focus, whip); luz motivada por placas reiluminadas do
  quarto (o motor aplica no vídeo real a razão de luminância e a cor da luz nova, sem trocar o fundo); heróis de vidro e
  cromo do Blender entre o quarto e a pessoa, acima do cabelo, com 30 px de folga (nunca a "coroa" colada na cabeça);
  recorte só nos quadros com algo atrás ("na média já tá bom").
- Composição: rosto ~y 830 a 1600; legendas na faixa y 230 a 420; nada na frente do rosto; palavra gigante atrás da
  cabeça só com a base escondida pelo cabelo; glow nunca atrás da cabeça. Tipografia Geist 400 (base), Geist 300 grande,
  Gambetta itálico com degradê branco → gelo (destaque), Newsreader itálico (palavra gigante); nunca letra grossa
  condensada ("nada premium"). Marca: símbolo e logo sempre oficiais; navy `#050915`, azul `#1A4BFF` → `#5C8DFF`, gelo
  `#8FB0FF`; vermelho `#FF3B4E` só para erro.
- Pós: bloom 0,9 a 1,0, grão 0,035 a 0,04; lens flare como transição preferida; no máximo 2 momentos de UI; nunca edição
  "ruim de propósito" (o LOG cru só por pouco tempo, no começo e numa volta).
- Áudio: trilha Epidemic com drop alinhado e vale antes, `Lv − 12` LU com ducking −4,5 dB; SFX só com acento visual
  ("som sem evento e evento sem som soam amadores"). Um render por vez (dois do mesmo vídeo corrompem o arquivo).

## Tela dividida (vídeo do perfil e Reels em tela dividida)

- 1080x1920: pessoa ou avatar embaixo a 1,0x, quadro a quadro (nunca esticar nem repetir quadro; 25 fps se a fonte for
  25); em cima motion gráfico que MOSTRA o assunto de cada frase; a cabeça recortada atravessa a emenda e tudo de cima
  passa por trás; legenda abaixo do queixo, sem caixa, 1 a 3 palavras, entre y 1340 e 1480 (centro ideal ~1434).
- Em cima é gráfico, não texto (nunca a frase repetindo a legenda; no máximo número, rótulo de 1 a 2 palavras ou uma
  palavra de impacto rara). Cada vídeo com outra cara: estilo sem repetir os 3 últimos, fio condutor e transição
  diferentes do anterior, trilha fora das últimas 10, com registro do que já foi usado.
- Gramática da agência: a fala manda no conteúdo e a batida no acento (100 a 128 BPM); painel troca a cada ~1,8 s; gancho com
  primeira mudança antes de 0,5 s; 2 ou 3 telas cheias de 1,5 a 2 s; fio condutor (bola, quadrado ou anel) com física
  (estica, amassa, quica de leve); borrão real (4 subquadros no rápido; 8 no premium e 16 nas janelas rápidas); cor
  chapada alternando claro e escuro; interface refeita em componentes, nunca print cru.
- Estilos fechados (cor por papel): laranja-cobalto, ácido, editorial, clean, noturno; fontes Archivo, Geist, Geist
  Mono. Paletas aprovadas do perfil: branco e azul, navy e teal, grafite e laranja queimado, creme e vinho, off-white e
  verde floresta (hex no kit-reel). Palavra falada em destaque amarela `#F8DE0B` no vídeo do avatar.
- Som: trilha normalizada a −25 LUFS antes de um ducking suave, ficando ~10 dB abaixo da voz (a −32 ou a −20 dB abaixo
  ela some); final −14 LUFS e pico −1,5 dB, completado até o último quadro.
- Conferência: nada em cima repete a fala; o fio nasce e mergulha atrás da cabeça; contraste; nenhuma linha atravessando
  o rosto; recorte sem halo (conferir a 200%), microfone incluído; ícones 3D em PNG com alfa (JPG com `screen` mostra
  quadrado). Detalhes nas skills `tela-dividida` e `edit-falando` (receita tela dividida).

## motion-premium-kinetic-type (estilo "uma casa para destruir")

Vídeo vertical já cortado (talking head + B-roll, imóveis e finanças). Lettering Helvetica Neue: linha pequena branca
Medium + linha grande Heavy em degradê prata (branco → `#ececec` → `#8a8a8c`) ou vermelho para impacto (`#ff4e4e` →
`#e81824` → `#96000e`, no máximo 3 a 4 vezes no vídeo), entrando letra a letra em cascata (~1 quadro por letra, de ~155%
com blur, 2 quadros antes da fala), com sombra e halo escuro largo (sem isso o branco some em céu nublado); punch-ins de
1,0 a 1,15 a 1,30 (nunca acima de ~1,30 em imagem de celular); ícones brancos com o fundo desfocado (entra de baixo,
quebra em cacos, outro se monta); trilha ~11 LU abaixo da voz com drop alinhado a um corte forte; uma tecla de teclado
por palavra; entrega MP4 + stems separados + letterings e ícones em .mov com alfa. Relato honesto: o agente não ouve o
áudio; dizer o que mediu e pedir para ouvir antes de postar.

## Motion editorial estilo Vox (`motion-editorial-papel`)

Regra-mãe: "mostrar uma prova, apontar o detalhe, concluir, nesta ordem. Nada se mexe só para dar dinâmica." Cobertura
de 30 a 40% do clipe (abaixo de 20% fica parado, acima de 50% o rosto some), pelo menos 1,5 s de rosto entre cenas, não
repetir o registro em cenas vizinhas; todo texto em PIL com fonte local, nunca por IA; anotação procedural (círculo,
seta); saídas alternadas (slide, wipe, push) com hold de 8 a 18 quadros; montagem por sobreposição com o MD5 do áudio
igual ao da fonte. Assets por IA: "fundo transparente" não funciona (escolher fundo cinza pela luminância); sempre "no
cast shadow, no text, no glow, no AI-polished look". Método completo na skill `motion-editorial-papel`.

## Kit-reel do time (reel de motion por blocos)

Motor HTML/canvas determinístico com 10 blocos parametrizados por YAML (`hemiciclo`, `numero`, `chips`, `mapa`,
`calendario`, `manchete`, `rosto` do avatar, `foto`, `barras`, `cta`); spec de 10 a 15 min → 3 keyframes para aprovação
→ build com QC → render local em pedaços → mix → prévia 720p e depois master HEVC →
exatamente 1 rodada de QC. Mix: compressor só na voz, trilha em nível fixo com duck por frase, ticks por letra a −35 dB,
−14 LUFS e TP −1,8. O kit fica em `acervo/qg-video/motion/kit-reel/`; a cópia do servidor está incompleta (faltam
fontes, PNGs e o pack de SFX).

## Método de motion da agência (em números)

Corte seco na troca de câmera e movimento só depois (deriva 1,00 → 1,03 a 1,06 ou pan de 1,0 a 1,2 s com
`cubic-bezier(0.72, 0, 0.28, 1)` e motion blur; o pan bom anda 47% da largura em 32 quadros, 15 acelerando e 17
freando); quadro exato do corte medido com o mesmo leitor do render (o salto rápido do ffmpeg cai um quadro antes e o
corte "pisca"); clipe sempre a 1,0x; zoom lento com 5 casas decimais na escala (com 2 casas o valor fica parado ~9
quadros e pula ~19 px); legenda em blocos de 1 a 3 palavras que nunca termina em artigo, preposição ou número solto e
nunca atravessa corte; com legenda embaixo, em cima é imagem; texto atrás da pessoa 4 a 5 vezes por minuto; dados só
reais (só dado de terceiro leva "Fonte:" na tela).

## Vídeo de produto com app real

- **Telas reais do app**: gravar uma tela de cada vez a 30 qps (três ao mesmo tempo a 60 qps estouram a memória);
  escurecer um lado do quadro com UM plano só (dois planos encostados deixam um fio de 1 px); regravar as telas quando a
  interface muda; nenhum SFX sintetizado.
- **Série por função**: cada vídeo é UMA função em profundidade, ~100 s, 7 ou 8 passos no app real, voz primeiro e
  gravação ritmada pelos tempos da voz, o mascote só como guia pequeno, sting de logo de 1,5 s, sem slogan. Gravar
  sempre de um commit fixo; fatos do produto conferidos no código antes da narração. O alinhamento do ElevenLabs atrasa
  depois de cada pausa (até 0,4 s): corrigir pela forma de onda e nunca retimar à mão. Telas públicas com empresa
  fictícia (seed de demonstração com nome de cliente real não aparece) e nada do endereço real do sistema na tela.
- **Filme de recurso para leigo**: conte uma história de negócio, sem seletor CSS nem jargão na tela. Nunca repetir
  trilha entre vídeos da mesma marca (corte novo do mesmo filme pode manter). Nome da marca escrito no texto da voz como
  deve ser lido, e conferido na transcrição.
- **Curta 3D de personagens**: personagens de corpo inteiro, atuando em cenário realista, vários planos e profundidade
  de campo; nunca cabeças em fundo vazio; render final no Blender Cycles na GPU local (Metal no Mac, CUDA/OptiX no PC).
- **Arte 3D de marca**: nada de pixel ou dither; ícones 3D renderizados sem tela no Chromium (SwiftShader) em PNG
  transparente.
- **Filme assinado por uma IA** (ex.: "feito pelo Gemini"): TODA etapa criativa passa por aquela IA (styleframes,
  narração, música, SFX, assets, render); o editor só faz o briefing e revisa.
