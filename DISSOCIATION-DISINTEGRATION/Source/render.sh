#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build release
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -O3 -ffast-math -march=native master.cpp -o master
if [[ ${1:-} != mix ]]; then
  PIANO_PRECISION=double python3 printmix.py $(seq 0 13) &
  first=$!
  PIANO_PRECISION=single python3 printmix.py $(seq 14 30)
  wait "$first"
fi
python3 splice.py
./master
python3 deliver.py
