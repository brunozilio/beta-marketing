# Biblioteca de SFX: índice

Os arquivos ficam na pasta de ativos `acervo/sfx-biblioteca/`. O índice em JSON, com id e caminho de cada arquivo, está em
`sfx-pack-index.parte-1.json` e `sfx-pack-index.parte-2.json`.

Formato: WAV 48 kHz estéreo pcm_s16le; silêncio inicial cortado (pré-roll 4 ms); normalizado com o critério loudnorm I=-16 LUFS / TP=-1,5 dBTP em ganho estático (o que atingir primeiro: sons curtos ficam limitados pelo pico).

## Campos

- `hit_ms`: ms do pico principal (envelope RMS 10 ms) a partir do início do arquivo — alinhe este instante ao evento visual (risers/whooshes: começar em t_evento - hit_ms/1000)
- `first_ms`: 1º instante a 6 dB do pico (ataque útil)
- `gain_db`: ganho sugerido para a mix com voz nivelada a -16 LUFS e master -14 LUFS (convenção em que o master soma +2 dB)
- `rel_voice_target_db`: nível alvo do SFX (M400 K-weighted máx.) relativo à mediana da voz falando (M400)
- `m400_lkfs`: loudness momentânea máx. (400 ms, K-weighted) do arquivo
- `m100_lkfs`: idem em janela de 100 ms (transientes)

## Calibração

```json
{
  "voice_M400_median_speech_pre_master": -16.46,
  "master_gain_db": 2.45,
  "formula": "gain_db = min(alvo - (2 - voz_M400) - m400, alvo + 6 - (2 - voz_M400) - m100, -10 - pico_dBFS)"
}
```

## bell (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| church_bell_1.wav | 3600 | 95 | -25.7 | -18 | sino grande de igreja, 1 badalada (3,6 s, sem passarinhos) |
| church_bell_2.wav | 4173 | 45 | -22.8 | -18 | sinos de igreja (badaladas) |

## bleep (1)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| beep.wav | 2000 | 5 | -13.4 | -22 | bipe de censura (palavrão) |

## boom (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| boom_1.wav | 3068 | 425 | -20.1 | -14 | boom grave grande (capitulo) |
| boom_2.wav | 2057 | 35 | -17.7 | -14 | boom/thud grave distante (capitulo, mais contido) |
| subdrop_1.wav | 2536 | 55 | -20.7 | -14 | sub drop eletronico limpo |
| subdrop_2.wav | 2352 | 785 | -18.9 | -14 | bass drop 55 Hz |

## clink (5)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| glass_clink_1.wav | 382 | 45 | -20.5 | -17 | taças de vinho brindando (1 toque) |
| glass_clink_2.wav | 1192 | 905 | -20.5 | -17 | brinde cheers 2 toques |
| glass_clink_3.wav | 1582 | 15 | -14.2 | -17 | taças de cristal batendo (toque longo) |
| ice_clink_1.wav | 984 | 675 | -22.1 | -17 | gelo caindo no copo |
| ice_clink_2.wav | 608 | 415 | -18.3 | -17 | gelo chacoalhando no copo |

## clock (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| clock_tick_1.wav | 6711 | 215 | -20.4 | -22 | relógio tic-tac (loop) |
| clock_tick_2.wav | 3067 | 5 | -14.6 | -22 | tic-tac mecânico lento (loop) |

## comedy (11)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| boing_2.wav | 229 | 5 | -18.4 | -15 | boing de mola curtíssimo |
| boing_3.wav | 732 | 25 | -14.6 | -15 | boing de mola com wobble (erro engraçado) |
| clown_honk_1.wav | 469 | 185 | -19.3 | -15 | buzina de palhaço (honk) |
| clown_honk_2.wav | 328 | 25 | -18.5 | -15 | buzininha de brinquedo curta |
| clown_honk_3.wav | 944 | 25 | -18.9 | -15 | buzina de palhaço 3x |
| trombone_sad_1.wav | 2725 | 15 | -20.8 | -15 | trompete com surdina wah-wah decepcionado |
| trombone_sad_2.wav | 2124 | 1455 | -20.3 | -15 | tuba desafinada fail (meme) |
| trombone_sad_3.wav | 3936 | 365 | -20.8 | -15 | trompete de desenho fail descendo |
| whistle_down_1.wav | 1762 | 75 | -21.5 | -15 | apito de êmbolo descendo (murchou / perdeu o fôlego) |
| wrong_1.wav | 353 | 25 | -19.2 | -15 | buzz de resposta errada (curto, engraçado) |
| wrong_2.wav | 922 | 205 | -19.4 | -15 | buzzer de game show ERRADO (meme) |

