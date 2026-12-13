#!/bin/bash
R=/tmp/claude-0/s/612915221956/scratchpad/r1223/replay
PY=/home/user/squares/packing/.venv/bin/python3
cd $R/run
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
TIMEFORMAT='real %R user %U sys %S'
for n in "$@"; do
echo "start $n $(date -u +%FT%TZ)"
{ time $PY -I -B $R/arc/main/freecheck.py $R/arc/main/algebraic/n$n.json ; } 2>&1
echo "exit $n $? end $(date -u +%FT%TZ)"
done
