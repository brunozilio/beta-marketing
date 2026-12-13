#!/bin/bash
# fecha cada short: mix (trilha + voz + efeitos) + mux com o video.mp4 já renderizado + QA (sincronia, piscadas,
# quadros) + LUFS. uso: VER=10 bash fecha.sh 1 2 3 ...   -> proj/NN_*/NN_*_vVER.mp4  (log: ../proj/fecha.log)
cd "$(dirname "$0")"
PY="${AZUL_PY:-python3}"
LOG="../proj/fecha.log"
VER=${VER:-10}
for n in "$@"; do
  nn=$(printf %02d "$n")
  d=$(ls -d ../proj/${nn}_* | head -1); nome=$(basename "$d")
  echo "=== #$nn fecha $(date +%H:%M:%S)" >> "$LOG"
  # resumo lido da saída DESTE short (o tail do log pega o AVISO do short anterior e o 'até' em cp1252)
  mixout=$(PYTHONIOENCODING=utf-8 "$PY" -c "import sys; sys.path.insert(0, '.'); import mix; mix.mixar($n)" 2>&1 | grep -aE "mix #|AVISO TRILHA|trilha vai|Error|Traceback")
  echo "$mixout" >> "$LOG"
  out="$d/${nome}_v${VER}.mp4"
  ffmpeg -v error -y -i "$d/video.mp4" -i "$d/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$out"
  qaout=$(PYTHONIOENCODING=utf-8 "$PY" qa.py "$n" "$out" 2>&1 | grep -av "^AVISO" | tail -4)
  echo "$qaout" >> "$LOG"
  lu=$(ffmpeg -hide_banner -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | tr -s ' ')
  res=$(echo "$qaout" | grep -aoE "APROVADO|REVISAR" | tail -1)
  tri=$(echo "$mixout" | grep -aoE "AVISO TRILHA: cai antes do fim \([0-9]+s\)|trilha vai at.{1,2} o fim: ok" | tail -1)
  echo "#$nn $res $lu | $tri" | tee -a "$LOG"
done
echo "FECHA FIM" | tee -a "$LOG"
