#!/bin/sh
# C1 of the review plan for issue 1115: the search and its controls, one process at a time.
# Usage: r1115_run_search.sh PYTHON REPO_ROOT OUT_DIR
# PYTHON is the project interpreter; REPO_ROOT the repository; OUT_DIR receives the receipts.
set -eu
PY="$1"; ROOT="$2"; OUT="$3"
HERE="$(cd "$(dirname "$0")" && pwd)"
S="$HERE/r1115_search.py"
REC="$ROOT/packing/witnesses/known-best/n-018.yaml"
MIRA="$ROOT/packing/resources/web/mira-cult-n18-construction-2026-11-20/source/notes/geometry/unit-square-packing-18/replay/six-tilt18.json"
mkdir -p "$OUT"
cd "$OUT"
# K1: 4 parallel + 1 tilted in [36, 54] must reach s(5) = 2 + 1/sqrt 2.
"$PY" -I "$S" family --parallel 4 --tilted 1 --seconds 60 --random-starts 60 --hops 200 \
  --out k1-five.jsonl > k1-five.summary.json
# K4, narrow to wide, each handed the narrower family's best; the family itself is 36.
"$PY" -I "$S" family --lo 45 --hi 45.0000001 --seconds 420 --record "$REC" --mira "$MIRA" \
  --derived-reps 0 --lattice-reps 0 --gap-reps 4 --motif-reps 2 --random-starts 20 \
  --out k4-45.jsonl > k4-45.summary.json
"$PY" -I "$S" family --lo 40 --hi 50 --seconds 420 --record "$REC" --mira "$MIRA" \
  --derived-reps 0 --lattice-reps 0 --gap-reps 4 --motif-reps 2 --random-starts 20 \
  --pool-from k4-45.jsonl --out k4-40.jsonl > k4-40.summary.json
"$PY" -I "$S" family --lo 36 --hi 54 --seconds 2700 --record "$REC" --mira "$MIRA" \
  --derived-reps 2 --lattice-reps 1 --gap-reps 10 --motif-reps 3 --random-starts 200 \
  --pool-from k4-40.jsonl --out family-36.jsonl > family-36.summary.json
PREV=family-36.jsonl
for T in 30 24 15 0; do
  HI=$((90 - T))
  "$PY" -I "$S" family --lo "$T" --hi "$HI" --seconds 420 --record "$REC" --mira "$MIRA" \
    --derived-reps 1 --lattice-reps 0 --gap-reps 2 --motif-reps 1 --random-starts 20 \
    --pool-from "$PREV" --out "k4-$T.jsonl" > "k4-$T.summary.json"
  PREV="k4-$T.jsonl"
done
# K5: 17 parallel + 1 tilted in range must not go below 5.
"$PY" -I "$S" family --parallel 17 --tilted 1 --seconds 300 --random-starts 100 \
  --out k5-seventeen.jsonl > k5-seventeen.summary.json
# K2 and K3: all tilts free.
"$PY" -I "$S" free --record "$REC" --mira "$MIRA" --seconds 600 --out k2-k3-free.json > /dev/null
echo SEARCH_SEQUENCE_DONE
