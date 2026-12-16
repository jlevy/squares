# Joost de Winter’s Exact Values $s(k^2 - 6) = k$ for $10 \le k \le 31$ and 796 Raised Lower Bounds (#1290): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1290](https://github.com/jlevy/squares/issues/1290) (“s(k² − 6) = k for 10 ≤ k ≤ 31,
and raised lower bounds for 796 more counts”, filed 2026-12-16T11:11:41Z by Joost de
Winter, `@JoostdeWinter`, no comments when first read).
One comment by the author, of 12:17:32Z, was read before the findings were frozen; it
names `s94_proof` as a short entry point and changes no file.
It rests on two folders of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/9547af042c557afe7f5e7bd24967bef62097a892)
at commit `9547af042c557afe7f5e7bd24967bef62097a892`, the head when read and when the
findings were frozen:

- `lower_bounds_dec16/` (2,682 files, 28,355,762 bytes, Git tree
  `69b7e09279423017b520e46ce0672273397064c8`): the tables `best.csv` and
  `comparison.csv`, the certificates, and 124 program files;
- `s94_proof/` (15 files, Git tree `6e75c8f5a27fed1f003274cfbe753a7b6614e11e`): a
  five-page note, a format description, a 415-line Python checker and the certificate
  for $n = 94$. The issue points to it as “#NUMBER”, an unfilled placeholder, and the
  comment names the folder (F5).

The issue makes three claims.

- **A, exact values.** $s(k^2 - 6) = k$ for every integer $10 \le k \le 31$: 22 counts,
  21 of them new ($n = 94$, 115, 138, 163, 219, 250, 283, 318, 355, 394, 435, 478, 523,
  570, 619, 670, 723, 778, 835, 894, 955); $s(190) = 14$ is Poojan Vachharajani’s and
  registered as T-421.
- **B, lower bounds.** 795 strict bounds and one non-strict bound, $s(75) \ge 8.987$,
  for the other counts up to 1000 that the author found open, with mean gain 0.045 and
  largest gain 0.132 at $n = 326$.
- **C, tables.** `best.csv` lists each count with its bound, a comparison value and the
  gain; `comparison.csv` is the baseline.

