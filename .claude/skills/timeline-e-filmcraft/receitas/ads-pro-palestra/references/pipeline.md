# Pipeline: do bruto a três reels verticais prontos

Exemplo de trabalho: palestra em palco. Cam A = aberta/andando, proxy (4K 59,94, 373 s); Cam B = câmera fechada FX3
(4 clipes, 4K 59,94 HEVC); gravador Zoom H5 = voz limpa (30 min, mono duplo). Saída: 3 reels, 1080x1920, 25 fps,
30 a 44 s cada. As pastas de cada script vêm de variáveis de ambiente: veja `receitas/ads-pro-palestra/scripts/paths.md` (nunca mude
calado: diga à pessoa).

Trabalhe numa pasta de rascunho por reel (`work/r1`, `r2`, `r3`) e guarde as entregas em pastas `REELS/` numeradas por
etapa.

0. **Pré-checagem**: `receitas/ads-pro-palestra/scripts/check_requirements.py` (fora do AE; dentro do AE o `receitas/ads-pro-palestra/scripts/build_ae4.jsx` confere
   efeitos e fontes na partida). Ver `receitas/ads-pro-palestra/references/plugins_and_fallbacks.md`. Ofereça a montagem segura se precisar.
   Pergunte antes de abrir ou fechar After Effects ou Premiere quando a pessoa pode ter projetos abertos; **nunca mate o
   programa dela**.
1. **Sincronizar cada câmera com o áudio do Zoom**: `receitas/ads-pro-palestra/scripts/sync_global.py` (GCC-PHAT do áudio de cada câmera contra o Zoom, o
   arquivo inteiro), depois `receitas/ads-pro-palestra/scripts/sync_refine.py` (refino local de +/-1 s) e `receitas/ads-pro-palestra/scripts/sync_check_offsets.py` (janelas de 8 s: acha um
   segundo offset e deriva de relógio). Resultado: o tempo do Zoom em que cada clipe começa. Os clipes da Cam B
   sincronizam com menos de 1 ms; a Cam A (microfone da sala) só com uns +/-30 ms; um clipe pode mostrar dois offsets
   candidatos (ex.: 0 e -54 ms, deriva lenta): escolha por reel pelo que domina na janela do reel e diga à pessoa.
2. **Transcrever**: `transcribe.py <wav> <out.json>` (faster-whisper large-v3, tempo por palavra, detecção de idioma;
   passe um wav mono de 16 kHz como array do numpy, porque o `av` instalado rejeita `metadata_errors`). O Whisper adianta
   as palavras (uns 0,2 a 0,5 s nessas palestras): nunca corte nele sem a checagem de vale do passo 4. Leia também os
   buracos que o VAD pulou (ele pode descartar dezenas de segundos de fala).
3. **Escolher os reels**: prioridade aos trechos que têm **Cam B** (fechada, melhor imagem), depois a melhor
   história, gancho e fechamento. Três reels de 30 a 45 s. Explique a escolha e o que NÃO foi avaliado; ofereça comparar
   alternativas. A Cam A serve para inserts e para quando falta a Cam B.
4. **Decupado (corte)**: `receitas/ads-pro-palestra/scripts/cut_reels.py`: trechos `(talk_in, talk_out, cam)` no tempo da Cam A; áudio só do Zoom; todo
   corte de áudio preso aos 20 ms mais quietos entre -0,18 e +0,04 s (entradas) / -0,04 e +0,22 s (saídas) do tempo
   nominal, fades de 12 ms, **trechos contíguos juntados para nenhuma sobreposição repetir palavra**; ganho fixo para
   -16 LUFS (meça antes, aplique ganho + limitador; nada de loudnorm dinâmico num corte). Retranscreva cada corte e
   leia. Entregue os cortes brutos primeiro e espere a aprovação se a pessoa pediu para "separar primeiro".
5. **Placa**: `plate4k.py <reel-name> <workdir>`: 3840x2160, com cor (`curves 0/0 .25/.15 .5/.47 .75/.82 1/1` +
   `eq saturation 1.45 contrast 1.08`; o material da Cam B é chapado, quase log), `fps=25` (igual à comp), x264
   veryfast crf 16 com `rc-lookahead=8:threads=4` (o padrão dá malloc com pouca RAM). Também grava `voice.wav`.
