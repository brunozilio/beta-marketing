#!/usr/bin/env bash
# Build one PART project: <skill>/engine/build.sh <part_dir>
# part_dir must contain spec.json, gerar.jsx (scenes + main comp) and names a palette in spec.json ("palette": "white_blue").
set -e
PY=$(command -v python3 || command -v python)
SK="$(cd "$(dirname "$0")/.." && pwd)"; cd "$1"
mkdir -p work
PAL=$("$PY" -c "import json;print(json.load(open('spec.json')).get('palette','black_gold'))")
PF="$SK/palettes/$PAL.jsx"; [ -f "$PF" ] || PF="$PAL"   # name in palettes/ or a path
"$PY" "$SK/engine/prep.py" spec.json > work/_prep.jsx
cat work/_prep.jsx "$SK/engine/lib.jsx" "$SK/engine/lib_v3b.jsx" "$SK/engine/part_lib.jsx" "$PF" gerar.jsx > work/_run.jsx
motion-cli script work/_run.jsx --save-as part.ecproj > gerar.log 2>&1 || { tail -30 gerar.log; exit 1; }
grep -E "QC|MAIN|Error|error" gerar.log || true
echo "built $(pwd)/part.ecproj"
