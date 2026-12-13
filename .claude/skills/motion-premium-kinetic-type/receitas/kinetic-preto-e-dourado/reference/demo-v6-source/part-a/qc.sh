#!/usr/bin/env bash
# Renderiza quadros de QC do PART_A (--max-side 960) e monta contact.jpg
# ./qc.sh [t1 t2 ...]   (sem argumentos: a lista padrão, poses + meio dos movimentos)
cd "$(dirname "$0")"
TIMES=${*:-0.40 1.40 2.22 2.56 2.68 2.80 3.30 3.62 4.12 4.46 4.88 5.06 5.30 6.40 7.08 7.48 7.70 7.83 8.10 8.85 9.30 9.56}
mkdir -p qc
rm -f qc/f_*.png
N=$(nproc); J=$(( N > 6 ? 6 : N ))
printf "%s\n" $TIMES | xargs -P $J -I{} sh -c 'motion-cli render-frame --project part.ecproj --comp PART_A --time {} --max-side 960 --out qc/f_{}.png > qc/log_{}.txt 2>&1 || echo "falhou {}"'
python3 contact.py qc contact.jpg $TIMES
