#!/usr/bin/env bash
# Diagnóstico do computador para o time de agentes. Só lê, não instala nada.
# Uso: bash .claude/skills/configurar-time/scripts/verificar.sh   (rodar na raiz do projeto)
# Saída: uma linha por item ("OK", "FALTA" ou "AVISO") e o resumo por nível no fim.

cd "$(dirname "$0")/../../../.." || exit 1
RAIZ="$(pwd)"
falta_design=0; falta_video=0

ok()    { printf "OK     %s\n" "$1"; }
falta() { printf "FALTA  %s\n" "$1"; }
aviso() { printf "AVISO  %s\n" "$1"; }
tem()   { command -v "$1" >/dev/null 2>&1; }

echo "== Computador"
SO="$(uname -s)"; ARQ="$(uname -m)"
if [ "$SO" = "Darwin" ]; then
  ok "macOS $(sw_vers -productVersion) ($ARQ)"
  [ "$ARQ" = "arm64" ] || aviso "Mac com Intel: o vídeo roda, mas sem a aceleração do chip Apple (bem mais lento)"
else
  aviso "Sistema $SO: o instalador só cobre macOS. Conteúdo funciona; design e vídeo precisam de instalação manual"
fi
LIVRE_GB=$(df -g "$RAIZ" 2>/dev/null | awk 'NR==2{print $4}')
[ -n "$LIVRE_GB" ] && { [ "$LIVRE_GB" -ge 15 ] && ok "Disco livre: ${LIVRE_GB} GB" || aviso "Disco livre: ${LIVRE_GB} GB (o nível vídeo pede uns 15 GB)"; }

echo "== Base"
tem claude && ok "Claude Code $(claude --version 2>/dev/null | head -1)" || aviso "comando claude não está no terminal (normal se usa só o app desktop)"
tem brew && ok "Homebrew" || { falta "Homebrew (instalador de programas do Mac)"; falta_design=1; falta_video=1; }
tem git && ok "git" || aviso "git (só para baixar atualizações do repositório)"

echo "== Nível design"
if tem node; then ok "Node $(node --version)"; else falta "Node"; falta_design=1; fi
if [ -d "$RAIZ/node_modules/playwright" ]; then ok "Playwright"; else falta "Playwright (npm install)"; falta_design=1; fi
if ls "$HOME/Library/Caches/ms-playwright" 2>/dev/null | grep -q chromium; then ok "Chromium do Playwright"; else falta "Chromium do Playwright"; falta_design=1; fi

echo "== Nível vídeo"
tem uv && ok "uv (gerenciador do Python)" || { falta "uv"; falta_video=1; }
if tem ffmpeg; then
  FILTROS="$(ffmpeg -hide_banner -filters 2>/dev/null)"
  sem=""; for f in drawtext subtitles zscale; do echo "$FILTROS" | grep -q " $f " || sem="$sem $f"; done
  [ -z "$sem" ] && ok "ffmpeg completo (drawtext, legendas, zscale)" || { falta "ffmpeg completo (faltam:$sem). Precisa do ffmpeg-full"; falta_video=1; }
else falta "ffmpeg"; falta_video=1; fi
if tem blender || [ -d /Applications/Blender.app ]; then ok "Blender"; else falta "Blender"; falta_video=1; fi
PY="$RAIZ/.venv/bin/python"
if [ -x "$PY" ]; then
  ok "Ambiente Python (.venv, $("$PY" --version 2>&1))"
  for m in numpy scipy cv2 PIL torch sam2 faster_whisper mediapipe onnxruntime librosa soundfile; do
    "$PY" -c "import $m" >/dev/null 2>&1 && ok "  python: $m" || { falta "  python: $m"; falta_video=1; }
  done
  "$PY" -c "import cv2; cv2.ximgproc" >/dev/null 2>&1 && ok "  python: OpenCV com módulos extras" || { falta "  python: OpenCV com módulos extras (opencv-contrib)"; falta_video=1; }
  if [ "$SO" = "Darwin" ] && [ "$ARQ" = "arm64" ]; then
    "$PY" -c "import torch,sys; sys.exit(0 if torch.backends.mps.is_available() else 1)" >/dev/null 2>&1 && ok "  aceleração do chip Apple (MPS)" || aviso "  torch sem MPS: vai rodar na CPU"
  fi
else falta "Ambiente Python (.venv)"; falta_video=1; fi
for par in "sam2.1_hiera_large.pt:898083611" "sam2.1_hiera_base_plus.pt:323606802" "rvm_resnet50_fp32.onnx:107479165" "face_detection_yunet_2023mar.onnx:232589"; do
  arq="${par%%:*}"; tam="${par##*:}"; f="$RAIZ/acervo/modelos/$arq"
  if [ -f "$f" ] && [ "$(stat -f%z "$f" 2>/dev/null || stat -c%s "$f")" = "$tam" ]; then ok "modelo $arq"; else falta "modelo $arq"; falta_video=1; fi
done

echo "== Ativos (acervo/)"
[ -d "$RAIZ/acervo/fontes" ] && ok "acervo/fontes ($(ls "$RAIZ/acervo/fontes" | wc -l | tr -d ' ') arquivos)" || aviso "acervo/fontes não existe"
ls "$RAIZ"/acervo/fontes/Satoshi-* >/dev/null 2>&1 && ok "fonte Satoshi" || aviso "fonte Satoshi (só para filme-de-lancamento/promo-clean-cinema; baixar em fontshare.com)"
for d in sfx-biblioteca trilhas luts; do [ -d "$RAIZ/acervo/$d" ] && ok "acervo/$d" || aviso "acervo/$d (sons, trilhas e LUTs são da pessoa, com licença; as skills perguntam quando faltar)"; done

echo "== Resumo"
echo "NIVEL conteudo: pronto"
[ $falta_design = 0 ] && echo "NIVEL design: pronto" || echo "NIVEL design: falta instalar"
[ $falta_video = 0 ] && echo "NIVEL video: pronto" || echo "NIVEL video: falta instalar"
