#!/bin/bash
# The two builds of r1549_cover on the same root boxes of every range of slope; their output must be
# equal. r1549_samecounts.py reads two receipts of this kind.
# Arguments: 1 = the directory of the two binaries, 2 = the table.
set -uo pipefail
bin=$1; table=$2
for k in 0 1 2 3 4 5 6 7; do
  if [ "$k" -ge 5 ]; then r="118 121"; else r="20000 20060"; fi
  for b in r1549_cover r1549_cover_o3; do
    echo "== slab $k roots $r build $b"
    # shellcheck disable=SC2086
    "$bin/$b" cover "$table" --slab "$k" --roots $r | grep -v "seconds\|CPU" | sed 's/ | [0-9.]* s$//'
  done
done
