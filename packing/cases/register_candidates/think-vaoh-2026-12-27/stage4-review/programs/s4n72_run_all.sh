#!/usr/bin/env bash
# Run every program of this review in order, from scratch, into OUT_DIR.
#
# Usage: s4n72_run_all.sh PACKING_ROOT REPO MAIN_REV HEAD_REV OUT_DIR
#   PACKING_ROOT  the pull request's packing/ directory (a worktree at HEAD_REV)
#   REPO          a clone holding MAIN_REV and HEAD_REV (for the record scan)
set -euo pipefail
W="$(cd "$1" && pwd)"; REPO="$2"; MAIN="$3"; HEAD="$4"
OUT="$(mkdir -p "$5" && cd "$5" && pwd)"
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=("$W/.venv/bin/python" -I)
CERT="$W/cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert"
T532="$W/resources/web/bailey-1467-n72-upper-2026-12-26/source/n072/n072.cert.json"
RUN="$W/cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand/n-072"
HOUSE="$W/witnesses/known-best/n-072.yaml"
t() { local name="$1"; shift; local t0; t0=$(date +%s.%N); "$@" > "$OUT/$name.stdout"; \
      printf '%-22s %6.1fs wall\n' "$name" "$(echo "$(date +%s.%N) - $t0" | bc)" | tee -a "$OUT/timings.txt"; }
: > "$OUT/timings.txt"
t selftest         "${PY[@]}" "$HERE/s4n72_verify.py" selftest
cp "$OUT/selftest.stdout" "$OUT/selftest.json"
t verify-new       "${PY[@]}" "$HERE/s4n72_verify.py" verify evand "$CERT" --out "$OUT/verify-regularized-cert.json"
t verify-view      "${PY[@]}" "$HERE/s4n72_verify.py" verify center-basis "$RUN/view-solved.yaml.gz" --out "$OUT/verify-view-solved.json"
t verify-t532      "${PY[@]}" "$HERE/s4n72_verify.py" verify bailey-json "$T532" --out "$OUT/verify-t532-cert.json"
t verify-house     "${PY[@]}" "$HERE/s4n72_verify.py" verify center-basis "$HOUSE" --out "$OUT/verify-house-n072.json"
t controls         "${PY[@]}" "$HERE/s4n72_verify.py" controls "$CERT" --out "$OUT/controls-regularized.json"
t margin           "${PY[@]}" "$HERE/s4n72_margin.py" "$T532" "$CERT" --out "$OUT/margin.json"
t identity         "${PY[@]}" "$HERE/s4n72_identity.py" "$T532" "$CERT" "$RUN/view-solved.yaml.gz" \
                     "$RUN/solve/witness.exact.txt" "$HOUSE" --out "$OUT/identity.json"
t kkt              "${PY[@]}" "$HERE/s4n72_kkt.py" "$RUN/solve/witness.exact.txt" --out "$OUT/kkt.json"
t novelty          "${PY[@]}" "$HERE/s4n72_novelty.py" "$REPO" "$MAIN" "$HEAD" --out "$OUT/novelty.json"
t project          bash "$HERE/s4n72_project.sh" "$W" "$OUT/project"
M="$W/cases/register_candidates/think-vaoh-2026-12-27/measure"
t receipts         "${PY[@]}" "$HERE/s4n72_receipts.py" "$M/contraction-n072.json" "$OUT/project/contraction.json" \
                     "$M/identity-n072.json" "$OUT/project/identity.json"
cp "$OUT/receipts.stdout" "$OUT/receipts.json"
rm -rf "$HERE/__pycache__"
