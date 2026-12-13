# Trilha, batida e efeitos

`T` = `.claude/skills/tela-dividida/receitas/tela-dividida-premium`. Sem o MCP da Epidemic Sound conectado, peça a
trilha à pessoa.

## Trilha pelo MCP da Epidemic Sound
1. `SearchRecordings` com termo de clima (ex.: "minimal tech pulse modern", "punchy electronic beat") e
   filtro `vocals: false`, `bpm` entre 95 e 128. Fuja das ids em `trilhas_proibidas` do `plano.json`.
   Varie o clima entre vídeos (escuro, animado, minimalista); a trilha também faz o vídeo parecer diferente.
2. `EditRecording` com `targetDurationMs` = duração do vídeo em ms, `forceDuration: true`,
   `downloadAudioFormat: "WAV"`, `skipStems: true`. Acompanhe com `PollEditRecordingJob`.
3. `DownloadRecordingEdit` e salve em `DIR/out/trilha.wav`.
4. Registre: `python3 $T/scripts/sortear_estilo.py --registrar-trilha DIR <id>`.

## Medir a batida
```python
import numpy as np, subprocess
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','out/trilha.wav','-ac','1','-ar','22050','-f','f32le','-'],capture_output=True).stdout, np.float32)
hop = 220; n = len(x)//hop; fr = x[:n*hop].reshape(n, hop)
sp = np.abs(np.fft.rfft(fr*np.hanning(hop), axis=1)); f = np.fft.rfftfreq(hop, 1/22050)
e = sp[:, (f>30)&(f<200)].sum(1); o = np.diff(np.log1p(e*10), prepend=0).clip(0)
bpm = 120; per = int(round(6000/bpm))                    # 10 ms por amostra
fase = max(range(per), key=lambda p: o[p::per].sum()) / 100
print('batidas em', [round(fase + k*60/bpm, 2) for k in range(8)])
```
Veja também a energia por compasso para achar as entradas fortes (drop) e onde a trilha termina.
Um corte da trilha (silêncio) pode virar o impacto da palavra mais forte.

## Níveis (aprovados)
- Voz normalizada em -15 LUFS.
- Trilha normalizada em -25 LUFS antes de abaixar sob a voz (ducking suave: limiar 0,06, razão 2,5,
  ataque 30 ms, soltura 400 ms). Fica ~10 dB abaixo da voz. **A -32 ela some.**
- Efeitos: letreiros e cliques -27 a -34 dB; whoosh -22 (pico no meio do movimento); impacto -15 a -20;
  reverso termina exatamente no impacto.
- Final -14 LUFS, pico -1,5 dB, completado até o último quadro (`apad`), senão o vídeo perde quadros no fim.

## Eventos (`dados/sfx.json`)
Lista de `[tempo, nome, dB, âncora]`. Nomes: arquivos de `$T/assets/sfx` (snap, click, enter, whoosh, fim, holo,
ativa, pop, pop2, clique, certo, estalo, impacto, boom, reverso; ver `$T/ARQUIVOS-FALTANDO.md`). O `receitas/tela-dividida-premium/scripts/mix.py` também
aceita `quique` e `tique`, mas eles são sintetizados por código: não use (nenhum SFX sintetizado; regra R68 de
`.claude/skills/direcao-de-video/references/regras-de-ouro.md`). Para pouso e contador, use amostras reais (pop,
clique).
Âncoras: `onset` (transiente no tempo), `pico`, `fim`, `ini`. Um evento por coisa que acontece na tela:
o fio nascendo (whoosh), pousos (pop), cartões virando (clique alternado), contador (clique curto por passo),
cortes de cor (estalo), checks (certo), implosão (reverso + boom). Exemplo completo, quando houver:
`$T/exemplos/<exemplo-avatar>/sfx.json`.
