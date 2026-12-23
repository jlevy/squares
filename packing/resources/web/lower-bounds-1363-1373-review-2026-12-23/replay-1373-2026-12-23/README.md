# Issue #1373, Complete Replay of the Class Exclusion (Addendum of 23 December 2026)

Programs and receipts of replay lane `lane-p1373` (bead `think-t99g`) for the addendum
“Complete Replay of #1373” of
[`docs/project/reviews/review-2026-12-23-de-winter-1363-kim-1373-lower-bounds-n29-n41-n42.md`](../../../../../docs/project/reviews/review-2026-12-23-de-winter-1363-kim-1373-lower-bounds-n29-n41-n42.md).
The review ran the class exclusion of issue
[#1373](https://github.com/jlevy/squares/issues/1373) on samples (its finding F1). This
lane ran it on every class with the source’s engine, and on part of the classes with the
review’s clean-room engine.
The addendum has the tables; this file says what is here and how it was made.

**No file of the source is retained**, as in the rest of the packet: the repository has
no licence. The source was checked out afresh at commit
`229359883bbc4fd1e2a89a4e670a36993d85f17f` (tree
`b20c5743dab84a39e899c00fb27de5bdb37ac29b`), and all ten files matched the digests of
[`../pins.json`](../pins.json).
The mark sets were regenerated with the packet’s `rlb_marks.py` and match the three
digests of [`../README.md`](../README.md).

## What Ran

| Run | Engine | Classes | Chunks |
| --- | --- | --- | --- |
| Replay, $n = 29$ | the source’s `mark_prover`, unmodified | all 20,535 | 21 residues of stride 21 |
| Replay, $n = 41$ | the same | all 37,526 | 38 residues of stride 38 |
| Replay, $n = 42$ | the same | all 3,611 | 19 residues of stride 19 |
| Clean-room, $n = 29$ | the packet’s `rlb_exclude`, unchanged | all 20,535 | 24 residues of stride 24 |
| Clean-room, $n = 42$, rest of the review’s sample | the same | the 194 the review did not reach | one run of `rlb_continue.py`, three processes |
| Clean-room, $n = 42$, one more residue | the same | the 301 of rank 6 modulo 12 | 4 residues of stride 48 |
| Comparison, $n = 29$ | `mark_prover` on the source’s own representatives | all 20,535 | 21 residues of stride 21 |
| Rerun of the review’s three samples | `mark_prover` | 321, 293 and 301 | one each |

A chunk is the classes whose rank in the review’s class list is a fixed offset modulo a
stride, the selection rule of the review’s samples.
Every engine process ran one thread under `env -i` with only `PATH` and `HOME` set, at
most three at a time on a four-core host.
The largest single process used 1,541.0 CPU-seconds, under the 30-minute rule.

Engines as built here, with g++ 13.3.0:

| Binary | Command | SHA-256 |
| --- | --- | --- |
| `mark_prover` | `g++ -O3 -std=c++20 -pthread mark_prover.cpp`, the command of the source’s `verify_all.py`, with the output outside the source tree | `fc53ce43f798242b8acbc7b62ed47926ee5d39f4279a5ccb8a90528795a8f215` |
| `rlb_exclude` | `g++ -std=c++17 -O2 -Wall -Wextra rlb_exclude.cpp`, the packet’s command; source digest `0643099816edfc41…` as frozen | `0207a0912c573e868696969ab1a874113ea6e918f46634397503da9e35bf9932` |

## Programs

- `programs/replay_jobs.sh` holds every command of the lane, with its scratch paths as
  variables.
- `programs/replay_chunk.py` runs `mark_prover` on one chunk.
  The standard input comes from `cmd_kim_input` of the packet’s unchanged
  `rlb_author_map.py`, as in the review’s sample runs, with one thread.
  A CPU limit of 1,800 seconds is set on the process.
- `programs/replay_source_order.py` is the comparison run.
  It gives `mark_prover` the first member of each orbit in the source’s index order,
  which is the list the source’s `verify_all.py` builds, rebuilt here from this review’s
  classes and symmetries.
- `programs/replay_collect.py` and `programs/replay-plan.json` build `out/` from the
  per-chunk receipts. The collector refuses a class list whose digest differs from the
  packet’s, a chunk whose class count is wrong, and a class that two clean-room receipts
  decide differently.
- The clean-room runs used the packet’s `rlb_run.py exclude` and `rlb_continue.py` as
  they are, with the review’s node cap of 2,000.

None of these programs decides a class.

## Receipts

- `out/summary.json` has, per claim, every chunk of the source’s engine (class count,
  the program’s output line, exit status, CPU and wall seconds, the digest of its
  standard input), every clean-room run (counts, nodes, CPU seconds), the comparison
  run, the sample reruns and the source’s published figures.
- `out/ledger-B29.tsv.xz`, `out/ledger-B41.tsv.xz` and `out/ledger-B42.tsv.xz` have one
  row per class: rank, the indices of the unused marks in this review’s order, the chunk
  of the source’s engine as stride/offset, that chunk’s verdict, the clean-room verdict
  with its nodes and depth, and the receipt it comes from.
  `mark_prover` prints one line per run and names open classes only, so its verdict on a
  class is its chunk’s: `EXCLUDED` means the chunk printed `PASS` with every class
  empty. `NOT_RUN` in the clean-room column means that engine was not given the class.
- The raw per-run receipts of the clean-room engine, about 1.7 MB of indented JSON, are
  not retained. `summary.json` records each one’s digest and totals, and the ledgers
  carry every row of them except the per-class seconds.

Verify from this directory with `sha256sum -c SHA256SUMS`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
