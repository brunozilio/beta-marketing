#!/usr/bin/env bash
# Renderiza quadros de QC do PART_B (--max-side 960) e monta contact.jpg
# ./qc.sh [t1 t2 ...]   (sem argumentos: a lista padrão, poses + meio dos movimentos)
cd "$(dirname "$0")"
TIMES=${*:-0.10 0.30 0.50 0.62 1.20 2.10 2.30 2.70 2.98 3.10 3.40 4.10 4.70 5.08 5.25 5.66 5.80 6.00 6.10 6.55 6.80 7.30 7.90 8.25 8.42 8.56}
mkdir -p qc
rm -f qc/f_*.png
N=$(nproc); J=$(( N > 6 ? 6 : N ))
printf "%s\n" $TIMES | xargs -P $J -I{} sh -c 'motion-cli render-frame --project part.ecproj --comp PART_B --time {} --max-side 960 --out qc/f_{}.png > qc/log_{}.txt 2>&1 || echo "falhou {}"'
python3 contact.py qc contact.jpg $TIMES
