# Issue #1434, Lower Bounds of Issue 1290 at 457 Counts From 442 to 1000 (Stage 4 Review, Frozen 24 December, Replayed 30 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-30-de-winter-1434-lower-bounds-457-counts.md`](../../../../docs/project/reviews/review-2026-12-30-de-winter-1434-lower-bounds-457-counts.md).

Subject: [jlevy/squares#1434](https://github.com/jlevy/squares/issues/1434). Its material
is the folder `lower_bounds_dec16` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/9547af042c557afe7f5e7bd24967bef62097a892/lower_bounds_dec16)
at commit `9547af042c557afe7f5e7bd24967bef62097a892` (MIT), 2,682 files, the same tree at
the head read on 30 December.
**The packet keeps no file of the source.** It keeps the issue as read on both days, the
reviewer's programs and their receipts, and the output of the source's own verifier as
run here.

The directory is named for 24 December, the day the plan was frozen, and two digest
manifests of that day name its paths.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls, issue text and the table from `main` frozen before the source was cloned | `f31dc3190d` | `frozen/plan-frozen-digests.txt` |
| Clean-room arithmetic and its first receipts frozen before any program of the source was opened | `5e7775d2f5` | `frozen/checker-frozen-digests.txt` |
| 30 December: the source's programs read, then the replay, the clean-room decisions, the controls and the comparison with `main` as it now stands | the commit that adds this file | `frozen/findings-frozen-digests.txt` |

Every file of the first two manifests still has its frozen digest. On 30 December
`r1434_cleanroom.py` and `r1434_claim.py` were run again on the folder as written out
again from Git, and their five outputs came out byte for byte as frozen.

Three things of the first two steps are superseded and kept as frozen:

- `out/standing-*.csv` and `out/claim-*` compare the claims with `main` of 24 December,
  by the entries at the count and monotonicity. They do not apply the border step of
  `G-007`. `out/record-442-1000.csv` is the comparison with `main` of 30 December and
  does.
- `programs/r1434_decide.py` is the adapter to the clean room as planned. It was not
  run: it cannot resume, and one board takes 12 to 92 CPU-minutes.
  `programs/r1434_decide_boards.py`, written after the source's programs were read,
  calls the same clean-room modules.
- `programs/issue-1434.json` and `programs/issue-1434-comments.json` are the issue of 24
  December, with no comment. The files with `read-2026-12-30` in their names are the
  issue with its three comments, the third from the owner's account on 30 December while
  the replay was running.

## Programs

| Program | Does |
| --- | --- |
| `programs/r1434_standing.py`, `r1434_amend.py`, `r1434_claim.py` | 24 December: the table from `main`, and the 457 claims against it; `--selftest` is control T1 |
| `programs/r1434_cleanroom.py` | 24 December: exact masses of every grid and periodic field, the extended mass of the periodic rows with no join, the family and transfer of each row |
| `programs/r1434_record.py` | the 457 claims against the record on `main`, closed under `G-006` and `G-007`, three ways: the whole record, the record without `T-591` and `T-592`, and the entries at a verified rung; and against the upper bounds it can read |
| `programs/r1434_decide_boards.py` | gives grid files to the clean room of the 1246 packet, one task per angle interval, resumable; `BOARD@SIDE` places the density concentric in a wider board |
| `programs/r1434_evidence.py` | one row per claimed count: certificate, replay line, clean-room decision, evidence class, the entry that gives the largest bound of `main` with its rung, and whether an entry at a verified rung passes the claim |
| `programs/r1434_mutants.py` | damaged copies of a grid file for the controls: densities scaled, a zero margin added, one density halved |
| `programs/r1434_folder_controls.py` | prepares one damaged copy of the folder per control, with every stored digest and stored mass brought into agreement with the damaged file |
| `programs/r1434_custody.sh` | custody facts from Git objects and the folder as written out |

