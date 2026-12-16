# Hakan Karakuş’s $s(75) = 9$, a Rectangle Bound and $s(k^2 - 6) = k$ for Every $k \ge 9$ (#1309): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1309](https://github.com/jlevy/squares/issues/1309) (“s(75) = 9 and s(k² − 6) = k for
every k ≥ 9”, filed 2026-12-16T20:10:09Z by Hakan Karakuş, `@Hakkush-07`). It rests on
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/a0a6adbc963ba07b7c18cc302a6dae1e37911ae8)
at commit `a0a6adbc963ba07b7c18cc302a6dae1e37911ae8`, the commit the issue asks to be
pinned:

- `verification/external/six-deletions/` (36 files, Git tree
  `0531b86f811935644ffd4fb8ac5ee122c6b49c00`): the side-nine certificate (`nine/`, two
  data files, two C++ checkers, two Python drivers), the programs of the rectangle
  bound, and 21 vendored files of Joost de Winter and Poojan Vachharajani under
  `upstream/`;
- `papers/six-deletions-from-a-square-grid.tex` and its PDF, a paper of 405 source
  lines;
- `SquarePacking/Finite/SixDeletions.lean`, five modules under
  `SquarePacking/Finite/SixDeletions/` and `SquarePacking/Finite/StrictCover.lean`, 903
  lines of Lean 4.

One comment, by Joost de Winter at 20:47:35Z, was read before the plan was frozen and
again at 22:08Z; no other comment existed then.
It reports that he “had GPT 6.3 Astra replay both of your side-nine checkers locally at
commit a0a6adb, using four workers without sanitizer instrumentation” with both passing
at the reported box counts.
That is a replay of the author’s code on another machine, not an independent check, and
this review counts it as such (F7).

The issue makes three claims.

- **A.** $s(75) = 9$. A charge certificate on the board of side 9, made of line masses
  and directional selectors of total cost $M = 74{,}804{,}053{,}508$, pays every closed
  unit square in the board at least $T$ with $75T > M$. Two checkers decide the payment:
  the primary at $T = 997{,}950{,}000$ and a cross-check at $T = 997{,}500{,}000$.
- **B.** For integers $a, b \ge 14$, a rectangle of width below $a$ and height below $b$
  holds at most $ab - 7$ unit squares, by a covering measure of mass $ab - 6.258339660$
  on the $a \times b$ board.
- **C.** With de Winter’s certificates at sides 10 to 13, $s(k^2 - 6) = k$ for every
  integer $k \ge 9$. Cube corollaries follow in the source; they are outside this
  record’s subject and were read only for the planar statements they take.

