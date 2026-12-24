#!/bin/bash
# One run of the source's checker: empty environment, no network interface, at most
# 20 CPU-minutes. The receipts under out/c/ were written by this script; only the
# directory of the output, which was this lane's scratch directory, is a parameter here.
# usage: OUT=DIR r1405_run_c.sh NAME BINARY CERT [FIRST_COLUMN LAST_COLUMN]
name=$1
bin=$2
shift 2
out=${OUT:?}/$name.log
{
  echo "# $(date -u +%FT%TZ) $(basename "$bin") $(basename "$1") ${*:2}"
  echo "# sha256 $(sha256sum <"$1" | cut -c1-64)"
} >"$out"
(
  ulimit -t 1200
  cd / || exit 1
  TIMEFORMAT="# user %U s, sys %S s, wall %R s"
  time env -i /usr/bin/unshare -n "$bin" "$@"
  echo "# exit $?"
) >>"$out" 2>&1
