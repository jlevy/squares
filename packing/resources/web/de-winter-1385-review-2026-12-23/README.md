# Review Packet: De Winter's Exact Sides at 30 Counts (Issue 1385)

The programs, digests and receipts of the stage 4 review lane r1385, 23 December 2026.
The review is
`docs/project/reviews/review-2026-12-23-de-winter-1385-exact-sides-30-counts.md`.

## Subject

jlevy/squares issue 1385 (Joost de Winter, 2026-12-23T12:08:44Z), with
`attachments/exact-sides-30.zip` of JoostdeWinter/square-packing at commit
`f6ec49eba0703723670319d6638c524e2d33e554`: git blob
`2b4aa960ae1a0f9305ca24ed292aa4fb03856d43`, 3,201,036 bytes, SHA-256
`adeb0fed762b70f1116187611df4e6ce9267aa89791064979a03ade65c8cb643`.

The archive is not retained here. `acquisition/` holds the issue as read, the upstream
`attachments/SHA256SUMS`, the archive's own `SHA256SUMS` (102 lines, all of which
checked) and its `sides.csv`.

## Order of Work

1. `frozen/plan-frozen-digests.txt`: the plan, the controls and the rebuild programs,
   pushed before the source was cloned.
2. `frozen/checker-frozen-digests.txt`: the same files with the adapters for the
   source's data, pushed after its notes and data were read and before any of its
   programs was opened. `programs/checker-freeze-notes.md` says what was read between
   the two freezes.
3. `receipts/`: every receipt, made after the second freeze.
4. `frozen/findings.txt` and `frozen/findings-frozen-digests.txt`: the findings and the
   digests of the receipts, before the review was written.

`programs/r1385_review_table.py` was written after the second freeze. It formats the
receipts into the review's two tables (`receipts/table.md`) and decides nothing.

## Programs

All run under the project interpreter with `-I`, one core.

| File | Role |
| --- | --- |
| `plan.md` | The frozen plan |
| `issue-1385-table.json` | The issue's table, as read |
| `r1385_witness.py`, `r1385_system.py` | Witness reader; the polynomial contact model |
| `r1385_fixed.py`, `r1385_krawczyk.py` | Outward-rounded scaled integers; the Krawczyk test |
| `r1385_rebuild.py` | The rebuild: contacts, uniqueness, enclosure, feasibility, multipliers |
| `r1385_controls.py` | Controls K1 to K5 |
| `r1385_tally.py`, `run-rebuild.sh`, `options.txt` | The sweep over the house witnesses |
| `r1385_source.py`, `run-source.sh` | The adapters for the source's data, and their sweep |
| `r1385_coverage.py` | The audit of the counts below 325 |

## Receipts

| Path | Content |
| --- | --- |
| `receipts/rebuild/` | One receipt per row from the house witness; `tally.txt` summarises them |
| `receipts/controls.json` | Controls K1 to K5 |
| `receipts/source/system-*.json` | The source's equations in its stated box, the formula, the multipliers |
| `receipts/source/coords-*.json` | The source's configuration against the house, and the rebuild from it |
| `receipts/source/pins-house-*.json` | Derivatives of the side with respect to held coordinates, five houses |
| `receipts/coverage.json`, `coverage.txt` | The coverage audit |
| `receipts/source-replay/` | Output of the source's `check.py`, `check.py --reject` and `second_check.py` |
| `receipts/cpu-times.txt` | CPU and wall time of the three sweeps |

The per-row state files (the enclosure centres, 6.3 MB) are not retained; the sweeps
write them again.

## Reproducing

From `packing/`, with ARCHIVE the unpacked `exact-sides-30` folder and PRIOR the
witness of T-174 at 110, which is `packing/witnesses/known-best/n-110.yaml` as it stood
before T-460 was adopted (SHA-256
`1cfa23c2b33ca01c2335fd519c82acd8ca420b0bf13295e24a067775466b1cf9`):

```bash
K=resources/web/de-winter-1385-review-2026-12-23
PY=$PWD/.venv/bin/python3
$K/programs/run-rebuild.sh $PY $K/programs witnesses/known-best PRIOR OUT/rebuild
$PY -I $K/programs/r1385_controls.py witnesses/known-best frontier/exact-side-register.json --out OUT/controls.json
$K/programs/run-source.sh $PY $K/programs ARCHIVE witnesses/known-best PRIOR OUT/source
$PY -I $K/programs/r1385_coverage.py . $K/programs/issue-1385-table.json --out OUT/coverage.json
$PY -I $K/programs/r1385_review_table.py OUT
```

The house witnesses were read at `main` commit `43b63f0872`.