**Reviewed at:** `main` at `0f232a8027`. `main` moved twice during the review: to
`d4357a9089`, which brought the triage of this issue, and to `9c190be04c`, which brought
the review of #1306. The branch was merged with `main` at `9c190be04c` before the pull
request was opened. Neither change was read before this lane froze its findings.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1309` (bead `think-2shi`). The source’s README and
the issue say ChatGPT and Codex assisted with the mathematics, the certificate search,
the implementation, the Lean formalization and the writing; this reviewer is of another
system family. The lane froze its plan and controls (`b3db61882a`) before listing or
cloning the source, then its clean-room programs and their first receipts (`aee889ea8d`)
before opening any program of the source, then its receipts and findings (`b6d9134189`)
before committing this document.
Programs, digests and receipts are in
[`packing/resources/web/karakus-1309-review-2026-12-16/`](../../../packing/resources/web/karakus-1309-review-2026-12-16/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review registers nothing and changes no frontier case, no `results.yaml` or
`evidence.yaml` entry, no `result-requests.yaml` or `intake-watch.yaml` row.

## Summary for the Author

**No defect was found.
Claim A was decided here by a program that shares no code with yours; claim B stands on
your programs, replayed here, with its arithmetic recomputed and a sample of poses that
refutes nothing.**

| Claim | What this review can say |
| --- | --- |
| A, $s(75) = 9$ | The reduction is written out in Section 7 of the paper and was re-derived by hand. The finite check it reduces to was decided here by a clean-room program written from the paper before either checker was opened: 6,400 centre cells, 96,000 root boxes, 13,630,390 boxes visited, none undecided, at your primary threshold $T = 997{,}950{,}000$, with $75T - M = 42{,}196{,}492$. Both of your checkers pass here too, sanitized, at your box counts. No formal proof of the reduction exists: Lean takes the cover as a hypothesis. |
| B, the rectangle bound | The mass identity $G\,ab - 6{,}258{,}339{,}660$ was recomputed here on eight boards and its four constants on the source array. The reduction of every board to a corner statement, a wall statement and a cap estimate was re-derived by hand. The corner and wall statements were decided by your programs and de Winter’s, replayed here after reading. A sample of 1,521,680 poses on six boards, computed here from the definition, found none paid below 1. |
| C, every $k \ge 9$ | The chain is complete as stated: side 9 from A, sides 10 to 13 from the source of #1290, sides from 14 from B with $a = b = k$. Its base cases at sides 10 to 13 were reviewed in this record under #1290, at the statuses given there. |

Key points:

- **The dilation gives closed disjoint tiles, which is what an exact value needs.** A
  packing at side $L < 9$ is spread out to side 9, its closed tiles become pairwise
  disjoint, and the bound that follows is $s(75) \ge 9$ without a strict inequality to
  lose.
- **Your two checkers and this review’s agree on the data to the unit.** The line cost
  $65{,}522{,}775{,}876$, the selector cost $9{,}281{,}277{,}632$ and all 52,104
  selector images were recomputed here, the images from the definition
  $q'(v) = q(U^{\top} v) +
  b \cdot v$; they equal `verify.py`’s as multisets.
- **The three programs share the mathematics.** This review’s checker uses its own code
  and its own bounds where the paper leaves a choice, but the selector tests at knots
  and at $z = t$, and the eight-vertex rule for line charges, are the paper’s. An error
  in those lemmas would pass all three.
  What stands against that is the hand re-derivation and two tests: 9,160 exact poses
  inside 1,145 sampled leaves, each paid at least the bound certified for its leaf, and
  200 poses at which the chord formula and the seven-direction selector test were
  recomputed by other means.
- **The cross-check is a second implementation by the same author, not a second
  derivation** (F3). You say so in the README, and that is accurate.
- **One sentence of the paper reads as a false inequality and describes a cap the code
  applies** (F4).

## Claims by Status

*Proved* means the argument is written out in the source and was re-derived here by
hand. *Verified here* means decided by a program of this review that shares no code with
the author’s, written from the paper before the source’s programs were opened unless the
row says otherwise. *Author’s program, replayed* means the program named, read in full,
passed here offline in an empty environment; no second implementation exists here.
*Sampled here* means computed at finitely many poses by this review’s code, which can
refute and cannot prove.
*Read only* means read and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| $s(75) \le 9$: the $9 \times 9$ grid less six tiles | proved | immediate; on `main` as `E-basic-grid-upper` |
| A packing at side $L < 9$ yields 75 pairwise disjoint closed unit squares in $[0, 9]^2$ | proved | re-derived under [The Argument, Re-Derived](#the-argument-re-derived) |
| A line mass is collected at most once, and a selector pays at most one of several pairwise disjoint closed tiles | proved | re-derived; strict separation of disjoint compact convex sets |
| Line cost $65{,}522{,}775{,}876$, selector cost $9{,}281{,}277{,}632$, $M = 74{,}804{,}053{,}508$ | verified here | exact integers; all masses nonnegative, lines symmetric in both midlines |
| $75T - M = 42{,}196{,}492$ at $T = 997{,}950{,}000$ and $8{,}446{,}492$ at $T = 997{,}500{,}000$ | verified here | exact; the least integer $T$ with $75T > M$ is $997{,}387{,}381$ |
| The eight images of the 6,513 selector seeds | verified here | 52,104 images from the definition, equal to `verify.py`’s as multisets |
| Every closed unit square in $[0, 9]^2$ is paid at least $T$, given the finite check | proved | re-derived by hand; 9,160 exact poses in 1,145 sampled leaves all pay at least the certified bound; no formal proof |
| The finite check at $T = 997{,}950{,}000$ | verified here | clean room: 96,000 roots, 13,630,390 boxes, 6,862,249 paid leaves, 946 empty, none undecided |
| The finite check at $T = 997{,}400{,}000$ | verified here | clean room: 11,378,334 boxes, 5,736,221 paid leaves, 946 empty, none undecided |
| `nine/verify.py` with `cover.cpp`, sanitized | author’s program, replayed | `PASS s(75) = 9. Cells 6400 roots 38400 checked boxes 10847758 maximum depth 30` |
| `nine/crosscheck.py` with `cross.cpp`, sanitized | author’s program, replayed | `PASS s(75) = 9. Subroots 102400 visits 14129306 covered 7112438 empty 3415 max depth 31` |
| B: the measure on the $a \times b$ board is nonnegative and has mass $G\,ab - 6{,}258{,}339{,}660$ | verified here | on eight boards from $14 \times 14$ to $57 \times 33$; the four constants of the general identity on the source array |
| B: the mass identity for every $a, b \ge 14$ | proved | re-derived from the row and column multiplicities; the Lean statement `mass_identity` read, not built |
| B: every board reduces to a corner statement, a wall statement and a cap estimate | proved | re-derived by hand; in Lean these are the hypothesis `Uniform` |
| B: parallel tiles on the periodic wall are paid at least $G$ | verified here | exact integers; the least bound is $G$, and before correction the six surpluses are 101, 101, 109, 105, 92, 74 |
| B: corner statement, 19,845 roots at threshold $999{,}970{,}000$ | author’s program, replayed | de Winter’s `refit.cpp`: `PASS corner roots 19845 nodes 2985417 max_depth 40 least 999970000` |
| B: wall statement for $1/512 \le t \le 1$ | author’s program, replayed | `check.cpp` as edited by `large.py`: six parts, 3,000 roots, 75,000 starting boxes, 8,174,400 nodes, all `PASS` |
| B: wall statement for $0 < t \le 1/512$ | author’s program, replayed | `small.cpp`: six parts, 648,780 starting boxes, 653,334 nodes, 7 boxes by the joint estimate and 39 by the triangle split, all `PASS` |
| B: tilted tiles on whole boards | sampled here | 1,521,680 poses on six boards, least payment $G - 3 \times 10^{-5}$ in units of $10^{-9}$, which is rounding where the payment is exactly $G$ |
| C: $s(k^2 - 6) = k$ for $k = 9$ | as claim A | this review |
| C: $k = 10$ | verified in the review of #1290 | clean room there; here the vendored checker was replayed inside `all.py`: `PASS 94 margin 6983424 roots 10125 nodes 3417408 depth 45` |
| C: $k = 11, 12, 13$ | masses verified and geometry by the author’s program in the review of #1290 | the vendored copies are byte-identical to the files reviewed there, and were replayed here inside `all.py`: `PASS s(115) = 11` and `PASS s(k^2 - 6) = k for every integer 12 <= k <= 31` |
| C: $k \ge 14$ | as claim B | with $a = b = k$: at most $k^2 - 7$ tiles below side $k$ |
| `all.py --inputs` reproduces `inputs.txt` | author’s program, replayed | identical, SHA-256 `e568706b…13eeb4` |
| `all.py`, the whole chain in one run | author’s program, replayed | exit 0 in 875 s: `PASS uniform rectangles, four corner obstructions and all finite replays.` |
| Lean: `minimumSide_75`, `packingNumber_rectangle_six_deletions`, `minimumSide_six_deletions` | read only | statements and hypotheses read; no `sorry`, `axiom` or `native_decide` in the text; not built here |
| Proposition on corner obstructions at sides 6 to 9 | author’s program, replayed | `obstruction.py` runs inside `verify.py`; not a packing input and not reviewed further |
| Cube corollaries, $s_3(k^3 - 7) = k$ | read only | outside this record’s subject |

## Scope and Order of Work

The lane ran the blind protocol of
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate):

1. Plan and ten controls frozen from the issue text alone.
2. Custody: `git clone --no-checkout`, `git archive` of the pin into an empty directory,
   47 files, no symbolic link, nothing executed.
3. Prose and data read: the paper, the folder’s README, the two side-nine data files,
   `FundedData.lean` and `refit.txt` as data, and the Lean statements.
4. Clean-room programs written from the paper, self-tested on synthetic data, run on the
   certificate, and frozen with their receipts.
5. The author’s programs read in full, then replayed in an empty environment.
6. A sampled pose probe for claim B, written after step 5 and marked as such.
7. Findings frozen in a commit of their own, then this document committed.

Compute was under 4 CPU-hours on four shared cores; the clean-room cover of claim A
takes under three minutes of wall time.

## Custody and Licences

The clone is untrusted.
It was extracted without a checkout hook, read with the reviewer’s own tools, and its
programs ran under `env -i` with a minimal `PATH`, an empty `HOME`, no credential and no
network use; each was read in full first.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source’s files.
Every file read is pinned by byte length and SHA-256 in `programs/source-pin.json`
(before the freeze) and `programs/source-pin-after-freeze.json`.

- **The side-nine data.** `nine/lines.txt` has SHA-256 `e36a32f0…ac05f2` and
  `nine/selectors.txt` `a0e6c8a4…6577ff`; `verify.py` checks the same two digests.
- **The vendored files.** `upstream.sha256` lists 21 files and all 21 match.
  Against the origin at `9547af04`, as the review of #1290 extracted it, 19 are
  byte-identical. `analytical/eighteen/README.md` and `refit.md` differ in documentation
  links only, which the folder’s README says were repointed to the pinned repository.
  `FundedData.lean` has the digest `3b253964…346470` that the reviews of #1261 and #1290
  pinned.
- **Licences.** The folder carries de Winter’s MIT notice and the Apache 2.0 text for
  `FundedData.lean`. `nine/cover.cpp` says it is adapted from de Winter’s side-ten
  checker under that MIT notice.
  Apart from formatting it keeps that program’s line and selector routines and changes
  the board, the mesh, the slope bands, the point charges, which it drops, and the
  worker partition (F9). Whether the repository’s own licence permits what an import
  would keep is the owner’s question (Q5).

## The Argument, Re-Derived

Lengths are in units of the tile side.
$G = 10^9$ is the integer scale of every mass and threshold.

### Spreading a Packing Out

Let 75 unit squares with pairwise disjoint interiors lie in $[0, L]^2$ with $L < 9$.
Replace each centre $c$ by $\lambda c$ with $\lambda = 9 / L > 1$, keeping size and
orientation. A tile is symmetric about its centre $c$, so a point $c + u$ of a tile in
$[0, L]^2$ has $\lvert u_i \rvert \le c_i \le L - \lvert u_i \rvert$ in each coordinate.
Its image $\lambda c + u$ then has coordinates between
$(\lambda - 1)\lvert u_i \rvert \ge 0$ and $9 - (\lambda - 1)\lvert u_i \rvert \le 9$,
so the moved tile lies in $[0, 9]^2$. Two tiles with disjoint interiors are separated
weakly by a line, and their centres differ along its normal by the sum of two positive
half-widths at least; multiplying that difference by $\lambda > 1$ makes the separation
strict. The 75 closed tiles in $[0, 9]^2$ are then pairwise disjoint.
Lean states this as `Packing.exists_closed_disjoint`, with the factor taken on both
sides of a rectangle.

### Charges Paid at Most Once

A **line mass** is a nonnegative measure on a segment.
Disjoint closed tiles meet a segment in disjoint sets, so they collect at most its
total.

A **directional selector** has a weight $w$ and an odd, positively homogeneous function
$q$ on the plane. It pays a closed tile $K$ when $q(v)$ lies in the projection of $K$ on
$v$ for every direction $v$. Two disjoint compact convex sets have a direction $v$ in
which their projections are disjoint intervals, and $q(v)$ lies in at most one of them.
So a selector pays at most one tile of a pairwise disjoint family, whatever $q$ is.
A point charge is the selector $q(v) = p \cdot v$.

If every closed unit square in $[0, 9]^2$ is paid at least $T$ and the charges cost $M$
in all, 75 disjoint closed tiles collect at least $75T$ and at most $M$. With $75T > M$
no such family exists, and $s(75) \ge 9$.

### The Certificate at Side Nine

`lines.txt` holds a $181 \times 180$ array: entry $(i, j)$ is the mass on the segment
$[j/20, (j+1)/20] \times \{i/20\}$, spread evenly.
The transposed array gives the vertical lines.
`selectors.txt` holds 6,513 seeds: a weight and twelve values, six of $A(z) = q(1, z)$
and six of $B(z) = q(-z, 1)$ at the knots $z = -1, -7/20, -1/10, 0, 1/10, 7/20$, with
$A(1) = B(-1)$ and $B(1) = -A(-1)$ by oddness; $q$ is linear between consecutive knot
directions. Every seed is taken with all eight images under the symmetries of the board,
repeats kept. The cost is twice the array sum plus eight times the weight sum.

### From Every Pose to Finitely Many Boxes

The line array is symmetric in both midlines and under transposition, and the selectors
come in full orbits, so the payment is invariant under the eight symmetries.
Reflection in a midline and transposition each reverse the sign of the tilt modulo a
quarter turn, and the half-turn keeps it.
So it suffices to treat centres in $[1/2, 9/2]^2$ and tilts with $t = \tan\theta$ in
$[0, 1]$: 6,400 centre cells of side $1/20$ times the slope interval.

**Selectors.** For $v = (1, z)$ the projection of a tile with centre $(x, y)$ and slope
$t$ is the interval of half-width
$\rho(z, t) = (1 + zt + \lvert z - t \rvert) / (2\sqrt{1 + t^2})$ about $x + zy$; for
$v = (-z, 1)$ it has the same half-width about $y - zx$. Both $q(v) - c \cdot v$ and the
half-width are linear in $v$ on each cone between consecutive directions of the set made
of the knots and the two edge normals of the tile, which are $z = t$ in either family.
So a selector pays the tile exactly when the test holds at the six knots of each family
and at $z = t$.

On a box of poses with $a \le t \le b$:

- At a fixed knot $z$, $\rho(z, \cdot)$ is, on either side of $t = z$, of the form
  $(u + vt)/(2\sqrt{1 + t^2})$ with $u \ge 0$, a positive sinusoid in the tilt angle and
  so concave in it. Its least value on $[a, b]$ is therefore at $a$, at $b$, or at $z$
  when $z$ lies in $[a, b]$, where it is $\sqrt{1 + z^2}/2$.
- At the moving direction $z = t$ the half-width is $\sqrt{1 + t^2}/2 \ge \sqrt{1 +
  a^2}/2$. Between two knots $A(t)$ is linear in $t$, so for a fixed centre the
  two-sided test with the constant half-width $\sqrt{1 + a^2}/2$ holds on a knot-free
  interval once it holds at both ends.
  A knot inside $[a, b]$ is an end of two such intervals, and the test there is the
  fixed-knot test with its half-width capped at $\sqrt{1 + a^2}/2$.

The extreme values of $c \cdot v$ over a box are taken on its bounding rectangle, which
only makes the test harder to pass.

**Lines.** A horizontal line at height $h$ cuts the tile in the chord
$[x - U(-d), x + U(d)]$ with $d = h - y$ and $U(d) = \min\{s/2 - dt,\ (s/2 + d)/t\}$,
$s = \sqrt{1 + t^2}$; a vertical line at abscissa $h$ cuts $[y - U(d), y + U(-d)]$ with
$d = h - x$. A constant density on a segment $[l, r]$ of the line pays its density times
$\max\{0, \min(r, \text{chord end}) - \max(l, \text{chord start})\}$. Each row of the
array is rewritten as a sum of nonnegative constant densities on intervals, which loses
nothing.

Without the outer maximum, the overlap is a concave function of the two chord ends,
nondecreasing in the upper end and nonincreasing in the lower.
A box of poses has centre bounds that are affine in $t$, so it is the image of
$[0, 1]^2 \times [a, b]$ under a map affine in each of the first two arguments.
Replace each cut by an affine function of $t$ that lies below it on $[a, b]$:

- the first cut $s/2 + (y - h)t$, with $y = y_0 + \beta t$, has second derivative at
  most $2\beta + 1/2$, so its secant less $\max(0, \beta + 1/4)(b - a)^2/4$ is a lower
  bound;
- the second cut is $t / (2(1 + s)) - \beta + (1/2 + h - y_0)/t$; the first term is
  concave, and $z/t$ is convex for $z \ge 0$, where a tangent bounds it, and concave for
  $z < 0$, where the secant does and the line is dropped when $a = 0$.

The minimum of two affine functions is concave, so the bounded overlap is concave in $t$
for fixed first two arguments, and at $t = a$ and $t = b$ it is concave in those two.
A sum of such terms over any fixed subset of the segments is therefore at least its
least value at the eight vertices of the box, and the true payment is at least that sum
because dropped terms and the outer maximum only add.

**The wall.** A contained tile has $x, y \ge R(t) = (1 + t)/(2s)$, which is increasing
and concave on $[0, 1]$. A box may be cut back to $x \ge R(a)$, or on the first slope
band to $x \ge 1/2 + \kappa t$ with $\kappa$ the value of $(R(t) - 1/2)/t$ at $t = b$,
since that quotient decreases.
A box with no admissible centre is empty and needs nothing.

Each of these steps was checked against the paper’s Section 7 and re-derived.
None is formalized.

### The Measure of the Rectangle Bound

Vachharajani’s side-14 array $A$ has 141 lines of 140 tenths, decoded from 4,549 seed
codes and symmetric in both midlines; its rows and columns 70 to 79 form a period.
On the $a \times b$ board the horizontal array takes row $p$ of $A$ for $p \le 60$, the
mirrored row within 60 of the far wall, and row $70 + (p \bmod 10)$ between; columns
likewise. De Winter’s $68 \times 68$ refit replaces the block at each of the four
corners. On each integer line at distance at least 7 from both walls, the six entries at
tenths $5 + 10\ell$, $0 \le \ell \le 5$, and their mirrors are lowered by
$101, 101, 109, 105, 92, 74$. The vertical array is the same construction transposed.
An area density $G$ covers the rectangle inset by 5.8, and a density of 32,000 covers a
square of side 7.6 in each corner.

The rows used are $0$ to $60$ and $71$ to $140$ of $A$ once each, with $b - 13$ further
copies of rows $70$ to $79$; the columns are $0$ to $59$ and $80$ to $139$ once each,
with $a - 12$ copies of columns $70$ to $79$. The $10 \times 10$ block common to both
periods is zero. With the fixed part $76{,}183{,}619{,}966$, the period sums
$4{,}263{,}215{,}232$ and $7{,}336{,}785{,}932$, the corner saving $14{,}925{,}417$ and
the corrections, the line mass of both arrays is

$$
207{,}174{,}271{,}716 + 11{,}600{,}001{,}164\,(a + b - 30) - 1{,}164\,(a + b - 26),
$$

the area costs $G (a - 11.6)(b - 11.6)$ and the corners $4 \cdot 32{,}000 \cdot 7.6^2 =
7{,}393{,}280$. The sum is $G\,ab - 6{,}258{,}339{,}660$ for every $a, b \ge 14$. A
period of the wall costs $5{,}800{,}000{,}582$ before the corrections and
$5{,}800{,}000{,}000$ after: the 582 is the sum of the six surpluses.

### From Every Board to Three Local Statements

Every closed unit square in the board must be paid at least $G$.

Reflect the tile into the lower-left quarter of the board, with centre $(x, y)$.

- **Corner.** If $x, y \le 6.8$, every point of the tile has coordinates below 7.55, and
  what the tile sees dominates the side-15 board with the refit, where de Winter’s
  `refit.cpp` certifies $999{,}970{,}000$. The tile lies inside the corner square, which
  pays it $32{,}000$ more, and it meets at most one corrected integer line in each
  direction, the line at 7, losing at most 582 on each.
  $999{,}970{,}000 + 32{,}000 - 1{,}164 = G + 836$.
- **Wall.** Otherwise exchange the coordinates if needed so that $x > 6.8$. The tile
  then projects into $(6, a - 6)$ horizontally, where the board dominates the corrected
  periodic wall with the area above depth 5.8. By the period and the mirror symmetry of
  the wall it suffices to take $7 \le x \le 8$ and a positive tilt.
  The wall statement is that this wall pays every such tile with $1/2 \le y \le 6.5$ at
  least $G$.
- **Cap.** A tile with $y \ge 6.5$ has its lowest point at most $1/40$ below the edge of
  the inset area. Its chords below that edge are no longer than its chord on the edge, so
  it lacks a cap of area at most that chord times $1/40$, and the line at depth 5.8
  carries density at least $26{,}721{,}540 > G/40$.

That the board dominates the references in each tile’s view was checked by hand for the
index maps: rows and columns up to 75 agree with the side-15 board when $a, b \ge 14$,
the opposite refit enters only at side 14 and only at local indices of 60 or more, where
it is at least the entry it replaces, and a tile in the corner case meets corrected
entries on one line per direction.
In Lean these comparisons are fields of the hypothesis `Uniform`.

The wall statement is an equality at six parallel placements, so no slack is available
as $t \to 0$. The source therefore splits the slopes at $1/512$: above it de Winter’s
`check.cpp`, specialized by text replacement, and below it a new program, `small.cpp`,
with centre bounds quadratic in $t$.

### The Chain for Every $k \ge 9$

| Side $k$ | Count | Certificate | Status in this record |
| --- | --- | --- | --- |
| 9 | 75 | claim A | finite check verified here; reduction proved, by reading |
| 10 | 94 | de Winter, `analytical/ninetyfour` | review of #1290: finite check verified there by a clean room |
| 11 | 115 | de Winter, `eleven` | review of #1290: masses verified, geometry by the author’s program |
| 12, 13 | 138, 163 | de Winter, `analytical/eighteen` | review of #1290: the same |
| 14 | 190 | claim B; also T-421 | T-421 is registered from Vachharajani’s Lean proof (#1261) |
| $\ge 15$ | $k^2 - 6$ | claim B with $a = b = k$ | corner and wall by the author’s programs, replayed here |

Claim B gives at most $k^2 - 7$ tiles in a square of side below $k$, so $k^2 - 6$ tiles
need side at least $k$, and the grid less six tiles gives equality.
No side is missing. For $14 \le k \le 31$ the source of #1290 has a second certificate,
and for $k \ge 11$ #1306 has a Lean proof, reviewed in
[review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md](review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md).
That review reached `main` after this lane had frozen its findings and was read only
then. It found no defect, replayed the statement, the upper bound, the counting step and
the mass budget in two kernels, and did not replay the finite certificates that carry
the lower bound.

## What This Review Decided With Its Own Programs

### The Side-Nine Finite Check, Clean Room

`r1309_nine_check.cpp` is C++17 with 64-bit and 128-bit integers and no floating point.
It was written from Section 7 of the paper and frozen at SHA-256 `da4d5a2b…f51800`
before `cover.cpp` or `cross.cpp` was opened.
It expands the selector images by index arithmetic, layers each row into constant
densities, and runs a branch and bound over 96,000 roots: per centre cell, nine wedge
boxes on the slope band $[0, 1/64]$ and one box on each of the six bands up to 1. Its
slope scale is $2^{24}$ and its coordinate scale $10^9 \cdot 2^{16}$; its wall bound is
the secant of the concave $R$, which the paper does not use.

| Threshold | Boxes | Paid leaves | Empty | Undecided | Depth | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| $997{,}400{,}000$ | 11,378,334 | 5,736,221 | 946 | 0 | 33 | 147 s |
| $997{,}950{,}000$ | 13,630,390 | 6,862,249 | 946 | 0 | 33 | 172 s |

Both runs satisfy the forest identity $2(\text{leaves} + \text{empty}) = \text{boxes} +
\text{roots}$, and every paid leaf carries some selector credit.
A pass at $997{,}950{,}000$ implies the cross-check’s statement at $997{,}500{,}000$.

### Are the Leaf Bounds True?

A branch and bound proves nothing if its leaf bound is not a lower bound.
`r1309_nine_probe.py` evaluates the charge system at single poses: line payments from
the chord formula in exact rational arithmetic, and selector payments by the test at the
knots and at $z = t$, decided exactly where a floating-point margin is within $10^{-7}$.
It expands the images by a second route, and its image digest equals the checker’s.

The checker dumped every 5,000th paid leaf of the first run with its certified bound.
At 9,160 exact poses in those 1,145 leaves the true payment is at least the certified
bound, by at least 653 units, and the true line payment is at least the certified line
bound, by at least 8.7 units.

This test caught a defect in the checker before the freeze; see
[Things That Did Not Go to Plan](#things-that-did-not-go-to-plan).

The leaf test checks the passage from a pose to a box.
It uses two pointwise facts itself: the chord formula and the reduction of a selector to
seven directions per family.
`r1309_pointwise_compare.py`, written after the freeze, recomputes both by other means
at 200 pseudo-random poses.
Line payments computed from the tile’s vertices agree with the chord formula to
$10^{-5}$ units. Of the 52,104 selector copies at each pose, none passes the seven
directions and fails on a fan of 401 directions per family, and none does the reverse;
107 copies within $10^{-4}$ of the boundary were left out.

### The Grid and Single Poses

- **The grid.** Each of the 81 closed tiles of the $9 \times 9$ grid is paid at least
  $1{,}000{,}000{,}878$. Lines alone leave four of them below $T$, the least at
  $995{,}539{,}714$. The 81 open tiles are each paid at most $464{,}007{,}188$ and
  $24{,}161{,}536{,}092$ together, so the certificate does not exclude the grid less six
  tiles at side 9, as it must not.
- **Named poses.** Axis-parallel tiles at a corner, a wall and the centre pay
  $T + 2{,}050{,}893$, $T + 2{,}201{,}917$ and $T + 2{,}878{,}081$; tiles at $45^\circ$
  pay $T + 6{,}901{,}176$ and more.
- **A search.** Of 60,000 pseudo-random poses with refinement none is below $T$. The
  least payment found is $1{,}000{,}000{,}878$, at the corner tile.

So the tightest pose found is the corner tile of the grid, 0.2 per cent above the
primary threshold.

### The Accounts of the Rectangle Measure

`r1309_rect_mass.py`, written before the source’s programs were opened, rebuilds both
arrays on any board from `FundedData.lean` and `refit.txt` and checks every number the
paper states about masses.

- On the boards $14 \times 14$, $15 \times 15$, $14 \times 20$, $26 \times 18$,
  $40 \times 14$, $31 \times 31$, $14 \times 100$ and $57 \times 33$ the mass is
  $G\,ab - 6{,}258{,}339{,}660$ exactly, every entry is nonnegative, the arrays are
  symmetric, and the refit is at least the extension wherever a local index is 60 or
  more.
- The four sums of the general identity are $76{,}183{,}619{,}966$,
  $4{,}263{,}215{,}232$, $7{,}336{,}785{,}932$ and 0, and the corner saving is
  $14{,}925{,}417$.
- On the periodic wall, the bound for a parallel tile is at least $G$ at all 120
  positions of the tenth grid and equals $G$ at ten of them; before the corrections the
  six surpluses are $101, 101, 109, 105, 92, 74$.
- Line 58 has density at least $26{,}721{,}540$, and the corner margin is 836.

### Sampled Poses of the Rectangle Measure

`r1309_rect_probe.py` was written after the source’s programs had been read, so it is
not blind; it shares no code with them and computes a payment from the tile’s four
vertices by convex clipping, without the chord formula.
On the boards $14 \times 14$, $15 \times 14$, $14 \times 17$, $17 \times 17$,
$16 \times 19$ and $26 \times 18$ it evaluated 1,521,680 contained poses of twelve
kinds: uniform, against a wall at any tilt and at tilts down to $10^{-7}$, on the tenth
grid, in the corners, where the three cases of the reduction meet, and approaching the
six equality placements from inside.
None is more than one unit below $G$. The least value, $G - 3 \times 10^{-5}$ units, is
floating-point rounding at tiles that lie in the inset area and are paid $G$ exactly.
Near the equality placements the least value is $G + 0.12$.

The probe resolves the scale that matters: with each corrected entry lowered by a
further 200 units on the $17 \times 17$ board, it finds 422 poses below $G$, the least
at $G - 199.9$.

A sample proves nothing about the continuum.
It does test the three comparisons that Lean takes as hypotheses on whole boards,
including the side-14 board where the two refits meet.

## The Replays

Every program ran from the extracted copy under
`env -i PATH=/usr/bin:/bin HOME=<empty> TMPDIR=<scratch>` with CPython 3.14.7 `-I -B`,
g++ 13.3.0, at most four jobs, on a machine shared with other lanes.

| Program | Result | Wall time |
| --- | --- | --- |
| `nine/verify.py --jobs 4 --sanitize` | `PASS s(75) = 9. Cells 6400 roots 38400 checked boxes 10847758 maximum depth 30` | 432 s |
| `nine/crosscheck.py --jobs 4 --sanitize` | `PASS s(75) = 9. Subroots 102400 visits 14129306 covered 7112438 empty 3415 max depth 31` | 368 s |
| `verify.py --jobs 4`, without `-I` as its README instructs, since it imports `large.py` and `obstruction.py` from its folder | `PASS all corner and wall checks for integer rectangles with both sides at least 14.` | 66 s |
| `all.py --inputs` | byte-identical to `inputs.txt` | 1 s |
| `all.py`, which runs the three rows above and de Winter’s three earlier checkers for sides 10, 11 and 12 to 31 | `PASS uniform rectangles, four corner obstructions and all finite replays.` | 875 s |

The box counts 10,847,758 and 14,129,306 are the issue’s. `all.py` builds the side-nine
checkers without the sanitizers, and both box counts came out the same as in the
sanitized runs. Its three earlier replays print `PASS 94 margin 6983424`,
`PASS s(115) = 11` and `PASS s(k^2 - 6) = k for every integer 12 <= k <= 31`; the full
output is `out/replay-all.log`. These are the programs the review of #1290 replayed,
from files that are byte-identical to the ones reviewed there, so the run adds a second
replay and no new kind of evidence for sides 10 to 13.

## Source Code Audit

Read in full before running: `nine/verify.py`, `nine/crosscheck.py`, `nine/cover.cpp`,
`nine/cross.cpp`, `all.py`, `verify.py`, `large.py`, `small.cpp`, `obstruction.py`,
`Export.lean`, and of the vendored files `analytical/eighteen/check.cpp`,
`eleven/check.cpp` and the three `verify.py` drivers.
Two more were read as a difference from a file already read in full: `refit.cpp` against
`check.cpp`, and `analytical/ninetyfour/cover.cpp` against `nine/cover.cpp`. None opens
a socket, reads outside its folder or writes outside a temporary directory.

- **Integer-only decisions.** Both side-nine checkers decide with 64-bit and 128-bit
  integers. `cover.cpp` seeds its square root with a `double` and corrects it by integer
  comparisons under an assertion; `cross.cpp` bisects in 128 bits.
  Nothing else is floating point.
  Both refuse to compile with `NDEBUG`.
- **Rounding.** Lengths and radii of the paying side round down, the wall reach used to
  discard round the safe way, the curvature term rounds up, and box hulls round outward.
  Each was checked against the direction the inequality needs.
- **Overflow.** The issue says $2G^2D^2$ bounds the radicand and $4G^2D^2$ the bisection
  trials. With $D = 40 \cdot 2^{18}$ in `cross.cpp`,
  $4G^2D^2 \approx 4.40 \times 10^{32}$, and with $D = 2^{24}$ it would be
  $1.13 \times 10^{33}$; the signed 128-bit limit is $1.70 \times 10^{38}$.
  `out/overflow-bounds.json` bounds 18 intermediates of each program from its constants
  and loader assertions.
  The tightest is the moving selector test in `cover.cpp`, $22G \cdot 13 \cdot 2^{24}
  \approx 4.80 \times 10^{18}$ against $9.22 \times 10^{18}$ in 64 bits, a factor of
  1.9, reached only at the loader’s bound of $22G$ on a selector value.
  Both replays ran with the undefined-behaviour sanitizer and reported nothing.
- **The knot cap.** `cover.cpp` caps the radius of a fixed-knot test at
  $\sqrt{1 + a^2}/2$ when the knot lies in $[a, b]$, which the moving test needs.
  `cross.cpp` needs no cap: its slope bands end at the knots $1/10$ and $7/20$, so no
  box has a knot inside, and it asserts that.
- **Line terms.** Both programs keep a signed term at all eight vertices or drop it at
  all eight. `cover.cpp` adds mixed-sign terms greedily while the minimum rises;
  `cross.cpp` keeps a term when its eight values sum to a positive number.
  Either choice is a fixed subset, which is all the argument needs.
  Both index a vertex by slope end, abscissa corner and ordinate corner in both
  orientations.
- **How independent the cross-check is.** It differs from the primary in slope scale,
  slope bands, layering, square root, subset rule, threshold, and in taking the images
  from Python. It shares the data, the author, the affine cut bounds term for term, the
  wall rule, the selector tests and the Python accounting.
  It guards against a slip in one implementation and not against an error in the
  argument (F3).
- **The wall programs of claim B.** `large.py` edits `check.cpp` by seven replacements
  that must each match once, and adds a driver over 600 cells.
  The edited acceptance rule returns a pass when the tile’s lowest point is within
  $1/40$ of the inset area, which is the cap estimate.
  `small.cpp` was read in full; its two affine cut bounds on $(0, 1/512]$ were
  re-derived, and its joint estimate on integer verticals and its two-triangle split
  were read and not re-derived.

## Lean: What Is Stated and Under Which Hypotheses

Nothing was built here; another lane was building Lean on the same machine.
`SixDeletions.lean`, `StrictCover.lean`, `Coverage.lean` and `Budget.lean` were read in
full, `Assembly.lean` and `Cap.lean` by their statements, and `Obstruction.lean` not at
all. A text scan of the seven modules and `Export.lean` finds no `sorry`, `admit`,
`axiom`, `native_decide`, `unsafe`, `implemented_by` or `extern`.
`verification/Axioms.lean` records `propext`, `Classical.choice` and `Quot.sound` for
the theorems below under `#guard_msgs`, which only a build confirms.

