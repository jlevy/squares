#!/bin/bash
R=/tmp/claude-0/s/612915221956/scratchpad/r1223/replay
cd $R/run
TIMEFORMAT='real %R user %U sys %S'
echo "start root_check $(date -u +%FT%TZ)" > $R/out/root_check.txt
( { time timeout 240 node $R/arc/root_check.js $R/arc/n55/stationary.json $R/arc/n71/squaremath_55_71/source/n71/system.json ; } ) >> $R/out/root_check.txt 2>&1
echo "exit root_check $? end $(date -u +%FT%TZ)" >> $R/out/root_check.txt
$R/run/arcrun.sh fast71 n71 fast71.py > $R/out/fast71.txt 2>&1
$R/run/arcrun.sh elim71 n71 elim71.py > $R/out/elim71.txt 2>&1
$R/run/arcrun.sh polynomial304 n304 polynomial304.py > $R/out/polynomial304.txt 2>&1
$R/run/arcrun.sh finite304 n304 finite304.py > $R/out/finite304.txt 2>&1
echo batchB-done
