# Review Packet: The Author’s Response on Issue 1114 and the Replay of Board 1113/200 (11 December 2026)

The programs, receipts and freezes of review lane r1114b (bead `think-qc5k`) for
`docs/project/reviews/review-2026-12-11-li-1114-response.md`.
The subject is Michael Lingzhi Li’s response of 11 December 2026 to this project’s
review of 2 December of issue 1114: the source
[MichaelLLi/packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares)
at `249c2d997b7611b0a71c18b5749911c8e713a864` (tag `h1-trees-2026-12-11`) and the two
archives of that tag’s release.

**Nothing of the source is retained here.** The source is under the MIT licence
(`LICENSE`, copyright 2026 Michael Lingzhi Li), which would allow it; retaining it is
the import lane’s work. This packet keeps the SHA-256 of each of the head’s 1,834 files
(`out/source-files-head-249c2d9.sha256`), of the two archives and of the 177 files in
them (`out/h1-release-digests.txt`), and the author’s comment as fetched
(`programs/issue-1114-comments-2026-12-11.json`).

The seven clean-room programs that decide here are those of the first review, reused
unchanged from
[`../li-n26-1114-review-2026-12-02/programs/`](../li-n26-1114-review-2026-12-02/README.md)
and listed by digest in `frozen/checker-frozen-digests.txt`.

## Order of Events

All times are UTC on 11 December 2026.

| Time | Event | Commit |
| --- | --- | --- |
| 16:45:40 | the author’s comment on the issue | — |
| 16:59:56 | plan frozen: `programs/review-plan.md`, `frozen/plan-frozen-digest.txt` | `3bb1dea5e4` (17:00:43) |
| 17:00:49 | checkers frozen: `frozen/checker-frozen-digests.txt` (seven reused, two new) | `dc5296767f` (17:01:09) |
| 17:01:27 | the source cloned without checkout and extracted; first program of the source opened after this | — |
| 17:02 | release archives downloaded; listed, then unpacked | — |
| 17:06 to 17:08 | pilot: the first 200 cases of board 1113/200 | — |
| 17:08:42 | the rest of the board started | — |
| 17:18:30 | `programs/plan-amendment-1.md` | `98a49cd5db` |
| 17:25:00 | `programs/plan-amendment-2.md` | `a7112af894` |
| 17:36:50 | the six trees of F2 regenerated | — |
| 18:22:06 | the six certificates of F4 regenerated and checked by both checkers | — |
| 18:22:06 to 18:37:11 | two runs of this lane share the work folder `RUN/w0`: the fault of amendment 3 | — |
| 18:50:16 | `programs/plan-amendment-3.md`; the driver gets a folder per process | `df6e93bd0d` |
| 19:05:42 | the interpreter condition repeated from the start in private folders | — |
| 19:08:42 | the session ends the board run at its two-hour limit for a background command; 8,766 cases written | — |
| 19:09:10 | the remaining 4,989 cases started | — |
| 19:13:27 | second pass: the five spoiled cases, alone | — |
| 20:16:18 | the first pass of the board ends | — |
| 20:16:36 | the clean-room sample of the board starts | — |
| 20:20:14 | the sample of h1’s files with `e1check2` ends at its CPU cap | — |
| 20:45 | four clean-room checks of h1’s files started together under PyPy | — |
| 20:50:50 | the host’s kernel kills one of them for memory (the session’s limit is 13,674 MB) | — |
| 20:57:46, 20:59:13 | the lane pauses two of the checks, then stops one to free memory | — |
| 21:00 | `programs/plan-amendment-4.md` | `5d3777c014` |
| 21:06:29, 21:17:59 | the checks of h1’s files 1 and 2 end; file 2 had been paused for nine minutes | — |
| 21:35:22, 22:10 | the second runs of files 4 and 3 end | — |
| 22:16:36 | the session ends the command of the clean-room sample at its two-hour limit, 756 cases decided | — |
| 22:18:21 | findings frozen: `frozen/findings-frozen-digests.txt`, `frozen/review-2026-12-11-li-1114-response.frozen.md` | `f670096f61` |
| after | the review’s sections on the record’s rules and the questions; this README | the next commit |