`r1434_decide_boards.py` imports `r1246_exact`, `r1246_decide_core_v2` and the grid
loader of `r1246_run_cleanroom` from
`../de-winter-1246-review-2026-12-14/programs/`, in place and unchanged.
`r1434_record.py` reads three tables kept by
`../karakus-1494-1446-intake-2026-12-29/inputs/`: the bounds of `T-550`, the comparison
table of `T-454` and the rows of issue 1494.

## How to Run

With `$PY` as `packing/.venv/bin/python3 -I -B`, `$F` as the folder written out of the
source's Git objects at the pin, `$C` as `../de-winter-1246-review-2026-12-14/programs`,
`$K` as `../karakus-1494-1446-intake-2026-12-29/inputs`, and this directory as the
working directory except where a line says otherwise:

```bash
# the record (3 CPU-seconds); from packing/, with this directory as $P
.venv/bin/python -I $P/programs/r1434_record.py . \
    $K/de-winter-d195a287-lower_bounds_dec26_walls-bounds.csv \
    $K/de-winter-370c42de-lower_bounds_dec19_area-Public-comparison.csv \
    $K/issue-1494-rows.json $F/best.csv $P/out/standing-325-1000.csv \
    $P/out/record-442-1000.csv $P/out/record.json

# one board, or one grid in a wider board (12 to 92 CPU-minutes each)
$PY programs/r1434_decide_boards.py $C BUILD_DIR OUT_DIR 3 \
    $F/micro/grids/G962_31.086826.txt $F/micro/grids/G442_21.132431.txt@21.13252985

# the source's replay, offline, empty environment (47 CPU-minutes)
(cd $F && unshare -n env -i PATH=/usr/bin:/bin HOME=SCRATCH TMPDIR=SCRATCH \
    python3.14 -E -s -B verify.py --replay best --fast --jobs 1 > REPLAY.log)

$PY programs/r1434_evidence.py out/cleanroom-rows.csv out/replay/replay-full.log \
    out/decide out/record-442-1000.csv out/evidence-457.csv out/evidence.json
programs/r1434_custody.sh SOURCE_CLONE $F > out/custody.txt
```

The source's driver imports its own packages from its directory, so it runs with
`-E -s -B` and not with `-I`; it was read first and ran with no network and no
credentials. A control copies the folder, damages the copy with
`r1434_folder_controls.py` or `r1434_mutants.py`, and runs the same command with
`--case N`; the clean room takes a mutant with `R1434_STOP_ON_FAIL=1` and
`R1434_BINS` naming the angle intervals to try.

## Receipts

| File | Holds |
| --- | --- |
| `out/custody.txt` | pin, head, trees, the result of the folder's `SHA256SUMS`, digests and blob ids of the files the review names |
| `out/record-442-1000.csv`, `out/record.json` | per count: the claim, the author's statement, every entry that matches or passes it at the count, the largest bound of the record three ways with its origin and rungs, the upper bound read |
| `out/decide/decide-*.json` | one summary per board the clean room decided: digest, exact mass, count less mass, intervals, nodes, CPU, status |
| `out/replay/replay-full.log`, `out/replay/replay-19.log` | the source's `verify.py --replay best --fast --jobs 1`, whole and restricted to the 19 counts, with exit status and times |
| `out/evidence-457.csv`, `out/evidence.json` | per count: family, certificate, transfer, replay line, clean-room decision, evidence class A to D as `r1434_evidence.py` defines them, the superseding entry and its rung, and `supersession`: passed by a verified entry (8 counts) or only by entries at `V0` (449) |
| `out/controls.json` | the twelve controls with what was damaged and where each was refused |
| `out/controls/` | the mutants' notes, the clean room's summaries on the mutants, and the tail of the source verifier's output on each damaged copy |
| `out/standing-*`, `out/claim-*`, `out/cleanroom-*` | the receipts of 24 December, frozen |

`programs/plan.md` is the frozen plan and `programs/controls-plan.json` the frozen
controls.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
