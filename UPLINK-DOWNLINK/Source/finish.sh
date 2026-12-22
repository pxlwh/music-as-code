#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ ${1:-} != mix ]]; then bash render.sh; fi
g++ -O3 -ffast-math -march=native master.cpp -o master
python3 join.py
./master
python3 deliver.py
python3 check.py
