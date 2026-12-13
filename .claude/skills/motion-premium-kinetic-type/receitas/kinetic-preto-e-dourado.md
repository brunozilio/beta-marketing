# Kinetic preto e dourado (motor do demo v6: troca de paleta e conteúdo, mesmo nível)

Reproduz o look do demo v6 aprovado (tipo cinético com textura, palavra por palavra, cursor de digitação, câmera 3D
com profundidade de campo e motion blur, vidros flutuantes, cortes claro/escuro no pico do chicote) em vídeos NOVOS,
trocando só paleta e conteúdo. Motor: `motion` (`motion-cli`).

Nesta receita, `K` = `.claude/skills/motion-premium-kinetic-type/receitas/kinetic-preto-e-dourado` (os caminhos
abaixo partem daí). Leia `$K/RULES.md` primeiro: as regras são obrigatórias. Os geradores originais de cada parte
estão em `$K/reference/demo-v6-source/part-{a,b,c}/gerar.jsx`, com as notas de cada parte ao lado
(`$K/reference/demo-v6-source/part-a/NOTES.md`, e o mesmo em `part-b` e `part-c`):
copie os padrões deles (backspace do cursor com letras fantasma, sequências Blender de iPhone e logo, lockup do
cronômetro, CTA). Nunca edite os originais. A sequência de vidro fica no acervo: `$K/ASSETS-NO-ACERVO.md`.

## O que faz o look (capture tudo)

- **Tipo com textura, pequeno, de cinema** (`$K/engine/lib.jsx` `type()`): Host Grotesk ExtraBold 800 para impacto
  (tracking -34), Newsreader Italic (wght 360-380, opsz 72, tracking -14) para palavras elegantes ou emocionais, Inter
  Tight 600 para apoio pequeno. Tema escuro -> `lit()`: degradê prateado vertical + bisel (tamanho 1,1% da fonte,
  profundidade 120, altitude 62) + sombra suave (distância 10%, tamanho 32%). Tema claro -> `ink()`: degradê quase
  preto + sombra longa bem suave. Depois `finish()`: brilho (escuro) + vinheta radial + **Add Grain** monocromático
  (0,30 escuro / 0,18 claro) por cima de tudo. Esse grão + bisel é a textura: nunca texto chapado de HTML. Tamanhos
  contidos: kicker 64 a 92 px, títulos 128 a 196, apoio 54.
- **Entradas palavra por palavra** (`$K/engine/part_lib.jsx`): `sched()+typeOn()` letra a letra (0,035 a 0,045 s por
  letra) com `caret()` (barra de acento, brilho, sólido enquanto digita, pisca 1 s parado, segue a camada ativa);
  `wordIn()` = fade de 0,10 a 0,14 s + deslize/dolly a partir de (dx,dy,dz) com `E('out')` em 0,3 s ou mola `SP`
  (~12% de ultrapassagem, assenta em ~0,6 s) + desfoque gaussiano limpando em 0,22 s. Palavras entram 1 a 5 quadros
  antes de serem faladas.
- **Câmera 3D** (`rigCam`): null pivô (chaves de posição e rotação de órbita) + câmera filha de um nó (chaves de
  distância do dolly) + chaves de foco; toda lista de chaves `[[t, valor, curva]]`, curvas `io`, `out`, `in`, `saas`
  (encaixe rápido, bezier .86,0,.07,1), `lin`. Deriva constante `DR()` por cima (nunca parada morta). A cena termina
  num chicote (curva `in` para um pan ou rotY grande nos últimos 0,15 a 0,25 s); a seguinte abre saindo de um chicote
  (`out`): o corte seco no pico do chicote some no motion blur. CAMZ=1600 (zoom), dolly entre ~760 e 1600.
- **Profundidade e desfoque**: profundidade de campo ligada, abertura 110 a 120, íris de 8 lâminas / arredondamento
  100, ganho de realce 25; vidros flutuantes (`floaterA`, sequência Blender `$K/assets/3d/glass`, preto e branco +
  contraste, no tema claro levantados com Levels) em z -250 a -500 (primeiro plano, bem desfocados) e z ~4200
  (fundo); poeira nas cenas escuras.
- **Motion blur**: toda camada com `motionBlur=true`; toda comp com obturador 270°, fase -135, 32 amostras (adaptativo
  128); e as camadas de precomp dentro da MAIN também com motion blur ligado.
- **Palcos**: claro = degradê radial branco + vazamentos de luz na cor de acento (manchas em MULTIPLY, derivando) +
  ponto quente branco; escuro = fundo escuro da paleta + poça de luz branca fraca + flares de acento (SCREEN) + arco
  fino de acento opcional. Claro e escuro alternam por cena em corte seco no movimento. Disciplina de paleta:
  preto/branco + UM acento.
- **Ritmo**: ~2 eventos por segundo (cada palavra ou entrada ganha uma reação de câmera: empurrão, punch-in, pan,
  recuo, troca de foco). Cenas de 2 a 4 s.
- **Fontes**: Host Grotesk, Newsreader, Inter Tight, Inter e Geist Mono (variáveis, Google Fonts OFL) instaladas para o
  usuário que renderiza.

