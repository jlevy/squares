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

A second pass covers the six packings the author replaced after the first pass, at 421,
707, 876, 937, 999 and 1000, at commit `84c36205cc245aacaa4a47dc537f0715bb26b8ed` of the
same repository. `programs/issue-1278-comments.json` is the comment that announced them.
Its receipts are in `out/pass2/`, and nothing of the first pass was changed.

A third pass, by the follow-up lane `lane-r1278c`, covers the three packings the author
replaced again, at 421, 876 and 999, at commit
`8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8`. `programs/issue-1278-comments-pass3.json`
holds both comments as read then. Its receipts are in `out/pass3/`, and nothing of the
first two passes was changed.

A fourth pass, by the lane `lane-r1302`, covers the two packings the author replaced
once more, at 876 and 937, at commit `4d837b7774be62fbf86707f1e17df99a9ce4fee7`.
`programs/issue-1278-comments-pass4.json` holds the three comments as read then. Its
receipts are in `out/pass4/`, and nothing of the first three passes was changed.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `e53d1a61a9` | `frozen/plan-frozen-digests.txt` |
| Clean-room checker, driver and self-test receipt frozen before the fetch | `6edc0ab06f` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `c70994e5da` | `frozen/findings-frozen-digests.txt` |
| Second pass: receipts and findings frozen before its prose | `5db87367cb` | `frozen/pass2-frozen-digests.txt` |
| Third pass: receipts and findings frozen before its prose | `2256316afb` | `frozen/pass3-frozen-digests.txt` |
| Fourth pass: receipts and findings frozen before its prose | `fed4eaf4bf` | `frozen/pass4-frozen-digests.txt` |

`frozen/findings.txt` lists the four deviations from the frozen plan,
`frozen/pass2-findings.txt` the two of the second pass, `frozen/pass3-findings.txt` the
four of the third, and `frozen/pass4-findings.txt` the four of the fourth.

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
- `programs/r1278_pass2_compare.py` is the second pass's bookkeeping. It runs
  `r1278_pin_equivalence.py` on the six replaced counts, then reads the receipts of both
  passes and compares each second-version side with the first version's, with the
  standing side, with the comment's two columns and with the manifest's neighbouring
  counts. It decides nothing about validity.
- `programs/r1278_pass3_compare.py` is the third pass’s bookkeeping, on the model of the
  second’s. It runs `r1278_pin_equivalence.py` on the three replaced counts, then reads
  the receipts of all three passes and compares each third-version side with both
  earlier versions’, with the standing side, with the second comment’s two columns and
  with the manifest’s neighbouring counts. It decides nothing about validity.
- `programs/r1278_pass4_compare.py` is the fourth pass's bookkeeping, on the model of
  the third's. It runs `r1278_pin_equivalence.py` on the two replaced counts, then reads
  the receipts of all four passes and compares each newest side with every earlier
  version's, with the standing side, with the third comment's two columns and with the
  manifest's neighbouring counts. It decides nothing about validity, and it exits 1 on
  the one decrease that is not the rounded margin (F24).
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

For the second pass, with `$SRC2` and `$PIN2` holding the six replaced witness files and
`.pin` files, `subjects2.json` naming them with the comment's bounds, and `$DERIVED1`
and `$DERIVED2` the claim-carrying copies of the two versions:

```bash
"$PY" -I programs/r1278_route1_controls_v2.py --subjects subjects2.json \
  --standing-dir "$STANDING" --schema packing/witnesses/witness.schema.yaml \
  --work "$TMPDIR/mutants2" --out "$OUT/pass2"

"$PY" -I programs/r1278_pass2_compare.py "$PIN2" "$SRC2" "$OUT" "$OUT/pass2" \
  "$STANDING/manifest.json" "$OUT/pass2"

# contraction_margin and measure_identity as above, with $DERIVED2 and --out under pass2/;
# then each second version against the first:
"$PY" -I programs/r1278_runmod.py packing devtools.measure_identity --n 421 \
  "secondpin=witness-center-basis:$DERIVED2/n0421.yaml" \
  "firstpin=witness-center-basis:$DERIVED1/n0421.yaml" --out "$OUT/pass2/identity-pins-n0421.json"
```

