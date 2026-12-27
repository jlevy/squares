#!/usr/bin/env bash
# The third route, option D, identity and lineage of the review of issue 1467 (n = 72).
#
# Written by lane-v-1227 before any of it ran. Run from packing/ after v1467_run.py has
# written its copies, with PY the project interpreter (absolute path), WORK that run's
# --work directory and OUT this packet's out/ directory. Every Python process runs under
# -I; maintained modules run through r1278_runmod.py, which puts packing/ on the path.
# Each step's output and exit status go to OUT/NAME.txt; a step that fails is recorded
# and the script goes on. Nothing of the source is run.
set -uo pipefail
: "${PY:?}" "${WORK:?}" "${OUT:?}"
P=resources/web
RUN=$P/de-winter-1278-review-2026-12-16/programs/r1278_runmod.py
LINEAGE=$P/de-winter-1395-review-2026-12-23/programs
TILTED=$P/de-winter-1418-review-2026-12-24/programs/r1418_parent_tilted.py
EXACT=$P/de-winter-1318-review-2026-12-17/programs/r1318_exact.py
SRC=$P/bailey-1467-n72-upper-2026-12-26/source
GRID=witnesses/known-best/n-072.yaml
N90=witnesses/known-best/n-090.yaml
NEW=$WORK/n072-center-basis.json

step() {
  local name=$1
  shift
  local started=$SECONDS
  "$@" >"$OUT/$name.txt" 2>&1
  local status=$?
  printf 'exit %s, %s s wall\n' "$status" "$((SECONDS - started))" >>"$OUT/$name.txt"
  printf '%s: exit %s\n' "$name" "$status"
}

step selftest "$PY" -I "$EXACT" --selftest --json-out "$OUT/selftest.json"

# Third route (supplementary): the checker the issue names, on the file as submitted and
# on the 1e-60 pair control.
step route3-independent-submitted "$PY" -I "$RUN" . devtools.check_rational_witness_independent \
  "$SRC/n072/n072_witness.yaml"
step route3-independent-KS1-past "$PY" -I "$RUN" . devtools.check_rational_witness_independent \
  "$WORK/control-KS1_pair_past_1e-60.json"

# Option D against the house witness, both maintained routes on, and the certificate's
# own margin.
step contraction-n0072 "$PY" -I "$RUN" . devtools.contraction_margin --n 72 \
  "W-known-best-n072=witness-corners:$GRID" --against "issue1467=witness-center-basis:$NEW" \
  --out "$OUT/contraction-n0072.json"
step contraction-own-n0072 "$PY" -I "$RUN" . devtools.contraction_margin --n 72 \
  "issue1467=witness-center-basis:$NEW" --out "$OUT/contraction-own-n0072.json"

# Identity against the house witness at 72, and the maintained tool's answer for T-338's 90.
step identity-n0072-grid "$PY" -I "$RUN" . devtools.measure_identity --n 72 \
  "issue1467=witness-center-basis:$NEW" "W-known-best-n072=witness-corners:$GRID" \
  --out "$OUT/identity-n0072-grid.json"
step identity-n0072-T338 "$PY" -I "$RUN" . devtools.measure_identity --n 72 \
  "issue1467=witness-center-basis:$NEW" "T-338=witness-center-basis:$N90" \
  --out "$OUT/identity-n0072-T338.json"

# Lineage across counts, the 24 December precedent's programs unchanged, with the grid
# calibration in the issue's box.
step lineage-n0072-in-T338 "$PY" -I "$LINEAGE/r1395_parent.py" \
  --out "$OUT/lineage-n0072-in-T338.json" "issue1467=$NEW" "T-338=$N90"
step lineage-grid72-in-T338 "$PY" -I "$LINEAGE/r1395_parent.py" --grid 72:8.999562863581 \
  --out "$OUT/lineage-grid72-in-T338.json" "issue1467=$NEW" "T-338=$N90"
step lineage-tilted-n0072-in-T338 "$PY" -I "$TILTED" "$LINEAGE" \
  "$OUT/lineage-tilted-n0072-in-T338.json" "issue1467=$NEW" "T-338=$N90"