## Programs

Frozen before the source was fetched:

| Program | What it does |
| --- | --- |
| `r1114b_order.py` | the seeded order: rows of a case table by the SHA-256 of `r1114b\|<side>\|u1,u2,u3,u4` |
| `r1114b_tally.py` | reads result lines and the case table, enumerates the 27,405 sets and their orbits under the board’s symmetries itself, and prints `BOARD_COMPLETE` only if every orbit has exactly one counted line, none says `REJECT` and none is counted twice |
| `r1114_check.py`, `r1114_leaf.py`, `r1114_marks.py`, `r1114_cases.py`, `r1114_mutate.py`, `r1114_selftest.py`, `r1114_testset.py` (in the packet of 2 December) | the clean-room certificate checker, leaf verifier, mark property, case tables, mutations, synthetic certificates and the source’s test set; see that packet’s README |

Written after the freeze, after the source’s programs had been read.
They start programs and count lines; no verdict is theirs.
Two of them had faults that the review reports (amendments 3 and 4):

| Program | What it does |
| --- | --- |
| `r1114b_replay.py` | the board replay: per case, the source’s engine at the recorded level, the SHA-256 of the certificate, the source’s `e1check`, on a prefix `r1114_check.py`; one JSON line per case. This is the version after amendment 3: a work folder per process, and `--only` |
| `r1114b_replay.first-pass.py` | the same driver as it ran until 19:08:42Z, with the fault: one work folder per part number. Kept because the first pass and the control of the fault ran it |
| `r1114b_set_aside.py` | amendment 3: moves the listed lines of the first pass to a file of their own, and refuses unless each has another digest than the case table’s and was refused, and no line it keeps has |
| `r1114b_tally_controls.py` | control K4: the tally on the real lines with one case removed, one refusal put in, one case twice |
| `r1114b_leafcmp.py` | compares leaf-domain files of one tree written by different checkers, as bytes and as parsed by `r1114_leaf.read_chk` |
| `r1114b_check_files.py` | the source’s checker and the clean-room checker on certificate files that exist: h1’s trees, regenerated trees, the certificates of F4. This is the version after amendment 4, which labels a run killed below its CPU limit as such |
| `r1114b_check_files.before-amendment-4.py` | the same driver as it ran until 21:00Z; it labelled any killed run `UNDECIDED_TIME_LIMIT` |
| `r1114b_controls.py` | controls K1, K2, K3 through both checkers |
| `r1114b_tables.py` | counts from the source’s tables for F1, F4, F5, F6, F7 |
| `r1114b_lean_log.py` | counts the axioms of the retained Lean log and maps their names to cases |
| `r1114b_grids.py` | applies each recorded grid rule to the base grid and compares with the problem file |
| `r1114b_summary.py` | counts of the result files, for the review’s tables |

## How to Run

`SRC` is the source at `249c2d99` extracted with `git archive`; `H1` the folder
`h1_certs/` unpacked from the two release archives; `PY` CPython 3.14.7; `P` this
folder’s `programs/`; `Q` the programs of the packet of 2 December.
The source’s programs were built with `g++ -O2 -std=c++17` (13.3.0) and GMP into `RUN`:
`RUN/bin/e1check`, `RUN/bin/e1check2`, and `RUN/gen/` with a copy of
`exclusion/sqlib.py` and `engine` built from `exclusion/engine_v1.cpp`
(`out/source-binaries.sha256`; the same digests as on 2 December).
Every command that starts a program of the source ran under
`env -i PATH=/usr/bin:/bin unshare -n`.

