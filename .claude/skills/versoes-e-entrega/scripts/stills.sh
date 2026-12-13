#!/bin/bash
# stills.sh NN SAIDA t1 t2 ...  -> folha com os quadros dos tempos dados (4 por linha)
NN=$1; OUT=$2; shift 2
AQUI=$(cd "$(dirname "$0")" && pwd); SKILLS=$(cd "$AQUI/../.." && pwd)
cd "${EDITS:-$HOME/Edits}/ar_$NN" || { echo "projeto ar_$NN não achado em ${EDITS:-$HOME/Edits} (defina EDITS)"; exit 1; }
export EDIT_SKILL="${EDIT_SKILL:-$SKILLS/edit-falando/receitas/do-bruto-ao-mp4/receitas/edit-falando}" EDIT_GRADE=0 PYTHONIOENCODING=utf-8
P=${PY:-$SKILLS/../../.venv/bin/python}; [ -x "$P" ] || P=python3
rm -f teste/q_*.jpg
$P $EDIT_SKILL/motor/render.py quadros "$@" > /dev/null 2>teste/stills_err.txt || tail -5 teste/stills_err.txt
$P - "$OUT" <<'PY'
import cv2, glob, sys, numpy as np
fs = sorted(glob.glob('teste/q_*.jpg')); ims = []
for f in fs:
    im = cv2.resize(cv2.imread(f), (360, 640)); cv2.putText(im, f[-11:-4], (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2); ims.append(im)
while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
PY
