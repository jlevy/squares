# Issue #1309, $s(75) = 9$ and a Rectangle Bound (Stage 4 Blind Review, 16 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-karakus-1309-s75-and-rectangle-bound.md`](../../../../docs/project/reviews/review-2026-12-16-karakus-1309-s75-and-rectangle-bound.md).

Subject:
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/a0a6adbc963ba07b7c18cc302a6dae1e37911ae8)
at commit `a0a6adbc963ba07b7c18cc302a6dae1e37911ae8`: the folder
`verification/external/six-deletions/`, the paper
`papers/six-deletions-from-a-square-grid.tex` and the Lean modules under
`SquarePacking/Finite/`. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source’s files: each file read is pinned by byte length and
SHA-256 in `programs/source-pin.json` and `programs/source-pin-after-freeze.json`.
`programs/issue-1309.json` is the issue as read, `programs/issue-1309-comments.json` its
one comment, of 20:47:35Z, and `out/issue-1309-comments-reread.json` the same list read
again at 22:08Z.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before the source was listed or cloned | `b3db61882a` | `frozen/plan-frozen-digests.txt` |
| Clean-room programs and their first receipts frozen before any program of the source was opened | `aee889ea8d` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review was committed | `b6d9134189` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` holds the findings and the deviations from the frozen plan.

## Programs

Nothing of the source is kept or imported.
The author’s programs ran only from the extracted copy, each after it was read in full.

- `programs/r1309_nine_check.cpp` is the clean-room checker of the side-nine
  certificate: C++17 with 64-bit and 128-bit integers and no floating point, written
  from Section 7 of the paper.
  It decides the budget and the payment over 96,000 root boxes.
  `--T`, `--scale-lines`, `--cell` and `--max-nodes` exist for the controls, `--dump`
  writes sampled leaves, and `--skip-budget` exists for the synthetic self-test only.
- `programs/r1309_cover.py` runs the checker in four parts and writes one receipt with
  the forest identity.
- `programs/r1309_nine_probe.py` evaluates the side-nine charge system from its
  definition at single poses, with its own expansion of the selector images.
  It needs NumPy, so it runs under the project interpreter.
  It measures and decides nothing over the continuum.
- `programs/r1309_rect_mass.py` rebuilds the line arrays of the rectangle measure on any
  board and checks every stated mass in exact integers.
- `programs/r1309_pin.py` pins files by length and digest.
  It decides nothing.

Four programs were written after the checker freeze, when the source’s programs had
been read:

- `programs/r1309_images_compare.py` compares the author’s 52,104 selector images with
  the probe’s.
- `programs/r1309_overflow_bounds.py` bounds the integer intermediates of `cover.cpp`
  and `cross.cpp` from their constants.
- `programs/r1309_rect_probe.py` samples tile payments under the rectangle measure by
  convex clipping.
  It is not blind and it proves nothing; it can refute.
- `programs/r1309_pointwise_compare.py` recomputes, at single poses of the side-nine
  board, line payments from the tile’s vertices and selector payments over a fan of
  directions, against the chord formula and the seven-direction test of the probe.

## Receipts (`out/`)

| Receipt | Outcome | Summary |
| --- | --- | --- |
| `probe-selftest.json`, `synth.json`, `synth-checker.txt` | PASS | control K0: the probe on exact cases; the checker on synthetic uniform lines passes below the least payment and stops undecided above it |
| `nine-account.json` | PASS | costs 65,522,775,876 and 9,281,277,632, both margins, symmetry, 52,104 images |
| `nine-cleanroom-cover-primary-threshold.json` | PASS | $T = 997{,}950{,}000$: 96,000 roots, 13,630,390 boxes, 6,862,249 paid leaves, 946 empty, none undecided |
| `nine-cleanroom-cover.json` | PASS | $T = 997{,}400{,}000$: 11,378,334 boxes, 5,736,221 paid leaves, 946 empty, none undecided |
| `nine-leaf-poses.json`, `nine-leaf-sample.sha256` | PASS | 9,160 exact poses in 1,145 leaves, true payment at least the certified bound |
| `nine-grid.json`, `nine-fixed.json` | consistent | closed grid tiles at least $T$, open tiles below; six named poses |
| `nine-search.json` | measured | 60,000 poses, none below $T$; least 1,000,000,878 at the corner tile |
| `nine-cleanroom-mutants.txt` | refused | four mutants of this review’s checker |
| `nine-images-compare.json` | PASS | the author’s images equal this review’s as multisets |
| `nine-pointwise.json` | PASS | 200 poses: line payments by clipping agree with the chord formula; no selector copy passes the seven directions and fails on a fan of 401 |
| `overflow-bounds.json` | PASS | 36 bounds within type; least headroom a factor of 1.9 |
| `rect-mass.json` | PASS | eight boards at $G\,ab - 6{,}258{,}339{,}660$; wall, corner and line-58 accounts |
| `rect-probe.json` | measured | 1,521,680 poses on six boards, none below $G$; the mutant is seen at $G - 199.9$ |
| `upstream-compare.txt` | measured | 19 of 21 vendored files identical to the origin at `9547af04` |
| `replay-nine-verify.log`, `replay-nine-crosscheck.log` | PASS | the author’s two side-nine drivers, sanitized: 10,847,758 and 14,129,306 boxes |
| `replay-uniform-verify.log` | PASS | the author’s `verify.py`: corner, six large-slope and six small-slope wall parts |
| `replay-all-inputs.txt` | PASS | `all.py --inputs`, byte-identical to `inputs.txt` |
| `replay-all.log` | PASS | the author’s `all.py`, unsanitized, 875 s: the uniform check, both side-nine checkers and de Winter’s three earlier checkers for sides 10, 11 and 12 to 31 |
| `author-checker-mutants.txt` | refused | scratch copies of `cover.cpp` and `cross.cpp` with the threshold raised or the lines scaled by 99/100 stop undecided; the unchanged copy passes |

## How to Re-Run

Extract the pinned commit into `$SRC` with `git archive`, then from `programs/`, with
`$PY` the project interpreter and `$OUT` a scratch directory:

```bash
NINE="$SRC/verification/external/six-deletions/nine"
EIGHTEEN="$SRC/verification/external/six-deletions/upstream/analytical/eighteen"
g++ -O2 -std=c++17 -o "$OUT/nine" r1309_nine_check.cpp
"$PY" -I r1309_cover.py "$OUT/nine" "$NINE" "$OUT/cover.json" 4 --T 997950000
"$PY" -I r1309_nine_probe.py account "$NINE"
"$PY" -I r1309_nine_probe.py search "$NINE" 997950000 60000 1309
"$PY" -I r1309_rect_mass.py "$EIGHTEEN" 14,14 15,15 14,20 26,18 40,14 31,31 14,100 57,33
"$PY" -I r1309_rect_probe.py "$EIGHTEEN" 1309 20000 14,14 15,14 14,17 17,17 16,19 26,18
```

The cover takes under three minutes on four workers.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