```bash
# custody: from the folder that holds h1_certs/, with the release's own list
sha256sum -c h1_tree_certificates_SHA256SUMS.txt
$PY -I $P/r1114b_tables.py --src $SRC --h1-list h1_tree_certificates_SHA256SUMS.txt --h1-dir $H1 --out tables.json
$PY -I $P/r1114b_lean_log.py --src $SRC --out lean-log.json
$PY -I $P/r1114b_grids.py --src $SRC --base ../li-n26-1114-review-2026-12-02/out/grid-base-270.txt --out grids.json

# the board 1113/200
$PY -I $Q/r1114_marks.py --boards $SRC/data/boards.json --board 1113_200 --out marks-1113_200.json
$PY -I $Q/r1114_cases.py --data $SRC/data --out cases.json
$PY -I $P/r1114b_order.py --table $SRC/data/cases_1113_200.csv --side 1113/200 --out order-1113_200.json
$PY -I $P/r1114b_replay.py --src $SRC --run $RUN --order order-1113_200.json --part 0/3 --out b1-part0.jsonl   # and 1/3, 2/3
$PY -I $P/r1114b_tally.py --boards $SRC/data/boards.json --board 1113_200 --side 1113/200 \
    --table $SRC/data/cases_1113_200.csv --results b1-part*.jsonl --out tally-1113_200.json
$PY -I $P/r1114b_replay.py --src $SRC --run $RUN --order order-1113_200.json --part 0/4 --max-pos 1000 \
    --own-below 1000 --checker $Q/r1114_check.py --own-python NAME=PATH --cpu-limit-s 5300 --out b2-part0.jsonl   # and 1/4 to 3/4

# the two tallies of the review, from this packet alone (the case table is the source's)
xz -dk out/b1-first-pass-kept.jsonl.xz
$PY -I $P/r1114b_tally.py ... --results out/b1-first-pass-kept.jsonl out/b1-set-aside.jsonl --out a.json   # BOARD_INCOMPLETE, 5 rejects
$PY -I $P/r1114b_tally.py ... --results out/b1-first-pass-kept.jsonl out/second-pass.jsonl --out b.json    # BOARD_COMPLETE

# trees and the other certificates
$PY -I $P/r1114b_check_files.py --tasks h1-tasks-e1check2.json --boards $SRC/data/boards.json --board 28107_5000 \
    --cfgt $SRC/independent_check/cfg/n26master_56214_10000.txt --e1 $RUN/bin/e1check2 --ext --chk-dir CHK \
    --e1-cpu-limit-s 5400 --out h1-e1check2.jsonl
$PY -I $P/r1114b_check_files.py --tasks h1-tasks-cleanroom.json ... --ext --no-e1 --own --checker $Q/r1114_check.py \
    --own-python NAME=PATH --own-limit-s 3600 --own-chk-dir OWNCHK --out h1-own.jsonl
$PY -I $Q/r1114_leaves_run.py --table $SRC/recheck/trees_e1check2.csv --chk-root TREES \
    --grid ../li-n26-1114-review-2026-12-02/out/grid-base-270.txt --headers ... --status $SRC/data/cases_28107_5000_status.csv --out leaves-all.json
$PY -I $P/r1114b_controls.py --src $SRC --run $RUN --order order-1113_200.json --checker $Q/r1114_check.py \
    --mutate $Q/r1114_mutate.py --python $PY --work WORK --out controls-k1-k2-k3.json
```

`TREES` holds `records/trees_L0.zip`, `records/trees_L0_local.zip` and
`records/f1_leaf_domains.zip` unpacked as `L0/`, `local/` and `f1/`. The six trees of F2
were regenerated with the source’s `independent_check/gen_f1.py`, given a folder with
`run_rounds.py`, `run_hyp.py`, `certify.py` and `engine_f1`, the published problem file,
and the options in `out/f2-sample.json`. The six certificates of F4 were regenerated
with `scripts/rebuild_lean_facts.py CASES --certificates-only --keep`.

