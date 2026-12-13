# Promo de ferramenta da plataforma da agência

Padrão: o promo do Clone (`<MARCA>_CLONE_promo_16x9.mp4`, na pasta de trabalho `clone-video` da plataforma). Assista antes de começar um novo: o promo novo iguala ou supera esse nível.

O modelo de código (`engine.html`, `render.mjs`, `capture.mjs`, `audio.html`, `audio.mjs`) e o `node_modules` com Playwright ficam na pasta `clone-video`; não vêm com esta skill. Sem acesso a ela, peça à pessoa.

## Restrições fixas

- Ferramentas: **só JavaScript, Playwright e FFmpeg.** Nada de After Effects, nada de vídeo gerado por IA no promo. Use vídeos que já existem na biblioteca de mídia da plataforma (pelo MCP da plataforma: `buscar_midias`, `listar_geracoes`). Imagem gerada só para asset extra que precise de vidro ou 3D, com cotação antes (`apenas_cotar`) e ok da pessoa.
- **Identidade da marca, nunca a da Higgsfield.** Cores, tipografia e degradês da skill de marca. Copy em PT-BR, na voz da marca (curta, concreta, cinematográfica).
- **Interface real** da ferramenta, capturada ao vivo do site da plataforma, mostrando que funciona em poucos cliques.
- Motion: zoom de entrada e saída, câmera passeando, "a tela vai para trás", motion blur em todo movimento, "pump pump pump" nos cliques. Régua de movimento em `.claude/skills/filme-de-lancamento/references/motion-e-promo.md`.
- Cartela final: logo da marca montando + nome da plataforma pequeno + nome da ferramenta grande + "FERRAMENTA EXCLUSIVA" pequeno (nas ferramentas exclusivas) + `<site da plataforma>/<rota>`.

## Vídeo de marca de cliente (motor Motion)

- Escolha uma **direção**: Keynote clean, Editorial luxo, Hype, Produto na mão ou Mini-filme. Nunca repita a última direção nem o último look do mesmo cliente; ofereça 2 ou 3 quando perguntar. "Mistura" é a direção aprovada como favorita.
- Prompts de asset no **Muse Images 1.0** (`muse-image-1`), não no GPT Image 2.5, MiniMax ou Seedance.
- **Trilha**: uma única por vídeo (ElevenLabs Music, com cotação antes), EDITADA para a imagem com `trilha.trechos` + `trilha.automacao`: respiro antes das viradas; silêncio antes do drop; drop na revelação do logo; fim natural da faixa na cartela.
- Fecho de logo em peças (símbolo cai com mola, barra desenha, nome sobe letra a letra com motion blur, tagline fecha o tracking, brilho passa), nunca em wipe. Elementos de vidro e 3D na paleta do cliente entram da profundidade (z −700 → 0) com DOF.
- Tipografia: promos da própria plataforma ficam em Sora, Manrope e Geist Mono. Para cliente ou outra marca, escolha uma DUPLA da biblioteca de fontes do motor Motion e nunca uma fonte sem os acentos do PT-BR. Para serifas de haste finíssima (tipo Bodoni), acrescente um traço fino da mesma cor (~2% do tamanho).

## Fluxo