- **`minimumSide_75 (h : nine.Certified ∨ nineCross.Certified) : minimumSide 75 = 9`.**
  `Row.Certified r` says that a `StrictCover r.side r.side r.threshold` exists whose
  measure has total `r.measureCost` and whose selector weights sum to `r.selectorCost`.
  A `StrictCover` is a finite measure and finitely many selectors that together pay
  every closed unit square in the board at least the threshold.
  So the hypothesis is the whole geometric content of claim A, and Lean supplies the
  dilation, the exclusivity of selectors and the comparison $M < 75T$ by `decide`.
- **`packingNumber_rectangle_six_deletions (h : Uniform) … : packingNumber x y ≤ a * b - 7`**
  for $14 \le a, b$ and $0 \le x < a$, $0 \le y < b$. `Uniform` says there exist
  reference measures and line totals satisfying `LocalChecks` (the corner, wall and
  line-58 statements) and, for every $a, b \ge 14$, a line measure satisfying
  `Comparison` (the three dominations).
  Lean derives the mass identity, the wall budget, the cap estimate and the covering
  measure from these.
- **`minimumSide_six_deletions (h : Uniform) (small : FiniteChecks) (hk : 9 ≤ k) : minimumSide (k ^ 2 - 6) = k`**,
  with `FiniteChecks` the side-nine disjunction and `Certified` for the rows of sides 10
  to 13.

