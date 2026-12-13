# Áudio, QA e entrega

## Trilha (Epidemic Sound MCP)

- Nunca repetir faixa já usada: confira os IDs do Epidemic no registro de trilhas usadas (`acervo/trilhas-registro/`) antes de escolher e registre as novas depois da entrega.
- Fluxo: `SearchRecordings` (ex. "upbeat groovy instrumental confident business", sem vocal) → ouvir/medir 2–3 candidatas → `DownloadRecording` em WAV → `ed/music/<S>_<faixa>.wav`. Registre em `ed/music_plan_<S>.json` (`{"blocks":[{"title","epidemic_id","artist"}]}`).
- **Alinhar o drop:** ache as batidas (`librosa.beat.beat_track`) e a parte de energia; escolha `MUSIC_OFFSET` para uma batida forte cair exatamente no **fim da pausa** (quando o conteúdo começa: o mix põe um `boom` ali). O build guarda as batidas no spec (usadas pelo `flip`).
- A trilha toca contínua do início ao fim, com fade de 1,4 s no fim. Confira que ela **está presente nos primeiros segundos** (faixa com intro muito quieta deixa o gancho sem música) e que não tem buraco no meio.

## SFX (kit em `ed/sfx`, Epidemic, já licenciado)

| som | onde | nível típico (dB) |
| --- | --- | --- |
| `whoosh` | ~0,08 s antes de cada whip/troca de mundo | −10 a −11 |
| `swish` | saída de cena / volta ao vídeo | −11 (−16 no lower third) |
| `boom` | 1º quadro, impacto de objeto, número forte, **fim da pausa** (−4) | −4 a −13 |
| `pop` | marca-texto no papel, palavra cinética | −8 a −11 |
| `shimmer` | entrada da capa, brilho em objeto | −19 a −20 |
| `riser` | ~0,1 s antes da capa | −12 |
| `papel` | papel pousando na mesa | −14 |
| `counter` / `kaching` | odômetro / valor de dinheiro | −15 / −12 |
| `click` | automático em cada batida do `flip` | −17 |
| `t_snap1` / `t_mouse` / `t_enter` | **automático**: clique na 1ª palavra de cada frase (−52) e na 1ª key (−36), estalo alinhado ao quadro | bem baixinho |

`SFX = [[t, "nome", dB], ...]` no roteiro. Um SFX por evento visual; não encher.

## Mix (`mix.py`)

1. Voz da base: highpass 70 Hz, lowpass 15 kHz, compressor (−21 dB, 2,6:1, ataque 8 ms, release 160 ms, makeup 2), presença +2 dB em 3,2 kHz.
2. Trilha a −15,5 dB, **ducking de 55 %** quando ele fala (envelope da voz suavizado em 0,25 s).
3. SFX + cliques de lettering.
4. `loudnorm` em 2 passadas → **−14 LUFS, TP −1,2, LRA 9** → `out/<S>_mix.wav`.

## Final (`finalizar.py`)

H.264 High (VideoToolbox 20 Mb/s no macOS; NVENC p7 hq, CQ 18, 14 Mb/s, máx. 20, com NVIDIA; senão libx264 CRF 16), yuv420p, AAC 256k 48 kHz, faststart. Imprime duração, LUFS, true peak, quadros pretos e salva `cap/<S>_final.jpg`.

## QA completo (antes de entregar: valida tudo, confere textos e áudio, só entrega pronto)

1. **Técnico:** −14 ±0,5 LUFS, TP ≤ −1,0, 0 quadros pretos, 1080×1920, duração = base.
2. **Texto × fala:** toda palavra na tela bate com o que o falante diz (grafia de siglas: 401(k), IRA, IUL; nomes próprios). Nada partido no meio de um termo.
3. **Quadros:** leia a prancha e stills extras em cada troca de cena; rosto inteiro no card/círculo; nada fora da safe zone; nenhum flick de 1 quadro.
4. **Áudio da fala:** `PYW <SK>/motor/corte/conferir_emendas.py <final.mp4> en` + janelas nas emendas de risco. Início sem sobra, fim sem palavra comida, sem tropeço, bordão inteiro.
5. **Música:** presente no gancho, sem buraco, até o fim; voz sempre na frente.
6. **Fecho:** o short termina com a ideia concluída.
7. **Consistência:** o que foi corrigido num short está corrigido nos outros.

## Entrega

- Local: `<P>/entrega/final/`. Pré-visualização leve opcional (720p) só se a pessoa pedir.
- **Nomes:** cliente com entregáveis em inglês = **inglês**: `<Falante>_Short_0N_<Title_In_English>.mp4` (ex. `_Short_02_No_Money_in_7_years.mp4`). Revisão de nota do cliente = mesmo nome + `_v2`.
- Drive (rclone, remote `zimdrive:`):
```
R=rclone
D="zimdrive:MENSALISTAS/<cliente>/<ANO>/<MÊS EM MAIÚSCULAS>/CORTES Podcast <Falante>"
$R mkdir "$D"; $R copy "<P>/entrega/final" "$D" --transfers 3 --drive-chunk-size 64M -v; $R lsl "$D"; $R link "$D"
```
  Se a pessoa pedir para subir na plataforma do cliente ou no Asana, resolva sozinho (MCP conectado ou Claude in Chrome), sem pedir para ela arrastar arquivo.
- Responder com: pasta local, link do Drive, duração/LUFS de cada short e o que foi conferido.
