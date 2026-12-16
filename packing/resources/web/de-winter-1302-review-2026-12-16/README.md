# Issue #1302, an Upper Bound at 373 (Stage 4 Blind Review, 16 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-de-winter-1302-n373-upper.md`](../../../../docs/project/reviews/review-2026-12-16-de-winter-1302-n373-upper.md).

Subject: the `Witness/v2` file `SquareMath/n373.yaml` and the certificate
`exact/n373.pin` of folder `n373_dec16/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/da4722b87cb17e8c2f1f2cb7bebf682a71f50589)
at commit `da4722b87cb17e8c2f1f2cb7bebf682a71f50589`. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source's files: each is pinned by byte length, Git blob and
SHA-256 in `out/custody.json`. `programs/issue-1302.json` is the issue as read.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `e3a417632a` | `frozen/plan-frozen-digests.txt` |
| The one new program and the self-test receipt frozen before any program of the source was opened | `bd6dd6172c` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `4d8ac17142` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the ten findings and the four deviations from the frozen
plan.

## Programs

The two deciding programs are those of the
[#1278 packet](../de-winter-1278-review-2026-12-16/README.md), used in place and
unchanged, and pinned by SHA-256 in `frozen/plan-frozen-digests.txt`:

- `../de-winter-1278-review-2026-12-16/programs/r1278_exact.py`, the clean-room verifier
  (Route 2).
- `../de-winter-1278-review-2026-12-16/programs/r1278_route1_controls_v2.py`, the driver
  for Route 1 (`sqpack.witness.exact_verify`, GMP, all pairs), Route 2, the four subject
  controls and the comparison with the standing witness.
- `../de-winter-1278-review-2026-12-16/programs/r1278_runmod.py`, which runs a
  `devtools` module under `python -I`.

This packet adds one program, which decides nothing about validity:

- `programs/r1302_bookkeeping.py` pins every extracted file, compares `exact/n373.pin`
  and `coordinates/n0373.txt` with the witness square by square, compares the issue's
  figures with the exact side and the standing side, and reads the manifest for
  neighbouring counts.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$K` as
`../de-winter-1278-review-2026-12-16/programs`, `$SRC` holding `LICENSE` and
`n373_dec16/` as extracted with `git show`, `$STANDING` the files `n-0373.yaml`,
`manifest.json` and `_receipt.json` of `corpus/n-325-1024/witnesses/v1`, and `$COPY` a
byte-identical copy of the witness beside `packing/witnesses/witness.schema.yaml`:

```bash
"$PY" -I "$K/r1278_exact.py" --selftest --json-out "$OUT/selftest.json"

# subjects.json: {"373": {"path": "$SRC/n373_dec16/SquareMath/n373.yaml", "claimed12": "19.800019930720"}}
"$PY" -I "$K/r1278_route1_controls_v2.py" --subjects subjects.json \
  --standing-dir "$STANDING" --schema packing/witnesses/witness.schema.yaml \
  --work "$TMPDIR/mutants" --out "$OUT" --workers 2

"$PY" -I programs/r1302_bookkeeping.py "$SRC" "$STANDING" "$OUT" programs/issue-1302.json "$OUT"

"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 373 \
  "standing=witness-center-basis:$STANDING/n-0373.yaml" \
  --against "issue1302=witness-center-basis:$COPY/n0373.yaml" \
  --no-routes --out "$OUT/contraction-n0373.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.measure_identity --n 373 \
  "issue1302=witness-center-basis:$COPY/n0373.yaml" \
  "standing=witness-center-basis:$STANDING/n-0373.yaml" --out "$OUT/identity-n0373.json"
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length, Git blob and SHA-256 of the 18 files of the folder and the root `LICENSE`; the folder's `SHA256SUMS` matches the 17 files it lists |
| `selftest.json` | 8 of 8 synthetic self-tests pass |
| `route1-sqpack.json` | Route 1: valid over 69,378 pairs, 0 touching pairs; the loader accepts the file as submitted |
| `route2-cleanroom.json` | Route 2: valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap |
| `controls.json` | Controls `K1`-`K4`: 4 of 4 refused by both routes, with each reason |
| `standing-comparison.json` | The standing witness at 373: receipt digest matches, both routes accept, exact side and exact margin |
| `pin-equivalence.json` | The `.pin` certificate and `coordinates/n0373.txt` equal the witness file exactly |
| `figures.json` | The issue's bound is the exact 12-place ceiling; its "current value" and decrease are the standing side and the margin, rounded; no neighbouring count moves |
| `contraction-n0373.json` | `devtools.contraction_margin --no-routes`: `within_margin: false` |
| `identity-n0373.json` | `devtools.measure_identity` of the new packing against the standing one |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
