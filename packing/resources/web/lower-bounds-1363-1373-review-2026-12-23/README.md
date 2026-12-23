# Issues #1363 and #1373, Mark-Cover Lower Bounds at 29, 41 and 42 (Stage 4 Blind Review, 23 December 2026)

Plan, clean-room checkers, controls and receipts of blind stage 4 review lane `lane-rlb`
(bead `think-ofdu`) for
[`docs/project/reviews/review-2026-12-23-de-winter-1363-kim-1373-lower-bounds-n29-n41-n42.md`](../../../../docs/project/reviews/review-2026-12-23-de-winter-1363-kim-1373-lower-bounds-n29-n41-n42.md).

Subjects: issue [#1363](https://github.com/jlevy/squares/issues/1363) by Joost de Winter
(`s(29) > 5849/1000`) and issue [#1373](https://github.com/jlevy/squares/issues/1373) by
Yubin Kim (`s(29) > 589/100`, `s(41) > 137/20`, `s(42) > 69/10`). `pins.json` gives each
source’s repository, commit, tree, licence and the SHA-256 of every file as fetched.

**No file of either source is retained here.** #1363’s subtree is MIT-licensed and is
pinned by commit; #1373’s repository has no licence, so nothing in it may be copied. The
mark sets the checkers read are regenerated from the sources with `programs/rlb_marks.py`
and are identified below by digest.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and both issues as read, frozen before either repository was fetched | `82d7e06315` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and self-test receipt, frozen before any program of either source was opened | `264e6d95c4` | `frozen/checker-frozen-digests.txt` |
| Findings and every receipt, frozen before the review prose | `df9f6efc93` | `frozen/findings-frozen-digests.txt` |

Verify from this directory with `sha256sum -c frozen/<file>`.

Between the first two freezes this lane read only the sources’ prose and data: the two
`README.md` files, #1363’s paper source, `SHA256SUMS`, `expected.txt`, `crosscheck/expected-48.txt` and `replay.txt`,
and #1373’s three certificate files. `frozen/findings.txt` lists what was decided and
where the work left the plan.

## Programs

Frozen before the sources’ programs were opened; standard library only.

- `programs/rlb_marks.py` writes a mark set in this lane’s format, centred, in
  millionths, sorted by `(y, x)`. `a OUT` holds #1363’s nine tabulated marks and expands
  them by symmetry; `kim CERT.json OUT` converts a #1373 certificate and checks that its
  half rows regenerate its mark list.
- `programs/rlb_cover.py` decides exactly, in rationals, whether every unit tile of the
  board has a mark strictly inside it. It accepts triangles with edges below 1, wall
  trapezoids whose quartic is positive on `[0, 1]` by a Sturm sequence, and corner
  rectangles, subtracts them from the domain of feasible centres with the polygon
  routine of `r1287_hitting.py` on `main` (loaded by path, digest-checked), and reports
  the area left. `--mode pocket` is #1363’s case: it also checks the two-diagonal lemma
  and the constants of the pocket argument. `--probe N` samples poses and re-evaluates
  every hit and miss exactly.
  `python3 -I rlb_cover.py MARKS.json --mode full|pocket --r1287 PATH [--probe N] [--out F]`.
- `programs/rlb_exclude.cpp` is this lane’s exclusion engine: exact `int64` and
  `__int128` arithmetic, 48 angle intervals on its own grid, outward lattice rounding,
  its own propagation order and split rule. It reads marks and classes on standard input
  and prints `EXCLUDED` or `OPEN` per class. Built with
  `g++ -std=c++17 -O2 -Wall -Wextra`, no warnings.
- `programs/rlb_run.py` drives it. `classes` finds the symmetries of a mark set and
  counts classes by enumeration and by Burnside’s lemma; `exclude` runs a stride and
  offset of the class list under a node cap and a wall cap; `witness`, `k1` and
  `synthetic` are controls K3, K1 and K3d with K4a. `--out` precedes the subcommand.
- `programs/rlb_selftest.py` runs the synthetic self-tests K0a to K0g and wrote
  `out/selftest.json` (`"all_pass": true`) before the freeze.

Written after the checker freeze; none decides a class or a cover.

- `programs/rlb_author_map.py` translates class indices between this lane’s mark order
  and a source’s, checks that #1363’s representatives hit each of this lane’s classes
  once, and writes the standard input of #1373’s `mark_prover` for a declared sample.
- `programs/rlb_perturb.py` writes the three perturbed mark sets of control K2.
- `programs/rlb_continue.py` gives the classes a stopped run did not reach to the
  frozen `run_engine`, with the same node cap.
- `programs/rlb_similarity.py` measures how much of one C++ source reappears in another
  with names and comments removed (finding F2).

Main’s other clean-room cover checkers were not reused: `r1132_cover.py` is written for
one author’s mark layout, and `r1260_cover.cpp` decides a rectangle-measure certificate,
a different method.

## Mark Sets

| File | From | SHA-256 |
| --- | --- | --- |
| `marks-A.json` | `rlb_marks.py a` | `d7cfd6ed214d55fb9a26a56c0882f80675faa9780a3ea3f7cbb744abd3ceeee9` |
| `marks-B29.json` | `rlb_marks.py kim cert_n29_L5890200.json` | `42746892f785620f68fcbc9ba4e56046f7105a4b22920fdd9407d9a5331080e1` |
| `marks-B41.json` | `rlb_marks.py kim cert_n41_L6850200.json` | `f70e2d9caeba2bfa406f44462250ea452414c9509d1ee522bcea0ed243dad1cb` |
| `marks-B42.json` | `rlb_marks.py kim cert_n42_L6900200.json` | `95093ffd8626dba857c9e005cfc228e77bb33064011066eb23792810ab80f338` |

## Receipts

All under `out/`. A is #1363’s claim; B29, B41 and B42 are #1373’s.

- `cover-{A,B29,B41,B42}.json`: the cover decided exactly, with a probe of 200,000 poses.
- `classes-*.json`: symmetries, class counts two ways, and the digest of the class list.
- `exclude-A-sample.json` and `exclude-A-offset{1,2,3}.json`: all 1,255 classes of A,
  as the declared sample and the three other residues of stride 4.
- `exclude-B29-sample.json`, `exclude-B41-sample.json`: the declared samples, complete.
- `exclude-B42-sample.json` and `exclude-B42-sample-continued.json`: the declared sample
  for 42, stopped by the 25-minute wall cap and continued once.
- `author-1363-map.json`, `author-1363-verify.log`: #1363’s `verify.py --compare` in
  full and its ledger mapped onto this lane’s classes.
- `author-1373-geometry.log`, `author-1373-mark_prover-{29,41,42}.txt`: #1373’s exact
  geometry auditor in full and its `mark_prover` on the declared samples.
- `k1-*.json`, `k2-*.json`, `k3-*.json`, `k3d-k4a-synthetic.json`, `k6-*.json`: the
  controls of `programs/controls-plan.json`.
- `similarity-*.json`: the token comparison of finding F2, with this lane’s own engine
  as the baseline.
- `selftest.json`: K0, frozen with the checkers.

## Cost and a Full Replay

About 56 CPU-minutes of a 4 CPU-hour allowance: 37 for this lane’s exclusion runs (A 7.0,
B29 2.0, B41 8.3, B42 20.1), 12 for the sources’ programs, and the rest for trials before
the freeze, covers and controls. The host was shared, with a load average of 12 to 38 on
four cores, so wall times were several times the CPU times; the two runs for 42 stopped at
the 25-minute cap with 107 of 301 sampled classes decided.

A complete replay of #1363 is 90 CPU-seconds with the source’s program and 421 with this
lane’s, and both were done. A complete replay of #1373 is about 5.3 CPU-hours with the
source’s `mark_prover` by the source’s own figures, and was not done.

That replay was run later the same day by lane `lane-p1373` (bead `think-t99g`), with
the source’s engine on every class and this lane’s engine on part of them.
Its programs and receipts are in
[`replay-1373-2026-12-23/`](replay-1373-2026-12-23/README.md), and its tables are the
addendum of the review.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