**Reviewed at:** `main` at `8bfbcad106`, and again at `2c49c014e2` after `main` moved
during the review; the table checks give the same result at both.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1290` (bead `think-xu99`). The issue and the note
say GPT-6.3 Astra did the work, the folder’s README names OpenAI ChatGPT and Codex, and
the two source commits carry `Co-Authored-By: Claude Opus 5.5` trailers, so this
reviewer shares a system family with the trailer (F6). The lane froze its plan and
controls (`d32500551e`) before listing or cloning the source, then its clean-room
checkers and their first receipts (`29f753a4b9`) before opening any program of the
source, then its receipts and findings (`abc815c507`) before writing this document.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1290-review-2026-12-16/`](../../../packing/resources/web/de-winter-1290-review-2026-12-16/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review registers nothing and changes no frontier case, no `results.yaml` or
`evidence.yaml` entry, no `result-requests.yaml` or `intake-watch.yaml` row.

## Summary for the Author

**No defect was found in anything this review checked.
What it checked differs sharply by claim, and the verdict follows that difference.**

| Claim class | What this review can say |
| --- | --- |
| $s(94) = 10$ | The reduction is proved in the note and was re-derived by hand. The finite check it reduces to was decided here by a clean-room program written from the note and `FORMAT.md` before any source program was opened: 10,125 roots, 1,721,293 paid leaves, all pass, with the budget $94T - C = 6{,}983{,}424 > 0$. The author’s checker passes too. No formal proof exists, and the continuum-to-finite lemmas rest on one reviewer’s reading and on 29,874 exact pose tests. |
| $s(115) = 11$ and $s(k^2 - 6) = k$ for $12 \le k \le 31$ | The mass arithmetic was computed here for all 21 sides and agrees with the author’s. The reduction from side $k$ to four local statements was re-derived by hand. The local statements themselves (12,500 roots at 115; 32,135 roots for $k \ge 12$) were decided by the author’s C++ program only, replayed here offline after reading it in full. |
| $s(75) \ge 8.987$ | The budget was recomputed here. Pose coverage was decided by the author’s program only, replayed here (14,812 roots). The bound is non-strict by the nature of the argument, as the author says. |
| 795 strict bounds | Two of the twelve sampled rows were decided here at their full claimed sides, by the clean room of the #1246 review: $s(106) > 10.58833855$ and $s(326) > 18.19873847$, the row with the largest gain. At $n = 19$ the total mass is exact and the coverage stopped undecided at the 30-minute cap. The eight sampled `period` rows were not replayed. The other rows stand on the folder’s own logs: nothing of them was run here. |
| Tables | Checked exhaustively here. Every claimed count is open on `main`, every claim exceeds `main`’s best lower bound, no claim exceeds any upper bound `main` holds, and equality with an upper bound occurs at exactly the 21 exact values. |

Key points:

- **The method for the exact values is sound in principle and is the method of T-421.**
  A packing at side $L < k$ is spread out to side $k$ so that its closed tiles become
  pairwise disjoint. Charges on lines and points can then be collected at most once,
  which is what lets the total fall below $n$ thresholds while every tile of the full
  $k \times k$ grid still collects one.
  The step is proved below.
- **The new ingredient at $n = 94$ and $n = 75$ is the directional selector**, a charge
  attached to a prescribed value in every projection instead of to a point.
  Its exclusivity proof is five lines and correct as read (F3). At $n = 94$, 1,576,884
  of the 1,721,293 leaves need selector credit.
- **Both checkers of the $n = 94$ certificate agree to the unit.** On the two mutants,
  the clean-room program and `check.py` report the same shortfall: 9,934,917 with the
  line weights scaled by 99/100, and 15,628 with the threshold raised to $10^9$.
- **The full replay of the folder was not run.** `verify.py --replay best --fast`
  executes programs this lane could not read in full within its timebox: the folder has
  98 Python and 24 C++ files and two headers, 687,538 bytes.
  The lane read six of them in full, with the two programs of `s94_proof`, and ran only
  those. The price of finishing is under [What Was Not Checked](#what-was-not-checked).

## Claims by Status

*Proved* means the argument is written out in the source and was re-derived here by
hand. *Verified here* means decided by a program of this review that shares no code with
the author’s: written from the source’s prose before its programs were opened unless the
row says otherwise, or the first-party clean room of the review of #1246 where the row
names it. *Author’s program, replayed* means the author’s program, read in full, passed
here offline and refused two mutants; no second implementation exists here.
*Author’s logs* means the folder records a pass and nothing was run here.
*Read only* means read and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| $s(k^2 - 6) \le k$: the $k \times k$ grid less six tiles | proved | immediate |
| A packing at side $L < k$ yields $n$ pairwise disjoint closed unit squares in $[0, k]^2$ | proved | re-derived under [The Argument, Re-Derived](#the-argument-re-derived) |
| Charges paid at most once, every closed tile paid at least $T$, and cost below $nT$ give $s(n) \ge k$ | proved | re-derived; gives a non-strict bound, which is what an exact value needs |
| $n = 94$: cost $C = 93{,}989{,}256{,}576 < 94T = 93{,}996{,}240{,}000$ | verified here | exact integers; margin 6,983,424 |
| $n = 94$: the finite check of `FORMAT.md` passes on `cover.txt` | verified here | 10,125 roots, 1,721,293 paid leaves, 1,219 empty markers, depth 45; the author’s `check.py` passes too |
| $n = 94$: the finite check implies every closed tile is paid at least $T$ (Lemmas 1 to 6 of the note) | proved | re-derived by hand; 29,874 exact poses inside 4,979 sampled leaves all pay at least the certified bound; no formal proof |
| $n = 115$: line measure of total 114,999,519,768 below $115 \times 10^9$ | verified here | margin 480,232; symmetric, nonnegative |
| $n = 115$: every tile collects at least 1 | author’s program, replayed | `PASS 115 roots 12500 nodes 1381791` |
| $12 \le k \le 31$: masses, totals and margins of all 20 sides | verified here | equal to the author’s `replay.txt` at every side; margins from 716,612 ($k = 12$) and 29,264,604 ($k = 13$) down to 5,462,700 ($k = 31$) |
| $12 \le k \le 31$: side $k$ follows from four statements on sides 15, 13 and 12 | proved | re-derived by hand |
| The four statements (`corner15`, `wall15`, `edge13`, `edge12`) | author’s program, replayed | 32,135 roots, identical to the author’s log apart from timings |
| $s(75) \ge 8.987$: cost below $75T$ | verified here | margin 1,505,084, by a second implementation written after reading the author’s |
| $s(75) \ge 8.987$: pose coverage | author’s program, replayed | `PASS 75 margin 1505084 roots 14812 nodes 4553036` |
| $s(106) > 10.588294$, the grid at its own side | verified here | clean room of the #1246 review: decided, 10,987,172 nodes, least excess $7.3 \times 10^{-10}$ |
| $s(106) > 10.58833855$, the claimed side | verified here | same clean room, the grid concentric in the larger board: decided, 10,896,696 nodes, least excess $1.3 \times 10^{-9}$ |
| $s(326) > 18.198655$, the grid at its own side | verified here | decided, 30,616,452 nodes, least excess $1.6 \times 10^{-10}$ |
| $s(326) > 18.19873847$, the claimed side | verified here | decided, 30,687,576 nodes, least excess $6.2 \times 10^{-10}$ |
| $s(19) > 4.829189704185$: total mass below 19 | verified here | $19 - M = 9.9998 \times 10^{-8}$; 67 exact poses, none below 1 |
| $s(19) > 4.829189704185$: every tile captures at least 1 | author’s logs | the clean-room decision stopped at the 30-minute cap, undecided here |
| The eight `period/` rows of the sample (373, 462, 551, 640, 818, 907, 996, 1000) | author’s logs | nothing run here |
| The other 784 strict rows | author’s logs | nothing run here |
| Transfers: 17 border rows and 6 deletion rows follow from their source counts | verified here | $m \le n + (j + t)^2 - j^2$ holds at all 23 |
| `best.csv`: 817 rows, 795 `>`, one `>=`, 21 `=`; mean gain 0.045; largest 0.132 at 326 | verified here | mean 0.0452736, largest 0.1316101 at 326, least $3.5 \times 10^{-5}$ at 38 |
| `comparison.csv` is the record on `main` | verified here | equal at 761 rows, above `main`’s displayed bound at 56 (F8), below at none |
| No claimed lower bound exceeds a known upper bound | verified here | 817 rows against 2,003 upper bounds: none |
| “PASS 310 shared certificates” in about 14 minutes | read only | not run (F1) |
| “GPT-6.3 Astra did the work” | read only | three different statements (F6) |

## Scope and Order of Work

The order was fixed in
[`programs/plan.md`](../../../packing/resources/web/de-winter-1290-review-2026-12-16/programs/plan.md)
before the source was listed: custody; prose and data only; clean-room checkers written
and frozen; then the author’s programs, each read in full before it ran; controls;
findings.

The samples were fixed in the same file.
For claim A: $n = 94$, read in full, then $n = 394$ ($k = 20$) and $n = 955$ ($k = 31$).
For claim B: $n = 326$ and $n = 75$, the smallest and largest count of the class, and
every class-B count with $n \bmod 89 = 17$. That gives twelve counts: 19, 75, 106, 326,
373, 462, 551, 640, 818, 907, 996 and 1000 (17, 195, 284 and 729 are closed and not in
`best.csv`). Claim C was checked over every row.

The sample reaches five of the nine proof families of class B (`tiny`, `shifted`, `mid`,
`micro`, `period`). It reaches none of `chord` (9 rows), `core` (29), `grid` (35) or
`strict` (30).

## Custody and Licences

The source was cloned without a checkout into a new directory, and the two folders were
extracted with `git archive` into a second new directory holding nothing else.
There is no symlink and no path outside the two folders.
`s94_proof/SHA256SUMS` matches all 14 files it lists.
The digests of every file read are in
[`programs/source-pin.json`](../../../packing/resources/web/de-winter-1290-review-2026-12-16/programs/source-pin.json)
and, for what was read after the checker freeze, in `source-pin-after-freeze.json`
beside it. Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
none of the source’s files is kept here.

Two facts about the certificates:

- The three files of the $n = 94$ certificate are byte-identical in `s94_proof/` and in
  `lower_bounds_dec16/analytical/ninetyfour/`.
- `analytical/eighteen/FundedData.lean` has SHA-256
  `3b253964687e9abe2e8d7640263b278ee6fbf7f2d25acdbc24bbd7803b346470`, the digest the
  review of #1261 pinned for Vachharajani’s line data.

Licences found, none decided here: the repository and the folder carry MIT notices in
the author’s name; `FundedData.lean` is under Apache-2.0 with its notice in the folder;
the baseline data adapted from this project’s survey carry a CC BY 4.0 text; Hosono’s
interval data carry an MIT notice.
The issue states no licence.

## The Argument, Re-Derived

### Spreading a Packing Out

Let $n$ unit squares with pairwise disjoint interiors lie in $[0, L]^2$ with $L < k$,
and put $\lambda = k / L > 1$. Move each centre $c$ to $\lambda c$ and keep each
square’s size and orientation.
Write $h(v) > 0$ for a square’s half-width in direction $v$.

- **Containment.** $c_x - h(e_x) \ge 0$ gives $\lambda c_x - h(e_x) \ge 0$, and
  $c_x + h(e_x) \le L$ gives $\lambda c_x + h(e_x) \le k - (\lambda - 1) h(e_x) < k$.
  The same holds in $y$.
- **Disjoint closures.** Two convex sets with disjoint interiors have a direction $v$
  with $(c_2 - c_1) \cdot v \ge h_1(v) + h_2(v) > 0$. After the move the left side is
  multiplied by $\lambda$, so the inequality is strict and the closed squares are a
  positive distance apart.

So a packing at any side below $k$ gives $n$ pairwise disjoint *closed* unit squares in
$[0, k]^2$.

### Charging Disjoint Closed Tiles

A charge system is a finite nonnegative measure $\mu$ on the board, which may put mass
on segments and points, together with finitely many selectors of weight $w_j \ge 0$,
each with a rule saying which tiles qualify.
A tile $K$ is paid $\mu(K)$ plus the weights of the selectors it qualifies for.
If the tiles are pairwise disjoint closed sets, the measure is spent at most once, and
if no two disjoint closed tiles qualify for the same selector, the total paid is at most
$C = \mu(\text{board}) + \sum_j w_j$. If every closed unit square in the closed board is
paid at least $T$ and $C < nT$, there are fewer than $n$ tiles.
With the previous step, no packing of $n$ squares exists at any side below $k$, so
$s(n) \ge k$.

The bound is not strict, and cannot be: the argument says nothing at side $k$ itself,
where the grid less six tiles is a packing.
That is the difference from T-403, whose certificates are absolutely continuous
densities with total below $n$ in which every tile captures at least 1; those give
strict bounds by compactness and can never reach an integer side, because the $k^2$
tiles of the full grid would capture $k^2 > n$ between them.
A charge system escapes this only through mass on the grid lines, which two neighbouring
closed tiles both count.
The certificates were tested on exactly this point:

| Side | Threshold $T$ | Closed grid tiles, least payment | Open grid tiles paid below $T$ | All open grid tiles together | Total cost |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 999,960,000 | 1,000,099,292 | 100 of 100 | 37,860,869,016 | 93,989,256,576 |
| 11 | 1,000,000,000 | 1,000,444,416 | 121 of 121 | 51,185,421,784 | 114,999,519,768 |
| 12 | 999,475,000 | 1,000,966,570 | 144 of 144 | 64,404,677,896 | 137,926,833,388 |
| 13 | 999,970,000 | 1,001,461,570 | 168 of 169 | 81,945,884,564 | 162,965,845,396 |
| 20 | 999,970,000 | 1,000,000,000 | 336 of 400 | 259,894,556,136 | 393,965,861,692 |
| 31 | 999,970,000 | 1,000,000,000 | 600 of 961 | 737,528,182,892 | 954,965,887,300 |

Every closed tile of the full grid is paid at least $T$, as it must be, and the open
tiles together cost less than the total, as they must.
The open tiles that reach $T$ at sides 13, 20 and 31 are the ones wholly inside the
central patch of density 1. At side 10 no open tile is paid more than 550,910,618, about
55% of the threshold; the rest of each closed tile’s payment sits on its boundary.
This is the structure of Vachharajani’s Lean proof of $s(190) = 14$ (T-421): its
`not_packable_of_measure_cover` is the dilation step followed by this inequality, for a
measure of line segments and a central patch, with $T = 999{,}219{,}331$ and margin
304,166. That proof is checked by the Lean kernel; nothing in this folder is.
What is new here is the selector, the data for sides 10 and 11, and the reduction that
carries one finite check to twenty sides.

### The Certificate for $n = 94$

All quantities are integers in units of $10^{-9}$.

| Part | Data | Cost |
| --- | --- | ---: |
| Lines | a $101 \times 100$ table of masses on the segments of length $1/10$ at heights $i/10$, and its transpose | 92,479,884,200 |
| Points | 35 seeds at multiples of $1/20$, with their 8 symmetry images | 1,906,552 |
| Selectors | 1,116 seeds, each a weight and 12 values, with their 8 images (8,928 copies) | 1,507,465,824 |
| Total $C$ |  | 93,989,256,576 |
| $94T$, with $T = 999{,}960{,}000$ |  | 93,996,240,000 |

A **selector** is a weight and a function $q$ on directions, odd and positively
homogeneous, given at the directions $(1, z)$ and $(-z, 1)$ for six knots $z$ and
interpolated linearly in $z$ between them.
A tile $K$ qualifies when $q(v)$ lies in the projection of $K$ on $v$ for every $v$. A
point $p$ is the special case $q(v) = v \cdot p$, which qualifies exactly the tiles that
contain $p$; a general $q$ is the projection of no point.

The six lemmas of the note, as checked here:

1. **Strict gaps.** The dilation step above, stated as “dilate the packing, then shrink
   each tile back to unit side about its centre”.
   The note then turns each axis-parallel tile by an angle too small to close a gap, so
   that no tile has a horizontal edge and every slope is positive.
2. **Exclusivity.** Two disjoint compact convex sets are strictly separated by some
   direction $v$, so their projections on $v$ are disjoint intervals and $q(v)$ lies in
   at most one. No property of $q$ is used, so interpolation cannot break exclusivity; it
   matters only for deciding who qualifies.
3. **A finite test for qualifying.** Between consecutive knots both $q$ and the centre
   term are linear in $z$, and the half-width
   $\rho(z, t) = (1 + zt + \lvert z - t \rvert) / (2\sqrt{1 + t^2})$ of a tile of slope
   $t$ is linear in $z$ on each side of $z = t$. So the condition holds for every
   direction once it holds at the knots and at $z = t$. Over a box of centres and a
   slope interval $[a, b]$, the note tests each knot at the four corners of the box with
   radius $\min(\rho(z, a), \rho(z, b))$, capped at $\sqrt{1 + a^2}/2$ when the knot
   lies in $[a, b]$, and tests $z = a$ and $z = b$ with that cap.
   The proof shows the tested radius never exceeds the true half-width: on each side of
   $t = z$ the half-width has no interior minimum in $t$, and at the moving break
   $\rho(t, t) = \sqrt{1 + t^2}/2$.
4. **Coverage and clipping.** By the eight symmetries of the charge system, centres in
   $[1/2, 5]^2$ and slopes $t = \tan\theta \in [0, 1]$ suffice.
   The 10,125 roots are the $45 \times 45$ centre cells of side $1/10$ times five slope
   intervals with endpoints 0, 1/16, 1/8, 1/4, 1/2, 1. A tree may mark a box empty only
   where the wall excludes every centre in it; the clipping rule uses the monotonicity
   of the wall offset in the slope.
5. **Eight coefficients.** If each contribution on a box is at least the trilinear
   interpolation of eight numbers, one for each choice of slope end and of rail in $x$
   and $y$, then the sum is at least the least of the eight sums.
   This is a convex combination and nothing more.
6. **Chord coefficients.** The half-chord at signed distance $d$ from the centre is
   $U(d) = \min(\sigma/2 - td,\ (\sigma/2 + d)/t)$ with $\sigma = \sqrt{1 + t^2}$. Over
   a slope interval the first branch is bounded below by its secant less a curvature
   term, and the second by a tangent to $c/t$ where $c \ge 0$ and a secant where
   $c < 0$. The signed overlap of a chord with a segment is concave in the chord ends
   and in the centre, and is kept signed when the chord is empty.
   That yields the eight numbers of Lemma 5. Each direction of rounding was checked
   against the integer rules of `FORMAT.md`.

Each lemma is correct as read, and every rounding in `FORMAT.md` goes the safe way.
At zero slope the note argues by a limit: a closed tile’s measure is at least the limsup
over tilted tiles converging to it, and qualifying for a selector is a closed condition.
That step is sound, and the grid row for side 10 above confirms its conclusion at the
100 grid positions.

### The Family $12 \le k \le 31$

One measure is built for every side $k$ from Vachharajani’s side-14 line table:

- the line table is stretched by index maps that repeat one period in the middle of each
  coordinate, so side $k$ and side 15 agree on $[0, 7.5]$ from each wall;
- a patch of density 1 fills $[5.8, k - 5.8]^2$;
- each corner square of side 7.5 gets extra density $4.95 \times 10^{-4}$, costing
  111,375,000 in all;
- the orbit of the point $(1.4, 2.8)$ carries 100,000 each, costing 800,000.

With $T = 999{,}970{,}000$ the total is

$$
M(k) = 184{,}093{,}672{,}724 + 23{,}200{,}002{,}328\,(k - 14) + 10^7 (10k - 116)^2 +
111{,}375{,}000 + 800{,}000 ,
$$

and the margin $(k^2 - 6)T - M(k)$ is a concave quadratic in $k$: 28,452,276 at
$k = 14$, 22,318,308 at $k = 20$, 5,462,700 at $k = 31$. This review rebuilt the tables
from `FundedData.lean` and recomputed every mass and margin; all agree with the author’s
log, and the formula matches the direct sum at each side from 13 to 31.

The reduction, re-derived: a unit square has width at most $\sqrt2 < 1.5$ in each
coordinate, so each of its coordinate projections either stays within 7.5 of a wall,
where side $k$ and side 15 carry the same data, or lies in the periodic middle, where an
integer translation moves it into the window that side 15 also has.
Applying this to both coordinates maps every tile on side $k \ge 14$ to a tile on side
15 with at least the same payment.
Sides 12 and 13 are too short for that and are treated separately: side 13 by its own
edge statement, side 12 by a separate seam with threshold 999,475,000, 524 adjusted
rows, a second point orbit and margin 716,612. The family then needs four statements
about three fixed boards: `corner15`, `wall15`, `edge13` and `edge12`.

Those four statements are where the continuum is.
They were decided by the author’s `check.cpp` and by no program of this review (F2).

### $n = 115$

A line-only measure on side 11 with total 114,999,519,768 and threshold $10^9$, so the
margin is 480,232. No patch, no points, no selectors, and no reduction: the whole board
is checked, 12,500 roots.
The mass, symmetry and grid payments were computed here; the coverage is the author’s
program’s.

### Why $s(75) \ge 8.987$ Is Not Strict

`analytical/shifted` applies the same charge argument on a board of side
$L = 9 - 0.013$, with the mesh shortened in its two central intervals.
The dilation step moves a packing from any side *below* $L$ onto side $L$ with disjoint
closed tiles; it says nothing about a packing at side $L$ itself, whose tiles may touch.
So every side below 8.987 is excluded and 8.987 is not.
A strict bound would need either a compactness argument, which singular charges do not
support, or a certificate at a slightly larger side.
The author states this correctly, in the table and in `LIMITS.md`.

At $k = 9$ the family of claim A would give $s(75) = 9$. The folder does not claim it;
the gap that remains at 75 is $9 - 8.987 = 0.013$, the tightest in the table.

### Class B and Its Transfers

As the folder describes them, the other class-B certificates are area certificates in
the form of T-403: an absolutely continuous nonnegative density with total mass below
the count, in which every unit square of the board captures at least 1, which gives a
strict bound by compactness.
The families differ in how the density is stored and how the whole board is reduced to a
finite check: whole grids at their own side (`tiny`, `mid`, `micro`, `grid`), a grid
placed in a slightly larger board with an “extra strip” check, periodic extension of a
finite grid with joins and a reduced central density (`period`, `core`), half-integer
constructions on Karakuş’s mesh (`strict`), and a chord inequality (`chord`). This
review read the notes for the first three and none of the programs.

One certificate can serve several counts.
With $j = \lfloor \sqrt n \rfloor$ and $t$ added borders, a source exclusion of $m$
squares at side $L + t$ gives an exclusion of $n$ squares at side $L$ whenever
$m \le n + (j + t)^2 - j^2$: a packing of $n$ at side $L$ extends by $t$ layers of
axis-parallel squares to a packing of $n + (j + t)^2 - j^2$ at side $L + t$, since
$L \ge j$. This is the transfer re-derived in the
[review of #1222](review-2026-12-13-de-winter-1222-derived-lower.md).
In `best.csv`, 794 rows use a certificate for their own count, 17 use borders and 6 use
deletion alone ($t = 0$); the inequality holds at all 23.

## What This Review Decided With Its Own Programs

### The $n = 94$ Certificate, Clean Room

`r1290_s94_check.cpp` is C++17 with 128-bit integers and no floating point, written from
`NOTE.tex` and `FORMAT.md`. It checks the claim file, the symmetry and nonnegativity of
the lines, the layer decomposition of every row, the points, the eight images of every
selector, the budget, the presence and order of all 10,125 roots, the grammar of every
tree, and at every leaf the bound of point credit, line payment and selector fees
against $T$.

| Quantity | Value |
| --- | ---: |
| Roots | 10,125 |
| Paid leaves | 1,721,293 |
| Empty markers | 1,219 |
| Nodes | 3,418,699 |
| Greatest depth | 45 |
| Leaves that need selector credit | 1,576,884 |
| Least leaf slack | 0 |
| CPU time | 94 s |

The leaf, empty-marker, node and depth counts equal the diagnostics the author’s checker
prints. The three worked examples of `FORMAT.md` reproduce to the unit.

### Are the Leaf Bounds True?

A checker that implements the stated rules faithfully proves nothing if a rule is wrong.
`r1290_s94_probe.py` therefore evaluates the charge system directly from its definition
at single poses, in exact rational arithmetic for lines and points and with exact
selector tests wherever the floating margin is below $10^{-7}$. Its images of the
selectors are built independently of the checker’s.

- **Inside leaves.** 36 roots were traced, 4,979 leaves, six poses in each: 29,874
  poses. At every one the true payment is at least the certified bound.
  The least excess is 43 units, at a pose with slope $1.2 \times 10^{-10}$ in the corner
  cell.
- **Adversarial search.** 150,000 random poses and 2,999 refinement steps found none
  paid less than $T$. The least payment found is $T + 139{,}322$, and the exact
  re-evaluation at that pose gives the same floor.

The search measures; it decides nothing.

### The Family, $n = 115$ and $n = 75$

`r1290_k6_probe.py` rebuilds the side-$k$ tables from `FundedData.lean` for $k = 12$ to
31, checks symmetry, nonnegativity, periodicity of the middle zone, every mass and
margin, and the formula for $M(k)$. For $k = 12$, 13, 20 and 31 it also evaluates the
whole measure at 60,000 random poses with refinement: none is paid less than $T$, and
the least found is $T + 562{,}692$ at 12, $T + 589{,}749$ at 13, and $T + 30{,}000$ at
20 and 31, which is a tile wholly inside the patch.
It was written before the author’s `verify.py` and `check.cpp` of that folder were
opened.

`r1290_s115_mass.py` and `r1290_shifted_accounting.py` recompute the totals and budgets
at 115, 75 and 114. They were written after reading the author’s programs, so they are
second implementations and not blind ones.

### Three Area Certificates of Class B

The area certificates of this folder use the grid and field formats of #1246. The clean
room written for that review reads them unchanged: `r1246_exact.py` checks the premises
in exact rational arithmetic, and `r1246_decide_core_v2.c` decides by integer branch and
bound that every unit square of the board captures at least 1. Both were written blind
to the author’s programs.
`r1290_grid_cleanroom.py` is the adapter.

| Certificate | Board side | $n - M$ | Decision | Nodes | Least excess | Wall time |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| `G106_10.588294` | 10.588294, its own | $1.39 \times 10^{-7}$ | decided | 10,987,172 | $7.3 \times 10^{-10}$ | 176 s |
| `G106_10.588294` | 10.58833855, as claimed | $1.39 \times 10^{-7}$ | decided | 10,896,696 | $1.3 \times 10^{-9}$ | 645 s |
| `G326_18.198655` | 18.198655, its own | $1.11 \times 10^{-7}$ | decided | 30,616,452 | $1.6 \times 10^{-10}$ | 524 s |
| `G326_18.198655` | 18.19873847, as claimed | $1.11 \times 10^{-7}$ | decided | 30,687,576 | $6.2 \times 10^{-10}$ | 1,043 s |
| `19_4.829189704185` | 4.829189704185 | $1.0 \times 10^{-7}$ | undecided at the cap |  |  | 1,800 s |

The claimed sides at 106 and 326 exceed the sides of their grid files by
$4.455 \times 10^{-5}$ and $8.347 \times 10^{-5}$. The source reaches them by an “extra
strip” check keyed to the grid’s digest.
The clean room does not use that step: it places the unchanged density, zero outside its
frame, concentric in the larger board and decides the whole board again.
Every pose of the smaller board is a pose of the larger, so the second decision contains
the first. At the claimed sides the axis-parallel corner tile captures 1.0000754 at 106
and 1.0001345 at 326, which is how close to its limit each side was pushed.

So the largest gain of the issue, 0.1316 at $n = 326$, is decided here independently.
At $n = 19$ the decision ran on one worker for 30 minutes without finishing, which says
nothing either way about the certificate.

### The Tables

`r1290_tables.py` reads both tables, the case files of `main` for $n \le 324$, the
assembled general lower bounds for $325 \le n \le 1000$
(`devtools.assemble_n1024_lower_bounds`), the published manifest of the
`corpus/n-325-1024/witnesses/v1` partition (749,613 bytes, SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, 700 entries) and the
beyond-horizon claims of `source-coverage.yaml`.

- **`best.csv`.** 817 rows, sorted, distinct.
  795 `>`, one `>=` (75, side 8987/1000), 21 `=`, which are the 21 family counts with
  side $k$. The gain is the side minus the comparison value on every row.
  Mean gain 0.0452736, largest 0.1316101 at 326, least $3.54 \times 10^{-5}$ at 38. 219
  counts are at most 324 and 598 are above.
- **`comparison.csv`.** 1,000 rows: 140 closed, 43 reported closed, 817 open, the open
  rows being exactly those of `best.csv`. Sources: T-180 at 542 rows, T-403 at 218,
  T-395 at 56, T-422 at one.
- **Against `main`.** Every claimed count is open on `main`, and no count open on `main`
  up to 1000 is missing.
  The comparison value equals `main`’s best lower bound at 237 rows and agrees to the 12
  places `main` displays at 524 more.
  At the 56 T-395 rows it is *above* what `main` displays, by 0.0058 (990) to 0.0847
  (337), and below at none (F8). Every claim exceeds `main`’s best lower bound.

### The Contradiction Check

Each of the 817 claimed lower bounds was compared with every upper bound `main` holds at
its count: the verified and reported upper lanes of the case files up to 324; above
that, the trivial grid, the published witness manifest and the beyond-horizon claims.
That is 2,003 comparisons.

**No claimed lower bound exceeds an upper bound.** A claim equals an upper bound at
exactly the 21 exact values and nowhere else.
The tightest gaps:

| Range | Count | Gap between the best upper bound and the claim |
| --- | ---: | ---: |
| $n \le 324$ | 75 | 0.0130 |
|  | 218 | 0.0316 |
|  | 249 | 0.0334 |
|  | 58 | 0.0357 |
|  | 317 | 0.0405 |
| $n \ge 325$ | 954 | 0.0170 |
|  | 893 | 0.0178 |
|  | 834 | 0.0186 |
|  | 777 | 0.0196 |
|  | 722 | 0.0206 |

The five tightest above 324 are all $k^2 - 7$ for $k = 27$ to 31, one count below an
exact value of claim A, where the upper bound is the integer $k$. Both self-tests pass:
a synthetic row $10^{-9}$ above an upper bound is flagged, and so is a comparison value
lowered by $10^{-6}$.

## The Replays

Each program below was read in full before it ran, C++ included.
Each ran from the extracted copy under `env -i` with `PATH=/usr/bin:/bin`, in a network
namespace with no interface (`unshare -n`), under `python -I -B`, with a 30-minute cap.
None reads the network or writes outside a temporary directory.

| Program | Output | Wall time |
| --- | --- | ---: |
| `s94_proof/check.py --jobs 4` | `PASS s(94) = 10 \| 10125 roots \| margin 6983424` | 552 s on a shared host |
| `eleven/verify.py` | `PASS 115 roots 12500 nodes 1381791 depth 34`; `PASS s(115) = 11` | 12 s |
| `analytical/eighteen/verify.py` | `corner15` 21,125 roots, `wall15` 3,375, `edge13` 1,755, `edge12` 5,880; `PASS positive_tilt_roots 32135`; `PASS s(k^2 - 6) = k for every integer 12 <= k <= 31` | 44 s |
| `analytical/shifted/verify.py 75` | `PASS 75 margin 1505084 roots 14812 nodes 4553036 depth 39` | 45 s |
| `s94_proof/tests/run_tests.py` | `PASS 12 rejection tests` | 6 s |

The output of `analytical/eighteen/verify.py` equals the folder’s `replay.txt` line for
line apart from the CPU seconds.
So every one of the 21 exact values and the bound at 75 has passed its author’s program
on this machine. No other program of the folder was run.

## Source Code Audit

Read in full: `s94_proof/check.py` and `tests/run_tests.py`;
`analytical/eighteen/verify.py` and `check.cpp`; `eleven/verify.py` and `check.cpp` (as
a diff against the previous file, from which it is cut down);
`analytical/shifted/verify.py` and `cover.cpp`. That is the two programs of `s94_proof`
and six of the folder’s 124 program files, 55 of its 688 kilobytes of code.

- **`check.py`** matches `FORMAT.md`. It raises on failure instead of asserting, so it
  cannot be silenced by `-O`. Its greedy subset choice and its prefix-bitset selector
  test are equivalent to the direct forms the clean room uses.
  It drops selector copies whose axial values leave $[-1, 6]$ and applies the rail-order
  rule to a retained band even when the other is empty; both only lower the credit.
  It opens no socket and writes nothing.
- **`check.cpp` (sides 15, 13, 12)** refuses to compile without assertions, uses 64-bit
  and 128-bit integers throughout, and takes one square root in floating point which it
  then corrects by integer comparison.
  Its line bound is the chord rule of the $n = 94$ format, which was checked by hand.
  Its patch integration (`marginal` and `patch`, 105 lines) has no counterpart in that
  format and was read for what it executes, not re-derived.
- **`cover.cpp` (side 8.987)** is the same line code on the shortened mesh with the
  selector tests added.
  Its point credit asks all four corners of a centre cell to lie within $1/2$ of the
  point, which is safe because a tile contains the disc of radius $1/2$ about its
  centre.
- **The drivers** assert symmetry, totals and digests before compiling, exit under
  `python -O`, and compile with `-O3` and no fast-math flag.

## Controls

The controls were fixed in
[`programs/controls-plan.json`](../../../packing/resources/web/de-winter-1290-review-2026-12-16/programs/controls-plan.json)
before the source was read.

| Control | Result |
| --- | --- |
| K0, self-tests on synthetic data | the chord formula integrates to area 1 to $3 \times 10^{-11}$; a point-like selector equals containment on 2,000 exact cases |
| K1, K2, table self-tests | both mutants flagged |
| K3, family arithmetic | 22 counts, 21 new, the list of the issue matches |
| K4, exact premises | hold at every certificate read |
| K5, mutants | 10 of 10 refused; see below |
| K6, pose probes | no pose below the threshold at any certificate probed |
| K7, custody | recorded |
| K8, grid consistency | the table under [Charging Disjoint Closed Tiles](#charging-disjoint-closed-tiles) |
| K9, transfers | 23 of 23 derivable |

The K5 mutants, each refused by the checker that accepted the original:

| Checker | Line masses scaled by 99/100 | Demand raised |
| --- | --- | --- |
| Clean room, $n = 94$ | refused, short by 9,934,917 | threshold $10^9$: refused, short by 15,628 |
| Author’s `check.py`, $n = 94$ | refused, short by 9,934,917 | threshold $10^9$: refused, short by 15,628 |
| Author’s `check.cpp`, $k \ge 12$ | refused | thresholds raised by $2 \times 10^6$: refused |
| Author’s `check.cpp`, $n = 115$ | refused | threshold raised by $2 \times 10^6$: refused |
| Author’s `cover.cpp`, $n = 75$ | refused at coverage | board lengthened to 8.992: refused at the budget, margin $-62{,}915{,}132$ |

The plan’s second mutant was “the board side raised”.
A certificate on an integer board has no side to raise, so the threshold was raised
instead; at 75 the side itself was.
The author’s own twelve rejection tests for `check.py` also pass, one of them by a
shortfall of a single unit.

## Trust Boundaries

- **$n = 94$** rests on the six lemmas as one reviewer read them, on a clean-room
  program and the author’s agreeing over 1.7 million leaves, and on sampled exact poses.
  It does not rest on any single program.
  There is no formal proof.
- **The other 20 exact values** rest on the same dilation and budget arguments, on mass
  arithmetic computed twice, on a reduction re-derived by hand, and on one C++ program
  by the author for the tilted-pose inequalities.
  The folder’s `LIMITS.md` says its secondary implementations “share data and some
  arguments”; none was read or run here.
- **Class B** rests on the author’s programs and logs, except where the table under
  [Claims by Status](#claims-by-status) says otherwise.
- **The comparison** is with `main` at the two commits named above and with the
  partition manifest pinned there.
  A bound registered later is not in it.

## Findings

Severity grades what a finding means for registration: *blocking*, *major*, *minor* or
*note*. None is blocking.

- **F1, major: class B is almost entirely unverified here.** Of the 795 strict rows, two
  were decided here by an independent program, both sound, and a third had its premises
  checked. The other 792 stand on the folder’s logs, as does the coverage at 19. The
  folder’s full replay, by its own record 58.4 CPU-minutes, was not run, because the
  rule of this lane is to run nothing unread and the replay draws on 124 program files.
  This is a limit of the review and not a defect found in the submission.
- **F2, major: twenty exact values rest on one program for their geometry.** For
  $n = 115$ and for $k = 12$ to 31, the statement that every tilted tile is paid at
  least $T$ was decided only by the author’s `check.cpp`. This review read it, replayed
  it, and probed the measures of four sides at 240,000 poses without finding a
  counterexample, but wrote no second implementation of it.
  Only $n = 94$ has one.
- **F3, note: the selector lemma is new and carries much of the weight.** 1,576,884 of
  the 1,721,293 leaves at $n = 94$ fall short without selector credit, and the bound at
  75 uses the same device.
  The lemma is short and correct as read.
  It deserves a second reader or a formal statement before 21 exact values are built on
  the method’s family.
- **F4, note: the certificates have no slack.** The least leaf slack at $n = 94$ is 0,
  the author’s log for $k \ge 12$ reports a least bound equal to the threshold, and one
  of the author’s rejection tests fails by one unit.
  The arithmetic is exact, so this is not an error, but a single rounding taken the
  wrong way anywhere in the rules would be material.
  The rounding directions of `FORMAT.md` were each checked for that reason.
- **F5, minor: the issue does not pin what it asks to be checked.** It links
  `tree/main`, states no commit and no digest, and ends with “is in #NUMBER”, a
  placeholder. The comment of 12:17:32Z names the folder and again links `tree/main`. The
  commit pinned here was the head throughout the review.
- **F6, minor: three statements of which system did the work.** The issue and the note
  say GPT-6.3 Astra; the folder’s README says OpenAI ChatGPT and Codex; both commits
  carry a `Co-Authored-By: Claude Opus 5.5` trailer.
- **F7, minor: the folder’s README is stale on one point.** It says the proofs “have not
  received external review, been submitted to the project or been verified in a proof
  assistant”. The second is no longer true.
- **F8, note: the baseline is stronger than `main` displays at 56 counts.** There the
  comparison value is Karakuş’s T-395 bound carried down by deletion, which `main`’s
  assembled supplement does not show.
  The stated gains at those counts are therefore smaller than the gain over `main`’s
  displayed bound, by 0.0058 to 0.0847. Nothing is overstated.
- **F9, note: two open reports overlap.** #1287 asks for $s(19) > 4.883$, above this
  folder’s 4.829189704185 at 19; #1286 asks for $s(38) > 6.580002039$, below this
  folder’s 6.58003657788 at 38. Neither is on the register, so neither is in the
  comparison.
- **F10, note: the family does not stop at 31 for a mathematical reason.** By the same
  formula the margin is 3,570,372 at $k = 32$ and 1,618,044 at $k = 33$, and first
  negative at $k = 34$. The reduction does not depend on $k$ for $k \ge 14$. The claim
  stops at 31 because the tables stop at 1000.
- **F11, note: the sample misses four proof families.** `chord`, `core`, `grid` and
  `strict`, 103 rows, were reached by no sampled count.

## Things That Did Not Go to Plan

1. **A probe bug, fixed after the checker freeze.** The pose search in
   `r1290_s94_probe.py` re-evaluated its worst pose exactly after rounding the slope to
   a denominator of $10^6$, which moved the tile outside the board and reported a
   payment below $T$. The fix rounds to $10^{12}$ and clamps the centre to the exact
   half-span. The frozen digest of that file is the version before the fix; the findings
   freeze binds the version after.
   The checker itself was not changed.
2. **Five programs were written after the checker freeze.** `r1290_k6_probe.py` was
   written before the author’s programs for $k \ge 12$ were opened.
   `r1290_s115_mass.py` and `r1290_shifted_accounting.py` were written after reading the
   author’s, as second implementations.
   `r1290_grid_cleanroom.py` is an adapter over the clean room of the #1246 review.
   `r1290_controls.py` drives the mutants.
3. **The replays went past the frozen sample.** The plan named 94, 394 and 955. One
   program covers all of $k = 12$ to 31 and another covers 115, so all 21 exact values
   were replayed.
4. **“Board side raised” became “threshold raised”** on integer boards, as explained
   under [Controls](#controls).
5. **`main` moved during the review**, by the intake entry for this issue and the review
   of #1287. The branch was merged with it and the table checks were run again, with the
   same result.
6. **The folder’s full replay was not run** (F1).
7. **One computation hit the 30-minute cap.** The clean-room decision at $n = 19$ is
   recorded undecided.
8. **The review text was drafted while the last clean-room decisions ran.** It was
   committed after the findings freeze.
9. **A comment arrived during the review.** It was read before the freeze and is kept in
   `programs/issue-1290-comments.json`. Its statements that this review checked hold:
   the three charge files are byte-identical in the two folders, `check.py` prints the
   stated line, and the twelve rejection tests pass with a least shortfall of 1.

## Questions for the Owner

This review decides none of these.

1. **How 817 bounds would be recorded.** One entry over many counts, as T-403; an entry
   per exact value or one for the family; a split by proof family or by range.
2. **The evidence class of each tier.** $n = 94$ has a hand-checked reduction, two
   agreeing implementations of the finite check and no formal proof.
   Twenty exact values have one author’s program for their geometry.
   Class B has the author’s logs.
3. **Whether more is required before any registration,** and who does it: a second
   implementation of the tilted-pose check for $k \ge 11$; a formal proof of the
   selector lemma or of the whole $n = 94$ argument; a full replay of class B, which
   needs its programs read first.
4. **Credit.** The author; the upstream authors the folder names (Vachharajani for the
   line data behind the exact values, which by the comment includes the starting point
   at $n = 94$, and for the suggestion to extend periodic sections, Karakuş, Hosono,
   Gold14526, and the notices carried from #1246); and how the three statements about
   the AI system are disclosed (F6).
5. **Licence and retention.** MIT for the folder, Apache-2.0 for the line data, CC BY
   4.0 for the adapted survey data, and whether any of a 28 MB folder is retained.
6. **Whether `s94_proof` is a report of its own.** The issue treats it as one that was
   not filed.
7. **The non-strict bound at 75.** Lower-bound entries of this kind have been strict.
8. **Counts above 324.** 598 of the 817 rows have no case file; their lower bounds on
   `main` come from the assembled general theorems.
9. **The 56 counts of F8,** where the author’s baseline exceeds what `main` displays.
10. **The 21 case pages,** eight of which (94, 115, 138, 163, 219, 250, 283, 318) are
    case files that an exact value would close.
11. **Significance and kind,** and the order against the open reports of F9.

## Questions for the Author

1. At which commit should the two folders be read?
   The issue and the comment both link `tree/main`.
2. Which system did the work: GPT-6.3 Astra, ChatGPT and Codex, or the one named in the
   commit trailers?
3. Is there an implementation of the tilted-pose inequalities for $n = 115$ and for
   sides 15, 13 and 12 that shares no code with `analytical/eighteen/check.cpp`? The
   folder’s `secondary/` was not read here; how much does it share?
4. Is there a formal statement of the selector lemma, or a plan for one?
5. Do you claim $s(1018) = 32$ and $s(1083) = 33$? The margins are positive (F10).
6. Is 8.987 at $n = 75$ the limit of the method or of the search, and is $s(75) = 9$
   expected?
7. Which programs does `verify.py --replay best --fast` execute?
   A list would let a reviewer read exactly those before running it.

## Verdict

- **Claim A at $n = 94$:** proved in the text and computationally verified here.
  The reduction was re-derived, the finite check was decided by an independent program,
  and no defect was found.
  What remains is that the reduction is a reading and not a formal proof.
- **Claim A at the other 20 counts:** the reduction is proved in the text and the mass
  arithmetic is verified here; the geometry is verified by the author’s program only,
  replayed here. No defect was found.
- **Claim B at $n = 75$:** the budget is verified here and the coverage by the author’s
  program only, replayed here.
  The bound is correctly stated as non-strict.
- **Claim B elsewhere:** $s(106) > 10.58833855$ and $s(326) > 18.19873847$ are
  computationally verified here.
  At $n = 19$ the premises are verified here and the coverage is the author’s. The
  remaining rows are asserted with the author’s logs.
  No contradiction with any upper bound on `main` exists at any row.
- **Claim C:** verified here over every row.

## What Was Not Checked

- **The folder’s full replay.** `verify.py --replay best --fast --jobs 8` is recorded by
  the folder at 58.4 CPU-minutes for 310 proof jobs.
  It was not run. Running it under this lane’s rule needs the programs it executes read
  first: at most 118 further files, about 630 kilobytes.
  The exact-values subset (“choice 4”) was covered instead by the three replays above.
- **Nine of the twelve sampled class-B rows.** The eight `period` rows were not
  replayed, and the coverage at 19 was not decided.
- **The families `chord`, `core`, `grid` and `strict`** (F11).
- **The patch integration of `check.cpp`**, which was read and not re-derived.
- **The folder’s `secondary/` implementations, `audits/`, the Windows driver and the
  `above1000/` folder of the repository.**
- **Formal verification.** Nothing here was checked in a proof assistant.
- **Priority.** Whether any of these values or bounds was published earlier elsewhere
  was not searched.
- **A commit to the source after `9547af042c557afe7f5e7bd24967bef62097a892`** or a
  comment on the issue after the findings freeze.

## Cost Summary

The lane worked inside its four-hour box, from 11:17 UTC. On a shared four-core host,
CPU time is bounded above by wall time times workers: under four CPU-hours in all,
against a cap of 40. One computation reached the 30-minute cap.

| Computation | Workers | Wall time |
| --- | ---: | ---: |
| Clean-room check of the $n = 94$ certificate, four parts | 4 | 140 s each, 94 CPU-s in all |
| Leaf poses, grid payments and two pose searches at $n = 94$ | 1 | about 10 min |
| Totals and pose probes for $k = 12$ to 31 | 1 | 25 s |
| Table and contradiction checks, twice | 1 | 4 s each |
| The author’s `check.py` | 4 | 552 s |
| The author’s three other programs | 1 | 101 s |
| Ten mutants and the author’s rejection tests | 2 | under 1 min |
| Clean-room decisions at 106 and 326, four runs | 3 | 176 s, 645 s, 524 s, 1,043 s |
| Clean-room decision at 19 | 1 | 1,800 s, stopped at the cap |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files; an
import lane can reuse the receipts and the digests in `programs/source-pin.json`. The
owner questions are with bead `think-0dwa`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
