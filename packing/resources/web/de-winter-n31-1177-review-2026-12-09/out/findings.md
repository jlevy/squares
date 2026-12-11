# Lane r1177: Findings, Frozen Before the Register Was Read

Written after every run below and before `packing/frontier/n-031.md`, `results.yaml`
(beyond T-366's claim) or any earlier review of a de Winter lower-bound package was
opened. Status words: *decided* (this lane's programs proved it over the whole stated
set), *sampled*, *replayed only* (the source's program reproduced its own receipt here),
*read only*.

## Verdict

The mathematics is sound and no gap was found. Given T-366's coverage of every unit
square inside the old board, thirty-one unit squares do not fit in the closed square of
side 11956481/2000000, so s(31) > 5.9782405.

## (a) The reduction: decided by argument, its new part decided by computation

- T-366 proves, on its net of 5,925 half-angle tangents, that the core of side
  99993/100000 centred anywhere in the per-bin domain captures at least 1; with N1 to N3
  and the quarter turn that gives every closed unit square inside the closed old board
  K = [0, 2989/500]^2 measure at least 1. "Contained within the old board" is exactly
  that hypothesis. This lane did not re-decide T-366; it rests on the register's record.
- A unit square inside the new board K' is inside K or crosses a wall of K. Fold it and
  turn it: its centre lies in the upper right quadrant and a coordinate of it exceeds
  L - rho(t). Corner squares (crossing two walls) are in that set. Nothing else exists.
- The source's checker decides exactly that set: `boundary.header` puts the crossing
  coordinate in [L - max_half, L + pad - half(lo)] and the other in [L/2, L + pad -
  half(lo)], for both axes. *Decided* for all 4,988 jobs (`source-boxes.json`: direction,
  unit side, octagon inside every square of the interval, centre box).
- This lane's own domain W(bin) is the full-length strip on the right wall, the union
  of the source's two axes under the quarter turn. *Decided*: 5,467 bins of T-366's net
  with its core, and the other 457 bins cut into 7,318 pieces with cores 1 - (width);
  12,785 intervals, covering [0, 41422/100000] with no gap; least accepted bound
  1.00000000017; 6,612,068 boxes; 213 CPU-seconds (`assemble.json`).

## (b) The field: decided

The same T-366 field (byte-identical candidate, SHA-256 d5b8d54a…52d7), every mass times
(31 - 10^-9)/(31 - 10^-5), embedded concentrically; not dilated, nothing added. Total
30999999999/1000000000 < 31, exact. The raise is not needed: the unraised field is
decided over the whole wall region too (`unscaled-summary.json`).

## (c) The 4,988 intervals

- The package holds their count and a digest, not the list. The list was obtained by
  replaying the source's checker with one added dump line; it has 4,988 rows (3,484 on
  axis 0 and 1,504 on axis 1, levels k = 384 to 2,519,424) and regenerates the digest
  b7f925aa…8880. *Replayed only* for the kernel's own bounds (octagon captures).
- Cover: *decided*. Each axis's spans cover [0, 41422/100000] exactly, no gap.
- Each interval's statement about unit squares: *decided*, all 4,988 mapped onto this
  lane's decided bins. The kernel's numeric bounds: *sampled*, 128 rows at 384 exact
  poses, none below the row's bound (`source-sample.json`); the tightest is the corner,
  source bound 1.0000066527 against exact 1.0000383374.

## (d) Rounding and strictness: decided for this lane's programs, read only for the source's kernel

Every bound of this lane is a lower bound (outward binary64, exact rationals for every
refusal). The source's kernel rounds rectangles inward and densities down and accepts on
integer comparisons; read, not re-proved. The closed board is excluded, so the bound is
strict because s(31) is attained.

## (e) Controls

- K0a, K0b, K0c, K2a, K3a, K4, K6 as planned: pass. K1: the first rung, eta times
  101/100, is already refused with an exact unit square (0.99951).
- K3b and K3c: the frozen control program refused its own one-node bin at node 0
  (PREMISE_FAIL, a harness defect: the bin started below 0). Repeated after the freeze
  with the bin [0, 10^-12]: both refused, and a sharper single-row mutation too
  (`controls-axis.json`).
- K2b on the source's list: a removed interval (first, interior, last) and an end moved
  inward by 1/1007769600000 each leave a reported gap, on both axes.
- K5: the unraised field is decided.
- Deviation: bin 5924 of T-366's net lies wholly above tan(pi/8) and holds no folded
  square (VACUOUS); 5923 was used where the plan named 5924.
- Whole-decision ladder (after the freeze): eta times 101/100, 102/100, 105/100, 11/10
  and 3/2 are each REFUTED by an exact unit square inside the larger board.
- The sharp place is the axis-parallel square in the corner of the new board: exact
  capture 1.0000383374 at the claimed side; first below 1, on a grid of 10^-9, at side
  5.978240675, 1.75e-7 above the claim (0.07% of the gain). The source's own checker is
  unresolved at 5.978241 and 5.978245.

## Findings about the package

- F1 (minor). `python3 verify.py` cannot pass as published: `SHA256SUMS` names
  `ISSUE.md`, which the archive does not contain (`verify.py` lines 9-12).
- F2 (minor). The archive ships two executables and two generated C++ files that
  `SHA256SUMS` does not list; `tools_for()` (`weighted_wall.py` lines 30-33) compiles
  only when `batch` is absent, so an extraction that keeps mode bits runs the unhashed
  binary instead of recompiling. Reviewed with them removed; the regenerated C++ equals
  the shipped C++.
- F3 (minor). No list of the 4,988 intervals is published, only a count and a digest
  over rows that include the native search's work counters.
- F4 (note). The pin of the base field, the cover check and the comparison with the
  receipt are `assert` statements (`n31_shell.py` lines 30, 62; `boundary.py`
  `check_cover`), which `PYTHONOPTIMIZE` or `-O` removes.
- F5 (note). Credit and AI disclosure differ between the issue and the README.
- F6 (note). The mass raise is unnecessary.
- F7 (note). The gain is 99.93% of what this field can give when embedded
  concentrically.
