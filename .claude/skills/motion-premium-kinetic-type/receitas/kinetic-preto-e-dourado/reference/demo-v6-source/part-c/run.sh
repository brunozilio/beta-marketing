#!/usr/bin/env bash
# Gera part.ecproj (PART_C, 1920x1080, 60 fps, 10.30 s = 618 quadros). Não renderiza o vídeo.
# ./run.sh            -> part.ecproj + gerar.log (linhas QC)
set -e
cd "$(dirname "$0")"
SF=../../styleframes
mkdir -p work
python3 prep.py > work/_prep.jsx
cat work/_prep.jsx $SF/v3/lib.jsx $SF/v3b/lib_v3b.jsx $SF/v3b/layout.jsx part_lib.jsx gerar.jsx > work/_run.jsx
motion-cli script work/_run.jsx --save-as part.ecproj > gerar.log 2>&1 || { cat gerar.log; exit 1; }
grep -E "QC|PART_C|C1|C2|Error|error" gerar.log || true
