#!/usr/bin/env bash
# Style frames / keyframe sheet (show to BEFORE rendering video):
# <skill>/engine/frames.sh <part_dir> <COMP> <out.jpg> t1 t2 ...   (times local to the comp; include mid-move times)
SK="$(cd "$(dirname "$0")/.." && pwd)"; cd "$1"; COMP=$2; OUT=$3; shift 3
PY=$(command -v python3 || command -v python)
mkdir -p qc; rm -f qc/f_*.png
printf "%s\n" "$@" | xargs -P 4 -I{} sh -c "motion-cli render-frame --project part.ecproj --comp $COMP --time {} --max-side 960 --out qc/f_{}.png > qc/log_{}.txt 2>&1 || echo 'failed {}'"
"$PY" "$SK/templates/contact.py" qc "$OUT" "$@"
