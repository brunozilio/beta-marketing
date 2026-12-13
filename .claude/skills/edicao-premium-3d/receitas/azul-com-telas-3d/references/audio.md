# Áudio: trilha, efeitos e master

## Trilha (MCP da Epidemic Sound)

**Direção:** cinematográfica e emocional, orquestral/piano, sem vocal, com build → clímax → decaimento. Nada de indie-pop.

**UMA faixa diferente por short e nunca repetida:**
- antes de escolher: `python registrar.py check <ids>` (registro de trilhas em `acervo/trilhas-registro/`);
- na entrega: `registrar.py add "<projeto>/NN_<Nome>" audio_lib/plans/NN_music_plan.json`.

**Fluxo no MCP:**
1. `SearchRecordings`:
   - termos de humor: cinematic, emotional, hopeful, sentimental, inspiring, orchestral, piano, "no vocals";
   - filtro `vocals: false`;
   - tema do short (casa, família, estresse, negócio).
2. Conferir no `registrar check`.
3. `EditRecording(id, {targetDurationMs: (duração do vídeo + 15) * 1000, downloadAudioFormat: "WAV", forceDuration: true, maxResults: 1–3, skipStems: true})`.
4. `PollEditRecordingJob` → `DownloadRecordingEdit` → baixar a URL (expira em ~1 dia) para `audio_lib/music/NN_<Nome>.wav`.
   - Modelo: `receitas/azul-com-telas-3d/motor/extras/baixar_trilhas_cinema.py`. Guarda a antiga em `music/_anterior`, atualiza `catalog.json` e `plans/`.
5. **Conferir o envelope** em janelas de 1 s, no trecho que o mix vai usar. Faixas orquestrais podem ter uma PAUSA dramática quase muda antes do acorde final, e ela pode cair logo antes do CTA. Para tirar:
   - baixe o preview do original (`audioFile.lqmp3Url` do SearchRecordings);
   - ache a pausa no envelope;
   - peça outro edit com `preferenceRegions: [{startMs, endMs, preferenceType: "AVOID"}]`;
   - se quiser fixar o final: `requiredRegionsAtOffsets: [{startMs: <início do final>, endMs: <fim>, offsetMsInEdit: <alvo>}]`.
   - Se as duas restrições juntas não gerarem edit (`edit: null`), use só o AVOID.

## Mix (`receitas/azul-com-telas-3d/motor/eng/mix.py`, rodado pelo `fecha.sh`)

**Trilha:**
- **`inicio_auto`:** escolhe de onde a trilha começa para o CORPO da música acabar 2 s antes do fim do vídeo. O decaimento natural fecha o CTA ("vai até o fim").
  - O corpo é o percentil 85 do envelope suavizado em 1 s.
  - Com a mediana, o clímax vem cedo e o CTA fica sem música.
- **`conferir_fim`:** avisa "AVISO TRILHA: cai antes do fim" se algum segundo dos 6 finais ficar 9 dB abaixo do corpo.
- **`subida_intro`:** faixa cinematográfica com introdução longa e baixa deixa o GANCHO sem música (ex.: −12,6 dB nos 10 s iniciais).
  - Como um editor no fader: sobe a introdução até 10 dB enquanto o nível (3 s) estiver mais de 4 dB abaixo da média, e desce suave quando o corpo se firma por 2 s.
  - Clímax e final intocados.
  - `SEM_SUBIDA = {NN}` deixa idêntico um mix já aprovado.
  - Quedas curtas no MEIO da música (1–2 s) ficam: são dinâmica, e preencher bombeia.
- **Ganho:** `TRILHA_DB = -15` em relação a `TRILHA_REF_LUFS = -15.3` (normalizado pelo LUFS da faixa). Fica ~13 dB abaixo da voz na média e ~9 dB no pico.
  - É 5 dB abaixo da receita do edit premium (skill `edit-falando`): a trilha fica um pouco mais baixa.
