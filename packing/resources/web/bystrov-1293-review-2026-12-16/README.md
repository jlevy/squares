# Issue #1293, Lean 4 Formalization of s(18) = (7 + √7)/2 (Stage 4 Blind Review, 16 December 2026)

Plan, clean-room checkers, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-bystrov-1293-s18-lean.md`](../../../../docs/project/reviews/review-2026-12-16-bystrov-1293-s18-lean.md).

Subject: issue [#1293](https://github.com/jlevy/squares/issues/1293) by
`ViktorBystrov72`, which asks to register a Lean 4 proof that 18 unit squares fit in
`[0, L]^2` exactly when `L >= (7 + sqrt 7)/2`.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `ViktorBystrov72/math` at `b8287deda6c948f3b35261734ecb865404a672c3`, tree `55256985d6995d3fc6b0acac92799a3f7fa6e093`, 900 files |
| Release asset `packing18-lean.tar.xz` | 313,511,944 bytes, SHA-256 `75d8c52a9f6608ab5080ed9b66fa84eef82dde27687dcec7ac9acd1ab76db045` |
| Toolchain | Lean 4.36.0, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`; Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |

The asset is the commit’s 900 files plus 276 `.p18` traces.
**This packet keeps none of the source’s files and none of the traces** (`OR-18`): it
holds this lane’s programs, transcriptions of facts (18 poses, 21 marks, 187 class
masks) and receipts. `programs/issue-1293.json` and `programs/issue-1293-comments.json`
are the issue as read.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before the source was cloned | `d3985b1c33` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and self-test receipt frozen before any file of the source was opened | `5e4e4b50db` | `frozen/checker-frozen-digests.txt` |
| Findings frozen before the review prose and before the review of issue 1050 was read | `5377fe5239` | `frozen/findings-frozen-digests.txt` |
| Replay addendum frozen when the partial replay was stopped | the commit that adds it | `frozen/replay-addendum-digests.txt` |

Verify from this directory with `sha256sum -c frozen/<file>`.
One line of `frozen/checker-frozen-digests.txt` fails by design after its commit, the one
for `programs/r1293_selftest.py`; see the first deviation below.

The findings were frozen while the replay of the trace modules was still running, so
that the review could be written beside it.
`frozen/findings.txt` says so and depends on none of it;
`frozen/replay-addendum.txt` holds what the replay reached.

## Deviations From the Plan

- **The self-test was amended after the checker freeze; the checkers were not.** The
  repository's gate against JavaScript in Python reads Lean's `=>` inside a Python string
  as an arrow function, so the two Lean fixtures of `r1293_selftest.py` moved, byte for
  byte, into `programs/fixtures/`. `programs/r1293_selftest.frozen.txt` is the frozen
  file (SHA-256 `89d697dc...e0c4`, as `checker-frozen-digests.txt` lists it); the amended
  program writes the same `out/selftest.json`, whose frozen digest still checks.
  `r1293_lean_audit.py` and `r1293_upper.py` are unchanged.
- Three programs were written after the source was read and are not clean-room:
  `r1293_known_packings.py`, `r1293_counts.py` and `r1293_transcribed.py`. Each says so
  in its docstring.
- The plan expected at most a reading of the author’s negative test (K7). A toolchain
  was reachable, so the lane ran its own copy of that test, `R1293Reject.lean`.
- The plan did not foresee a second kernel.
  The toolchain ships `leanexport` and `nanoda_bin`, and both were used, on the core and
  on 15 obstruction theorems.
- The trace modules were not taken smallest first throughout: after 15 modules the
  obstruction modules were moved ahead of the leaves, because each closes whole classes.
- The author’s `verify.py`, `reject.py`, `prepare.py` and every other script were not
  run. `verify.py` and `reject.py` were read in full; the generators were not read.
- A full build was not attempted.
  The first build command, one `lake build` of all core modules, was stopped by the lane
  after 29 minutes, 17 of them inside one module (`Shared1280`), and replaced by builds
  of the prerequisites smallest grid first.

## Programs

All Python is standard library only.
The frozen ones read nothing of the source’s programs.

- `programs/r1293_lean_audit.py` (frozen) reads Lean modules as Git blobs at a commit,
  strips comments and strings, follows imports from a root, and counts escape tokens,
  `set_option` keys and external import roots.
  `python3 -I r1293_lean_audit.py --repo CLONE --commit SHA --brief --json OUT ConjectureLab.SquarePacking18`.
