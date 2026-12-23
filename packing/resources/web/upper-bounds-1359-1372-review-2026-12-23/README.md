# Issues #1359 to #1372, Upper Bounds at 28 Counts (Stage 4 Verification, 23 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-23-upper-bounds-1359-to-1372.md`](../../../../docs/project/reviews/review-2026-12-23-upper-bounds-1359-to-1372.md).

Subject: the integer certificates and `Witness/v2` files behind issues #1359, #1365,
#1366, #1367, #1370, #1371 and #1372, in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/c2621e8b51b328610b5322ca800105b0b1b5cdc6)
at commit `c2621e8b51b328610b5322ca800105b0b1b5cdc6`, and behind issue #1369, in
[cubres/unit-square-certificates](https://github.com/cubres/unit-square-certificates/tree/d0551b8ae0ff71aa44204c25301cb3b13e2f30d6)
at commit `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the sources' files: each is pinned by byte length and SHA-256
in `out/custody.json`, and each witness and certificate again in `out/summary.json`.
`programs/issues-as-read.json` holds the eight issues as read, and
`programs/subjects.json` the path of each count's two files.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of either source was fetched | `7704a26700` | `frozen/plan-frozen-digests.txt` |
| The driver, the bookkeeping program and the self-test receipt frozen before any program of a source was opened (none was opened afterwards either) | `c166cde760` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | see the Git history of `frozen/findings-frozen-digests.txt` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the findings and the deviations from the frozen plan.

## Programs

- `programs/rub_run.py` drives Route 1 (`sqpack.witness.exact_verify`, GMP, all pairs),
  Route 2 on both encodings, the five controls and the comparison with the standing
  witness, one document at a time. Frozen before any source program was opened.
- `programs/rub_bookkeeping.py` pins every extracted file, checks each `SHA256SUMS`
  listing and reads the manifest for holders and neighbouring counts. Frozen with the
  driver. It decides nothing about validity.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.
- The clean-room verifier (Route 2) is `r1318_exact.py` of the
  [#1318 packet](../de-winter-1318-review-2026-12-17/README.md), used in place and
  unchanged, and pinned in all three digest files. `r1278_runmod.py` of the
  [#1278 packet](../de-winter-1278-review-2026-12-16/README.md), which runs a
  `devtools` module under `python -I`, is used in place too.

Written after the frozen programs had run; neither decides anything about a new packing:

- `programs/rub_n636_standing.py` records Route 1's reading of the algebraic standing
  witness at 636 and encloses the gain.
- `programs/rub_tables.py` writes `out/summary.json` and prints the review's tables from
  the receipts.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$DW` and `$CU` the two sources extracted
with `git archive` from clones made with `--no-checkout`, `$STANDING` the 27 files
`n-NNNN.yaml` with `manifest.json` and `_receipt.json` of
`corpus/n-325-1024/witnesses/v1`, and `$COPY` byte-identical copies of the new and the
standing witnesses as `new/n-NNNN.yaml` and `standing/n-NNNN.yaml`, each beside a copy
of `packing/witnesses/witness.schema.yaml`:

```bash
X=../de-winter-1318-review-2026-12-17/programs
"$PY" -I "$X/r1318_exact.py" --selftest --json-out "$OUT/selftest.json"

"$PY" -I programs/rub_run.py --subjects programs/subjects.json --src-dw "$DW" --src-cu "$CU" \
  --standing-dir "$STANDING" --standing-110 packing/witnesses/known-best/n-110.yaml \
  --schema packing/witnesses/witness.schema.yaml --exact "$X" --work "$TMPDIR/mutants" --out "$OUT"

"$PY" -I programs/rub_bookkeeping.py programs/subjects.json "$DW" "$CU" "$STANDING" "$OUT"

K=../de-winter-1278-review-2026-12-16/programs
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 548 \
  "standing=witness-center-basis:$COPY/standing/n-0548.yaml" \
  --against "issue1359=witness-center-basis:$COPY/new/n-0548.yaml" \
  --no-routes --out "$OUT/contraction-n0548.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.measure_identity --n 548 \
  "issue1359=witness-center-basis:$COPY/new/n-0548.yaml" \
  "standing=witness-center-basis:$COPY/standing/n-0548.yaml" --out "$OUT/identity-n0548.json"

"$PY" -I programs/rub_n636_standing.py "$STANDING/n-0636.yaml" \
  packing/witnesses/witness.schema.yaml "$NEW_SIDE_636" "$OUT/standing-n0636-algebraic.json"
"$PY" -I programs/rub_tables.py programs/subjects.json "$OUT"
```

The two measurement commands are repeated for each count but 636, with the issue's
number in the label. `rub_run.py --counts` runs a subset, which is how the lane ran the
28 counts in parallel processes. Nothing of either source is run.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length and SHA-256 of the 114 and 54 extracted files; every `SHA256SUMS` listing matches (104 and 53 files) |
| `selftest.json` | 13 of 13 synthetic self-tests of the clean-room verifier pass |
| `route1-sqpack-nNNNN.json` | Route 1: valid over all pairs at 28 counts, 0 touching pairs; the loader accepts each file as submitted |
| `route2-cleanroom-nNNNN.json` | Route 2 on both encodings: valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap; the two encodings give the same corners |
| `controls-nNNNN.json` | Controls `K0`, `K1`, `K2`, `K4`, `K5`: 140 of 140 as expected on both routes |
| `standing-comparison-nNNNN.json` | The standing witnesses: receipt digests match, both routes accept (Route 1 only at 636), exact sides and exact gains |
| `standing-n0636-algebraic.json` | The algebraic standing witness at 636 on Route 1, its touching pairs, and the enclosed gain |
| `contraction-nNNNN.json` | `devtools.contraction_margin --no-routes` at 27 counts: `within_margin: false` at each |
| `identity-nNNNN.json` | `devtools.measure_identity` of each new packing against the standing one, 27 counts |
| `neighbours.json` | Holders and sources from the manifest; no neighbouring count moves |
| `summary.json` | One row per count, collected from the receipts above |
