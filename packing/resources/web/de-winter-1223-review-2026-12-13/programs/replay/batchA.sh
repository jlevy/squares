#!/bin/bash
R=/tmp/claude-0/s/612915221956/scratchpad/r1223/replay
$R/run/arcrun.sh minimal175-262 n175-262 minimal.py > $R/out/minimal175-262.txt 2>&1
$R/run/arcrun.sh verify199 n199-206 verify199.py $R/arc/main > $R/out/verify199.txt 2>&1
$R/run/arcrun.sh verify206 n199-206 verify206.py $R/arc/main > $R/out/verify206.txt 2>&1
$R/run/arcrun.sh side267 n267 side267.py > $R/out/side267.txt 2>&1
$R/run/arcrun.sh proof55 n55 proof.py > $R/out/proof55.txt 2>&1
echo batchA-done
