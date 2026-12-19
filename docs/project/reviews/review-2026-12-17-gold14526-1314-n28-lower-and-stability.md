# Gold14526’s Lower Bound s(28) > 57467/10000, Centre-Only Stability and a Near-Axis Restriction (#1314): Stage 4 Mathematical Review, First Pass Without the Certificate

**Date:** 2026-12-17 UTC. **Subject:** issue
[#1314](https://github.com/jlevy/squares/issues/1314), titled “n = 28, strict lower
bound `s(28) > 5.74670` and centre-only isolation of radius 7/16”, filed
2026-12-17T01:54:34Z by `Gold14526`, with no comments when read.
It makes three claims for 28 unit squares, backed by one attached archive,
`squares28-574670.zip`, stated SHA-256
`02bf12510e78f57dc7f6cc74910b82fe274e68b2833615809c97be3d125986ad`.

**The archive was not in hand.** The triage lane’s one request for the link was refused
by the session’s egress proxy with HTTP 403 (bead `think-785i`), and this lane did not
try it. This review therefore read the issue text and what `main` already holds, and
gives no verdict on Claims A and B. Claim C is a self-contained statement, and this
review proves it by its own argument.

> [!NOTE]
> **2026-12-19 Local Unblock Update:** The owner supplied `squares28-574670.zip`
> locally, closing blocking finding **F1**. All three claims are now decided: Claim A
> ($s(28) > 57467/10000$) is **confirmed, reproduced with the producer’s code**
> (`V3/C3`, `same-implementation`); Claim B (centre-only stability and escape barrier)
> is **confirmed, reproduced with the producer’s code** (`V3/C3`,
> `same-implementation`); Claim C (near-axis restriction) is **confirmed, independently
> proved** (`V3/C3`). See [Local Unblock Addendum (2026-12-19)](#local-unblock-addendum-2026-12-19).

**Reviewed at:** `main` at `b723d2d193`.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1314` (bead `think-p926`). The issue says OpenAI
ChatGPT/Codex developed the refinements and the proofs, so the reviewer and the producer
are of different system families.
The lane froze its plan and controls (`b9cfd84883`), then its programs and their
receipts (`445bb75fb1`), then its findings (`4655f77d13`), before writing this document.
Programs, digests and receipts are in
[`packing/resources/web/gold14526-1314-review-2026-12-17/`](../../../packing/resources/web/gold14526-1314-review-2026-12-17/README.md).
This is not a human oversight record.

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.

## Summary for the Author

Thank you for a submission that states its scope, its lineage, what its two checkers
share, and its AI assistance.

- **We could not open your archive.** The review environment refused the attachment
  link, so nothing below judges your certificate.
  A copy at a public repository commit would let a second pass run.
- **Claim C holds.** We proved it without seeing `parallel.md`: 25 parallel tiles among
  28 force a side of at least $5 + 2/\sqrt5$. The proof is
  [below](#claim-c-the-near-axis-restriction).
- **Your constant 73/5000 is exact for the route we reconstructed.** Scaling centres
  about the board’s centre and turning the nearly parallel tiles parallel gives 73 as
  the largest numerator over 5000 at side 5.82445, and 74 fails.
- **The bound in C may not be the best one.** Our numerical search found nothing below
  $5 + 2\sqrt2/3 \approx 5.9428$ for 25 parallel and 3 free tiles.
  That is evidence, not a proof.
- **Claim A is consistent as stated, and its counting step is sound** on four conditions
  listed [below](#the-counting-argument).
  Whether every unit square captures one unit of mass is the whole of the claim, and it
  needs your table.
- **Claim B’s escape barrier follows from its stability statement.** The statement
  itself needs your proof.

## Claims by Status

*Proved here* means proved by hand in this document from the issue’s statement.
*Recomputed* means decided by this lane’s code in exact arithmetic.
*Numerical* means double-precision evidence from this lane’s code.
*Asserted* means stated in the issue and checked by nobody here.

| Claim of issue #1314 | Status | Result |
| --- | --- | --- |
| A: $s(28) > 57467/10000 = 5.74670$ | asserted | not assessed: the certificate was not in hand |
| A: the side is the board’s width; 0.00062 above `T-422` | recomputed | true; the increase is 31/50000 |
| A: 7,068 rectangles of total mass 27.9999756056808 | asserted | equal, to the places given, to the 1260 table’s exact total as `main` records it; the new table was not seen |
| A: every unit square in $[-0.00085, 5.74585]^2$ captures at least one unit | asserted | the author’s two checkers, by the issue; not read, not replayed |
| A: capture, zero mass on edges and mass below 28 exclude a packing; strictness | proved here | true on four [conditions](#the-counting-argument) |
| A: checker table (nodes, leaves, intervals) | recomputed | the primary is a full binary tree over its intervals; the secondary has 2,199 fewer mass leaves than that |
| B: centre errors at most $17h$, tangents at most $22h$, from centres within 7/16 | asserted | not assessed |
| B: the $h = 0$ case contains every neighbourhood of `T-423` | recomputed | true of the statement: 0.040 is below 7/16 and no angle is restricted |
| B: escape barrier strictly above $L_\star + 0.0002$ | proved here | follows from the stability statement, which is not assessed |
| C: at least 25 parallel tiles force side at least $5 + 2/\sqrt5$ | proved here | true; this lane’s own proof, not formalized |
| C: at side at most 5.82445, at least four tiles tilt more than $\arctan(73/5000)$ | proved here, recomputed | true given the theorem; 73 is the largest numerator this route allows |
| C against the record | recomputed | the standing packing has 16 parallel tiles and 12 at tilt 30.29 degrees |
| The archive’s digest and the digest of `lower/rectangles.txt` | asserted | not compared: nothing was downloaded |

## Scope and Order of Work

The lane followed the blind protocol of
[result-import.md, Stage 4](../../../packing/campaign/result-import.md#stage-4-validate),
as far as a pass without the certificate can.

1. **Plan and controls frozen** from the issue text:
   [`plan.md`](../../../packing/resources/web/gold14526-1314-review-2026-12-17/programs/plan.md)
   states nine hypotheses and the outline of the proof of Claim C, which this lane had
   worked out from the statement before the freeze.
2. **Programs frozen** with their receipts: exact arithmetic on the issue’s numbers, and
   two numerical probes beside the proof.
3. **Findings frozen**, then this document.

Hypotheses H1 (custody), H4 (capture) and H6 (the stability estimate), every replay and
controls K1 to K9 need the archive and did not run.

## What the Record Holds at 28

|  | On `main` |
| --- | --- |
| Verified upper bound | 5.82444461667406, David Ellsworth’s 2025 packing, exact side $L_\star$ a root of $s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615$ |
| Verified and reported lower bound | $35913/6250 = 5.74608$, `T-422` (V3/C3), Gold14526, issue 1260 |
| Rigidity | `T-423` (V3/C3): local isolation of Ellsworth’s packing at side $L_\star$ over five neighbourhoods, the widest in centres being 0.040 with tangents at most 0.005 |
| Claimed here | $57467/10000 = 5.74670$, which is 0.00062 above `T-422` and 0.07774 below the upper bound |

The [review of issue 1260](review-2026-12-15-gold14526-1260-n28-lower-and-isolation.md)
confirmed `T-422` with a clean-room cover written before that archive was read.
By its finding F3 no file of that archive is retained: `main` holds the member list with
digests, this project’s own checkers, and their receipts.
So the 1260 rectangle table, from which `lower/refine.py` is said to derive the new one,
is not on `main`, and neither is any program of the author.

## Claim A: The Lower Bound

### What the Text Supports

[`r1314_text.py`](../../../packing/resources/web/gold14526-1314-review-2026-12-17/programs/r1314_text.py)
decides these in `Fraction` arithmetic.

- **The side.** $5.74585 + 0.00085 = 57467/10000$, and $57467/10000 - 35913/6250 =
  31/50000$.
- **The pad.** Issue 1260 padded a base board of side 5.745 by 0.00054 a side; this
  issue pads the same base by 0.00085. The argument `850000` of the stated `cross.py`
  command is that pad in units of $10^{-9}$, as `540000` was in the 1260 replay.
- **The mass.** The stated total equals, to its 13 places, the exact total
  $34999969507101/1250000000000$ that the 1260 review’s premises checker computed for
  the 1260 table. The count of 7,068 is also the same.
  That fits “keeping all masses”.
- **A consequence worth checking.** The 3,074 input rows are not one row per symmetry
  class: the completion of the 1260 table merged 17,516 coinciding images.
  A refinement that moved two coinciding images differently would raise both the count
  and the total. Equal figures therefore require the refinement to commute with the eight
  symmetries on the completed table.
- **The checker table.** A binary subdivision over $k$ initial intervals with $N$ nodes
  has $(N + k)/2$ leaves.
  The primary’s mass leaves equal that exactly.
  The secondary’s fall 2,199 short, and the 1260 replay on `main` shows the same pattern
  (0 and 1,387). The secondary therefore closes some leaves without a mass test.

### The Counting Argument

Let $\mu$ be the sum over the completed table of uniform densities on its rectangles,
with total $M < 28$. Tiles are closed unit squares with pairwise disjoint interiors
inside the closed board $B$.

If every tile $T \subseteq B$ has $\mu(T) \ge 1$, then 28 tiles give
$28 \le \sum_i \mu(T_i) = \mu(\bigcup_i T_i) \le \mu(B) \le M < 28$, a contradiction.
The middle equality holds because two tiles meet only in boundary segments.
So no packing exists at side 5.7467. A packing at a smaller side sits inside a square of
side 5.7467, so none exists there either.
Since $s(28)$ is attained, $s(28) > 5.7467$.

**Status: proved here, on four conditions.**

1. **Every mass is non-negative.** With a negative mass $\mu(\bigcup T_i) \le \mu(B)$
   can fail.
2. **Every support has positive width and height.** Otherwise $\mu$ charges a segment,
   two tiles sharing an edge both count it, and “edges carry zero mass” fails.
   The refinement moves 2,938 supports, so this has to be checked on the new table and
   not inherited from the old.
3. **$M$ is the total of the completed set of 7,068 rectangles.** The 1260 checkers
   evaluated capture on the 3,074 listed rows, which is conservative, and reduced poses
   by symmetry, which is valid only for the completed measure.
4. **Capture is proved for every closed unit square in the closed board**, at every
   angle, including squares touching the board’s edge.

Supports need not lie inside the board, and nothing else about the measure matters.

### What Needs the Table

The capture property is the claim.
A second pass can decide it without any program of the author: the 1260 review’s
[`r1260_premises.py` and `r1260_cover.cpp`](../../../packing/resources/web/gold14526-1260-review-2026-12-15/README.md)
take a table and a board, and were frozen before the 1260 archive was read.
Run on `lower/rectangles.txt` with board $[-17/20000, 114917/20000]$, they check
conditions 1 to 3 and then condition 4. On the 1260 table that cover took 1,260
CPU-seconds and came within two levels of its depth limit, so a larger run and an
undecided outcome are both possible here.

The same pass should compare the digests of `cover.cpp` and `cross.cpp` with those the
1260 review recorded, since the issue says both kernels are retained.

## Claim B: Centre-Only Stability

### The Statement Against `T-423`

`T-423` is isolation at the fixed side $L_\star$ in five boxes that bound centres and
angles together, the widest in centres being 0.040. Claim B bounds centres only, by
7/16, lets the side grow by $2h$, and returns bounds linear in $h$. At $h = 0$ both
bounds are zero, so the reference is the only configuration in the centre box.
That contains all five boxes of `T-423`. If verified, B would say more than `T-423` in
three ways: a radius about eleven times wider, no angular hypothesis, and a quantitative
response to a larger board.

### The Barrier Follows From the Statement

Take a continuous motion of 28 labelled tiles from the reference to a configuration of
side at most $L_\star$, in centred boards of side at most $L_\star + 2 \cdot 10^{-4}$
throughout. A board smaller than $L_\star$ lies inside the centred board of side
$L_\star$, so every moment has some $h \in [0, 10^{-4}]$.

Let $G$ be the set of times at which every centre is within 7/16 of its reference in
each coordinate. $G$ is closed and contains the start.
On $G$ the statement gives errors of at most $17 \cdot 10^{-4}$, far below 7/16, so $G$
is open. Hence $G$ is the whole motion.
At the end $h = 0$, so the end is the reference with the same labels.

So a motion that reaches a different configuration, a relabelled copy of the reference
included, passes a side strictly above $L_\star + 0.0002$. Strictness comes from the
statement holding at $h = 10^{-4}$ itself.

**Status: proved here, given the stability statement.**

### What the Archive Must Show

The stability statement is asserted and not assessed.
A second pass has to find:

1. The exact conventions: what “centre the boards” fixes, how a relative angle modulo a
   quarter turn is measured, and that the matching used is the identity along a motion.
2. How angles are confined from centres alone.
   This is the new step: the 211 angular bins have to cover the whole quarter turn with
   their endpoints, and each bin has to end in a contradiction or inside a neighbourhood
   where the contact argument applies.
3. The case split, with every case listed and none left to symmetry of the perturbed
   configuration. The issue says the fourfold symmetry belongs to the reference only.
4. The moving-wall estimate: `T-423`’s contraction was proved with walls fixed, so the
   wall rows now carry a slack $h$, and the factors 17 and 22 should come out of the
   verifier and not be inputs it merely confirms.
5. Which contact certificate is used.
   If it is the 1260 `dual.json`, its digest should match the one the 1260 review
   recorded.
6. Exact arithmetic throughout the verifier, and controls that fail when the box is
   widened or a contact row is removed.

## Claim C: The Near-Axis Restriction

**Theorem.** If 28 unit squares with disjoint interiors lie in a square of side $L$ and
at least 25 of them are parallel to it, then $L \ge 5 + 2/\sqrt5 = 5.8944\ldots$

**Status: proved here.** The proof is this lane’s own, written from the statement.
It has not been formalized or read by a second reviewer.

Suppose $L < 5 + 2/\sqrt5$. Fewer than 25 parallel tiles fit if $L < 5$ (step 1 with a
$4 \times 4$ lattice), so write $L = 5 + \delta$ with $0 \le \delta < 2/\sqrt5 < 9/10$,
and put the board at $[0, L]^2$.

### Step 1: The Parallel Tiles Form a Loose Grid

Take $a, b \in (\delta, 1)$ and the lattice $\Lambda = \{(a + i, b + j)\}$. A parallel
tile $[x, x+1] \times [y, y+1]$ has a half-open version $[x, x+1) \times [y, y+1)$,
which contains exactly one point of $\Lambda$, and that point has $0 \le i, j \le 4$
because it lies in $[0, 5 + \delta)^2$. Half-open versions of two parallel tiles are
disjoint. So there are at most 25 parallel tiles, hence exactly 25, and for every such
$(a, b)$ the 25 lattice points in the board lie one in each.

*Each parallel tile has $x = m + u$ with $m \in \{0, \ldots, 4\}$ and
$0 \le u \le \delta$.* Write $x = m + f$ with $0 \le f < 1$ and suppose $f > \delta$.
Fix $b$, and let $j$ be the index with $b + j \in [y, y+1)$. For $a \in (\delta, f)$ the
tile holds the lattice point $(a + m + 1, b + j)$, so the point $(a + m, b + j)$ lies in
another parallel tile.
One tile $T'$ serves a sequence $a \uparrow f$. Its $y$-range overlaps the first tile’s,
so its $x$-range does not, and the limit forces $x' = x - 1 = (m - 1) + f$. Then
$m \ge 1$, and $T'$ has the same excess $f$ with $m - 1$. Descending, a tile would have
$x = f - 1 < 0$.

The same holds for $y$. So the parallel tiles can be indexed

$$T_{ij} = [i + u_{ij},\, i + 1 + u_{ij}] \times [j + v_{ij},\, j + 1 + v_{ij}],
\qquad u_{ij}, v_{ij} \in [0, \delta],$$

one for each $(i, j) \in \{0, \ldots, 4\}^2$, and $T_{ij}$ contains the open **block**
$(i + \delta, i + 1) \times (j + \delta, j + 1)$. Tiles $T_{ij}$ and $T_{i+1,j}$ overlap
in $y$, so $u_{ij} \le u_{i+1,j}$; likewise $v_{ij} \le v_{i,j+1}$. The other three
tiles are not parallel.

### Step 2: Where a Tilted Tile Sits

Let $Q$ be a tilted tile with centre $(x_0, y_0)$ and edge normals $\pm(c, s)$ and
$\pm(-s, c)$, where $c = \cos\theta$, $s = \sin\theta$ and $0 < \theta < \pi/2$. Put
$\rho = (c + s)/2$, the half-width of $Q$ along either axis.

The horizontal and vertical chords of $Q$ through its centre have length
$1/\max(c, s) \ge 1$. An open horizontal segment of length at least 1 inside
$[0, 5 + \delta]$ meets some interval $(m + \delta, m + 1)$, because the gaps between
those intervals have length $\delta < 1$. If $y_0$ lay in some $(n + \delta, n + 1)$ the
chord would enter a block.
So $y_0 \in [J, J + \delta]$ for one $J \in \{0, \ldots, 5\}$, and
$x_0 \in [I, I + \delta]$ for one $I$. Call $[I, I+\delta] \times [J, J+\delta]$ the
**box** of $Q$.

### Step 3: The Strip Lemma

On a vertical line $x = \xi$ with $\xi \in (I + \delta, I + 1)$ and $I \le 4$, the five
tiles $T_{I0}, \ldots, T_{I4}$ cover length 5 of the board’s $5 + \delta$, so the chord
of $Q$ on that line has length at most $\delta$. The chord of $Q$ at horizontal offset
$t$ from its centre has length
$\min\bigl(1/c,\; 1/s,\; (\rho - \lvert t \rvert)/(cs)\bigr)$, and the first two are at
least 1. So $\lvert \xi - x_0 \rvert \ge \omega$ for all such $\xi$, where

$$\omega = \rho - \delta c s > 0,$$

positive because $\rho > 1/2 \ge cs > \delta c s$.

Letting $\xi \downarrow I + \delta$ gives $x_0 - I \le \delta - \omega$. The column on
the other side gives $x_0 - I \ge \omega$ when $I \ge 1$. The same holds in $y$. So at
an interior box

$$\omega \le x_0 - I \le \delta - \omega, \qquad \omega \le y_0 - J \le \delta - \omega.$$

**No box at a wall.** If $I = 0$, containment gives $x_0 \ge \rho$, so
$\rho + \omega \le \delta$, that is $\delta \ge (c + s)/(1 + cs)$. With $t = c + s \in
(1, \sqrt2]$ this is $2t/(1 + t^2) \ge 2\sqrt2/3 > 9/10$. The cases $I = 5$, $J = 0$ and
$J = 5$ are the same.
So $1 \le I, J \le 4$.

**Two tilted tiles do not share a box.** For $\delta < 2\sqrt2/3$ one checks
$\omega > \delta/4$, so both centres would lie in an open square of side $\delta/2$,
less than 1 apart, while disjoint unit squares have centres at least 1 apart.

### Step 4: The Corner Inequalities

Round the box stand four parallel tiles, each with one corner in the box:

| Tile | Corner in the box | Facing normal of $Q$ |
| --- | --- | --- |
| $a = T_{I-1,J-1}$ | $A = (X_a, Y_a)$, its top right | $-(c, s)$ |
| $b = T_{I,J-1}$ | $(X_b, Y_b)$, its top left | $(s, -c)$ |
| $d = T_{I-1,J}$ | $(X_d, Y_d)$, its bottom right | $(-s, c)$ |
| $e = T_{I,J}$ | $E = (X_e, Y_e)$, its bottom left | $(c, s)$ |

*Each of the four is separated from $Q$ by the edge of $Q$ that faces it.* Take $a$,
with $p = x_0 - X_a$ and $q = y_0 - Y_a$. By step 3, $\lvert p \rvert, \lvert q \rvert
\le \delta - \omega < 1$. Two convex polygons with disjoint interiors are separated by a
line along an edge of one of them.
The eight candidates:

- $Q$ to the right of $a$, or above it: $x_0 - \rho \ge X_a \ge I$ contradicts
  $x_0 - I \le \delta - \omega$, as at a wall.
  $Q$ to the left of $a$ or below it is impossible because $a$ has side 1.
- $a$ beyond the edge with normal $(c, s)$: at $a$'s far corner this needs
  $-cp - sq \ge 1/2 + c + s$, but the left side is below $c + s$.
- $a$ beyond the edge with normal $(-s, c)$ or $(s, -c)$: these need
  $sp - cq \ge 1/2 + c$ or $cq - sp \ge 1/2 + s$. Both left sides are at most
  $(c + s)(\delta - \omega)$, and the lemma below excludes them.
- $a$ beyond the facing edge: $cp + sq \ge 1/2$.

The other three tiles are the same up to a quarter turn.
So

$$c\,(x_0 - X_a) + s\,(y_0 - Y_a) \ge \tfrac12, \qquad
  c\,(X_e - x_0) + s\,(Y_e - y_0) \ge \tfrac12,$$
$$s\,(x_0 - X_d) + c\,(Y_d - y_0) \ge \tfrac12, \qquad
  s\,(X_b - x_0) + c\,(y_0 - Y_b) \ge \tfrac12.$$

**Lemma.** For $\delta \le 9/10$, $(c + s)(\delta - \omega) < 1/2 + \min(c, s)$.

*Proof.* With $t = c + s$ and $cs = (t^2 - 1)/2$, the left side is
$\delta t (t^2 + 1)/2 - t^2/2$. Also $\min(c, s) = (t - \sqrt{2 - t^2})/2 \ge t - 1$,
because $(2 - t)^2 - (2 - t^2) = 2(t - 1)^2 \ge 0$. So it suffices that
$g(t) = t^2 + 2t - 1 - \tfrac{9}{10}(t^3 + t) > 0$ on $[1, \sqrt2]$. There $g$ is
concave, $g(1) = 1/5$ and $g(\sqrt2) = 1 - \tfrac{7}{10}\sqrt2 > 0$. ∎

**The jumps.** Adding the two inequalities for $a$ and $e$ gives
$c\,(X_e - X_a) + s\,(Y_e - Y_a) \ge 1$. Both corners lie in the box, so both
differences are at most $\delta$, and

$$X_e - X_a \ge \frac{1 - s\delta}{c} > \frac{\delta}{2}, \qquad
  Y_e - Y_a \ge \frac{1 - c\delta}{s} > \frac{\delta}{2}.$$

The strict inequalities are $\delta\,(c + 2s) < 2$ and $\delta\,(2c + s) < 2$, which
hold because $c + 2s \le \sqrt5$ and $\delta < 2/\sqrt5$. This is where the constant
enters. The pair $d$, $b$ gives $X_b - X_d > \delta/2$ and $Y_d - Y_b > \delta/2$ the
same way.

Since every $u$ and $v$ lies in $[0, \delta]$, a tilted tile with box $(I, J)$ forces

$$u_{I-1,j} < \tfrac{\delta}{2} < u_{I,j} \ \text{ for } j \in \{J-1, J\}, \qquad
  v_{i,J-1} < \tfrac{\delta}{2} < v_{i,J} \ \text{ for } i \in \{I-1, I\}.$$

### Step 5: Three Tilted Tiles Do Not Fit

Take two tilted tiles with boxes $(I, J)$ and $(I', J')$.

- **$J' = J$, $I < I'$.** Row $J$ has $u_{I,J} > \delta/2 > u_{I'-1,J}$ with
  $I \le I' - 1$, against monotonicity.
- **$J' = J + 1$, $I \ne I'$.** Both tiles constrain row $J$, and the same contradiction
  arises.
- **$J' = J + 1$, $I = I'$.** The first gives $v_{I,J} > \delta/2$, the second
  $v_{I,J} < \delta/2$.
- **Same box.** Excluded in step 3.

So the three indices $J$ lie in $\{1, 2, 3, 4\}$ and differ pairwise by at least 2,
which is impossible.
∎

### The Consequence for Tilts

**Statement.** In a packing of side $L \le 5.82445$, at least four tiles have unsigned
tilt above $\varepsilon = \arctan(73/5000)$.

**Status: proved here given the theorem; the numbers recomputed exactly.**

Suppose at least 25 tiles have tilt at most $\varepsilon$, and put
$\kappa = \cos\varepsilon + \sin\varepsilon$. Scale every centre about the board’s
centre by $\kappa$ and keep the tiles unit.
Each new tile lies in the scaled copy of the old one, so interiors stay disjoint.
A tile of tilt at most $\varepsilon$ contains a concentric parallel square of side at
least $1/\kappa$, so after scaling it may be turned parallel.
A tile of half-width $h \ge 1/2$ had its centre within $L/2 - h$ of the board’s centre
in each coordinate, its new half-width is at most $h$, and
$\kappa(L/2 - h) + h \le \kappa(L - 1)/2 + 1/2$. So the new packing lies in a square of
side $\kappa(L - 1) + 1$ and has at least 25 parallel tiles, and the theorem gives

$$\kappa\,(L - 1) + 1 \ge 5 + \frac{2}{\sqrt5}.$$

At $L = 5.82445$ and $\tan\varepsilon = 73/5000$ this fails, exactly.
At 74/5000 it holds, so 73 is the largest numerator over 5000 that this route gives, and
we take the route to be the author’s. Scaling the whole configuration instead, tiles
included, would give only 60/5000.

Ellsworth’s packing has side below 5.82445, so the statement applies to it.

### Numerical Evidence Beside the Proof

[`r1314_parallel_probe.py`](../../../packing/resources/web/gold14526-1314-review-2026-12-17/programs/r1314_parallel_probe.py)
runs in double precision and proves nothing.

| Probe | Result |
| --- | --- |
| Step 4 sampled: 8,000,000 poses at each of $\delta$ = 0.75, 0.80, 0.85, 0.88, 0.894, centre in the window of step 3 | 5,026 to 145,017 disjoint poses per tile; none separated only by a non-facing edge |
| Control: the same at $\delta = 0.894$ with the window dropped | 152,733 or more per tile separated only by another edge, so the sampler can see them |
| Search, 25 parallel and 1 free square, 30 starts | best side 5.707107, which is $5 + 1/\sqrt2$ |
| Search, 25 parallel and 2 free squares, 150 starts | best side 5.707107; the third to fifth best ends are 5.894427190999917, which is $5 + 2/\sqrt5$ |
| Search, 25 parallel and 3 free squares, 3 seeds of 400 starts | best side 5.942809041582 in each, which is $5 + 2\sqrt2/3$ to $10^{-13}$; 1,147 feasible ends, none below $5 + 2/\sqrt5$ |

The two-square ends at $5 + 2/\sqrt5$ fit the proof: the inequalities of step 4 are
tight there for a tile of slope 2 or 1/2, which is where two tilted tiles could first
share a row. The tilts of those ends were not saved.
The three-square runs suggest a third tile cannot be added there, and that the least
side of the family is $5 + 2\sqrt2/3$, 0.0484 above the claimed bound.
If that were proved, the tilt threshold of the consequence would rise with it.

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| K0a: local model either side of $\delta = 1/\sqrt2$ | feasible above, empty below | as expected |
| K0b: search with 1 and with 2 free squares | near 5.7071 | 5.707107 in both, after the seeding was changed (see below) |
| K0c: overlap measure on three hand cases | 0, negative, 0 | $0$, $-10^{-9}$, $0$ |
| K0d: the consequence at 74/5000 | fails | fails |
| K0e: the standing packing against Claim C | at most 24 parallel, at least 4 tilted | 16 parallel, 12 tilted at 30.29 degrees |
| K1 to K9: mutations of the table, the board, the kernels and the stability verifier | — | not run: they need the archive |

## Things That Did Not Go to Plan

- **The first seeding of the search was too weak.** It ended at 6.0 with one free square
  and 5.98995 with two, where 5.7071 is reachable.
  It was replaced before any three-square run was kept, and every retained run uses the
  second seeding.
- **K0b was written before this lane knew its answer at two free squares.** Whether 25
  parallel and 2 free squares reach $5 + 1/\sqrt2$ was a guess when the control was
  frozen. They do.

## Stated Provenance

All as the issue states it, and decided by nobody in this lane.

- **Credit name:** Gold14526.
- **Lineage:** the measure builds on Hiroaki Hosono’s rectangle data, Joost de Winter’s
  work and issue 1260; the stability proof on Ellsworth’s packing, the contact
  calculation of issue 1260 and the angular propagation method of issue 1287; Evan
  Daniel’s local result in issue 420 is named.
- **AI assistance:** at the author’s request, OpenAI ChatGPT/Codex developed the
  refinements and proof arguments, ran the computations, checked the results and
  prepared the submission.
- **Limits stated:** no improvement to the upper bound; global optimality open; nothing
  formalized; nothing independently confirmed.
- **Licence:** the issue names none, and the archive was not seen.

## Trust Boundaries

By the issue’s account, Claim A rests on one table, one exact transformation
(`lower/refine.py`) and two integer C++ checkers that share the input, the symmetry
reduction, the common-region argument and the cut-loss formula, and differ in rounding,
partitions and subdivision.
Claim B rests on one verifier.
Claim C rests on a written proof.

This review’s proof of Claim C shares nothing with the archive.
Its probes are this lane’s code on numpy and scipy, and are evidence only.

## Findings

Severity is blocking, major, minor or note.

- **F1, blocking for any verdict on A and B: the certificate was not in hand.** A limit
  of the review environment and no defect of the submission.
- **F2, note: Claim C is proved here**, theorem and consequence, by an argument written
  from the statement ([Claim C](#claim-c-the-near-axis-restriction)).
- **F3, note: Claim C is not shown sharp.** The search suggests $5 + 2\sqrt2/3$.
- **F4, note: the constant 73/5000 is exact for the reconstructed route**, and plain
  homothety would give 60/5000.
- **F5, note: Claim A’s figures are consistent with each other and with `T-422`’s
  table**, and equal totals require a refinement that commutes with the symmetries.
- **F6, note: the counting step needs four conditions**, of which positive-area supports
  must be rechecked on the new table.
- **F7, note: the secondary checker closes 2,199 leaves without a mass test**, by the
  issue’s own table. The 1260 replay shows the same pattern.
- **F8, note: `main` already holds a checker that can decide the new table** without the
  author’s programs.
- **F9, note: Claim B’s barrier follows from its statement**, and covers relabelled
  copies of the reference.
- **F10, note: the two lower-bound checkers share one theorem**, as the issue says.
- **F11, note: authorship.** The issue attributes the mathematics, the runs and the
  submission text to ChatGPT/Codex at the author’s request.

## Questions for the Author

1. Can you publish the archive at a public repository commit, and under which licence
   for your own files?
2. Does `lower/refine.py` move coinciding symmetric images identically, and what are the
   least width and height among the refined supports?
3. Which leaves does the secondary checker close without a mass test?
4. Is your proof of Claim C the lattice-and-corner argument above, or a different one?
   If you have a packing with 25 parallel tiles below $5 + 2\sqrt2/3$, we would like to
   see it.
5. In Claim B, are 17 and 22 outputs of the verifier or inputs it confirms, and what is
   the least factor it accepts?
6. Is the contact certificate of Claim B the `dual.json` of issue 1260, byte for byte?

## Open Questions for the Owner

None is decided here.

1. **How the archive reaches review.** The owner supplies it, the author publishes it at
   a repository, or the session’s network policy admits the attachment link.
2. **Credit and the AI statement.** The credit name is the account; the issue names
   Hosono, de Winter, Ellsworth and Daniel as predecessors and ChatGPT/Codex as having
   done the mathematics and the runs.
3. **The evidence class of A.** Two checkers that share input, reduction and theorem; a
   clean-room cover exists on `main` and has not been run on this table.
4. **Whether B is recorded, and as what.** A new entry, a strengthening of `T-423`, or
   evidence on it. Its barrier is a statement about motions, which the register has no
   kind for.
5. **Whether C is recorded, and as what.** It bounds no $s(n)$. It is a theorem about a
   restricted family, now with two independent proofs if the author’s stands, and a
   consequence for every packing at side at most 5.82445.
6. **Whether a second pass runs** once the archive is in hand, and how far: the
   clean-room cover on the new table, then the stability proof.

## What Was Not Checked

- The archive’s digest, size and manifest.
- The new table, `lower/refine.py`, `lower/rebuild.py` and `lower/controls.py`.
- Either lower-bound checker, its logs, and `lower/PROOF-EN.md`.
- The stability proof, its 211 bins, its case split and `stability/verify.py`.
- `parallel.md`.
- Any replay, and controls K1 to K9.
- The separate numerical search of 135,000 starts, on which the issue rests no claim.

## What I Ran

Python 3.14.7 from the project environment, on four cores.

| Command, from the packet’s `programs/` | Result | CPU |
| --- | --- | ---: |
| `r1314_text.py WITNESS out/text.json` | every stated figure consistent; 73 and 60 | under 1 s |
| `r1314_parallel_probe.py selftest` | K0a and K0c pass | 2 s |
| `r1314_parallel_probe.py local --d 0.75 0.80 0.85 0.88 0.894 --samples 8000000` | no violation | 16 s |
| `r1314_parallel_probe.py local --d 0.894 0.99 --samples 4000000 --no-window` | violations found, as a control should | 5 s |
| `r1314_parallel_probe.py search --free 1 --starts 30` | 5.707107 | 3 s |
| `r1314_parallel_probe.py search --free 2 --starts 150` | 5.707107 | 76 s |
| `r1314_parallel_probe.py search --free 3 --starts 400`, seeds 1314, 2628, 3942 | 5.942809 in each | 967 s |

The whole lane used about 25 CPU-minutes, exploratory runs of the first seeding
included.

## Relation to the Import

Nothing is registered and no record is edited.
The import bead is `think-785i`. The packet keeps this lane’s programs and receipts and
no file of the source.
A second pass can start from section 8 of
[`plan.md`](../../../packing/resources/web/gold14526-1314-review-2026-12-17/programs/plan.md).

## Local Unblock Addendum (2026-12-19)

**Host:** Apple Silicon (`arm64-apple-darwin`), 10 physical cores, CPython 3.14.7
(`packing/.venv/bin/python3`), Apple Clang (`g++ -std=c++17`). **Licence boundary:**
`squares28-574670.zip` carries no open-source licence beyond Hosono’s retained notice
(`lower/LICENSE-Hosono.txt`); zero bytes of third-party source or certificate data are
copied into Git, and all pre-existing `frozen/` digest files remain untouched.

### Custody and Digest Audit (F1 Closed)

- **`squares28-574670.zip`:** 251,195 bytes; measured SHA-256
  `02bf12510e78f57dc7f6cc74910b82fe274e68b2833615809c97be3d125986ad` — exact match to
  the digest stated in issue #1314.
- **Archive manifest (`SHA256SUMS`):** `shasum -a 256 -c SHA256SUMS` passed **39/39**
  members.
- **`lower/rectangles.txt`:** measured SHA-256
  `8ea26dbc5911348e3f59a800dc718eb7fb7c1d56ff4c7f7e9c5c4f707482ba8c` — exact match to
  the digest stated in issue #1314.
- **Byte-for-byte identity with the #1260 archive (`source-files.json`):** six retained
  files match the #1260 review’s recorded SHA-256 digests identically:
  - `lower/cover.cpp`:
    `ae1f3834b4f6c8d7427a9a349f89360311e315e41987f719f285ba6ed7fb2b7a`
  - `lower/cross.cpp`:
    `acee7856c5578cb1af6164608c20de9a48cfdac714f0c31f86bfb03ecfd882cd`
  - `stability/dual.json`:
    `1e1bb0ff488d55ae617138ebc00908b07ba7a316fbe5bca585c7e878d95914ec`
  - `stability/exact28.py`:
    `a8f5796d465697b91cb60363c9c53ed4795f6d1b922f6469fae67461f2fadf20`
  - `stability/local.py`:
    `d27d07504f12135302531c47da25d90a2f536d3257078d5de25d78bb8dbcf4b8`
  - `stability/local-proof.md`:
    `26d3253a63c54a11b2b0017c7f81a380287c9e5a66c15172a566d9fb13097e3b`

### Claim A: Lower Bound $s(28) > 57467/10000 = 5.74670$

1. **Clean-room exact premises and probes (`r1260_premises.py`):** run on the
   header-stripped `lower/rectangles.txt` with
   `--board-lo -17/20000 --board-hi 114917/20000 --n-squares 28 --coord-scale 1/1000000000 --mass-scale 1/100000000000000 --probe --n-random 200`
   (14 s wall). Result: `ok = true`, `errors = []`, 3,074 input rows completing under
   $D_4$ to **7,068** distinct rectangles (`collision_same_mass = 17516`,
   `collision_diff_mass = 0`, `d4_invariant = true`), exact total mass
   $34999969507101/1250000000000 = 27.9999756056808$ (margin $30492899/1250000000000$
   below 28), least support width = least support height =
   $398689/500000000 = 0.000797378 > 0$, least support area
   $1.0056618528 \times 10^{-6}$, all coordinates inside
   $[24649573/50000000,\, 262600427/50000000]^2$. All 238 exact rotated probe squares
   captured at least 1 (0 below 1; minimum exact capture
   $50050444385851/50000000000000 = 1.00100888771702$ at `t0_corner`). This verifies
   conditions 1–3 of [The Counting Argument](#the-counting-argument) and answers
   Question 2.
2. **Table lineage and author controls:**
   - `python3 -B lower/rebuild.py` (0.29 s wall, 0.24 s user CPU): `PASS recovered the
     symmetric T-422 measure from Hosono data`; `PASS refined input reproduced byte for
     byte, changed rows 2938`. Reading `lower/refine.py` confirms that the piecewise
     shift is symmetric about $L/2 = 5.745/2$ and moves coinciding symmetric images
     identically.
   - `python3 -B lower/controls.py` (1.86 s wall, 0.63 s user CPU): all 3 negative
     controls pass (`rejected duplicated rectangle`, `rejected excessive total mass`,
     `unresolved after reducing the masses by 1 percent`).
3. **Full replay of both audited integer checkers (0-byte diff against archive logs):**
   - Primary (`lower/verify.py --sanitize`, `cover.cpp` byte-identical to #1260):
     `PASS 101 slabs, 381773435 nodes, 190886768 mass leaves, 0 empty leaves, max depth 50`,
     `s(28) > 57467/10000`, zero UBSan findings;
     `diff -u lower/replay.txt verify_ubsan.out` produced **0 bytes**.
   - Secondary (`lower/cross.py lower/rectangles.txt 850000`, `cross.cpp` byte-identical
     to #1260): `PASS nodes=399258324 leaves=199627002`,
     `Proved lower bound 57467/10000`; `diff -u lower/crosscheck.log cross.out` produced
     **0 bytes**. Reading `cross.cpp:83` answers Question 3 / F7: after an angle split
     raises `f.t0`, the wall rim `SIDE + PAD - rho(t0)` can drop below `f.x0` or `f.y0`,
     making the centre box empty and returning `true` without incrementing `leaves` (the
     2,199 non-mass leaves are geometrically infeasible wall-pruned boxes).
4. **Clean-room `r1260_cover.cpp` controls and budget note:**
   - Negative controls on the 1314 table at 96 intervals (`--threads 4`): `K1`
     (`--mass-factor 99/100`) returned `FAIL` in 0.012 s wall / 0.011 s CPU
     (`lb = 999999085597685 < 10^{15}`); `K2` (`--side-delta 1/100`, side 5.7567)
     returned `FAIL` in 0.379 s wall / 1.359 s CPU (`lb = 999999506834206 < 10^{15}`).
   - Whole-board clean-room `r1260_cover.py` (`--intervals 4096 --threads 5`) reached
     the 30 CPU-minute per-issue local compute cap (30.7 CPU-min, 9.6 min wall) without
     finishing and was cancelled to obey the cap (expected from #1260’s 21.0 CPU-min run
     scaled by the $1.58\times$ larger node count at side 5.74670). Accordingly, Claim
     A’s whole-board capture rests on the audited `cover.cpp` and `cross.cpp` kernels
     (`same-implementation`), not yet on a completed clean-room whole-board cover.

### Claim B: Centre-Only Stability and Escape Barrier

1. **UBSan replay (`python3 -B stability/verify.py --sanitize`):** completed in **14.83
   s wall** (`13.81 s` user CPU, `0.26 s` sys CPU) with zero sanitizer findings and
   line-for-line match to `stability/run.log`:
   - `PASS: 28 unit squares, 112 walls, 378 pairs, 52 pair contacts`
   - `PASS scaled radius 875000000 wall allowance 200000 grid bins 211, tile 3 positive x displacement >= 0.05 impossible`
   - `largest coordinate enclosure 19002530 / 2000000000` ($0.009501265 \le 0.02$)
   - `PASS all 28 tiles within 0.02 and |tan| <= 0.02`
   - `PASS: Y >= 0, all 168 signed unit rows, residual L1 <= 10^-6`
   - `PASS contraction in 21 rounds, g = 200000000 / 1000000000000`
   - At $h \le 10^{-4}$: exact output coefficients `1648960737 / 100000000`
     ($16.48960737 \le 17$) for centres and `2140859141 / 100000000`
     ($21.40859141 \le 22$) for tangents.
   - At $h \le 5 \times 10^{-5}$: exact output coefficients `790887010 / 50000000`
     ($15.8177402 \le 16$) for centres and `1030859698 / 50000000`
     ($20.61719396 \le 21$) for tangents.
     This answers Question 5: 17 and 22 (and 16 and 21) are verified upper bounds on
     coefficients computed directly by the 100-round exact contraction loop, not merely
     confirmed inputs.
2. **Line-by-line source audit (`rigid.cpp`, `stability/verify.py`, `exact28.py`,
   `local.py`):**
   - `exact28.py:74-76` builds the 28 tiles by fourfold $+90^\circ$ CCW rotation
     $(X, Y) \mapsto (L - Y, X)$, so tile $3 \mapsto 10 \mapsto 17 \mapsto 24$ matches
     `n.rot()` in `rigid.cpp:246-251`. Because the hypotheses (board
     $[-h, L_\star + h]^2$ and centre boxes of radius $7/16$ around the
     fourfold-symmetric reference) are strictly invariant under $90^\circ$ rotation,
     refuting $v_{3x} \ge 0.05$ transfers rigorously to all four sectors without
     assuming symmetry of a competing packing.
   - `rigid.cpp:107-145` verifies exact unit lengths ($p \cdot p = \mathrm{den}^2$) and
     strict CCW ordering across all 211 closed bins covering $[0, \pi/2]$; `half` and
     `own` round down; `mark` lower enclosures (`verify.py:21`) are expanded outward by
     $+1$ in `init`, `high = L + 1 - low`, and `n*mark[k] - dist - 1`; `keep` retains
     the exact integer convex hull enclosing the union of half-plane intersections, and
     all coordinates stay strictly positive ($> 9.99 \times 10^8$), so integer division
     in `cross_box` is always exact `floor`.
   - `stability/verify.py:43-68` extends #1260’s audited `local.py` and byte-identical
     `dual.json` by adding $g$ to wall rows (`m[1] is None`), matching the moving-wall
     estimate in `stability/README.md` §2.
3. **Negative and mutant controls (`S1`–`S3b`, 4/4 refused):**
   - `S1` (zero column 0 of `dual.json`): `check_dual` raises `ArithmeticError`.
   - `S2` (widen wall allowance $g$ from $2 \times 10^{-4}$ to $10^{-2}$): contraction
     fails (`contracted = False` across 100 rounds).
   - `S3` (widen centre radius in `rigid.cpp` from $7/16 = 0.4375$ to $0.55$):
     `rigid.cpp` exits with code 2 (branch $v_{3x} \ge 0.05$ fails to close).
   - `S3b` (widen centre radius from $0.4375$ to $0.45$): `rigid.cpp` exits with code 2
     (branch fails to close).
4. **Auxiliary search check
   (`python3 -B search/check.py search/a.rational search/b.rational`):** both rational
   witnesses verified (informational only; no claim rests on them).

### Claim C: Comparison With `parallel.md`

Reading `parallel.md` confirms the author’s proof uses the same 25-tile loose-grid,
strip-lemma, and corner-jump structure that this review proved independently before
seeing the archive, and the same centre-scaling route for the near-axis corollary (using
$r = 2000/2029$). This answers Question 4.

### Updated Verdicts (#1314)

| Claim of issue #1314 | Previous status (2026-12-17) | Updated verdict (2026-12-19) |
| --- | --- | --- |
| A: $s(28) > 57467/10000 = 5.74670$ | asserted (F1 blocked) | **Confirmed, reproduced with the producer’s code (`V3/C3`, `same-implementation`)** — both audited kernels (`cover.cpp` UBSan, `cross.cpp`, byte-identical to #1260) match logs 0-byte diff; clean-room premises/probes/controls pass; clean-room whole-board cover hit 30 CPU-min cap |
| B: Centre-only stability (radius $7/16$, $17h$/$22h$ for $h \le 10^{-4}$, $16h$/$21h$ for $h \le 5 \times 10^{-5}$) and escape barrier $> L_\star + 0.0002$ | asserted (F1 blocked) | **Confirmed, reproduced with the producer’s code (`V3/C3`, `same-implementation`)** — `stability/verify.py --sanitize` passes in 14.8 s wall, full source audit passes, 4/4 mutant controls refused, barrier proved by hand |
| C: $\ge 25$ parallel tiles $\implies L \ge 5 + 2/\sqrt{5}$; at $L \le 5.82445$, $\ge 4$ tilts $> \arctan(73/5000)$ | proved here | **Confirmed, independently proved (`V3/C3`, `proof-audited`)** — independent proof in this review + `parallel.md` audited |

**Remaining open item:** no open-source licence is declared for Gold14526’s own files,
so third-party code and certificate tables remain outside Git.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
