# Técnico: bruto, sincronia, render, conferência

## Bruto de celular
- No `.MOV` do iPhone o áudio costuma começar ~0,133 s depois do vídeo. Extrair com `-vn` joga o áudio para 0 e adianta a voz 4 quadros. Ler o primeiro pts de cada fluxo (`showinfo` / `ashowinfo`) e compensar. Os `novo_projeto.py` das receitas já fazem isso.
- iPhone grava em HDR (HLG) e com fps variável: converter para SDR (zscale + tonemap hable) e fps constante antes de tudo. As receitas fazem sozinhas.
- No Windows, OpenCV e MediaPipe não abrem caminho com acento: projeto em pasta sem acento.

## Sincronia: só diga "sincronizado" com medida
- Áudio contra áudio extraído do mesmo jeito não pega erro (os dois lados carregam o mesmo desvio). Medir a voz final contra o áudio original extraído com `-copyts`, ou boca contra boca (Face Mesh, lábios 13/14).
- No podcast, o `conferir.py` mede plano a plano o áudio final contra o áudio da própria câmera. Acima de 40 ms é aviso.

## Leitura e render de quadro
- `ffmpeg -ss T -i` (busca rápida) às vezes cai um quadro antes. Para quadro exato: saltar até ~2 s antes e usar `select='gte(n+pre,N)'`, ou recodificar com número fixo de quadros (`-frames:v`).
- `image2pipe` + `tmix` perde quadros calado: `-reinit_filter 0` e `format=rgb24` no começo do `-vf`. Sempre contar os quadros de cada segmento antes de juntar.
- Motion blur: 10 subquadros com obturador de 0,65 nas janelas rápidas (3 dá cópias). Carrossel 3D precisa de 10 o tempo todo.
- Grão estoura o arquivo: `noise=c0s=5` + crf 18 + `-maxrate 30M -bufsize 60M`.
- Fontes no Chromium: `font-display:block`, `document.fonts.load` antes do primeiro quadro, `--force-color-profile=srgb --disable-lcd-text --font-render-hinting=none`.

## Entrega
- PDF de imagens: o PDF do Chromium quebra no Preview do Mac; entregar páginas em alta resolução e conferir.
- Vídeo grande para o Drive: `rclone` (remoto `gdrive:`), não o MCP nem o navegador.
- Antes de entregar, olhar a folha de contato e os quadros dos cortes. Corrigir num still custa segundos; depois do render, minutos.
