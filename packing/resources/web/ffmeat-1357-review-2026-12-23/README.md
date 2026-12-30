# Issue #1357, Lean 4 Proof of the Exact Value of s(28) (Stage 4 Blind Review, 23 December 2026)

Plan, clean-room programs, this lane's Lean files, frozen digests and receipts of the
stage 4 review
[`docs/project/reviews/review-2026-12-23-ffmeat-1357-s28-exact-lean.md`](../../../../docs/project/reviews/review-2026-12-23-ffmeat-1357-s28-exact-lean.md).

Subject: issue [#1357](https://github.com/jlevy/squares/issues/1357) by `FFMeat`, which
asks to register the Lean 4 theorem `Sq28.squares_in_squares_28`: 28 unit squares fit in
a square of side L exactly when L is at least (7 + 6t - t^2)/(1 + 2t - t^2), with t the
root in (0.27, 0.28) of t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `FFMeat/packing-28-unit-squares` at `d0f86062a086592834b87d587424d96d3a505299`, tree `cabe69ec7d9c2656bbaeb6db425acd9a0815cf9d`; 158 files, 1,681,963 bytes; no tag, no licence |
| Lake project `lean/` | tree `df62cebdfcbeef070b9143255e6112f5bc141ac1`; 121 `.lean` files, 717,109 bytes |
| `SHA256SUMS` | SHA-256 `c2c8a926020a3cf9b609d2401c4d34422085cc0aba68a9ff95e75170f813c3be`, 157 lines, all equal to the files at the pin |
| Later documentation revision | `701037a9670cbc4d0fabf4546495adae3f502174`; differs in `PROOF.md`, `README.md`, `SHA256SUMS`, `results/README.md` only |
| Toolchain | Lean 4.36.0, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`; Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |

**This packet keeps none of the source's files.** The source stated no licence when the
packet was made; the MIT licence it has carried since 25 December 2026 is recorded
[below](#the-licence-of-25-december-2026).
`programs/R1357Bridge.lean` quotes the type of the top theorem, the Lean files name the
source's declarations, and `programs/replay/split_blocks.py` regenerates the split of
one module from the pin.
`programs/issue-1357.json` and `programs/issue-1357-comments.json` are the issue as
read, with no comments.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls, issue text, the exact programs K0 to K3 and the Lean statement of the claim, frozen before the source was cloned | `62d4af0b1f` | `frozen/plan-frozen-digests.txt` |
| Checkers written from the source's prose, frozen before any Lean, C++ or Python file of the source was opened | `ed8860b356` | `frozen/checker-frozen-digests.txt` |
| Receipts of those checkers, the bridge, the controls and the replay driver | `85286a39de` | listed in the next step's file |
| Findings, frozen before the reviews of issues 1260 and 1314 were read, while the queue of evaluations was running | `518b766ae6` | `frozen/findings-frozen-digests.txt` |
| Replay receipts and summary, when the queue stopped | the commit that adds this line | `frozen/replay-digests.txt` |

Verify from this directory with `sha256sum -c frozen/<file>`; every line of the four
files holds.

## Deviations From the Plan

- **The limit of 30 minutes for one computation was first read as wall time.** On a
  machine at load 20 to 40 the first evaluation, `ReplayBand16`, was stopped by that
  limit at 602 CPU-seconds, and `ReplayBand19` and `ReplayMedium` were stopped by hand
  at 189 and 186 CPU-seconds because they could not finish inside it.
  The coordinator then said the limit is CPU time, with at most two evaluations at a
  time and a stop at 3.5 CPU-hours for the lane.
  `replay.py` gained `--cpu-cap`, and the three were queued again.
  `out/replay/notes.txt` has the times.
- **`Sq28.Global.Blocks` was replayed in 31 pieces**, since the producer's log priced it
  at 3,078 seconds.
  The pieces cost 368 CPU-seconds together; the producer's figure included a pause.
- **`Sq28.Global.AllMasks` and the modules after it were built with `-M5800`** where the
  source's driver passes `-M3800`, which aborts on Linux (finding F3).
- **The 6 GiB stop** was applied to resident memory for the source's modules.
  The lane's `R1357Conditional.lean` imports all of Mathlib and peaked at 6,495 MB
  resident, 280 MB anonymous; for that file the stop was read on anonymous memory.
- **The exact recheck of a sample of the 168 rational combinations (part of K9) was not
  run.** `proof/stress.json` gives multipliers by row number and the prose does not give
  the rows.
  `programs/stage2-note.md`, frozen with the checkers, says so.
- **Three programs were added after the source was read**, and say so in their headers:
  `r1357_leandata.py`, `r1357_symmetry.py` and `r1357_tokens.py`.
  The last was written after the findings were frozen, to put the word search of the
  findings on record as a program; it corrects one count (171 uses of `decide +kernel`,
  not 173).
- **The source's driver `lean/check.py` was read and not run.** Its Lean flags were
  copied into `replay.py`. `leanchecker` and the type audit of the generated axioms were
  not run.

## Programs

Standard library only, Python 3.14, run with `-I`. Paths are arguments.

| Program | Control | What it decides |
| --- | --- | --- |
| `programs/r1357_field.py` | | exact arithmetic in Q(t): Sturm counts, irreducibility by factor degrees modulo primes, zero tests, signs, enclosures, integer relations |
| `programs/r1357_selftest.py` | K0a to K0f | the above on cases with known answers, and the packing decision on mutants |
| `programs/r1357_algebra.py` | K1 | the sextic, the closed form, the record's minimal polynomial, the digits |
| `programs/r1357_packing.py` | K2 | Ellsworth's packing at exactly the claimed side: walls, 378 pairs, contacts |
| `programs/r1357_register.py` | K3 | the claim against every case file by monotonicity |
| `programs/r1357_marks.py`, `programs/r1357_census.py` | K8 | 35,960 sets, 9,094 classes, the shipped ledgers |
| `programs/r1357_cover.py` | K9 | a numerical sweep of the covering lemma, with two negative controls |
| `programs/r1357_reference.py` | K9, K10 | nearest marks, the unused labels, 40 wall rows and 76 pair rows |
| `programs/r1357_leandata.py` | after reading | the data tables in the Lean source against all of the above |
| `programs/r1357_symmetry.py` | after reading | which board symmetries fix the packing |
| `programs/r1357_tokens.py` | after reading | a word search of the source for Lean escape hatches, attributes, options and odd characters |

Lean files, elaborated with Lean 4.36.0 against Mathlib at the pinned commit:

| File | Control | What it holds |
| --- | --- | --- |
| `programs/R1357Reference.lean` | | the claim in the lane's words, written before the clone; imports Mathlib only |
| `programs/R1357Bridge.lean` | K4 | the source's statement, copied, implies the reference; imports Mathlib only |
| `programs/R1357Controls.lean` | K5 | `Fits 1 1`, `¬ Fits 2 1`, side 5 refused and side 6 granted |
| `programs/R1357AxiomControl.lean` | K6 | the axiom report names `sorryAx` and the compiler axiom |
| `programs/R1357Mutant.lean` | K4, K5 | three changed claims that Lean must refuse |
| `programs/R1357Conditional.lean` | | `R1357.claim_of_checks`: the claim from the source's 27 Boolean evaluations, over the rebuilt modules |

Replay programs, under `programs/replay/`:

| Program | What it does |
| --- | --- |
| `replay.py` | one `lean` process per module, empty environment, no network, the source's flags, a memory stop and a CPU cap; one JSON line per module |
| `split_blocks.py` | regenerates the 31 pieces of `Global.Blocks` from the pinned file |
| `native.sh` | compiles the C emitted here into the shared library, with the flags of the source's `finite.py` |
| `queue.sh` | a worker of the queue of evaluations, cheapest first, under the lane's CPU budget |
| `controls.sh` | elaborates the lane's own Lean files and prints `out/lean-controls.txt` |
| `tally.py` | summarizes the logs into `out/replay/summary.json` and the table of the review |

To reproduce the replay: extract the pin into `SRC`, build Mathlib at the pinned commit,
write its `LEAN_PATH` to a file, then run `replay.py` on `Sq28.Checklist`,
`Sq28.Global.Angles` and `Sq28.Original`, `split_blocks.py` and `replay.py` on the 31
pieces and on `Sq28.Global.Blocks` from the split directory, `replay.py` with
`--lean-memory-mb 5800` on `Sq28.Proofs`, `native.sh`, and `replay.py --dynlib` on each
`Sq28.ReplayX`.

## Receipts

| File | Holds |
| --- | --- |
| `out/selftest.json` | K0a to K0f |
| `out/after-freeze/algebra.json`, `packing.json`, `register.json` | K1 to K3, from the programs as frozen |
| `out/after-freeze/census.json`, `cover.json`, `reference.json` | K8 to K10, from the checkers as frozen |
| `out/after-freeze/leandata.json`, `symmetry.json`, `tokens.json` | the three programs written after reading |
| `out/lean-controls.txt` | K4, K5, K6 and the mutants, with the digest of each Lean file |
| `out/replay/*.jsonl` | the driver's log, one line per `lean` run, with Lean's output |
| `out/replay/summary.json` | the tally: modules rebuilt, evaluations replayed, CPU |
| `out/replay/tests.txt`, `conditional.txt` | the five test files and the conditional theorem |
| `out/replay/native-lib.txt`, `split.json`, `notes.txt` | digests of the emitted C and the library, the split, and the lane's notes on stopped runs |

In the receipts the lane's scratch directory is written `$S`.

## The Replay of the Remaining 18 Evaluations (Addendum, 24 December 2026)

After the review merged, the same lane replayed the 18 evaluations it had not run, under
bead `think-f2nh`. The record is the addendum at the end of the review; its programs and
receipts are in `replay-remaining-2026-12-23/`, and `sha256sum -c digests.txt` from that
directory checks every file under its `programs/` and `out/`.
The driver is `programs/replay/replay.py` of this packet, unchanged.

| File under `replay-remaining-2026-12-23/` | Holds |
| --- | --- |
| `programs/queue2.sh` | the scheduler: reads the queue, starts one driver process for each evaluation, keeps the CPU budget, and adds a second evaluation only when the load leaves room |
| `programs/governor.sh` | pauses and resumes the lane's own evaluations by the load |
| `programs/kernel.sh`, `programs/top.sh` | the kernel-only rebuild, and the three modules that import all 27 evaluations |
| `programs/tally2.py` | summarizes the logs into `out/summary.json` and the table of the addendum |
| `out/setup.txt`, `out/native-lib.txt` | the clone, the pin, the manifest check and the toolchain; digests of the emitted C and the library |
| `out/eval-*.jsonl` | the driver's log of each evaluation, with Lean's output and the digest of the compiled module |
| `out/kernel-routes.jsonl`, `out/kernel-a.jsonl`, `out/kernel-b.jsonl` | the driver's log of the 86 kernel-only modules |
| `out/top.jsonl`, `out/axioms.txt` | the driver's log of `Sq28.Results`, `Sq28.Solution` and the root file; the axiom report of the top theorem and its comparison with the producer's file |
| `out/queue2.txt`, `out/load.txt` | every start, end, pause, resume and restart; the load once a minute from 13:33Z |
| `out/notes.txt` | the limits as they were set, the lane's readings of the load before the sampling began, and what did not go as the rules said |
| `out/summary.json` | the tally |

## The Licence of 25 December 2026

On 25 December 2026 the author added `LICENSE` to the repository in
`c3952fcc407c0e0e6264f6d68cc0f77548622fc9` (15:34:04Z, “Add the MIT licence”), the
standard MIT text with “Copyright (c) 2026 FFMeat”, and said in
[comment 8070015533](https://github.com/jlevy/squares/issues/1357#issuecomment-8070015533)
on the issue that it covers all of their files there, those at the pin `d0f86062`
included, and that no proof file has changed.
The comment also accepts finding F3 and leaves `lean/check.py` as reviewed.

Checked from a clone made without a checkout: the pin is on `c3952fcc`’s first-parent
chain, and from the pin to `c3952fcc` only `LICENSE` (added) and the four documentation
files of the later revision above differ; `lean/` is still tree
`df62cebdfcbeef070b9143255e6112f5bc141ac1`.
`LICENSE` names no revision, so its reach to the pin is the author’s statement.
This packet still keeps none of the source’s files, and nothing above changes.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing. -->
