#!/bin/bash
# One worker of the exact checks: runs r1552_check.py for each "N JOBS" line of LIST on one
# core, and stops before the next count once the file STOP exists (so a stop never cuts a
# check in hand). Usage: r1552_queue.sh PACKING CSV OUT_DIR LIST CORE STOP
set -u
cd "$1" || exit 17
while read -r n jobs; do
  [ -e "$6" ] && break
  taskset -c "$5" .venv/bin/python -I "$(dirname "$0")/r1552_check.py" "$2" "$3" "$jobs" "$n" || echo "FAILED $n" >&2
done < "$4"
