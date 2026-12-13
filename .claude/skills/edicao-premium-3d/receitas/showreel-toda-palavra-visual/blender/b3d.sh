#!/bin/bash
# Renderiza uma cena Blender com trava (um render Blender por vez na GPU; os agentes dividem a placa).
# uso: bash b3d.sh script.py OUT_DIR [args do script...]   (teste de 1 quadro: OUT_DIR e o número do quadro, ver cada script)
# O script pode estar em blender/ ou em blender/cenas_exemplo/ (ou caminho absoluto).
D=$(cd "$(dirname "$0")" && pwd); eval "$(python "$D/../scripts/sr.py" sh)"
L="$SHOWREEL_MEDIA/_b3d.lock"; mkdir -p "$SHOWREEL_MEDIA"
until mkdir "$L" 2>/dev/null; do sleep 2; done
trap 'rmdir "$L"' EXIT
S=$1; shift
[ -f "$S" ] || { [ -f "$D/$S" ] && S="$D/$S"; } || true
[ -f "$S" ] || { [ -f "$D/cenas_exemplo/$S" ] && S="$D/cenas_exemplo/$S"; } || true
"$BLENDER" -b --factory-startup -P "$S" -- "$@" 2>&1 | grep -E "Error|Traceback|Saved:" | tail -3
