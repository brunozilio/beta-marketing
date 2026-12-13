# Edit premium emocional: instalar no Windows

Receita do edit premium de pessoa falando: câmera vertical, letreiros, roto com SAM 2.1, telas cheias de mesa, efeitos
sonoros e níveis de áudio. Tudo roda local: na GPU NVIDIA no Windows, na GPU do chip Apple (MPS) no Mac.

## 1. Onde fica
A receita é parte da skill `edit-falando`, em `.claude/skills/edit-falando/receitas/falando-premium-emocional/`. O
Claude Code acha a skill sozinho quando a pessoa pede "edita nesse padrão".

## 2. Instalar (uma vez, ~15 a 25 min, a maior parte é download)
Pré-requisito: driver NVIDIA atualizado.

O instalador do Windows (`INSTALAR.bat`, que chama `instalar_windows.ps1`, e o `VERIFICAR.bat`) não acompanha esta
cópia: peça à pessoa a pasta original da skill. Com ele em mãos:

1. Dois cliques em `INSTALAR.bat`.
   - Se o Windows mostrar "O Windows protegeu o computador", clique em **Mais informações** e depois em **Executar assim mesmo**.
   - Aceite se pedir permissão para instalar ffmpeg, Python ou Git.
2. Espere a janela terminar. No final tem que aparecer **TUDO PRONTO** (com a GPU em "GPU CUDA").
3. Para conferir de novo depois: dois cliques em `VERIFICAR.bat`, ou `editpy $env:EDIT_SKILL\motor\verificar.py`.

Jeito manual: PowerShell na pasta, `Set-ExecutionPolicy -Scope Process Bypass` e `.\instalar_windows.ps1`.

O instalador coloca: ffmpeg, Python 3.11, Git, PyTorch com CUDA 12.4, SAM 2.1 (pesos da Meta, ~1,2 GB), faster-whisper
(o modelo large-v3 baixa sozinho na 1ª transcrição, ~3 GB), MediaPipe e OpenCV.

Depois, restaure os recortes de papel e a trilha de exemplo: `receitas/falando-premium-emocional/ASSETS-NO-ACERVO.md`.

## 3. Usar
No Claude Code: "edita esse vídeo no padrão premium: C:\...\bruto.mp4". O Claude segue `receitas/falando-premium-emocional.md`,
onde também estão os comandos manuais (seção 1).

No Mac não há instalador: use o Python do ambiente do projeto (com torch, sam2, faster-whisper, mediapipe, opencv) e o
ffmpeg do Homebrew; `python motor/verificar.py` mostra a GPU como "Apple Silicon (MPS)".

## 4. O que usa a GPU
- SAM 2.1 (recorte da pessoa para o texto atrás da cabeça): CUDA em bfloat16; MPS no Mac.
- Whisper large-v3 (transcrição com tempo por palavra): CUDA float16; no Mac, CPU int8 (o faster-whisper não usa MPS).
- Render: nitidez, gradação de cor e grão de cada quadro em CUDA (MPS no Mac); câmera e letreiros em paralelo nos núcleos da CPU.
  Com CUDA, cada processo usa ~0,5 GB de VRAM (padrão: até 10 processos).

## 5. O que tem na pasta
- `motor/`: os scripts.
- `referencias/`: os estudos quadro a quadro das duas referências.
- `restaurar_assets.sh`: traz de volta os arquivos grandes do acervo.

O motor também espera, na mesma pasta, `assets/fontes` (Inter Tight, Instrument Serif, Libre Baskerville, licença OFL),
`assets/sfx` (cliques, snap cortado, whooshes, flash, teclado, impactos), `assets/props` (recortes de papel), `exemplos/`
(roteiro e trilha do vídeo de exemplo) e `modelos/` (pesos do SAM 2.1, baixados pelo instalador). Se faltar alguma dessas
pastas depois da instalação e da restauração, pergunte à pessoa onde está a pasta original da skill.

Os sons e a trilha do Epidemic Sound são licenciados para a conta do time: use só em produções dessa conta.
