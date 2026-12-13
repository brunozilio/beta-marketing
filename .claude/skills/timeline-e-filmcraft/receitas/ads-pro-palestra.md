# ADS PRO em palestra e entrevista (motor `motion`)

Reels verticais (1080x1920, 25 fps) a partir de palestra ou entrevista gravada com uma ou mais câmeras e, se houver,
gravador Zoom: letreiros palavra por palavra, palavra grande em azul neon, câmera virtual que segue a cabeça, blur
cards (fundo desfocado com a palavra nítida), trilha e SFX. Roda sem tela e sem GPU no `motion` (`motion-cli` 0.24,
motor compatível com o After Effects). O look e os números estão em `receitas/ads-pro-palestra/references/style_spec.md`,
o passo a passo completo em `receitas/ads-pro-palestra/references/pipeline.md` e as armadilhas em
`receitas/ads-pro-palestra/references/lessons.md` (escritos para o After Effects; o que muda no `motion` está em
`receitas/ads-pro-palestra/references/motion.md`). Plugins pagos e fontes licenciadas:
`receitas/ads-pro-palestra/references/plugins_and_fallbacks.md`. Variáveis e caminhos:
`receitas/ads-pro-palestra/scripts/paths.md`.

**Antes de começar:** os scripts desta pasta (`receitas/ads-pro-palestra/scripts/design3.py`, `receitas/ads-pro-palestra/scripts/build_ec.jsx`, `receitas/ads-pro-palestra/scripts/audio_lee.py`) montam a base do look. O
padrão aprovado (seção "Padrão aprovado" abaixo) foi feito com a versão 3D do pipeline do editor (`design_v3.py`,
`orbit3d.py`, `build_ec_3d.jsx`, `mix_lee.py` e os scripts de QA citados adiante), que **não** está nesta receita.
Se esses scripts não estiverem na pasta do trabalho, aplique as regras à mão (em `scenes.py`, no `job.json` e na
mixagem), faça as conferências descritas e diga à pessoa que o reel saiu da base, não do pipeline 3D.

## Ferramentas

- `motion-cli` 0.24.1 no PATH (ou na variável `motion`).
- ffmpeg e um Python com numpy, opencv (FaceDetectorYN), Pillow e faster-whisper.
- Fontes: as gratuitas parecidas (Montserrat, DM Serif Display, Playfair Display, Plus Jakarta Sans, Inter) instaladas
  para o usuário que renderiza, na pasta apontada por `LEE_FONTS` (+ `fc-cache`). As licenciadas (CF, Awesome Serif,
  PP Editorial New, Helvetica Neue) só entram com `LEE_LICENSED_FONTS=1`.

## Fluxo (uma pasta por reel: `<work>/<tag>/`)

1. **Sincronizar** as câmeras (e o Zoom, se houver): `receitas/ads-pro-palestra/scripts/sync_global.py`, `receitas/ads-pro-palestra/scripts/sync_refine.py`, `receitas/ads-pro-palestra/scripts/sync_check_offsets.py`.
2. **Transcrever** com tempo por palavra (`receitas/ads-pro-palestra/scripts/transcribe.py`; na CPU, `device="cpu", compute_type="int8"`). O Whisper
   adianta as palavras: nunca corte nos tempos dele.
3. **Escolher os reels**: os melhores trechos (gancho + pensamento completo), a câmera fechada primeiro. Em
   entrevista, um reel por pergunta.
4. **Cortar na forma de onda** (lógica do `receitas/ads-pro-palestra/scripts/cut_reels.py`: cortes de áudio presos aos vales de energia, fades de 12 ms,
   trechos contíguos juntados, ganho fixo para -16 LUFS). Retranscreva cada corte: palavra faltando é erro de corte.
5. **Placa**: lógica do `receitas/ads-pro-palestra/scripts/plate4k.py` -> `<tag>/plate_g.mp4` (3840x2160, curvas + saturação, **25 fps**, libx264 crf 16)
   e `<tag>/voice.wav`. Escreva `<tag>/words.json` (`[{t, w, e}]`, tempo do reel, alinhamento forçado quando der).
