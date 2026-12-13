# Som: efeitos por vaga, trilha opcional e níveis

## Efeitos sonoros por vaga

Cada efeito é uma **vaga** com nome fixo (`assets/vagas_sfx.json`, que não está nesta cópia da receita): `whoosh`, `quique`, `tique`, `clique`, `click`, `enter`, `snap`, `estalo`, `certo`, `pop`, `pop2`, `holo`, `ativa`, `impacto`, `boom`, `reverso`, `digita`, `fim`.

O `td mix` procura o arquivo de cada vaga nesta ordem:
1. `PASTA/sfx/` do projeto (sons da própria pessoa, por exemplo baixados da Epidemic com a conta dela);
2. a pasta de sons pessoais da skill (`sfx/` dentro da pasta de dados, vale para todo projeto);
3. o pack padrão do kit (`sfx/vagas/`, sons feitos por código);
4. `quique` e `tique` são sintetizados no próprio mix se não houver arquivo.

Som sintetizado não entra em vídeo (regra R68 em `.claude/skills/direcao-de-video/references/regras-de-ouro.md`): ponha arquivo real de cada vaga em `PASTA/sfx/` (ou na pasta de sons pessoais), inclusive `quique` e `tique`.

Vale o nome da vaga ou um apelido dela, com qualquer extensão de áudio (`whoosh.wav`, `whoosh.mp3`). Sem arquivo, a vaga fica em silêncio e o mix avisa. Todo arquivo é ajustado para o nível aprovado da vaga antes de entrar, então trocar o pack não muda o volume.

**De onde vêm os eventos:** cada bloco chama `som(tempo, vaga, ganho, âncora)` (pop quando um cartão entra, tique em cada passo do contador, impacto no número, certo no check, digita em cada letra). O núcleo soma o `ativa` do início, whoosh e estalo em cada troca de cena, estalo em cada troca de cor, whoosh na entrada e na saída da tela cheia e o `fim` no último quadro. O `td mix` lê tudo da página (`dados/sfx_auto.json`).

**Efeito extra à mão:** `PASTA/dados/sfx.json`, lista de `[tempo, "vaga", ganho_db, "âncora"]`. Ganho 0 = nível aprovado; -4 = 4 dB mais baixo. Âncoras: `onset` (o transiente no tempo), `pico` (o meio do whoosh no tempo), `fim` (o som termina no tempo: reverso antes do impacto), `ini`. Para desligar os automáticos: `td mix --sem-auto` (ou `"sons_auto": false` no `projeto.json`).

**Trocar um som pela Epidemic da pessoa** (só se ela assina e conectou a conta no Claude): `SearchSoundEffects` com a busca da vaga (campo `busca` em `vagas_sfx.json`), `DownloadSoundEffect`, salvar em `PASTA/sfx/<vaga>.wav`. A licença é a da assinatura dela.

## Trilha (opcional)

Sem trilha o vídeo sai com voz e efeitos e fica bom. Com trilha:

1. **Só com licença da própria pessoa.** Pela Epidemic Sound conectada no Claude: `SearchRecordings` com um clima (ex.: "minimal tech pulse", "punchy electronic beat"), `vocals: false`, BPM entre 95 e 128. Evite as ids em `trilhas_proibidas` do `plano.json` e varie o clima entre vídeos.
2. `EditRecording` com `targetDurationMs` = duração do vídeo em ms, `forceDuration: true`, `downloadAudioFormat: "WAV"`, `skipStems: true`; acompanhe com `PollEditRecordingJob`.
3. `DownloadRecordingEdit` e salve em `PASTA/out/trilha.wav` (ou passe `--trilha arquivo.wav` no mix).
4. Registre: `TD trilha "PASTA" <id>` (o sorteio não repete as últimas 10).

**Pela Artlist** (conector da Artlist ligado no Claude, licença da assinatura da pessoa): busque no catálogo pelo mesmo clima, sem vocal, e mostre 2 ou 3 opções com a prévia. Se o conector entregar o arquivo, salve em `PASTA/out/trilha.wav`; se não entregar, peça para a pessoa baixar a escolhida no site da Artlist e salvar ali. Registre com `TD trilha "PASTA" artlist-<id>`. O conector também gera música original, com os créditos de IA da pessoa (avise antes).

Se a pessoa já tem a música licenciada num arquivo, basta copiar para `PASTA/out/trilha.wav`.

## Medir a batida (para pôr trocas de cor e entradas fortes nela)

Grave este trecho num arquivo dentro da pasta do projeto e rode com o Python do kit (`"$HOME/.edit-falando/kit" py batida.py`), trocando o caminho e o BPM.
```python
import numpy as np, subprocess, os
ff = os.environ.get('FFMPEG', 'ffmpeg')
x = np.frombuffer(subprocess.run([ff, '-v', 'error', '-i', 'PASTA/out/trilha.wav', '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
hop = 220; n = len(x) // hop; fr = x[:n * hop].reshape(n, hop)
sp = np.abs(np.fft.rfft(fr * np.hanning(hop), axis=1)); f = np.fft.rfftfreq(hop, 1 / 22050)
e = sp[:, (f > 30) & (f < 200)].sum(1); o = np.diff(np.log1p(e * 10), prepend=0).clip(0)
bpm = 120; per = int(round(6000 / bpm))                    # 10 ms por amostra
fase = max(range(per), key=lambda p: o[p::per].sum()) / 100
print('batidas em', [round(fase + k * 60 / bpm, 2) for k in range(16)])
```

## Níveis (aprovados)

- Voz normalizada em -15 LUFS antes de somar.
- Trilha em -25 LUFS antes de abaixar sob a voz (ducking suave: limiar 0,06, razão 2,5, ataque 30 ms, soltura 400 ms). Fica ~10 dB abaixo da voz. Mais baixo que isso ela some no celular.
- Efeitos: começar baixo. Cliques e letreiros bem abaixo da voz; whoosh com o pico no meio do movimento; impacto mais forte; reverso termina exatamente no impacto.
- Final em -14 LUFS, pico -1,5 dB, completado até o último quadro (senão o vídeo perde quadros no fim).
