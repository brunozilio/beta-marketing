#!/bin/bash
# fila de render final: para cada short -> render.py NN final 1 + qa.py (sincronia/piscadas) + loudness
# uso: bash fila.sh 3 4 5 ...   (log em ../proj/fila.log)
cd "$(dirname "$0")"
PY="${AZUL_PY:-python3}"
LOG="../proj/fila.log"
for n in "$@"; do
  nn=$(printf %02d "$n")
  echo "=== #$nn início $(date +%H:%M:%S)" >> "$LOG"
  "$PY" render.py "$n" final 1 --workers 5 2>&1 | grep -v "^AVISO" | grep -E "Error|Traceback|_v1.mp4" >> "$LOG"
  mp4=$(ls ../proj/${nn}_*/${nn}_*_v1.mp4 2>/dev/null | head -1)
  if [ -z "$mp4" ]; then echo "#$nn SEM ARQUIVO" >> "$LOG"; echo "#$nn FALHOU"; continue; fi
  "$PY" qa.py "$n" "$mp4" 2>&1 | grep -v "^AVISO" | tail -4 >> "$LOG"
  ffmpeg -hide_banner -i "$mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2 | tr -s ' ' >> "$LOG"
  res=$(tail -6 "$LOG" | grep -oE "APROVADO|REVISAR" | tail -1)
  lu=$(tail -2 "$LOG" | grep -oE "I: -?[0-9.]+ LUFS")
  echo "#$nn $res $lu $(date +%H:%M:%S)"
done
echo "FILA FIM"
