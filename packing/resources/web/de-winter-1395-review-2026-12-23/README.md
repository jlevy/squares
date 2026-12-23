# Issue #1395, Upper Bounds at Fourteen Counts Between 342 and 999 (Stage 4 Verification, 23 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-23-de-winter-1395-upper-bounds-14-counts.md`](../../../../docs/project/reviews/review-2026-12-23-de-winter-1395-upper-bounds-14-counts.md).

Subject: the fourteen integer certificates and `Witness/v2` files of
`fourteen_packings_dec23/` in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/8ae6f7c627e5500e59639b306dc732707f4129f7/fourteen_packings_dec23)
at commit `8ae6f7c627e5500e59639b306dc732707f4129f7`, behind issue #1395. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source's files: each is pinned by byte length and SHA-256
in `out/custody.json`, and each witness and certificate again in `out/summary.json`.
`programs/issue-as-read.json` holds the issue as read, and `programs/subjects.json` the
path of each count's two files and of the earlier certificates compared.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `9104fcd576` | `frozen/plan-frozen-digests.txt` |
| The subjects, the comparison-copy program, the lineage program and the self-test receipt frozen before any program of the source was opened (none was opened afterwards either) | `34e7f82b01` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `03a6b434d4` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the findings and the deviations from the frozen plan.

## Programs

Reused in place and unchanged, each pinned in all three digest files:

