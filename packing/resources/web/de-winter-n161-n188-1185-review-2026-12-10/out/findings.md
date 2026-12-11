# Lane r1185: Findings as Frozen

Written after both decisions, the controls and the source's replay; before reading
`packing/frontier/n-161.md` and `n-188.md` beyond their lower-bound blocks and before
looking at the open issues for the two counts.

## Verdict

Mathematically sound; no gap found. Both bounds are decided in full by this lane's
clean-room checker over the whole pose space, using no step of the source's chain and no
registered result.

| Claim | Status | Evidence |
| --- | --- | --- |
| `s(161) > 128646284261/10000000000` | decided | `decide-161.json.gz`: premises true, 576 of 576 cells, 174,004 leaves, least accepted bound 1.0000000032 |
| `s(188) > 346612557/25000000` | decided | `decide-188.json.gz`: premises true, 676 of 676 cells, 210,303 leaves, least accepted bound 1.0000000005 |
| The decided density is the source's final density | decided | `post-161.json`, `post-188.json`: same rectangles and densities exactly, scale and total as certified |
| The lifted fields cover their `T1` boards (the source's step 5) | decided | `lift-161.json.gz`, `lift-188.json.gz`: 576 and 676 cells |
| The source's replay passes on this host | replayed only | `source-replay.log`, `source-replay.json` |
| The source's steps 1 to 6 and kernel as arguments | read only | the review's Scope lists what was read |
| Exact unit squares at random poses | sampled | 3,000 a count, none below 1 |

Against the register by exact value: T-375 holds `s(161) >= 64319/5000` and
`s(188) >= 138637/10000`; the claims exceed them by `8284261/10000000000` and
`20057/25000000`.

## Findings

All six are notes.

- F1, licence: the archive carries no licence file; the repository's `LICENSE` is MIT,
  copyright 2026 Joost de Winter. The base density under
  `lower/wall-lower-bounds/geometry/source/` derives from Hiroaki Hosono's covering
  density and comes with no licence text, where the archive of issue 1177 carried a
  `HOSONO-LICENSE`.
- F2, packaging: the replay imports NumPy and SciPy through search helpers
  (`dec09_lift_slit.py`, `dec09_cell_direct.py`, `dec09_cell_pilot.py`,
  `wall_dec09_crop.py`); the checks themselves use rationals and the integer kernel.
- F3, packaging: twelve modules named by lazy imports on search paths are absent
  (`inset_lift_columns`, `inset_fit_numeric`, `inset_failures`, `inset_circle`,
  `marker_budget`, `dec09_counterexample`, `dec09_mixture`, `wall_dec09`,
  `seven_manycuts`, `study`, `continuation`, `boundary_frontier_seven`), and
  `registered_transfer.py` can fetch inputs from GitHub. The replay ran with an empty
  environment and needed neither.
- F4, record: `opening` in each slit certificate (12.8640084261, 13.86370228) is the
  author's earlier private endpoint, asserted against
  `lower/opening-lower-endpoints.json`; it plays no part in the proof. The register
  comparison in `public-comparison.json` is exact and names the blobs on `main`.
- F5, sharpness: least exact unit-square capture found 1.00180 (161) and 1.00247 (188);
  one marker row can be removed without changing a verdict; strips four times wider are
  still decided on the cells that meet the far strip. Neither claim is at the limit of
  its field.
- F6, method: the claim is a statement about one explicit density a count and can be
  decided without the chain, in about 20 CPU-minutes a count.

Not findings: every entry point of the source refuses to run with assertions disabled,
so its `assert` checks cannot be optimised away by `python -O`; the archive holds no
compiled executable; `SHA256SUMS` lists every other member and all match; the near strip
is covered by the reflection that carries it to the far strip.

## Controls

K0a to K0d (self-tests, 40 of 40), K2a, K2b, K3b, K3c, K4 and K6 behaved as the plan
expected. K1 found no refusing strip width; an empty margin of `w` outside the board is
refused by exact wall squares. K3a's exact witness below 1 was found at three of four
cells (161) and two of four (188); its frozen pass criterion, a refutation at every
sampled cell, is recorded false because the interior keeps more than 1%. K3d: the total
is wrong after each removal; no marker row is needed at the claimed side; a fitted patch
is needed in two of three tries (161) and one of three (188). K5 was run on the whole
board (the lifted-field rows above).

## What Did Not Go to Plan

- The 1177 box bound was too weak for these fields and was replaced by a
  Brunn–Minkowski corner bound before the checker freeze; K0c changed with it.
- The frozen controls program stalled in K3a and was replaced by a bounded variant
  written after the freeze.
- K3d's first run matched no fitted patch and was rerun with the patches moved into the
  field's coordinates.
- `lowest_exact_unit_squares` is a search heuristic, not a minimum; the least captures
  quoted are the least found.

## Cost

About 4.8 CPU-hours of this lane's 12: self-tests and trials 1.1, the two
decisions 0.74, the two lifted fields 0.78, controls 0.6, post-freeze checks 0.47, the
source's replay 1.09.