The paper says the array comparisons, the reduction to finitely many directions, the
interpolation inequalities and the coverage computations are outside Lean.
That matches what was read.
The Lean development makes the logical skeleton exact and leaves every numerical fact
about the certificates to the programs.

## Controls

The ten controls were frozen with the plan; `programs/controls-plan.json` has their
text.

| Control | Outcome |
| --- | --- |
| K0, self-tests on synthetic data | probe: chord area 1 to $3 \times 10^{-11}$, point selector equals containment at 2,000 exact cases; checker on uniform lines: PASS at $19.900 \times 10^9$ and $19.938 \times 10^9$, undecided at $19.940 \times 10^9$, against a least payment of $19.939 \times 10^9$ |
| K1, exact $M$ and both margins | as claimed |
| K2, premises | nonnegative, symmetric, 52,104 images; equal to the author’s images |
| K3, grid consistency | closed tiles at least $T$; open tiles below $T$ and within $M$ |
| K4, pose probes | 6 named poses and 60,000 searched, none below $T$ |
| K5, mutants of this review’s checker | lines scaled by 99/100, threshold $1{,}000{,}100{,}000$ and no selectors: undecided at the node cap; threshold $997{,}300{,}000$: budget refused |
| K5, mutants of the author’s checkers | scratch copies of `cover.cpp` and `cross.cpp` with the threshold at $1{,}000{,}100{,}000$, and with the lines scaled by 99/100 and the cost assertions on the lines removed: all four stop undecided at the first cell; the unchanged copy passes its 100 cells |
| K6, overflow | 36 bounds, all within type; sanitized replays clean |
| K7, custody | pin, 21 of 21 vendored digests, 19 of 21 identical to the origin |
| K8, claim B arithmetic | eight boards at the claimed mass |
| K9, claim C chain | complete; table above |

