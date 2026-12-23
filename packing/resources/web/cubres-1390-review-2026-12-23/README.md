# Issue #1390, Upper Bounds at 603, 654, 707, 762 and 819 (Stage 4 Verification, 23 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-23-cubres-1390-upper-bounds-five-counts.md`](../../../../docs/project/reviews/review-2026-12-23-cubres-1390-upper-bounds-five-counts.md).

Subject: the five integer certificates and `Witness/v2` files of
`batches/2026-12-23-astra/` in
[cubres/unit-square-certificates](https://github.com/cubres/unit-square-certificates/tree/2142d6b4a4af13b909e199b91038d0f0ec356d8f)
at commit `2142d6b4a4af13b909e199b91038d0f0ec356d8f`, behind issue #1390. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source's files: each is pinned by byte length and SHA-256
in `out/custody.json`, and each witness and certificate again in `out/summary.json`.
`programs/issue-as-read.json` holds the issue as read, and `programs/subjects.json` the
path of each count's two files and of the two earlier certificates compared.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `cd4f77f96d` | `frozen/plan-frozen-digests.txt` |
| The subjects, the comparison-copy program and the self-test receipt frozen before any program of the source was opened (none was opened afterwards either) | `cc9ac0250d` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `89f833cbd7` | `frozen/findings-frozen-digests.txt` |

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
- `programs/r1390_derive.py` writes the copy of #1278's 707 witness that the two
  measuring tools read: the source document with the #1278 review's claim block added
  and nothing else changed. Frozen before any source program was opened. It decides
  nothing.
- `programs/r1390_tables.py` writes `out/summary.json` and prints the review's tables
  from the receipts. Written after the frozen programs had run. It decides nothing.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$CU` the source extracted with `git archive`
from a clone made with `--no-checkout`, `$DW` the two files
`pinwheels_dec16/witnesses/n0707.yaml` and `pinwheels_dec16/certificates/n707.pin` of
JoostdeWinter/square-packing at `4d837b7774be62fbf86707f1e17df99a9ce4fee7` extracted the
same way, `$STANDING` the five files `n-NNNN.yaml` with `manifest.json` and
`_receipt.json` of `corpus/n-325-1024/witnesses/v1`, and `$COPY` byte-identical copies
of the witnesses as `new/n-NNNN.yaml`, `standing/n-NNNN.yaml`, `issue1369/n-0762.yaml`
(the source's root `witnesses/n0762.yaml`) and `issue1278/n-0707.yaml` (the derived
copy), each beside a copy of `packing/witnesses/witness.schema.yaml`:

```bash
X=../de-winter-1318-review-2026-12-17/programs
RUB=../upper-bounds-1359-1372-review-2026-12-23/programs
K=../de-winter-1278-review-2026-12-16/programs
"$PY" -I "$X/r1318_exact.py" --selftest --json-out "$OUT/selftest.json"
"$PY" -I programs/r1390_derive.py "$DW/pinwheels_dec16/witnesses/n0707.yaml" \
  "$COPY/issue1278/n-0707.yaml" "$OUT/derived-n0707-issue1278.json"

"$PY" -I "$RUB/rub_run.py" --subjects programs/subjects.json --src-dw "$DW" --src-cu "$CU" \
  --standing-dir "$STANDING" --standing-110 packing/witnesses/known-best/n-110.yaml \
  --schema packing/witnesses/witness.schema.yaml --exact "$X" --work "$TMPDIR/mutants" \
  --out "$OUT" --counts 603

"$PY" -I "$RUB/rub_bookkeeping.py" programs/subjects.json "$DW" "$CU" "$STANDING" "$OUT"

"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 603 \
  "standing=witness-center-basis:$COPY/standing/n-0603.yaml" \
  --against "issue1390=witness-center-basis:$COPY/new/n-0603.yaml" \
  --no-routes --out "$OUT/contraction-n0603.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 603 \
  "issue1390=witness-center-basis:$COPY/new/n-0603.yaml" \
  --no-routes --out "$OUT/contraction-own-n0603.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.measure_identity --n 603 \
  "issue1390=witness-center-basis:$COPY/new/n-0603.yaml" \
  "standing=witness-center-basis:$COPY/standing/n-0603.yaml" --out "$OUT/identity-n0603.json"

"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 762 \
  "issue1369=witness-center-basis:$COPY/issue1369/n-0762.yaml" \
  --against "issue1390=witness-center-basis:$COPY/new/n-0762.yaml" \
  --no-routes --out "$OUT/contraction-issue1369-n0762.json"
"$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n 707 \
  "issue1278=witness-center-basis:$COPY/issue1278/n-0707.yaml" \
  --against "issue1390=witness-center-basis:$COPY/new/n-0707.yaml" \
  --no-routes --out "$OUT/contraction-issue1278-n0707.json"

"$PY" -I programs/r1390_tables.py programs/subjects.json "$OUT" "$STANDING/manifest.json" \
  "$CU/batches/2026-12-23-astra/logs"
```

`rub_run.py` and the three measurement commands for 603 are repeated for 654, 707, 762
and 819. At 762 and 707 `measure_identity` takes the earlier certificate as a third
argument, `issue1369=witness-center-basis:$COPY/issue1369/n-0762.yaml` or
`issue1278=witness-center-basis:$COPY/issue1278/n-0707.yaml`. The lane ran one process
at a time. Nothing of the source is run.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length and SHA-256 of the 74 extracted files of the source and of the two comparison files of #1278; the root `SHA256SUMS` matches 73 of 73 |
| `selftest.json` | 13 of 13 synthetic self-tests of the clean-room verifier pass |
| `derived-n0707-issue1278.json` | The copy of #1278's 707 witness equals its source apart from the added claim block, and has the digest the #1278 review pinned |
| `route1-sqpack-nNNNN.json` | Route 1: valid over all pairs at five counts, 0 touching pairs; the loader accepts each file as submitted |
| `route2-cleanroom-nNNNN.json` | Route 2 on both encodings: valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap; the two encodings give the same corners |
| `controls-nNNNN.json` | Controls `K0`, `K1`, `K2`, `K4`, `K5`: 25 of 25 as expected on both routes |
| `standing-comparison-nNNNN.json` | The standing witnesses: receipt digests match, both routes accept, exact sides and exact gains |
| `contraction-nNNNN.json` | `devtools.contraction_margin --no-routes`, standing witness against the new one: `within_margin: false` at five counts |
| `contraction-own-nNNNN.json` | Each new certificate's own contraction margin, $2.4 \times 10^{-12}$ to $2.7 \times 10^{-12}$ |
| `contraction-issue1369-n0762.json` | The 762 certificate of #1369 against the new one: `within_margin: false` |
| `contraction-issue1278-n0707.json` | The latest 707 certificate of #1278 against the new one: `within_margin: false` |
| `identity-nNNNN.json` | `devtools.measure_identity` of each new packing against the standing one, and at 762 and 707 against the earlier certificate |
| `neighbours.json` | Holders and sources from the manifest; no neighbouring count moves |
| `summary.json` | One row per count, collected from the receipts above, with the checks of the issue's own table |
