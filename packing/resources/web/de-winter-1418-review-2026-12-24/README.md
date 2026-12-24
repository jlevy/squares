# Issue #1418, Upper Bounds at Seventeen Counts Between 342 and 975 (Stage 4 Verification, 24 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-24-de-winter-1418-upper-bounds-17-counts.md`](../../../../docs/project/reviews/review-2026-12-24-de-winter-1418-upper-bounds-17-counts.md).

Subject: the seventeen integer certificates and `Witness/v2` files of
`seventeen_packings_dec24/` in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/91e42d4063328cdf33bc66b3e1a76f2c9587a198/seventeen_packings_dec24)
at commit `91e42d4063328cdf33bc66b3e1a76f2c9587a198`, behind issue #1418. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source's files: each is pinned by byte length and SHA-256
in `out/custody.json`, and each witness and certificate again in `out/summary.json`.
`programs/issue-as-read.json` holds the issue as read, and `programs/subjects.json` the
path of each count's two files, the earlier certificates compared and the list of
lineage runs.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `57911d4784` | `frozen/plan-frozen-digests.txt` |
| The subjects, the extent program, the fractional-part program and the self-test receipt frozen before any program of the source was opened (none was opened afterwards either) | `991741a386` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `76b35d955f` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the findings and the deviations from the frozen plan. Two
programs joined the packet after the last freeze, with the review prose:
`r1418_review_tables.py` and `r1418_lineage_commands.py`. Neither measures anything.

## Programs

Reused in place and unchanged, each pinned in the digest files:

