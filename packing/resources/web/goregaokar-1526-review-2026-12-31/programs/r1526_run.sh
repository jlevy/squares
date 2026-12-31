#!/bin/bash
# Run the built verifier on one witness: no network, empty environment, two threads.
# Arguments: 1 = verifier binary, 2 = witness path, 3... = extra verifier arguments.
# Prints the verifier's output, then its exit code and the wall and CPU seconds.
set -uo pipefail
bin=$1; wit=$2; shift 2
TIMEFORMAT='time: real %R user %U sys %S'
time unshare -n env -i PATH=/usr/bin:/bin "$bin" verify "$wit" --threads 2 "$@"
echo "exit: $?"
