# Promo clean cinema: filme de lançamento estilo manifesto (MAGI-2)

Caminhos relativos a `receitas/promo-clean-cinema/` desta skill.

**Filme-modelo:** o lançamento do MAGI-2 (54,4 s, 1080×1080, 25 fps, −14 LUFS), na pasta de trabalho da pessoa. **Olhe o filme e
uma folha de 1 quadro/s dele antes de começar.** Referência de estilo que ele copia: manifesto "wiive", com análise
quadro a quadro em `reference/ANALISE_referencia_wiive.md`.

O motor (`engine/promo.py` + `engine/mixlib.py`) reproduz o filme aprovado **pixel a pixel e no áudio** (testado:
`reference/magi2_launch/edit.py` + `mix.py` = original, diferença 0 nos quadros e −112 dB no mix). Num vídeo novo
só muda: roteiro, planos, texto, tempos. **O look não se reinventa: está no motor.**

Python: `PY=.venv/bin/python` da raiz do projeto (cv2, librosa, faster_whisper, soundfile, requests); o `render_all.sh` usa
esse por padrão. O `edit.py` e o `mix.py` copiados acham o motor sozinhos dentro do projeto; fora dele, defina
`PROMO_ENGINE` com a pasta `engine/` desta receita. A URL do fecho fica em `URL_PRODUTO`, no topo do `edit.py`.
Antes de tudo: leia `## Regras do formato` no fim deste arquivo e rode a skill `melhoria-continua-edicao` a cada nota.

A pasta `kit/` (fontes Satoshi e Great, `sfx_assinatura`, `sfx_gerados`, `musica`) é ativo que não vem com a skill: o
motor procura em `receitas/promo-clean-cinema/kit/`. Ponha o kit lá antes de rodar, ou peça à pessoa.

## 1. O look (não negociável)
- **Texto:** Satoshi (kit/fonts), tracking −3,5 % do tamanho, **creme #EFE8D2, nunca branco**; ~4 % da altura
  (size 58 em 1080). Regular em tudo, **bold só na palavra-chave** da frase; logo em Black. Sem caixa, sem sombra.
  Frase diagramada já na posição final (não re-centra); cada palavra **acende no lugar** com bloom que assenta em
  ~5 quadros, 0-200 ms ANTES da fala. Saída por corte seco ou **apagando o começo** (`drop`) e deixando a
  palavra-chave 2-3 quadros. Linha pode atravessar cortes ganhando palavras.
- **Quando a imagem diz, o texto se cala** (ex.: "finalmente na tela" sobre a plateia, sem texto).
- **Transições:** flash creme #E5DAB7 de 1-2 quadros em toda troca de frase (texto invertido escuro no 1º);
  negativo de 1 quadro; whip com blur horizontal; light leak creme no canto inferior direito ~0,5 s antes de sair
  de um cartão; preto de 2-4 quadros antes da revelação.
- **Cartões escuros #111314** com caligrafia fantasma gigante (Great, 3-6 %) deslizando; 2-4 por filme.
- **UM ÚNICO** momento de letra gigante (nome do produto maior que a tela, câmera trava, bordas desfocadas).
- **Moldura viewfinder** (4 quadradinhos nos cantos) em rajadas de specs e na imagem reduzida ("o mundo fica pequeno").
- **Pós:** grade (P&B creme/preto esmagado nos planos de arquivo, cor com preto levantado/sombras frias/altas
  quentes), halation, vinheta, **grão 0.0315** (inclusive no texto), gate weave + flicker no P&B. Push-in lento
  (z 1.00→1.05) em todo plano: nada parado.
- **Ritmo:** gancho ~200 cortes/min com planos de 2-8 quadros; meio 0,6-1,6 s cortando na palavra; promessa com
  planos de 1,5-2,7 s. Arco de cor: P&B arquivo → cor fria moderna → quente e íntimo → escuro com céu no fecho.
- **Fecho:** logo bold no cartão → fundo (nuvens/lua) revela de cima → "já disponível no" pequeno + URL
  datilografada letra a letra (letra nova azul-petróleo translúcida). **Logo + URL ficam até o último quadro**;
  só os 4 últimos quadros escurecem.

## 2. Som (gerado no ElevenLabs, nada sintetizado por código; os 5 sons em `kit/sfx_assinatura`)
- **Voz:** ElevenLabs `eleven_v4`, **a voz aprovada** (`ELEVENLABS_VOICE_ID`, pt-BR, grave), stability.55,
  similarity .8, style .2, speaker boost, seed 4242, uma chamada por fala com `previous_text/next_text`. Depois:
  corta silêncio + **atempo 1.05** + 48 kHz. ~140 palavras/min, pausas 0,5-0,9 s entre frases.
