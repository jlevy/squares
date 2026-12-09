# zengxiaohan66-ui’s Four-Tilted-Squares Requirement for $n = 18$ (#1131): Stage 4 Mathematical Review

**Date:** 2026-12-06 UTC. **Subject:** the conditional case-exclusion claim of issue
[#1131](https://github.com/jlevy/squares/issues/1131) by `zengxiaohan66-ui`, backed by
[zengxiaohan33/n18-at-least-four-tilted](https://github.com/zengxiaohan33/n18-at-least-four-tilted/tree/a0b24b275c08f97933ad5fca8af9ec82302e640a)
at the pinned commit `a0b24b27` (`a0b24b275c08f97933ad5fca8af9ec82302e640a`): any
packing of 18 unit squares with pairwise disjoint interiors inside a square of side
$L = 60286/12500 = 4.82288$ (boundary contact allowed) has at least four squares whose
edges are not parallel to the container.
Combined with Mats Gustafsson’s 1981 four-tilted-square packing at
$H = (7 + \sqrt{7})/2 \approx 4.8228756555 < L$, four is both necessary and sufficient
at side $H$. The unrestricted minimum side $s(18)$ remains open.

**Reviewed at:** `main` at `bdd69cf792` and the source pin
`a0b24b275c08f97933ad5fca8af9ec82302e640a`.

**Reviewer:** Gemini (Google), an AI reviewer at the strongest tier and high reasoning,
operating as blind stage 4 review lane `r1131-1206` (bead `think-3huz`). Programs and
receipts are retained in
[`packing/resources/web/zeng-n18-1131-review-2026-12-06/`](../../../packing/resources/web/zeng-n18-1131-review-2026-12-06/README.md).
This is an AI review, not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: sound geometric reduction and integer relaxation; 100% leaf-cover verified;
partial independent solver replay (135 of 574 leaves confirmed `INFEASIBLE` by
clean-room HiGHS MILP, 0 `FEASIBLE`; full 574-leaf replay blocked locally because
`ortools` is not installed in the project environment).**

- **The geometric reduction is complete and sound.** Every step from the $4 \times 4$
  interior-mark grid ($e = 0.99999$, pitch $p = 28229/30000$), through the full-line
  chord clearance $\rho(w) = (w - d(w^2 - 1))/2$ and the wall-to-full-outer-line
  exclusion $R + \rho(w) > e$, to the 4,900 labelled placements $\to$ 241 unordered
  placements $\to$ 161 symmetry representatives was re-derived from scratch and verified
  in exact rational arithmetic.
  No placement or angle (including $0°$) is dropped.
- **The conservative integer relaxation has no soundness bug.** Every constraint family
  (`shapes`, `arc_vertices`, `core_axes`, `disk_axes`, `pair_support`, `shared_lines`
  with its `plateau` branch, `integer_axis`, coordinate rounding, and symmetry breaking
  including the triple-cross case `hole = (1, 1), XXX`) was audited line by line and
  tested on 4,012 exact rational boundary configurations across grids $M = 128$ and
  $M = 512$ (`r1131_audit_geometry.py`). Every rounding direction is conservative.
- **The 574-leaf cover is exact.** An independent reconstruction of the stage tree from
  the source’s five stage logs matches `n18_fifteen_verified.jsonl` leaf for leaf: 147
  `base`, 7 `strong`, 126 `group`, and 294 `pair` leaves, covering all 161 symmetry
  classes and all 253 unordered pose pairs of the 7 refined classes with zero gaps and
  zero duplicates (`r1131_audit_inventory.py`).
- **Independent clean-room HiGHS MILP check and controls.** Because `ortools==9.15.6755`
  is absent from the project environment (`packing/.venv`), this review built a
  clean-room MILP verifier in SciPy HiGHS (`r1131_highs_milp.py`,
  `r1131_highs_split.py`, `r1131_highs_audit.py`). All four negative controls returned
  `FEASIBLE` (14-flat + 4-tilted at $4.82288$; 15-flat + 3-tilted at $4.87706$ and
  $4.92$; 15-flat + 2-tilted at $4.82288$). Across 205 stratified leaves spanning all
  four modes, HiGHS confirmed **135 `INFEASIBLE`** (84 of 147 `base`, **21 of 21
  `group`** across all 7 refined jobs, and **30 of 30 `pair`** across all 3 pair jobs)
  and **0 `FEASIBLE`**, with 70 unsplit big-M leaves (`63 base`, `7 strong`) reaching
  the per-leaf time cap (`UNKNOWN`).
- **No counterexample found; family upper bound bracketed.** A 600-start continuous
  successive-linear-programming (SLP) search for 15-flat + 3-tilted packings produced
  585 valid packings and none below $4.82288$ (`r1131_search.py`). The best packing
  reached $L = 4.877008$, and a dilated rational configuration at side
  $243853/50000 = 4.87706$ passed exact rational verification across all 72 wall
  inequalities and 153 pairs (`r1131_verify_best_15flat.py`), placing the 15-flat
  family’s minimum side in $(4.82288, 4.87706]$.
- **Illustrative 14-flat witness checks cleanly.** Both `n18_wide_exact.py` and
  `n18_wide_support_check.py` ran under CPython 3.14.7, passed on
  `n18-14flat-wide-exact.json`, refused `python -O`, and rejected overlap and
  shrunk-side mutants (`r1131_mutations.py`).
- **Answer to the literature question.** No archived source in this repository
  (Friedman’s DS7 survey, Stromquist’s 1984/2003 papers, or David Ellsworth’s Kingbird
  catalogue) contains a published proof excluding three or fewer tilted squares at
  $n = 18$ and side $(7 + \sqrt{7})/2$. Kingbird’s caption “Alternative with minimal
  rotated squares” on Gustafsson’s 1981 packing is a descriptive label used across the
  catalogue for rearrangements that unrotate as many squares as possible, not a citation
  to an exclusion proof.

The main residual gap is F1 (incomplete independent solver replay: 439 of 574 leaves
rely on the author’s archived CP-SAT log, which omits solve times).
Minor findings cover missing `__debug__` guards in `n18_fifteen_audit.py` and
`n18_fifteen_controls.py` (F2), fragile `THIRD_EDGES[-1]` coupling and top-level
`ortools` import (F3), family room above $4.82288$ (F4), codimension-15 scope (F5), and
custody, handle split, and missing licence (F6).

## The Claim and Custody

| Field | Issue #1131 |
| --- | --- |
| Claim | Any packing of 18 unit squares with disjoint interiors in side $L = 60286/12500 = 4.82288$ (boundary contact allowed) has at least 4 squares not parallel to the container |
| Corollary at $H$ | Since $H = (7 + \sqrt{7})/2 < 4.82288$ and Gustafsson (1981) achieves 4 tilted squares at $H$, 4 is the exact minimum number of tilted squares at side $H$ |
| What it is not | Not a bound on unrestricted $s(18)$, and not a bound for packings where 15 squares are merely close to parallel |
| Relation to #1115 | Strictly stronger at $L = 4.82288$: drops the parallel count from 16 to 15 and removes the $[36°, 45°]$ tilt restriction completely (including $0°$ among the three remaining squares); #1115 still reaches slightly higher side $4.824$ on its narrower family |
| Pinned repository | `zengxiaohan33/n18-at-least-four-tilted` at `a0b24b275c08f97933ad5fca8af9ec82302e640a` (2 commits: `dfac0515`, `a0b24b27`) |
| Handle split | Issue filed by `zengxiaohan66-ui` (requested credit); repo owner and git author are `zengxiaohan33 <zengxiaohan33@163.com>` |
| Licence | None stated in any file, README, or archive |
| AI assistance, as stated | “OpenAI Codex assisted with the derivation, implementation, verification, and preparation of this report” |
| Source integrity | All 16 digests in `SHA256SUMS` match; all 17 files inside `n18-15flat-complete-replay.zip` match the repo byte for byte; 8 additional repo files sit outside `SHA256SUMS` |

`n18_fifteen_verified.jsonl` contains 574 lines with fields `hole`, `cells`, `mode`,
`key`, and `status` (`INFEASIBLE` on all 574), with CRLF line endings.
It records **no per-leaf CP-SAT solve times, branch counts, or solver logs**, so the
author’s actual CP-SAT CPU cost cannot be read from the archive.
The README command specifies `--workers 8 --seconds 180`, giving an upper cap of 28.7
CPU-hours if every leaf used its budget; based on the source’s stage timeouts (10 s for
`first`, 20 s for `second`, 30 s for `refine`, 20 s for `pinned`), the original run was
likely on the order of 0.5 to 3 CPU-hours.

## Adversarial Audit of the Geometric Reduction

Write $L = 60286/12500 = 4.82288$, $d = L - 4 = 0.82288$, $e = 99999/100000 = 0.99999$,
and $p = (L - 2e)/3 = 28229/30000 \approx 0.940967$. The four mark coordinates on each
axis are $t_i = e + i p$ for $i \in \{0, 1, 2, 3\}$.

1. **Interior mark assignment.** Because $t_0 = e < 1$, $L - t_3 = e < 1$, and
   $t_{i+1} - t_i = p < 1$, every closed unit interval
   $[x - 1/2, x + 1/2] \subseteq [0, L]$ contains at least one $t_i$ in its open
   interior $(x - 1/2, x + 1/2)$. Hence every axis-parallel unit square contains at
   least one of the 16 marks $(t_i, t_j)$ in its interior.
   Because $p < 1$, a single flat square can contain two adjacent marks, so the sets of
   interior marks of 15 disjoint flat squares are pairwise disjoint non-empty subsets of
   the 16 marks. Picking one mark per flat square injects the 15 flat squares into the 16
   marks and leaves exactly one unassigned mark $h = (h_x, h_y)$. If a flat square
   assigned to an adjacent mark also happens to straddle the unassigned mark, it can
   only reduce the remaining capacity on the short line, so keeping capacity $L - 3$ on
   the short line remains conservative.
2. **Flat-square ordering and box bounds.** Every line $x = t_i$ with $i \neq h_x$ (a
   *full* vertical line) passes strictly through the interiors of 4 flat squares in
   order of their $y$-marks, so consecutive centers differ by at least 1, giving
   $y_{i, j} \in [\max(j + 1/2, t_j - 1/2), \min(j + 1/2 + d, t_j + 1/2, L - 1/2)]$. On
   the short column $i = h_x$, the 3 assigned flat squares have ranks
   $r \in \{0, 1, 2\}$ and free slack $d + 1 = L - 3$, giving
   $y_{h_x, j} \in [\max(r + 1/2, t_j - 1/2), \min(r + 1/2 + d + 1, t_j + 1/2, L - 1/2)]$.
   Symmetric bounds hold along rows.
   Checking `combinations(flats, 2)` in `n18_fifteen_census.py` lines 129–135 confirms
   dictionary insertion order guarantees `a[1] < b[1]` when `a[0] == b[0]` and
   `a[0] < b[0]` when `a[1] == b[1]`, and the grid-rounding map
   $G(z) = \lfloor M z + 1/2 \rfloor$ commutes with unit shifts ($G(z + 1) = G(z) + M$),
   so exact center separation $\ge 1$ implies $G(z_2) - G(z_1) \ge M$ with zero rounding
   loss.
3. **Full-line clearance $\rho(w)$.** Let $S$ be any of the three remaining squares,
   with reduced orientation $\theta \in [0, \pi/4]$,
   $w = \cos\theta + \sin\theta \in [1, \sqrt{2}]$, half-width $R = w/2$, and center at
   distance $D$ from a full line.
   Because the 4 flat squares on that line occupy four disjoint open unit intervals, the
   chord length $\ell$ of the line through the interior of $S$ satisfies
   $\ell \le d < 1$.
   - For $\theta = 0$ ($w = 1$): any interior cut has $\ell = 1 > d$, so
     $D \ge 1/2 = \rho(1)$.
   - For $\theta \in (0, \pi/4]$: on the central plateau
     $D \le (\cos\theta - \sin\theta)/2$, the chord has length $1/\cos\theta \ge 1 > d$,
     which is impossible.
     On the corner zone $(\cos\theta - \sin\theta)/2 < D < w/2$, the chord satisfies
     $\ell = (w/2 - D)/(\sin\theta\cos\theta) = 2(w/2 - D)/(w^2 - 1)$, giving
     $D = (w - \ell(w^2 - 1))/2 \ge (w - d(w^2 - 1))/2 = \rho(w)$.
   - When the line misses $S$ ($D \ge w/2$), $D \ge w/2 \ge \rho(w)$ trivially.
     Because $d = 0.82288 > 1/2$, $\rho'(w) = (1 - 2dw)/2 < 0$ on all of
     $[1, \sqrt{2}]$, so $\rho$ is strictly decreasing and attains its minimum
     $\rho(\sqrt{2}) > \rho(1.414214) \approx 0.29567 > 0$. No center can sit on a full
     line.
4. **Wall-to-full-outer-line exclusion.** If $x = t_0$ is full and a center satisfies
   $0 < x < t_0$, then $t_0 \ge R + \rho(w) = w - d(w^2 - 1)/2 =: f(w)$. Since
   $f''(w) = -d < 0$, $f$ is strictly concave on $[1, \sqrt{2}]$. Its endpoint values
   are $f(1) = 1 > e$ and $f(\sqrt{2}) = \sqrt{2} - d/2 > 1.00277 > e$. Thus no center
   lies between a wall and a full outer mark line.
   (Negative control: at $L = 4.90$, $f(\sqrt{2}) < 0.9643 < e$, so the exclusion fails
   there as expected.)
5. **Symmetry census ($4{,}900 \to 241 \to 161$).** Under $D_4$, the 16 unassigned marks
   reduce to 3 orbits: corner $(0,0)$ (4 marks, stabilizer of size 2: diagonal
   transpose), edge $(0,1)$ (8 marks, trivial stabilizer), and interior $(1,1)$ (4
   marks, diagonal transpose).
   Removing the excluded outer lanes leaves 3 lanes for a short axis at $0$ and 2 lanes
   for a short axis at $1$, yielding 9, 6, and 4 center cells respectively.
   Unordered triples with replacement give
   $\binom{11}{3} + \binom{8}{3} + \binom{6}{3} = 165 + 56 + 20 = 241$ raw cases;
   quotienting corner and interior cases by diagonal transposition yields
   $(165 + 19)/2 + 56 + (20 + 6)/2 = 92 + 56 + 13 = 161$ representatives.
   The full labelled count is $4 \cdot 9^3 + 8 \cdot 6^3 + 4 \cdot 4^3 = 4{,}900$, and
   our independent enumeration confirms exact equality of all three sets
   (`r1131_audit_inventory.py`).

## Adversarial Audit of the Integer Relaxation and Leaf Cover

Every formula in `n18_interior_grid_cover.py`, `n18_fifteen_census.py`,
`n18_fifteen_refine.py`, `n18_fifteen_pinned.py`, and `n18_fifteen_audit.py` was audited
analytically and checked against exact rational boundary cases
(`r1131_audit_geometry.py`):

- **Half-angle cover including $0°$.** Parametrizing
  $(\cos\theta, \sin\theta) = ((1-u^2)/(1+u^2), 2u/(1+u^2))$ with $u = \tan(\theta/2)$
  and `sign` $\in \{-1, +1\}$ covers
  $[-0.41422, 0.41422] \supset [-(\sqrt{2}-1), \sqrt{2}-1]$ with exact rationals in both
  `THIRD_EDGES` (6 bands, 12 poses) and `REFINE_EDGES` (11 bands, 22 poses).
  On the final band $[0.39, 0.41422]$, which slightly crosses $\sqrt{2} - 1$,
  `pose_data` uses `ROOT_UP = 1.414214 > sqrt(2)` for maximum width (smaller $\rho$,
  wider box) and `sum(direction(0.39))/2 < sqrt(2)/2` for minimum half-width `radius`,
  both conservative.
- **Inscribed core squares.** Because $\theta'(u) = 2/(1 + u^2) \le 2$, any $u$ in a
  band of width $h = u_{\mathrm{hi}} - u_{\mathrm{lo}}$ differs from the midpoint angle
  by at most $h$ radians, and $\cos\delta + \sin\delta \le 1 + \delta \le 1 + h$. Hence
  the concentric core square of half-side $1/(2(1 + h))$ at the midpoint angle lies
  inside every real unit square in the band (confirmed on 710 exact rational samples;
  max corner projection $0.49961 \le 0.5$).
- **Arc-triangle normal enclosure.** Each signed band lies in a single closed quadrant
  ($\cos\theta > 0$, $\sin\theta \ge 0$ or $\sin\theta \le 0$). For every band, the
  endpoints $P_1, P_2$ and their tangent intersection $T = ((b-y)/\det, (x-a)/\det)$ lie
  in that same closed quadrant and enclose the circular arc with non-negative
  barycentric weights (verified on all 710 samples).
  On a single closed quadrant,
  $n \cdot \Delta - (\lvert n_x \rvert + \lvert n_y \rvert)/2$ is linear in $n$, so a
  true flat–tilted separating normal implies separation at one of the three triangle
  vertices using constant offset $1/2$ (not scaled by $\lVert T \rVert$), exactly as
  coded in `shapes` line 63. The same convexity holds for `disk_axes` (328 exact
  unit-disk contacts verified) and `pair_support` (1,296 angle-pair combinations
  verified; the piecewise concavity of $\lvert \cos\phi \rvert + \lvert \sin\phi \rvert$
  between $u \in \{-1, 0, 1\}$ guarantees `support_level` is a true lower bound).
- **Coordinate and coefficient rounding (`integer_axis`, `center`).** With
  $G(z) = \lfloor M z + 1/2 \rfloor$, every coordinate error is at most $1/2$ grid step,
  every coordinate-difference error is at most $1$, and every rounded difference
  satisfies $\lvert \Delta_k \rvert < 4 M < 5 M$. After normalizing by
  $\max(\lvert x \rvert, \lvert y \rvert)$ and scaling by $S = 1000$, subtracting
  $S(\lvert x \rvert + \lvert y \rvert) + 5 M (\lvert S x - a \rvert + \lvert S y - b \rvert)$
  in exact `Fraction` arithmetic and applying `ceil` to the integer lower bound
  $a \Delta_0 + b \Delta_1 \ge \text{rhs}$ is exact and conservative.
  Likewise
  $\lceil M l - 1/2 \rceil \le \lfloor M x + 1/2 \rfloor \le \lfloor M h + 1/2 \rfloor$
  holds for every $x \in [l, h]$.
- **Shared-line chord inequalities (`shared_lines`).** Writing
  $L_k = \lfloor M \ell_k \rfloor$,
  $\sum L_k \le \lfloor M \cdot \text{capacity} \rfloor$ is conservative on both full
  lines ($d$) and short lines ($d + 1$). Scaling by $1000 M$ introduces at most
  $500 + 0.5 = 500.5 < 501$ error in `distance`, and `rate` upper-bounds
  $1000 \sin\theta\cos\theta$ on every band (using `HALF = 1/2` on the final band).
  On full lines $\ell \le d < 1$ forbids the plateau; on short lines, whenever a square
  sits in the plateau ($\ell \ge 1$), $L_k \ge M$ allows `plateau = True`, disabling the
  corner-depth inequality.
  Verified on 2,192 exact rational chord cases including $u = 0$ and plateau
  transitions.
- **Symmetry breaking in the refined triple-cross case.** Of the 7 jobs reaching
  `refine`, six have `cells[0] == cells[1] != cells[2]`, while one —
  `hole = (1, 1), types = XXX` — has all three tiles in the same cell
  `((0, 2), (0, 2))`. In `group` mode, line 284 of `n18_fifteen_census.py` enforces
  `pose_0 <= pose_1 <= pose_2` while restricting tiles 0 and 1 to `GROUPS[gi]` and
  `GROUPS[gj]` ($gi \le gj$) and leaving tile 2 unrestricted.
  Because `GROUPS` partitions `0..21` into contiguous ascending blocks, any real triple
  with three tiles in `X` can be relabelled so $p_0 \le p_1 \le p_2$, which
  automatically implies $g(p_0) \le g(p_1)$ and satisfies all three inequalities.
  In `pair` mode, `not pinned` disables the line-284 ordering, leaving tile 2 free over
  all 12 poses of `THIRD_EDGES`. This symmetry breaking is sound.
- **100% leaf-cover verification.** Reconstructing the decision tree from `first` (147
  `INFEASIBLE`, 10 `OPTIMAL`, 4 `UNKNOWN`), `second` (7 `INFEASIBLE`, 6 `OPTIMAL`, 1
  `UNKNOWN`), `refine` (126 `INFEASIBLE`, 21 `UNKNOWN`), and `pinned` +
  `pinned_ordinary` (236 + 58 = 294 `INFEASIBLE`, disjoint keys) yields exactly 574
  leaves matching `n18_fifteen_verified.jsonl` with 100% coverage of all 161 symmetry
  classes and all 253 unordered pose pairs of every refined class.

## Independent Clean-Room HiGHS MILP Verification and Controls

Because `ortools==9.15.6755` is not installed in `packing/.venv`, this review wrote a
clean-room sparse MILP verifier using SciPy 1.17.1 (HiGHS), sharing no code with the
source repository (`r1131_highs_milp.py`, `r1131_highs_split.py`,
`r1131_highs_audit.py`). All linear constraints use exact box-derived tight big-M
bounds; center coordinates are relaxed to continuous variables inside `[lo, hi]` first
(a strict outer relaxation of the integer-grid model, re-checked with
`integer_coords=True` whenever feasible).

### Negative Controls

All four sharp controls were solved with `integer_coords=True` and returned `FEASIBLE`:

| Control | Setup | HiGHS Verdict | Time (s) |
| --- | --- | --- | ---: |
| N1 (Gustafsson / 14-flat at $L$) | 14 flat (holes `(1,1),(1,2)`) + 4 tilted in band `[0.16, 0.24]` at $L = 4.82288$ | `FEASIBLE` | 12.50 |
| N2 (exact 15-flat witness side) | 15 flat (hole `(1,1)`) + 3 tilted (`CXX`) in band `[0.24, 0.32]` at $L = 243853/50000 = 4.87706$ | `FEASIBLE` | 0.71 |
| N3 (enlarged side, `XXX`) | 15 flat (hole `(1,1)`) + 3 tilted (`XXX`) in band `[0.16, 0.24]` at $L = 4.92$ | `FEASIBLE` | 0.94 |
| N4 (17 squares at $L$) | 15 flat (hole `(1,1)`) + 2 tilted (`XX`) in band `[0.16, 0.24]` at $L = 4.82288$ | `FEASIBLE` | 0.09 |

### Stratified Leaf Audit

We ran a stratified clean-room HiGHS audit on 205 of the 574 leaves (35.7% of the proof,
485.7 s wall on 4 workers, 1,928.0 s summed leaf time): all 147 `base` leaves (8 s
direct cap), all 7 `strong` leaves (20 s direct cap), 21 `group` leaves (3 from each of
the 7 refined jobs, 15 s direct with pose-split fallback), and 30 `pair` leaves (10 from
each of the 3 pair jobs, pose-split over the 12 poses of tile 2).

| Leaf mode | In proof | Tested | `INFEASIBLE` | `FEASIBLE` | `UNKNOWN` (time cap) | Median (s) | Max (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `base` | 147 | 147 | 84 | 0 | 63 | 6.13 | 8.82 |
| `strong` | 7 | 7 | 0 | 0 | 7 | 20.78 | 21.64 |
| `group` | 126 | 21 | 21 | 0 | 0 | 24.08 | 148.73 |
| `pair` | 294 | 30 | 30 | 0 | 0 | 8.32 | 50.34 |
| **Total** | **574** | **205** | **135** | **0** | **70** | — | — |

Every leaf that HiGHS decided returned `INFEASIBLE` (**135 of 135**, including **100% of
the 21 tested `group` leaves and 100% of the 30 tested `pair` leaves**, which are the
tightest leaves of the proof), and **zero leaves returned `FEASIBLE`**. The 70 `UNKNOWN`
outcomes occur exclusively on unsplit big-M models (`base` and `strong`) where all 12
poses of all three tiles sit inside one MILP: HiGHS’s LP relaxation of nested big-M
disjunctions is weak compared to CP-SAT’s conflict-driven clause learning
(`linearization_level = 0`), whereas splitting the pose variables externally (as done
for `group` fallback and `pair`) closed 51 of 51 leaves cleanly.

## Continuous Counterexample Search

An independent two-phase SLP search (`r1131_search.py`, 600 starts, 59.5 s wall) hunted
for any packing of 15 axis-parallel squares and 3 freely tilted squares at
$L \le 4.82288$. As a positive control, the same evaluator verified
`n18-14flat-wide-exact.json` at side $H = 4.8228756555$ (wall violation $0$, overlap
$3.3 \times 10^{-16}$) and held it at $4.82287573$ after compaction.

| Start family | Starts | Valid (viol $< 10^{-7}$) | Least side $L$ |
| --- | ---: | ---: | ---: |
| 4×4 grid holes (`(0,0)`, `(0,1)`, `(1,1)`) + 3 tilted | 200 | 194 | 4.890800 |
| Flattening 1 of 4 tilted squares in 14-flat witness | 200 | 199 | 4.912232 |
| Random centers and 3 tilted angles | 120 | 112 | 5.000000 |
| Basin hopping from best 15-flat packing | 80 | 80 | 4.877008 |
| **All** | **600** | **585** | **4.877008** |

No valid 15-flat + 3-tilted packing was found below $4.82288$; the closest sits $0.0541$
above it. Rationalizing the best packing with a small dilation gave an exact verified
15-flat + 3-tilted packing at side $L = 243853/50000 = 4.87706$ (72 walls and 153 pairs
checked in exact `Fraction` arithmetic by `r1131_verify_best_15flat.py`, unassigned mark
`(1, 1)`, reduced tilts $29.29°$, $29.29°$, and $28.72°$). This brackets the minimum
side of the 15-flat family:

$$
4.82288 < s_{15\text{-flat}}(18) \le \frac{243853}{50000} = 4.87706.
$$

## Literature Question

The author asked whether any prior published proof shows that $n = 18$ at side
$(7 + \sqrt{7})/2$ requires at least four tilted squares, noting David Ellsworth’s
Kingbird catalogue caption on Mats Gustafsson’s 1981 packing.
Checking this repository’s archived sources gives a clear negative:

- **Friedman’s survey (DS7)**
  (`packing/resources/papers/friedman-ds7-packing-unit-squares-in-squares.md`, line 75)
  records Hämäläinen (1980), Gustafsson (1981), Cantrell (2002), and Gensane &
  Ryckelynck (2004) as four alternative packings at $(7 + \sqrt{7})/2$ (Figure 7) with
  tilted squares at $\arcsin((\sqrt{7} - 1)/4) \approx 24.295°$, and states no lower
  bound on the number of tilted squares.
  (Its only “minimum number of rotated squares” remark, line 53, cites Cantrell’s 2005
  alternative packings for $n = 27, 38, 52, 84$, again as constructions rather than
  proofs.)
- **Kingbird catalogue**
  (`packing/resources/web/kingbird-squares-in-squares-compared.md`, lines 93–95)
  captions Gustafsson’s `square-18b.svg` as “Alternative with minimal rotated squares
  found by Mats Gustafsson in 1981.” Ellsworth applies that same phrase across the
  catalogue (for example, $n = 68$, $1616$, $1866$, and Göbel-strip packings) as a
  descriptive label for a rearrangement that unrotates as many squares as possible
  within a construction, not as a reference to an exclusion proof.
- **Stromquist (1984, Part III)**
  (`packing/resources/papers/stromquist-1984-packing-unit-squares-inside-squares-iii-cases-through-65-and-gardner-conjecture.md`)
  independently rediscovers the $(7 + \sqrt{7})/2$ packing as a construction claim only
  (its restricted-orientation proof addresses $n = 11$ at $0°/45°$).

No prior proof excluding $\le 3$ tilted squares at $n = 18$ appears in the archived
literature here.

## Findings

No soundness bug or mathematical gap was found.
One moderate verification gap remains pending full replay.

- **F1 (moderate — partial independent solver replay; no timings in archive):**
  `n18_fifteen_verified.jsonl` records only `status: "INFEASIBLE"` without per-leaf
  solve times or UNSAT certificates, and `ortools==9.15.6755` is not installed in
  `packing/.venv`. Our clean-room HiGHS MILP independently confirmed 135 of 205
  stratified leaves (including 51 of 51 tested `group` and `pair` leaves) with 0
  `FEASIBLE` and 4 of 4 `FEASIBLE` controls, leaving 439 leaves un-replayed
  independently. Completing a full 574-leaf replay — either with `ortools==9.15.6755` or
  a ~40 CPU-minute pose-split HiGHS run — is straightforward and would close this gap
  completely.
- **F2 (minor — missing `-O` guard in audit and control scripts):** Unlike
  `n18_wide_exact.py` and `n18_wide_support_check.py`, which explicitly abort when
  `__debug__` is false, `n18_fifteen_audit.py` (8 `assert`s checking census counts and
  253-pair coverage) and `n18_fifteen_controls.py` (4 `assert`s checking the 4,900-entry
  census and rational boundary inequalities) do not guard against `python -O`. Running
  `python -O n18_fifteen_controls.py` prints its pass lines with every check disabled.
- **F3 (minor — fragile `THIRD_EDGES[-1]` sentinel and top-level `ortools` import):**
  `n18_fifteen_census.py` compares `high == THIRD_EDGES[-1]` (line 74) and
  `band[1] == THIRD_EDGES[-1]` (line 219) even when solving with `REFINE_EDGES`. At the
  pinned commit both end in `0.41422`, so the proof is unaffected, but checking
  `(1 + high)**2 > 2` directly would eliminate the coupling.
  Separately, `n18_fifteen_controls.py` performs pure-rational checks yet cannot run
  without `ortools` because `n18_fifteen_census.py` imports `ortools` at module top
  level.
- **F4 (note — the 15-flat family lies well above $4.82288$):** Our search and exact
  rationalization place $s_{15\text{-flat}}(18) \in (4.82288, 4.87706]$, leaving at
  least $0.054$ of apparent slack above $H$ (though the upper end is a local search
  result, not a proved minimum).
- **F5 (note — codimension-15 thin family):** Requiring 15 unit squares to be strictly
  axis-parallel ($0°$ exactly) defines a measure-zero subset of the packing space; the
  mark-ordering and horizontal/vertical chord bounds do not immediately survive small
  nonzero tilts of those 15 squares.
- **F6 (note — custody, handle split, and missing licence):** Issue #1131 asks to credit
  `zengxiaohan66-ui`, while the repository (`zengxiaohan33/n18-at-least-four-tilted`)
  and git commits are under `zengxiaohan33`. No licence file or licence statement is
  present. `SHA256SUMS` covers the 16 replay-bundle files (all match) and omits 8 repo
  files (`README.md`, witness JSON/PNG/scripts, ZIP, `.gitignore`, `SHA256SUMS` itself).

## Verdict, Epistemic Standing, and Significance

**Verdict:** The geometric reduction, symmetry census, conservative integer relaxation,
and 574-leaf coverage tree are **sound and complete**. Clean-room HiGHS MILP confirmed
135 of 205 stratified leaves as `INFEASIBLE` (0 `FEASIBLE`; 4/4 sharp controls
`FEASIBLE`), and a 600-start continuous search found no counterexample.
Because 439 of the 574 leaves have not yet been independently replayed end to end (F1),
the full computational exclusion currently rests on the author’s archived OR-Tools
CP-SAT run.

- **Epistemic rung (for the owner):** Under [epistemics.md](../../../epistemics.md), the
  claim’s kind is `case-exclusion` (citing `derived-structure` evidence and moving no
  bound on $s(18)$, which stays open with verified lower bound $941/200$ from `T-102`
  and verified upper bound $H$ from Hämäläinen’s packing).
  At the current state of evidence (audited reduction + verified cover + partial
  clean-room MILP replay), it supports **`V2` / `C2`**; completing a full 574-leaf
  independent replay (either with OR-Tools or a full pose-split HiGHS pass) would
  support **`V3` / `C3`** (with this review as one AI review, not human oversight).
- **Significance (`S2` vs `S3`):** Against the rubric anchors (`S2`: “a citable detail
  that changes no theorem”; `S3`: “a substantive case result or machine audit”), we
  recommend **`S2` (borderline `S3`)**. Like #1115, it moves neither bound on $s(18)$
  and excludes a measure-zero (codimension-15) family that no unrestricted proof
  currently builds upon (unlike `T-035` at $n = 11$, which feeds `T-036`). Unlike #1115,
  it removes all angle restrictions on the tilted squares and settles a sharp structural
  invariant — that four is the exact minimum number of tilted squares at
  $H = (7 + \sqrt{7})/2$ — via a non-trivial 574-leaf machine audit; if the owner
  weights that structural minimality theorem once full 574-leaf replay is completed,
  **`S3`** is defensible.

## Questions for the Author

1. Under what open-source licence is `zengxiaohan33/n18-at-least-four-tilted` released,
   and can you confirm the relationship between `zengxiaohan66-ui` and `zengxiaohan33`
   for attribution and custody (F6)?
2. Would you add `if not __debug__: raise SystemExit("Run without -O.")` to
   `n18_fifteen_audit.py` and `n18_fifteen_controls.py` (F2), replace the
   `THIRD_EDGES[-1]` sentinel with `(1 + high)**2 > 2`, and lazy-import `ortools` so
   `n18_fifteen_controls.py` runs with the Python standard library alone (F3)?
3. Could you share wall/CPU times from your full `n18_fifteen_audit.py --replay` run
   (F1)?

## What Was Run

All review scripts ran under `/Users/levy/wrk/github/squares/packing/.venv/bin/python3`
(CPython 3.14.7, NumPy 2.5.2, SciPy 1.17.1 HiGHS; `ortools` absent) with
`TMPDIR=/Volumes/spud-ext3/tmp`.

| Program | Scope | Result | Wall (s) |
| --- | --- | --- | ---: |
| `r1131_audit_inventory.py` | 24 repo files, 16 `SHA256SUMS`, 17 ZIP members, 4,900 $\to$ 241 $\to$ 161 census, 574-leaf cover | 0 hash mismatches, 0 ZIP mismatches, exact 574-leaf cover, no licence | 0.4 |
| `r1131_audit_geometry.py` | Marks grid (2,001 pts), wall exclusion + $L=4.9$ control, 710 band/core/arc samples, 4,012 rounding & chord contacts | All exact-rational assertions passed | 2.6 |
| `r1131_mutations.py` | `n18_wide_exact.py`, `n18_wide_support_check.py` (normal, `-O`, 2 mutants) + `-O` guard audit | Both pass normal, fail `-O` and both mutants; audit/controls lack `-O` guard | 0.6 |
| `r1131_search.py` | 600-start 2-phase SLP search (4 start modes + 14-flat exact control) | 585 valid, 0 below $4.82288$, best $L = 4.877008$ | 59.5 |
| `r1131_verify_best_15flat.py` | Exact rational check of dilated best search packing | Valid at $243853/50000 = 4.87706$ (72 walls, 153 pairs) | 0.2 |
| `r1131_highs_milp.py --pilot` | 4 initial controls + 32-leaf direct MILP pilot | 13 `INFEASIBLE`, 19 `UNKNOWN`, 0 `FEASIBLE` | 199.8 |
| `r1131_highs_split.py` | 4 sharp controls + 20 `pair` leaves (pose-split) | 4/4 controls `FEASIBLE`; 20/20 `pair` leaves `INFEASIBLE` | 76.7 |
| `r1131_highs_audit.py` | 4 sharp controls + 205 stratified leaves across all 4 modes | 4/4 controls `FEASIBLE`; 135 `INFEASIBLE`, 70 `UNKNOWN`, 0 `FEASIBLE` | 485.7 |

## Reproduction

The packet’s
[README](../../../packing/resources/web/zeng-n18-1131-review-2026-12-06/README.md) lists
every review script, receipt JSON, and command to reproduce all checks from a clone of
`zengxiaohan33/n18-at-least-four-tilted` at commit
`a0b24b275c08f97933ad5fca8af9ec82302e640a`.

## Addendum (2026-12-07): Complete 574-Leaf Clean-Room HiGHS MILP Replay (F1 Closed)

**Date:** 2026-12-07 UTC (bead `think-5of4`). **Environment:** CPython `3.14.7`, NumPy
`2.5.2`, SciPy `1.17.1` (HiGHS MILP), 6 worker processes (`OMP_NUM_THREADS=1`,
`OPENBLAS_NUM_THREADS=1`). **Custody:** upstream
`zengxiaohan33/n18-at-least-four-tilted` verified at commit
`a0b24b275c08f97933ad5fca8af9ec82302e640a` with all 16 `SHA256SUMS` digests passing (`0`
mismatches; `n18_fifteen_verified.jsonl` SHA-256
`91910668d79a72c89b31ccf3d8010c00e807dce7805d4eac219a5fa9526f68a2`), read as data only
with zero upstream code imported.

### Closure of Finding F1

All **574 of 574** leaves of `n18_fifteen_verified.jsonl` were independently proved
`INFEASIBLE` by the clean-room SciPy HiGHS MILP verifier
[`r1131_full_highs_replay.py`](../../../packing/resources/web/zeng-n18-1131-review-2026-12-06/programs/r1131_full_highs_replay.py)
with **0 `FEASIBLE`** and **0 `UNKNOWN`** across **33,766** MILP subproblems, closing
finding **F1** completely.
Every leaf uses conservative continuous-coordinate outer relaxation
(`integer_coords=False`) of the audited conservative integer-grid MILP (`grid=128` for
`base` and `strong`, `grid=512` for `group` and `pair`, with automatic
`integer_coords=True` escalation if any subproblem returns `FEASIBLE`). Exact band-union
partitions (`COARSE3` $\to$ `THIRD_EDGES` $\to$ `REFINE_POSES`, and exact
`GROUPS[g] = THIRD_BANDS[g]` $\times$ `{-1, +1}` checked by assertion) ensure that every
parent subproblem is a strict geometric outer relaxation of its child poses.

| Mode | In proof | `INFEASIBLE` | `FEASIBLE` | `UNKNOWN` | Method breakdown | Subproblems | Sum leaf CPU (s) | Sum leaf wall (s) | Median wall (s) | Max wall (s) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| `base` | 147 | 147 | 0 | 0 | 67 `direct_milp`, 80 `hierarchical_pose_split` | 16,784 | 652.058 | 2,620.105 | 7.182 | 604.522 |
| `strong` | 7 | 7 | 0 | 0 | 7 `hierarchical_pose_split` | 5,708 | 1,991.515 | 7,196.765 | 1,353.986 | 2,077.737 |
| `group` | 126 | 126 | 0 | 0 | 126 `merged_group_then_refine` | 7,738 | 4,123.785 | 8,976.925 | 21.834 | 1,084.671 |
| `pair` | 294 | 294 | 0 | 0 | 294 `pose_split_tile2` | 3,536 | 4,121.404 | 7,141.932 | 14.071 | 214.296 |
| **Total** | **574** | **574** | **0** | **0** | — | **33,766** | **10,888.762** | **25,935.727** | — | **2,077.737** |

- **Resource usage:** 10,888.762 s (**3.025 CPU-hours**) summed leaf CPU across all 574
  leaves; resumed final segment (`--workers 6 --resume`, 511 remaining leaves plus all 7
  controls) took 4,086.243 s wall (22.723 s controls, 4,063.466 s solve; 14.105 s parent
  CPU, 10,380.951 s `rusage` children CPU), with 63 leaves resumed from the initial
  13-minute checkpoint segment (~508 s leaf CPU, ~785 s wall).
  Peak RSS was 236.39 MiB (worker max) and 130.28 MiB (parent).
- **Deterministic 574-leaf roster SHA-256:**
  `60a148fdf92bb5babf8041ad465345d9c401594e9fb3823f6c25db2b7e359bfb`.

### Controls (7 of 7 Passed)

All four sharp `FEASIBLE` controls (`integer_coords=True`), both mutant perturbation
controls on a genuine `INFEASIBLE` `pair` leaf, and the exact Gustafsson angle check
passed on the final run:

| Control | Setup | Expected | Observed | Wall (s) |
| --- | --- | --- | --- | ---: |
| `N1_14flat_4tilted_at_4p82288` | 14 flat (holes `(1,1),(1,2)`) + 4 tilted in `[0.16, 0.24]` at $L = 4.82288$ | `FEASIBLE` | `FEASIBLE` | 17.4279 |
| `N2_15flat_3tilted_at_4p87706_CXX` | 15 flat (hole `(1,1)`) + 3 tilted (`CXX`) in `[0.24, 0.32]` at $L = 243853/50000 = 4.87706$ | `FEASIBLE` | `FEASIBLE` | 1.0549 |
| `N3_15flat_3tilted_at_4p92_XXX` | 15 flat (hole `(1,1)`) + 3 tilted (`XXX`) in `[0.16, 0.24]` at $L = 4.92$ | `FEASIBLE` | `FEASIBLE` | 1.3554 |
| `N4_15flat_2tilted_at_4p82288` | 15 flat (hole `(1,1)`) + 2 tilted (`XX`) in `[0.16, 0.24]` at $L = 4.82288$ | `FEASIBLE` | `FEASIBLE` | 0.1459 |
| `M1_mutant_rhs_weakened_on_pair_leaf` | First `pair` leaf, tile 2 pose 6: unmutated vs separation RHS shifted down by $512 \times 100$ | `INFEASIBLE` $\to$ `FEASIBLE` | `INFEASIBLE` $\to$ `FEASIBLE` | 1.2484 |
| `M2_mutant_enlarged_side_4p95_on_pair_leaf` | Same `pair` leaf subproblem with $L$ enlarged to $4.95$ (`integer_coords=True`) | `FEASIBLE` | `FEASIBLE` | 1.4582 |
| `P1_gustafsson_exact_u_in_band` | Exact $\tan(\theta/2)$ of `n18-14flat-wide-exact.json` lies in `[0.16, 0.24]` | `True` | `u = 0.21525` (`True`) | — |

### Updated Epistemic Standing and Retained Artifacts

With finding F1 closed across all 574 leaves, `T-358` is now **confirmed, independently
re-implemented** (status `confirmed`, moving up from `C1` to **`V3/C2`**). Although the
original 2026-12-06 review suggested that a complete pose-split HiGHS pass would reach
`V3/C3` (and the verbatim run receipt preserves the provisional field
`"recommended_epistemic_rung": "V3/C3"`), under [epistemics.md](../../../epistemics.md)
and `devtools/check_results.py`, `C3` requires an `exact-algebraic`,
`interval-certified`, or `proof-assistant-checked` confirming run.
Because SciPy HiGHS (`numerical-f64`) solves the linear relaxations in IEEE 754 binary64
without an exact rational LP/branch-and-bound proof log, the complete 574-leaf replay
(`E-n018-zeng-1131-full-highs-replay`) derives **`V3/C2`** — matching the floating-point
MILP solver-trust ceiling applied to `T-356` (#1133). Reaching `C3` would require an
exact machine-checkable infeasibility certificate (such as a rational
Farkas/branch-and-bound proof log or proof-assistant formalization).
Findings F2, F3, and F6 (author licence and handle clarification) remain unchanged.

Retained clean-room artifacts in
[`packing/resources/web/zeng-n18-1131-review-2026-12-06/`](../../../packing/resources/web/zeng-n18-1131-review-2026-12-06/README.md):

- `programs/r1131_full_highs_replay.py` (retained copy SHA-256
  `10d97059a55e84405f1a8ee3455a1769f5a06a07f0ee6f07e391966dd67d9c8a`; lint/formatting
  cleanup only from the run script SHA-256
  `54247a0342db5b96476f28747415a0fb8210d0326db521698566110bf1703a09`, with zero solver
  logic changes).
- `out/full-574-highs-receipt.json` (verbatim receipt SHA-256
  `6d281282d7ccf48a57b021c6cddf094fcaf2907045a39850fd526a6573568c07`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
