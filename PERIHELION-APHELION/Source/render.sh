#!/usr/bin/env bash
# bash render.sh        everything
# bash render.sh mix    keep the chunks: join, master, export, check
# LUFS1 and LUFS2 set the loudness of each part, WORKERS the number of processes.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run() { nice "$@"; }
py=${PYTHON:-python3}
mkdir -p build
[[ ${1:-} == mix ]] || run $py stage.py all "${WORKERS:-3}" | tee build/stage.log
run g++ -O3 -march=native -ffast-math master.cpp -o build/master
run $py join.py
split=$($py -c "import timeline; print(timeline.LENGTH[0])")
run build/master build/premaster.raw build/master.raw "$split" "${LUFS1:--11}" "${LUFS2:--12.3}"
run $py deliver.py
run $py check.py