For the third pass, with `$SRC3`, `$PIN3`, `subjects3.json` and `$DERIVED3` the same
things for the three files replaced again:

```bash
"$PY" -I programs/r1278_route1_controls_v2.py --subjects subjects3.json \
  --standing-dir "$STANDING" --schema packing/witnesses/witness.schema.yaml \
  --work "$TMPDIR/mutants3" --out "$OUT/pass3"

"$PY" -I programs/r1278_pass3_compare.py "$PIN3" "$SRC3" "$OUT" "$OUT/pass2" "$OUT/pass3" \
  "$STANDING/manifest.json" "$OUT/pass3"

# contraction_margin and measure_identity as above, with $DERIVED3 and --out under pass3/;
# then each third version against the second, by both tools:
"$PY" -I programs/r1278_runmod.py packing devtools.measure_identity --n 421 \
  "thirdpin=witness-center-basis:$DERIVED3/n0421.yaml" \
  "secondpin=witness-center-basis:$DERIVED2/n0421.yaml" --out "$OUT/pass3/identity-pins-n0421.json"
"$PY" -I programs/r1278_runmod.py packing devtools.contraction_margin --n 421 \
  "secondpin=witness-center-basis:$DERIVED2/n0421.yaml" \
  --against "thirdpin=witness-center-basis:$DERIVED3/n0421.yaml" \
  --no-routes --out "$OUT/pass3/contraction-pins-n0421.json"
```

For the fourth pass, with `$SRC4`, `$PIN4`, `subjects4.json` and `$DERIVED4` the same
things for the two files replaced once more, and `$DERIVEDPREV` the claim-carrying
copies of the previous versions (the third pass's at 876, the second's at 937):

