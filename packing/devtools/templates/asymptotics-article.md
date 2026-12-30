<h1 id="asymptotics" class="site-title">Asymptotic Frontier</h1>

The square packing knowledge frontier has two halves.
The [Finite Frontier](frontier.html) and [Visual Atlas](atlas.html) track individual
counts $n$, recording exact values and verified bounds on $s(n)$. The **asymptotic and
general-theorem frontier** covers how packings behave as $n$ and the container side $x$
grow without bound, which structural theorems hold across all $n$, and which questions
remain open.

Every asymptotic theorem is a projection of one counting function,
$N(x) := \max\{n \in \mathbb{N} : s(n) \le x\}$, the largest number of interior-disjoint
freely rotatable unit squares that fit in $[0, x]^2$. Across each integer cycle
$x \in [k, k + 1]$, three regimes govern the behavior: **wasted space**
$W(x) := x^2 - N(x)$ away from integers, **deficiency**
$c^*(k) := \max\{c \ge 0 : s(k^2 - c) = k\}$ at the left-hand limit $x \to k^-$, and the
**side function** $s(n)$ just above integer squares and across rows.

**Reading the evidence labels.** Three axes are kept separate throughout this page: (1)
**Publication status** distinguishes journal-refereed papers from unrefereed preprints
and code repositories; (2) **Derived `V/C` rungs** are computed automatically from
load-bearing `result_ids` in `results.yaml` (taking the minimum verification `V` and
minimum confirmation `C` across the results a claim depends on; `V4/C4` denotes this
project’s retained two-reviewer adversarial audit plus human oversight record, distinct
from journal refereeing); rows without registered results carry a non-rung evidence
label (`Elementary`, `Analytic`, `Literature`, `Reviewed (unreg.)`, or
`Reported (unreg.)`); and (3) **Pending intake** collects external claims not yet
reviewed here.