1. **Modo.** Premium (uma ideia por plano, transições de continuidade, mapa de ritmo, orçamento de SFX) ou hype; decida pelo brief. Pedido explícito da pessoa ganha.
2. **Pasta de trabalho**: `<ferramenta>-video/` ao lado de `clone-video/`. Copie o modelo de código do Clone e o `node_modules` (Playwright). FFmpeg no PATH.
3. **Sonde a página ao vivo** com Playwright (sem login): árvore do DOM com classes e caixas, entradas e botões, modais abertos (ex.: avatares). Tire um print e olhe.
4. **Mídia**: ache exemplos reais na biblioteca da pessoa pelo MCP da plataforma (ex.: `listar_geracoes` com busca `"@image1"` para pares do Clone; `buscar_midias` com origem `enviados` para entradas). Pareie entrada e saída pelo horário. Baixe com curl do site da plataforma. Extraia sequências JPG a 30 qps: `ffmpeg -i x.mp4 -vf "fps=30,scale=720:1280" -q:v 3 fr/<nome>/%04d.jpg`. Registre nomes e número de quadros em `SEQ` no motor.
5. **Placas** (`capture.mjs`): viewport 1920×1400 a 2x (mais alto, para o estado preenchido não transbordar); esconda pílulas, avisos de login e balão de suporte; injete os estados preenchidos e ativos no DOM com a marcação do próprio produto (leia o componente no repositório); clique nos controles reais para trocar de estado; salve placas + `boxes.json`. Nunca capture vidro transparente como elemento solto (sai corrompido): recorte ou sobreponha em placa opaca.
6. **Quadro de design, depois storyboard.** Pose 8 a 12 quadros-chave parados e revise numa folha ANTES de animar. Grade de BPM pelo modo (premium 100 a 118; hype até ~128; batida n = n × 60 / BPM), ~25 a 32 s, 16:9 1920×1080 30 fps: gancho (0 a 4 s, a "mágica" da ferramenta em um visual + título em 2 linhas) → interface voando → passos "01/02…" com arquivo ou cursor caindo → recurso especial (ex.: carrossel de avatares) → 3 pumps nas batidas → botão Gerar aceso + progresso → resultado (antes e depois, pares nas batidas) → galeria recuando "a tela vai para trás" + frase de promessa → cartela. Anote o storyboard na memória do projeto (`CLAUDE.md` ou memória do Claude Code).
7. **Motor** (`engine.html`): parta do exemplo do Clone; mantenha os ajudantes (keyframes `K`, curvas, `animText`, `camera()`, `toScreen()`, ripple, véus, filtros de glitch, SVG do logo). Troque as cenas. Todo elemento determinístico a partir de `t`.
8. **Revisão por quadros**: `node render.mjs stills 1.0,2.5,...` → folha de contato (xstack) → leia com Read → corrija (legibilidade com véu de DOF, sobreposições, corte na borda) → repita até sair limpo.
9. **Render**: marque em `window.FAST` todo trecho de movimento rápido e rode `node render.mjs video video_mb.mp4 16 6` (~20 a 35 s por segundo de vídeo). Antes, teste 1 s do chicote mais rápido para ver se degrau aparece.
10. **Áudio** (`audio.html` → `node audio.mjs`): reescreva a lista de deixas do ARRANJO nos tempos do storyboard novo (glitch, whoosh, pop, clique, tick, chime, impacto, riser, downlifter; quebras da música nos pumps, drop no resultado, corte + cauda na cartela). Todo SFX de arquivo real (kit "amir" do Clone: `swish_palavra`, `swish_medio`, `swish_agudo`, `swish_leve`, `pop_entrada`, `hit_impacto`, `hit_botao`, `clique_ui_*`, `tick_contador`), a −10 a −16 dB sob a música; nada sintetizado por código (R68 em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Antes da mix, procure osciladores e geradores nos scripts de áudio e falhe se achar. Confira pico pelo `ebur128` abaixo de 0 dBFS e um espectrograma contra os tempos das deixas. O modelo não escuta: diga isso; a pessoa julga a música.
11. **Mux**: `loudnorm=I=-14:TP=-1:LRA=9` na trilha → `ffmpeg -i video_mb.mp4 -i score_norm.wav -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 256k -shortest <MARCA>_<FERRAMENTA>_promo_16x9.mp4`. Confira duração e quadros, faça a folha do arquivo final e entregue com o caminho completo, pedindo a revisão da pessoa. Ofereça o 9:16.
12. **Memória**: registre na memória do projeto o brief, os ids de mídia, o storyboard, o arquivo e o estado.

## Checklist de qualidade

- Uma ideia por plano, herói centralizado, espaço para respirar; nada compete com o título.
- Transições de continuidade por padrão; no máximo 2 cortes secos e 1 quadro de flash (modo premium).
- Orçamento de SFX: no máximo 8 a 10 por 30 s, cada um justificado; música presa ao corte.
- Todo movimento de câmera com curva (expo in-out nos chicotes, expoOut no assentamento) e com blur; nada teletransporta sem um corte na batida.
- Título nunca sobre interface carregada sem o véu de DOF; nada cortado na borda do quadro.
- Um acento por vez (periwinkle `#818cf8` / índigo `#4f46e5`); nunca o lima da Higgsfield.
- Só números reais do produto (preços e créditos como a interface mostra); nada de promessa inventada.
- Nota honesta na entrega: o que foi injetado ou recriado (estados logados, barra de progresso) e o que foi capturado.

## Regra universal: nunca palavra solta

Nenhuma letra ou palavra curta (até 4 letras: I, a, the, to, or, and, my, your, that…) sozinha numa linha de texto na tela, e nenhum texto inteiro de uma palavra curta. Junte com a linha vizinha, ponha como prefixo ao lado da palavra-chave ou tire o letreiro se for só um conector. A quebra automática de linha nunca isola palavra curta. Exceção: termo-chave de destaque grande e colorido. ANTES de renderizar, rode uma checagem automática em todos os letreiros e só renderize com zero.
