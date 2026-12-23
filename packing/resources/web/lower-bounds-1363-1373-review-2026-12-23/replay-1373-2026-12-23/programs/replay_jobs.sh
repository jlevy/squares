#!/bin/bash
# The commands of replay lane lane-p1373 (bead think-t99g), 23 December 2026.
#
# The lane ran exactly these commands from scripts that held its scratch paths; here the
# paths are variables. Nothing is written inside the source tree.
#
#   KIM     a fresh checkout of ybkim95/squares-lower-bounds at 229359883bbc (read only)
#   PACKET  packing/resources/web/lower-bounds-1363-1373-review-2026-12-23 of this repository
#   HERE    this directory's programs/
#   W       an empty work directory
#   PY      a CPython 3.14 interpreter
#
#   replay_jobs.sh build     build both engines and regenerate the three mark sets
#   replay_jobs.sh queue     print the job list; pipe it to `xargs -P3 -L1 replay_jobs.sh`
#   replay_jobs.sh author N SIDE STRIDE OFFSET NODES    one chunk of the source's engine
#   replay_jobs.sh own N U STRIDE OFFSET                one chunk of the clean-room engine
#   replay_jobs.sh srcorder N SIDE STRIDE OFFSET NODES  one chunk of the comparison run
#   replay_jobs.sh continue  the 194 classes of the n = 42 sample the review did not reach
#   replay_jobs.sh collect   summary.json and the three ledgers
set -eu
E="env -i PATH=/usr/bin:/bin HOME=$W/home"
kind=$1
case $kind in
build)
  mkdir -p "$W/bin" "$W/home" "$W/marks" "$W/rec" "$W/rec2" "$W/tmp" "$W/out"
  # The source's build command (verify_all.py, step 2), with the output outside its tree.
  $E g++ -O3 -std=c++20 -pthread "$KIM/mark_prover.cpp" -o "$W/bin/mark_prover"
  # The packet's build command for its own engine.
  $E g++ -std=c++17 -O2 -Wall -Wextra "$PACKET/programs/rlb_exclude.cpp" -o "$W/bin/rlb_exclude"
  for c in 29:5890200 41:6850200 42:6900200; do
    $E "$PY" -I "$PACKET/programs/rlb_marks.py" kim "$KIM/cert_n${c%%:*}_L${c##*:}.json" "$W/marks/marks-B${c%%:*}.json"
  done
  ;;
queue)
  for o in $(seq 0 18); do echo "author 42 6900200 19 $o 5000"; done
  for o in $(seq 0 37); do echo "author 41 6850200 38 $o 2500"; done
  for o in $(seq 0 20); do echo "author 29 5890200 21 $o 2500"; done
  for o in $(seq 0 23); do echo "own 29 4 24 $o"; done
  # then `continue`, and after it:
  for o in $(seq 0 20); do echo "srcorder 29 5890200 21 $o 2500"; done
  for o in 6 18 30 42; do echo "own 42 3 48 $o"; done
  echo "author 29 5890200 64 11 2500"
  echo "author 41 6850200 128 70 2500"
  echo "author 42 6900200 12 5 5000"
  ;;
author)
  $E "$PY" -I "$HERE/replay_chunk.py" "$PACKET/programs" "$W/marks/marks-B$2.json" "$KIM/cert_n$2_L$3.json" \
    "$W/bin/mark_prover" "$4" "$5" "$6" "$W/rec/author-B$2-s$4-o$5.json"
  ;;
own)
  $E "$PY" -I "$PACKET/programs/rlb_run.py" --out "$W/rec/own-B$2-s$4-o$5.json" exclude \
    --engine "$W/bin/rlb_exclude" --nodes 2000 --class-seconds 100000 --work "$W/tmp/own-B$2-s$4-o$5" \
    --u "$3" --stride "$4" --offset "$5" --jobs 1 --wall-seconds 3600 "$W/marks/marks-B$2.json" >/dev/null
  ;;
srcorder)
  $E "$PY" -I "$HERE/replay_source_order.py" "$PACKET/programs" "$W/marks/marks-B$2.json" "$KIM/cert_n$2_L$3.json" \
    "$W/bin/mark_prover" "$4" "$5" "$6" "$W/rec2/srcorder-B$2-s$4-o$5.json"
  ;;
continue)
  $E "$PY" -I "$PACKET/programs/rlb_continue.py" "$W/marks/marks-B42.json" \
    "$PACKET/out/exclude-B42-sample-continued.json" "$W/bin/rlb_exclude" "$W/tmp/own-B42-cont" \
    "$W/rec/own-B42-sample-continued-2.json" 3 3600
  ;;
collect)
  "$PY" -I "$HERE/replay_collect.py" "$PACKET" "$W/marks" "$W/rec" "$W/out" "$HERE/replay-plan.json" "$W/rec2"
  ;;
esac
