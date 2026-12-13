#!/bin/bash
# Fila: UM render por vez (a GPU não dá conta de dois e dois do mesmo ID corrompem). uso: bash fila.sh "ID TRILHA SAIDA" "ID TRILHA SAIDA" ...
# Log por vídeo em <MEDIA>/<ID>/fazer3.log. Termina imprimindo FILA_FIM (use isso para encadear filas).
D=$(cd "$(dirname "$0")" && pwd); eval "$(python "$D/sr.py" sh)"
for job in "$@"; do set -- $job
  echo "$(date +%H:%M) inicio $1"
  bash "$D/fazer.sh" $1 $2 $3 > "$SHOWREEL_MEDIA/$1/fazer3.log" 2>&1 && echo "$(date +%H:%M) FEITO $1" || echo "$(date +%H:%M) ERRO $1"
done; echo FILA_FIM
