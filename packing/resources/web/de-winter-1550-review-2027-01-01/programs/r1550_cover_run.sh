#!/bin/bash
# Run this lane's coverage checker on one converted table: no network, empty environment, one thread.
# Arguments: 1 = checker binary, 2 = table (JSON, as r1550_convert.py writes it), 3... = extra arguments.
set -uo pipefail
bin=$1; wit=$2; shift 2
TIMEFORMAT='time: real %R user %U sys %S'
time unshare -n env -i PATH=/usr/bin:/bin "$bin" cover "$wit" "$@"
echo "exit: $?"
