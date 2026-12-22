#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build release
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ ${1:-} != mix ]]; then bash arrange.sh; fi
g++ -O3 -march=native -ffast-math master.cpp -o master
python3 splice.py
./master
python3 deliver.py
python3 check.py
