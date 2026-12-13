#!/bin/bash
# folha.sh NN [n_quadros]: QA de texto + folha de stills espalhados (teste/folha_auto.jpg)
NN=$1; N=${2:-32}
AQUI=$(cd "$(dirname "$0")" && pwd); SKILLS=$(cd "$AQUI/../.." && pwd)
cd "${EDITS:-$HOME/Edits}/ar_$NN" || { echo "projeto ar_$NN não achado em ${EDITS:-$HOME/Edits} (defina EDITS)"; exit 1; }
export EDIT_SKILL="${EDIT_SKILL:-$SKILLS/edit-falando/receitas/do-bruto-ao-mp4/receitas/edit-falando}"; export EDIT_GRADE=0; export PYTHONIOENCODING=utf-8
PY=${PY:-$SKILLS/../../.venv/bin/python}; [ -x "$PY" ] || PY=python3
$PY "$AQUI/qa_texto.py" 2>&1 | grep -v "safe zone" | tail -25
rm -f teste/q_*.jpg
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 src/bruto.mp4)
TS=$($PY -c "import numpy as np; print(' '.join(f'{t:.2f}' for t in np.linspace(0.8, $D-0.5, $N)))")
$PY $EDIT_SKILL/motor/render.py quadros $TS > /dev/null 2>&1
$PY - <<'PYEOF'
import cv2, glob, numpy as np
fs = sorted(glob.glob('teste/q_*.jpg')); ims = []
for f in fs:
    im = cv2.resize(cv2.imread(f), (270, 480)); cv2.putText(im, f[-11:-4], (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 2); ims.append(im)
while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
cv2.imwrite('teste/folha_auto.jpg', np.vstack([np.hstack(ims[i:i+8]) for i in range(0, len(ims), 8)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print('folha', len(fs))
PYEOF
