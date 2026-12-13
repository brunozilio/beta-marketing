#!/bin/bash
# Monta a ÁREA DE TRABALHO do showreel a partir da skill (uma vez por máquina) e instala o motor.
# uso: bash instalar.sh <pasta_de_trabalho>        ex.: bash instalar.sh ~/Edits/showreel
# Depois: edite <pasta_de_trabalho>/local.json (caminhos das ferramentas) e rode  python <pasta_de_trabalho>/scripts/sr.py  para conferir.
set -e
SK=$(cd "$(dirname "$0")/.." && pwd); W=${1:?informe a pasta de trabalho}
mkdir -p "$W/projects"
for d in motor scripts blender assets projetos_exemplo; do mkdir -p "$W/$d"; cp -r "$SK/$d/." "$W/$d/"; done
[ -f "$W/local.json" ] || cp "$SK/local.json.exemplo" "$W/local.json"
cd "$W/motor" && npm install --no-audit --no-fund && npx playwright install chromium
echo "pronto: $W  — edite $W/local.json e rode: python $W/scripts/sr.py"
