#!/bin/bash
S=/tmp/claude-0/s/612915221956/scratchpad/r1223; R=$S/replay
PY=/home/user/squares/packing/.venv/bin/python3
cd $R/run
TIMEFORMAT='real %R user %U sys %S'
echo "start $(date -u +%FT%TZ)"
{ time $PY -I -B $R/arc/verify.py "$@" ; } 2>&1
echo "exit $? end $(date -u +%FT%TZ)"
