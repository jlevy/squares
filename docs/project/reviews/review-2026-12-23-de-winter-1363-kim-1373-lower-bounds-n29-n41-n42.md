# Mark-Cover Lower Bounds at 29, 41 and 42 (#1363 de Winter, #1373 Kim): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subjects:** two issues that report computer-assisted strict
lower bounds on $s(n)$ by the same method, a cover of the board by marks followed by an
integer search that excludes every way of leaving marks unused.

- Issue [#1363](https://github.com/jlevy/squares/issues/1363) (“s(29) > 5849/1000 =
  5.849: a computer-assisted lower bound”, filed 2026-12-21T15:13:25Z by Joost de
  Winter, `@JoostdeWinter`). It links `s29_5849_dec21/` of
  [JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) on the
  branch `main`, not at a commit.
  Pinned here at commit `a6fbedaa3dac1f0984576c662d3cb3785e82108d`
  (2026-12-21T16:12:23+01:00), the last commit that touches the subtree; the subtree’s
  Git tree `5e605dc6211966604dff038b169998fa6579f4c4` is unchanged at the repository
  head of the fetch, `c2621e8b51b3`. Licence: MIT (root `LICENSE`). Fourteen files, with
  13 of 13 `SHA256SUMS` entries verified.
- Issue [#1373](https://github.com/jlevy/squares/issues/1373) (“s(29) > 589/100 = 5.890,
  s(41) > 137/20 = 6.850, and s(42) > 69/10 = 6.900: computer-assisted lower bounds —
  registration request”, filed 2026-12-23T00:52:00Z by Yubin Kim, `@ybkim95`). It pins
  [ybkim95/squares-lower-bounds](https://github.com/ybkim95/squares-lower-bounds/tree/229359883bbc4fd1e2a89a4e670a36993d85f17f)
  at commit `229359883bbc4fd1e2a89a4e670a36993d85f17f` (2026-12-22T16:51:18-08:00, the
  repository’s only commit, Git tree `b20c5743dab84a39e899c00fb27de5bdb37ac29b`). Ten
  files, with 9 of 9 `SHA256SUMS.txt` entries verified.
  **The repository has no licence file, and no file in it states a licence** (finding
  F2).

Neither issue has a comment or an attachment, so nothing had to be fetched from
`github.com/user-attachments`.

| Claim | Issue | Statement | Marks | Left over | Classes |
| --- | --- | --- | ---: | ---: | ---: |
| A | #1363 | $s(29) > 5849/1000 = 5.849$ | 32 | 3 | 1,255 |
| B29 | #1373 | $s(29) > 589/100 = 5.890$ | 33 | 4 | 20,535 |
| B41 | #1373 | $s(41) > 137/20 = 6.850$ | 45 | 4 | 37,526 |
| B42 | #1373 | $s(42) > 69/10 = 6.900$ | 45 | 3 | 3,611 |

**Reviewed at:** standing `main` commit `08087d53720f8e91101497bdc3f36a83ca5ba06f`.

**Reviewer:** Claude (Fable 5.2), blind stage 4 review lane `lane-rlb`, bead
`think-ofdu`. Issue #1363, its `README.md` and its paper say “GPT-6.3 Astra did the
work”, while the pinned commit carries a `Co-Authored-By: Claude Opus 5.5` trailer
(finding F4), so this reviewer may share a model family with a tool used on that source.
Issue #1373 says it was “developed with AI assistance (Antigravity / Gemini) under the
direction of Yubin Kim”.
The plan and controls were frozen and pushed before either repository was fetched, and
the clean-room checkers were frozen and pushed before any program of either source was
opened; the
[packet](../../../packing/resources/web/lower-bounds-1363-1373-review-2026-12-23/README.md)
holds the three freezes, the programs and the receipts.
This review changes no frontier or registry file.
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

| Claim | Verdict of this lane | What was replayed |
| --- | --- | --- |
| A | **Verified here.** No defect found. | The source’s own check in full (1,255 of 1,255 classes, ledger identical to the retained one) and this lane’s clean-room check in full (1,255 of 1,255 classes) |
| B29 | **Not confirmed: sampled only.** No defect found. | Cover in full; exclusion on a declared sample of 321 of 20,535 classes, by this lane’s engine and by the source’s |
| B41 | **Not confirmed: sampled only.** No defect found. | Cover in full; exclusion on a declared sample of 293 of 37,526 classes, by this lane’s engine and by the source’s |
| B42 | **Not confirmed: sampled only.** No defect found. | Cover in full; exclusion on a declared sample of 301 of 3,611 classes: all 301 by the source’s engine, 107 by this lane’s, which did not reach the other 194 |

The table is the review as frozen.
A complete replay of B29, B41 and B42 was run afterwards and is recorded in the
[addendum](#addendum-2026-12-23-complete-replay-of-1373); the verdict column is left as
the review wrote it.

Claim A has two complete replays by two engines that share no code, so it meets the
complete-replay condition that
[stage 4](../../../packing/campaign/result-import.md#stage-4-validate) sets for `C3`.
The three claims of #1373 do not: a sample of classes is a diagnostic, and a complete
replay costs more than this lane was allowed (finding F1). What each part of each claim
rests on:

| Part | A | B29, B41, B42 |
| --- | --- | --- |
| Reduction from a packing to a finite list of classes | verified here, re-derived by hand | verified here, re-derived by hand |
| Every tile contains a mark (the cover) | verified here, exact, own checker | verified here, exact, own checker |
| Number of classes | verified here, by enumeration and by Burnside’s lemma | verified here, by enumeration and by Burnside’s lemma |
| Soundness of the source’s search engine | verified by reading | verified by reading |
| Every class excluded | verified here, in full, twice | verified here on the declared sample only; the rest **not checked** |
| The Lean file | not applicable | **not checked** (not run; read, see F6) |
| The second engine `mark_prover_alt.cpp` | not applicable | **not checked** (header read only) |

Three things an owner or author should know before the detail:

- **The two reports overlap at $n = 29$.** #1363 was filed on 2026-12-21 with 5.849 and
  #1373 on 2026-12-23 with 5.890. The later value is the larger; the earlier one is the
  one confirmed here. Which is recorded, and with what credit, is the owner’s decision
  (question Q1).
- **#1373’s primary engine is #1363’s engine restated**, under a header that calls it
  “100% Clean-Room”, in a repository with no licence and no mention of the earlier
  source’s author (finding F2). This does not bear on whether the bounds are true.
  It does mean the two reports’ engines are not independent evidence of each other.
- **A certificate here is a mark set and nothing else.** Neither source retains a search
  tree that a small checker could re-verify; each check runs the whole search again.
  For #1363 that is 90 CPU-seconds.
  For #1373 the source states 2,371 seconds on eight threads, about 5.3 CPU-hours.

### Standing Values and the Gain of Each Claim

Values on `main` at `08087d5372`, from `packing/frontier/n-029.md`, `n-041.md` and
`n-042.md`. Every claimed bound lies strictly below the standing upper bound.

| Claim | Standing lower bound | Claimed | Gain | Standing upper bound | Gap left |
| --- | --- | ---: | ---: | --- | ---: |
| A | $582124430693/10^{11} = 5.82124430693$ (`T-440`) | 5.849 | $+0.02775569307$ | $5.9338334626769292$ (`T-195`) | 0.08483346 |
| B29 | the same | 5.890 | $+0.06875569307$ | the same | 0.04383346 |
| B41 | $21262232997/3125000000 = 6.80391455904$ (`T-440`) | 6.850 | $+0.04608544096$ | $6.92669309446881$ (`T-155`) | 0.07669309 |
| B42 | $55/8 = 6.875$ (`T-438`) | 6.900 | $+0.025$ | $7$ (the grid, `E-basic-grid-upper`) | 0.1 |

B29 exceeds A by $+0.041$. The certificates of #1373 are stated for boards $0.0002$
larger than the claimed values (5.8902, 6.8502 and 6.9002), so each would prove slightly
more than its issue claims.

## Mathematical and Source-Code Audit

### 1. The reduction, re-derived

Both sources use the method of FFMeat’s proof for 28 tiles, which #1363 cites.
Write the board as $B = [-H, H]^2$ with $H = L/2$, call a unit square a tile, and fix a
finite set of $M$ marks in $B$.

1. **Cover.** Every tile contained in $B$ has a mark in its open interior.
2. **Assignment.** Give each tile of a packing the mark nearest its centre in the tile’s
   own norm, the one whose ball of radius $1/2$ is the tile, with ties to the least
   index. By the cover that mark is strictly inside the tile.
   Tiles of a packing have disjoint interiors, so the assignment is injective and
   $u = M - n$ marks stay unused.
3. **Classes.** A symmetry of the board that preserves the marks carries packings to
   packings, so one set of $u$ unused marks per orbit suffices.
4. **Exclusion.** For each class, a search shows that no $n$ tiles can satisfy five
   necessary conditions: each tile lies in $B$; it contains its own mark; no other
   assigned mark is strictly inside it; its own mark is at least as near, in its norm,
   as every unused mark; and tiles have disjoint interiors.
5. **Strictness.** If every class is excluded, no packing of $n$ tiles fits in $B$. A
   packing in a smaller square would fit in $B$, and $s(n)$ is attained, so $s(n) > L$.

Because step 1 puts the mark in the open interior, the assignment needs no enlargement
of the board. #1373 enlarges it anyway, by $0.0002$; that is harmless and is why its
certificates prove slightly more than it claims.

The cover follows from four lemmas, each re-derived here.
Write
$\lVert v \rVert_\theta = \max(\lvert v \cdot e \rvert, \lvert v \cdot e^\perp \rvert)$
for the norm of a tile at angle $\theta$, with $e = (\cos\theta, \sin\theta)$; it never
exceeds the Euclidean length.

- **Triangle lemma.** If three points are pairwise at $\lVert\cdot\rVert_\theta$
  distance below 1, a tile at angle $\theta$ centred in their closed triangle has one of
  them strictly inside.
  *Proof.* In the tile’s frame, suppose every vertex has norm at least $1/2$. Two
  vertices cannot have $x \ge 1/2$ and $x \le -1/2$, since they are less than 1 apart in
  $x$; likewise in $y$. So after a reflection every vertex has $x \ge 1/2$ or
  $y \ge 1/2$, and $x, y > -1/2$, hence $x + y > 0$ at every vertex and on the hull,
  which then misses the centre.
- **Wall lemma.** Let marks $P = (0, h)$ and $Q = (d, k)$ lie above the wall $y = 0$
  with $0 < d, h, k < 1$ and $\lvert PQ \rvert < 1$. Wall points are never strictly
  inside a tile of the board.
  A tile centred in the trapezoid under $PQ$ therefore contains $P$ or $Q$ once some
  wall point $W = (v, 0)$ makes the three triangles $(P', W, P)$, $(P, W, Q)$,
  $(W, Q', Q)$ satisfy the triangle lemma, $P'$ and $Q'$ being the feet of the marks.
  The only edges not automatically short are $WP$ and $WQ$, which need
  $v \sin\theta + h \cos\theta < 1$ and $(d - v)\cos\theta + k \sin\theta < 1$. A
  suitable $v$ exists exactly when $c + s - hc^2 - ks^2 - dcs > 0$ with
  $c = \cos\theta$, $s = \sin\theta$. With $t = \tan(\theta/2)$ this is positivity on
  $[0, 1]$ of $(1-h) + 2(1-d)t + (2h-4k)t^2 + 2(1+d)t^3 - (1+h)t^4$. Both sources use
  this quartic. The condition is unchanged by swapping $h$ with $k$ and $c$ with $s$, so
  one quartic serves a pair and its mirror image.
- **Corner lemma.** A mark at distances $a, b < 1$ from two walls is strictly inside
  every tile of the board centred in the rectangle between the mark and the corner.
  A tile at angle $\theta$ has half-width $m = (c + s)/2$ towards each wall, so the
  mark’s offset from the centre has both coordinates in $[0, 1 - m)$ and its norm is
  below $2m(1 - m) \le 1/2$.
- **Two diagonals.** A convex quadrilateral whose sides are shorter than 1 and whose
  diagonals are $(d, \pm g)$ with $1 > d > g > 0$ and $(d + g)^2 < 2$ is covered by its
  vertices: for $\theta \in [0, \pi/4]$ the diagonal $(d, -g)$ has
  $\lVert\cdot\rVert_\theta$ below 1, for the other angles the diagonal $(d, g)$ has,
  and the triangle lemma applies to the two triangles that diagonal cuts.

**Claim B.** The three mark sets of #1373 are staggered rows covering the whole board:
every centre lies in a triangle with Euclidean edges below 1, a wall trapezoid or a
corner rectangle.

**Claim A needs one more step, and it is correct.** Its 32 marks leave two rectangles
$\lvert x \rvert \le a$, $\lvert y \rvert \le b$ in the middle of the board, with
$a = 0.999998$ and $b = 0.239714$, whose diagonals are longer than 1. A tile at 45
degrees centred at $(0.499999, 0)$ does miss every mark.
Call the marks $\mathcal{M}$ and their transpose $\mathcal{M}^{\mathsf T}$.

- A tile centred in these rectangles that misses $\mathcal{M}$ has its centre in a
  pocket $0.43 < \lvert x \rvert < 0.57$, $\lvert y \rvert < 0.10$. Outside
  $0.43 < \lvert x \rvert < 0.57$ a mark is within $\sqrt{0.43^2 + 0.25^2} < 1/2$ of the
  centre. For $\lvert y \rvert \ge 0.10$ either a mark is within
  $\sqrt{0.47^2 + 0.15^2} < 1/2$, or, taking $x > 0$, $0.47 < x < 0.53$: then at
  $\theta \le \pi/4$ the two nearer marks, at offsets $(-x, \delta)$ and
  $(a - x, \delta)$ with $\delta < 0.15$, can only be missed through
  $x \cos\theta - \delta \sin\theta \ge 1/2$ and
  $(a - x)\cos\theta + \delta \sin\theta \ge 1/2$, because $(0.53 + 0.15)^2 < 1/2$ rules
  the other coordinate out.
  Adding the two gives $a \cos\theta \ge 1$, impossible since $a < 1$. The other angles
  follow by reflection.
- A tile missing $\mathcal{M}$ and a tile missing $\mathcal{M}^{\mathsf T}$ lie in
  disjoint pockets, so they are two tiles, with centres at most $0.67\sqrt{2} < 1$
  apart. Two tiles with disjoint interiors have centres at least 1 apart.
  So in any packing one of the two mark sets is hit by every tile, and after transposing
  the packing it is $\mathcal{M}$.

The transposition is spent there, so the classes of claim A use only the four symmetries
that preserve $\mathcal{M}$, which is what the source does.

### 2. The exclusion engine, re-derived and read

Tile angles are cut into 48 intervals of the quarter turn by rational directions, and a
tile’s centre is confined to a convex polygon per interval.
The conditions of step 4 become unions of half-planes on centres, each valid for every
angle of an interval.

- **Own mark.** If $n = \lambda g + \mu g'$ is a tile normal between the grid rays
  $g, g'$ that bound its interval, then
  $n \cdot (m - x) \le \lvert n \rvert / 2 \le (\lambda \lvert g \rvert + \mu \lvert g' \rvert)/2$,
  so one of the two rays has $g \cdot (m - x) \le \lvert g \rvert / 2$. No loss.
- **Another assigned mark** needs the reverse inequality, which costs the factor
  $\gamma = \cos(\Delta/2)$ of the interval’s half-angle, from
  $\lvert n \rvert \ge \gamma(\lambda \lvert g \rvert + \mu \lvert g' \rvert)$.
- **An unused mark** gives, for one of the three other normal directions $J^j n$, the
  inequality $(n - J^j n) \cdot x \ge n \cdot m - J^j n \cdot p$. It is linear in $n$,
  so it holds at one end of the interval, with no loss.
  The alternative $n \cdot (m - p) \le 0$ is excluded only when it fails at both ends,
  and the rule is dropped otherwise.
- **Two tiles.** A separating normal $n$ of one tile lies between the rays of that
  tile’s interval. The other tile’s half-width is linear on that cone when the intervals
  differ, and at least $\lvert n \rvert / 2$ when they coincide.
  Either way some signed ray $g$ incident to one of the two intervals has
  $g \cdot (x_j - x_i) \ge W_i(g) + W_j(g)$, where $W$ is $\gamma \lvert g \rvert / 2$
  for an incident ray and otherwise the smaller half-width at the interval’s two ends,
  by concavity.

Read against that derivation, `exclude.cpp` of #1363 is sound in every place checked:

- The incident offset is `halfUnit * length * (2Q² − d²) / (2Q²)` rounded down.
  Since $\tan(\Delta/2) \le d/Q$, the factor $1 - d^2/(2Q^2)$ is at most
  $\cos(\Delta/2)$.
- Every threshold is rounded so that the accepted set grows.
  Skipped cuts (the `coarse` and `fine` margins, the bounding-box tests, the distance
  test at $\sqrt 2$) only omit necessary conditions.
- A clipped polygon is replaced by the hull of its accepted vertices and of the last
  accepted point on each edge that leaves the union, enclosed outward on the lattice.
  That hull contains the clipped set, because every half-plane piece of a convex polygon
  is the hull of boundary points.
- A split halves one tile’s box with both halves closed, and a class is `EMPTY` only
  when both children are.
  A node or depth limit returns `OPEN`.
- The shortcut that drops a ray implied by its two neighbours is certified at start-up
  in 128-bit integers, and the source’s `--all-rays` build does without it.
- Arithmetic is `int64` and `__int128` throughout.
  There is no floating point in the cover, the class count or the engine of either
  source; `example.py` of #1363 uses `Fraction`, and the feasibility controls in
  `verify_all.py` of #1373 use floats only to build control inputs.

`mark_prover.cpp` of #1373 has the same structure statement for statement (finding F2),
generalised to read the mark count, board, grid and node limit from its input, with a
different branching weight and twelve sweeps instead of ten.
This lane read it in full and found no change that affects soundness.
It does not check that the number of unused marks it is given equals $M - n$, which the
driver supplies correctly.

### 3. What this lane decided with its own programs

The programs were written from the issues, the sources’ prose and the mark coordinates,
and frozen before any source program was opened.

**Cover, exact** (`rlb_cover.py`, rationals; polygon subtraction reused from
`r1287_hitting.py` on `main`, digest-checked).
For B29, B41 and B42 it subtracts the accepted triangles, wall trapezoids and corner
rectangles from the domain of feasible centres and is left with area exactly 0. For A it
is left with exactly $4ab$, the two central rectangles, and then checks the eleven
constants of the pocket argument.

| Claim | Triangles | Largest squared edge | Wall trapezoids | Corners | Area left | Verdict |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| A | 36 | 0.999997222913 | 18 | 4 | $4ab$, pockets only | accepted outside pockets |
| B29 | 45 | 0.971972448221 | 19 | 4 | 0 | accepted |
| B41 | 66 | 0.966008343490 | 22 | 4 | 0 | accepted |
| B42 | 66 | 0.977020711290 | 22 | 4 | 0 | accepted |

The largest edges equal the sources’ stated values.
A probe of 200,000 random poses per claim, each re-evaluated exactly, found no missed
tile for B29, B41 or B42, and six for A, all inside the pockets, as the argument
predicts.

**Classes** (`rlb_run.py classes`). Enumeration and Burnside’s lemma agree, and both
equal the sources’ counts: 1,255, 20,535, 37,526 and 3,611. Claim B29’s marks have one
reflection; the other three sets have four symmetries.

**Exclusion** (`rlb_exclude.cpp`: exact integers, this lane’s own angle grid, its own
propagation and its own split rule; node cap 2,000 per class).

| Claim | Classes run | Excluded | Open | Not reached | Decided at root | Nodes | Largest tree | CPU s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A, sample (stride 4, offset 0) | 314 | 314 | 0 | 0 | 162 | 4,034 | 175 | 143.3 |
| A, the other three residues | 941 | 941 | 0 | 0 | 486 | 10,327 | 153 | 277.4 |
| B29 (stride 64, offset 11) | 321 | 321 | 0 | 0 | 51 | 5,111 | 129 | 121.9 |
| B41 (stride 128, offset 70) | 293 | 293 | 0 | 0 | 17 | 16,209 | 309 | 496.9 |
| B42 (stride 12, offset 5) | 301 | 107 | 0 | 194 | 0 | 31,695 | 1,501 | 1,204.8 |

No class came back open.
The samples were set in the frozen plan by a hash of the bead, the issue and $n$, before
any timing was seen.
The 194 classes of the B42 sample that were not reached are undecided by this lane’s
engine; the source’s engine excludes all 301 (next section).
One B42 class needed 1,501 nodes, so this lane’s engine, which is weaker per node than
the sources’, might leave some of the 3,611 classes open at its cap of 2,000. That would
be a limit of this engine, not evidence against the bound.

### 4. The sources’ own programs

Each was read before it was run, and run with `env -i`, no credentials and Python’s
`-I`.

- **#1363, `verify.py --compare`, in full.** `PASS`: 1,255 `EMPTY` representatives
  covering 4,960 triples, 5,691 nodes, maximum depth 11, 661 decided at the root, and
  the fresh ledger is byte-identical to the retained `expected.txt` (SHA-256
  `bbb842defcdf9396`). 89.7 CPU-seconds.
  The source’s own controls ran first and passed: a broken wall, a missing orbit of
  classes, a one-node budget, the tile that misses the marks, and a feasible 28-tile
  packing that must stay open.
  Its 1,255 representatives, translated to this lane’s mark order, hit each of this
  lane’s 1,255 classes exactly once.
- **#1373, `verify_geometry_exact.py`, in full.** `PASS` for the three certificates,
  with the triangle counts, largest edges and class counts of the tables above.
  0.2 CPU-seconds.
- **#1373, `mark_prover` on this lane’s declared samples.** The program is unmodified.
  It was given this lane’s representative of each sampled class, written in the source’s
  mark order, with the node limits of `verify_all.py` (2,500, and 5,000 for $n = 42$).
- **Not run:** `verify_all.py --full` and `--quick` (the first is the 5.3 CPU-hour
  replay; the second samples by its own rule, and the plan preferred this lane’s
  samples), `mark_prover_alt`, and the Lean file, for which this session has no Lean.

| Claim | Classes | Result of `mark_prover` | Nodes | Largest tree | Depth | CPU s |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| B29 | 321 | `PASS`, 321 of 321 empty | 2,719 | 73 | 8 | 24.6 |
| B41 | 293 | `PASS`, 293 of 293 empty | 6,873 | 167 | 12 | 75.0 |
| B42 | 301 | `PASS`, 301 of 301 empty | 54,301 | 879 | 16 | 497.0 |

## Findings

### Blocking for `V3/C3` of #1373, not a defect of the claims

- **F1. No complete replay of B29, B41 or B42.** The certificates are mark sets; the
  search is recomputed on every check and no tree or ledger is retained.
  The source states 268.8, 1,414.9 and 687.3 seconds on eight threads of an Apple
  Silicon machine, about 0.6, 3.1 and 1.5 CPU-hours.
  This lane’s own engine is slower: from the sample rates it would need about 2.2, 17.7
  and 11.3 CPU-hours. The lane’s allowance was 4 CPU-hours with no computation past 30
  minutes, so the frozen plan sampled.
  On this host the source’s engine took 24.6, 75.0 and 497.0 CPU-seconds on the three
  samples, which scales to about 0.4, 2.7 and 1.7 CPU-hours, 4.8 in all, in line with
  the source’s figures.
  A sample of classes is a diagnostic under stage 4. What a sample does show is limited:
  321 of 20,535 classes is 1.6 percent, and a single class that stays open would defeat
  a bound.

### Provenance and licence

**F2. #1373’s primary engine restates #1363’s, without saying so, and the repository has
no licence.** `mark_prover.cpp` opens “100% Clean-Room Generalized 128-Bit Exact Integer
Unit-Square Packing Exclusion Engine”.
Compared with `exclude.cpp` of #1363, committed on 2026-12-21 under MIT, it has the same
routines in the same order: bounding-box distance test, monotone-chain hull, outward
enclosure, clip with the same two skip rules, offsets, shortcut certificate, per-tile
profile, separation tables, search.
It also has the same constants where a rewrite would have no reason to agree: `UNIT`
4,000,000, margins $50000\,Q^2$ and $14000\,Q^2$, reach 2,840,000, movement threshold
50,000, depth limit 60, the `+1` allowance in the shortcut inequality and the weight
$13/10$ in the split rule.
`rlb_similarity.py` replaces every identifier by one placeholder, drops comments and
aligns the token streams:

| Compared with `exclude.cpp` (6,064 tokens) | Ratio | Common runs of 40 tokens or more | Tokens in them | Longest |
| --- | ---: | ---: | ---: | ---: |
| `mark_prover.cpp` of #1373 | 0.681 | 29 | 2,125 | 231 |
| `mark_prover_alt.cpp` of #1373 | 0.533 | 15 | 817 | 98 |
| `rlb_exclude.cpp`, this lane’s engine, written from the prose | 0.199 | 0 | 0 | 0 |

So the engine #1373 calls its “Completely Independent Second” implementation also shares
long passages with #1363’s. The wall routine of `verify_geometry_exact.py` is
`wall_test` of #1363’s `cover.py`, with a failure returned instead of raised.
The repository names #1363 only as the previous value, names neither its author nor
FFMeat, whose method #1363 credits, and carries no licence, while MIT asks that its
notice accompany copies and substantial portions.

Three consequences follow.

- The “independent” of #1373’s README describes its two engines relative to each other,
  not to #1363. Agreement between #1373’s primary engine and #1363’s engine is not
  independent evidence.
- Without a licence nothing in the repository may be copied, so this packet retains
  digests only, and an import would need the author’s grant.
- The credit for the method is the owner’s question (Q3).

### Minor

- **F3. #1363 links a branch.** The issue points at `tree/main/s29_5849_dec21`. The
  subtree is unchanged since `a6fbedaa3dac`, but the link itself can move.
- **F4. AI-assistance statements disagree in #1363.** The issue, `README.md` and the
  paper say “GPT-6.3 Astra did the work”; the commit carries a `Co-Authored-By: Claude
  Opus 5.5` trailer and a `Claude-Session` line.
  Earlier reviews of this author’s reports record the same pattern.
- **F5. #1373 assigns itself rungs and ranks.** The README, `verify_all.py` and the
  program headers say “All-Time World #1”, “V3/C3 Rigor” and “100%” throughout, and
  credit “Yubin Kim (MIT)”. Rungs are this repository’s to assign, and its credit rule
  omits affiliations. The docstring of `verify_geometry_exact.py` still says
  $s(41) > 6.825$.
- **F6. The Lean file proves less than the README’s summary suggests.**
  `MarkCoverReduction.lean` states an inequality for the corner lemma, the triangle
  lemma over integers in the tile’s frame, positivity of a quartic with positive
  coefficients, and a one-line logical step (`no_packing_of_all_missing_refuted`). None
  of them mentions a certificate, a mark or a search, so “Lean 4 kernel-reduced proofs”
  of the three bounds overstates it.
  Not run here.
- **F7. #1373’s second engine is exhaustive for $n = 29$ only.** By the README it ran
  200 of 3,611 classes for $n = 42$ and 400 of 37,526 for $n = 41$.

## Replay Receipts and Negative Controls

Host: a shared 4-core Linux container, g++ 13.3.0, Python 3.14.7 for this lane’s
programs and the system’s 3.13 for the sources’.
Its load average stood between 12 and 38 throughout, so wall times are several times the
CPU times and are not a property of the programs.

All controls were frozen with the plan and run with the frozen programs.

| Control | What | Expected | Result |
| --- | --- | --- | --- |
| K0 | Seven synthetic self-tests of the three programs | all pass | pass |
| K1, A | Marks and board scaled to 5.933836, just above the standing upper bound | not certified | cover refused; five tiles of `W-known-best-n029` contain no scaled mark |
| K1, B29 | The same for B29’s marks | not certified | cover accepted, every witness tile hit, witness class $\{12, 13, 16, 25\}$ **open** |
| K1, B41 | Scaled to 6.926696 | not certified | cover accepted, every witness tile hit, witness class $\{15, 20, 22, 33\}$ **open** |
| K1, B42 | Scaled to 7.000002 | not certified | cover not accepted (undecided); three tiles of the $6 \times 7$ grid contain no scaled mark |
| K2 | Per mark set: delete the mark nearest the centre; move the first mark by $1/5$; delete the last mark | refused with an exact missed pose | 12 of 12 refused, each with exact missed poses |
| K3 | Marks at the centres of a real packing (the grid for 42, `W-known-best-n029`, `W-known-best-n041`, a $5 \times 5$ grid) | never excluded | 4 of 4 open |
| K4a | Two marks $1/10$ apart on a board of side $6/5$ | excluded | excluded at the root |
| K4b | Six marks on a line in a rectangle | excluded | skipped: the engine takes square boards only |
| K5 | Class counts two ways | agreement | agree, and equal the stated counts |
| K6 | A’s and B29’s first sampled class on a board of 5.933844 with marks unscaled | recorded only | both excluded (3 and 87 nodes) |

K1 is the control that a bound above the standing upper bound cannot be certified.
For the two mark sets that still cover the enlarged board, the engine has to leave open
the class that the standing packing induces, and it does.
In K1 for B42 the cover checker returned undecided, with 17.09 square units of centres
uncertified and no missed pose among 20,000 random ones; the missed tiles come from
evaluating the grid packing directly.
K3 and K1 were run with a node cap of 300, not 2,000, to fit the host.

## Things That Did Not Go to Plan

- **The $n = 42$ sample was stopped by the wall-clock cap.** The frozen engine ran the
  301 sampled classes with eight processes under the plan’s 25-minute cap and reached
  46, each process holding a few percent of a core.
  `rlb_continue.py` gave the 255 unreached classes to the same engine, with the same
  node cap, for another 25 minutes, and 61 more were decided.
  The other 194 were left: at that rate the sample needed about two more hours of wall
  time for 30 CPU-minutes of work.
  All 107 decided classes are excluded.
- **Claim A was extended to every class as three runs, not one.** The plan allowed a
  stride-1 run if four times the sample’s cost fitted the allowance.
  Under the host’s load one run of all 1,255 classes risked the 25-minute cap, so the
  other three residues of stride 4 were run separately; together with the sample they
  are all 1,255 classes.
- **Four helper programs were written after the checker freeze.** `rlb_author_map.py`
  translates class indices between this lane’s mark order and the sources’, and
  `rlb_perturb.py` writes the K2 inputs, `rlb_continue.py` re-submits unreached classes
  to the frozen engine, and `rlb_similarity.py` produces the table of finding F2. None
  decides a class or a cover.
  They are listed apart in the packet.
- **Lint.** The clean-room programs sit under `packing/resources/`, which Ruff and
  BasedPyright exclude for retained review programs, so they are not held to the
  project’s lint floor.

## Questions for the Owner

- **Q1. The overlap at $n = 29$.** #1363 (2026-12-21T15:13:25Z, 5.849, confirmed here)
  and #1373 (2026-12-23T00:52:00Z, 5.890, sampled here) are from different authors two
  days apart. The report-order rule was written for upper bounds.
  Which value is recorded, in what order, and with what credit?
- **Q2. A complete replay of #1373.** It needs about 5 CPU-hours with the source’s
  engine (5.3 by the source’s figures, 4.8 scaled from the samples run here), more than
  this lane’s allowance and its 30-minute rule.
  Is it authorised, and by which engine?
- **Q3. Licence and attribution of #1373.** Should the author be asked for a licence and
  for an acknowledgement of #1363’s engine and of FFMeat’s method before anything is
  imported?
- **Q4. Credit strings.** How should the credits read, given that “Yubin Kim (MIT)”
  carries an affiliation and that #1363’s AI-assistance statements disagree with its
  commit trailer?

## Cost

This lane used about 56 CPU-minutes of its 4 CPU-hour allowance: 37 for its own
exclusion runs, 12 for the sources’ programs, and the rest for trials before the freeze,
covers and controls.
No computation ran past 30 minutes.

## Custody Digests

Full lists are in the packet’s `pins.json`. SHA-256 prefixes:

- #1363, commit `a6fbedaa3dac`, subtree tree `5e605dc62119`: `SHA256SUMS`
  `d6abf109514a56ef` · `LICENSE` `324f918c18cdddf7` · `exclude.cpp` `efdf7229` ·
  `verify.py` `9c383c18` · `expected.txt` `bbb842defcdf9396`
- #1373, commit `229359883bbc`, tree `b20c5743dab8`: `SHA256SUMS.txt` `b6ab3c89c33c85d5`
  · `cert_n29_L5890200.json` `c4168bfd` · `cert_n41_L6850200.json` `7fb224b5` ·
  `cert_n42_L6900200.json` `868a2121` · `mark_prover.cpp` `cd9da375` ·
  `mark_prover_alt.cpp` `6725e8df` · `MarkCoverReduction.lean` `a8508fec` ·
  `verify_geometry_exact.py` `60d894a5` · `verify_all.py` `ae4b5665`
- This lane’s freezes: `frozen/plan-frozen-digests.txt`,
  `frozen/checker-frozen-digests.txt` and `frozen/findings-frozen-digests.txt` in the
  packet.

## Addendum, 2026-12-23: Complete Replay of #1373

Replay lane `lane-p1373` (bead `think-t99g`) ran the class exclusion of B29, B41 and B42
on every class, at standing `main` commit `5b04d6786f`, within the owner’s cap of 40
CPU-hours per item. This is the replay that finding F1 says was missing and question Q2
asks about. The lane was not blind: it began from this review and its packet, and it
reuses the review’s class lists, mark sets and clean-room engine unchanged.
It adds no registry record and assigns no rung.
The sections above stand as written; this addendum says what has been replayed since.
Receipts:
[`replay-1373-2026-12-23/`](../../../packing/resources/web/lower-bounds-1363-1373-review-2026-12-23/replay-1373-2026-12-23/README.md)
in the packet.

### What Was Replayed

| Claim | Classes | Source’s engine `mark_prover` | Review’s clean-room engine `rlb_exclude` | By both |
| --- | ---: | --- | --- | ---: |
| B29 | 20,535 | all 20,535 excluded, 0 open, 0 not reached | all 20,535 excluded, 0 open, 0 not reached | 20,535 |
| B41 | 37,526 | all 37,526 excluded, 0 open, 0 not reached | 293 excluded, the review’s sample; the other 37,233 **not run** | 293 |
| B42 | 3,611 | all 3,611 excluded, 0 open, 0 not reached | 602 excluded, 0 open; the other 3,009 **not run** | 602 |

No class came back open from either engine, and no chunk was stopped.
The cover and the class counts were verified exactly by the review and were not redone;
the class lists rebuilt here have the digests of the review’s receipts.

- **B29 now has two complete replays by two engines**, the source’s and the review’s,
  which was written from the prose before the source’s programs were opened.
- **B41 and B42 have one complete replay each, by the source’s engine alone.** The
  clean-room engine covers 0.8 percent of B41’s classes and 16.7 percent of B42’s.

### The Source’s Engine on Every Class

The pin was recreated with `git clone --no-checkout` and a checkout of `229359883bbc`
into an empty directory: tree `b20c5743dab8`, and all ten files match `pins.json`.
`mark_prover.cpp` (SHA-256 `cd9da375…`) was built with the command of the source’s
`verify_all.py`, `g++ -O3 -std=c++20 -pthread`, with the binary outside the source tree.
It was run as in the review’s sample runs: unmodified, on this review’s representative
of each class written in the source’s mark order by the packet’s `rlb_author_map.py`,
with the node limits of `verify_all.py` (2,500, and 5,000 for $n = 42$). Each chunk is
one residue of the class list, run as one single-threaded process under `env -i`, three
at a time.

| Claim | Chunks | Classes | Excluded | Open | Not reached | Closed at root | Nodes | Largest tree | Depth | CPU s | Largest chunk, CPU s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B29 | 21 | 20,535 | 20,535 | 0 | 0 | 5,456 | 162,613 | 109 | 12 | 1,568.7 | 93.5 |
| B41 | 38 | 37,526 | 37,526 | 0 | 0 | 4,181 | 952,504 | 833 | 15 | 11,274.6 | 358.1 |
| B42 | 19 | 3,611 | 3,611 | 0 | 0 | 0 | 629,161 | 1,877 | 17 | 5,801.0 | 331.6 |

That is 78 chunks and 18,644 CPU-seconds, 5.18 CPU-hours, against the 4.8 the review
scaled from its samples and the 5.3 of the source’s figures.
The program prints one line per run and names only open classes, so a class’s verdict
here is its chunk’s: every chunk printed `PASS` with all of its classes empty and exit
status 0. The ledgers list each class with its chunk.

**Against the source’s published counts.** The class counts and the absence of open
classes agree.
The search statistics differ slightly, because the source’s driver picks a
different member of each orbit:

| Claim | Statistic | Published | Replay, review’s representatives | Comparison, source’s representatives |
| --- | --- | ---: | ---: | ---: |
| B29 | closed at root | 5,467 | 5,456 | 5,467 |
| B29 | nodes | 162,713 | 162,613 | 162,713 |
| B29 | largest tree, depth | 109, 10 | 109, 12 | 109, 10 |
| B41 | closed at root | 4,085 | 4,181 | not run |
| B41 | nodes | 942,542 | 952,504 | not run |
| B41 | largest tree, depth | 555, 15 | 833, 15 | not run |
| B42 | nodes | 626,279 | 629,161 | not run |
| B42 | largest tree, depth | 1,877, 17 | 1,877, 17 | not run |

The comparison column is a second run for $n = 29$ only.
`replay_source_order.py` rebuilds the source’s list, the first member of each orbit in
the source’s index order, from this review’s classes and symmetries, and the unmodified
program then reproduces the four published figures for $n = 29$ exactly, with all 20,535
classes empty. So for B29 the differences come from the choice of representative alone.
For B41 and B42 that is the likely cause and was not tested.

**Against the review’s samples.** The three sample runs were repeated with one thread,
and each output line is identical to the review’s receipt: 321 of 321, 293 of 293 and
301 of 301 empty, with 2,719, 6,873 and 54,301 nodes.

### The Clean-Room Engine

`rlb_exclude.cpp` is the packet’s file unchanged (SHA-256 `06430998…`, the frozen
digest), built with the packet’s command and driven by the packet’s `rlb_run.py` and
`rlb_continue.py` with the review’s node cap of 2,000.

| Claim | Classes run here | Excluded | Open | Not reached | Closed at root | Nodes | Largest tree | Depth | CPU s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B29, all 24 residues of stride 24 | 20,535 | 20,535 | 0 | 0 | 3,489 | 304,375 | 175 | 16 | 8,710.4 |
| B42, the 194 sampled classes the review did not reach | 194 | 194 | 0 | 0 | 0 | 80,782 | 1,421 | 19 | 3,388.6 |
| B42, rank 6 modulo 12 | 301 | 301 | 0 | 0 | 0 | 114,415 | 1,875 | 19 | 5,554.6 |

- **B29 is complete.** The run includes the review’s 321 sampled classes again, and each
  has the verdict, node count and depth of the review’s receipt.
- **B42’s declared sample is complete**: 107 classes by the review and 194 here, all 301
  excluded. One further residue, rank 6 modulo 12, brings the clean-room coverage of B42
  to 602 classes, those of rank 5 or 6 modulo 12.
- **One class of B42 needed 1,875 of the 2,000 nodes allowed.** The review warned that
  this engine, weaker per node than the source’s, might leave a class of B42 open at its
  cap. None of the 602 is open, and the margin is small.
- **B41 was not extended**, by the lane’s brief: the clean-room engine still covers the
  review’s 293 sampled classes and no others.

The classes of B42 cost 17.5 and 18.5 CPU-seconds each here, against the 11.3 of the 107
that the review decided first.
At that rate the 3,009 remaining classes of B42 need about 15 CPU-hours with this
engine. The review’s estimate for B41 with it, 17.7 CPU-hours, was not re-measured.

### What the Replay Is Evidence Of

Finding F2 stands: `mark_prover.cpp` substantially restates `exclude.cpp` of #1363. A
complete run of it by a second party therefore confirms that the source’s program gives
the stated result on every class, on another machine and architecture and with a class
list derived independently.
It is a replay. It is not an independent implementation, and for B41 and B42 it is the
only complete check there is.
A fault in the shared design of that engine would pass through this replay unseen; the
review’s reading of the engine, in section 2, is what stands against that.

The clean-room engine was frozen before either source’s programs were opened, and the
review’s token comparison found no common run of 40 tokens between it and #1363’s
engine. Where it was run it adds an independent decision of the same classes:

- for B29, of every class;
- for B42, of 602 classes, one sixth of the list, in two residues each chosen before any
  of its classes was run;
- for B41, of the 293 sampled classes only.

Whether one complete replay by the source’s engine, with the clean-room coverage above,
is enough for B41 and B42 is the owner’s decision.
So is whether to spend about 15 CPU-hours on B42 and about 18 to 20 on B41 to finish
them with the clean-room engine; each fits the cap of 40 CPU-hours per item.
Questions Q1, Q3 and Q4 are untouched.

### Cost and Departures

About 10.9 CPU-hours of the lane’s allowance of 12, on a shared 4-core Linux container
(g++ 13.3.0, Python 3.14.7 for every Python program), between 08:58 and 13:07 UTC with a
load average of 3 to 8:

| Part | CPU s |
| --- | ---: |
| Source’s engine, all classes of B29, B41 and B42 | 18,644.3 |
| Clean-room engine, B29 in full | 8,710.4 |
| Clean-room engine, B42: rest of the sample, then one residue | 8,943.2 |
| Comparison run for $n = 29$ on the source’s representatives | 1,967.2 |
| Rerun of the review’s three samples | 810.1 |

No process passed 30 CPU-minutes; the largest used 1,541.0 CPU-seconds.

- **The clean-room engine was not extended over all of B42.** The brief asked for that
  if the allowance permitted.
  After the other runs about 3 CPU-hours were left and the remaining 3,310 classes
  needed about 16, so one residue of 301 classes was run.
- **Two runs were added that the brief did not name**: the comparison on the source’s
  representatives for $n = 29$ and the rerun of the three samples, 0.77 CPU-hours
  together. They explain the difference from the published counts and tie the replay to
  the review’s receipts.
- **The raw clean-room receipts are not retained**, to keep about 1.7 MB of indented
  JSON out of the repository.
  Their digests and totals are in `summary.json`, and every row is in the ledgers.
- The source’s second engine `mark_prover_alt` and its Lean file were not run, as in the
  review.

Custody: `mark_prover` as built `fc53ce43f798242b`, `rlb_exclude` as built
`0207a0912c573e86`; class lists `048eb624bd9d647c` (B29), `dd8009cf0de904a6` (B41) and
`d4e5da18cfbdeb96` (B42), as in the review’s receipts; the receipts’ digests are in
`SHA256SUMS` of the replay directory.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
