# Exact Decisions of 23 Public Kaggle Packings for Issue #1488 (29 December 2026)

First-party receipts for
[jlevy/squares#1488](https://github.com/jlevy/squares/issues/1488), in which Joost de
Winter points to 23 public Kaggle packings by other people and asks no credit.
They support [T-581](../../../frontier/RESULTS.md) (17 counts) and
[T-582](../../../frontier/RESULTS.md) (6 counts).
Of the sources, only four of goodpjw2008's `per_n.csv` columns at the 17 counts are
retained: `credit`, `origin`, `improved_here` and `L_ours`, 20,567 bytes of cells copied
into `out/summary.json` for the credit.
CC BY 4.0 allows the copy with the attribution given below, and so little text is not the
bulk data that OR-18 keeps out of Git.
Nothing else of either source is retained: the files are pinned by SHA-256 below, and
the record cites them at their versioned dataset addresses.

## Sources

| Source | Version | File read | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| goodpjw2008, [Squares in Squares Union and Register Packings](https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/324) | 324, created 2026-12-28T19:37:01Z | `submission.csv` | 26,330,813 | `f01699f1b71962e81e65654bffd00739bd8802aa9029ece72204a956a4d65c69` |
| the same | 324 | `per_n.csv`, for its credit columns | 376,389 | `a2f84f48f3ea9b3abcbe8097bc1449dcfe4a65fc9b15382a7fa0cf957c4f4701` |
| Emanuele Miranda, [Squares in Squares: Verified Packings](https://www.kaggle.com/datasets/emanuelemiranda/squares-in-squares-verified-packings/versions/4) | 4, created 2026-12-28T18:17:29Z | the version's zip | 574,250 | `16292dfb6e94abe1bbd02f3558b207c71c6415927d3dd47e0d8a18dc9133f2e6` |
| the same | 4 | `packings.csv` in the zip | 1,764,074 | `56044decc8e8a26d8a384b17a7ef3d9e545167368abd861d66c7322f0ac6640b` |

Both datasets are under CC BY 4.0 by their Kaggle metadata.
They were fetched on 29 December 2026 between 02:10:21Z and 02:11:48Z from
`https://api.kaggle.com/v1/datasets/download/<owner>/<dataset>[/<file>]?datasetVersionNumber=<version>`,
each into a new empty directory, and read as data; Miranda's `sis_verify.py` was read
and not run. Both datasets had later versions when read (326 and 6); the versions the
issue names are the pins.

The issue's own archive, `Squares-23.zip`
(<https://github.com/user-attachments/files/36942360/Squares-23.zip>), answered HTTP
403 through the session's network, so its certificates, `credits.csv` and `verify.py`
were not read. What is decided here is this repository's own reading of the public rows,
not the issue's certificates.

## Credit, as the Sources State It

- **goodpjw2008's dataset** says its `per_n.csv` gives, for each count, the file each
  packing was taken from (`credit`), the author whose file had the layout first
  (`origin`) and whether it was improved there (`improved_here`), and names in its
  description the layouts' authors and the tools it used.
  `out/summary.json` copies those three columns, with `L_ours`, at the 17 counts.
  By #1488's table, the latest improvements at these counts are by penguin069,
  lucifer19, JoeGun, akibshaikh07, jazivxt, seddiktrk and goodpjw2008.
- **Miranda's dataset** says its packings come from his own search, started from public
  layouts whose authors his notebooks credit.
- The issue asks no credit and says Claude Opus 5.6 made its comparison and its
  certificates.

The wording of each count's credit is open for the owner on `think-pu2m`.

## What Was Run

For each count, the rows whose `n` is the count were taken from the pinned file and read
by `devtools.upper_bound_reports.kaggle_csv`, the adapter T-335 used: binary64 centres
and radian angles, rational rotations from outward half-angle tangents, the minimum
corner translated to zero, and the exact larger span as the side.
Miranda's rows carry no `id` column, so a running id from 0 is prefixed to each row to
fit the adapter's header; the adapter does not read it.
The rational fact was then decided by `devtools.evand_arrangement_reports.run_case` on
both maintained exact routes, `sqpack.witness.exact_verify` with the GMP backend and
`devtools.check_rational_witness_independent`.

[`programs/kaggle_exact.py`](programs/kaggle_exact.py) is the driver as run, but for its
`sys.path` line, from `packing/` with the project interpreter and `-I`:

```bash
.venv/bin/python -I resources/web/kaggle-1488-review-2026-12-29/programs/kaggle_exact.py \
  SOURCE_CSV goodpjw|miranda N [positive|duplicate-square-overlap|square-translated-outside-container ...]
```

It prints one JSON line per job; `out/runs/n<N>.jsonl` holds what it printed for each
count. [`programs/summarize.py`](programs/summarize.py) collects them into
`out/summary.json`. The driver's `sys.path` line named the worktree it ran in; since
PR 1504's review it takes the packing root from the file's own path, the nearest
directory above it that holds `devtools/`, so the command runs in any checkout.
That line, a comment above it and the import of `Path` it needs are the only changes.

## Results

- **All 23 accepted on both routes**, with no failure, 6,599,723 pairs decided in the 23
  positive jobs.
- **Every 12-place ceiling equals the issue's**, from `s(362) <= 19.533036155629` to
  `s(990) <= 31.888759544718`.
- **The controls are refused on both routes**: the duplicate-square and
  outside-container controls at 362 and 366, and the duplicate-square control at 530
  and 588.
- **The jobs recorded here took 3,290 CPU-seconds**, on a machine shared with other
  lanes; three positives killed by a session time limit were run again from the start.

Every side is below the standing witness of `corpus/n-325-1024/witnesses/v1` (manifest
SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, fetched
again on 29 December 2026), below T-565 at 542 and T-566 at 794, 919 and 970, and below
every earlier open report at its count.

## The 818 Packing of 29 December

On 29 December 2026 de Winter's comment on the issue
([issuecomment-8187036718](https://github.com/jlevy/squares/issues/1488#issuecomment-8187036718))
points, for 818, to goodpjw2008's dataset at version 330 in place of the Donutlol720
file, at `submission.csv` lines 334155 to 334972, with `s(818) <= 28.993775260254`
rounded up. This is a check, not a registration: whether the packing is registered, and
its credit, are the owner's (`think-pu2m`).

| Source | Version | File read | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| goodpjw2008, [Squares in Squares Union and Register Packings](https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/330) | 330, created 2026-12-29T08:35:56Z | `submission.csv` | 26,328,650 | `83c21673e5b36249e60c2ec0cd2e335c9d96963c3b05248ba23c4aeb2b782526` |
| the same | 330 | `per_n.csv`, for its credit columns | 384,582 | `3888cd99ad29d71f90ae2e9745526bb67d5c1c22aec595709a6344a72d7a81d3` |

Both were fetched at 17:43Z from the same API address as above, each into a new empty
directory; the dataset's Kaggle metadata, read at 17:42Z, gives CC BY 4.0 and lists
versions up to 335.
Nothing of them is retained.

[`programs/check_818.py`](programs/check_818.py) is this check's driver, run from
`packing/` with the project interpreter and `-I`; its `sys.path` line, which named the
worktree it ran in, now takes the packing root as `kaggle_exact.py`'s does:

```bash
.venv/bin/python -I resources/web/kaggle-1488-review-2026-12-29/programs/check_818.py \
  SUBMISSION_CSV 334155 334972 818 positive duplicate-square-overlap \
  square-translated-outside-container
```

It reads the named lines under the file's header through the same adapter, and decides
them on the same two routes with the GMP backend; `out/n818-v330.jsonl` is what it
printed. Run again as changed, with `-I` from a directory outside the checkout on the
same file, it printed the same four lines but for their `cpu` and `wall` fields.

- **The named lines are exactly the file's 818 rows**: 818 rows in the span and in the
  file, the first at line 334155 and the last at line 334972.
- **Accepted on both routes**, with no failure and 334,153 pairs decided, at a 12-place
  ceiling of `28.993775260254`, equal to the comment's.
- **Both controls are refused on both routes**: the duplicate-square control and the
  outside-container control.
- **The three jobs took 652 CPU-seconds.**

The side is below the standing witness at 818 that the issue's entry names, GeiserX's
28.995452477293878, and below the Donutlol720 file's 28.993788 as the issue states it.
At 818, `per_n.csv` at version 330 gives the credit as a chain from Areeb Ali's file of
5 December through later improvements, the last of them jazivxt's file of 29 December
and the dataset's own contact polish, and gives jazivxt in its `origin` column.

## Files

| File | What it is |
| --- | --- |
| `programs/kaggle_exact.py` | the driver, as run but for its `sys.path` line |
| `programs/summarize.py` | writes `out/summary.json` from the runs |
| `programs/check_818.py` | the driver of the 818 check of 29 December, as run but for its `sys.path` line |
| `out/runs/n<N>.jsonl` | each count's job lines |
| `out/summary.json` | per count: source, rows' digest, ceiling, both routes, controls, credit columns |
| `out/n818-v330.jsonl` | the 818 check's job lines |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
