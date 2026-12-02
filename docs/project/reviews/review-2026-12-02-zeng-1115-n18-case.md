# zengxiaohan66-ui’s 18-Square Case Exclusion (#1115): Stage 4 Mathematical Review

**Date:** 2026-12-02 UTC. **Subject:** the conditional claim of issue
[#1115](https://github.com/jlevy/squares/issues/1115) by zengxiaohan66-ui, proved in
`proof.md` of
[zengxiaohan66-ui/square-packing-18-case-exclusion](https://github.com/zengxiaohan66-ui/square-packing-18-case-exclusion/tree/096d5e4aa92c365dabb3c4efbfbc0aa8972573b6)
at the commit the issue pins, `096d5e4a` (v0.2): if a square of side $L$ holds 18 unit
squares with pairwise disjoint interiors, 16 of them parallel to the container and each
of the other two of reduced tilt in $[36°, 45°]$, then $L \ge 603/125 = 4.824$. It is a
statement about one family of packings, not a bound on $s(18)$.

**Reviewed at:** `main` at `172a4c4e68` (the merge of #1118) and the pin above.

**Reviewer:** Claude (Anthropic), an AI reviewer at the strongest tier
(`tbd-strong-max`) and maximum reasoning, the blind stage 4 review lane r1115 of the
intake pass of 2 December 2026 (bead `think-8blv`), prompted separately from the import
lane and sharing none of its context beyond the brief and the committed record.
It read the source as data, wrote and froze its own programs before opening the source’s
checker, and keeps them with their receipts in
[`packing/resources/web/zeng-n18-1115-review-2026-12-02/`](../../../packing/resources/web/zeng-n18-1115-review-2026-12-02/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate),
“The review”.

## Summary for the Author

**Verdict: proved.** Every step of `proof.md` was re-derived here and holds, with no
assumption beyond the statement’s: no general position, no equal tilts, no restriction
on contact. No gap was found, and a search for a counterexample found none.

- **The argument is complete.** The labelling of the 16 parallel squares by the marks
  $(aL/5, bL/5)$, the offsets $p_{ij}, q_{ij} \in [0, d]$ and their monotonicity, the 16
  always-covered regions, the inscribed diamond of radius $0.618$, the nine gaps, the
  four neighbour inequalities, the 43 pairs of gaps removed (9 by overlap of the two
  diamonds, 34 by order) and the forced overlap of squares $(1,1)$ and $(2,2)$ for the
  last two: each follows as written.
  The two sentences that carry the most, “Reflecting gives the other three neighbor
  inequalities” and “Exchanging the axes gives the condition”, are correct; this review
  writes them out ([The Argument, Re-Derived](#the-argument-re-derived)).
- **Every number checks, exactly.** The twelve inequalities this review counts in the
  proof hold on $4.82 \le L < 4.824$; three of them, all equivalent to $3d < 4r$, reach
  equality exactly at $L = 603/125$, which is where your threshold comes from.
- **Each lemma was tested from its statement.** On exact grids of 0.8 million diamond
  centres and 5.9 million neighbour positions per square, the nine-gap lemma and the
  four neighbour inequalities have no exception; each test finds exceptions when the
  side is raised to $4.83$, so the tests can fail.
- **The reduced problem was solved another way.** A mixed-integer program for 16
  parallel squares and two diamonds of radius $0.618$, which takes from your proof only
  the labelling, returns a least side of $4 + 4r/3$ to the solver’s tolerance: your case
  analysis misses no placement, and your bound is the exact optimum of the problem you
  reduce to. (Which runs to make was chosen after that program was frozen; T9 below says
  how.)
- **No counterexample.** A search by successive linear programs, from 8,880 starts,
  found no packing of the family below $603/125$. The least side it reached is
  $4.9066926078$, with both tilts at exactly $36°$, from 1,818 of those starts; that
  agrees to twelve digits with $4 + 2/(2\cos 36° + \sin 36°)$. A rational packing of the
  family at side $4.9066937$ passes this review’s exact checker, so the family’s least
  side lies between your $4.824$ and $4.90670$. The search is local, so this is evidence
  and not proof ([The Counterexample Search](#the-counterexample-search)).
- **Your checker passes here and is what you say it is.** `verify.py` printed its two
  `PASS` lines under CPython 3.14.7, matching `replay.txt`. It checks eight of the
  inequalities and the pair enumeration; it does not check the geometry, as your README
  says. All twelve mutations this review ran with assertions on were refused.

The findings are notes and one minor point: the checks vanish under `python -O` (F1);
two inequalities of the proof are not in the checker (F2); the proof gives more than the
statement, a bound $4 + 2/(3\cos\theta_0)$ for every least tilt $\theta_0$, sharp at 45°
(F3); the family’s least side appears to be near $4.9067$, so the claim has room (F4);
the family is a set of measure zero among packings (F5); and the licence (F6). Questions
are at the end.

## Scope

**Read before the plan was frozen** (05:49:11Z): the lane’s brief and environment notes;
`result-import.md` stage 4; the request entry for #1115 on `main` and the triage bead
`think-omud`, which hold no verdict; the issue’s body through the REST API (retained as
`programs/issue-1115.json`; its one comment was not read); and, for form, the
[review of #1050](review-2026-11-20-mira-1050-n18.md).
The brief states the claim, the pin, that the record’s best known side at 18 is
$(7+\sqrt7)/2$, and that the triage found `verify.py` does not check the geometry.

**Frozen before any file of the source was opened** (06:00:51Z): the search
`r1115_search.py` with its driver, and the exact checker `r1115_exact.py`. Before that
freeze the search had run on synthetic inputs, on this repository’s two 18-square
packings (`W-known-best-n018` and the retained `six-tilt18.json` of #1050, both named in
the plan as starts), and once for 90 seconds on the family itself, which returned
$4.9067$.

**Read next:** the source’s file list and `SHA256SUMS`, printed when it was cloned
(06:01Z), then its `README.md`, `proof.md`, `proof.pdf` (which agrees with `proof.md`
sentence for sentence and formula for formula) and the figure.
From the proof’s statements the lemma tests and the reduced-problem solver were written
and frozen (06:13:46Z).

**Read after that freeze:** `verify.py` and `replay.txt`.

**Seen before the findings were frozen,** besides the above: the register’s rows T-035
and T-036 on `main`, opened to see whether the record holds any restricted-family
statement; they bear on the owner’s question only.

**Not read before the findings were frozen:** the case record at 18
(`packing/frontier/n-018.md`), the import lane’s work, and the issue’s comment.
No earlier review of this result exists.

## The Claim

|  | #1115 |
| --- | --- |
| Statement | 18 unit squares with pairwise disjoint interiors in a square of side $L$, 16 parallel to it and two of reduced tilt in $[36°, 45°]$, force $L \ge 603/125 = 4.824$ |
| Reduced tilt | the least angle between an edge direction of the square and one of the container, in $[0°, 45°]$; the two may differ and may turn either way |
| Contact | allowed, between squares and with the walls |
| What it is not | a bound on $s(18)$, or a statement about packings with another number of tilted squares or a tilt below $36°$ |
| Proof | `proof.md`, 101 lines: the point method on a $4 \times 4$ array of marks, then a hand case analysis |
| Checker | `verify.py`, 48 lines, standard library: eight affine inequalities at the two ends of $0.82 \le d \le 0.824$ and an enumeration of 45 pairs |
| AI assistance, as stated | “a language model contributing to the proof and arithmetic checker” |

The claim has content only for $\sqrt{18} \le L < 603/125$, since area alone refuses 18
squares below $\sqrt{18}$.

## What the Claim Excludes

Neither exact packing the record holds at side $H = (7+\sqrt7)/2 = 4.8228756555\ldots$
lies in the family, and by the claim none could.

| Packing | Parallel | Tilted | Reduced tilts |
| --- | ---: | ---: | --- |
| `W-known-best-n018`, the record’s witness | 10 | 8 | all $24.2951889°$ |
| `six-tilt18.json`, the construction of #1050 | 12 | 6 | all $24.2951889°$ |
| The family of #1115 | 16 | 2 | each in $[36°, 45°]$ |

Both were read by this review’s search and reproduce their side $H$ with no violation
(control K2). The tilt of both is $\arctan\bigl((\sqrt7 - 1)/(\sqrt7 + 1)\bigr)$, which
is below $36°$, and neither has 16 parallel squares.
So the claim excludes no known packing; it says that a packing of the stated shape
cannot match or beat $H$, with $603/125 - H = 0.00112$ to spare.

## The Argument, Re-Derived

Write $d = L - 4$, $r = 618/1000$, $h = d - r$, $k = (1-d)/2$, and suppose
$4.82 \le L < 4.824$, so $0.82 \le d < 0.824$, $0.202 \le h < 0.206$ and
$0.088 < k \le 0.09$. Each step below gives what the proof says, why it holds, and what
it uses.

**Step 0, the range** (`proof.md` line 17). A packing in a smaller square sits in a
square of side $4.82$, and the family is unchanged, so $L \ge 4.82$ may be assumed.
The constants in fact work for $4.618 < L < 4.824$; the lower end is where $h > 0$.

**Step 1, the marks** (line 27). The marks are $(aL/5, bL/5)$, $a, b \in \{1,2,3,4\}$.
For $[t, t+1] \subset [0, L]$: if $t < L/5$ then $t < L/5 < 1 \le t + 1$; otherwise the
first mark above $t$ is at most $t + L/5 < t + 1 \le L$, so it is one of the four.
Every parallel unit square in the container therefore has a mark in its *interior*. Uses
only $L < 5$.

**Step 2, the labelling** (lines 27 to 29). Interiors are disjoint, so no mark is
interior to two squares; 16 squares and 16 marks give a bijection.
The four squares of row $j$ all have the height $(j+1)L/5$ strictly inside their
vertical extent, so their horizontal extents have disjoint interiors, and since each
holds its own mark’s abscissa strictly inside, they come in the marks’ order.
The tilted squares play no part here, and no mark can lie in one.

**Step 3, the offsets** (line 35). Square $(i, j)$ spans $[i + p_{ij}, i + 1 + p_{ij}]$
horizontally. Order and disjointness give $p_{ij} \le p_{i+1,j}$; the walls give
$p_{0j} \ge 0$ and $p_{3j} \le d$. Likewise $q_{ij}$ in $j$. Hence every square $(i, j)$
contains $[i + d, i + 1] \times [j + d, j + 1]$, a square of half-width $k$ centred at
$(B_i, B_j)$, $B_i = i + (1+d)/2$. Uses $d < 1$.

**Step 4, the diamond** (line 45). A unit square of reduced tilt $\theta \in [36°, 45°]$
has an edge direction at angle $\theta$ to an axis, in one sense or the other.
The point $(r, 0)$ relative to its centre has body-axis projections $r\cos\theta$ and
$r\sin\theta$ in absolute value, the larger being
$r\cos\theta \le r\cos 36° = r(1+\sqrt5)/4$, and $r(1+\sqrt5)/4 \le 1/2$ is
$5r^2 \le (2-r)^2$, true for $r = 0.618$ (margin $2.7 \times 10^{-5}$). The same for the
other three vertices, and convexity gives the diamond
$\lvert X - x \rvert + \lvert Y - y \rvert \le r$ inside the square.
From here on the proof uses only the two diamonds, their being inside the container and
their interiors being disjoint from each other and from the parallel squares.
The tilts need not be equal; a tilt down to $\arccos(1/(2r)) = 35.996°$ would do.

**Step 5, the nine gaps** (lines 47 to 61). Let $\rho_x = \min_i \lvert x - B_i \rvert$
and $\rho_y$ likewise.

- $\rho_x \le 1/2$: between centre lines by their unit spacing; outside them because the
  diamond is in the container, $x \in [r, L - r]$, and
  $B_0 - r = L - r - B_3 = (1+d)/2 - r \le 0.294$.
- The open diamond misses the open covered region nearest in both coordinates, so the
  sum-distance from its centre to that region, $(\rho_x - k)_+ + (\rho_y - k)_+$, is at
  least $r$. (If it were less, a point of the closed region would lie in the open
  diamond, and then so would a point of its interior, since $k > 0$.)
- Each term is at most $1/2 - k = d/2 < r$, so both are positive, and
  $\rho_x + \rho_y \ge r + 2k = 1 - h$; with $\rho \le 1/2$, each is at least $1/2 - h$.
- Outside the extreme lines $\rho_x \le (1+d)/2 - r$, which is less than $1/2 - h$
  exactly when $3d < 4r$. So $B_0 < x < B_3$, and the same for $y$.
- Between $B_i$ and $B_{i+1}$ write $x = i + 1 + d/2 + u$, so
  $\rho_x = 1/2 - \lvert u \rvert$; then $\lvert u \rvert + \lvert v \rvert \le h$.

This covers every position of a diamond in the container: against a wall, in a corner,
between two squares of a row.
Nothing is taken from a picture.
It uses the wall only through $x, y \in [r, L - r]$, which the diamond satisfies.

**Step 6, the neighbours** (lines 65 to 77). Put the centre of gap $(i, j)$ at the
origin, the diamond’s centre at $(u, v)$. The south-west square $(i, j)$ has centre
$(-(1+d)/2 + p, -(1+d)/2 + q)$, so the differences are $X = (1+d)/2 + u - p$ and
$Y = (1+d)/2 + v - q$, both in $[k - h, (1+d)/2 + h]$, and $k - h > -1/2$. If
$\lvert X \rvert \le 1/2$ the sum-distance from the diamond’s centre to the square is
$(Y - 1/2)_+ \le d/2 + h$, which is less than $r$ exactly when $3d < 4r$: overlap.
So $X, Y > 1/2$ and $(X - 1/2) + (Y - 1/2) \ge r$, which is $p + q \le h + u + v$. The
reflections $x \mapsto L - x$ and $y \mapsto L - y$ preserve the marks, send
$p \mapsto d - p$ or $q \mapsto d - q$ and change the sign of $u$ or $v$, so the four
inequalities are

$$
\begin{aligned}
\text{SW } (i, j)&: & p + q &\le h + u + v, &
\text{SE } (i{+}1, j)&: & (d - p) + q &\le h - u + v,\\
\text{NW } (i, j{+}1)&: & p + (d - q) &\le h + u - v, &
\text{NE } (i{+}1, j{+}1)&: & (d - p) + (d - q) &\le h - u - v.
\end{aligned}
$$

Each right side is at most $2h$ and each bracket is non-negative, so the two left
neighbours have $p \le 2h$, the two right ones $p \ge d - 2h$, the two lower ones
$q \le 2h$ and the two upper ones $q \ge d - 2h$; and $2h < d - 2h$ is $3d < 4r$ again.

**Step 7, the pairs** (lines 81 to 83). Gap $(i, j)$ touches columns $i, i+1$ and rows
$j, j+1$.

- *Same gap* (9 pairs): the centres are within sum-distance $2h < 2r$, so the open
  diamonds meet.
- *Different columns, a common row $m$* (21 pairs): with $i < a$, the right neighbour
  $(i+1, m)$ of the left gap has $p \ge d - 2h$, the left neighbour $(a, m)$ of the
  right gap has $p \le 2h$, and $i + 1 \le a$ gives $p_{i+1,m} \le p_{a,m}$: a
  contradiction.
- *Different rows, a common column* (13 more pairs): the same with $q$. This is the
  sentence “Exchanging the axes”, and it is what removes two gaps in one column.

A common row exists exactly when the gap rows differ by at most one, so what remains is
both indices differing by two: $\{(0,0), (2,2)\}$ and $\{(0,2), (2,0)\}$, which a
reflection exchanges.

**Step 8, the last pair** (lines 85 to 91). Square $(1,1)$ is the north-east neighbour
of gap $(0,0)$, so $p_{11}, q_{11} \ge d - 2h$; square $(2,2)$ is the south-west
neighbour of gap $(2,2)$, so $p_{22}, q_{22} \le 2h$. Their centres differ by
$1 + p_{22} - p_{11} \in [1 - d, 1 + 4h - d]$ in $x$ and the same in $y$, and
$0 < 1 - d$, $1 + 4h - d < 1$. Two parallel unit squares whose centres differ by less
than 1 in both coordinates overlap.
These two squares share neither a row nor a column, so nothing earlier already separated
them.

**Conclusion.** No packing of the family has $L < 603/125$. The inequality of the
statement is closed, both tilts range over the closed interval, and contact is
unrestricted, as claimed.

## What This Review Decided With Its Own Programs

| Check | Program | Result |
| --- | --- | --- |
| C1 search, the family | `r1115_search.py` | 8,880 starts, 8,690 valid, none below $603/125$; least side $4.9066926078$, both tilts $36°$ |
| C1 controls K1 to K5 | same | K1 reaches $s(5) = 2.7071067812$; K2 holds both packings at $H$; K3 reaches only $5.011$ from random starts; K4 is non-increasing, $4.94281$ at 45° to $4.89443$ with the tilts free; K5 never goes below 5 |
| C2 exact check of the best family packing | `r1115_exact.py` | `PACKING_VALID`, in the family, at a rational side $4.9066936\ldots$: 72 wall inequalities and 153 pairs, exact |
| T1 twelve inequalities on $4.82 \le L < 4.824$, exact | `r1115_lemmas.py` | all hold; three reach equality exactly at $603/125$; $h > 0$ needs $L > 4.618$ |
| T2 marks: every unit interval holds one strictly inside, exact | same | 20,022 intervals at each of three sides, no failure; fails at $L = 5$ |
| T3 labelling: a Markov chain over packings of 16 parallel squares | same | 8,000 configurations at each of two sides keep the bijection, the bounds and the order |
| T4 the diamond in the tilted square, exact at 36° | same | inscribed; not at 35° |
| T5 nine gaps, exact grid of centres | same | 0 of 45,900 to 47,736 admissible centres outside the gaps, at $d = 0.82, 0.822, 0.8239$; 120 outside at $d = 0.83$ |
| T6 four neighbour inequalities, exact grid | same | 0 violations in 5.6 to 5.9 million positions per neighbour; 166 at $d = 0.83$ |
| T7 the 45 pairs | same | 9 same, 21 by row, 13 by column, 2 left: $\{(0,0),(2,2)\}$, $\{(0,2),(2,0)\}$ |
| T8 the final overlap, exact grid | same | centre differences in $[0.176, 0.9997]$; reaches $1.018$ at $d = 0.83$ |
| T9 the reduced problem, mixed-integer | `r1115_milp.py` | two diamonds, $r = 0.618$: least $d = 0.824 = 4r/3$ over 325 cell pairs, none undecided; all infeasible at $d = 0.82$ and $0.8235$; one diamond: $d = r$; $r = 1/\sqrt2$: $4r/3$ again |

**What T1 to T8 establish.** That each quantitative statement of the proof is true as a
statement, tested apart from its proof, and that the tests have power.
T3 is weak evidence: the chain accepted 159,000 moves and one long jump, and cannot
leave the lattice order if the lemma is right.
The hand derivation above is what carries steps 1 to 3.

**What T9 establishes.** The proof’s steps 5 to 8 are a case analysis of a piecewise
linear problem: offsets $p, q$ obeying step 3, two diamond centres, and disjointness.
T9 hands that problem to a solver that knows nothing of gaps, neighbours or pairs: each
diamond’s centre is confined to one of 25 unit cells, every one of the 325 unordered
pairs of cells is solved to optimality, and the least $d$ over all of them is reported.
For $r = 0.618$ and two diamonds the least $d$ is $0.824$ ($0.823999999999998$ as
printed), attained in 84 of the 325 pairs of cells; with $d$ fixed at $0.82$ and at
$0.8235$ all 325 are infeasible, and at $0.83$ 84 are feasible.
With one diamond the least is $d = r$. At $r = 1/\sqrt2$, where the diamond is the 45°
square itself, the least is $0.9428090416 = 4r/3$, the value the search reaches at 45°
by a different method.
No pair of cells was left undecided and none had to be subdivided.
So the proof’s case analysis misses no placement of the two diamonds, and $4r/3$ is the
exact optimum of the reduced problem, attained in many placements and not only in the
opposite-corner pair the proof ends on.

Two things about these runs are not as a pre-stated control would be.
The freeze of 06:13:46Z fixed the program and not the list of runs: the six runs, at
these radii and fixed sides, were chosen afterwards, and all six are reported here.
The run at $d = 0.8235$ was added after a synthetic case of radius $1/10$ had come back
$1.1 \times 10^{-7}$ below $4r/3$, to have an infeasibility result whose margin,
$5 \times 10^{-4}$, is far outside the solver’s tolerance.
The program is also the second formulation tried: the first, one model with a single
large big-M, found the optimum and proved no lower bound in a minute, and was replaced
before the freeze by the cell-wise form
([the packet’s README](../../../packing/resources/web/zeng-n18-1115-review-2026-12-02/README.md#what-failed-along-the-way)).
It is floating point, so it is evidence and not a second proof.

## The Counterexample Search

The search minimizes the side by successive linear programs: at each configuration every
near pair gets its best separating axis among the four edge normals, the gap along it is
linearized in the centres and the two angles, and HiGHS minimizes the side in a trust
region; the last rounds freeze the angles, where the constraints are exactly linear.
A result counts only with its worst violation at most $10^{-9}$. It is a local method,
so its evidence is the number and spread of its starts.

**The family run** (16 parallel, two tilts in $[36°, 54°]$, 2,700 CPU-seconds):

| Kind of start | Starts | Valid | Least side |
| --- | ---: | ---: | ---: |
| Derived from `W-known-best-n018`: each of 28 pairs of its tilted squares kept, the rest set parallel | 336 | 333 | 4.906693 |
| Derived from `six-tilt18.json` the same way, 15 pairs | 180 | 180 | 4.943845 |
| Lattice, every unordered pair of 65 named places, once | 2,145 | 2,095 | 4.906693 |
| Lattice, the 45 pairs of gaps, ten more times | 450 | 427 | 4.906693 |
| The five-square motif opened at two gaps | 108 | 108 | 4.906693 |
| Random centres and tilts | 200 | 196 | 5.000000 |
| Basin-hopping moves from the best | 5,460 | 5,350 | 4.906693 |
| Handed over from the 40° family | 1 | 1 | 4.908419 |
| All | 8,880 | 8,690 | 4.906693 |

The 65 places are the 9 gaps, 12 wall points beside a gap line, 16 wall points beside a
cell, 4 corners and 24 edge midpoints between two cells.
Among the lattice starts, pairs of gaps reach $4.906693$; the best with a place on an
edge midpoint is $4.925866$, on a wall $4.942812$, and in a corner $5$. No valid result
lies below $603/125$; the nearest is $0.0827$ above it.
1,818 valid results end within $10^{-9}$ of the least side: 1,736 hops, 70 lattice
starts, 9 motif starts and 3 starts derived from the record’s packing.
In the retained best the tilted squares are both at $36°$, in the gaps $(2,0)$ and
$(0,2)$.

**The controls**, as the plan stated them:

| Control | Result |
| --- | --- |
| K1, 4 parallel and 1 tilted in $[36°, 54°]$ | 202 starts; least $2.7071067812 = 2 + 1/\sqrt2 = s(5)$, never lower |
| K2, all tilts free, from the record’s two packings | both stay at $H$ ($4.8228756555$) with no violation and do not fall below it |
| K2, the same loosened by 2% and compacted again | $4.8335$ and $4.8511$: the method does not find its way back |
| K3, all 18 tilts free, 1,005 random starts | 643 valid; least $5.0114$, quartiles $5.40$, $5.55$, $5.72$ |
| K4, two tilts in $[\theta_0, 90° - \theta_0]$ | $4.942809$, $4.919592$, $4.906693$, $4.896037$, $4.894427$, $4.894427$, $4.894427$ for $\theta_0 = 45°, 40°, 36°, 30°, 24°, 15°, 0°$: non-increasing, none below $603/125$ |
| K5, 17 parallel and 1 tilted | 2,237 starts; least $5.0000000$, never lower |

**How much this is worth.** K2 and K3 say plainly that the method is local: from random
starts with every tilt free it does not come near $H$, and it does not recover $H$ from
a 2% loosening. What makes the family run evidence is the structure the proof itself
establishes. Below side 5, steps 1 to 3 confine every packing of the family to the
lattice labelling, so its only discrete freedom is where the two tilted squares sit, and
the lattice starts try every pair of places; within a pair the problem is close to
linear, which is where this method works.
Four kinds of start reach the same least side to twelve digits, it matches a closed
form, and the nested families of K4 behave as one curve.
It remains a search: a packing below $603/125$ that none of 8,880 starts reached is not
excluded by it. The proof is what excludes it.

The driver was stopped by the host’s two-hour limit on background commands during its
last step, K2 and K3; that step was rerun alone with the driver’s own command line.
Handing each family’s best to the next wider one, which the driver does from the start,
goes beyond the plan, which fed back only a violation of the order; it makes K4
non-increasing by construction wherever a wider family’s own starts do worse.

## What `verify.py` Checks and What It Does Not

`verify.py` at the pin (SHA-256 `3bcc959c…`) ran here from a copy, as
`python -I verify.py` under CPython 3.14.7, and printed the two lines of `replay.txt`
(whose line endings are CRLF). All seven digests of the source’s `SHA256SUMS` check.

| In `verify.py` | Step of the proof |
| --- | --- |
| `r*r + r < 1` | step 4: $r < (\sqrt5 - 1)/2 = 1/(2\cos 36°)$ |
| `d1 == 4*r/3` | the threshold: $603/125 = 4 + 4r/3$ |
| `positive gap radius`, $h > 0$ | steps 5 and 6 |
| `positive common region`, $1 - d > 0$ | steps 3 and 8 |
| `diamond disjoint ranges`, $d - 4h > 0$ | steps 6, 7 and 8 |
| `same-gap diamond overlap`, $r - h > 0$ | step 7, same gap |
| `both distances reach beyond the core`, $r - d/2 > 0$ | step 5 |
| `outside of extreme center lines excluded` | step 5 |
| `one projection alone is insufficient`, $r - d/2 - h > 0$ | step 6 |
| `wrong sign below half-width`, $k - h + 1/2 > 0$ | step 6 |
| the loop over 45 pairs | step 7, the bookkeeping only |

Each slack is affine in $d$, positive at $0.82$ and non-negative at $0.824$, which
proves it positive on the half-open interval; that reasoning is sound.

**Not checked by `verify.py`,** and so resting on the text, on this review’s reading and
on T1 to T9:

- steps 1 to 3 entirely: the marks, the bijection, the order, the offsets’ bounds, the
  covered regions (the inequality $L/5 < 1$ is not asserted);
- step 4’s geometry, beyond the one inequality on $r$;
- step 5’s geometry, and its inequality $(1+d)/2 - r < 1/2$ (F2);
- step 6’s derivation and its three reflections;
- that the row and column rules of the loop are what step 7 proves (the loop encodes
  “share a row” as `abs(j-b) <= 1`, the conclusion, not the neighbour bounds);
- step 8’s overlap.

**Mutations** (`out/verify-replay.json`), each a one-line edit of a copy:

| Mutation | With assertions | Under `-O` |
| --- | --- | --- |
| Upper end $4.83$ | refused (`d1 == 4r/3`) |  |
| Upper end $4.83$ or $4.9$, the pin on $d_1$ deleted | refused (slacks) |  |
| Lower end $4.6$ | refused |  |
| $r = 0.62$, $r = 0.6181$ | refused (`r*r + r < 1`) | **prints `PASS`** |
| $r = 0.61$, the pin deleted | refused |  |
| One gap dropped; row rule weakened; same-gap rule dropped | refused |  |
| A slack’s sign reversed (two of them) | refused | **prints `PASS`** |
| As published |  | prints `PASS` |

Every check is an `assert`, so under `-O` the script prints both `PASS` lines whatever
its constants are (F1).

## Findings

None is blocking or major.

**F1 (minor): the checker’s verdict depends on assertions being enabled.** `verify.py`
lines 26 to 29 and 40 to 42 are `assert` statements and lines 43 to 44 print `PASS`
unconditionally. Under `python -O`, or with `PYTHONOPTIMIZE` set, a copy with $r = 0.62$
or with a slack reversed prints the same two lines as the original.
The README says to run with assertions enabled; the script could enforce it, with
explicit `if not …: raise SystemExit(…)` tests or a first line that fails when
`__debug__` is false.

**F2 (note): two inequalities of the proof are not in the checker.** $(1+d)/2 - r < 1/2$
(`proof.md` line 47) and $L/5 < 1$ (line 27) are used and not asserted.
Both hold with room, by $0.206$ and $0.035$ at the upper end (T1). The checker’s first
`PASS` line says “eight affine inequalities”, which is accurate.

**F3 (note): the proof gives more than the statement.** Nothing after step 4 uses the
squares’ tilt, and nothing uses that there are exactly two tilted squares or that they
are squares. With $r = 1/(2\cos\theta_0)$ in place of $0.618$ every inequality of T1
holds for $r < d < 4r/3$ (they reduce to $r < 3/4$ and $r < 1$; `out/general-r.json`
asks T1 at seven radii from $1/2$ to $0.7071$, after the freeze of the checkers), so the
argument proves: 16 parallel unit squares and two or more squares of reduced tilt at
least $\theta_0$ need $L \ge 4 + 2/(3\cos\theta_0)$.

| Least tilt $\theta_0$ | The proof’s bound | Least side this review’s search found |
| --- | ---: | ---: |
| $45°$ | 4.942809 | 4.942809 |
| $40°$ | 4.870272 | 4.919592 |
| $36°$ | 4.824045 | 4.906693 |
| $30°$ | 4.769800 | 4.896037 |
| $24°$ | 4.729758 | 4.894427 |
| $15°$ | 4.690184 | 4.894427 |
| $0°$ | 4.666667 | 4.894427 |

At 45° the diamond is the square, the bound is $4 + 2\sqrt2/3 = 4.9428090416$, and the
search reaches $4.9428090410$ (its run let the tilts range to $45.0000001°$): the method
is sharp there, and T9 finds the same value.
Below 45° the square is larger than its diamond and the least side found stays well
above the bound. At 40°, 36° and 30° the least side found agrees to twelve digits with
$4 + 2/(2\cos\theta_0 + \sin\theta_0)$, with both tilts at $\theta_0$, and at 45° to
nine. That expression is least at $\tan\theta = 1/2$, $\theta = 26.565°$, where it is
$4 + 2/\sqrt5 = 4.8944271910$, and that is what the search returns for every wider
family, the one with both tilts free included.
Rounding $r$ down to $0.618$ from $(\sqrt5 - 1)/2$, as the proof does, is sound and
costs $0.00005$. The bound passes $H$ once $\cos\theta_0 < 0.81017$, that is
$\theta_0 > 35.89°$: $36°$ is the least whole number of degrees for which the method
beats the known construction.

**F4 (note): the claim is not sharp for the family.** The least side the search found in
the family is $4.9066926078$, which is $4 + 2/(2\cos 36° + \sin 36°)$ to twelve digits,
with both squares at reduced tilt $36°$ in two gaps of different rows and columns; a
rational packing of the family at side $4.9066937$ is exactly verified
(`out/search-summary.json`). If that is the family’s least side, the claim holds with
$0.0827$ to spare, and the family is $0.084$ above $H$, not $0.001$. With the two tilts
left free the search still finds nothing below $4 + 2/\sqrt5 = 4.8944$, which suggests
that 16 parallel squares, and not the tilt condition, are what keep such packings above
$603/125$. Both are search results, with the limits stated in
[The Counterexample Search](#the-counterexample-search), and neither is proved here.

**F5 (note): the family is thin.** Sixteen squares exactly parallel to the container is
a condition of codimension 16 in the space of packings; a packing with any of the 16
turned by any angle is outside the claim, and steps 2 and 3 do not survive a small tilt
as written, since they order intervals.
The sentence “this family can be omitted when looking for a packing that matches or
improves that construction” (`proof.md` line 9) is true, and what it removes from a
search over orientations has measure zero.

**F6 (note): licence and custody.** The repository has no licence file and the README
states none.
`SHA256SUMS` lists seven files and all seven match; `replay.txt` agrees with
a run here apart from its CRLF line endings.

## Questions for the Author

1. Would you make `verify.py` fail without assertions (F1)?
2. Would you state the general form (F3)? It costs one line, $r = 1/(2\cos\theta_0)$,
   and gives $4 + 2/(3\cos\theta_0)$ for every least tilt, with $4 + 2\sqrt2/3$ at 45°.
3. Do you have an argument that uses the squares and not only their inscribed diamonds?
   With a square’s edges in place of its diamond the neighbour inequalities carry
   weights $\cos\theta$ and $\sin\theta$, and for the opposite-corner placement a short
   calculation with them gives $4 + 2/(2\cos\theta_0 + \sin\theta_0)$, the value the
   search finds; whether every placement follows is the open part.
4. Does the method tolerate small tilts of the 16 squares (F5)? A statement for squares
   within some $\varepsilon$ of parallel would exclude an open set of packings.
5. Under what licence is the repository released, and is the handle `zengxiaohan66-ui`
   the credit you want?
6. Which language model assisted, and did any person other than you check the proof?

## Verdict

**Proved.**

- **Re-derived by hand, every step:** the labelling, the offsets, the diamond, the nine
  gaps, the four neighbour inequalities with their reflections, the 43 pairs removed,
  and the final overlap.
  No step assumes general position, equal tilts, a particular sense of turn or the
  absence of contact, and every placement of a tilted square in the container is covered
  by step 5.
- **Decided here with independent programs, exactly:** all twelve inequalities on the
  whole interval; the lemmas of steps 1, 4, 5, 6, 7 and 8 as statements, on grids.
- **Confirmed by another method, in floating point:** the reduced problem’s least side
  is $4 + 4r/3$ (T9), and no start of the search reaches a packing of the family below
  $603/125$.
- **The source’s checker** passes and covers the arithmetic of steps 4 to 8 and the
  bookkeeping of step 7; it covers no geometry, as the source says.
  The geometry rests on the written proof, which is short enough to be read in full and
  was.
- **No gap.** Nothing would need to be added for the statement as made.

The proof is elementary and wholly human-checkable: a reader needs the 101 lines of
`proof.md` and no computation beyond the twelve inequalities.
Its confirmation here is a *re-derivation by this review*, with the lemma statements
*independently re-implemented* as tests; the source’s `verify.py` was *reproduced with
the producer’s code*.

## For the Owner

Whether a case exclusion for a restricted family is registered, and as what, is not
decided here. The facts:

- The statement is proved, by a hand argument this review re-derived in full; the
  machine part is twelve rational inequalities.
- It is conditional. It bounds no $s(n)$, moves no bound at 18, and excludes no packing
  the record holds: the record’s witness has 8 tilted squares and the construction of
  #1050 has 6, all at $24.295°$.
- On its family it says more than a bound of $H$ would: $603/125 = H + 0.00112$.
- The family has measure zero among packings (F5).
- The register on `main` already holds a restricted-orientation statement of kind
  `case exclusion` and one of kind `restricted optimality`, T-035 and T-036 at 11
  squares.
- The source has no licence; the credit asked for is the handle `zengxiaohan66-ui`; AI
  assistance is disclosed without naming the model.
- This review registered nothing and changed no record.

## What I Ran

CPU times are user plus system seconds on the session host (4 cores, shared with three
other lanes; one search process at a time).

| Run | Printed | CPU (s) |
| --- | --- | ---: |
| `r1115_search.py selftest`, `r1115_exact.py selftest` | `SELFTEST_OK`, `EXACT_SELFTEST_OK` | 2 |
| Trials of the search before freeze 1 (five squares, free tilts from the record, the family for 90 s) | $2.7071$; both packings held at $H$; $4.9067$ | about 170 |
| Driver, K1 | least $2.7071067812$ | 60 |
| Driver, K4 at 45° and 40° | $4.942809$, $4.919592$ | 840 |
| Driver, the family | no valid result below $603/125$; least $4.906693$ | 2,700 |
| Driver, K4 at 30°, 24°, 15° and 0° | $4.896037$, then $4.894427$ three times | 1,681 |
| Driver, K5 | least $5.0000000$ | 300 |
| Driver, K2 and K3, stopped by the host’s limit | nothing | about 150 |
| K2 and K3, rerun alone | both packings held at $H$; random least $5.0114$ | 601 |
| `r1115_lemmas.py`, twice | `LEMMAS_HOLD`, seven controls refused; the two receipts are identical | 9 |
| Trials of `r1115_milp.py` before freeze 2 (radius $1/10$, two formulations; radius $0.618$, one diamond) | $4r/3$ less $1.1 \times 10^{-7}$; $d = r$ | about 110 |
| `r1115_milp.py`, six runs after the freeze | as in T9 | 36 |
| `r1115_mutations.py` | 16 runs: 4 exit 0, 12 refused | 2 |
| `r1115_summarize.py` | the tabulation; `PACKING_VALID` | 5 |

In all about 1.9 CPU-hours, against the owner’s cap of 40 for this item, on one search
process at a time.

## After the Freeze

Written after the findings freeze, from `main` at `172a4c4e68`.

**The record at $n = 18$** ([`n-018.md`](../../../packing/frontier/n-018.md)): open.
The reported upper bound is $H$ (Hämäläinen, 1980, tilts $0°$ and $24.295°$) and the
verified upper bound is $H$ exactly (`E-lifted-q7-upper`, witness `W-known-best-n018`);
the reported and verified lower bound is $941/200 = 4.705$ (T-102, Hosono, `V3`/`C3`);
the conjectured optimum is $H$ to the printed digits.
The record’s tilt agrees with what this review read from the witness.

**What follows from the record and the claim together.** The verified upper bound gives
$s(18) \le H < 603/125$, so no optimal packing of 18 unit squares has 16 squares
parallel to the container and two of reduced tilt in $[36°, 45°]$, whatever $s(18)$ is.
That needs neither #1050 nor T-102. On its family the claim’s $4.824$ is $0.119$ above
the verified lower bound, and it moves neither bound of the case.

**#1050 on `main`.** The request entry holds the six-tilt layout as an alternate
construction at the same side and the optimality claim as unregistered, queued on
`think-8x11`; the case stays open.
The comparison of this claim with #1050 in
[Comparison With Earlier Reviews](#comparison-with-earlier-reviews) therefore compares
it with a claim under review and not with a registered bound.

**Kinds the record has.** `epistemics.md` defines the kind `case exclusion`: a result
that “shows that one named class of configurations … holds no packing at a stated side,
and moves no bound by itself”, with T-035 at 11 squares as its instance on `main`, and
`restricted optimality` beside it (T-036). The claim reads as the first of these: the
class is “16 parallel and two of reduced tilt in $[36°, 45°]$” and the side is every
side below $603/125$. Whether it is registered remains the owner’s decision.

**Rungs and significance, as facts for that decision.** The evidence is a written proof
that this review audited in full, with a checker that replays its arithmetic; by this
review’s reading of [epistemics.md](../../../epistemics.md) that is the shape of `V3`
through an audited proof, with this review as the read, and it is one AI review, not a
human oversight record.
No draft significance score is on `main`. Against the rubric’s anchors the claim moves
no bound, concerns a family of measure zero and, by the paragraph above, says that no
optimal packing has one particular shape: the anchor that reads nearest is `S2`, “a
citable detail that changes no theorem”.
T-035, the nearest entry, is `S3` for a machine-verified reduction that feeds a
restricted optimality result; nothing here is built on this claim yet.
The lower bound is new to the record in the sense that nothing on `main` states it; the
source cites Stromquist’s restricted-orientation argument at 11 squares as the method’s
precedent, and this review did not search the literature for the statement.

**The issue’s comment.** One comment, the maintainer’s acknowledgement of 05:43:57Z,
which states no result and notes the missing licence.

**Custody.** The pin was fetched by a full clone; the eight files’ digests are in
`programs/source-files.sha256` and the source’s seven-entry `SHA256SUMS` checks.
Retaining the source is the import lane’s work, and the missing licence is its question;
this packet copies none of the source’s files.

**AI assistance, as the source states it.** “A language model contributing to the proof
and arithmetic checker”, with no model named and no other review claimed.
The record names such tools in prose and does not credit them as authors.

## Frozen Findings

The plan was frozen at 05:49:11Z and pushed at 05:50:17Z (commit `452a06bbad`), before
the source was cloned; the search and the exact checker at 06:00:51Z (commit
`0823898e9d`), before any file of the source was opened; the lemma tests and the
reduced-problem solver at 06:13:46Z (commit `ba429d3540`), before `verify.py` and
`replay.txt` were opened.
The findings were frozen at 08:22:10Z and pushed at 08:22:26Z (commit `49d0e4644b`),
before the case record at 18, the request entry of #1050 or the issue’s comment was
read: `frozen/findings-frozen-digests.txt` lists the frozen review text, the three
programs written after the checker freezes, the packet’s README and every receipt.
The frozen text is kept as `frozen/review-2026-12-02-zeng-1115-n18-case.frozen.md`: 630
lines and 38,077 bytes, SHA-256
`ea191bd227bfb0ee3087955ec8aba2b6f1066c94b5658658fb8b6506ac1da9fa`. Word for word it is
everything here but the sections After the Freeze and Frozen Findings, which it holds as
placeholders; the repository’s formatter has since rewrapped the lines of this document,
and nothing else differs.

## Comparison With Earlier Reviews

No earlier review of this result exists.
The nearest precedent is the [review of #1050](review-2026-11-20-mira-1050-n18.md), Mira
Cult’s computer-assisted proof of $s(18) = H$ for all orientations, read here for form
before the plan was written.

- **The two results do not overlap in what they prove.** #1050 gives $L \ge H$ for every
  packing; #1115 gives $L \ge 603/125$ for one family.
  On that family #1115 is stronger by $0.00112$, and it is weaker everywhere else, where
  it says nothing.
- **Their case structures do not meet.** #1050 places 21 marks, lets each of the 18
  squares own one, and splits by the three unowned marks into 187 cases, 181 refuted in
  the test box of side $U = 4.822876$ and six kept, where a guard forces $L \ge H$ and
  the optimal packings live.
  #1115 places 16 marks for the 16 parallel squares only and splits by where the two
  tilted squares sit. A case of #1050 is a set of mark assignments over all orientations;
  the family of #1115 is a thin slice across all 187 of them, so it replaces or shortens
  none.
- **What #1115 adds to #1050’s picture.** Since $U < 603/125$, no packing of the family
  fits the test box at all: every one of #1050’s 428 terminals is empty of the family,
  the six kept cases included, and none of the equality packings those cases allow can
  be of this shape. That agrees with what is known of them, both having tilts of
  $24.295°$.
- **Evidence of a different kind.** The lower bound of #1050 rests on one implementation
  of a 428-terminal computation, replayed with the producer’s code.
  #1115 is a hand proof that this review could re-derive completely.
  On the family, the conclusion “no packing below $H$” therefore has a proof that does
  not pass through #1050’s kernel.

## Reproduction

The packet’s
[README](../../../packing/resources/web/zeng-n18-1115-review-2026-12-02/README.md) gives
every command, in order, from a clone of the source at the pin.
The plan and both checker freezes verify with `sha256sum -c` from the packet’s
directory; the findings freeze with `frozen/findings-frozen-digests.txt`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