## Trust Boundaries

- **The reduction of claim A is a reading.** One reviewer re-derived it and tested its
  leaf bounds at 9,160 poses.
  No proof assistant has checked it, and the three programs that pass all assume it.
- **This review’s checker was written by a model from a paper written with a model.**
  The two are of different system families.
  Its one known defect was found by its own control before the freeze.
- **Claim B’s geometry rests on programs by the two authors.** `refit.cpp` and
  `check.cpp` are de Winter’s; the review of #1290 replayed `check.cpp` and did not
  re-derive its area integration.
  `small.cpp` is new and has no second implementation.
- **The replays ran on one machine, one compiler and one standard library.** The
  author’s continuous integration and de Winter’s replay are two more, of the same code.
- **Lean was read and not built.**

## Findings

- **F1. Claim A holds as far as this review can decide it.** The reduction was
  re-derived and the finite check passes in a clean room at the primary threshold.
  Severity: none.
- **F2. Claim B: no defect found, and no independent decision of its geometry.** The
  masses are verified, the reduction re-derived, the local statements replayed, and 1.5
  million sampled poses agree.
  Severity: none; it bounds the evidence class.
- **F3. The cross-check is not independent in the sense this record uses.** It shares
  the argument, the cut bounds and the accounting with the primary.
  The README states this accurately; the issue’s table could be read as two
  verifications. Severity: low, wording.
