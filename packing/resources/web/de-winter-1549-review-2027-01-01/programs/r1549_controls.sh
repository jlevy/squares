#!/bin/bash
# Run both checkers on the altered tables of r1549_mutate.py, one process at a time.
#   The source's verify.cpp, unmodified, with the source's list of boxes (tree188.bin), one thread. It has no
#   early exit, and a box that fails is halved up to 12 times, so a table that damages coverage costs more
#   than a complete run of the original: from 11 CPU-minutes to several times that.
#   This lane's r1549_cover on the tables that fail when read or at the mass check (it stops there). The
#   tables that damage coverage go through r1549_attile.py instead.
# Arguments: 1 = verify binary ("-" to leave it out), 2 = r1549_cover binary ("-" to leave it out),
# 3 = directory of the altered tables, 4 = the source's list of boxes, 5 = directory for the logs,
# 6 = runstat binary. Further arguments name the tables to run; without them, every table that fails when
# read or at the mass check, and then the tables "slow" below. The other tables that damage coverage were
# not put to the source's checker in the review; name them to run them.
# The summaries are written again from all the logs in the directory at the end of every call.
set -uo pipefail
ver=$1; cov=$2; dir=$3; tree=$4; out=$5; runstat=$6
mkdir -p "$out"
quick="malformed-negative-weight malformed-zero-weight malformed-piece-index malformed-shift-large malformed-zero-denominator malformed-side-13 malformed-side-15 malformed-truncated malformed-fraction malformed-heights-unordered malformed-row-count malformed-odd-unit mass-above threshold-equal n-187 threshold-lowered mass-row-added mass-weights-raised"
slow="weight-lowered-sharp row-removed chirality"
order="$quick $slow"
if [ $# -gt 6 ]; then shift 6; order="$*"; fi
for name in $order; do
  [ -f "$dir/$name.txt" ] || continue
  if [ "$ver" != "-" ]; then
    "$runstat" unshare -n env -i PATH=/usr/bin:/bin "$ver" "$dir/$name.txt" "$tree" 1 > "$out/$name.verify.log" 2>&1
  fi
  if [ "$cov" != "-" ] && echo " $quick " | grep -q " $name "; then
    "$runstat" unshare -n env -i PATH=/usr/bin:/bin "$cov" cover "$dir/$name.txt" --first --max-fail 1 > "$out/$name.cover.log" 2>&1
  fi
done
: > "$out/summary-verify.txt"; : > "$out/summary-cover.txt"
for log in "$out"/*.verify.log; do
  [ -f "$log" ] || continue
  name=$(basename "$log" .verify.log)
  code=$(grep -a '^runstat:' "$log" | tail -1 | sed 's/^runstat: exit \([0-9]*\),.*/\1/')
  verdict=$(grep -a -m1 -E '^PROVED|^NOT PROVED|cannot be read|NOT below|cannot be made|tree' "$log" | cut -c1-120)
  counts=$(grep -a -m1 'boxes tested' "$log")
  echo "$name | exit $code | $verdict | $counts | $(grep -a '^runstat:' "$log" | tail -1)" >> "$out/summary-verify.txt"
done
for log in "$out"/*.cover.log; do
  [ -f "$log" ] || continue
  name=$(basename "$log" .cover.log)
  code=$(grep -a '^runstat:' "$log" | tail -1 | sed 's/^runstat: exit \([0-9]*\),.*/\1/')
  echo "$name | exit $code | $(grep -a -m1 -E '^VERDICT|^REFUSED' "$log" | cut -c1-140)" >> "$out/summary-cover.txt"
done