6. **Caminho da cabeça**: `python receitas/ads-pro-palestra/scripts/track_face_cpu.py <work>/<tag>` -> `track_sam.json`
   (+ `anno.json` do track quando não houver pontos à mão). Olhe um quadro por plano (`receitas/ads-pro-palestra/scripts/shots_grid.py`) e corrija
   `anno.json` à mão onde o rosto é pequeno ou há duas pessoas no quadro.
7. **Cenas e letreiros**: escreva `<tag>/scenes.py` (`CARDS = [...]` para os blur cards), depois
   `LEE_WORK=<work> python receitas/ads-pro-palestra/scripts/design3.py <tag>` -> `job.json` (precisa imprimir
   `problems: 0`).
8. **Montar**: `bash receitas/ads-pro-palestra/scripts/build.sh <work> <tag>` -> `<tag>/reel.ecproj` (linhas de log
   `FONT fallback`, `FALLBACK`, `scene N ok`).
9. **Olhar antes de renderizar tudo**: `motion-cli render-frame --project <tag>/reel.ecproj --comp <id> --time <t>
   --max-side 960 --out f.png` nas palavras grandes e nos movimentos de câmera; compare com um reel já aprovado do
   mesmo cliente. Corrija `scenes.py` e remonte.
10. **Trilha e SFX** (`receitas/ads-pro-palestra/scripts/audio_lee.py`, `receitas/ads-pro-palestra/scripts/audio_post.py`: digitação nos letreiros, whoosh nos movimentos, hit, riser,
    trilha abaixando sob a fala) -> `<tag>/mix.wav`. Níveis na seção "Som".
11. **Render**: `bash receitas/ads-pro-palestra/scripts/render.sh <work> <tag>` -> `<tag>/<tag>_final.mp4` (H.264
    1080x1920 25 fps, -14 LUFS, TP < -1).
12. **QA**: `python receitas/ads-pro-palestra/scripts/qa_reel.py <tag>_final.mp4 <work>/<tag>` termina em `QA OK`
    (formato, loudness, quadros pretos, toda palavra presente). Depois, as conferências da seção "QA obrigatória".

## Regras fixas

- Corte nunca dentro de palavra: decidido na forma de onda. Palavra entra quando é falada. Nada nos 25% de baixo,
  110 px de folga das laterais.
- Relate o que foi medido e o que foi só olhado, todo fallback que o build registrou e o que não foi feito (palavra
  atrás da cabeça por roto, overlay de dinheiro e ajuste fino de texto à mão são extras manuais).
- O texto do letreiro fica na língua da fala; com o time, fale em português.
- Nada de "cara de HTML" (mundo azul chapado o tempo todo, pessoa recortada o vídeo inteiro, cartões e caixas de
  interface). O look é motion design: placa natural do próprio fundo da pessoa (parede estendida em cima), recorte ou
  elemento extra só em momentos pontuais, letreiros desta receita e B-rolls.
- Reel no look antigo (glow azul pesado, legenda que troca no lugar) que volta para ajuste é refeito inteiro no padrão
  aprovado, com os mesmos cortes; nunca remendado no look antigo.

## Padrão aprovado (ordem do pipeline 3D)

`medir_rostos.py` + `corrigir_track_rosto.py` onde o rosto diverge do track -> `design_v3.py` -> `ajustar_dof.py` nos
cards que não leem desfocados -> `cabeca_cards.py <reel> 260` -> `CARD_YAW` + `orbit3d.py` -> `build_ec_3d.jsx` ->
`post_caption_shadow.jsx` -> mixagem (`mix_lee.py`) -> render -> QA (folha com a cabeça inteira, retranscrição,
-14 LUFS, TP < -1). As regras abaixo são o que esse pipeline aplica; sem ele, aplique-as à mão.

### Corte e fala

- Nenhuma sobra de falso começo ("it's a", "I mean", "um"): ouça 1 s antes de cada frase e corte na forma de onda.
- A borda de cada trecho vai no silêncio DEPOIS da última palavra da frase, não no primeiro silêncio: rode
  `.claude/skills/corte-pela-forma-de-onda/scripts/onda.py` 1 s depois do fim de cada trecho do plano.
