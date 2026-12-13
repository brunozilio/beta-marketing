#!/bin/bash
# fila de render do VIDEO (sem áudio): render.py NN video -> proj/NN/video.mp4. UMA fila por vez (duas filas
# escrevendo os mesmos trechos corrompem o vídeo). uso: bash video_fila.sh 1 2 3 ...  (log: ../proj/video_fila.log)
cd "$(dirname "$0")"
PY="${AZUL_PY:-python3}"
LOG="../proj/video_fila.log"
for n in "$@"; do
  nn=$(printf %02d "$n")
  echo "=== #$nn video início $(date +%H:%M:%S)" >> "$LOG"
  "$PY" render.py "$n" video --workers 5 2>&1 | grep -v "^AVISO" | grep -E "Error|Traceback|video.mp4" >> "$LOG"
  d=$(ls -d ../proj/${nn}_* | head -1)
  q=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$d/video.mp4" 2>/dev/null | head -1)
  echo "#$nn VIDEO quadros=$q $(date +%H:%M:%S)" | tee -a "$LOG"
done
echo "VIDEO FIM" | tee -a "$LOG"
