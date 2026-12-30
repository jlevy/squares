# De Winter’s Seven Lower Bounds Between 775 and 1015 by Strip Contraction (#1421): Stage 4 Mathematical Review

**Date:** 2026-12-24 UTC. **Subject:** issue
[#1421](https://github.com/jlevy/squares/issues/1421) (“Larger lower bounds for seven
counts between 775 and 1015”), filed 2026-12-24T10:36:05Z by `JoostdeWinter`, with no
comment and the label `intake` when read.

**Every bound in this issue is conditional on the covering inequality of issue
[#1399](https://github.com/jlevy/squares/issues/1399) for $k \ge 26$.** That inequality
is asa.jp’s: a measure $\mu$ on $[0, k]^2$ of mass $k^2 - \sigma$,
$\sigma = 4950281786640/618475290624 \approx 8.004009$, giving every closed unit square
in the board measure at least 1. It is
[reviewed on `main`](review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md) with all 54 of
its compiled evaluations replayed, and it is **not registered**. This review uses it and
does not re-audit it.

| Pinned object | Identity |
| --- | --- |
| Repository | [JoostdeWinter/square-packing@2236f8f6](https://github.com/JoostdeWinter/square-packing/tree/2236f8f613735057a82aeb81a700e8d48ab3f61f/seven_lower_bounds_dec24), commit `2236f8f613735057a82aeb81a700e8d48ab3f61f`, 2026-12-24T10:30:27Z, MIT; folder `seven_lower_bounds_dec24`, tree `0e28c5d894f62af1f809481074710309c0e4ba90`, 37 files |
| `SHA256SUMS` | SHA-256 `2810d421…74f4`; 36 of 36 lines equal the files written out of Git at the pin |
| The note, `strip/Strip-Contraction.pdf` | SHA-256 `7b56dee5…07b6`, as the issue states; ten pages; its TeX source `bb697e1b…06f8` |
| The table, `certificates/cover_c8.txt` | SHA-256 `53ee92fa…8ff7`, as the issue states; Git blob `caa21b2ae4e9…`, the same blob as `k26_and_up/cover_c8.txt` at asa.jp’s pin `c393827610a7…` |
| Parameters, `strip/cases.tsv` | SHA-256 `64d92a46…1e8d` |

**Reviewed at:** `main` at `56ee56a22e`, merged again at `a55b72dd01` before the review
was written; the merge changed no entry of `results.yaml`.

**Reviewer:** Claude Fable 5.2, run as the blind stage 4 review lane `lane-r1421` (bead
`think-djhy`). The source names GPT-6.3 Astra as the author of the note and of its
programs and Claude Opus 5.6 as the checker of the proof and author of a second set of
programs, so **the reviewer shares a model family with one of the producers**; see
[AI Statement](#ai-statement).
The lane froze its plan and its own derivation (`ee4b8bf2d2`) before the source was
cloned, its clean-room checkers (`60edd8376f`) before any program of the source was
opened, and its findings (`dce7608232`) before writing this document.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1421-review-2026-12-24/`](../../../packing/resources/web/de-winter-1421-review-2026-12-24/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class and decides no question of credit, novelty or order.

The issue claims, for unit squares with free rotations and disjoint interiors:

- **Seven strict lower bounds:** $s(775) > 27.936310$, $s(832) > 28.948510$,
  $s(891) > 29.954990$, $s(951) > 30.918410$, $s(952) > 30.959440$,
  $s(1014) > 31.925360$ and $s(1015) > 31.962850$.
- **Two general bounds** for positive integers $j$:
  $s(k^2 - 8 - j) > k - j/(2(k - 19.10))$ for $k \ge 30$ and $6j \le k - 20$, and
  $s(k^2 - 8 - j) > k - j/(2(k - 18.69))$ for $k \ge 32$ and $5j \le k - 19$.

## Verdict

**No defect found. Given the covering inequality of issue 1399, each of the seven bounds
and both general bounds follows from the note, as far as one reading of a ten-page hand
proof, an exact recomputation of its arithmetic and a sampling test of its central lemma
can establish.**

| Part | Verdict | How |
| --- | --- | --- |
| The covering inequality of issue 1399, $k \ge 26$ | **not verified here** | taken from the review on `main`; unregistered |
| Custody: pin, both stated digests, the table against asa.jp’s blob | **verified** | exact, from Git objects |
| The table as the note reads it: $\sigma$, the centre, $R_0$, $\nu \le \mu$ | **verified** | exact recomputation with the 1399 packet’s reader |
| The geometric argument, pages 2 to 9 of the note | **verified** | by reading; every step re-derived, ten unstated steps supplied (finding L4) |
| The wall lemma, tile by tile | **no counterexample** | sampling, 13,199 tiles; containment at 14,000 poses |
| The two projection guards | **verified** | exact, by the reviewer’s own intervals |
| The cost table of the turn (the note’s numerical lemma) | **not verified as a theorem** | proved by one program of the source, read in full and run here; sampled here at 992,947 poses with no violation |
| The seven bounds from criterion (2) | **verified** | exact recomputation; each stated side is rounded down |
| The two general bounds from criterion (2) | **verified** | exact: the note’s affine inequality, and 26,294 pairs evaluated directly |
| Consistency with `main` | **verified** | each claim is above every standing lower bound and below every standing upper bound |

What the owner and the author should know before the detail:

- **The proof is a hand proof with one computed table inside it.** The step from the
  1399 measure to these bounds is the note’s own argument: about 300 lines of TeX, not
  formalized. Its one computational lemma, a table of 196 costs, is proved by an integer
  interval program of the source.
  This review read that program, found its rounding sound, ran it, and sampled the table
  independently; it did not re-prove it (finding M2).
- **The margins are thin by construction.** The seven mass margins are
  $2.4 \times 10^{-4}$ to $3.8 \times 10^{-4}$, against a turn term of 0.07 to 0.16 in
  the same balance. The parameters were chosen at the edge.
  Each constant that enters was recomputed exactly here, and the stated sides are still
  $2.9 \times 10^{-5}$ to $4.5 \times 10^{-5}$ below what the criterion certifies.
- **Without the wall step the 1399 measure gives nothing here.** The reviewer’s own
  stretch, written before the source was seen, gains only where the measure is plain
  area and proves no bound at any of the seven counts
  ([The Blind Stage](#the-blind-stage)).
- **The comparison column of the issue is not `main`.** Against what `main` holds, the
  gains are 0.0073 to 0.0440 (finding L1).

Credit, evidence class, the conditional status and the order against issue 1402 are the
owner’s and are listed under [Questions for the Owner](#questions-for-the-owner).

## The Seven Bounds, Recomputed

**Verified by exact recomputation** (`out/bounds.json`, `out/reach.json`,
`out/blind.json`). The program was frozen before the source’s programs were opened and
works from the note’s criterion (2) and the seven rows of `strip/cases.tsv`.

Criterion (2) reads: with the hypotheses (1) on $w, d, \beta, e$, and with $T$, $S$,
$E$, $M$ as the note defines them, $\sigma + 2e(TS - E) - e^2T^2 > 8 + j$ implies
$s(k^2 - 8 - j) > k - eM$.

| $n$ | $k$ | $j$ | Stated side | $k - eM$ | Mass margin | Certified at the note’s $w, d, \beta$ | `main` holds | Gain over `main` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 775 | 28 | 1 | 27.936310 | 27.936340541 | 0.00023543 | 27.936355 | 27.892290701 (`T-180`) | 0.044019298 |
| 832 | 29 | 1 | 28.948510 | 28.948538534 | 0.00024905 | 28.948551 | 28.9340142 (`T-462`) | 0.0144958 |
| 891 | 30 | 1 | 29.954990 | 29.955012778 | 0.00030901 | 29.955026 | 29.9385699 (`T-462`) | 0.0164201 |
| 951 | 31 | 2 | 30.918410 | 30.918426340 | 0.00031850 | 30.918439 | 30.886166994 (`T-180`) | 0.032243005 |
| 952 | 31 | 1 | 30.959440 | 30.959459163 | 0.00028022 | 30.959470 | 30.9424512 (`T-462`) | 0.0169888 |
| 1014 | 32 | 2 | 31.925360 | 31.925383987 | 0.00037723 | 31.925398 | 31.918016476 (`T-462`, general) | 0.007343523 |
| 1015 | 32 | 1 | 31.962850 | 31.962874405 | 0.00029139 | 31.962885 | 31.945689935 (`T-462`, general) | 0.017160064 |

- **Hypotheses (1)** hold in all seven rows.
  The two that are tight are $w\beta\lambda > 0.0108$ (slack $3.1 \times 10^{-5}$ to
  $4.9 \times 10^{-5}$) and $2(d\lambda)^2 > 1$ (slack 0.0028 to 0.0054).
- **Each stated side is below $k - eM$**, by $1.6 \times 10^{-5}$ to
  $3.1 \times 10^{-5}$. A strict bound must be rounded down and these are.
  The margins and side differences equal those the source’s `check.py` prints, digit for
  digit.
- **The stated digits are not the reach.** Lowering $e$ until the margin is exhausted,
  at the note’s $w$, $d$ and $\beta$, certifies the sides of the seventh column.
  A float search over 6,000 random triples $(w, d, \beta)$ per count found nothing above
  them, which is no proof of optimality.
- **Upper bounds.** The standing upper bound at each count is the grid packing of side
  $k$. Every claim is strictly below it, by 0.0372 to 0.0816, and below the ceiling
  $k\sqrt{n/(k^2 - \sigma)}$ that the 1399 measure imposes on any argument of this kind.
- **Controls** (`programs/controls-plan.json`). N1, each stated side raised by
  $10^{-5}$: still certified, seven of seven, as the previous point explains.
  N2, each side raised to the ceiling: rejected, seven of seven.
  N3, $\sigma$ lowered by $4 \times 10^{-4}$: rejected, seven of seven.
- **Sensitivity.** With $R_0$ lowered by 0.01, or with the constant $I$ of the turn cost
  raised by a tenth, all seven margins are negative.
  The turn term $2eE$ is 0.070 to 0.158, between 6.5 and 11.4 per cent of the gain term
  $2eTS$.

## The General Bounds

**Verified by exact recomputation** (`out/general.json`).

The note takes $d = 0.74$ and $(k_0, A, r, w, \beta, e_*)$ equal to
$(30, 19.10, 6, 2, 0.0057, 0.038)$ or $(32, 18.69, 5, 3, 0.0038, 0.031)$, and for
$rj \le k - \lceil A \rceil$ sets $e = j/(2(k - A)M)$, so that
$k - eM = k - j/(2(k - A))$. It reduces criterion (2) to an inequality affine in $k$.

- **The affine inequality** is positive at $k_0$ with positive slope: 0.152415 and
  0.689254 for the first pair, 0.008898 and 0.335804 for the second.
  Its second difference is exactly zero.
- **The reduction** uses $eM \le 1/(2r)$, $e \le e_*$, $0 < T \le M$, $S > k - 17.208$
  (here $S = k - 17.207045$) and $\sigma > 8$; each was checked.
  Hypotheses (1) hold at $e_*$ and then at every smaller $e$.
- **Direct evaluation** of criterion (2) at every pair $(k, j)$ in range with
  $k \le 400$: 11,903 and 14,391 pairs, no failure, least margins 0.0061 and 0.0052.
- **The ranges are those of the affine argument, not the reach** (control N4). One more
  $j$ at $k_0$ still passes criterion (2), and so does $A$ lowered by 0.01 at every pair
  to $k = 400$. At $k_0 - 1$ the hypothesis $w \le (k - 24 - 2\rho)/2$ fails.
- **The first general bound adds nothing** (finding L3). For $k \ge 32$ the second is
  larger and holds on a larger range.
  At $k = 30$ and $31$ the first gives only $j = 1$: $s(891) > 29.954128$ and
  $s(952) > 30.957983$, both below the table’s bounds.
  The second gives $s(1014) > 31.924869$ and $s(1015) > 31.962434$, below the table’s by
  $4.9 \times 10^{-4}$ and $4.2 \times 10^{-4}$.

## The Mathematics

The note was read in its TeX source, line by line; page numbers are those of the PDF.
What follows states each step, whether its proof is complete, and how it was checked.

### The Setting

A packing of $n$ unit squares in a square of side less than $k - eM$ is translated into
the open square $(0, F(k))^2$, where $F(x) = (1 - b)x - e\int_0^x h$ is increasing with
$\lambda \le F' \le 1 - b$, $F(k) = k - eM$, and $h$ is a trapezoid supported on
$[12.82, k - 12.82]$ with ramps of width $w$. The map $\Phi = (F, F)$ is a bijection of
the open board $B = (0, k)^2$ onto the open contracted board.
For a tile $U$, the stretched tile is $P = \Phi^{-1}(U)$.

- **The stretched tiles are pairwise disjoint closed sets inside $B$.** The note first
  makes the closed tiles disjoint by dilating the centres about the board’s centre (line
  117): each unit tile then lies strictly inside the scaled copy of itself, and the
  scaled copies have disjoint interiors.
  A side strictly below $k - eM$ leaves the room.
  **Complete.** This is what prevents any double count between tiles: each $P$ is
  measured once, and $\sum \mu(P) \le \mu(B)$ holds for any measure, line mass included.
- **Strictness** (line 114). The argument excludes every side below $k - eM$, so
  $s(n) \ge k - eM$. The hypotheses (1) and the strict inequality (2) survive a slightly
  smaller $e$, which gives a larger excluded side.
  **Complete.**

### The Two Measures the Note Builds

- **$\nu \le \mu$** (line 84). On the strip $C \times (0, 12)$, $C = [12, k - 12]$, the
  note takes at each height the least area density over the 12 column positions, and on
  each line $y = 1, \dots, 11$ the least of the 12 line densities: a one-dimensional
  measure $\eta$ with $\eta((0, 12)) = R_0$. Then $\nu = dx \otimes \eta$ on the strip,
  its mirror images on the other three, plain area on $C^2$. The note says $\nu \le \mu$
  “by periodicity and symmetry”.
  **Verified exactly** at sides 28 to 32, cell by cell and line by line on all four
  strips, with $R_0 = 3646939895/1073741824$; the centre has density one and no line
  mass in it or on its boundary (`out/table.json`).
- **The line mass perpendicular to a wall is not in $\nu$.** In the strip the lines
  $x = i$ carry between 0.087 and 0.396 per unit length.
  $\nu$ leaves all of it in $\mu - \nu$. This is what the reviewer’s blind derivation
  named as the obstacle: the 1399 review found upright squares along the walls with
  $\mu$ exactly 1, and stretching such a tile along the wall gains only what is not
  rail.
- **The cost measure** (line 204):
  $\mathcal{D} = \alpha(x)\,dx \otimes \eta + \eta \otimes \alpha(y)\,dy - \alpha(x)\alpha(y)\,dx\,dy$
  with $\alpha = eh + b\,\mathbf{1}_{C_*}$. That $0 \le \mathcal{D} \le \nu$ and that
  its total is $2eTS - e^2T^2$ were **verified by reading**, and the total again
  numerically by the reviewer’s integrator to $10^{-14}$.

### The Wall Step

The proof needs, for every tile, $\mu(P) - 1 \ge \mathcal{D}(P) - \text{loss}$, with the
losses summing to at most $2eE$. Three cases, by whether the projection of $P$ on each
axis lies inside $C$ (“interior”).

- **Both axes interior** (line 218). $P \subset C^2$, where $\mu$ is area, and
  $\operatorname{area}(P) - 1 = \int_P (1 - F'(x)F'(y)) \ge \mathcal{D}(P)$ because
  $1 - F' \ge \alpha$. **Complete.** No loss.
- **Otherwise the note puts a closed unit square $Q$ inside the interior of $P$.** This
  is the central lemma, and three things about it need saying:
  - *Why $Q$ weighs at least 1.* $Q$ is a genuine closed unit square, and it lies in the
    open board because $Q \subset \operatorname{int} P \subset B$. The 1399 inequality
    applies to it as it stands.
  - *How the rest of $P$ is credited.* Since $\mu - \nu \ge 0$ and $Q \subset P$,
    $\mu(P) = \nu(P) + (\mu - \nu)(P) \ge \nu(P) + (\mu - \nu)(Q) \ge 1 + \nu(P) - \nu(Q)$.
    The rail mass perpendicular to the wall sits in $\mu - \nu$; it is used once, inside
    $\mu(Q)$, and nothing of it in $P \setminus Q$ is claimed.
    **Complete; there is no double count.**
  - *Why $Q$ is not simply the unit square at the stretched centre.* A coordinatewise
    stretch of a turned square does not contain the turned unit square at the same
    centre. In the reviewer’s sample it fails at 9,940 of the 10,500 poses with one axis
    interior.
- **One axis interior** (lines 220 to 231), say $x$. $Q$ has a centre shifted along the
  wall to $(Z, Y)$ and an angle $\theta \le \phi$. Then $\nu(Q)$ is $A_\theta(Y)$, the
  $\eta$-integral of the horizontal chords of a unit square at height $Y$ and angle
  $\theta$, and the change of variables $T$ that carries $P$ to an enlarged copy of the
  unit square at the stretched centre gives $\nu(P) - \mathcal{D}(P) \ge A_\phi(Y)$. So
  the loss is $A_\theta(Y) - A_\phi(Y)$: the cost of the turn.
  **Verified by reading.** The points checked: $P$ avoids $y \in C_*$; $T$ is the
  identity where $\eta$ is not length, because the stretched centre is at most
  $12 + d < 12.82$ from the wall; $(1 - b)T_x'T_y' \le (1 - \alpha(x))(1 - \alpha(y))$;
  chords of a square do not grow with offset, so the enlargement only helps.
- **Neither axis interior** (line 233). $Q$ is the unit square at the stretched centre
  with the tile’s own angle, and
  $\mu(P) - 1 \ge \int_P (1 - J_0)\,d\nu \ge \mathcal{D}(P)$, region by region.
  **Verified by reading.** No loss.

### Centring and Containment

- **The shift** (lines 124 to 137). $Z$ is defined by balancing the largest and smallest
  value of a residual $R(v)$ over the square’s central span, equation (3). Existence and
  uniqueness: each value of $R$ increases in $Z$ at rate at least
  $2\lambda/e - 2/w > 0$. **Complete**, once $w\lambda > e$ is noted.
- **The angle** (lines 139 to 144). $\theta$ solves $\phi = \theta + \arctan z$ with
  $z = eHsa/(1 - b - eHca)$, equation (4), by continuity between $\theta = 0$ and
  $\theta = \pi/4$. **Complete.** The root need not be unique; any root serves.
- **The oscillation bound (5)** (lines 146 to 173) rests on a one-dimensional
  rearrangement estimate for a nonnegative Lipschitz function.
  **Re-derived in full**: the quantile function keeps the Lipschitz constant, the
  maximiser is $q = (1 - p)r/p$, and the two signs of the oscillation are covered by a
  set and its complement.
  The consequences $\lvert\delta\rvert \le \min(aH, B_0)$ and
  $\lvert Z - X\rvert \le 3e/(16w\lambda)$ follow.
- **Containment** (lines 175 to 198). For the outward normal $(c', s')$ of $U$, the note
  reduces to one edge of $Q$ and to the projection (6). **Re-derived**:
  $(1 - b)z = eHas'$, the identity $a(v - s)/c = uv - at$ that turns the bracket into
  $s'(R(v) - atH)$, the bound $c' - s' = a(1 - b - eH)/(1 - b - eHca) \ge 0$, and the
  three quarter turns, which exchange the roles of the axes and replace $D(v)$ by
  $-D(-v)$. In every case the bracket is at most $0.0108/(w\lambda) < \beta$, by one of
  two elementary inequalities.
- **The two guards** (page 10) were **verified exactly** with intervals of the
  reviewer’s own on $400 \times 400$ cells: the two expressions are at most 0.010498 and
  0.009265, against 0.0108 (`out/guards.json`). The source’s `projection.py` proves the
  same on $256 \times 256$ cells in integers; it was read and its arithmetic matches the
  two expressions.

### The Cost of the Turn

- **The formulas** $K_\gamma$ and $L_\gamma$ for the angle derivative of an area above a
  cut and of a chord (lines 240 to 258). **Verified by reading**, and against a finite
  difference of $A_\gamma(Y)$ at 4,000 poses, to $9.3 \times 10^{-11}$.
- **The table** (line 267): for $Y$ in the bin $[j/16, (j + 1)/16]$, $8 \le j \le 203$,
  $-sa\,A'_\gamma(Y) \le B_j$, with $B_j$ the 196 listed prices.
  **This is proved by program only**, `strip/turn.py`: boxes in $(Y, \tan(\gamma/2))$,
  integer arithmetic at scale $12 \cdot 2^{26}$ with outward rounding, every branch of
  the piecewise formulas kept, a box that fails must split.
  The program was read in full.
  Its bounds on $s$, $c$, $t$, $a$ and $c + s$ are monotone in the right directions, the
  quadratic in $r$ is bounded at the right ends, jumps enter with their signs, and
  nothing is discarded except angles beyond $\pi/4$ and heights at which the tile would
  cross the wall. It was run here: 58,260 boxes, 29,114 leaves, as the source’s log says.
  It was not re-implemented.
- **The reviewer’s sample** (`out/prices.json`): 992,947 poses, none above its price.
  The table is tight to $1.1 \times 10^{-5}$ at bin 188 and within $10^{-3}$ at 34 of
  the 194 bins with a positive price.
  With every price multiplied by 0.75, 77 bins are violated.
- **From the table to inequality (7)** (line 269),
  $A_\theta(Y) - A_\phi(Y) \le eHB_j/(\lambda - e)$. **Verified by reading**: it needs
  the prices nonnegative, which `check.py` asserts, and
  $\cos\gamma - \sin\gamma \ge (\cos\theta - \sin\theta)(1 - e/\lambda)$ along the turn.
  Sampled at 3,231 turning tiles: no violation, the direct loss reaching 0.957 of the
  bound.

### The Summation

**Verified by reading** (lines 274 to 326). The total loss in one direction is
$\sum_i eH_iB_{j(i)}/(\lambda - e)$, and the note bounds $\sum_i B_{j(i)}H_i$ by
$2I(W - e(W - w/3) + G\epsilon + q/4)$.

- $H_i$ is at most the mean of $f = h \circ F^{-1}$ on a short interval at the tile’s
  physical centre, plus $\epsilon$; the two terms of $\epsilon$ are the shift bound of
  (5) and the distortion of $F^{-1}$, each times the Lipschitz constant $1/w$.
- The mean of a convex function on the short interval is at most its mean on the tile,
  because the tile’s horizontal marginal is symmetric with density at most
  $1/\cos\phi \le 1/a$.
- $f$ is convex except for two downward slope jumps of size $q = 1/(w\lambda)$ at the
  ends of the plateau.
  Each costs at most $b_i(u)/8$ times $q$, by the slice bound (8), whose three sub-cases
  and the identity $\int_0^\infty z\,b_i(z)\,dz = (3c^2 + s^2)/(24c)$ were re-derived.
- Prices are replaced by $B_*(y)$, the envelope of the table widened by $3/4$ on each
  side, whose integral over one wall is $I$. **$I = 1867/4000$ was verified exactly**
  (`out/prices.json`). Disjointness of the tiles, and of their chords on the two lines
  where the slope jumps, bounds each sum by an integral.
- The conclusion (line 329) sums the three cases against the nonnegative measure
  $\mu - \mathcal{D}$ over the disjoint stretched tiles:
  $n \le k^2 - \sigma - 2eTS + e^2T^2 + 2eE$, which contradicts (2).

### Steps the Note Leaves Unstated

None changes a constant; each was supplied in a line or two (finding L4). The frozen
findings list nine; the reduction at line 121 was added when this section was written.

| Line | Step | What it needs |
| ---: | --- | --- |
| 84 | $\nu \le \mu$ | the symmetries of the table; computed here |
| 121 | reduction to an interior $x$ axis and $\phi \in [0, \pi/4]$ | the diagonal and mirror symmetry of $\mu$, computed here, and of $h$ |
| 137 | uniqueness of $Z$ | $w\lambda > e$, from (1) |
| 144 | existence of $\theta$ | any root serves |
| 176 to 182 | the three quarter turns | one sentence in the note; written out here |
| 198 | $\phi - \theta < 0.014$ | $e < 0.0532$, which $\lambda \ge 0.95$ gives |
| 215 | $T$ is the identity outside $C$ | $d < \rho$, so the stretched centre is below the ramp |
| 226 to 231 | $\nu(Q) = A_\theta(Y)$ | $Q$ lies over $C$ |
| 269 | from the derivative bound to (7) | prices nonnegative |
| 350 | hypotheses (1) for every $k \ge k_0$ | monotonicity in $k$ |

## The Sampling Test of the Wall Lemma

**Sampling: evidence, not proof** (`programs/r1421_tiles.py`, `out/tiles.json`). Frozen
before the source’s programs were opened.

For a tile $U$ on the contracted board the program computes $\mu(P)$ with the 1399
packet’s clean-room evaluator, $\mathcal{D}(P)$ by its own integration of the note’s
definition, $H$ by solving (3) and (4), and the loss twice: as the note’s bound
$eHB_j/(\lambda - e)$ and directly as $A_\theta(Y) - A_\phi(Y)$. The slack is
$\mu(P) - 1 - \mathcal{D}(P) + \text{loss}$. The ramps of $F$ are cut into 48 slabs on
which $F$ is replaced by its chord, so that $P$ is a union of convex polygons; the
tolerance is $2 \times 10^{-5}$. The table gives the slack with the direct loss, which
is never above the slack with the note’s bound.

| $n$ | Tiles | One axis interior, least slack | Neither, least slack | Both, least slack | Containment, least clearance |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 775 | 1,880 | $1.99 \times 10^{-4}$ | $4.11 \times 10^{-4}$ | $-9.3 \times 10^{-6}$ | $1.92 \times 10^{-5}$ |
| 832 | 1,886 | $1.72 \times 10^{-4}$ | $7.30 \times 10^{-4}$ | $-7.7 \times 10^{-6}$ | $6.8 \times 10^{-6}$ |
| 891 | 1,886 | $9.2 \times 10^{-5}$ | $7.14 \times 10^{-4}$ | $-6.2 \times 10^{-6}$ | $3.4 \times 10^{-6}$ |
| 951 | 1,886 | $1.14 \times 10^{-4}$ | $6.39 \times 10^{-4}$ | $-1.05 \times 10^{-5}$ | $4.8 \times 10^{-6}$ |
| 952 | 1,887 | $5.6 \times 10^{-5}$ | $7.38 \times 10^{-4}$ | $-6.5 \times 10^{-6}$ | $1.9 \times 10^{-6}$ |
| 1014 | 1,891 | $7.4 \times 10^{-5}$ | $5.92 \times 10^{-4}$ | $-9.3 \times 10^{-6}$ | $2.8 \times 10^{-6}$ |
| 1015 | 1,883 | $3.7 \times 10^{-5}$ | $5.65 \times 10^{-4}$ | $-4.6 \times 10^{-6}$ | $1.3 \times 10^{-6}$ |

- **No tile falls below the note’s claim.** The samples are random and adversarial:
  across the ramp and the plateau, against the wall at clearances from $10^{-7}$,
  upright at every phase of the period, near $\pi/4$, in the corner, in the three other
  strips. The least slacks are after a coordinate descent from the worst samples of each
  kind.
- **The negative figures with both axes interior are the test’s own approximation.**
  There the note’s inequality is an equality on $C_*^2$, so the true slack is 0. The
  figure shrinks fourfold with each doubling of the slabs, to at most
  $1.6 \times 10^{-7}$ at 384 (`out/slabs.json`).
- **Containment** was tested apart, with the exact $F$, at 1,500 poses with one axis
  interior and 500 with neither, per count.
  $\Phi(Q)$ lies inside $U$ at every pose.
  The least clearances are within 3 per cent of the “fit” figures of the source’s own
  second check, and the largest shifts equal its figures (0.0025 at 775, against the
  bound 0.0073). Keeping the turn and dropping the shift fails at 7,385 of 10,500 poses.
- **The test can fail** (control N5). With the line mass perpendicular to the walls
  removed from $\mu$, 741 of 946 tiles fall below the claim, the worst by 0.41.
- **Not sampled:** the parameters of the two general bounds, and the summation.

## The Source’s Programs

Read in full, then run from files written out of Git objects: one core, no network
(`unshare -n`), `env -i`, CPython 3.14 with `-I -B` through a wrapper that adds the
script’s own directory to the path.
`out/source-runs.txt` holds the output.

| Program | What it proves | What it samples | Here |
| --- | --- | --- | --- |
| `strip/check.py` with `turn.py`, `projection.py` | the two guards; $R_0$ and $I$ from the table; the cost table, by integer intervals; the affine inequality of both general bounds; hypotheses (1), the margin in (2) and “stated side below $k - eM$” at the seven rows | nothing | exit 0, 1.5 CPU-s; output as `evidence/strip.log` |
| `strip/tests.py` | nothing | 642 exact values of the turn derivative against the interval bound and the price; five wrong inputs refused | exit 0, 0.4 CPU-s; as `evidence/striptests.log` |
| `strip/example.py` | one exact pose at $n = 775$ where the unshifted square crosses the tile’s side and the shifted one fits | that pose | exit 0; as `evidence/stripexample.log` |
| `strip/leaf_audit.py` | nothing | 144,163 exact values at corners and midpoints of the 29,114 leaves | exit 0, 27 CPU-s; as `evidence/strip-leaves.log` |
| `second_check/run.py` with `turning.c`, `tiles.c` | board mass at $k = 28$ to $32$; $R_0$; $I$; criterion (2) at the seven rows and at 26,155 pairs with $k < 400$, in fractions | the cost table again, by intervals in doubles with a slack of $10^{-9}$; 20,000 random tiles per count through each inequality of pages 3 to 9 | exit 0, 25 CPU-s |

- **`check.py` states its own limits**: it prints that “the written geometry and the
  periodic covering theorem are external premises”.
  That is accurate. It checks the arithmetic of the criterion and the computed lemma, not
  the geometry.
- **`turning.c` is not a proof in the strict sense.** It rounds in doubles with a fixed
  slack. It is a second implementation that agrees.
- **The second check’s log is reproduced except in a few digits** (finding L6). With
  `--tiles 50000 --seed 1`, thirteen of twenty lines are identical; the seven per-count
  lines differ in some least-slack figures, for instance “saving 1.6e-07” here against
  “6.0e-07” in `second_check/log.txt`. Every verdict is the same.
  The programs are floating point and were built here with gcc 13.3 on x86-64.
- **Planted errors** (control N6), each one entry of `prices` in a copy of `turn.py`:
  - bin 21 lowered from 88 to 86, and bin 20 from 87 to 86: `check.py` stops at “strip
    constants”, because the envelope integral is no longer $1867/4000$; `run.py` stops
    at the same identity.
  - bin 10 lowered from 80 to 79, which leaves the envelope unchanged: `check.py`’s
    interval prover refuses the table (an unresolvable box in bin 10 near $Y = 0.6569$,
    with bound 0.07900000027 against 0.079), and `turning.c` reports “NOT PROVED: bin
    10”. The reviewer’s sample had 0.07982 as the largest value in that bin.
  - `tests.py` passes on that third table (finding L5).

## The Blind Stage

**Done before the source was cloned** (`programs/blind-derivation.md`,
`out/blind.json`). It fixes how much of each bound is the new step.

- **What `main`’s own contraction inequality reaches** (the inequality of `T-458` and
  `T-462`, on Vachharajani’s measure `T-443`, searched over its audited parameter
  domain): nothing above `T-462` at 832, 891 and 952; $s(1014) > 31.918123$ and
  $s(1015) > 31.945818$, as the review of issue 1402 found; and $s(951) > 30.913002$,
  which is new against `main` (finding L9). It does not apply at $k = 28$.
- **What the reviewer could prove from the 1399 measure alone**: nothing.
  A uniform stretch gains nothing because a tile on a wall has measure exactly 1. A
  stretch confined to the centre, where the measure is area, needs the argument of
  `T-458` to keep wall tiles whole, and with the centre of the 1399 measure beginning at
  distance 12 it has no admissible parameters at $k = 28$, 29 and 30 and proves nothing
  at 31 and 32.
- **So the whole of each bound is the wall step** in this sense: the 1399 measure with
  the tools `main` already holds gives no bound at these counts, and the note’s bounds
  exceed what `main`’s inequality reaches by 0.0054 to 0.0170 where it applies.
- **The obstacle the derivation named** was that a stretched wall tile is a
  parallelogram-like set whose inscribed unit square is turned, and that the rail mass
  perpendicular to the wall gives a single upright tile nothing.
  The note meets both: the comparison square is shifted and turned, and the rail mass is
  used only through $\mu(Q) \ge 1$.

## Relations to Other Results

Stated as facts; none is a decision.

- **Issue 1402** claims $s(1014) > 31.918333$ and $s(1015) > 31.945913$. Its review on
  `main` did not read its source and left the two bounds unchecked.
  The claims here are 0.007027 and 0.016937 above them, 0.007237 and 0.017032 above the
  by-products of that review, and 0.007343523 and 0.017160064 above `main`. The note
  credits issue 1402 for an idea, “the angle rule”, and uses no result of it: every step
  read here starts from the 1399 measure.
- **`T-462`** states $s(832) > 28.9340142$, $s(891) > 29.9385699$ and
  $s(952) > 30.9424512$. The claims are 0.0144958, 0.0164201 and 0.0169888 above.
- **The general bounds against `T-462`, `T-458` and `T-180`.** `T-462`’s row for
  $k \ge 32$ is $s(k^2 - d) > k - (d - \sigma_7)/(2(k - 13.92))$ with
  $\sigma_7 \approx 7.033$. With $d = 8 + j$, the second general bound is above it
  exactly when $k - 18.69 > 4.933j$, which $5j \le k - 19$ gives; the first when
  $k - 19.10 > 5.357j$, which $6j \le k - 20$ gives.
  Direct comparison to $k = 400$ agrees: 14,391 of 14,391 pairs and 11,901 of 11,901
  where both apply. The review of issue 1379 found that row strictly above `T-458` on
  their common range, so the general bounds are above `T-458` there too.
  `T-180` was compared at the seven counts only.
- **The note’s own comparison** (line 354) is with the criterion of issue 1379 at
  $13.864$: $(8 - \sigma_7)r > A - 13.864$ holds for both pairs, by 0.5659 and 0.0089,
  so each general bound exceeds anything that criterion gives at the same $k$ and $j$.
- **Where the general bounds say nothing**, `T-462`’s second row, `T-458` and `T-180`
  stand: for $j = 0$, for $k \le 29$, for $k = 30$ and $31$ beyond $j = 1$, and for
  $j > (k - 19)/5$.
- **The issue’s comparison column** is `main`’s at 832, 891 and 952. At 775 and 951 it
  is a row of issue 1290 that `main` has not replayed, 0.0359 and 0.0319 above what
  `main` holds. At 1014 and 1015 it is the unchecked claim of issue 1402.

## Findings

No finding is a defect of the proof.

**Medium**

- **M1. Everything rests on an unregistered input.** The 1399 inequality for $k \ge 26$,
  at one table blob. This review verified that the table is that blob and that the note
  reads it correctly, and nothing more about it.
- **M2. The cost table is proved by one program.** `turn.py` was read and run, a second
  implementation in doubles agrees, and 992,947 sampled poses agree.
  With margins of $2.4 \times 10^{-4}$ to $3.8 \times 10^{-4}$ and a turn term of 0.07
  to 0.16, an error of a few per cent in the table’s integral would undo every bound.
- **M3. One model family on both sides.** See [AI Statement](#ai-statement).

**Low**

- **L1. The “earlier lower bound” column is not `main`** at four of the seven counts.
  Gains over `main` are in the table above.
- **L2. The stated sides are rounded down with room**, $2.9 \times 10^{-5}$ to
  $4.5 \times 10^{-5}$ below what the criterion certifies.
- **L3. The first general bound is redundant** given the second and the table.
- **L4. Ten steps are left unstated**, all immediate; listed above with their lines.
- **L5. `tests.py` counts six negative controls; five are refused runs.** The first
  shows an exact value above an understated price without running the prover on the
  understated table, and `tests.py` passes on a table with one price lowered by 1.
  `check.py` and the second check refuse that table.
- **L6. The second check’s log is not reproduced digit for digit**, as described above.
- **L7. The issue rounds two gains half up**, 0.014496 and 0.016989 for 0.0144958 and
  0.0169888.
- **L8. The stated ranges of the general bounds are not the reach of the criterion.**
- **L9. A by-product:** `main`’s own inequality gives $s(951) > 30.913002$, above the
  30.886166994 that `main` states and below the claim.

## What Was Not Checked

- **The covering inequality of issue 1399.**
- **The cost table as a theorem.** The prover was read and run, not re-implemented with
  independent interval arithmetic.
- **A formal proof.** None exists.
  The geometric argument was verified by one reading and sampled.
- **The PDF against the TeX.** The TeX was read.
  The PDF’s extracted text agrees with it on the table, the constants, the uniform cases
  and the page order; the PDF was not rebuilt.
- **The general bounds’ parameters in the tile test**, and the summation by anything but
  reading.
- **Optimality.** The reach figures are a float search, then an exact certificate.
- **`certificates/verify_exact.c` and the logs under `evidence/covering_table/`**, which
  belong to issue 1399.

## AI Statement

- **The source’s producers, as its README names them:** GPT-6.3 Astra (OpenAI) “found
  the shifted unit square and the estimate along the wall, and wrote the note and the
  programs in `strip`”; Claude Opus 5.6 (Anthropic) “checked the proof and wrote the
  programs in `second_check`”; both “under the direction of Joost de Winter”.
  The note itself says the work was “developed with OpenAI ChatGPT”, and the PDF’s
  author field is “OpenAI ChatGPT, research note for review”.
  The commit carries the trailer `Co-Authored-By: Claude Opus 5.6`.
- **This reviewer:** Claude Fable 5.2 (Anthropic), the same family as Claude Opus 5.6.
  It shares no family with the author of the note.
- **Overlap through the input.** The source of issue 1399 says Claude Opus 5.6 found its
  measures and wrote its proofs, and its review on `main` was by Claude Fable 5.2.
- **What this means for the evidence.** The second check and this review are not
  independent of each other in family.
  The exact recomputations do not depend on a model’s judgement; the reading of the hand
  proof does.

## Questions for the Owner

Listed, not decided.

1. **The conditional status.** Every bound depends on issue 1399’s inequality for
   $k \ge 26$, which is reviewed and unregistered.
   Are these bounds held until that is registered, or recorded as conditional on it?
2. **The evidence class.** A hand proof of about ten pages, read once here, with one
   lemma proved by a program and no formalization.
   `T-458` is the nearest precedent: an audited prose contraction at `V3/C2`.
3. **Credit.** The source credits asa.jp for the table, after Poojan Vachharajani’s
   area-and-line measures; Joost de Winter (issue 1352) and cyanseek (issue 1379) for
   the contraction and summation; Tessera (issue 1402) for the angle rule; GPT-6.3 Astra
   and Claude Opus 5.6 by name; and Joost de Winter as director.
   How is that recorded, and does Tessera’s line stand while issue 1402’s source is
   unread?
4. **The order against issue 1402.** Issue 1402 was filed first, on 2026-12-23, with
   smaller bounds at 1014 and 1015 that are unchecked.
   If both are recorded, which stands at those counts, and is issue 1402 still reviewed
   with its source?
5. **A second review.** Is a review from another model family, or a human one, wanted
   before registration, given finding M3?
6. **What is recorded.** The seven bounds and the second general bound; the first
   general bound, which adds nothing (L3); the by-product at 951 (L9), which rests on
   `main` alone and was found by this review.

## Custody and Packet

The packet is
[`packing/resources/web/de-winter-1421-review-2026-12-24/`](../../../packing/resources/web/de-winter-1421-review-2026-12-24/README.md):
the issue as read, the frozen plan, derivation and controls, five programs, their
receipts and the digests of each freeze.
It keeps no file of the source.

- **The source:** cloned with `--no-checkout`; files were written out of Git objects
  into a directory of their own and read or run from there.
  `out/custody.txt` has the commit, the trees, thirteen file digests with their blob
  ids, the 36 lines of `SHA256SUMS`, and the four files that are asa.jp’s blobs.
- **The issue as read:** body SHA-256
  `bb8cd1e5bb8fa59608f02aa760f3874521adba85b904285ff338ae59a436e8ed`, last updated
  2026-12-24T11:01:05Z.
- **Reused from `main`, in place:** the 1399 packet’s `r1399_measure.py`, the 1402
  packet’s `r1402_check.py`, and the 1379 packet’s `out/board-aggregates.json`.
- **Read and not kept:** the assembler’s output for 325 to 1024 and the published
  witness manifest (SHA-256
  `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`).
- **Cost:** about 8 CPU-minutes for the review’s computations on one core, validation
  apart; the longest single run took 145 CPU-seconds.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