- **F4. One sentence of Section 7 reads as a false inequality.** “At each intervening
  knot the fixed test uses a radius no larger than this bound” is true of the checker,
  which caps the radius, and false of the radius itself, since
  $\rho(z, a) \ge \sqrt{1 + a^2}/2$ for $z \ge a$. The proof needs the cap, and
  `cover.cpp` applies it.
  Severity: low, wording.
- **F5. Two vendored documentation files differ from the origin.** `README.md` and
  `refit.md` under `upstream/analytical/eighteen/` have links repointed; code and data
  are byte-identical, and the folder’s README says so.
  The watch row on `main` calls the copies unchanged.
  Severity: none.
- **F6. The Lean theorems are conditional on the certificates.** `minimumSide_75` takes
  the existence of the cover as its hypothesis.
  The paper and README say this plainly.
  A record that cites “Lean” for $s(75) = 9$ would overstate it.
  Severity: none for the claim; it matters for the evidence class.
- **F7. The replay reported in the issue’s comment is of the author’s code.** It adds a
  machine, not a method.
  Severity: none.
- **F8. Sanitizer and assertions.** Both side-nine checkers refuse `NDEBUG`, and the
  documented commands build with the undefined-behaviour sanitizer.
  The tightest 64-bit product has a factor of 1.9 of headroom at the loader’s bound.
  Severity: none.
