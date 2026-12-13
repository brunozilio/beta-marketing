# Estudar vídeo quadro a quadro

## Como você vai "assistir"
Você não tem entrada de vídeo. Então transforme o vídeo em IMAGENS com timecode carimbado + TEXTO (cortes e transcrição por palavra) e leia as imagens com a ferramenta Read (ela mostra JPG/PNG para você). É assim que você vê cada quadro.
Nunca descreva algo que você não viu numa imagem lida. Cite sempre timecode e nº do quadro.

O script é `receitas/estudo-quadro-a-quadro/scripts/vtools.py`, dentro da pasta desta skill (`${CLAUDE_SKILL_DIR}`, a "Base directory" que aparece quando a skill carrega; no projeto, `.claude/skills/estudar-referencia/`). Nos comandos abaixo, `VT` = `python "${CLAUDE_SKILL_DIR}/receitas/estudo-quadro-a-quadro/scripts/vtools.py"` (no Mac, `python3`).

## 1. Preparar (primeira vez em cada computador)
- Confira `ffmpeg`, `ffprobe`, `yt-dlp` e `python`. Instale o que faltar. Windows: `winget install Gyan.FFmpeg` e `winget install yt-dlp.yt-dlp`; Mac: `brew install ffmpeg yt-dlp`.
- `ffmpeg -hide_banner -filters` precisa listar `drawtext`, `tile` e `scdet`. Sem `drawtext`, instale um build completo do ffmpeg (com libfreetype).
- Transcrição: `pip install faster-whisper` (placa NVIDIA: também `pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`).
- O script usa a GPU sozinho (CUDA na NVIDIA, VideoToolbox no Mac) e cai para a CPU se falhar.

## 2. Baixar (se for link)
Crie `estudo_<nome>/` na pasta do projeto (nunca dentro da pasta da skill).
```
yt-dlp -f "bv*[height<=1080][fps>=50]+ba/bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "estudo_<nome>/src/%(id)s.%(ext)s" "<LINK>"
```
Prefira 50/60 fps (você vê cada passo da animação). Não baixe legendas do YouTube (dá erro 429); transcreva local.

## 3. Estudar, nesta ordem
Defina a variável de ambiente `OUT` apontando para `estudo_<nome>/` (as saídas caem lá).
1. **Ficha:** `VT info VIDEO` → anote fps nativo, resolução e duração.
2. **Visão geral:** `VT sheet VIDEO 2` → folhas de contato 5x4, um quadro a cada 2 s (vídeo com mais de 15 min: passo 3 a 5). Leia TODAS, várias por vez. No gancho, faça outra mais densa: `VT sheet VIDEO 0.5 0 90`.
3. **Ritmo:** `VT cuts VIDEO` → cortes/min, duração dos planos e o tempo de cada corte.
4. **Fala:** `VT transcribe VIDEO` → texto com tempo por palavra (serve para medir se um texto entra antes ou depois da palavra falada).
5. Com isso, liste os MOMENTOS que importam: cada entrada/saída de texto ou grafismo, transição, efeito, zoom, corte no beat.
6. **Tira quadro a quadro de CADA momento, no fps nativo:** `VT strip VIDEO 07_bandeira 7.5 1.0` → todos os quadros de 1 s numa grade, cada um com timecode + nº do quadro. Galeria de N quadros seguidos: `VT strip VIDEO nome 7.65 10q "" 5` (10 quadros, 5 colunas). Máximo de 60–90 quadros por tira; trecho maior = várias tiras.
7. **Prints em resolução cheia** só para ler texto, fonte e detalhe: `VT still VIDEO 7.7 1:02.5`.
8. **Cores:** `VT cor VIDEO 7.9 0.62,0.45,0.72,0.55` → hex da região (x0,y0,x1,y1 em fração da tela). Confira a região num print antes.
9. Cada quadro como arquivo solto, se precisar: `VT frames VIDEO 7.65 10q`. Não leia milhares de imagens: só o que responde à pergunta.

## Regras
- Tiras sempre no fps NATIVO (não pule quadro); o timecode carimbado é o absoluto do vídeo.
- Meça em quadros e ms: "o texto entra em 4 quadros (67 ms) com overshoot", "a legenda troca 0,3 s antes da palavra".
- Se não deu para ver, não chute: faça uma tira mais curta ou um print.
- Você não ouve o áudio: a fala vem da transcrição. Se o foco incluir trilha/SFX, separe voz e música com Demucs (`demucs --two-stems=vocals`) e meça volume com `ffmpeg -af ebur128`.
- Leia as imagens em paralelo. Folhas a 384 px e tiras a 320 px já são legíveis; resolução cheia só nos prints.

## Entrega
Em `estudo_<nome>/`: `sheets/`, `strips/`, `prints/`, `*.cortes.json`, `*.transcricao.json` e um `ANALISE.md` com:
- ritmo (cortes/min, plano médio, gancho vs. resto);
- legenda (fonte, peso, caixa, cor, posição, palavras por bloco, quando aparece);
- cada tipo de texto/grafismo/motion: como entra e sai (em quadros), easing, duração, cor (hex), fonte, posição, citando a tira que prova;
- transições e efeitos; trilha e SFX, se pedido;
- no fim, uma RECEITA para replicar o estilo.