6. **Posição da cabeça**: `receitas/ads-pro-palestra/scripts/shots_grid.py` faz um quadro com grade por plano (rótulos em pixels 4K): leia o centro da
   cabeça `(x, y, altura da cabeça)` no olho para `shots.json` `[reel_in, duration, x, y, h]`, depois
   `receitas/ads-pro-palestra/scripts/track_head_sam2.py` (SAM 2.1 large, ponto + caixa a 40% de cada plano, propagando para os dois lados) ->
   `track.json` (centroide por quadro). **Descarte o track do SAM nos planos abertos de cabeça pequena** (ele pula para
   o objeto errado) e use 3 a 6 pontos à mão.
7. **Cenas e letreiros**: escreva `scenes_<tag>.py`: `(t0, t1, "talk", enquadramento, [(lado L/R/C, [(tempo, texto,
   papel, cor)])])`, `CARDS = [...]`. Tempos das palavras alinhadas; a palavra herói da frase é a grande (1 ou 2
   palavras), o resto linha pequena ou legenda. `words.json` = `[{t, w, e}]`. Rode `python design3.py <tag>` ->
   `job.json` (precisa imprimir `problems: 0`).
8. **Montar no After Effects**: `receitas/ads-pro-palestra/scripts/build_ae4.jsx` (`var ADSPRO_TAG='r1'; $.evalFile(...)`; opcionais `ADSPRO_SAFE=true`,
   `ADSPRO_ROOT`). Monta DENTRO do projeto salvo que está aberto, uma pasta por reel, e nunca fecha nem apaga nada fora
   da própria pasta do reel. Crie um projeto NOVO para o cliente (`app.project.save(new File(...))` de um projeto
   vazio); nunca monte no `.aep` de referência do autor. No `motion`, `receitas/ads-pro-palestra/scripts/build.sh` (ver `receitas/ads-pro-palestra/references/motion.md`).
9. **Conferir sem renderizar**: leia o log, conte as camadas por comp; quadros de QC só se a pessoa permitir render.
   **Se a pessoa disse "não renderize", não renderize nada, nem quadros.**
10. **Trilha**: `receitas/ads-pro-palestra/scripts/music_scan.py`: energia, tempo e centroide das faixas candidatas que a pessoa já tem; suave e lenta
    para o reel emocional, média e quente para a história, com pulso para metas. Evite faixas usadas em outros
    projetos. Escolha, diga por quê e diga que não ouviu.
11. **SFX + stems da trilha**: `receitas/ads-pro-palestra/scripts/audio_lee.py` (digitação em todo letreiro, whoosh nos movimentos laterais da câmera, hit
    nos punch-ins, riser antes da última palavra grande, trilha abaixando sob a fala, +6 dB nas pausas, fade de 1,5 s)
    -> stems + MIX por reel. Se a pessoa recortou os renders no Premiere, rode `receitas/ads-pro-palestra/scripts/audio_conform.py`: ele lê os clipes V1
    de cada sequência (`seq_start, seq_end, media_in`) e adapta cada stem aos cortes dela (fades de 6 ms nas emendas).
12. **Premiere** (opcional): adicione os stems e exporte por scripts .jsx avaliados dentro do Premiere. **Confira o nome
    e o ID do projeto ativo antes de cada escrita** (o handle segue o projeto ativo); faça backup do `.prproj` antes;
    mexa só na sua bin. A exportação H.264 "Match Source" do Premiere sai com áudio PCM e +0,1 dBFS:
    `ffmpeg -i in.mp4 -map 0:v -map 0:a -c:v copy -af volume=-1.5dB -c:a aac -b:a 256k out.mp4` (fica perto de -14 LUFS,
    pico < -1 dBFS). Sem Premiere, faça o mesmo no ffmpeg: `receitas/ads-pro-palestra/scripts/audio_conform.py` grava o wav do MIX; junte com o render.
13. **Pedidos de correção** ("a palavra X está cortada"): ache o corte com uma tabela de energia de 10 ms da voz em
    volta do tempo, converta o tempo da sequência para o do render pela lista de clipes e veja se o corte é do autor ou
    seu. Entregue exatamente o que foi pedido: **1,0 s de vídeo bruto (4K, 25 fps, sem letreiro) + o wav da voz desse
    segundo, começando no ponto do corte**, das câmeras e do Zoom de ORIGEM (não do reel já cortado), com o mesmo ganho
    do reel. Arquivos numa pasta numerada, com uma nota curta do que o áudio mostra.

Pastas: `01_decupado`, `02_decupado_<cliente>`, `AE/` (projeto + renders), `05_audio` / `05_audio_conformado`,
`06_exportados`, `07+_ajustes`.
