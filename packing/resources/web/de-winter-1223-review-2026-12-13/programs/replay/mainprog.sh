#!/bin/bash
# usage: mainprog.sh PROGRAM [args...]  (runs arc/main/PROGRAM with main/ on sys.path, cwd outside)
R=/tmp/claude-0/s/612915221956/scratchpad/r1223/replay
PY=/home/user/squares/packing/.venv/bin/python3
cd $R/run
TIMEFORMAT='real %R user %U sys %S'
prog=$1; shift
echo "start $prog $(date -u +%FT%TZ)"
{ time $PY -I -B -c "import sys, runpy; m=sys.argv[1]; p=sys.argv[2]; sys.argv=[m+'/'+p]+sys.argv[3:]; sys.path.insert(0, m); runpy.run_path(m+'/'+p, run_name='__main__')" $R/arc/main "$prog" "$@" ; } 2>&1
echo "exit $prog $? end $(date -u +%FT%TZ)"
