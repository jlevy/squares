#!/bin/bash
cd /tmp/claude-0/s/612915221956/scratchpad/r1224/checks
bash ./run-c2.sh > run-c2.log 2>&1
bash ./run-d.sh > run-d.log 2>&1
echo ALLDONE-C2D