- **F9. The primary checker is de Winter’s side-ten checker, adapted.** Its selector and
  line routines are his; `cross.cpp` is new.
  So the two checkers differ in authorship of the code as well as in implementation, and
  both descend from one argument.
  Severity: none; it bears on credit (Q1).

## Things That Did Not Go to Plan

- **A soundness defect in this review’s checker, caught before the freeze.** The first
  version indexed the eight vertices in the same order for horizontal and vertical
  lines, so it added the two contributions at different corners of the box.
  The leaf probe found 159 of 1,340 sampled leaves with a vertex whose true line payment
  was below the certified line bound, by up to 7.8 million units, though every total
  still exceeded its bound.
  The index was corrected, 4,700 leaves in five cells were re-sampled without a
  violation, and every cover run made before the correction was discarded.
  The frozen source and all receipts are of the corrected program.
- **Two blow-ups in the checker’s splitting rule**, both fixed before the freeze: wedge
  boxes whose width shrinks with the slope were never split in the centre, and slivers
  where the wall bound crosses a cell edge were split one unit at a time.
- **The synthetic self-test needs `--skip-budget`**, since uniform lines cost more than
  any budget. The flag is used nowhere else.
- **The sampled probe of claim B is not blind.** It was added after the author’s
  programs had been read, when it became clear that the frozen plan decided nothing
  about tilted tiles on whole boards.
