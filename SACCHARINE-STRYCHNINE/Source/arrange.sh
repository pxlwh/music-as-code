#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 engine.py 0 1 2 3 4 5 6 7 8 > a.log 2>&1 &
pid1=$!
python3 engine.py 9 10 11 12 13 > b.log 2>&1 &
pid2=$!
python3 engine.py 14 15 16 17 18 > c.log 2>&1
wait "$pid1"
wait "$pid2"