## cork (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| cork_pop_1.wav | 645 | 325 | -19.4 | -17 | rolha de vinho saindo (pop) |
| cork_pop_2.wav | 300 | 15 | -19.5 | -17 | rolha pop curtinha |

## counter (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| counter_1.wav | 1122 | 825 | -17.9 | -20 | engrenagem clicando (contador rodando 1,1 s) |
| counter_2.wav | 1076 | 115 | -17.7 | -20 | engrenagem clicando (1,4 s) |
| counter_3.wav | 485 | 325 | -18.2 | -20 | catraca/relogio curto (0,5 s) |
| odometer.wav | 902 | 395 | -22.7 | -20 | rolos de caça-níquel (odômetro de preço) |

## crickets (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| crickets_1.wav | 6000 | 5515 | -23.2 | -20 | grilos secos (silêncio constrangedor) — cortar com dur_s |
| crickets_2.wav | 6000 | 3825 | -24.4 | -20 | grilos noturnos de campo (ambiente mais cheio) |

## crumple (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| crumple_1.wav | 518 | 85 | -16.2 | -18 | amassar saco de papel (curto, forte) |
| crumple_2.wav | 434 | 75 | -20.5 | -18 | folhas amassadas comprimidas (curto) |
| crumple_3.wav | 1418 | 825 | -12.8 | -18 | amassar papel longo (saida/meme) |

## cuckoo (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| cuckoo_1.wav | 1748 | 425 | -21.3 | -16 | relógio cuco batendo |
| cuckoo_2.wav | 2238 | 1205 | -21 | -16 | relógio cuco batendo (mais longo) |

## ding (9)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| correct_1.wav | 1514 | 165 | -22.6 | -17 | ding de resposta certa (agudo, positivo) |
| correct_2.wav | 538 | 85 | -21.2 | -17 | moedinha/acerto de videogame |
| ding_1.wav | 674 | 255 | -20.9 | -17 | ding positivo fofo (dica) |
| ding_2.wav | 564 | 95 | -20 | -17 | ding positivo curto (dica, variacao) |
| ding_3.wav | 1314 | 135 | -19.3 | -17 | chime de madeira (dica suave) |
| ding_bell.wav | 732 | 15 | -20.5 | -17 | sino de balcao (curiosidade/preco) |
| micro_ding_1.wav | 2486 | 1685 | -18.4 | -17 | sineta de micro-ondas (pronto!) |
| micro_ding_2.wav | 375 | 105 | -21.2 | -17 | timer de forno tocando curto |
| micro_ding_3.wav | 820 | 25 | -19.2 | -17 | sineta de micro-ondas SÓ o 'ding' (vinho quente) |

## foley (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| beep_card.wav | 262 | 205 | -12.2 | -18 | bipe de maquininha (golpe) |
| car.wav | 2520 | 1635 | -19.4 | -18 | passagem rápida (golpe) |
| honk.wav | 1024 | 395 | -21 | -18 | buzina dupla (golpe) |
| step.wav | 377 | 45 | -15.7 | -18 | passo (golpe) |

## glitch (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| glitch_1.wav | 452 | 5 | -15.7 | -18 | glitch oscilante curto |
| glitch_2.wav | 658 | 265 | -22.9 | -18 | glitch de desligar (corte de tela) |
| glitch_3.wav | 650 | 25 | -23.3 | -18 | estouro de interferencia (VHS) |
| vhs.wav | 1314 | 295 | -20 | -18 | fita VHS entrando (selo play) |

## meme_impact (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| boing.wav | 229 | 5 | -19.2 | -13 | boing de mola (meme) |
| hit.wav | 1262 | 175 | -17.2 | -13 | soco pesado + swish (meme/bigwords) |

