#!/bin/bash
# Lane r1224: stages A, B, C and K3 in sequence, after the replays.
cd /tmp/claude-0/s/612915221956/scratchpad/r1224/checks
bash ./run-a.sh > run-a.log 2>&1
bash ./run-b.sh > run-b.log 2>&1
bash ./run-k3.sh > run-k3.log 2>&1
bash ./run-c.sh > run-c.log 2>&1
echo ALLDONE-ABC
