#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for tool in python3 ffmpeg ffprobe g++; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
python3 -c 'import scipy.signal, numpy'
mkdir -p build release
cp assets/art.jpg build/
cp assets/HALATION-Cover.png release/
g++ -std=c++17 -O3 -march=native master.cpp -o master
if [[ ${1:-} != mix ]]; then
  echo "Rendering breaks, instruments and ambience"
  python3 beat.py & drum_pid=$!
  python3 air.py & rain_pid=$!
  python3 song.py
  wait "$drum_pid"
  wait "$rain_pid"
fi
echo "Mixing and mastering"
python3 mix.py
bash levels.sh
echo "Encoding and checking both releases"
bash export.sh
python3 check.py
