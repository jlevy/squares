# Issue #1379, Six Lower Bounds at 832 to 953 and a Wider Contraction Range (Stage 4 Review, 23 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-23-cyanseek-1379-contraction-bounds.md`](../../../../docs/project/reviews/review-2026-12-23-cyanseek-1379-contraction-bounds.md).

Subject: [jlevy/squares#1379](https://github.com/jlevy/squares/issues/1379), resting on
[cyanseek/square-contraction-bounds](https://github.com/cyanseek/square-contraction-bounds/tree/89fe5c63d4ce3cc1a78efbaeb4272b9ee59dd4de)
at commit `89fe5c63d4ce3cc1a78efbaeb4272b9ee59dd4de`, with the licence and notice of
commit `5ee4e41406d1ab39dd6e3eb5ea10294ce7fcd809` (MIT). Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source’s files: each is pinned by byte length, Git blob and
SHA-256 in `out/custody.json`. It keeps the issue as read
(`programs/issue-as-read.json`), the six rows of `bounds.csv` transcribed as strings
(`programs/source-rows.json`), and what the source’s two programs printed here
(`out/source-check.stdout.txt`, `out/source-board_check.stdout.txt`).

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any file of the source was opened | `3515556f40` | `frozen/plan-frozen-digests.txt` |
| The two checkers and their receipts on the inputs `main` holds, frozen before the source’s proof, witnesses or programs were opened | `41fd871db3` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `c60b8abb85` | `frozen/findings-frozen-digests.txt` |
| One finding and its program added while the prose was drafted | with the review | `frozen/addendum-digests.txt` |

`frozen/findings.txt` lists the findings and the deviations from the plan;
`frozen/findings-addendum.txt` holds finding F7, which came after that freeze.

## Programs

Frozen before the source was opened:

- `programs/r1379_board.py` rebuilds Vachharajani’s periodic measure on $[0, k]^2$ from
  `incumbent.board.json` and computes the aggregates de Winter’s note uses ($A$, $V$,
  $S$, $G_0$, the line integral, the total mass) in exact arithmetic.
  The side-23 decoding is `load_board_independent` of the
  [#1331 packet](../vachharajani-1331-review-2026-12-19/README.md)’s
  `cleanroom_1331.py`, loaded in place after its digest is checked.
- `programs/r1379_theorem.py` holds the note’s inequality and checks, in `Fraction`
  arithmetic: the general statement as two affine inequalities and a guard; the two
  corollary rows; the reproduction of `T-458`’s quadratic, table and range; the negative
  controls; this lane’s own parameter search at the six counts; and, with `witness`,
  rows of $(n, k, d, w, \beta, L)$.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.

Written afterwards; neither decides whether a claim of the issue is true:

- `programs/r1379_followup.py` writes the standing values on `main`
  (`out/standing.json`), the reach of the inequality along the guard boundary
  (`out/supremum.json`) and the comparison with the source’s printed output
  (`out/source-comparison.json`).
- `programs/r1379_t180.py` compares the issue’s statements with Hosono’s closed form
  (`T-180`), using `devtools.assemble_n1024_lower_bounds` (`out/t180-comparison.json`).

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$BOARD` the board of
`pj-mathematician/square-packing-proofs` at `e544dcb0c196`
(`k2minus7-family/board/incumbent.board.json`, SHA-256
`923dac7316257cad3248797fb6646a9b252202c57d8a1011e7e0d46c343fc3e8`), and this directory
as the working directory:

```bash
$PY -I programs/r1379_board.py $BOARD \
    ../vachharajani-1331-review-2026-12-19/programs/cleanroom_1331.py \
    out/board-aggregates.json --sides 29 30 31 32 33 34 42 52
$PY -I programs/r1379_theorem.py all out/theorem.json \
    --receipt-1352 ../de-winter-1352-review-2026-12-20/out/cleanroom_audit.json
$PY -I programs/r1379_theorem.py witness programs/source-rows.json out/witness.json
```

The first takes about 3 seconds and the second about 30. Each exits 0 only when every
check passed and every control behaved as planned.
The follow-up programs state their own command lines in their docstrings;
`r1379_t180.py` takes about 4 minutes.

## Receipts

| File | Holds |
| --- | --- |
| `out/custody.json` | both pins, every file’s size, blob and SHA-256, the inputs `main` holds, how the source’s programs were run |
| `out/board-aggregates.json` | the aggregates at eight sides and 76 checks |
| `out/theorem.json` | the general statement, the rows, the `T-458` reproduction, the controls, this lane’s search |
| `out/witness.json` | the six rows of the source, with both line reserves, and control N7 |
| `out/standing.json` | what `main` holds at the six counts and the exact gains |
| `out/supremum.json` | the largest sides found along the guard boundary |
| `out/source-comparison.json` | the source’s printed slacks and margins against this lane’s |
| `out/t180-comparison.json` | where the statements exceed `T-180` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
