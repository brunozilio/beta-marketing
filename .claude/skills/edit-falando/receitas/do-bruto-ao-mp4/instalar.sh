#!/bin/bash
# Instala a edit-falando no Mac (chip Apple, 16 GB ou mais): ambiente proprio em ~/.edit-falando, modo completo
# (GPU do Mac, SAM 2.1, Whisper large-v3), Whisper MLX para podcast longo e a skill em ~/.claude/skills/edit-falando
#
#   bash instalar.sh
#
# Rodar de novo e seguro: so baixa o que falta. Nao mexe em outras pastas fora de $ZIMKIT_HOME e da skill.
# Na primeira vez baixa uns 8 GB (Python, PyTorch, modelos) e leva de 15 a 30 min.
if [ -z "${BASH_VERSION:-}" ]; then exec /bin/bash "$0" "$@"; fi
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
export ZIMKIT_HOME="${ZIMKIT_HOME:-$HOME/.edit-falando}"
export ZIMKIT_SEM_ATALHO=1
KIT="$ZIMKIT_HOME"
SKILLS="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"

echo "== 1/4 Ambiente (Python, ffmpeg, Node, Chromium, PyTorch, SAM 2.1, Whisper) em $KIT"
if [ ! -f "$AQUI/comum/instalar.sh" ]; then
  echo "FALTA ALGO: nao achei $AQUI/comum/instalar.sh. A pasta comum/ (instalador do ambiente) nao esta nesta copia do kit."
  echo "Coloque a pasta comum/ do kit completo ao lado deste instalar.sh (em $AQUI/comum) e rode de novo."
  exit 1
fi
bash "$AQUI/comum/instalar.sh" --completo --sem-skills --sem-atalho --pasta-projetos "$HOME/edit-falando-projetos" || {
  echo "FALTA ALGO: o instalador do ambiente parou. Leia a linha FALTA ALGO acima."; exit 1; }

echo ""
echo "== 2/4 Whisper MLX (transcricao rapida na placa do Mac, para podcast longo)"
"$KIT/bin/uv" pip install --python "$KIT/venv/bin/python" "mlx-whisper==0.4.3" -q || \
  echo "AVISO: nao instalei o mlx-whisper; a transcricao de podcast vai rodar na CPU (mais lenta)."
MLX="$KIT/modelos/mlx-whisper-large-v3-turbo"
if [ ! -f "$MLX/weights.safetensors" ]; then
  "$KIT/kit" py -c "
from huggingface_hub import snapshot_download
snapshot_download('mlx-community/whisper-large-v3-turbo', local_dir='$MLX', allow_patterns=['config.json', 'weights.safetensors'])
print('modelo MLX baixado')" || echo "AVISO: nao baixei o modelo MLX; a transcricao vai rodar na CPU."
else
  echo "modelo MLX ja estava la"
fi

echo ""
echo "== 3/4 Skill em $SKILLS/edit-falando"
mkdir -p "$SKILLS"
if [ "$AQUI" != "$SKILLS/edit-falando" ]; then
  if [ -d "$SKILLS/edit-falando" ]; then
    mkdir -p "$KIT/backup-skills"
    mv "$SKILLS/edit-falando" "$KIT/backup-skills/edit-falando-$(date +%Y%m%d-%H%M%S)"
  fi
  rsync -a --exclude __pycache__ --exclude '*.pyc' --exclude .DS_Store "$AQUI/" "$SKILLS/edit-falando/"
  echo "copiada (a versao anterior, se havia, foi para $KIT/backup-skills)"
else
  echo "ja esta rodando de la"
fi
chmod +x "$SKILLS/edit-falando/receitas/tela-dividida/td" 2>/dev/null

echo ""
echo "== 4/4 Verificacao"
"$KIT/kit" verificar --rapido