**Symbol key.** $W_m(x)$ is the minimum waste over packings using at most $m$ square
orientations modulo $\pi/2$; $\delta_k := s(k^2 + 1) - k$ is the grid-optimality shelf
width; $n_2 := \min\{k \ge 1 : s(k^2 + 1) \le k + 1/2\}$; $S^*(\delta)$ is the maximal
piecewise-affine wall-savings function of [G-002](#G-002); $\nu(a, b)$ denotes the
supremum over strictly smaller rectangles in [G-001](#G-001)/[Q-009](#Q-009) and the
closed-box count in [G-024](#G-024) (each row states its convention); $c^*(a, b)$ is the
rectangular deficiency analog; $\Delta(t) = t + 1 - \lceil t\rceil$ is the
boundary-deficiency function in [G-001](#G-001)/[Q-009](#Q-009); and $\Delta$ is maximum
point-ply (the maximum number of squares containing a single point, $\Delta \le \omega$)
in [G-022](#G-022).

{{FRONTIER_CARDS}}

{{PHASE_DIAGRAM}}

<a id="wasted-space"></a>

## 1. Wasted Space

At integer container sides $x = k$, the axis-parallel grid wastes zero area, $W(k) = 0$.
Away from integers, half-integer samples $x = k + 1/2$ attain the worst-case order (the
same $\Theta(k^{3/5})$ order holds at every fixed $x = k + r$ with $0 < r < 1$,
constants allowed to depend on $r$; note that $W(x)$ strictly increases immediately to
the right of any $x_0 > 0$ until the next packing threshold rather than peaking smoothly
at half-integers). Tilting squares cuts the grid’s $O(x)$ waste down to $O(x^{3/5})$.
Fifty-one years of upper bounds descending from
[Erdős and Graham’s $O(x^{7/11})$ (1975)](#A-001) to [Bui (2025)](#A-006) and
[McClenagan (2024 thesis / February 2026 arXiv)](#A-007) $O(x^{3/5})$ met
[Hakan Karakuş’s November 2026 Lean lower bound](#A-013) $W(k + 1/2) \ge c\,k^{3/5}$
(locally built and replayed in Lean with an independent packing bridge; awaiting
registration in `results.yaml`), establishing $W(k + 1/2) = \Theta(k^{3/5})$ and
settling all three [Chung–Graham 2020 challenges](#Q-002).

Two gaps remain: [Karakuş’s Lean constant](#A-013) is **ineffective** (proved by
compactness), while [Bui’s](#A-006) and [McClenagan’s](#A-007) upper bounds are
**unrefereed, unformalized, and carry no explicit constant** (`V3/C1`;
[Wang, Dong, and Li’s $(16\sqrt{2} + 38)\,x^{5/8}$](#A-004), a 2016 arXiv preprint,
remains the sharpest reviewed explicit upper bound; Karakuş’s pending unreviewed commit
[`A-045`](#A-045) reports explicit bounds $W_2(L) \le 36 L^{2/3}$ for
$L \ge 4{,}000{,}000^3$ and $W_3(L), W(L) \le 1800 L^{3/5}$ for $L \ge 2000^5$). For the
companion [covering waste](#G-021) $C(x) = N_{\mathrm{cov}}(x) - x^2$ (where
$N_{\mathrm{cov}}(x)$ is the minimum number of unit squares covering $[0, x]^2$), Wang,
Dong, and Li’s $O(x^{5/8})$ also remains the best valid upper bound because
[Chung and Graham (2020) Theorem 2](#E-002) inherited their flawed $W_5$ recursion.

{{W_SQUEEZE_PLOT}}

{{W_TABLE}}

<a id="deficiency"></a>

## 2. Deficiency Just Below Integers

Uniform waste lower bounds keyed to
$\lVert x \rVert = \operatorname{dist}(x, \mathbb{Z})$ vanish as $x \to k^-$.
Approaching an integer side $k \ge 2$ from below produces a jump discontinuity of exact
height

$$\lim_{x \to k^-} W(x) = k^2 - M(k) = c^*(k) + 1 \qquad (k \ge 2),$$

where $c^*(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$ counts how many unit squares can be
removed from the $k \times k$ grid before tilting allows a strictly smaller container
and $M(k)$ denotes Ryu’s maximum number of closed unit squares in $[0, k]^2$ that are
pairwise disjoint *as closed sets* (at the boundary $k = 1$, $M(1) = 1$ and $c^*(1) = 0$
while $\lim_{x \to 1^-} W(x) = c^*(1) + 1 = 1$).
[Karakuş’s Lean proof of $c^*(k) \ge c\,k^{3/8}$](#A-014) (review-audited Lean proof,
ineffective constant) and
[Hiroaki Hosono’s uniform $c^*(K) \le \lceil 25 K^{3/8}\rceil - 2$](#A-024) for every
$K \ge 2$ ([`#1249`](https://github.com/jlevy/squares/issues/1249), review-audited with
clean-room checks, unregistered) pin the order at $c^*(k) = \Theta(k^{3/8})$.
[Sungjoon Ryu’s cube-root bound](#A-011) remains the sharpest **effective** lower bound:
the preprint states finite thresholds at $0.06\,k^{1/3}$ ($k \ge 3.5\times 10^{17}$),
$0.0625\,k^{1/3}$ ($k \ge 10^{21}$), and $\liminf (k^2 - M(k))/k^{1/3} \ge 0.06285$,
while the project review verified the finite cutoff $k \ge 10^{24}$ for strict
$k^2 - M(k) > 0.06285\,k^{1/3}$, giving the integer projection
$c^*(k) \ge \lfloor 0.06285\,k^{1/3}\rfloor$ for all $k \ge 10^{24}$.

{{CSTAR_CROSSOVER_PLOT}}

### Small-Grid Deficiency Staircase

{{CSTAR_STAIRCASE}}

### Asymptotic and Uniform Deficiency Bounds

{{CSTAR_TABLE}}

### Fixed-Deficit Exact Families

For small fixed deficits $c$, exact periodic covers and certificate chains prove
$s(k^2 - c) = k$ for every $k$ above a threshold, giving the finite face of
[Friedman’s Conjecture 1](#Q-011). Deficits $c = 0\ldots 7$ are verified at `V3/C3`
above threshold: [T-421](result/t-421.html) and
[T-424](result/t-424.html)–[T-427](result/t-427.html) settle [$c = 6$](#A-041) for every
$k \ge 9$, closing the $k \ge 9$ tails of [$c = 4$](#A-039) and [$c = 5$](#A-040) by
monotonicity alongside earlier small-$k$ `V3/C3` covers, and [T-382](result/t-382.html)
(audited in [T-459](result/t-459.html)) settles [$s(31) = 6$](cases/31.html) to complete
$c = 5$ for every $k \ge 5$. At [$c = 7$](#A-042), [T-437](result/t-437.html),
[T-439](result/t-439.html), [T-442](result/t-442.html), and [T-443](result/t-443.html)
close every $k \ge 11$ at `V3/C3` (with Vachharajani’s Lean cells $k = 19\ldots 21$
registered as [T-444](result/t-444.html) at `V0/C1`, cross-confirmed via
[T-442](result/t-442.html)); at $c = 6, k = 6$, [T-464](result/t-464.html) registers
[$s(30) = 6$](cases/30.html) at `V3/C2/S5` distinct from the `C3`-open small-$k$ cases
(with Vachharajani’s [T-530](result/t-530.html) reporting [$s(43) = 7$](cases/43.html)
at `V0/C0`). At $c = 8$, [T-458](result/t-458.html) and [T-462](result/t-462.html)
(`V3/C2`) give the first uniform infinite shrinkage bounds below $k$ and
[T-531](result/t-531.html) (`V0/C0`) registers Vachharajani’s reported Lean proof of
[$s(248) = 16$](cases/248.html), joined by unregistered exact reviews for `#1399`
($k \ge 24$, all 54 native Lean evaluations replayed locally, retaining compiler trust
and assigning no new rung) and `#1416` ($k = 22$, complete local C checker replay).
`#1405` and Vachharajani’s `#1444` release report $k = 23$; neither has been checked
here ([Q-014](#Q-014)).

{{FIXED_DEFICIT_TABLE}}

<a id="behavior-of-sn"></a>

## 3. Row Behavior Across Squares

Approaching an integer side from the **right** ($x \to k^+$) governs the first non-grid
packing $s(k^2 + 1) = k + \delta_k$ and the width of the exact grid-optimality shelf
$N(x) = k^2$ on $[k, k + \delta_k)$. Across the interior of a row
$n = k^2 + \lceil c k\rceil$ ($0 < c < 2$), any $W(x) = o(x)$ bound forces
$\lim_{k \to \infty}[s(k^2 + \lceil c k\rceil) - k] = c/2$, with global envelope
$s(n) - \sqrt{n} = O(n^{-1/5})$ and mid-row fluctuation $\Theta(k^{-2/5})$
([G-005](#G-005)). As a result, the named nonintegral classical fixed-angle atlas
families—[Göbel’s strips and centered tilted squares](#G-010) and
[Friedman’s off-centre constructions](#G-011)—waste $\Omega(k)$ area and lose to
multi-angle packings as $k$ grows.
Those families keep one set of angles as $k$ grows.
By contrast, [Mohsen Karimi’s per-$n$ tilted L-families](#G-026) vary band angles per
count (after Ryu’s L-shaped geometry) and achieve sublinear waste near integer sides,
while [Q-021](#Q-021) separates the solved $m \ge 2$ orientation case
($W_2(k + r) = O(k^{2/3})$ for fixed $0 < r < 1$, by a band whose tilt shrinks like
$k^{-1/3}$) from the still-open $m = 1$ and sharp-exponent questions (with Karakuş’s
pending [`A-045`](#A-045) bounds for $L \ge 4{,}000{,}000^3$ and $L \ge 2000^5$).

{{ROW_ANATOMY_PLOT}}

### Just Above Integer Squares

{{ABOVE_INTEGER_TABLE}}

Unreviewed claims on $\delta_k = s(k^2 + 1) - k$, $s(k^2 + m) - k$, and bounded-angle
waste, including [Karakuş’s claimed $\delta_k \asymp k^{-2/5}$](#A-032),
[Karakuş’s pending $W_2$, $W_3$, and $1800\,L^{3/5}$ claims](#A-045) (thresholds
$L \ge 4{,}000{,}000^3$ and $L \ge 2000^5$), and
[Daniel’s compactness-free `ExplicitCoarse.lean` bounds](#A-043), appear in the
[Pending Intake](#pending-intake) list below.

### Universal Bounds, Transfer Laws, and Classical Families

{{SN_THEOREMS_TABLE}}

<a id="general-theorems"></a>

## 4. Other General Theorems

Structural theorems across all $n$ govern attainment, algebraic degree and Galois
groups, local second-order rigidity versus positive-dimensional optimal moduli spaces,
continuous LP duality and method obstructions, and adjacent piercing and hitting
problems.

{{GENERAL_THEOREMS_TABLE}}

{{RELATED_ADJACENT_RESULTS}}

<a id="open-problems"></a>

## 5. Open Problems, Verification Gaps, and Historical Errata

The open-problems table below combines classical questions (Erdős–Graham, Chung–Graham,
Friedman DS7, Kearney–Shiu, Bui, Bašić–Slivková, Caoduro–Sebő, Wegner) with the
taxonomy, scope tags, and Lean proposition links from Evan Daniel’s
[Open Problems and Conjectures](https://evand.github.io/square-packing/problems.html)
and
[`Sqpack/Conjectures.lean`](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean).

{{OPEN_QUESTIONS_TABLE}}

{{PENDING_INTAKE}}

### Verification and Oversight Frontier

No 2025–2026 asymptotic theorem on this page carries this project’s `V4/C4` record
(mechanized evidence, two retained adversarial reviews, and a retained human oversight
record). Separately, all 2025–2026 bounds are unrefereed preprints or repositories
(whereas older results such as Kearney–Shiu [T-494](result/t-494.html) and Arslanov et
al. [T-517](result/t-517.html) are journal-refereed papers sitting at `V3/C1`). Both
standing two-sided orders, $W(k + 1/2) = \Theta(k^{3/5})$ and
$c^*(k) = \Theta(k^{3/8})$, pair review-audited Lean ineffective lower bounds with
unrefereed, unformalized upper bounds (`V3/C1` on [T-499](result/t-499.html) and
[T-500](result/t-500.html) for $W$; review-audited unregistered [`A-024`](#A-024) for
$c^*$). Short local Lean replays can promote [Daniel’s above-integer proof](#A-031)
([`#1245`](https://github.com/jlevy/squares/issues/1245)), [Bian’s $5/9$ bound](#A-015)
([`#1143`](https://github.com/jlevy/squares/issues/1143)), and Karakuş’s Lean
formalization [T-386](result/t-386.html) (and independently compile the Lean companion
to already-verified [T-395](result/t-395.html)). Although
[T-424](result/t-424.html)–[T-427](result/t-427.html),
[T-382](result/t-382.html)/[T-459](result/t-459.html), and [T-437](result/t-437.html),
[T-439](result/t-439.html), [T-442](result/t-442.html), [T-443](result/t-443.html)
closed $c = 4\ldots 7$ at `V3/C3` above threshold and
[T-383](result/t-383.html)/[T-455](result/t-455.html) closed [$n = 18$](cases/18.html)
at `V3/C3` and Joost de Winter’s fast verifier [T-456](result/t-456.html) promoted
Hosono’s 34-interval closed-form bound [T-180](result/t-180.html) to `V3/C3` (retaining
Hosono’s 4,294 CPU-hour route as an alternate proof path and raising zero standing
verified floors within $n \le 324$), heavy independent replays remain pending for direct
covers [T-081](result/t-081.html) and [T-298](result/t-298.html), Vachharajani
[T-428](result/t-428.html) ([`#1306`](https://github.com/jlevy/squares/issues/1306) Lean
$c = 6$) and [T-444](result/t-444.html)
([`#1331`](https://github.com/jlevy/squares/issues/1331) Lean $c = 7$ cells), Lee
[T-385](result/t-385.html) ([`#1142`](https://github.com/jlevy/squares/issues/1142) HOL
Light [$s(12) = 4$](cases/12.html)), Bystrov [T-451](result/t-451.html)
([`#1293`](https://github.com/jlevy/squares/issues/1293) Lean [$s(18)$](cases/18.html)),
and Hosono [T-452](result/t-452.html)
([`#1297`](https://github.com/jlevy/squares/issues/1297) Lean [$n = 11$](cases/11.html)
eight layouts).

### Retracted Proofs and Historical Errata

Retracted proofs, corrected lemmas, and folklore constants are listed below so they are
not reused as standing bounds.

{{ERRATA_TABLE}}

<p class="site-action-row site-more"><a class="site-action" href="atlas.html">Visual Atlas{{ARROW_RIGHT}}</a><a class="site-action" href="frontier.html">Finite Frontier{{ARROW_RIGHT}}</a><a class="site-action" href="results.html">Results Table{{ARROW_RIGHT}}</a><a class="site-action" href="verification.html">Verification{{ARROW_RIGHT}}</a></p>

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
