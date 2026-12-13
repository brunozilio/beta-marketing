#!/usr/bin/env bash
# filme-de-lancamento: renderiza o edit.py em N pedaços paralelos e junta em render/video_full.mp4.
# Uso (na pasta do projeto):  render_all.sh edit.py [N=4] [F0 F1]
#   F0 F1 opcionais: re-renderiza só esse trecho de quadros (ex.: depois de um ajuste) e recompõe o filme
#   reaproveitando os pedaços que não mudaram NÃO é automático: com F0/F1 ele gera render/patch.mp4 só.
# ~100 quadros a cada 45 s por processo em 1080x1080 (1360 quadros, 4 processos: ~2,5 min).
set -euo pipefail
AQUI=$(cd "$(dirname "$0")" && pwd)
VENV_PY="$AQUI/../../../../../../.venv/bin/python"   # .venv na raiz do projeto (pasta que contém .claude)
[ -x "$VENV_PY" ] || VENV_PY=python3
PY=${PY:-$VENV_PY}
EDIT=${1:?edit.py}; N=${2:-4}
mkdir -p render
if [ $# -ge 4 ]; then
  "$PY" "$EDIT" video "$3" "$4" render/patch.mp4; echo "render/patch.mp4 ($3..$4)"; exit 0
fi
NF=$("$PY" "$EDIT" nf)
STEP=$(( (NF + N - 1) / N ))
pids=()
for ((k=0; k<N; k++)); do
  a=$((k*STEP)); b=$(((k+1)*STEP)); [ $b -gt $NF ] && b=$NF
  "$PY" "$EDIT" video $a $b render/part$k.mp4 > render/log$k.txt 2>&1 &
  pids+=($!)
done
fail=0; for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ $fail -eq 0 ] || { echo "falhou um pedaço: veja render/log*.txt"; tail -n 5 render/log*.txt; exit 1; }
: > render/list.txt; for ((k=0; k<N; k++)); do echo "file 'part$k.mp4'" >> render/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i render/list.txt -c copy render/video_full.mp4
GOT=$(ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 render/video_full.mp4)
echo "render/video_full.mp4: $GOT de $NF quadros"
[ "$GOT" -eq "$NF" ] || { echo "ERRO: faltam quadros"; exit 1; }