- **Trilha (ElevenLabs music_v1, instrumental) em 3 camadas separadas:** `bed` (drone de 1 acorde, −9 dB),
  `pulse` (pulso analógico 92 bpm a partir da revelação, −14 dB), `resolve` (acorde grave no "drop" do plano de
  público até o fim, −5 dB). "Respiração presa" (trilha a 12 %) entre "Até agora." e a revelação. Ducking −4,5 dB.
  Não use um score único: os acentos dele brigam com os booms do corte.
- **SFX de montagem** (`kit/sfx_gerados/_prompts.json` = prompts): flash + **sub-boom com pitch caindo** em cada
  flash/troca de frase; cliques de película nas rajadas; whoosh no whip; sons diegéticos curtos por plano
  (projetor, caneta, carro, sussurro, fósforo, violoncelo); máquina de escrever nas letras datilografadas.
- **Assinatura sonora da casa:** `riser_1` esticado para **exatamente 3,0 s com pico no flash da revelação**;
  `sharp_detail_riser` ~0,9 s antes do mesmo flash; **`desativar` em toda aparição do nome do produto** (letra
  gigante e logo); `glitchs` na rajada de specs, cortado no tamanho dela (+ fade 0,12 s); **`snap_mechanism_2`
  em toda palavra que acende sozinha** (3 estalos alternados, bold +2 dB).
- **Balanço:** voz no topo, trilha ≈ −7 dB, SFX ≈ −6 dB da voz (ganhos −1 / +6 / −5,5 no `m.write()`); final
  −14 LUFS / −1 dBTP (loudnorm 2 passagens).

## 3. Fluxo
0. **Pasta:** `<pasta do projeto>/` com `clips/ audio/ render/ qc/`. Copie `templates/edit_template.py`
   → `edit.py`, `templates/mix_template.py` → `mix.py`, preencha `templates/brief.md`. Confira specs e preços
   reais (catálogo, doc do fornecedor). Roteiro de ~12 falas na estrutura aprovada (brief.md).
1. **Imagens (MAGI-2 pela ferramenta de geração de vídeo conectada por MCP, `gerar_video`)**: receitas em `reference/shots_magi2.md`. Cote o lote e só gere com o ok da pessoa (AskUserQuestion na conversa principal; como subagente, bloco `APROVAÇÃO:` no recado final). 18-22 planos
   16:9 1080p 4-6 s, todos em paralelo, `chave_de_idempotencia` única por plano, composição centralizada.
   Mande `gerar_audio: false`; se o MCP recusar ("não oferece controle de áudio"), reenvie sem o campo (nada é
   cobrado na recusa; o áudio do clipe é descartado). Acompanhe com `consultar_geracao`; baixe para `clips/sNN.mp4`.
   Faça uma folha por clipe (`ffmpeg -vf fps=1.2,scale=384:-2,tile=6x1`) e OLHE: texto ilegível, CG falso, mãos.
2. **Voz:** `audio/vo_lines.json` (números por extenso; nomes como soam: " dois", "iá" em vez de "IA").
   `$PY engine/gen_audio.py vo audio/vo_lines.json` (chave em `ELEVENLABS_API_KEY` no ambiente, nunca no chat nem impressa) → `vocheck`
   (Whisper: pronúncia, duração, F0) → refaça só as falas ruins com `--only N --suffix b --seed X` → renomeie a
   escolhida para `pNN.mp3` → `voproc` (gera `vo_proc/` e `vo_words.json`).
3. **SFX e trilha:** reaproveite `kit/` ou gere novos: `gen_audio.py sfx audio/sfx_list.json`,
   `gen_audio.py music --bed <dur+2> --key D`. Sons do projeto (`audio/sfx`, `audio/music`) têm prioridade sobre o kit.
4. **Linha do tempo (`edit.py`):** `VSTART` de cada fala, `T()` frases com `wt(linha, palavra)`, `S()` planos sem
   buracos, `TX()` texto, `OVERLAY(opening_typed…)` e `OVERLAY(closing_url…)`. Fábricas: `play`, `freeze`,
   `cardfn(leak=)`, `flashfn`, `blackfn`, `negative`, `burst(corners=)`, `shrink`, `aspect_anim`, `first_last`,
   `giant`, `ending`. `$PY edit.py check` até "linha do tempo ok".
5. **Stills antes do render:** `$PY edit.py still <um tempo por plano + todo texto>`; junte numa prancha e OLHE:
   texto sobre rosto/área clara (mova com x/y/align), palavra fora da tela, moldura, flashes.
6. **Mix:** `mix.py` com um SFX por evento de montagem + `m.lettering()` → `$PY mix.py` →
   `$PY engine/qc.py loud .` (trilha ≈ −7, SFX ≈ −6) → `$PY engine/qc.py tails .` (nenhuma cauda tonal longa perto
   do drop/logo; risers e violoncelo intencionais podem aparecer).
