---
name: motion-premium-kinetic-type
description: Faz motion premium de tipografia cinética, com letreiro palavra por palavra com textura, câmera 3D com profundidade de campo e motion blur, em três receitas (kinetic preto e dourado do demo v6, ADS PRO de palestra com palavra azul neon e lettering prata em cascata do Ronny1). Use quando pedirem "motion como o demo", "kinetic type", "explainer tipográfico", "ADS PRO", "palavra azul neon com jogo de câmera", "reels da palestra", "Ronny1", "lettering prata", "ícone com fundo borrado". Não use para edit falando comum (use `edit-falando`).
---

# Motion premium de kinetic type

O motor pode ser um compositor no estilo After Effects rodando sem janela (`motion`, o `motion-cli`) ou composição por código (HyperFrames com GSAP; a skill de terceiro `hyperframes`, se estiver instalada, traz o contrato, e o essencial está em `.claude/skills/timeline-e-filmcraft/SKILL.md`, seção 2). O que importa é capturar tudo o que faz o look.

## O que faz o look

- **Tipografia com textura, pequena e de cinema**: uma grotesca pesada para impacto (tracking negativo), uma serifa itálica para palavra elegante ou emocional, uma sans média pequena para apoio, sempre as famílias da skill de marca nesses papéis. Palco escuro: degradê prateado vertical na letra, bisel leve e sombra suave. Palco claro: tinta quase preta em degradê e sombra longa bem suave. Por cima de tudo: brilho leve (escuro), vinheta radial e **grão monocromático** (~0,30 no escuro, ~0,18 no claro). Grão e bisel são a textura: nunca texto chapado de HTML. Tamanhos contidos: kicker 64 a 92 px, título 128 a 196, apoio ~54.
- **Entradas palavra por palavra**: digitação letra a letra (0,035 a 0,045 s por letra) com **cursor** na cor de acento (sólido enquanto digita, pisca 1 s parado, segue a camada ativa); ou fade de 0,10 a 0,14 s com deslize ou dolly e mola (~12% de ultrapassagem, assenta em ~0,6 s) e desfoque gaussiano limpando em ~0,22 s. Palavras entram 1 a 5 quadros antes de serem faladas.
- **Câmera 3D**: pivô (posição e órbita) com câmera filha (dolly) e foco animado; curvas easy ease, saída, entrada, encaixe rápido. Uma deriva constante por cima: nunca parada morta. Cada cena termina num chicote (aceleração para um pan ou giro grande nos últimos 0,15 a 0,25 s) e a seguinte abre saindo de um chicote: **o corte seco no pico do chicote some no motion blur**.
- **Profundidade**: profundidade de campo ligada, íris redonda; vidros flutuantes (sequência 3D de vidro em preto e branco) muito desfocados no primeiro plano e no fundo; poeira nas cenas escuras.
- **Motion blur em tudo**: obturador de 180 a 270 graus, muitas amostras, inclusive nas pré-composições dentro da principal. Um borrão de 180 graus em que a palavra ainda está borrada no quadro do pouso e nítida no seguinte costuma agradar.
- **Palcos**: claro = degradê radial branco, manchas de luz na cor de acento (multiplicar) derivando, ponto quente branco; escuro = fundo escuro da paleta, poça de luz branca fraca, reflexos na cor de acento, arco fino opcional. Claro e escuro alternam por cena em corte seco no movimento. Disciplina de paleta: preto, branco e UM acento. Acento saturado (azul, por exemplo) pesa nas manchas sobre o claro: use ~0,6 da opacidade.
- **Ritmo**: ~2 eventos por segundo (cada palavra ou entrada ganha uma reação de câmera: empurrão, punch, pan, recuo, troca de foco). Cenas de 2 a 4 s.

## Fluxo

1. **Ficha de cenas**: a partir do roteiro ou da fala com tempos por palavra, uma linha por cena (duração, palavras, palco claro ou escuro, movimento de câmera, elemento de apoio). Escolha a paleta pela skill de marca.
2. **Partes curtas** (2 a 7 s cada), uma composição por cena e uma principal por parte; confira margem de pelo menos ~120 px e nenhuma sobreposição.
3. **Folha de quadros-chave** (herói e meio do movimento de cada cena), compare com a referência aprovada e **mostre a folha à pessoa e espere o ok** antes do render (na conversa principal, AskUserQuestion; rodando como subagente, devolva a folha com o caminho completo num bloco `APROVAÇÃO:`).
4. **Render das partes em paralelo** na máquina local (skill `render-local`): no máximo 8 processos ao mesmo tempo, render longo em segundo plano com log, contagem de quadros de cada pedaço antes de juntar.
5. **Som separado**: voz, trilha e efeitos no tempo dos eventos; trilha cortada no fim, sem cauda. Total termina na última fala.
6. **Exportação** (HEVC ou H.264, 30 fps, AAC) e **QC**: quadros nos cortes e entradas, rostos e margens.