- Fim do reel: termina no vale entre a última palavra e a seguinte, sem nenhuma sílaba da frase seguinte, borda em
  quadro inteiro e afade de ~50 ms. Depois da última palavra só pode haver ambiente.
- O `words.json` vem de alinhamento forçado com o texto: ele mostra a palavra mesmo quando ela não está no áudio. Toda
  palavra que a retranscrição não confirma se confere ouvindo o trecho no `voice.wav` e no bruto; se falta no
  `voice.wav` e existe no bruto, é corte. Conserte inserindo os quadros e o áudio do bruto na emenda (deslocando
  words, track, anno e cenas) e confira que só a cena da emenda mudou.
- Gaguejo do próprio orador ("that person is, isn't even") fica no áudio e sai do letreiro.
- Gancho emenda no corpo SEM pausa: pode ter um hit na emenda, mas o vídeo é contínuo, nem que corte parte da fala.

### Letreiros

- O letreiro de cada cena traz TODAS as palavras faladas nela, em ordem (só saem falso começo e gaguejo), e cada linha
  entra na primeira palavra dela.
- Palavra de destaque é a que carrega o sentido ("choice", "benefit"), nunca um conector ("for", "and", "the").
- Palavra grande nunca pequena nem embaixo do queixo: acima dos ombros, fora do rosto, grande o bastante para ler no
  celular.
- Palavra grande azul: azul claro com rampa clara em cima, entrada com blur, brilho azul suave (2 Glows nativos no
  lugar do Deep Glow 2: glow 1 limiar 70 / raio 60 / intensidade 0,18, glow 2 limiar 80 / raio 10 / intensidade 0,25,
  já no `receitas/ads-pro-palestra/scripts/build_ec.jsx`), Light Sweep acendendo só quando a palavra pousa, sombra navy fraquíssima, sem Drop Shadow
  preto largo.
- Entrada preferida da palavra azul: a do "touch" (`big_ed`: itálico, letras em cascata a 35 ms, vindo de baixo à
  direita, girando 25°) em mais da metade das palavras azuis (ex.: 6 de 10), alternando com a entrada de blur
  (`big_aws`); nada de `big_art`.
- Palavra azul longa a menos de ~0,6 s do corte usa `big_aws`: a cascata do `big_ed` não termina.
- Sombras: no `motion` a opacidade da sombra vai de 0 a 100 (valores de 0 a 255 saturam e fazem halo escuro). Drop
  Shadows dos letreiros brancos com opacidade 65; sombra da palavra azul 16. Na folha de quadros, nenhum halo escuro em
  volta das letras.
- Palavras grandes brancas (com glow) usam degradê vertical do branco (topo) para cinza escuro (base), nunca branco
  chapado, sem trocar a fonte. Na serifada (`big_aws`), o aviso `FONT fallback AwesomeSerif-BoldExtraTall ->
  DMSerifDisplay-Regular` é o esperado sem as fontes licenciadas; o erro é cair em fonte SEM serifa.
- Folga das ascendentes: palavra `big_ed` com ascendentes altas (h d l t b f k) e palavra grande que começa com
  maiúscula ganham `ASC_GAP = 0.12 * px` acima. Linha `ed` seguida de linha `sm_pjs` fica apertada: blocos separados.
- Tempo de leitura: nenhum letreiro troca no lugar (bloco só de `ed` vira legenda que troca; ponha a 1ª linha em
  `sm_pjs` para empilhar), linhas curtas se juntam, punch-in virtual só em começo de frase, até a última palavra de cada
  letreiro ficar pelo menos ~0,45 s na tela. Frase inteira empilhada num bloco só, na cena que começa no início dela.
- O tempo de um letreiro começa na palavra alinhada que É o primeiro token dele, nunca na palavra mais próxima do `t`.
- Deslize lateral da câmera (truck) leva o bloco antigo junto: a última palavra do bloco antigo fica pelo menos 0,45 s
  na tela antes do deslize (`TRUCK_HOLD`). Linhas do bloco novo que entrariam no meio do deslize esperam a câmera (no
  máximo 0,35 s, sem tirar os 0,5 s da própria última palavra).