## page (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| page_1.wav | 952 | 385 | -17.3 | -19 | virada de pagina de livro |
| page_2.wav | 632 | 405 | -16.2 | -19 | virada de pagina curta (fichario) |
| page_3.wav | 930 | 735 | -13.8 | -19 | revista brilhante, fim seco |
| paper.wav | 613 | 255 | -13.5 | -19 | folhas de bloco virando juntas |

## pin (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| pin_1.wav | 175 | 45 | -9.4 | -18 | alfinete/ímã grudando (pin do mapa) |
| pin_2.wav | 242 | 55 | -8.4 | -18 | alfinete/ímã grudando 2 |

## pop (7)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| pop.wav | 662 | 5 | -15.9 | -18 | pop de vidro UI — tem 2º pop em 0,6 s: usar dur_s=0.35 |
| pop_1.wav | 286 | 15 | -17.3 | -18 | pop de tampinha (grafismo pequeno) |
| pop_2.wav | 394 | 5 | -18.3 | -18 | pop de boca com dedo (nota amarela) |
| pop_3.wav | 290 | 15 | -14.8 | -18 | bolha sintetica (etiqueta) |
| pop_4.wav | 194 | 5 | -14.9 | -18 | pop de boca curtinho |
| pop_5.wav | 244 | 5 | -19.6 | -18 | pop UI borbulhante (baixo) |
| pop_soft.wav | 457 | 65 | -20.4 | -18 | bolha única |

## push (6)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| push_1.wav | 893 | 375 | -18 | -16 | push/whoosh macio e arejado (transicao padrao) |
| push_2.wav | 924 | 375 | -19.6 | -16 | push com grave (passagem rapida seca) |
| push_3.wav | 802 | 535 | -20.2 | -16 | sweep de ruido filtrado (moderno) |
| push_4.wav | 882 | 405 | -17.9 | -16 | flyby curto e brilhante |
| whoosh.wav | 1162 | 485 | -20.4 | -16 | swoosh largo designed |
| whoosh_soft.wav | 575 | 295 | -17.5 | -16 | whoosh macio ressonante |

## push_paper (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| push_paper_1.wav | 880 | 365 | -14 | -17 | poster/papel grande em movimento = push de papel (estilo Vox) |
| push_paper_2.wav | 566 | 215 | -18.9 | -17 | folha levantada no ar = push de papel curto |

## register (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| cash.wav | 864 | 55 | -18.9 | -16 | dinheiro/caixa (golpe) |
| register_1.wav | 836 | 55 | -18.4 | -16 | caixa registradora abrindo (ka-ching) |
| register_2.wav | 1557 | 765 | -16.1 | -16 | alavanca de registradora antiga |
| register_3.wav | 2210 | 375 | -20.9 | -16 | caixa registradora ka-ching + moedas |

## rewind (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| rewind_1.wav | 1834 | 1235 | -20.6 | -15 | rebobinar (volta no tempo) |
| rewind_2.wav | 1229 | 295 | -18.7 | -15 | vinil rebobinando + scratch (flashback) |
| rewind_3.wav | 536 | 415 | -15.1 | -15 | rewind curto (0,5 s) |

## riser_med (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| riser_med_1.wav | 2404 | 2285 | -22.6 | -17 | riser reverso de vidro 2,4 s -> virada de dia/capitulo |
| riser_med_2.wav | 2302 | 2195 | -22.5 | -17 | riser limpo rapido 2,5 s, fim abrupto -> capitulo |
| riser_med_3.wav | 2662 | 2315 | -24.4 | -17 | build-up de suspense 2,5 s -> golpe/tensao |
| riser_med_4.wav | 1914 | 1685 | -21 | -17 | riser organico (asfalto reverso) 1,9 s -> transicao de dia |

## riser_short (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| riser_short_1.wav | 878 | 785 | -18.3 | -17 | riser curto grave com detalhe agudo; fim seco no pico -> corte/push |
| riser_short_2.wav | 1302 | 945 | -20.3 | -17 | riser curto sub/hard; mais agressivo, gancho |
| riser_short_3.wav | 1246 | 1175 | -21.8 | -17 | prato reverso classico (crescendo) -> pico no corte; transicao de lugar |
| riser_short_4.wav | 900 | 615 | -21.8 | -17 | whoosh reverso (suck-in) antes do push/rasgo |

