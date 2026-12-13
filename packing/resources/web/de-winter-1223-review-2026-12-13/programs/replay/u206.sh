#!/bin/bash
R=/tmp/claude-0/s/612915221956/scratchpad/r1223/replay
PY=/home/user/squares/packing/.venv/bin/python3
cd $R/run
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
TIMEFORMAT='real %R user %U sys %S'
echo "start $(date -u +%FT%TZ)"
{ time $PY -I -B -c "import sys, runpy; sys.path.insert(0, sys.argv[1]); runpy.run_path(sys.argv[1] + '/unrestricted206.py', run_name='__main__')" $R/arc/n206 ; } 2>&1
echo "exit $? end $(date -u +%FT%TZ)"