- Gancho: o dolly-in (x1,36) aumenta o texto junto, então a largura máxima do bloco do gancho é dividida por 1,22
  (`HOOK_W`). Gancho de duas palavras numa linha só: `HOOK_W = 1.45`; empilhar as duas palavras grandes fica enorme.
- Bloco C fora da boca: `C_DROP = {cena: px}` no `scenes.py` desce o bloco. Em cena de fala sem desfoque, blocos C
  ~300 px abaixo do queixo. Webcam de live: `C_DROP` -700 nas cenas de fala (letreiro acima da cabeça) e -250 nos
  cards, sem a etapa `cabeca_cards`.
- Nada de bloco L/R num punch-in de escala >= 1,3: corta o rosto. Em 1,3 ou mais, bloco C empilhado; troca de lado só
  em 1,15 a 1,2.

### Câmera e blur cards

- Nada de plano parado: a câmera virtual sempre se move (segue a cabeça, puxa para o letreiro) e não há trecho sem
  letreiro.
- Motion blur de camada DESLIGADO no `motion` (fazia quadro duplicado no corte; já no `receitas/ads-pro-palestra/scripts/build_ec.jsx`). Confira cada
  corte quadro a quadro.
- A câmera nunca segue o ponto da PRÓXIMA tomada (o follow ignora pontos >= t1 - 0,02 s): câmera parada até o corte.
- Punch-in virtual pode ser movimento em vez de corte seco: `MOVE_IN = {cena: 0.8}` leva a câmera do enquadramento
  anterior ao novo em 0,8 s com ease 70/70. Use quando dois cortes secos seguidos na mesma tomada ficam bruscos. Limite
  de `MOVE_IN` no meio de uma frase corta o bloco anterior.
- Órbita 3D (o vídeo muda de ângulo) só nos blur cards (fundo desfocado + palavra grande nítida): ~15 a 18° de lado e
  ~6 a 7° de cima na abertura, ~11 a 14° de lado e ~2,5 a 4° de cima por troca de bloco, rolagem 1 a 2°. Nas cenas
  nítidas a câmera só desliza em posição (rotação X/Y/Z = 0, sem rolagem): no `job.json` só blur cards têm
  `pos`/`poi`/`yaw`/`roll`.
- Cada blur card (exceto o do gancho) inclina bem para UM lado, alternando o lado entre cards (ex.: yaw de -1° a +6°
  na cena, `CARD_YAW=7:-1.0:6.0`). Se o `orbit3d` reportar `angle scale` < 0,7 num card, empurre o card (escala em
  `scenes.py`, ex.: 1,2 -> 1,38).
- Na órbita do blur card o PIVÔ é o bloco de texto, não o rosto: o texto fica parado na tela e o fundo gira.
- O fundo do card só desfoca quando o primeiro texto ENTRA, nunca no corte.
- Todo blur card tem que ler desfocado: se um parece sem profundidade, abertura x1,6 e rampa de 0,35 s. Mas o rosto
  precisa continuar legível: desfoque no quadro inteiro (rosto junto) é lido como "câmera de baixa qualidade". Olhe o
  quadro mais desfocado de cada card: se o rosto não se lê, baixe o desfoque.
- Card com todo o texto no caminho do rosto fica sem profundidade de campo: divida em dois blocos C (cada um ganha
  paralaxe e foco real) ou diminua a linha mais larga (`sm_pjs`) até o design dar "parallax".
- Card de câmera B apertado: escala 1,6 a 1,7 (1,5 derruba a órbita e corta o rosto em L/R), blocos C descidos com
  `C_DROP` (~260 px em 1,6) para o texto ficar no queixo ou pescoço, não na boca.
- Card desfocado leva um bloco só (C), no plano do foco, e a animação acompanha a fala.

### Cabeça e enquadramento

- Nunca cortar a cabeça: o track pode ficar no corpo. Antes de montar, meça o centro do rosto (YuNet) e, onde ele
  diverge do track ou do ponto à mão do card em mais de ~100 px (4K), corrija o track nesse trecho e refaça o design.
- Nos blur cards o zoom (até ~1,56) sobe o rosto para fora do quadro: suba a câmera até o topo do rosto ficar
  >= 260 px abaixo da borda e desloque os letreiros do card juntos.