## scratch (6)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| record_stop.wav | 1364 | 1195 | -17.3 | -13 | disco parando (tape stop) - congelamento/meme |
| scratch_1.wav | 493 | 295 | -17.3 | -13 | record scratch curto (meme) |
| scratch_2.wav | 914 | 565 | -17.5 | -13 | record scratch medio |
| scratch_3.wav | 561 | 335 | -18.1 | -13 | record scratch variacao |
| scratch_4.wav | 652 | 205 | -16.9 | -13 | record scratch curto (disco arranhando) |
| scratch_5.wav | 1233 | 765 | -17 | -13 | disco girando + para + arranha (entrada P&B) |

## scribble (6)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| marker_line_1.wav | 1593 | 35 | -25.6 | -21 | caneta marcador riscando linha longa (rota do mapa) |
| marker_line_2.wav | 908 | 625 | -25.2 | -21 | caneta marcador riscando linha (curta) |
| scribble_1.wav | 1766 | 1345 | -22 | -21 | marcador escrevendo em papelao (sublinhado/circulo) |
| scribble_2.wav | 2300 | 1415 | -24 | -21 | tracos de caneta hidrografica (seta desenhada) |
| scribble_3.wav | 1141 | 85 | -23.3 | -21 | lapis riscando/rabiscando (riscar item) |
| scribble_short.wav | 518 | 25 | -26.2 | -21 | rabisco curto de marcador (check/x) |

## shutter (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| shutter_1.wav | 596 | 175 | -17.1 | -18 | obturador DSLR (foto/print) |
| shutter_2.wav | 440 | 25 | -11.9 | -18 | obturador mirrorless |
| shutter_3.wav | 379 | 235 | -13.7 | -18 | clique de obturador seco |

## slide (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| slide_1.wav | 468 | 185 | -23.2 | -19 | carta deslizando na mesa (card entra) |
| slide_2.wav | 646 | 205 | -20.9 | -19 | livro deslizando (card grande entra) |
| slide_3.wav | 886 | 555 | -22.3 | -19 | envelope deslizando (friccao de papel) |
| slide_4.wav | 953 | 505 | -22.3 | -19 | folha grande plastificada deslizando |

## snow_steps (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| snow_steps_1.wav | 3718 | 2065 | -27.8 | -24 | passos lentos na neve |
| snow_steps_2.wav | 4756 | 235 | -26 | -24 | passos na neve |
| snow_steps_3.wav | 5326 | 1985 | -22.4 | -24 | passos curtos na neve |

## stamp (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| stamp.wav | 214 | 15 | -7.2 | -13 | carimbo de borracha 01 |
| stamp_2.wav | 224 | 25 | -8.3 | -13 | carimbo de borracha (variacao do stamp.wav) |
| stamp_3.wav | 212 | 15 | -7.8 | -13 | carimbo de borracha em documento (passaporte) |
| stamp_heavy.wav | 454 | 25 | -8.2 | -13 | carimbo pesado (APROVADO/meme) com corpo grave |

## steps (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| steps_stone_1.wav | 3756 | 5 | -18.2 | -24 | passos de salto em pedra/concreto |
| steps_stone_2.wav | 6392 | 4065 | -19.1 | -24 | passos em calçamento de tijolo/pedra |

## tape (6)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| tape_peel_1.wav | 313 | 245 | -17.1 | -19 | fita descolada da superficie (curta) |
| tape_pull_1.wav | 374 | 75 | -16.9 | -19 | fita arrancada do rolo, rasgo seco (só o trecho útil) |
| tape_rip_1.wav | 456 | 185 | -21.1 | -19 | fita adesiva arrancada (curta) |
| tape_rip_2.wav | 536 | 195 | -23.1 | -19 | fita adesiva arrancada (variacao) |
| tape_rip_3.wav | 224 | 35 | -15.6 | -19 | fita crepe arrancada (bem curta) |
| tape_stick_1.wav | 1252 | 735 | -18.3 | -19 | fita colada e alisada com o dedo (colar etiqueta) |

## tear_long (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| tear_long_1.wav | 1894 | 995 | -22.6 | -19 | rasgo longo de varias folhas grossas (revelar tela) |
| tear_long_2.wav | 1516 | 1285 | -20.2 | -19 | rasgo de recibo que cresce ate o pico (revelacao) |
| tear_long_3.wav | 992 | 565 | -23.9 | -19 | rasgo de folha unica ~1 s, pico no fim |