- `rub_run.py` of the
  [packet of the review of #1359 to #1372](../upper-bounds-1359-1372-review-2026-12-23/README.md)
  drives Route 1 (`sqpack.witness.exact_verify`, GMP, all pairs), Route 2 on both
  encodings, the five controls and the comparison with the standing witness.
- `rub_bookkeeping.py` of the same packet pins every extracted file, checks the
  `SHA256SUMS` listing and reads the manifest for holders and neighbouring counts.
- `r1318_exact.py` of the
  [#1318 packet](../de-winter-1318-review-2026-12-17/README.md) is the clean-room
  verifier of Route 2.
- `r1278_runmod.py` of the
  [#1278 packet](../de-winter-1278-review-2026-12-16/README.md) runs a `devtools` module
  under `python -I`.
- `r1395_parent.py` of the
  [#1395 packet](../de-winter-1395-review-2026-12-23/README.md) is the lineage
  measurement across counts. Binary64. It decides nothing.

Written for this review:

- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.
- `programs/r1418_extent.py` reads an integer certificate with `r1318_exact.py`'s parser
  and reports, in exact rationals, the least and greatest corner coordinate along each
  axis, the enclosing side of the layout as placed, and the stated side less that.
  Frozen before any source program was opened.
- `programs/r1418_fractions.py` lists the pairs of sides whose fractional parts agree
  within $10^{-6}$, over the new sides, the manifest's sides and the exact sides earlier
  packets recorded, and computes the coincidences the plan names exactly. Frozen before
  any source program was opened, then corrected in one condition of a reader when its
  first run stopped (SHA-256 `97c69c68…` as frozen, `7f736d99…` as run; both are in the
  digest files).
- `programs/r1418_parent_tilted.py` repeats the lineage measurement with
  `r1395_parent.py`'s own functions and reports every symmetry of the box, with the one
  under which the most tilted squares of the smaller packing are found. Written after
  the first lineage receipts were read, because the frozen program picks the symmetry
  with the most pairs of any kind. Binary64. It decides nothing.
- `programs/r1418_lineage_commands.py` prints the argument lists of the 73 lineage runs
  from `subjects.json` and the manifest.
- `programs/r1418_register_search.py` lists every stated `s(n) <= value` at the
  seventeen counts in `packing/campaign/result-requests.yaml` and
  `packing/frontier/results.yaml`.
- `programs/r1418_tables.py` writes `out/summary.json` and prints tables from the
  receipts; `programs/r1418_review_tables.py` prints the review's verdict, lineage and
  coincidence tables. Written after the frozen programs had started. They decide
  nothing.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$DW` the source extracted with `git archive`
from a clone made with `--no-checkout` (the folder, the root `LICENSE` and
`fourteen_packings_dec23/witnesses/n342.yaml`, `n461.yaml`, `n542.yaml` with
`fourteen_packings_dec23/certificates/n342.pin`, `n461.pin`, `n542.pin`), `$CU` the two
files `witnesses/n0461.yaml` and `certificates/n0461.pin` of
cubres/unit-square-certificates at `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6` extracted
the same way, `$STANDING` the files `n-NNNN.yaml` with `manifest.json` and
`_receipt.json` of `corpus/n-325-1024/witnesses/v1`, and `$COPY` byte-identical copies
of the witnesses as `new/n-NNNN.yaml`, `standing/n-NNNN.yaml`, `issue1395/n-0342.yaml`,
`issue1395/n-0461.yaml`, `issue1395/n-0542.yaml` and `issue1369/n-0461.yaml`, each
beside a copy of `packing/witnesses/witness.schema.yaml`:

```bash
X=../de-winter-1318-review-2026-12-17/programs
RUB=../upper-bounds-1359-1372-review-2026-12-23/programs
K=../de-winter-1278-review-2026-12-16/programs
L=../de-winter-1395-review-2026-12-23/programs
"$PY" -I "$X/r1318_exact.py" --selftest --json-out "$OUT/selftest.json"

"$PY" -I "$RUB/rub_run.py" --subjects programs/subjects.json --src-dw "$DW" --src-cu "$CU" \
  --standing-dir "$STANDING" --standing-110 packing/witnesses/known-best/n-110.yaml \
  --schema packing/witnesses/witness.schema.yaml --exact "$X" --work "$TMPDIR/mutants" \
  --out "$OUT" --counts 342

"$PY" -I "$RUB/rub_bookkeeping.py" programs/subjects.json "$DW" "$CU" "$STANDING" "$OUT"

"$PY" -I programs/r1418_extent.py "$X" 342 \
  "$DW/seventeen_packings_dec24/certificates/n342.pin" "$OUT/extent-n0342.json"

"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 342 \
  "standing=witness-center-basis:$COPY/standing/n-0342.yaml" \
  --against "issue1418=witness-center-basis:$COPY/new/n-0342.yaml" \
  --no-routes --out "$OUT/contraction-n0342.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 342 \
  "issue1418=witness-center-basis:$COPY/new/n-0342.yaml" \
  --no-routes --out "$OUT/contraction-own-n0342.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 342 \
  "issue1395=witness-center-basis:$COPY/issue1395/n-0342.yaml" \
  --against "issue1418=witness-center-basis:$COPY/new/n-0342.yaml" \
  --no-routes --out "$OUT/contraction-issue1395-n0342.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.measure_identity --n 342 \
  "issue1418=witness-center-basis:$COPY/new/n-0342.yaml" \
  "standing=witness-center-basis:$COPY/standing/n-0342.yaml" \
  "issue1395=witness-center-basis:$COPY/issue1395/n-0342.yaml" --out "$OUT/identity-n0342.json"

"$PY" -I programs/r1418_lineage_commands.py programs/subjects.json "$STANDING/manifest.json" \
  "$COPY" "$OUT" > "$TMPDIR/lineage.tsv"
while IFS=$'\t' read -r -a args; do
  "$PY" -I "$L/r1395_parent.py" "${args[@]}"
done < "$TMPDIR/lineage.tsv"
"$PY" -I programs/r1418_parent_tilted.py "$L" "$OUT/tilted-n0582-issue1418-n0736.json" \
  "issue1418-582=$COPY/new/n-0582.yaml" "issue1418-736=$COPY/new/n-0736.yaml"

"$PY" -I programs/r1418_fractions.py programs/subjects.json "$OUT" "$STANDING/manifest.json" \
  packing/resources/web "$OUT/fractions.json"
"$PY" -I programs/r1418_register_search.py programs/subjects.json "$OUT" \
  packing/campaign/result-requests.yaml packing/frontier/results.yaml \
  "$OUT/register-search.json"
"$PY" -I programs/r1418_tables.py programs/subjects.json "$OUT" "$STANDING/manifest.json" \
  "$DW/seventeen_packings_dec24/verification"
"$PY" -I programs/r1418_review_tables.py "$OUT" "$STANDING/manifest.json"
```

`rub_run.py`, `r1418_extent.py` and the measurement commands for 342 are repeated for
the other sixteen counts. Only 342 and 461 have an earlier certificate of #1395, and 461
also takes `issue1369=witness-center-basis:$COPY/issue1369/n-0461.yaml` in the same two
places. `r1395_parent.py` takes two labelled witness files in either order; with
`--grid M:SIDE` the first is replaced by the first `M` cells of the integer grid in a
box of that side. Three of the 73 lineage runs name the standing 493, an algebraic
witness the program refuses, and write no receipt. `r1418_parent_tilted.py` was run on
the two inputs of each of the 49 receipts that is not a grid calibration. Each
`out/parent-*.json` and `out/tilted-*.json` names its two inputs with their SHA-256. The
lane ran up to three processes at once and one while the machine's load was above 3.
Nothing of the source is run.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length and SHA-256 of the 85 extracted files of the source and of the two comparison files of #1369; the folder's `SHA256SUMS` matches 77 of 77 |
| `selftest.json` | 13 of 13 synthetic self-tests of the clean-room verifier pass |
| `route1-sqpack-nNNNN.json` | Route 1: valid over all pairs at seventeen counts, 0 touching pairs; the loader accepts each file as submitted |
| `route2-cleanroom-nNNNN.json` | Route 2 on both encodings: valid, 0 Method A/B disagreements, exact agreement with Route 1 on count, side, least wall clearance and least pair gap; the two encodings give the same corners |
| `controls-nNNNN.json` | Controls `K0`, `K1`, `K2`, `K4`, `K5`: 85 of 85 as expected on both routes |
| `standing-comparison-nNNNN.json` | The standing witnesses: receipt digests match, both routes accept, exact sides and exact gains |
| `extent-nNNNN.json` | Exact extent of each layout: the stated side is the enclosing side at the four counts with $D = 10^{92}$ and above it by $4.0 \times 10^{-20}$ to $8.6 \times 10^{-15}$ at the thirteen with $D = 10^{20}$ |
| `contraction-nNNNN.json` | `devtools.contraction_margin --no-routes`, standing witness against the new one: `within_margin: false` at seventeen counts |
| `contraction-own-nNNNN.json` | Each new certificate's own contraction margin: $6.1 \times 10^{-91}$ to $9.7 \times 10^{-91}$ at four counts, $4.5 \times 10^{-15}$ to $2.0 \times 10^{-13}$ at thirteen |
| `contraction-issue1395-n0342.json`, `contraction-issue1395-n0461.json` | The author's 342 and 461 certificates of #1395 against the new ones: `within_margin: false` |
| `contraction-issue1369-n0461.json` | The 461 certificate of #1369 against the new one: `within_margin: false` |
| `identity-nNNNN.json` | `devtools.measure_identity` of each new packing against the standing one, and at 342 and 461 against the earlier certificates |
| `parent-*.json` | The lineage measurement, 70 receipts: the new packing against the packing the issue's "Starts from" column names where it is held, against the standing witness of each named count, against the integer grid and against the standing witness of another count |
| `tilted-*.json` | The per-symmetry addition for the 49 of those that are not grid calibrations |
| `fractions.json` | Fractional parts: two pairs within $10^{-6}$ among 810 sides (582 and 736 of this issue; 794 and the 738 of #1362), and the exact differences |
| `register-search.json` | Stated sides at the seventeen counts in the two registers: 40, all above the new sides |
| `neighbours.json` | Holders and sources from the manifest; no neighbouring count moves |
| `summary.json` | One row per count, collected from the receipts above, with the checks of the issue's own table and the lineage rows |
