#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ ${1:-} != mix ]]; then bash render.sh; fi
python3 samples.py
python3 patches.py
g++ -O3 -march=native -ffast-math master.cpp -o master
python3 join.py
./master
python3 deliver.py
python3 check.py