## tear_short (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| tear_short_1.wav | 248 | 75 | -14.6 | -18 | rasgo curto de saco de papel |
| tear_short_2.wav | 470 | 85 | -22 | -18 | rasgo curto de folhas |
| tear_short_3.wav | 584 | 265 | -22.8 | -18 | rasgo curto, cheio |

## text_swoosh (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| swoosh_text_1.wav | 188 | 55 | -17.2 | -20 | swoosh de texto 0,2 s |
| swoosh_text_2.wav | 244 | 85 | -22.3 | -20 | swoosh UI minimizar (saida de texto) |
| swoosh_text_3.wav | 244 | 145 | -22.3 | -20 | swoosh UI maximizar (entrada de texto) |
| swoosh_text_4.wav | 286 | 95 | -20.9 | -20 | swoosh de galho 0,3 s |

## thump (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| thump_1.wav | 454 | 25 | -10.1 | -16 | soco em caixa de papelao = impacto de papel grave |
| thump_2.wav | 362 | 55 | -8.3 | -16 | talao pousado na mesa = card assentando |
| thump_3.wav | 374 | 85 | -16 | -16 | folha de papelao caindo = impacto fofo grave |
| thump_4.wav | 297 | 45 | -13.6 | -16 | aviaozinho de papel batendo = toque leve de papel |

## tick (4)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| click.wav | 202 | 95 | -15.2 | -20 | clique de mouse (inscrever-se) |
| tick.wav | 192 | 5 | -22.8 | -20 | clique UI simples |
| tick_2.wav | 256 | 205 | -11.1 | -20 | clique de caneta retratil |
| tick_3.wav | 136 | 5 | -9.5 | -20 | clique plastico curtissimo |

## typewriter (5)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| typewriter.wav | 2475 | 195 | -21.2 | -21 | máquina Hermes digitando 2,5 s |
| typewriter_keys_1.wav | 1454 | 25 | -20.6 | -21 | teclas de maquina de escrever (1,5 s) |
| typewriter_keys_2.wav | 2432 | 1935 | -22.6 | -21 | teclas de maquina (2,5 s, frase longa) |
| typewriter_keys_3.wav | 1430 | 1085 | -21.7 | -21 | teclas de maquina (1,5 s, variacao) |
| typewriter_keys_4.wav | 1430 | 1085 | -21.7 | -21 | teclas de máquina de escrever vintage |

## typewriter_bell (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| typewriter_bell_1.wav | 1394 | 25 | -22.9 | -18 | sino (ding) de maquina de escrever |
| typewriter_bell_2.wav | 1064 | 235 | -19.6 | -18 | alavanca do carro + sino leve |
| typewriter_return_1.wav | 630 | 35 | -14.1 | -18 | retorno de carro/alavanca da máquina (fim de linha; só o trecho útil) |

## ui (1)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| error.wav | 894 | 365 | -20 | -17 | buzz de erro (golpe) |

## unlock (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| unlock_1.wav | 782 | 85 | -20.9 | -16 | conquista desbloqueada (videogame) |
| unlock_2.wav | 1103 | 5 | -20.3 | -16 | level up de fliperama |

## water (2)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| lake_1.wav | 7521 | 3495 | -25.3 | -26 | água do lago batendo (lap) |
| lake_2.wav | 3148 | 395 | -29.7 | -26 | água mexendo suave |

## whip (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| whip_1.wav | 298 | 75 | -14.8 | -18 | whip pan (vara no ar) curto |
| whip_2.wav | 241 | 65 | -19.1 | -18 | whip muito rapido e brilhante |
| whip_3.wav | 506 | 115 | -21.4 | -18 | whip com giro (spin) |

## whistle (3)

| arquivo | ms | hit_ms | gain_db | alvo vs voz | uso |
|---|---|---|---|---|---|
| train_whistle_1.wav | 3478 | 3205 | -21.3 | -16 | apito de trenzinho de brinquedo |
| train_whistle_2.wav | 2764 | 415 | -20.8 | -16 | apito de trem antigo |
| train_whistle_3.wav | 1400 | 155 | -20.6 | -16 | apito de trenzinho de brinquedo, 1 'piuí' (1,4 s) |
