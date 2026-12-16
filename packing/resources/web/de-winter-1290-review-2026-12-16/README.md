# Issue #1290, Exact Values $s(k^2 - 6) = k$ and 796 Lower Bounds (Stage 4 Blind Review, 16 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md`](../../../../docs/project/reviews/review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md).

Subjects: folders `lower_bounds_dec16/` and `s94_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/9547af042c557afe7f5e7bd24967bef62097a892)
at commit `9547af042c557afe7f5e7bd24967bef62097a892`. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source’s files: each file read is pinned by byte length and
SHA-256 in `programs/source-pin.json` and `programs/source-pin-after-freeze.json`.
`programs/issue-1290.json` is the issue as read, and
`programs/issue-1290-comments.json` its one comment, of 12:17:32Z.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before the source was listed or cloned | `d32500551e` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and their first receipts frozen before any program of the source was opened | `29f753a4b9` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review was committed | `abc815c507` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` holds the findings and the deviations from the frozen plan.

## Programs

Nothing of the source is kept or imported.
The author’s programs ran only from the extracted copy, each after it was read in full.

- `programs/r1290_s94_check.cpp` is the clean-room checker of the $n = 94$ certificate:
  C++17 with 128-bit integers and no floating point, written from `NOTE.tex` and
  `FORMAT.md`. It decides the budget and the finite check of all 10,125 roots.
  `--scale-lines` and `--threshold` exist for the negative controls.
- `programs/r1290_s94_probe.py` evaluates the $n = 94$ charge system from its definition
  at single poses. It measures and decides nothing over the continuum. Its `search` mode
  was corrected after the checker freeze; the findings freeze binds the corrected file.
- `programs/r1290_tables.py` checks `best.csv` and `comparison.csv` against the record
  on `main` over every row, including the contradiction check against every upper bound.
- `programs/r1290_k6_probe.py` rebuilds the side-$k$ measures for $12 \le k \le 31$ from
  `FundedData.lean`, recomputes every total and margin, and probes single poses. It was
  written after the checker freeze and before the author’s programs for those sides were
  opened.
- `programs/r1290_s115_mass.py` and `programs/r1290_shifted_accounting.py` recompute
  totals and budgets at $n = 115$, 75 and 114. They were written after reading the
  author’s programs.
- `programs/r1290_grid_cleanroom.py` points the clean room of the
  [review of #1246](../de-winter-1246-review-2026-12-14/README.md) at an area
  certificate of this folder. It imports that packet’s programs unchanged.
- `programs/r1290_controls.py` runs the ten mutants and the author’s rejection tests.
- `programs/r1290_pin.py` pins files by length and digest. It decides nothing.

## Receipts (`out/`)

| Receipt | Outcome | Summary |
| --- | --- | --- |
| `s94-cleanroom-check.json` | PASS | four parts, 10,125 roots, 1,721,293 paid leaves, margin 6,983,424 |
| `s94-format-examples.txt`, `s94-traced-roots.txt` | PASS | the three worked examples of `FORMAT.md` reproduce; the 36 traced roots |
| `s94-leaf-poses.json` | PASS | 29,874 exact poses in 4,979 leaves, true payment at least the certified bound |
| `s94-grid.json` | consistent | closed grid tiles at least $T$, open tiles below |
| `s94-search.json` | measured | 150,000 poses, none below $T$ |
| `s94-probe-selftest.json` | PASS | control K0 |
| `k6-probe.json` | PASS | totals and margins for $k = 12$ to 31; grid and pose probes at 12, 13, 20, 31 |
| `s115-mass.json` | PASS | total 114,999,519,768, margin 480,232 |
| `shifted-75-accounting.json`, `shifted-114-accounting.json` | PASS | margins 1,505,084 and 6,112,940 |
| `grid-premises-106-326.json`, `grid-premises-106-326-claimed-side.json`, `grid-premises-19.json` | PASS | exact totals below the count; 67 exact poses each, none below 1 |
| `grid-decide-106.json`, `grid-decide-106-board.json` | DECIDED | $s(106) > 10.588294$ and $s(106) > 10.58833855$, by the clean room of #1246 |
| `grid-decide-326.json`, `grid-decide-326-board.json` | DECIDED | $s(326) > 18.198655$ and $s(326) > 18.19873847$, by the same |
| `grid-decide-19-undecided.txt` | undecided | the decision at $n = 19$ stopped at the 30-minute cap |
| `tables.json`, `tables-main-2c49c014e2.json` | PASS | the table checks at `main` `8bfbcad106` (with self-tests) and at `2c49c014e2` |
| `replay-s94-check.log`, `replay-s115-verify.log`, `replay-k12-31-verify.log`, `replay-s75-verify.log` | PASS | the author’s four programs, offline |
| `controls.json` | PASS | 10 of 10 mutants refused; the author’s 12 rejection tests pass |

## How to Re-Run

Extract the two folders at the pinned commit into `$SRC` with `git archive`, then from
`programs/`, with `$PY` the project interpreter and `$OUT` a scratch directory:

```bash
g++ -O2 -std=c++17 -o "$OUT/s94" r1290_s94_check.cpp
for p in 0 1 2 3; do "$OUT/s94" "$SRC/s94_proof/certificates" $p 4; done
"$PY" -I r1290_tables.py "$SRC/lower_bounds_dec16" /path/to/packing "$OUT/manifest.json" --selftest
"$PY" -I r1290_k6_probe.py "$SRC/lower_bounds_dec16/analytical/eighteen" 60000 1290 12 13 20 31
"$PY" -I r1290_grid_cleanroom.py ../../de-winter-1246-review-2026-12-14/programs "$OUT/build" "$OUT/grid.json" \
  --decide "$SRC/lower_bounds_dec16/smallgrid/grids/G106_10.588294.txt:106:10.588294"
"$PY" -I r1290_controls.py "$SRC" "$OUT/s94" "$OUT/mutants" "$PY" "$OUT/controls.json"
```

`manifest.json` is the published manifest of the `corpus/n-325-1024/witnesses/v1`
partition, SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
