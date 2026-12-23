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

{{FRONTIER_CARDS}}

{{PHASE_DIAGRAM}}

<a id="wasted-space"></a>

## 1. Wasted Space

At integer container sides $x = k$, the axis-parallel grid wastes zero area, $W(k) = 0$.
Away from integers, worst near half-integers $x = k + 1/2$, tilting squares cuts the
grid’s $O(x)$ waste down to $O(x^{3/5})$. Fifty-one years of upper bounds descending
from [Erdős and Graham’s $O(x^{7/11})$ (1975)](#A-001) to [Bui (2025)](#A-006) and
[McClenagan (2026)](#A-007) $O(x^{3/5})$ met
[Hakan Karakuş’s November 2026 Lean lower bound](#A-013) $W(k + 1/2) \ge c\,k^{3/5}$
(`V3/C3`), establishing $W(k + 1/2) = \Theta(k^{3/5})$ and settling all three
[Chung–Graham 2020 challenges](#Q-002).

Two gaps remain: [Karakuş’s Lean constant](#A-013) is **ineffective** (proved by
compactness), while [Bui’s](#A-006) and [McClenagan’s](#A-007) upper bounds are
**unrefereed, unformalized, and carry no explicit constant**
([Wang, Dong, and Li’s $(16\sqrt{2} + 38)\,x^{5/8}$](#A-004) remains the sharpest
explicit upper bound).
For the companion [covering waste](#G-021) $C(x) = N_{\mathrm{cov}}(x) - x^2$ (where
$N_{\mathrm{cov}}(x)$ is the minimum number of unit squares covering $[0, x]^2$), Wang,
Dong, and Li’s $O(x^{5/8})$ also remains the best valid upper bound because
[Chung and Graham (2020) Theorem 2](#E-002) inherited their flawed $W_5$ recursion.

{{W_SQUEEZE_PLOT}}

{{W_TABLE}}

<a id="deficiency"></a>

## 2. Deficiency Just Below Integers

Uniform waste lower bounds keyed to
$\lVert x \rVert = \operatorname{dist}(x, \mathbb{Z})$ vanish as $x \to k^-$.
Approaching an integer side from below produces a jump discontinuity of exact height

$$\lim_{x \to k^-} W(x) = k^2 - M(k) = c^*(k) + 1,$$

where $c^*(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$ counts how many unit squares can be
removed from the $k \times k$ grid before tilting allows a strictly smaller container.
[Karakuş’s Lean proof of $c^*(k) \ge c\,k^{3/8}$](#A-014) (`V3/C3`, ineffective
constant) and
[Hiroaki Hosono’s uniform $c^*(K) \le \lceil 25 K^{3/8}\rceil - 2$](#A-024) for every
$K \ge 2$ ([`#1249`](https://github.com/jlevy/squares/issues/1249), `V3/C1` with
`C3`-grade clean-room checks) pin the order at $c^*(k) = \Theta(k^{3/8})$.
[Sungjoon Ryu’s $0.06285\,k^{1/3}$ ($k \ge 10^{24}$)](#A-011) remains the sharpest
**effective** lower bound.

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
[T-442](result/t-442.html)). At $c = 8$, [T-458](result/t-458.html) and
[T-462](result/t-462.html) (`V3/C2`) give the first uniform infinite shrinkage bounds
below $k$ ([Q-014](#Q-014)).

{{FIXED_DEFICIT_TABLE}}

<a id="behavior-of-sn"></a>

## 3. Row Behavior Across Squares

Approaching an integer side from the **right** ($x \to k^+$) governs the first non-grid
packing $s(k^2 + 1) = k + \delta_k$ and the width of the exact grid-optimality shelf
$N(x) = k^2$ on $[k, k + \delta_k)$. Across the interior of a row
$n = k^2 + \lceil c k\rceil$ ($0 < c < 2$), any $W(x) = o(x)$ bound forces
$\lim_{k \to \infty}[s(k^2 + \lceil c k\rceil) - k] = c/2$, with global envelope
$s(n) - \sqrt{n} = O(n^{-1/5})$ and mid-row fluctuation $\Theta(k^{-2/5})$
([G-005](#G-005)). As a result, every fixed-angle finite atlas
family—[Göbel’s strips and centered tilted squares](#G-010), plus
[Friedman’s off-centre constructions and Karimi’s L-families](#G-011)—wastes $\Omega(k)$
area and loses to multi-angle packings as $k$ grows.

{{ROW_ANATOMY_PLOT}}

### Just Above Integer Squares

{{ABOVE_INTEGER_TABLE}}

Unreviewed claims on $\delta_k = s(k^2 + 1) - k$ and $s(k^2 + m) - k$, including
[Karakuş’s claimed $\delta_k \asymp k^{-2/5}$](#A-032) and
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

### Verification and Peer-Review Frontier

No 2025–2026 asymptotic theorem on this page carries human peer review or a retained
human oversight record (`V4/C4`). Both standing two-sided orders,
$W(k + 1/2) = \Theta(k^{3/5})$ and $c^*(k) = \Theta(k^{3/8})$, pair Lean-checked
ineffective lower bounds (`V3/C3`) with unrefereed, unformalized upper bounds.
Short local Lean replays can promote [Daniel’s above-integer proof](#A-031)
([`#1245`](https://github.com/jlevy/squares/issues/1245)), [Bian’s $5/9$ bound](#A-015)
([`#1143`](https://github.com/jlevy/squares/issues/1143)), Karakuş’s
[T-386](result/t-386.html), and [T-395](result/t-395.html) Lean (`think-iie2`). Although
[T-424](result/t-424.html)–[T-427](result/t-427.html),
[T-382](result/t-382.html)/[T-459](result/t-459.html), and [T-437](result/t-437.html),
[T-439](result/t-439.html), [T-442](result/t-442.html), [T-443](result/t-443.html)
closed $c = 4\ldots 7$ at `V3/C3` above threshold and
[T-383](result/t-383.html)/[T-455](result/t-455.html) closed [$n = 18$](cases/18.html)
at `V3/C3`, heavy independent replays remain pending for direct covers
[T-081](result/t-081.html) and [T-298](result/t-298.html), Hosono
[T-180](result/t-180.html), Vachharajani [T-428](result/t-428.html)
([`#1306`](https://github.com/jlevy/squares/issues/1306) Lean $c = 6$) and
[T-444](result/t-444.html) ([`#1331`](https://github.com/jlevy/squares/issues/1331) Lean
$c = 7$ cells), Lee [T-385](result/t-385.html)
([`#1142`](https://github.com/jlevy/squares/issues/1142) HOL Light
[$s(12) = 4$](cases/12.html)), Bystrov [T-451](result/t-451.html)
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