- **Ducking:** sidechain da voz (threshold 0,035, ratio 5, attack 40 ms, release 650 ms). Fade in 0,6 s e out 1,2 s.

**Voz:** a polida do estágio 1, com highpass 70 Hz e compressão leve (ratio 2).

**Efeitos** (níveis = pico RMS de 1 ms; `SFX_DB = -3` aplicado em geral):

| Evento | Arquivo | Nível |
|---|---|---|
| clique de letra, linha que sobe ou chave | `t_snap1` / `t_mouse` / `t_enter` alternando, sem repetir seguido | −29,2 −3 |
| clique de letra, linha pequena | idem | −46,1 −3 |
| pop do ícone | `popup_c_Bubbly` (sozinho; sai o clique ±0,18 s) | −38 |
| entrada da tela 3D | `swoosh_1` | −27 |
| letras 3D pousando | `impact_1` / `impact_2` | −20 |
| entrada/saída de cena cheia | `whoosh_a` / `whoosh_b` | −26,8 −3 |
| movimento rápido de câmera | `best_whoosh` | −12,9 −3 |
| começo / fim do vídeo | `inicio_flash` / `final_acute` (o FIM do arquivo no último quadro) | −9,9 −3 / −15,8 −3 |

- **Letras:** um clique por grupo de linhas que entram juntas (até 0,08 s). O estalo cai no quadro da entrada. Toda linha tem clique, inclusive as do bloco lateral.
- **Os SFX de letra são os do kit do edit premium** (skill `edit-falando`), com os mesmos arquivos e níveis. Referência nomeada pela pessoa = copiar arquivos e níveis, não inventar.
- **NÃO usar:**
  - shimmer/brilho: soa como címbalo;
  - swish de entrada;
  - os cliques da Epidemic no lugar dos do kit;
  - "Pop Up 02", que é gamey;
  - "Glass UI", com pico no fim;
  - SFX de ícone além do pop baixinho.
- **B-roll em sequência rápida** (lista "homes, / buildings, / solid structures"): `whoosh=False` em cada broll da lista. Só o clique das letras marca cada imagem.

**Master:** loudnorm em 2 passadas (`I=-14, TP=-1.2, LRA=11`, `linear=true`). Uma passada só fica em −15,4 em vídeo curto.
- Se o `audio_qa.py` acusar true peak acima de −1,0 dBTP depois do AAC, ponha `TP_SHORT = {NN: -1.6}`.

## Medições de controle

- **`receitas/azul-com-telas-3d/motor/eng/trilha_vs_voz.py`:** por short, mede o LUFS da trilha (com ganho e trecho do mix) e o pico em janela de 3 s contra a voz.
  - A régua é o short já aprovado.
  - Ninguém passa a régua em mais de 3 dB.
- **`receitas/azul-com-telas-3d/motor/eng/audio_qa.py`:**
  - LUFS ±0,5 e true peak ≤ −1,0;
  - clipping, clique no 1º quadro, fade no fim;
  - buraco de trilha no meio (janela 12 dB abaixo do corpo);
  - efeito fora do vídeo.
- **Os avisos que são NORMAIS:**
  - "fim −30 dB": o `final_acute` termina no último quadro;
  - "efeito fora do vídeo" exatamente na duração: é o mesmo `final_acute`;
  - "mesmo efeito colado" nos impactos das letras 3D.

## Voz padrão: "Locutor rádio"

Cadeia de voz padrão para todos os vídeos:
1. DaVinci: Voice Isolation 100 + Dialogue Leveler (moderate, background reduction) na voz já cortada; render "Audio Only".
2. `receitas/azul-com-telas-3d/motor/estagio1/presets_voz.py`, preset `3_Locutor_radio` (grave de proximidade 120 Hz +4, médio 320 Hz −3, presença 5 kHz +3, ar 12 kHz +2, de-esser, compressor 4:1 + 6:1), loudnorm −16 LUFS em 2 passadas.

Não use o Enhance automático de voz: o resultado fica ruim.
