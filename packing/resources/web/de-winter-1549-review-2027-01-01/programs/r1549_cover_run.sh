#!/bin/bash
# Run r1549_cover with no network interface and an empty environment.
# Arguments: 1 = the binary, 2 = the runstat binary, then the arguments of "r1549_cover cover".
set -uo pipefail
bin=$1; runstat=$2; shift 2
"$runstat" unshare -n env -i PATH=/usr/bin:/bin "$bin" cover "$@" 2>&1
echo "exit: $?"
