# Ender Bailey’s Packing of 72 (Issue #1467), Stage 4 Verification of 27 December 2026

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-27-bailey-1467-n72-upper.md`](../../../../docs/project/reviews/review-2026-12-27-bailey-1467-n72-upper.md)
(lane `lane-v-1227`, bead `think-ej2q`).

Subject: `n072/n072.cert.json` and `n072/n072_witness.yaml` of
[ender-bailey/square-packing-results](https://github.com/ender-bailey/square-packing-results/tree/50b18cdae2e1aac9221c0ec362d213eafeb172c5)
at commit `50b18cdae2e1aac9221c0ec362d213eafeb172c5` (MIT), as the import packet
[`bailey-1467-n72-upper-2026-12-26`](../bailey-1467-n72-upper-2026-12-26/README.md)
retains them. This packet keeps none of the source’s files, and under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
none of the three copies the driver writes; `out/copies.json` pins each by SHA-256.
`programs/issue-as-read.json` holds the issue, its four comments and its events as read
at 02:41:05Z on 27 December.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any route ran | `00320377eb` | `frozen/plan-frozen-digests.txt` |
| The driver and the measurement script frozen before either ran | `88a8e789b6` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose, and before the import lane’s replay or the register entry was read | `ee6f50b5ab` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the verdict, the numbers, the findings and the deviations.
`programs/plan.md` records two breaches of blindness before the first freeze.

## Programs

- `programs/v1467_run.py` reads the certificate with `json` and `Fraction`, writes it as
  a pin, and decides the pin, the witness as submitted, an admitted copy of the witness
  and a centre-basis copy on both routes; it also checks custody, decides the house
  witness and runs nine controls. It imports, unchanged and in place, `r1318_exact.py` of
  the [#1318 packet](../de-winter-1318-review-2026-12-17/README.md) (Route 2) and
  `rub_run.py` of the
  [23 December packet](../upper-bounds-1359-1372-review-2026-12-23/README.md) (Route 1,
  the agreement test and five controls).
- `programs/v1467_measure.sh` runs the self-test, the third route
  (`devtools.check_rational_witness_independent`), `devtools.contraction_margin`,
  `devtools.measure_identity`, and the cross-count programs `r1395_parent.py` and
  `r1418_parent_tilted.py` of the
  [23 December #1395 packet](../de-winter-1395-review-2026-12-23/README.md) and the
  [24 December #1418 packet](../de-winter-1418-review-2026-12-24/README.md), unchanged.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.

## How to Run

From `packing/`, with `$PY` as the absolute path of `packing/.venv/bin/python3`, `$WORK`
an empty scratch directory and `P=resources/web`:

```bash
K=$P/bailey-1467-review-2026-12-27
"$PY" -I $K/programs/v1467_run.py --source $P/bailey-1467-n72-upper-2026-12-26/source \
  --manifest $P/bailey-1467-n72-upper-2026-12-26/acquisition/upstream-subtree.sha256 \
  --standing witnesses/known-best/n-072.yaml --schema witnesses/witness.schema.yaml \
  --exact $P/de-winter-1318-review-2026-12-17/programs \
  --precedent $P/upper-bounds-1359-1372-review-2026-12-23/programs --work "$WORK" --out $K/out
PY="$PY" WORK="$WORK" OUT=$K/out bash $K/programs/v1467_measure.sh
```

Nothing of the source is run.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | The ten retained source files match the import packet’s subtree manifest |
| `certificate-read.json` | The certificate as read: count, side, least common denominator $2.5 \times 10^{79}$, 39 squares with $t = 0$, the pin’s digest |
| `copies.json` | The pin, the admitted witness (three named changes, corner strings unchanged) and the centre-basis copy, by SHA-256 |
| `route1-sqpack-n0072.json` | Route 1: the witness as submitted refused by the loader (no `claim`, id 0); the admitted copy and the centre-basis copy valid over 2,556 pairs |
| `route2-cleanroom-n0072.json` | Route 2: the pin, the admitted copy and the centre-basis copy valid; the witness as submitted refused for its ids alone |
| `agreement-n0072.json` | Exact agreement on side, least wall clearance and least pair gap; same corners in file order; the 12-place ceiling; $9 - S$ |
| `standing-comparison-n0072.json` | `W-known-best-n072` on both routes, 239 touching pairs, and the exact gain |
| `controls-n0072.json` | Nine controls, nine as expected on both routes |
| `selftest.json`, `selftest.txt` | 13 of 13 self-tests of the clean-room verifier |
| `route3-independent-*.txt` | The independent checker: `VERIFIED` on the file as submitted, `VERIFICATION FAILED` on the $10^{-60}$ pair control |
| `contraction-n0072.json`, `contraction-own-n0072.json` | Option D against the house grid, `within_margin: false`; the certificate’s own margin $6.281 \times 10^{-40}$ |
| `identity-n0072-grid.json`, `identity-n0072-T338.txt` | Identity against the grid; the tool’s refusal for `T-338`’s 90, a different count |
| `lineage-*.json` | Lineage inside `T-338`’s 90, with the grid calibration |

Each `.txt` beside a JSON receipt is that step’s console output and exit status.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