- `programs/r1293_upper.py` (frozen) checks a packing with coordinates in `Q(sqrt d)`
  exactly: unit directions, containment, one separating edge normal per pair.
  `python3 r1293_upper.py PACKING.json [--shrink E] [--nudge E]`.
- `programs/r1293_selftest.py` (frozen) runs the synthetic self-tests K0a to K0g and
  writes `out/selftest.json`.
- Reused unchanged, by digest, from
  [`../gold14526-1287-review-2026-12-16/`](../gold14526-1287-review-2026-12-16/README.md):
  `r1287_hitting.py` and `r1287_orbits.py`.
- `programs/r1293_known_packings.py` (after reading) places known optimal packings in
  the test box under all eight symmetries, finds the marks they leave unowned, and tests
  them against the header of every trace.
  It needs the traces, so it does not run from this packet alone.
- `programs/r1293_counts.py` (after reading) recounts classes, regions, blocks, leaves
  and trace commands from the Lean text.
- `programs/r1293_transcribed.py` (after reading) is control K6: the Lean predicate
  `Admissible` evaluated by polygon clipping in 120-digit decimals.
- `programs/R1293Conditional.lean` (after reading) is this lane’s Lean file.
  It imports no trace module and proves the exact side from the hypothesis that all 187
  classes are excluded, and the upper bound from nothing.
- `programs/R1293Reject.lean` (after reading) feeds a false trace of 8 bytes to both
  decoders.
- `programs/R1293Relabelled.lean` and `R1293Unaltered.lean` (after reading) feed
  `#check18` the source's trace `1ffe00.p18` with its mask replaced by the marks a real
  packing owns, and the same trace untouched.
- `programs/replay/` holds the scripts that installed the toolchain and drove the
  builds, as run, with the session's scratch directory written `/SCRATCH`:
  `install.sh`, `replay_driver.py` (the first, stopped build of the core),
  `replay_prereq.py`, `replay_leaves.py`, `second_kernel.py`, and `replay_summary.py`,
  which turns the log into the totals.

## Receipts

- `out/selftest.json`: K0a to K0g pass.
- `out/after-freeze/lean-audit-closure.json`, `lean-audit-all.json`: the token scan over
  the 390 modules of the closure and over all 468 Lean files.
- `out/after-freeze/construction.json`: the 18 poses of `Construction.lean`, transcribed
  by hand; `upper-accept.json`, `upper-K1-shrunk.json`: the exact checker’s verdicts;
  `K6-transcribed.json`: control K6; `identity.json`: `devtools.measure_identity`
  against `W-known-best-n018`; `six-tilt.json`: the six-tilt layout, for contrast.
- `out/after-freeze/marks-2000.json` and five `marks-2000-no-*.json`: the 21 marks and
  the K3 deletions; `hit-accept.json`, `hit-K3-*.json`, `hit-K4-w-0.98999.json`: the
  hitting checker’s verdicts.
- `out/after-freeze/classes-187.json` and two `classes-K5-*.json`: the source’s class
  masks and the K5 mutations; `orbits-k3-*.json`: the orbit counter’s verdicts.
- `out/after-freeze/counts.json`, `known-packings.json`: the inventory recount and the
  known-packing control.
- `out/replay/conditional-axioms.txt`: what Lean printed for `R1293Conditional.lean`.
- `out/replay/nanoda-*.json` and `nanoda-*.txt`: the second kernel’s configuration and
  output for three exports; `nanoda-export-digests.txt` their digests (the exports are
  44 to 79 MB and are not kept).
- `out/replay/reject-errors.txt`: the two kernel errors of the negative test;
  `relabelled.txt`: the relabelled trace refused and its unaltered control accepted.
- `out/replay/second-kernel-log.jsonl`: each obstruction theorem exported and checked by
  `nanoda_bin`, with the export's size and digest.
- `out/replay/replay-log.jsonl`, `replay-summary.json`: every module built here, its
  trace size, exit code and seconds, and the totals.

## For a Full Replay

From the asset, verified by digest, with elan and the pinned toolchain: build with
`lake build ConjectureLab.SquarePacking18` under `env -i` and `unshare -n`, then elaborate
`research/pack-18-squares/formal/Audit.lean` for the axiom report.
`out/replay/replay-summary.json` gives the seconds per megabyte of trace seen here, from
which the remaining modules can be sized.
A second-kernel pass is `leanexport MODULE -- CONSTANT` piped to `nanoda_bin` with the
configuration kept here.
