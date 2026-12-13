# Áudio: trilha, SFX e mix

A voz chega pronta no vídeo polido e não é mexida, exceto a "voz afinando" de propósito. O mix final tem −14 LUFS,
TP ≤ −1,2 dBTP e AAC 320k.

## Trilha (Epidemic Sound)
- **Uma faixa por vídeo, nunca repetida.** Registre cada uma usada no registro de trilhas (`registrar.py add <ID> <music_plan.json>`, em `acervo/trilhas-registro/`; se não achar, pergunte à pessoa onde está o registro).
- **Caráter:** cinematográfica, com subida forte (drop) e um vale antes. Sem letra sob a fala. Faixas já usadas (não repita): invictus, goldengate, welaunch, playoffs, motion, deorc, whiff, howlow.
- **Baixar:** pelo MCP da Epidemic (`SearchRecordings` → `DownloadRecording` WAV FULL) ou pelo `python scripts/baixar_trilhas.py` (edite o dicionário `T` com nome→id; precisa de `EPIDEMIC_API_KEY`). Salve em `<MEDIA>/_trilhas/<nome>.wav`.
- **`MUSIC = { drop, quiet, end }`** no `scenes.js`. O `trilha.py` acha os drops da faixa (salto de energia depois de um vale) e escolhe o deslocamento que põe um deles em `MUSIC.drop`:
  - premia vale no intervalo `quiet` (respiro antes da virada);
  - evita começo do vídeo caindo num buraco;
  - corta e faz fade em `end`.
  - Saída: `audio/trilha_alinhada.wav` + `music_plan.json`.
- **Trocar de trilha** num vídeo já feito: `REALINHAR=1 bash scripts/fazer.sh ...`, ou apague o `trilha_alinhada.wav`.

## SFX (`assets/sfx/*.flac`, da pasta de ativos)
Use `sfx(nome, t, dB)`. `t` = PICO do som, exceto nos que alinham pelo INÍCIO: risers, `x_typing*`, `x_clock_fast`, `x_startup`, `g4_databeat`, `g2_error`, `x_shimmer`, `h_*`.

| Grupo | Sons |
|---|---|
| Whoosh | w1_whoosh_med, w2_tech_data, w3_dark_fast, w4_swish_bright, w5_swoosh_wide, w6_swoosh_light, w7_short_dry |
| Impacto | i1_low_dark, i2_deep_boom, i3_low_hit, i4_big_hit, i5_braam |
| Glitch | g1_data06, g2_error, g3_stutter, g4_databeat, g5_pulse |
| UI | u1_glass_pops, u2_bubbly, u3_glassy_touch, u4_simple, u5_zap, u6_confirm |
| Notificação | n1_ping, n2_msg3, n3_msg5, n4_msg4 |
| Riser | r1_riser_fast, r2_cymbal_rev, r3_bass_riser |
| Outros | x_stamp, x_typing2s, x_typing4s, x_shutter_sony, x_shutter_canon, x_lock_double, x_magnet, x_bolt_ping, x_chime, x_clock_fast, x_mouse, x_shimmer, x_vinyl_stop, x_startup, x_powerup, h_crystal_shatter, h_tape_ffwd, h_projector, h_shimmer_drone, h_whoosh_long |

- **Ganhos típicos:** impactos −5 a −10, whoosh −9 a −16, UI −14 a −22. O mix normaliza e ainda tira 7,5 dB de tudo (`SFX_GLOBAL`).
- **Uso:** SFX só com acento visual. Som sem evento na tela e evento sem som soam amadores.
- **Novo SFX:** coloque o `.wav`/`.flac` em `assets/sfx/` com o nome que vai usar no `sfx()`.

## Mix (`scripts/mix.py ID cues3.json mix3.wav`, o `fazer.sh` chama)
- **Voz:** −16 LUFS de referência, intacta.
- **Trilha:** `Lv − 12` LU com ducking −4,5 dB quando há voz (soltura 250 ms). Música e efeitos ficam baixos.
- **SFX:**
  - normalizados (pico de RMS 50 ms em −14 dBFS), mais o ganho da cue, `TRIM` por som e `SFX_GLOBAL` −7,5;
  - ducking −3 dB na voz, exceto os impactos graves;
  - o `TRIM` baixa os sons que mascaravam palavras na banda da fala.
- **Master:** `loudnorm` em 2 passadas para −14 LUFS / −1,2 dBTP.
- **Conferir:** `stem_voz/trilha/sfx.wav` e `mix_pre.wav` na pasta `audio/`.

## Voz "afinando"
`PITCH="a:b:fator,..."` em segundos, por exemplo `PITCH="0.0:1.35:1.12,1.35:2.6:1.35,2.6:4.1:1.7"`. Usa o `rubberband` do FFmpeg com crossfade de 15 ms. Só quando a fala for uma repetição cômica.
