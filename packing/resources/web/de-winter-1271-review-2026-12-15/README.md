# Issue #1271, Eight Public Kaggle Upper Bounds at 328, 335, 374, 379, 423, 737, 908, and 971 (Stage 4 Blind Review, 15 December 2026)

Clean-room exact verifier, dual-route tamper-control driver, and compact receipts for the
Stage 4 mathematical review
[`docs/project/reviews/review-2026-12-15-kaggle-1271-eight-upper-bounds.md`](../../../../docs/project/reviews/review-2026-12-15-kaggle-1271-eight-upper-bounds.md).

Subjects:
[`eight-refinements.zip`](https://github.com/user-attachments/files/36405298/eight-refinements.zip)
(`755,446` bytes, SHA-256
`6e5ebf1394c342d3b0c778e20e92619374afe2474c9adeccc4983e1d57fef245`), attached to GitHub
issue [#1271](https://github.com/jlevy/squares/issues/1271) by Joost de Winter
(`@JoostdeWinter`), holding eight rational-corner `Witness/v2` refinements of public
Kaggle layouts (Alex Chilton's starter kit v193 for `328, 335, 374, 379, 423, 908`; Evgen
Dvorkin's Packing Atlas v55 for `737, 971`). Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob),
this packet retains none of the archive's bulk files; every member digest and byte length
is pinned in `out/archive-digests.json`.

## Programs

- `programs/verify_cleanroom_1271.py` — independent clean-room exact rational verifier
  using the Python 3.14 standard library only (`fractions.Fraction`, zero shared code
  with `sqpack`, `devtools`, or `check.py`). Decides every AABB-overlapping pair by two
  independent exact predicates: Method A (exact 4-axis SAT along verified unit edge
  normals) and Method B (exact Sutherland–Hodgman convex polygon clipping + exact
  shoelace area). Includes seven synthetic self-tests (`--selftest`).
- `programs/run_route1_and_controls.py` — runs Route 1
  (`sqpack.witness.exact_verify(..., rational_backend="gmp")`, exhaustive over all
  $n(n-1)/2$ pairs) across all eight witnesses and executes sixteen dual-route tamper
  controls (`C1`–`C4` on `n = 328, 374, 737, 971`), requiring refusal by both Route 1 and
  Route 2.

## How to Run

Assuming `eight-refinements.zip` is unpacked in `$SRC` (so `$SRC/witnesses/n-*.yaml` and
`$SRC/check.py` exist), `$REPO` is this repository root, and `$PY` is
`packing/.venv/bin/python3`:

```bash
# Route 2: independent clean-room exact verifier (stdlib only) + synthetic self-tests
"$PY" programs/verify_cleanroom_1271.py --selftest "$SRC"/witnesses/n-*.yaml \
  --json-out "$TMPDIR/route2-cleanroom.json"

# Route 1: sqpack exhaustive GMP exact verifier + 16 dual-route tamper controls
PYTHONPATH="$REPO/packing/src:$REPO/packing" "$PY" programs/run_route1_and_controls.py \
  --witness-dir "$SRC/witnesses" \
  --schema "$REPO/packing/witnesses/witness.schema.yaml" \
  --route1-out "$TMPDIR/route1-sqpack.json" \
  --controls-out "$TMPDIR/controls.json" \
  --workers 8 --control-counts 328 374 737 971

# Route 3: submission's check.py offline under an empty environment
env -i "$PY" -I -B "$SRC/check.py"
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `archive-digests.json` | Exact byte size and SHA-256 of `eight-refinements.zip` (matches issue digest) and all 10 unpacked archive members |
| `route1-sqpack.json` | Route 1 (`sqpack.witness.exact_verify`, GMP exhaustive): `8/8 VALID`, testing 53,628 to 470,935 pairs per count, `0` touching pairs, `0` failures |
| `route2-cleanroom.json` | Route 2 (`verify_cleanroom_1271.py`, stdlib `Fraction`): `7/7` synthetic self-tests pass, `8/8 VALID`, `0` Method A/B disagreements; exact rational agreement with Route 1 on side, least wall clearance, and least pair gap |
| `route3-author-check.log` | Route 3 (`env -i python3 -I -B check.py`): `8/8 PASS` offline |
| `controls.json` | Dual-route tamper controls `C1`–`C4` on `n = 328, 374, 737, 971`: `16/16` strictly refused on both Route 1 and Route 2 (`0` Method A/B disagreements) |
| `identity-n{0328,0335,0374,0379,0423,0737,0908,0971}.json` | Maintained `devtools.measure_identity` receipts comparing each `#1271` witness against the standing GCS `corpus/n-325-1024/witnesses/v1` witness |
| `contraction-n{0328,0335,0374,0379,0423,0737,0908,0971}.json` | Maintained `devtools.contraction_margin --no-routes` receipts confirming `within_margin: false` (Option D) on all 8 counts |
| `summary-comparison.json` | Consolidated exact comparison against `corpus/n-325-1024/witnesses/v1/manifest.json`, `evand_ref`, neighbour monotonicity, lower bounds, identity, and Option D |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