```bash
"$PY" -I programs/r1278_route1_controls_v2.py --subjects subjects4.json \
  --standing-dir "$STANDING" --schema packing/witnesses/witness.schema.yaml \
  --work "$TMPDIR/mutants4" --out "$OUT/pass4" --workers 2

"$PY" -I programs/r1278_pass4_compare.py "$PIN4" "$SRC4" "$OUT" "$OUT/pass2" "$OUT/pass3" \
  "$OUT/pass4" "$STANDING/manifest.json" "$OUT/pass4"

# contraction_margin and measure_identity as above, with $DERIVED4 and --out under pass4/;
# then each newest version against the previous one, by both tools:
"$PY" -I programs/r1278_runmod.py packing devtools.measure_identity --n 876 \
  "fourthpin=witness-center-basis:$DERIVED4/n0876.yaml" \
  "previouspin=witness-center-basis:$DERIVEDPREV/n0876.yaml" --out "$OUT/pass4/identity-pins-n0876.json"
"$PY" -I programs/r1278_runmod.py packing devtools.contraction_margin --n 876 \
  "previouspin=witness-center-basis:$DERIVEDPREV/n0876.yaml" \
  --against "fourthpin=witness-center-basis:$DERIVED4/n0876.yaml" \
  --no-routes --out "$OUT/pass4/contraction-pins-n0876.json"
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

## Second-Pass Receipts

| File in `out/pass2/` | Result |
| --- | --- |
| `custody.json` | Byte length, Git blob and SHA-256 of the same 31 paths at the second commit, and the 13 that changed |
| `route1-sqpack.json` | Route 1: 6 of 6 valid over 88,410 to 499,500 pairs, 0 touching pairs; the loader refuses all six as submitted for a missing `claim` block |
| `route2-cleanroom.json` | Route 2: 6 of 6 valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap |
| `controls.json` | Controls `K1`-`K4` on the six: 24 of 24 refused by both routes |
| `standing-comparison.json` | The six standing witnesses verified again, with exact sides and exact margins |
| `pin-equivalence.json` | The six replaced `.pin` certificates equal their witness files exactly |
| `pin-comparison.json` | Each second-version side is below the first version's and below the standing side; the comment's bounds are exact 12-place ceilings; its decreases match the exact margins, at 1000 against the claim-only figure; no neighbouring count moves |
| `derived-digests.json` | The copies the two maintained tools read |
| `contraction-n*.json` | `devtools.contraction_margin --no-routes`: `within_margin: false` at all six |
| `identity-n*.json` | `devtools.measure_identity` of each second version against the standing packing |
| `identity-pins-n*.json` | `devtools.measure_identity` of each second version against the first: 707, 876, 937 and 999 pair one to one, 421 and 1000 do not |

## Third-Pass Receipts

| File in `out/pass3/` | Result |
| --- | --- |
| `custody.json` | Byte length, Git blob and SHA-256 of the same 31 paths at the third commit, and the 7 that changed since the second |
| `route1-sqpack.json` | Route 1: 3 of 3 valid over 88,410 to 498,501 pairs, 0 touching pairs; the loader refuses all three as submitted for a missing `claim` block |
| `route2-cleanroom.json` | Route 2: 3 of 3 valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap |
| `controls.json` | Controls `K1`-`K4` on the three: 12 of 12 refused by both routes |
| `standing-comparison.json` | The three standing witnesses verified again, with exact sides and exact margins |
| `pin-equivalence.json` | The three replaced `.pin` certificates equal their witness files exactly |
| `pin-comparison.json` | Each third-version side is below both earlier versions’ and below the standing side; the second comment’s bounds are exact 12-place ceilings; its decreases match the exact margins; no neighbouring count moves |
| `derived-digests.json` | The copies the two maintained tools read |
| `contraction-n*.json` | `devtools.contraction_margin --no-routes` against the standing witness: `within_margin: false` at all three |
| `contraction-pins-n*.json` | The same tool with the second version as certificate and the third as comparison: `within_margin: false` at all three |
| `identity-n*.json` | `devtools.measure_identity` of each third version against the standing packing |
| `identity-pins-n*.json` | `devtools.measure_identity` of each third version against the second: 421 and 876 pair one to one, 999 does not |

## Fourth-Pass Receipts

| File in `out/pass4/` | Result |
| --- | --- |
| `custody.json` | Byte length, Git blob and SHA-256 of the same 31 paths at the fourth commit, the 5 that changed since the third, and a tally of the paths changed outside the reviewed folders |
| `route1-sqpack.json` | Route 1: 2 of 2 valid over 383,250 and 438,516 pairs, 0 touching pairs; the loader refuses both as submitted for a missing `claim` block |
| `route2-cleanroom.json` | Route 2: 2 of 2 valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap |
| `controls.json` | Controls `K1`-`K4` on the two: 8 of 8 refused by both routes |
| `standing-comparison.json` | The two standing witnesses verified again, with exact sides and exact margins |
| `pin-equivalence.json` | The two replaced `.pin` certificates equal their witness files exactly |
| `pin-comparison.json` | Each newest side is below every earlier version's and below the standing side; the third comment's bounds are exact 12-place ceilings; its decrease matches the rounded exact margin at 876 and is one unit in the twelfth place below it at 937; no neighbouring count moves |
| `derived-digests.json` | The copies the two maintained tools read |
| `contraction-n*.json` | `devtools.contraction_margin --no-routes` against the standing witness: `within_margin: false` at both |
| `contraction-pins-n*.json` | The same tool with the previous version as certificate and the newest as comparison: `within_margin: false` at both |
| `identity-n*.json` | `devtools.measure_identity` of each newest version against the standing packing |
| `identity-pins-n*.json` | `devtools.measure_identity` of each newest version against the previous one: both pair one to one |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