- **`all.py` was run in full only at the end.** Its parts were first run one by one, and
  the whole chain was replayed once `eleven/check.cpp` and
  `analytical/ninetyfour/cover.cpp` had been read.
  The findings file was first written without that run and was amended before it was
  frozen.
- **The document was drafted while the last replay ran.** The findings file was written
  from the receipts and its commit precedes this document’s, but a draft of the text
  existed before that commit.
- **No Lean build**, as planned when memory is shared.

## Relation to the Register

On `main`, $n = 75$ is open: verified upper bound 9 (`E-basic-grid-upper`), reported
lower bound $8.954065$ (T-403, de Winter).
The source of #1290 claims $s(75) \ge 8.987$.

If the owner accepts claim A, $n = 75$ would become an exact value, $s(75) = 9$, and the
case would close. If the owner accepts claims B and C, the counts $k^2 - 6$ for
$k \ge 14$ would have a uniform certificate: 219, 250, 283 and 318 in the case register,
and $k \ge 19$ beyond it.
Sides 10 to 31 are claimed by #1290 and sides from 11 by #1306. The rectangle statement
is not a statement about one $s(n)$, and the register has no slot for it that this lane
knows of. This review changes none of it.

## Questions for the Owner

This review decides none of these.

- **Q1. Credit and priority among #1290, #1306 and #1309.** The record of dates is:
  #1261 (Vachharajani, $k = 14$, 2026-12-15T13:54Z), #1290 (de Winter,
  $10 \le k \le 31$, 2026-12-16T11:11Z), #1306 (Vachharajani, Lean, $k \ge 11$, 18:40Z),
  the source commits `e1c7733` (18:55Z, “s(k^2-6)=k”) and `a0a6adb` (19:41Z, adding side
  9), #1309 (20:10Z). Only #1309 claims $s(75) = 9$. For $k \ge 32$ both #1306 and #1309
  claim the value, by different arguments.
  The issue asks for “Hakan Karakuş, building on work by Poojan Vachharajani and Joost
  de Winter”. Who is credited for which side, and in what words?
- **Q2. Evidence class for $s(75) = 9$.** The finite check is decided by three programs,
  one of them this review’s; the reduction to it is proved on paper, re-derived by one
  reviewer, and assumed in Lean.
  Is that computationally verified, and does closing an open case need a second reading
  of the reduction or a formal one?
- **Q3. Evidence class for claim B and for $k \ge 14$.** The masses are verified here
  and the geometry stands on the authors’ programs.
  Does the record take it at that status, lean on the Lean proof of #1306 for $k \ge 14$
  at the status its own review gives it, or ask for a clean room of the wall?
- **Q4. Are the rectangle bound and the cube corollaries recorded at all,** and where?
  Neither is a value of $s(n)$.
- **Q5. Licence and custody of an import.** The data files are the author’s; the
  vendored files are under MIT and Apache 2.0. What may be kept, under OR-18?
- **Q6. A Lean build at the pin.** The Lean claims were read, not built.
  Should a build precede any wording that mentions Lean?
- **Q7. The range to register.** If claim C is accepted, is every $k \ge 9$ recorded as
  one family, or only the counts the register carries?

## Questions for the Author

- **Section 7, the intervening knots.** Would you reword the sentence so that it says
  the fixed test’s radius is capped at $\sqrt{1 + a^2}/2$ there (F4)?
- **A cross-check with different bounds.** The two checkers share the cut bounds term
  for term. A check built on another lower bound for the chord, or on exact poses inside
  the leaves, would test the argument as well as the code.
- **`small.cpp`.** The joint estimate on integer verticals and the two-triangle split
  carry the equality case of the wall.
  Is there a second implementation, or a pose test of its accepted boxes?
- **`Uniform` in Lean.** Which of its fields could be discharged by computation inside
  Lean, as `Export.lean` already does for the four sums?

## Verdict

- **Claim A, $s(75) = 9$:** the reduction is proved in the paper and re-derived here;
  the finite check is computationally verified here by an independent program and by
  both of the author’s. No defect found.
  What remains is that the reduction is a reading and not a formal proof.
- **Claim B, the rectangle bound:** the measure and its mass are verified here; the
  reduction is proved in the paper and re-derived here; the corner and wall statements
  are verified by the authors’ programs only, replayed here.
  No defect found, and a sample of 1.5 million poses refutes nothing.
- **Claim C, every $k \ge 9$:** follows from A, B and the certificates of #1290 at sides
  10 to 13, at the status of its weakest link: the author’s program, replayed, for sides
  11 to 13 and from 14.

## What Was Not Checked

- **A clean-room decision of the wall and corner statements of claim B.**
- **`small.cpp`’s joint estimate and triangle split**, and the area integration of
  `check.cpp` and `refit.cpp`, which were read and not re-derived.
- **A second clean-room decision of sides 10 to 13.** The three earlier checkers were
  replayed inside `all.py` and nothing more; what stands behind those sides is the
  review of #1290.
- **A Lean build**, `Export.lean`, `lake exe checkSixFace` and the cube development.
- **The proposition on corner obstructions** beyond the run of `obstruction.py`.
- **The search that produced the certificate.** Only its final integers were read.
- **Priority.** Whether $s(75) = 9$ or the rectangle bound was published earlier
  elsewhere was not searched.
- **A commit to the source after the pin**, or a comment on the issue after 22:08Z.

## Cost Summary

| Item | Cost |
| --- | --- |
| Wall time of the lane | about two hours, from 20:57Z on 2026-12-16 to the opening of the pull request |
| Compute | under 4 CPU-hours on four shared cores |
| Clean-room cover, per threshold | under 3 minutes on four workers |
| Author’s side-nine replays, sanitized | 432 s and 368 s on four workers |
| Author’s uniform replay | 66 s |
| Author’s `all.py`, the whole chain | 875 s |
| Source read | 47 files extracted; the paper, 15 programs and 4 Lean modules read in full, and two more programs by their difference from one of those |

## Relation to the Import

This is a stage 4 record.
Stage 5 is the owner’s: whether and how any of the three claims enters the register, at
what evidence class and with what credit.
The packet keeps the programs and receipts that an import or a second review would
rerun.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
