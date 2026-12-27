#!/usr/bin/env bash
# Run the project's own checkers on the regularized bound at 72, for comparison only.
#
# Nothing here is this review's code except the wrapper s4n72_runmod.py, which lets the
# project's modules run under `python -I`. Every program it calls is the project's:
# `packing-witness verify` (sqpack.cli.witness) with both rational backends, on the run's
# center-basis view and on this review's corners copy of the certificate (s4n72_corners.py),
# devtools.check_rational_witness_independent, the batch's replay
# (devtools.register_candidates ... check --replay), devtools.contraction_margin and
# devtools.measure_identity, with the commands the batch README gives.
#
# Usage: s4n72_project.sh PACKING_ROOT OUT_DIR
set -euo pipefail
W="$(cd "$1" && pwd)"
OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="$W/.venv/bin/python"
RUN=("$PY" -I "$HERE/s4n72_runmod.py" "$W")
CERT=cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert
VIEW=cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand/n-072/view-solved.yaml.gz
cd "$W"

# A plain copy of the retained solved view beside a copy of the witness schema, which
# its softschema block names relatively.
mkdir -p "$OUT/w"
cp witnesses/witness.schema.yaml "$OUT/w/"
gunzip -c "$VIEW" > "$OUT/w/view-solved.yaml"
sha256sum "$CERT" "$VIEW" "$OUT/w/view-solved.yaml" > "$OUT/inputs.sha256"

step() { # name, command...
  local name="$1"; shift
  local t0; t0=$(date +%s.%N)
  set +e
  "$@" > "$OUT/$name.out" 2> "$OUT/$name.err"
  local rc=$?
  set -e
  local t1; t1=$(date +%s.%N)
  printf '%s exit=%s wall=%.1fs\n' "$name" "$rc" "$(echo "$t1 - $t0" | bc)" | tee -a "$OUT/steps.txt"
}

: > "$OUT/steps.txt"
for backend in gmp fraction; do
  step "witness-verify-$backend" "$PY" -I -c \
    "import sys; from sqpack.cli.witness import main; sys.argv=['packing-witness','verify','--json','--rational-backend','$backend',sys.argv[1]]; sys.exit(main())" \
    "$OUT/w/view-solved.yaml"
done
# The independent checker reads corners witnesses only, so the center-basis view is refused
# (kept as a record of that refusal); s4n72_corners.py writes the certificate's corners.
step independent-center-basis "${RUN[@]}" devtools.check_rational_witness_independent "$OUT/w/view-solved.yaml"
step corners-copy "$PY" -I "$HERE/s4n72_corners.py" "$CERT" "$OUT/w/regularized-corners.yaml"
step independent-corners "${RUN[@]}" devtools.check_rational_witness_independent "$OUT/w/regularized-corners.yaml"
for backend in gmp fraction; do
  step "witness-verify-corners-$backend" "$PY" -I -c \
    "import sys; from sqpack.cli.witness import main; sys.argv=['packing-witness','verify','--json','--rational-backend','$backend',sys.argv[1]]; sys.exit(main())" \
    "$OUT/w/regularized-corners.yaml"
done
step replay "${RUN[@]}" devtools.register_candidates think-vaoh-2026-12-27 check --replay
step contraction "${RUN[@]}" devtools.contraction_margin --n 72 \
  'T-532=packet:bailey-1467-n72-upper-2026-12-26' \
  --against "regularized=evand-cert:$CERT" --out "$OUT/contraction.json"
step identity "${RUN[@]}" devtools.measure_identity --n 72 \
  "regularized=evand-cert:$CERT" 'T-532=packet:bailey-1467-n72-upper-2026-12-26' \
  --out "$OUT/identity.json"
git -C "$W" status --porcelain > "$OUT/worktree-status.txt"
echo "worktree changes: $(wc -l < "$OUT/worktree-status.txt")" | tee -a "$OUT/steps.txt"