## Arquivos

- `$K/engine/lib.jsx` (biblioteca dos style frames: type/lit/ink/line/place/stages/blob/dust/camera/finish/qc),
  `$K/engine/lib_v3b.jsx` (still3d, qcObj), `$K/engine/part_lib.jsx` (KF, SP, DR, rigCam, seqL, placeBB, floaterA, measure,
  sched/typeOn/caret, wordIn, pillRig): cópias do motor do demo com ganchos de paleta (`PAL`, `GOLD*`) e caminho dos
  assets `SKILL`/`SEQDIR`.
- `$K/palettes/black_gold.jsx` (o original do v6), `$K/palettes/white_blue.jsx` (exemplo). Paleta nova = copie uma e troque
  só os 13 valores.
- `$K/engine/prep.py`: spec.json -> work/_prep.jsx (SKILL, SPEC_FPS, PART, caixas SB, AVAIL, WORDS). `engine/build.sh
  <part_dir>` junta prep + libs + paleta + gerar.jsx e roda `motion-cli script … --save-as part.ecproj` (imprime as
  linhas de QC: margem >= 120 px e sobreposições precisam dar "ok").
- `engine/frames.sh <part_dir> <COMP> <sheet.jpg> t…`: folha de quadros-chave / style frames. `engine/render.sh
  <part_dir> <COMP> [30]` -> part.mov ProRes. `engine/export.sh out.mp4 audio.wav|none parts…` -> HEVC final no
  padrão.
- `$K/templates/scene_spec.md` (preencha primeiro), `$K/templates/example-part/gerar.jsx` (exemplo de 5 s que funciona: gancho
  claro digitado -> palavra de impacto escura com mola, montagem da comp MAIN), `$K/templates/contact.py`. O `spec.json`
  da parte se escreve à mão (duração, fps 30, paleta, palavras, sequências; ver `$K/engine/prep.py` para os campos).
- `$K/reference/demo-v6-source/`: `$K/reference/demo-v6-source/layout.jsx` (números de layout), `$K/reference/demo-v6-source/mix_v6.py` (padrão da mixagem) e as
  pastas `part-a`, `part-b`, `part-c`.
- `$K/assets/3d/glass` (sequência de 45 quadros do vidro flutuante; ver `$K/ASSETS-NO-ACERVO.md`). Outras sequências (logos,
  iPhone, aparelho) entram pelo `"asset_dirs"` do spec.json (só leitura).
- `$K/versao-servidor-linux/SKILL-servidor.md`: a mesma receita para servidor Linux sem tela, com render local.

## Fluxo

1. Preencha `$K/templates/scene_spec.md` (copie para a pasta do projeto) a partir dos tempos por palavra do roteiro ou
   da VO; escolha ou crie a paleta.
2. Por parte: `mkdir <proj>/part-a && cp $K/templates/example-part/* <proj>/part-a/`; escreva o spec.json e o gerar.jsx
   cena por cena seguindo o exemplo e as fontes de referência (um `newComp` por cena, `qc()` + `finish()` em cada uma,
   comp MAIN no fim).
3. `$K/engine/build.sh <part>` até o QC dar ok. `$K/engine/frames.sh <part> MAIN sheet.jpg <tempos herói + meio do
   movimento de cada cena>`; OLHE a folha; **mostre a folha à pessoa e espere a aprovação** (regra 1).
4. Renderize UMA parte por vez, em segundo plano (Bash em segundo plano, com log): `bash $K/engine/render.sh <part>
   MAIN 30` (medido ≈1,6 s por quadro em 1080p com motion blur num PC com GPU: 5 s a 30 fps ≈ 4 min; `--gpu` não ganhou
   nada num quadro só). A parte seguinte só depois que a anterior terminou.
5. Mixe o áudio à parte (padrão: `$K/reference/demo-v6-source/mix_v6.py`: VO + música + SFX nos tempos dos eventos;
   música cortada no fim, sem cauda). `$K/engine/export.sh final.mp4 mix.wav part-a/part.mov part-b/part.mov …`.
   Total = última fala.
6. QC da exportação: ffprobe (hevc/hvc1/30fps/yuv420p/aac), quadros nos cortes e nas entradas, rostos e margens.

No Windows, rode os scripts do motor com `bash $K/engine/*.sh` (Git Bash); eles usam `python3` ou `python` (com
Pillow); o `$K/engine/export.sh` converte caminhos com `cygpath -m`.

## Detalhes do motor

- Expressões rodam com `LIB` na frente (`exl()`), então KF/SP/DR/E/cl existem dentro delas; use `FPS`, não 60 fixo,
  nas contas de quadro de sequência.
- `type()` registra no QC; para texto de decoração passe `noqc:true`. `small:true` desliga lit/bisel (use em texto de
  apoio até 60 px).
- Acento saturado (azul) nas manchas em MULTIPLY pesa no palco claro: use ~0,6x as opacidades do dourado (o exemplo
  faz isso).
- Peças com apresentador: a gravação entra na parte com `startTime=-partStart`; o matte do recorte (skill
  `recorte-de-pessoa`) entra como luma track matte para o texto atrás da pessoa.