- Na folha de quadros, a cabeça inteira (testa e cabelo) aparece com folga em cima em toda cena, e o rosto fica
  inteiro e centrado nos cards.

### Single-cam e B-roll

- Talking head de uma câmera: 4 a 5 B-rolls gratuitos (Mixkit ou Pexels) por 35 a 70 s, nas frases que ilustram a
  fala (família, médico, papéis, pai e filho). Bloco L/R numa cena que vira B-roll passa a C.
- Texto branco não lê sobre B-roll claro (papel branco): troque o clipe. B-roll com fundo preto e objeto pequeno
  (notas caindo) fica vazio no 9:16: escolha plano cheio.

### Som

- Cama da trilha 21 dB abaixo da voz MEDIDA (`BED_REL=21`), nunca um LUFS absoluto (a voz nem sempre chega a -16),
  +6 dB nas pausas > 0,9 s.
- Trilha pelo TOM da fala, escolhida antes do mix: reel de gratidão ou emoção (agradecimento, família, história
  pessoal) leva trilha sentimental (piano solo ou cordas suaves, ~70 bpm, sem bateria), não a cama animada padrão.
- SFX de snap em cada letreiro, com o estalo no quadro em que a primeira palavra entra: `t_snap1` / `t_mouse` /
  `t_enter` sem repetir seguido; palavra azul -27,2 dB e demais -29,2 dB (pico RMS 1 ms). SFX só de arquivo real do
  banco (`acervo/sfx-biblioteca/`), nunca gerado por código.
- Riser só no fim: os últimos 1,8 s do riser, entrada de 0,6 s, terminando no último quadro, a -26 dB. No stem
  `05_hits_riser`, nada antes de END-1,8 s.

### Render e QA obrigatória

- Fonte: `motion_FONT_DIRS` exportado no build E no render; sem ele as palavras grandes caem em outra fonte sem erro.
  Compare 2 ou 3 palavras grandes com a versão anterior.
- Antes do render completo, em TODO reel: confira que cada palavra falada está no letreiro, em ordem e no tempo (só
  gaguejo pode faltar, confirmado ouvindo); e, quando houver palavras grandes brancas com rampa, renderize só os textos (transparente, antes do glow) e meça topo
  e base de cada palavra branca: o Ramp pode cair fora da palavra e deixá-la toda cinza (o glow esconde isso na folha).
  Corrija com `<reel>/ramp_fix.json` `{"<texto>": dy}` e remonte.
- Tempo dos letreiros: para cada truck do `job.json`, (início do truck - fim da última palavra do bloco antigo)
  >= 0,45 s; "last word" negativo é bug de tempo. Na folha, olhe cada `big_ed` ~0,5 s depois de começar, contra a linha
  de cima.
- Gancho: quadro em +0,5 s e no fim da cena; nada do texto azul a menos de ~80 px das bordas e nenhuma linha encostando
  na de cima.
- Fim: extraia os últimos 4 s (16 kHz mono), transcreva e olhe o envelope de 10 ms dos últimos 0,6 s: se aparece
  ataque de fala depois da última palavra, corte no vale.
- Placa 4K + B-roll 4K pesa ~13 GB de memória no render: render local (skill `render-local`) num processo só, um reel
  por vez, nunca dois juntos.
- Cópia de revisão abaixo de 45 MB: o reencode pode levar o pico para perto de 0 dBTP mesmo com o final em TP -1,5.
  Meça a cópia também (`ebur128=peak=true`) e, se passar de -1, refaça só o áudio dela com limitador a -1,5 dBTP. O
  arquivo entregue é o final de qualidade (mesmo md5 do aprovado), não a cópia de revisão.

### Ajustes depois de entregue

- Só a trilha: copie job, words, voice, o vídeo renderizado e os pans da versão anterior, troque `music.wav`, refaça
  a mixagem com os mesmos pans e o mux com loudness, sem novo render. Confira: stems de voz e snaps idênticos à versão
  anterior, -14 LUFS, TP < -1.
- Desfoque de um card: refaça só o trecho do card (render `--start/--end` em ProRes) e emende com trim por quadro no
  final anterior, áudio copiado.
- Nova versão sem refazer o design: remonte a mixagem e o render a partir do `job.json` existente.
