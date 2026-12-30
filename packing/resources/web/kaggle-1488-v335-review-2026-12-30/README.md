# Exact Checks of Version 335's Packings at 19 Counts for Issue #1488 (30 December 2026)

First-party receipts for Joost de Winter's comment of 29 December 2026 on
[jlevy/squares#1488](https://github.com/jlevy/squares/issues/1488#issuecomment-8203103345),
which points to version 335 of goodpjw2008's Kaggle dataset for shorter sides at 19
counts and asks no credit.
This is a check, not a registration: whether the packings are registered, their credit
and their adoption are the owner's (`think-pu2m`, `think-m4ot`), as for the version 330
packing at 818 in the
[29 December packet](../kaggle-1488-review-2026-12-29/README.md#the-818-packing-of-29-december).
Of the source, only four of `per_n.csv`'s columns at the 19 counts are retained:
`credit`, `origin`, `improved_here` and `L_ours`, 26,951 bytes of cells copied into
`out/summary.json` for the credit.
CC BY 4.0 allows the copy with the attribution given below, and so little text is not the
bulk data that OR-18 keeps out of Git.
Nothing else of either file is retained: both are pinned by SHA-256 below.

## Sources

| Source | Version | File read | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| goodpjw2008, [Squares in Squares Union and Register Packings](https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/335) | 335, created 2026-12-29T17:24:46Z | `submission.csv` | 26,342,855 | `759d5905428f72042486d0e31bb60d90c33b9e1e8964bf38f34e0625c2460944` |
| the same | 335 | `per_n.csv`, for its credit columns | 387,162 | `9433f0d52a68d6be25e09810442ff5719d19180a4c27410eb02e0d041f9953b0` |

The `submission.csv` digest is the one the comment gives.
Both files were fetched on 30 December 2026 at 02:34:43Z from
`https://api.kaggle.com/v1/datasets/download/goodpjw2008/squares-in-squares-union-register-packings/<file>?datasetVersionNumber=335`,
the address form of the 29 December packet, each into a new empty directory, and read
as data.
The dataset's Kaggle metadata, read at 02:34:34Z, gives CC BY 4.0, version 335's
creation time above, and version 336 as the latest; the version the comment names is
the pin.

The published partition's witness manifest, `corpus/n-325-1024/witnesses/v1`, was
fetched again at 02:39:20Z for the comparison below; its SHA-256 is
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, the one the
29 December packet records.

## Credit, as the Source States It

- **goodpjw2008's dataset** says its `per_n.csv` gives, for each count, the file each
  packing was taken from (`credit`), the author whose file had the layout first
  (`origin`) and whether it was improved there (`improved_here`).
  `out/summary.json` copies those three columns, with `L_ours`, at the 19 counts.
  At 18 of them `improved_here` is 1; at 877 it is 0, with jazivxt as `origin`.
- **The comment** asks no credit and says `per_n.csv` names the authors for each count.
  It says that the comparison and an exact rational version of each packing were made
  by one AI model and checked by another with a separate exact program; it names both,
  and this record does not repeat them.
  None of that program's output was read here.

The wording of each count's credit is open for the owner on `think-pu2m`.

## What Was Run

[`programs/check_v335.py`](programs/check_v335.py) takes the rows whose `n` is the count
from the pinned file, as the 29 December packet's drivers do, and reads them by
`devtools.upper_bound_reports.kaggle_csv`, the adapter T-581 used: binary64 centres and
radian angles, rational rotations from outward half-angle tangents, the minimum corner
translated to zero, and the exact larger span as the side.
Each job it is given is then decided by `devtools.evand_arrangement_reports.run_case` on
both maintained exact routes, `sqpack.witness.exact_verify` with the GMP backend and
`devtools.check_rational_witness_independent`.
It is run from `packing/` with the project interpreter and `-I`:

```bash
.venv/bin/python -I resources/web/kaggle-1488-v335-review-2026-12-30/programs/check_v335.py \
  SUBMISSION_CSV N [positive duplicate-square-overlap square-translated-outside-container]
```

With no job it prints the reading alone.
It prints one JSON line for the reading and one per job; `out/runs/n<N>.jsonl` holds what
it printed for each count.
[`programs/summarize.py`](programs/summarize.py) collects them into `out/summary.json`
with the credit columns, and sets each side beside what the record holds at its count:
the upper bounds `frontier/results.yaml` registers there, the partition's witness (below
325, the case's verified house), and the dated upper-bound rows of
`frontier/source-coverage.yaml`.
It is run from `packing/` the same way:

```bash
.venv/bin/python -I resources/web/kaggle-1488-v335-review-2026-12-30/programs/summarize.py \
  resources/web/kaggle-1488-v335-review-2026-12-30/out/runs PER_N_CSV MANIFEST_JSON \
  resources/web/kaggle-1488-v335-review-2026-12-30/out/summary.json
```

Both programs adapt the 29 December packet's drivers; `think-x9tw` tracks one maintained
`devtools` command to replace the packets' copied check programs.

## Results

- **All 19 counts were read**, each count's rows being exactly the count's contiguous
  lines of the file, from lines 45755 to 46057 at 303 to lines 489557 to 490546 at 990.
- **The 12-place ceiling of the exact side equals the comment's at 13 counts.** At 303,
  754, 851, 856, 909 and 962 it is one unit in the twelfth place below the comment's,
  and at no count above it.
- **Five counts were decided, within a cap of about 30 CPU-minutes**: 303, 366, 627, 730
  and 754, the five smallest.
  Each is accepted on both routes, with no failure, and its duplicate-square and
  outside-container controls are refused on both.
  The 15 jobs took 1,575.1 CPU-seconds, 858,765 pairs being decided in the five
  positives.
- **The other 14 were not run**: 785, 786, 809, 842, 851, 856, 874, 877, 901, 909, 917,
  962, 966 and 990.
  At the same rate, their 42 jobs would take about 9,990 CPU-seconds more, and their
  positives alone about 3,330.

| n | Exact side, rounded up | Comment's | Routes | Controls |
| ---: | ---: | ---: | --- | --- |
| 303 | 17.899304964224 | 17.899304964225 | both accept | both refused |
| 366 | 19.643730928464 | 19.643730928464 | both accept | both refused |
| 627 | 25.532098899412 | 25.532098899412 | both accept | both refused |
| 730 | 27.501241386187 | 27.501241386187 | both accept | both refused |
| 754 | 27.898801969137 | 27.898801969138 | both accept | both refused |
| 785 | 28.501241386187 | 28.501241386187 | not run | not run |
| 786 | 28.520440978248 | 28.520440978248 | not run | not run |
| 809 | 28.882632721709 | 28.882632721709 | not run | not run |
| 842 | 29.501241386187 | 29.501241386187 | not run | not run |
| 851 | 29.662829970580 | 29.662829970581 | not run | not run |
| 856 | 29.741580171975 | 29.741580171976 | not run | not run |
| 874 | 29.967930912789 | 29.967930912789 | not run | not run |
| 877 | 29.998440803982 | 29.998440803982 | not run | not run |
| 901 | 30.501241388211 | 30.501241388211 | not run | not run |
| 909 | 30.634150925374 | 30.634150925375 | not run | not run |
| 917 | 30.755097990626 | 30.755097990626 | not run | not run |
| 962 | 31.490969260587 | 31.490969260588 | not run | not run |
| 966 | 31.562497134379 | 31.562497134379 | not run | not run |
| 990 | 31.888642187194 | 31.888642187194 | not run | not run |

## Against the Record

Every exact side is below what the record holds at its count.
The margins below are the record's side less the exact side, to nine places.

| n | Least registered | By | Partition's witness | By |
| ---: | --- | ---: | --- | ---: |
| 303 | T-401, 17.901789273154 | 0.002484309 | below 325: the house is T-401's | |
| 366 | T-581, 19.643970812864 | 0.000239884 | GeiserX, 19.645802047949 | 0.002071119 |
| 627 | T-581, 25.533038239619 | 0.000939340 | avazaku, 25.534711007128 | 0.002612108 |
| 730 | none | | avazaku, 27.512390874153 | 0.011149488 |
| 754 | none | | avazaku, 27.900091455799 | 0.001289487 |
| 785 | none | | prvsiyan, 28.509256673262 | 0.008015287 |
| 786 | T-581, 28.520824790727 | 0.000383812 | areebbb, 28.525116956005 | 0.004675978 |
| 809 | none | | avazaku, 28.883465437429 | 0.000832716 |
| 842 | T-581, 29.502132933725 | 0.000891548 | avazaku, 29.503667623618 | 0.002426237 |
| 851 | none | | malyshevdanil, 29.663155012772 | 0.000325042 |
| 856 | none | | GeiserX, 29.744187378274 | 0.002607206 |
| 874 | none | | avazaku, 29.970818541908 | 0.002887629 |
| 877 | T-601, 29.998865135044 | 0.000424331 | the integer grid, 30 | 0.001559196 |
| 901 | T-581, 30.502132933725 | 0.000891546 | avazaku, 30.503667604093 | 0.002426216 |
| 909 | none | | areebbb, 30.636480958824 | 0.002330033 |
| 917 | none | | areebbb, 30.755872655711 | 0.000774665 |
| 962 | T-582, 31.491423560192 | 0.000454300 | avazaku, 31.503667616020 | 0.012698355 |
| 966 | T-569, 31.562661445573 | 0.000164311 | GeiserX, 31.566352424938 | 0.003855291 |
| 990 | T-582, 31.888759544718 | 0.000117358 | areebbb, 31.889084860464 | 0.000442673 |

Every registered result named above is at V3/C3.
At 303 the least registered bound is T-401, the case's verified house.
The dated upper-bound rows of `frontier/source-coverage.yaml` lie above the partition's
witness at every count that has them.

Where the comment's earlier side comes from #1279 (730, 754, 785, 809, 851, 874 and 917)
or #1422 (909), the record holds no side of that issue at the count: #1279 states none
in its body, and #1422 states one only at 738.
Both are open pointers, queued on `think-224f` and `think-dil7`.
At 877 and 966 the comment's #1362 and #1455 sides are T-601's and T-569's.
At 303 and 856 its SquareMath sides are T-401's and the partition's witness.

`per_n.csv` gives a per-puzzle leaderboard side (`L_lb`) below `L_ours` at 16 of the 19
counts, all but 366, 909 and 917, as the comment's "at least 16" says; those sides have
no coordinates in the dataset and are not checked here.

## Files

| File | What it is |
| --- | --- |
| `programs/check_v335.py` | the driver, as run |
| `programs/summarize.py` | writes `out/summary.json` from the runs, the credit columns and the record |
| `out/runs/n<N>.jsonl` | each count's reading and, at the five decided counts, its job lines |
| `out/summary.json` | per count: rows' lines and digest, ceiling, both routes, controls, the record's sides, credit columns |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