7. **Render:** `engine/render_all.sh edit.py 4` (~2,5 min para 54 s) → `engine/finish.sh NOME` (master crf 16 +
   web 7 Mb/s; em 9:16 use `finish.sh NOME 9000`).
8. **QA no arquivo exportado** (seção 4). Corrija, re-renderize só o necessário, refaça o QA.
9. **Entrega:** master + `_web`, os 2 caminhos, o que mudou, custo (créditos MAGI-2), e legenda do Instagram se
   pedirem (gancho + lista de specs com emoji + comparação + "todas as cenas foram geradas com o MAGI-2" só se for
   verdade + CTA + hashtags). Claims de qualidade comparativa: diga que são do marketing, não medidos.

## 4. QA (falha antes de chegar na revisão)
- `qc.py sheet FILE` (1 quadro/s) e `qc.py strip FILE t0 dur` na abertura, revelação, rajadas, first+last e fecho.
- **Suspeitou de um quadro? `qc.py frame FILE t`** (quadro exato). A folha por fps já mostrou flash/vazio onde o
  filme estava certo (22,0 s e 48,0 s no MAGI-2).
- `qc.py sync FILE edit.py`: palavra na tela de −0,3 a +0,1 s da fala.
- ffprobe: duração = DUR, fps certo, −14 LUFS, pico ≤ −1 dBTP, trilha audível até o último quadro.
- Toda palavra que acende tem som (`render/sfx_log.txt`); nome do produto tem `desativar`; nada de "uooool".
- Nenhum congelamento no fim de plano em movimento; nenhum plano com destruição rápida/CG.
- 9:16: aumente `size` do texto pequeno (sub do fecho 22 → ~30) e confira margens.

## 5. Arquivos
- `engine/promo.py` motor de imagem · `engine/mixlib.py` mix · `engine/gen_audio.py` ElevenLabs ·
  `engine/render_all.sh` render paralelo · `engine/finish.sh` loudnorm + master/web · `engine/qc.py` QA
- `kit/fonts` Satoshi + Great Vibes · `kit/sfx_assinatura` (riser_1, sharp_detail_riser, desativar,
  snap_mechanism_2, glitchs) · `kit/sfx_gerados` (+ `_prompts.json`) · `kit/musica` (bed, pulse, resolve em Ré)
- `reference/magi2_launch/` edit.py + mix.py do filme aprovado (rodar com `PROMO_ROOT=<pasta do projeto>`, a pasta do projeto
  original, com as falas `vo_lines.json` e `vo_words.json`), originais `*_original.py`, `gen_music2.py` ·
  `reference/shots_magi2.md` prompts · `reference/ANALISE_referencia_wiive.md`
- `templates/` brief.md, edit_template.py (8 s de exemplo, 1:1 ou 9:16), mix_template.py

## Regras do formato
- Destruição rápida (taça explodindo) fica falsa no MAGI-2: para "efeito" use ação física simples e real (fósforo acendendo com fumaça). Cheque cada plano de ação na folha antes de montar.
- "Primeiro e último quadro": nada de bailarina parada→gira→parada com freeze. Use o modo first+last do MAGI-2 de um WIDE para um CLOSE realista (close feito no Nano Banana Pro), rampa de velocidade com motion blur (`first_last`), e corte o plano ~1 s antes do fim, ainda em movimento; nunca freeze no fim de um plano. (já no `first_last`)
- TODO lettering que aparece na tela tem SFX: palavra sozinha = Snap Mechanism 2 (3 estalos alternados, bold +2 dB), linha com corte = batida macia, letra datilografada = máquina de escrever. (já no `mixlib.lettering`; confira `render/sfx_log.txt`)
- O TTS lê "IA" soletrado ("I.A"). Escreva "iá" no texto da voz, gere 3 takes e escolha o de menor pausa entre i e a (`gen_audio.py gap`, alvo < 50 ms; soletrado dá ~120 ms).
- Riser antes da revelação: Sharp Detail Riser chegando no flash + Riser (1) de 15 a 18 s esticado para exatamente 3,0 s com pico no flash; "Desativar" em toda aparição do nome do produto; Glitchs na rajada de "10 imagens". (já no kit e no mix de referência)
- Grão geral 0.0315. (já no `promo.GRAIN`)
- Nada de cauda tonal/metálica longa ("uooool") nem plateia "Oh!" no drop: só o sub-boom seco. Rode `qc.py tails`. (já no QA)
- A trilha toca até o último quadro: `m.music_to_end`, fade só nos 0,4 s finais. (já no `mixlib`)
- No fim, o nome do produto fica na tela junto com o endereço até acabar o vídeo; sem fade para preto, só 4 quadros. (já no `promo.FADE_OUT`)
