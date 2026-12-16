# Issue #1278, Eleven Upper Bounds Between 343 and 1000 (Stage 4 Blind Review, 16 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-de-winter-1278-eleven-upper-bounds.md`](../../../../docs/project/reviews/review-2026-12-16-de-winter-1278-eleven-upper-bounds.md).

Subjects: the eleven `Witness/v2` files and eight `.pin` certificates of folders
`pinwheels_dec16/` and `n735_n912_n978/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/52aabe548c21d02b9b0641a447d71b437c7c0aca)
at commit `52aabe548c21d02b9b0641a447d71b437c7c0aca`, for
`n = 343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000`. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source's files: each is pinned by byte length, Git blob and
SHA-256 in `out/custody.json`. `programs/issue-1278.json` is the issue as read.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `e53d1a61a9` | `frozen/plan-frozen-digests.txt` |
| Clean-room checker, driver and self-test receipt frozen before the fetch | `6edc0ab06f` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `c70994e5da` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the four deviations from the frozen plan.

## Programs

Each decides or measures what its first line says, and nothing of the source is run.

- `programs/r1278_exact.py` is the clean-room verifier (Route 2): standard-library
  `Fraction` arithmetic, with PyYAML for parsing, written from
  `packing/witnesses/witness.schema.yaml` alone. It decides one `Witness/v2` document:
  count, unit squares, containment, and every pair by separating axes (Method A) and by
  exact clipping (Method B). `--selftest` runs eight synthetic tests.
- `programs/r1278_route1_controls.py` is the driver as frozen. It ran once, as a dry run
  on this repository's standing 343 witness.
- `programs/r1278_route1_controls_v2.py` is the driver that produced the receipts. It
  runs Route 1 (`sqpack.witness.exact_verify`, GMP, all pairs) and Route 2 on every
  subject, on each standing witness, and on four mutants of every subject, then compares
  exact sides. Its docstring states its two differences from the frozen driver. It read
  the eleven witness files, the eleven standing witnesses and `_receipt.json`.
- `programs/r1278_pin_equivalence.py` compares each `.pin` certificate with its witness
  file, square by square. It decides nothing about validity.
- `programs/r1278_runmod.py` runs a `devtools` module under `python -I`. It decides
  nothing.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$SRC` holding the eleven witness files as
`n0343.yaml` to `n1000.yaml`, `$PIN` the eight `.pin` files, and `$STANDING` the files
`n-NNNN.yaml` and `_receipt.json` of `corpus/n-325-1024/witnesses/v1`:

```bash
"$PY" -I programs/r1278_exact.py --selftest --json-out "$OUT/selftest.json"

# subjects.json maps each count to {"path": "$SRC/nNNNN.yaml", "claimed12": "<issue's bound>"}
"$PY" -I programs/r1278_route1_controls_v2.py --subjects subjects.json \
  --standing-dir "$STANDING" --schema packing/witnesses/witness.schema.yaml \
  --work "$TMPDIR/mutants" --out "$OUT"

"$PY" -I programs/r1278_pin_equivalence.py "$PIN" "$SRC" "$OUT/pin-equivalence.json"

# $DERIVED/nNNNN.yaml: the witness with a claim block added where it has none
"$PY" -I programs/r1278_runmod.py packing devtools.contraction_margin --n 343 \
  "standing=witness-center-basis:$STANDING/n-0343.yaml" \
  --against "issue1278=witness-center-basis:$DERIVED/n0343.yaml" \
  --no-routes --out "$OUT/contraction-n0343.json"
"$PY" -I programs/r1278_runmod.py packing devtools.measure_identity --n 343 \
  "issue1278=witness-center-basis:$DERIVED/n0343.yaml" \
  "standing=witness-center-basis:$STANDING/n-0343.yaml" --out "$OUT/identity-n0343.json"
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length, Git blob and SHA-256 of the 30 files of the two folders and the root `LICENSE` at the pinned commit |
| `selftest.json` | 8 of 8 synthetic self-tests pass; 300 random pairs with no Method A/B disagreement |
| `route1-sqpack.json` | Route 1: 11 of 11 valid over 58,653 to 499,500 pairs, 0 touching pairs; the loader's verdict on each file as submitted (8 refused for a missing `claim` block, 3 accepted) |
| `route2-cleanroom.json` | Route 2: 11 of 11 valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap |
| `controls.json` | Controls `K1`-`K4` on all eleven: 44 of 44 refused by both routes, with each reason |
| `standing-comparison.json` | The eleven standing witnesses: receipt digests match, both routes accept, exact sides and exact margins |
| `pin-equivalence.json` | The eight `.pin` certificates equal their witness files exactly |
| `derived-digests.json` | The copies the two maintained tools read: each equals its source apart from the review's claim block |
| `contraction-n*.json` | `devtools.contraction_margin --no-routes`: `within_margin: false` at all eleven |
| `identity-n*.json` | `devtools.measure_identity` of each new packing against the standing one |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
