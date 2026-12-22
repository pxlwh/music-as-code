#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p build release
python3 score.py
python3 play.py 0 1 2 3 >build/uplink.log 2>&1 &
one=$!
python3 play.py 4 5 6 7 >build/downlink.log 2>&1
wait "$one"