- `rub_run.py` of the
  [packet of this morning's review](../upper-bounds-1359-1372-review-2026-12-23/README.md)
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

Written for this review:

- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.
- `programs/r1395_derive.py` writes the copies of #1278's 556 and 999 witnesses that the
  measuring tools read: the source document with the #1278 review's claim block added
  and nothing else changed. Frozen before any source program was opened. It decides
  nothing.
- `programs/r1395_parent.py` is the lineage measurement across counts that the plan
  defines: how many squares of the packing of fewer squares have a counterpart in the
  packing of more squares, under a symmetry of the box and a shift per square along each
  axis. Binary64, standard library and PyYAML. Frozen before any source program was
  opened. It decides nothing.
- `programs/r1395_tables.py` writes `out/summary.json` and prints the review's tables
  from the receipts. Written after the frozen programs had started. It decides nothing.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$DW` the source extracted with `git archive`
from a clone made with `--no-checkout` (the folder, the root `LICENSE` and
`pinwheels_dec16/witnesses/n0556.yaml`, `n0999.yaml` and
`pinwheels_dec16/certificates/n556.pin`, `n999.pin`), `$CU` the two files
`witnesses/n0461.yaml` and `certificates/n0461.pin` of cubres/unit-square-certificates
at `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6` extracted the same way, `$STANDING` the
files `n-NNNN.yaml` with `manifest.json` and `_receipt.json` of
`corpus/n-325-1024/witnesses/v1`, and `$COPY` byte-identical copies of the witnesses as
`new/n-NNNN.yaml`, `standing/n-NNNN.yaml`, `issue1369/n-0461.yaml` and
`issue1278/n-0999.yaml` (the derived copy), each beside a copy of
`packing/witnesses/witness.schema.yaml`:

```bash
X=../de-winter-1318-review-2026-12-17/programs
RUB=../upper-bounds-1359-1372-review-2026-12-23/programs
K=../de-winter-1278-review-2026-12-16/programs
"$PY" -I "$X/r1318_exact.py" --selftest --json-out "$OUT/selftest.json"
"$PY" -I programs/r1395_derive.py 999 "$DW/pinwheels_dec16/witnesses/n0999.yaml" \
  "$COPY/issue1278/n-0999.yaml" "$OUT/derived-n0999-issue1278.json"

"$PY" -I "$RUB/rub_run.py" --subjects programs/subjects.json --src-dw "$DW" --src-cu "$CU" \
  --standing-dir "$STANDING" --standing-110 packing/witnesses/known-best/n-110.yaml \
  --schema packing/witnesses/witness.schema.yaml --exact "$X" --work "$TMPDIR/mutants" \
  --out "$OUT" --counts 342

"$PY" -I "$RUB/rub_bookkeeping.py" programs/subjects.json "$DW" "$CU" "$STANDING" "$OUT"

"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 342 \
  "standing=witness-center-basis:$COPY/standing/n-0342.yaml" \
  --against "issue1395=witness-center-basis:$COPY/new/n-0342.yaml" \
  --no-routes --out "$OUT/contraction-n0342.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 342 \
  "issue1395=witness-center-basis:$COPY/new/n-0342.yaml" \
  --no-routes --out "$OUT/contraction-own-n0342.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.measure_identity --n 342 \
  "issue1395=witness-center-basis:$COPY/new/n-0342.yaml" \
  "standing=witness-center-basis:$COPY/standing/n-0342.yaml" --out "$OUT/identity-n0342.json"

"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 461 \
  "issue1369=witness-center-basis:$COPY/issue1369/n-0461.yaml" \
  --against "issue1395=witness-center-basis:$COPY/new/n-0461.yaml" \
  --no-routes --out "$OUT/contraction-issue1369-n0461.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 999 \
  "issue1278=witness-center-basis:$COPY/issue1278/n-0999.yaml" \
  --against "issue1395=witness-center-basis:$COPY/new/n-0999.yaml" \
  --no-routes --out "$OUT/contraction-issue1278-n0999.json"

"$PY" -I programs/r1395_parent.py --out "$OUT/parent-n0605-issue1278-n0556.json" \
  "issue1395-605=$COPY/new/n-0605.yaml" \
  "issue1278-556=$DW/pinwheels_dec16/witnesses/n0556.yaml"
"$PY" -I programs/r1395_parent.py --out "$OUT/parent-n0868-grid-n0810.json" \
  --grid 810:28.895495971462317 "x=$COPY/new/n-0868.yaml" \
  "issue1395-868=$COPY/new/n-0868.yaml"

"$PY" -I programs/r1395_tables.py programs/subjects.json "$OUT" "$STANDING/manifest.json" \
  "$DW/fourteen_packings_dec23/verification"
```

`rub_run.py` and the three measurement commands for 342 are repeated for the other
thirteen counts. At 461 and 999 `measure_identity` takes the earlier certificate as a
third argument, `issue1369=witness-center-basis:$COPY/issue1369/n-0461.yaml` or
`issue1278=witness-center-basis:$COPY/issue1278/n-0999.yaml`. `r1395_parent.py` takes
two labelled witness files in either order; with `--grid M:SIDE` the first is replaced
by the first `M` cells of the integer grid in a box of that side, the side of the
packing the grid stands in for. Each `out/parent-*.json` names its two inputs with their
SHA-256. The lane ran one process at a time. Nothing of the source is run.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length and SHA-256 of the 72 extracted files of the source and of the two comparison files of #1369; the folder's `SHA256SUMS` matches 66 of 66 |
| `selftest.json` | 13 of 13 synthetic self-tests of the clean-room verifier pass |
| `derived-n0556-issue1278.json`, `derived-n0999-issue1278.json` | Each copy of a #1278 witness equals its source apart from the added claim block, and has the digest the #1278 review pinned |
| `route1-sqpack-nNNNN.json` | Route 1: valid over all pairs at fourteen counts, 0 touching pairs; the loader accepts each file as submitted |
| `route2-cleanroom-nNNNN.json` | Route 2 on both encodings: valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap; the two encodings give the same corners |
| `controls-nNNNN.json` | Controls `K0`, `K1`, `K2`, `K4`, `K5`: 70 of 70 as expected on both routes |
| `standing-comparison-nNNNN.json` | The standing witnesses: receipt digests match, both routes accept, exact sides and exact gains |
| `contraction-nNNNN.json` | `devtools.contraction_margin --no-routes`, standing witness against the new one: `within_margin: false` at fourteen counts |
| `contraction-own-nNNNN.json` | Each new certificate's own contraction margin, $6.3 \times 10^{-79}$ to $8.5 \times 10^{-54}$ |
| `contraction-issue1369-n0461.json` | The 461 certificate of #1369 against the new one: `within_margin: false` |
| `contraction-issue1278-n0999.json` | The latest 999 certificate of #1278 against the new one: `within_margin: false` |
| `identity-nNNNN.json` | `devtools.measure_identity` of each new packing against the standing one, and at 461 and 999 against the earlier certificate |
| `parent-*.json` | The lineage measurement, 50 runs: the new packing against the packing the issue's "Starts from" column names where it is held, against the standing witness of each named count, against the integer grid and against the standing witness of another named count |
| `neighbours.json` | Holders and sources from the manifest; no neighbouring count moves |
| `summary.json` | One row per count, collected from the receipts above, with the checks of the issue's own table and the lineage rows |
