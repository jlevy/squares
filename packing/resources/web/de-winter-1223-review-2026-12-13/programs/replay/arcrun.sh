#!/bin/bash
# usage: arcrun.sh TAG SUBDIR SCRIPT [args...]
# Runs arc/SUBDIR/SCRIPT under -I -B, started outside the archive; the program then
# changes into its own folder for relative reads, with that folder on sys.path as its
# imports expect. Hard limit 240 s.
R=/tmp/claude-0/s/612915221956/scratchpad/r1223/replay
PY=/home/user/squares/packing/.venv/bin/python3
cd $R/run
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
TIMEFORMAT='real %R user %U sys %S'
tag=$1; sub=$2; prog=$3; shift 3
echo "start $tag $(date -u +%FT%TZ)"
{ time timeout 240 $PY -I -B -c "import os, sys, runpy; d=sys.argv[1]; p=sys.argv[2]; os.chdir(d); sys.path.insert(0, d); sys.argv=[d+'/'+p]+sys.argv[3:]; runpy.run_path(d+'/'+p, run_name='__main__')" $R/arc/$sub "$prog" "$@" ; } 2>&1
echo "exit $tag $? end $(date -u +%FT%TZ)"
