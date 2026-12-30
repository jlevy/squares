#!/bin/bash
# One run of compiled source code: empty environment, no network interface, and a limit
# of CPU-seconds. It is r1424_run_c.sh of the 1424 packet with one addition: BUDGET, if
# set, is passed to the checker as Q24_BUDGET, which the source reads from its
# environment and which can only make it refuse. ASAN, if set, is passed to a sanitizer
# build as ASAN_OPTIONS. The arguments after the binary are passed on as they are, and
# the first of them is the file whose digest is logged.
# usage: OUT=DIR LIMIT=SECONDS [BUDGET=N] [ASAN=OPTIONS] r1512_run_c.sh NAME BINARY FILE
#        [ARGUMENTS]
name=$1
bin=$2
shift 2
out=${OUT:?}/$name.log
{
  echo "# $(date -u +%FT%TZ) $(basename "$bin") $(basename "$1") ${*:2}${BUDGET:+ Q24_BUDGET=$BUDGET}${ASAN:+ ASAN_OPTIONS=$ASAN}"
  echo "# sha256 $(sha256sum <"$1" | cut -c1-64)"
  echo "# binary sha256 $(sha256sum <"$bin" | cut -c1-64), limit ${LIMIT:?} CPU-s"
} >"$out"
(
  ulimit -t "$LIMIT"
  cd / || exit 1
  TIMEFORMAT="# user %U s, sys %S s, wall %R s"
  time env -i ${BUDGET:+Q24_BUDGET=$BUDGET} ${ASAN:+ASAN_OPTIONS=$ASAN} OMP_NUM_THREADS=1 \
    /usr/bin/unshare -n "$bin" "$@"
  echo "# exit $?"
) >>"$out" 2>&1