**The result lines of the board** are kept compressed, since they are 8.5 MB as text:
`out/b1-first-pass-kept.jsonl.xz` (13,750 case lines of the first pass, with the header
lines of its runs), `out/b1-set-aside.jsonl` (the five spoiled lines) and
`out/second-pass.jsonl`. Both tallies of the review reproduce from them, which was
checked from the packet’s copies. `out/order-1113_200.json.xz` is the order.
No certificate is retained: the 13,755 are 50.0 GB, and each is pinned by its SHA-256 in
its line.

## What Each Receipt Says

| File in `out/` | Printed |
| --- | --- |
| `source-files-head-249c2d9.sha256` | the SHA-256 of each of the 1,834 files of the source’s head |
| `source-binaries.sha256` | the binaries built here from the source: `e1check` `305c30d4…`, `e1check2` `8cdf0d66…`, `engine` `54e78d81…`, `engine_f1` `7999d8b9…`, the two c5 engines; the same digests as on 2 December |
| `h1-release-digests.txt` | the two archives, the release’s digest list and the 177 files; `sha256sum -c` gave 177 of 177 |
| `tables.json` | F1: 807 trees, 631 on the 51 side cases, 210 of h1 in 177 files, 11 files left out. F4: 13,704 rows, 13,612 same, 92 differ (86 and 6), 184 named records found, all `ACCEPT`. F5: 408 rows with splits, 893 splits. F6: 381 leaf-domain files, digests equal. F7: four board files, marks distinct and equal to `data/boards.json` |
| `lean-log.json` | 14,120 lines, the receipt’s SHA-256; 14,116 axioms: 3 standard, 13,704 exclusion facts, 51 tree cases, 358 tree groups; no `sorryAx`; coverage equal to the status table |
| `grids.json` | 83 files, 77 on the base grid, 7 with a rule, 7 of 7 reproduced as text and as fractions |
| `leaves-all.json` | `ALL_CHECKED_LEAVES_VERIFIED`: 3,666 of 3,666 over 807 leaf-domain files |
| `f7-source-test.txt` | `BOARD_MARKS_DISTINCT PASS: 4 board files, 0 problems` |
| `marks-1113_200.json`, `.log` | `COVERED captured=1161848 infeasible=2664 depth=39 cpu=388.15s` |
| `cases.json` | `TABLES_COMPLETE` |
| `order-1113_200.json.xz` | the 13,755 rows of the case table in the seeded order |
| `tally-pilot.json` | the first 200 cases: 200 counted, 441 CPU-seconds |
| `b1-first-pass-kept.jsonl.xz`, `b1-set-aside.jsonl`, `second-pass.jsonl`, `second-pass-cases.json` | the result lines of the board: 13,750 of the first pass, the five spoiled, the five of the second pass |
| `tally-first-pass-as-written.json` | `BOARD_INCOMPLETE orbits=13755 counted=13750 digest_equal=13750 digest_differs=0 rejects=5 twice=0 missing=5 prefix=5877` |
| `tally-1113_200.json` | `BOARD_COMPLETE orbits=13755 counted=13755 digest_equal=13755 digest_differs=0 rejects=0 twice=0 missing=0 prefix=13755 cpu_h=8.674`: the first pass with the five lines set aside, and the second pass |
| `tally-all-lines-with-second-pass.json` | `BOARD_INCOMPLETE`, 13,755 counted and 5 rejects: every line as written with the second pass, shown so that nothing is hidden by the set-aside |
| `summary-b1.json` | counts of the board run: levels, bytes, cuts, CPU seconds by program |
| `b2-first20.jsonl`, `b2-part0.jsonl` to `b2-part3.jsonl`, `tally-b2.json`, `summary-b2.json` | the clean-room sample: `BOARD_INCOMPLETE orbits=13755 counted=756 digest_equal=756 rejects=0 twice=0 missing=12999 prefix=742 own_accept=756 own_reject=0`, which is what a sample must print; 756 of 756 accepted by both checkers with equal counts |
| `testset-cpython.json`, `testset-pypy.json` | `TESTSET_AS_EXPECTED files=18 wrong=0` under each interpreter |
| `interp-cpython-first20.jsonl`, `interp-pypy-first20.jsonl` | the interpreter condition, repeated in private folders: 20 of 20 accepted under each, result files equal in 20 of 20 |
| `spoiled/` | the first run of the interpreter condition, spoiled by the shared folder: 6 and 3 lines with another digest, each refused by both checkers |
| `selftest-cpython.json`, `selftest-pypy.json` | 44 of 44 synthetic certificates as expected under each interpreter, byte-equal |
| `smoke-part0.jsonl`, `smokepypy-part0.jsonl` | two cases through the driver before the pilot |
| `controls-k1-k2-k3.json` | `CONTROLS_AS_EXPECTED rows=39 forced=8 probes=26` |
| `controls-k4-tally.json` | `TALLY_CONTROLS_AS_EXPECTED` |
| `k5-task.json`, `k5-e1check2.jsonl`, `k5-own.jsonl` | K5: both checkers refuse the h1 tree offered with another case’s unowned set |
| `shared-folder-control.json`, `shared-folder-A.jsonl`, `shared-folder-B.jsonl` | K7: 48 lines with the table’s digest, all accepted; 31 with another, all refused; 1 without a certificate |
| `f2-sample.json`, `f2-sample-tasks.json` | six trees regenerated: six digests equal, six `ACCEPT` by `e1check2`, 1,249 CPU-seconds |
| `f2-own-task-a.json`, `f2-own-a-cpython.jsonl`, `f2-own-a-pypy.jsonl`, `f2-own-task-b.json`, `f2-own-b-cpython.jsonl`, `leafcmp-f2-own.json` | the two smallest of the six through the clean-room checker: `ACCEPT` three times; leaf-domain files byte-equal between the interpreters and equal as parsed to `e1check2`’s and the published one |
| `leafcmp-f2-regenerated-vs-published.json` | the leaf domains `e1check2` wrote here for the six trees against the published files: `LEAF_FILES_EQUAL`, 12 leaves |
| `f4-sample.json`, `f4-rebuild.json`, `f4-check.jsonl` | six of the 92: six digests equal, six `ACCEPT` by `e1check`, six by the clean-room checker with equal counts |
| `h1-order.json`, `h1-tasks-e1check2.json`, `h1-e1check2.jsonl` | h1’s files in the seeded order; `e1check2` on 33 of them: 33 digests equal, 33 `ACCEPT`, 5,459 CPU-seconds |
| `leafcmp-h1-e1check2-vs-published.json` | the leaf domains `e1check2` wrote here for the 33 files against the published files: `LEAF_FILES_EQUAL`, 283 leaves |
| `h1-tasks-cleanroom.json`, `h1-own-1.jsonl`, `h1-own-2.jsonl`, `h1-own-3-second-run.jsonl`, `h1-own-4-second-run.jsonl`, `leafcmp-h1-own.json` | the clean-room checker on four of h1’s files: four `ACCEPT` with `e1check2`’s counts; `LEAF_FILES_EQUAL` for their eleven leaves against `e1check2`’s files and the published ones |
| `h1-own-3.killed-by-host.jsonl`, `h1-own-4.stopped-by-lane.jsonl`, `h1-own-start.txt` | the two runs of amendment 4 that ended without a verdict; their label `UNDECIDED_TIME_LIMIT` is the driver’s error |
| `b2-stopped.txt` | the session ended the sample’s command at its two-hour limit, before the workers’ CPU caps |
| `summary-files.json` | counts of the result files of the tree and certificate checks |

## Freezes

```bash
sha256sum -c frozen/plan-frozen-digest.txt
sha256sum -c frozen/checker-frozen-digests.txt
sha256sum -c frozen/findings-frozen-digests.txt
```

`frozen/review-2026-12-11-li-1114-response.frozen.md` is the review as it stood when the
findings were frozen, before its sections on the record’s rules and the questions for
the owner were written.
