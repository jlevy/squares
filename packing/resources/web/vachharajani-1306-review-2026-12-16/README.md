# Issue #1306, Lean 4 Proof of s(k^2 - 6) = k for Every k >= 11 (Stage 4 Blind Review, 16 December 2026)

Plan, clean-room programs, this lane's Lean files, frozen digests and receipts of the
stage 4 review
[`docs/project/reviews/review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md`](../../../../docs/project/reviews/review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md).

Subject: issue [#1306](https://github.com/jlevy/squares/issues/1306) by
`pj-mathematician` (Poojan Vachharajani), which asks to register the Lean 4 theorem
`SqPack.isOptimal_sq_sub_six_from_eleven : 11 ≤ k → IsOptimal (k^2 - 6) k`.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `pj-mathematician/square-packing-proofs` at `55900d3b29caf27c2defa5cdec1f3649547b29ac`, tree `0b6dd828d086090bd1b85d7f29435ac1abea949e`, Apache-2.0 |
| Folder `k2minus6/` | tree `23aa8481360a822e1b23286fd749d2396a76e096`, 133,889 files |
| Lake project `k2minus6/lean/SqPack` | tree `3ab048755cd3c354b2c2d313ed6adf066ba5539e`; 133,858 `.lean` files, 6,267,590,280 bytes |
| Tag `v1.1.0` | annotated tag object `a92627fa3dd2a3c6a6afeab62c2b688e69be60f9`, which resolves to the commit |
| `k2minus6/SHA256SUMS` | SHA-256 `927ce7a82b777643009a5241f81d8c5d5b7d4b200cdca4fde9b6e9744a7453e7`, 133,861 lines |
| Toolchain | Lean 4.36.0, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`; Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |

**This packet keeps none of the source's files** (`OR-18`): the Lean project is 6.27 GB.
It holds this lane's programs and Lean files, which quote the source's declaration
names, and receipts. `programs/issue-1306.json` and `programs/issue-1306-comments.json`
are the issue as read.
The Zenodo record `10.5281/zenodo.25303260` was not read: `zenodo.org` refused the
session.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before the source was cloned | `9a8d45ec15` | `frozen/plan-frozen-digests.txt` |
| This lane's Lean statement of the claim, the register checker and the self-test receipt frozen before any file of the source was opened | `2b8a4553c2` | `frozen/checker-frozen-digests.txt` |
| Findings frozen before the review prose and before the reviews of issues 1261 and 1290 were read | `4560cb9f4c` | `frozen/findings-frozen-digests.txt` |
| Replay addendum frozen when the partial replay was stopped, after those two reviews were read | `67655ae9fb` | `frozen/replay-addendum-digests.txt` |

Verify from this directory with `sha256sum -c frozen/<file>`. One line of
`frozen/replay-addendum-digests.txt` fails by design after its commit, the one for
`programs/replay/split_corner_atoms.py`; see the first deviation below.
`frozen/after-addendum-digests.txt` has the digests of the amended program, of its data
file and of the frozen copy.

The findings were frozen while the replay was still running, so that the review could be
written beside it.
`frozen/findings.txt` says so and depends on none of it;
`frozen/replay-addendum.txt` holds what the replay reached and two notes, A1 and A2.

## Deviations From the Plan

- **One replay program was amended after the addendum freeze.** The repository's gate
  against JavaScript in Python reads Lean's `=>` inside a Python string as an arrow
  function, so the two Lean lines that assemble `checked` moved, byte for byte, from
  `split_corner_atoms.py` into `programs/replay/split_corner_atoms.assembly.txt`.
  `programs/replay/split_corner_atoms.frozen.txt` is the frozen file (SHA-256
  `b9013b0f...863d`, as `replay-addendum-digests.txt` lists it). The amended program
  writes the same split module, SHA-256 `a6df6952...958b`, compared byte for byte with
  the one that was built.
- **The issue had two comments when read, not one.** The plan names one, by
  `JoostdeWinter` at 18:51:15Z. The stored file, frozen with the plan, also holds the
  author's reply at 18:57:59Z.
- **`devtools.lean_closure` was not run.** The plan names it as a second reading of the
  closure. The closure was read by `r1306_graph.py` and, for 353 modules, by the frozen
  audit.
- **The frozen audit did not finish over the whole closure.** It starts one process per
  module, and at 133,568 modules it was stopped by the lane after 35 minutes, past the
  lane's 30-minute limit for one computation, undecided.
  Two `git grep` word searches over every file stand in its place.
- **K4 ran on the statement, not on the proof term.** The top module was not built, so
  `R1306Reject.lean` offers the theorem's type, taken as a hypothesis, for the two
  neighbouring statements.
- **The conditional theorem sits lower than planned.** The plan was a cut at the
  reduction's top, `R35Spine`, with three closed facts and four cells as hypotheses.
  `R35Spine` could not be built here, and `R1306Conditional.lean` is stated at
  `R26Periodic`, with the weight's floors at every `k` as its hypothesis for the family.
  Two earlier drafts, against `R35Spine` and against `R27TwoFloors`, never compiled and
  are not kept.
- **One proof of the source was split.** `programs/replay/split_corner_atoms.py` rewrites
  `R26CornerAtoms.lean` so that one kernel decision over 75 rows becomes 75 decisions.
  That module and `R26CornerMeasure` are the only ones built from, or against, a text
  that is not the pin's, and no theorem of this lane's depends on either.
- **Some runs had a lower memory limit.** While the split module was elaborating, other
  modules were built beside it under a limit of 3.6 GB. Four runs were stopped by that
  limit. Two of the modules, `R27TileMirrors` and `R27WallMarginals`, built later under
  7 GiB; `R29T13Fact11` was not retried.
- **Three lines were removed from `out/replay/replay-log.jsonl`.** The first three
  sample builds failed within seconds because their sources had not been extracted to
  the build directory. They were rerun after extraction, and the three failed lines were
  deleted.
- **The addendum miscounts the samples.** It says four generated certificate modules
  were built and then lists five: three certificate modules and the two data modules
  that one of them imports. The review says five.
- **The plan did not foresee a second kernel.** The toolchain ships `leanexport` and
  `nanoda_bin`, and both were used on four exports.
- **No script of the source was run.** `tools/release_run.sh` and
  `tools/join_install.py` were read; the generators were not.

## Programs

All Python is standard library only.

- `programs/R1306Reference.lean` (frozen before the clone) states the claim over Mathlib
  alone: `Fits`, `RefOptimal` and `Claim`.
- `programs/r1306_register.py` (frozen before the clone) reads the case files of this
  repository for every count from `k^2 - 6` to `k^2` and refuses a bound that
  contradicts the theorem. `python3 r1306_register.py CASE_DIR --json OUT`.
- `programs/r1306_selftest.py` (frozen before the clone) runs K0a to K0e and writes
  `out/selftest.json`.
- Reused unchanged, by digest, from
  [`../bystrov-1293-review-2026-12-16/`](../bystrov-1293-review-2026-12-16/README.md):
  `r1293_lean_audit.py` and its self-test.
- `programs/r1306_graph.py`, `r1306_closure_summary.py` and `r1306_manifest.py` (after
  reading) read every module as a Git blob in one pass, size the theorem's closure and
  its parts, and compare the author's manifest with the blobs.
  The graph itself is 52 MB and is not kept; `closure-summary.json` has its digest.
- `programs/r1306_budget.py` (after the findings freeze) recomputes the family's mass
  budget from constants transcribed from `R26Periodic.lean`.
- `programs/R1306Bridge.lean` (after reading) proves the source's `Packable` and
  `IsOptimal` equivalent to the reference's. `R1306Controls.lean`, `R1306Reject.lean`
  and `R1306AxiomLive.lean` are controls K1, K3, K4 and K5.
- `programs/R1306Upper.lean` (after the findings freeze) proves the upper bound for
  every `k` from the source's `packable_grid`.
- `programs/R1306Conditional.lean` (after the findings freeze) proves the theorem for
  every `k ≥ 11` from the family's floors and the four cells.
- `programs/R1306Built.lean` (after the findings freeze) prints the type and axioms of
  eight declarations of the source that were built here.
- `programs/replay/` holds the scripts that drove the builds, as run, with the session's
  scratch directory written `S` or `/SCRATCH`: `extract.py` (blobs to a build
  directory, each checked by digest), `build.sh` (Lake under `env -i` and `unshare -n`
  with a memory guard), `direct.py` (one module at a time outside Lake),
  `split_corner_atoms.py`, `check.sh` (this lane's Lean files), `second_kernel.sh` and
  `replay_summary.py`.

## Receipts

- `out/selftest.json`: K0a to K0e pass.
- `out/after-freeze/closure-summary.json`, `manifest-check.json`: the closure and its
  parts; the manifest against the blobs.
- `out/after-freeze/lean-audit-core.json`: the frozen audit over 353 modules.
- `out/after-freeze/word-search-escapes.txt`, `word-search-instances.txt`,
  `word-search-frozen-tokens.txt`: the word searches over all files at the pin.
- `out/after-freeze/register-window.json`: what the case files hold, control K6.
- `out/after-freeze/budget.json`: the budget identity for `extra` from 0 to 100,000.
- `out/replay/R1306*.out`: what Lean printed for each of this lane's files.
- `out/replay/nanoda-*.json` and `nanoda-*.txt`: the second kernel's configuration and
  output for four exports; `second-kernel-log.jsonl` has each export's size and digest
  (the exports are 55 to 202 MB and are not kept).
- `out/replay/replay-log.jsonl`, `direct-log.jsonl`: every build run, its exit code,
  seconds and memory peak.
- `out/replay/module-times.txt`, `module-peaks.txt`: seconds per module as Lake printed
  them, and the memory peak of each module above 1 GB.
- `out/replay/replay-summary.json`: every module with compiled output here, with the
  SHA-256 of its source and of its `.olean`, and the built and unbuilt counts per part.

## For a Full Replay

This lane did not make one.
What it learned about the cost:

- **Setup.** Clone without checkout, fetch the pin, and write modules from Git blobs with
  `programs/replay/extract.py`, or check out `k2minus6/lean/SqPack` and compare it with
  `SHA256SUMS`. The lakefile is a plain Mathlib-dependent library.
  `lake exe cache get` fetched Mathlib's compiled output here with no workaround.
  The target is `lake build SqPack.R38CanonicalEleven`.
- **Memory.** `R26CornerAtoms`, `R26CornerFloor` and `R31ThinVertex` each passed 7 GiB of
  anonymous memory in one elaboration and were stopped here; their peaks are not known.
  `R27WallMarginals` peaked at 4.6 GB, `R27TileMirrors` at 4.0 GB, `R28CollarBoard` at
  3.5 GB, and each of the 122 stencil modules at 3.3 GB. The five generated modules
  sampled stayed under 1.7 GB.
- **Time.** The 122 stencil modules averaged 26 seconds.
  The sampled certificate modules ran at 0.7 to 1.6 seconds per kilobyte of source,
  which puts the whole build at the order of 1,700 CPU-hours single-threaded.
  The author's README reports 10.7 hours on 192 cores for one of 83 parts.
- **Parts.** The author built 83 parts separately and joined their compiled output
  (`receipts/PARENTS.json`, `tools/release_run.sh`). A replay of one part needs that
  part's roots; `out/after-freeze/closure-summary.json` sizes the parts as this lane
  cut them.
- **A second kernel.** `leanexport MODULE -- CONSTANT` piped to `nanoda_bin` with the
  configuration kept here.
  An export of the top theorem would hold all 9.4 million kernel decisions.
