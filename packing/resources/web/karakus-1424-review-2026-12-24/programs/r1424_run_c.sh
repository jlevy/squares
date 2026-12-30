#!/bin/bash
# One run of compiled source code: empty environment, no network interface, and a limit
# of CPU-seconds. It is r1416_run_c.sh of the 1416 lane; the arguments after the binary
# are passed on as they are, and the first of them is the file whose digest is logged.
# usage: OUT=DIR LIMIT=SECONDS r1424_run_c.sh NAME BINARY FILE [ARGUMENTS]
name=$1
bin=$2
shift 2
out=${OUT:?}/$name.log
{
  echo "# $(date -u +%FT%TZ) $(basename "$bin") $(basename "$1") ${*:2}"
  echo "# sha256 $(sha256sum <"$1" | cut -c1-64)"
  echo "# binary sha256 $(sha256sum <"$bin" | cut -c1-64), limit ${LIMIT:?} CPU-s"
} >"$out"
(
  ulimit -t "$LIMIT"
  cd / || exit 1
  TIMEFORMAT="# user %U s, sys %S s, wall %R s"
  time env -i /usr/bin/unshare -n "$bin" "$@"
  echo "# exit $?"
) >>"$out" 2>&1
