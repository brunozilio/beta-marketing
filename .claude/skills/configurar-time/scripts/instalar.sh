#!/usr/bin/env bash
# Instala o que o time precisa no macOS, por nível. Pode rodar de novo: pula o que já está pronto.
# Uso (na raiz do projeto):
#   bash .claude/skills/configurar-time/scripts/instalar.sh design   # Node + Playwright (peças em HTML)
#   bash .claude/skills/configurar-time/scripts/instalar.sh video    # design + ffmpeg, Blender, Python e modelos
# Log em instalacao.log na raiz. Códigos de saída: 0 pronto, 10 falta Homebrew, 11 sistema sem suporte, 1 erro.

set -euo pipefail
NIVEL="${1:-}"
case "$NIVEL" in design|video) ;; *) echo "Uso: instalar.sh design|video"; exit 1 ;; esac

AQUI="$(cd "$(dirname "$0")/.." && pwd)"
cd "$AQUI/../../.."
RAIZ="$(pwd)"
LOG="$RAIZ/instalacao.log"
exec > >(tee -a "$LOG") 2>&1
passo() { printf "\n==> %s\n" "$1"; }
tem()   { command -v "$1" >/dev/null 2>&1; }

[ "$(uname -s)" = "Darwin" ] || { echo "Este instalador só cobre macOS."; exit 11; }
[ -x /opt/homebrew/bin/brew ] && eval "$(/opt/homebrew/bin/brew shellenv)"
[ -x /usr/local/bin/brew ] && eval "$(/usr/local/bin/brew shellenv)"
tem brew || { echo "FALTA_HOMEBREW: instale o Homebrew primeiro (pede a senha do Mac)."; exit 10; }

# ---------- design ----------
passo "Node"
tem node || brew install node
passo "Playwright e Chromium"
npm install --no-audit --no-fund
npx --yes playwright install chromium

if [ "$NIVEL" = "design" ]; then passo "Nível design pronto"; exit 0; fi

# ---------- vídeo ----------
passo "uv, ffmpeg completo e Blender"
tem uv || brew install uv
brew list ffmpeg-full >/dev/null 2>&1 || brew install ffmpeg-full
# O ffmpeg comum não tem drawtext/legendas/zscale: o ffmpeg-full fica no lugar dele.
# Para voltar: brew unlink ffmpeg-full && brew link ffmpeg
brew unlink ffmpeg >/dev/null 2>&1 || true
brew link --overwrite --force ffmpeg-full
[ -d /Applications/Blender.app ] || brew install --cask blender

passo "Ambiente Python (.venv)"
[ -x .venv/bin/python ] || uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r "$AQUI/requisitos/python-video.txt"
# SAM 2 sai do repositório oficial, no commit testado, sem compilar extensão de GPU.
SAM2_BUILD_CUDA=0 uv pip install --python .venv/bin/python --no-build-isolation \
  "sam-2 @ git+https://github.com/facebookresearch/sam2.git@2b90b9f5ceec907a1c18123530e92e794ad901a4"
# Outros pacotes trazem um OpenCV sem os módulos extras: o contrib é reinstalado por último.
uv pip install --python .venv/bin/python --reinstall --no-deps opencv-contrib-python==4.11.0.86
.venv/bin/python -c "import cv2; cv2.ximgproc; import torch, sam2, faster_whisper, mediapipe; print('python ok')"

passo "Modelos (acervo/modelos, ~1,3 GB)"
mkdir -p acervo/modelos
baixa() {  # nome url tamanho
  local f="acervo/modelos/$1"
  if [ -f "$f" ] && [ "$(stat -f%z "$f")" = "$3" ]; then echo "já tem $1"; return; fi
  curl -fL --retry 3 -C - -o "$f" "$2"
  [ "$(stat -f%z "$f")" = "$3" ] || { echo "tamanho errado em $1"; exit 1; }
}
baixa sam2.1_hiera_large.pt      https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_large.pt 898083611
baixa sam2.1_hiera_base_plus.pt  https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_base_plus.pt 323606802
baixa rvm_resnet50_fp32.onnx     https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx 107479165
baixa face_detection_yunet_2023mar.onnx https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx 232589

passo "Fontes livres das receitas em acervo/fontes"
mkdir -p acervo/fontes
find .claude/skills \( -name '*.ttf' -o -name '*.otf' \) -print0 | while IFS= read -r -d '' f; do
  [ -e "acervo/fontes/$(basename "$f")" ] || cp "$f" acervo/fontes/
done
mkdir -p acervo/sfx-biblioteca acervo/trilhas acervo/luts

passo "Nível vídeo pronto (o Whisper baixa o modelo de transcrição, ~3 GB, no primeiro uso)"
