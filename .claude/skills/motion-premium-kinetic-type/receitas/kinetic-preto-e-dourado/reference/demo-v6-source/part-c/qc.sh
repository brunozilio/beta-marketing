#!/usr/bin/env bash
# Renderiza quadros de QC do PART_C (--max-side 960) e monta contact.jpg
# ./qc.sh [t1 t2 ...]   (sem argumentos: a lista padrão, poses + meio dos movimentos)
cd "$(dirname "$0")"
TIMES=${*:-0.08 0.45 0.80 1.30 1.70 2.02 2.10 2.30 2.70 3.40 4.10 4.36 4.56 5.40 6.30 6.62 6.98 7.40 7.70 8.40 9.60 10.10}
mkdir -p qc
rm -f qc/f_*.png
N=$(nproc); J=$(( N > 6 ? 6 : N ))
printf "%s\n" $TIMES | xargs -P $J -I{} sh -c 'motion-cli render-frame --project part.ecproj --comp PART_C --time {} --max-side 960 --out qc/f_{}.png > qc/log_{}.txt 2>&1 || echo "falhou {}"'
python3 contact.py qc contact.jpg $TIMES