## Sobre gravação de pessoa falando (vertical)

Alterne três jeitos, nunca recorte o vídeo inteiro:
1. **Motion em tela cheia**, escuro e claro, cortes secos no pico do chicote.
2. **Gravação original sem recorte**, com o texto no espaço acima da cabeça, sombra suave no topo; no chicote, a imagem ~50% maior para não mostrar borda.
3. **Recorte só no destaque** (normalmente o fechamento): palco escuro e palavra grande atrás da cabeça. O recorte é o da skill `recorte-de-pessoa`.

Nada sobre o rosto. Para trocar a gravação no projeto, gere os quadros como cópias reais (atalho faz o motor ler só o primeiro quadro e a imagem congela). No QC, compare quadros na região do rosto para provar que a gravação se mexe.

Som em vídeo de perfil pessoal costuma pedir trilha baixa (~15 dB abaixo da voz) e efeitos discretos; registre o nível aprovado na skill de marca.

## Armadilhas

- Expressões e cálculos de quadro usam a taxa do projeto, nunca um número fixo.
- No motion blur de composição por código, transformação 3D (perspectiva, giro em Y, profundidade) pode zerar o borrão: use x, y, escala e rotação 2D. Vídeo com início próprio não pode ficar dentro de um contêiner com início próprio: anime o vídeo direto. O modo de captura do borrão pode deixar fantasma em texto com zoom; compare as variantes lado a lado num trecho real antes de trocar.
- Montagem das cenas é o gargalo, não o render: tenha cenas-modelo prontas.

## Receitas

- `receitas/kinetic-preto-e-dourado.md`: o look do demo v6 (16:9 1920x1080, 30 fps, HEVC) para vídeo novo trocando só
  paleta e conteúdo; explainer tipográfico ou motion por cima de pessoa falando nesse estilo. Regras duras em
  `receitas/kinetic-preto-e-dourado/RULES.md`.
- `receitas/ads-pro-palestra.md`: reels verticais (1080x1920, 25 fps) de palestra ou entrevista com uma ou mais
  câmeras, palavra grande azul neon, câmera virtual que segue a cabeça e blur cards. Nesta receita o motion blur de
  camada fica DESLIGADO (quadro duplicado no corte), ao contrário do look geral acima.
- `receitas/lettering-prata-em-cascata.md`: vídeo vertical JÁ cortado (talking head + B-roll) com lettering prata e
  vermelho em cascata, punch-ins, ícones com fundo borrado, stems e letreiros em alfa (motor Ronny1).

Regras gerais de texto, lettering e legenda: `references/regras/texto-lettering-legenda.md`. Receitas de motion e
promo das outras skills, resumidas: `references/motion-e-promo-receitas.md`.

## Arquivos desta skill

- `references/motion-e-promo-receitas.md`: resumo das receitas de motion e promo da casa.
- `references/regras/texto-lettering-legenda.md`: regras de texto, lettering e legenda (R20 a R42).

ADS PRO (`receitas/ads-pro-palestra/`):
- `receitas/ads-pro-palestra/README.md`: o que vem na pasta, do que precisa e o que não vem junto.
- `receitas/ads-pro-palestra/references/pipeline.md`: passo a passo do bruto a três reels, com os comandos de cada script.
- `receitas/ads-pro-palestra/references/style_spec.md`: o estilo medido (formato, câmera, letreiros, acentos manuais, áudio).
- `receitas/ads-pro-palestra/references/motion.md`: o que muda do After Effects para o `motion`.
- `receitas/ads-pro-palestra/references/plugins_and_fallbacks.md`: plugins pagos, fontes licenciadas e a montagem segura.
- `receitas/ads-pro-palestra/references/lessons.md`: armadilhas de edição, ferramentas e trato com a pessoa.
- `receitas/ads-pro-palestra/scripts/paths.md`: variáveis de ambiente e caminhos a adaptar.
- `receitas/ads-pro-palestra/scripts/sync_global.py`, `receitas/ads-pro-palestra/scripts/sync_refine.py`, `receitas/ads-pro-palestra/scripts/sync_check_offsets.py`: sincronizam câmeras com o áudio do Zoom.
- `receitas/ads-pro-palestra/scripts/transcribe.py`: transcrição com tempo por palavra (faster-whisper).
- `receitas/ads-pro-palestra/scripts/cut_reels.py`: corta os reels com o áudio preso aos vales de energia.
- `receitas/ads-pro-palestra/scripts/plate4k.py`: placa 4K com cor, 25 fps, e `voice.wav`.
- `receitas/ads-pro-palestra/scripts/shots_grid.py`, `receitas/ads-pro-palestra/scripts/track_head_sam2.py`, `receitas/ads-pro-palestra/scripts/track_face_cpu.py`: posição da cabeça (grade por plano, SAM 2.1 na
  GPU, YuNet na CPU).
