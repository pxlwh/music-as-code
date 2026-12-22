#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p build release
python3 score.py
g++ -O3 -fPIC -shared strings.cpp -o build/strings.so
python3 sea.py 0 1 2 3 > build/sun.log 2>&1 &
first=$!
python3 sea.py 4 5 6 7 > build/depth.log 2>&1
wait "$first"