- `receitas/ads-pro-palestra/scripts/design3.py`: transforma `scenes.py` + palavras em `job.json`.
- `receitas/ads-pro-palestra/scripts/build_ae4.jsx` (After Effects) e `receitas/ads-pro-palestra/scripts/build_ec.jsx` + `receitas/ads-pro-palestra/scripts/build.sh` (`motion`): montam o reel a
  partir do `job.json`.
- `receitas/ads-pro-palestra/scripts/music_scan.py`: mede energia, tempo e brilho das trilhas candidatas.
- `receitas/ads-pro-palestra/scripts/audio_lee.py`, `receitas/ads-pro-palestra/scripts/audio_post.py`, `receitas/ads-pro-palestra/scripts/audio_conform.py`: stems de voz, trilha e SFX, níveis e conformação aos
  cortes do Premiere.
- `receitas/ads-pro-palestra/scripts/render.sh`: renderiza no `motion` e faz o mux com loudness.
- `receitas/ads-pro-palestra/scripts/qa_reel.py`: QA do reel pronto (formato, loudness, quadros pretos, retranscrição).
- `receitas/ads-pro-palestra/scripts/check_requirements.py`: pré-checagem de ferramentas, bibliotecas, GPU, checkpoint e fontes.

Kinetic preto e dourado (`receitas/kinetic-preto-e-dourado/`):
- `receitas/kinetic-preto-e-dourado/RULES.md`: regras duras de todo vídeo da receita.
- `receitas/kinetic-preto-e-dourado/ASSETS-NO-ACERVO.md` + `receitas/kinetic-preto-e-dourado/restaurar_assets.sh`: a sequência de vidro que fica no acervo e como trazê-la de volta.
- `receitas/kinetic-preto-e-dourado/engine/lib.jsx`, `receitas/kinetic-preto-e-dourado/engine/lib_v3b.jsx`, `receitas/kinetic-preto-e-dourado/engine/part_lib.jsx`: o motor (tipo, palcos, câmera, entradas, QC).
- `receitas/kinetic-preto-e-dourado/engine/prep.py`, `receitas/kinetic-preto-e-dourado/engine/build.sh`, `receitas/kinetic-preto-e-dourado/engine/frames.sh`, `receitas/kinetic-preto-e-dourado/engine/render.sh`, `receitas/kinetic-preto-e-dourado/engine/export.sh`: preparar, montar,
  folha de quadros, render de uma parte e exportação final.
- `receitas/kinetic-preto-e-dourado/palettes/black_gold.jsx`, `receitas/kinetic-preto-e-dourado/palettes/white_blue.jsx`: paletas (a original e um exemplo).
- `receitas/kinetic-preto-e-dourado/templates/scene_spec.md`, `receitas/kinetic-preto-e-dourado/templates/example-part/gerar.jsx`, `receitas/kinetic-preto-e-dourado/templates/contact.py`: ficha de cenas, parte de
  exemplo e folha de contato.
- `receitas/kinetic-preto-e-dourado/reference/demo-v6-source/`: geradores, notas e scripts das três partes do demo original (`part-a`, `part-b`,
  `part-c`), `receitas/kinetic-preto-e-dourado/reference/demo-v6-source/layout.jsx`, `receitas/kinetic-preto-e-dourado/reference/demo-v6-source/mix_v6.py`. Só leitura.
- `receitas/kinetic-preto-e-dourado/versao-servidor-linux/SKILL-servidor.md` e
  `receitas/kinetic-preto-e-dourado/versao-servidor-linux/RULES.md`: as diferenças do servidor; o render de lá é o
  `receitas/kinetic-preto-e-dourado/versao-servidor-linux/engine/render.sh` local.

Lettering prata em cascata (`receitas/lettering-prata-em-cascata/`):
- `receitas/lettering-prata-em-cascata/references/estilo_cau.md`: o estilo de referência medido quadro a quadro.
- `receitas/lettering-prata-em-cascata/references/exemplo_casa_config.py`: config completo de um projeto aprovado.
- `receitas/lettering-prata-em-cascata/scripts/ronny1.py`: o motor (drop, check, preview, all, audio, range, motion-black).
- `receitas/lettering-prata-em-cascata/scripts/motion.py`: ícones vetoriais e o motion dos ícones.
- `receitas/lettering-prata-em-cascata/scripts/transcribe.py`: transcrição com tempo por palavra.
