<h1 id="asymptotics" class="site-title">Asymptotics</h1>

The knowledge frontier of square packing has two halves.
The [Frontier Survey](frontier.html) and [Visual Atlas](atlas.html) track the **finite
frontier**, asking for exact values and verified bounds on $s(n)$ one count at a time.
This page tracks the **asymptotic and general-theorem frontier**: how packings behave as
$n$ and the container side $x$ grow without bound, which structural theorems hold for
all $n$, and which questions remain open.

Every asymptotic theorem is a projection of one counting function,
$N(x) := \max\{n \in \mathbb{N} : s(n) \le x\}$, the largest number of interior-disjoint
freely rotatable unit squares that fit in $[0, x]^2$. Across a single integer cycle
$x \in [k, k + 1]$, three distinct regimes emerge, each governed by its own actor and
exponent: **wasted space** $W(x) := x^2 - N(x)$ away from integers, **deficiency**
$c^*(k) := \max\{c \ge 0 : s(k^2 - c) = k\}$ at the left-hand limit $x \to k^-$, and the
**side function** $s(n)$ just above integer squares and across rows.

{{FRONTIER_CARDS}}

{{PHASE_DIAGRAM}}

<a id="wasted-space"></a>

## 1. Wasted Space

When the container side $x$ is an integer, the axis-parallel grid wastes zero area,
$W(k) = 0$. Away from integers—worst near half-integers $x = k + \tfrac{1}{2}$—tilting
squares beats the grid’s $O(x)$ waste dramatically.
Fifty-one years of upper bounds descending from Erdős and Graham’s $O(x^{7/11})$ (1975)
to Bui (2025) and McClenagan (2026) $O(x^{3/5})$ met Hakan Karakuş’s November 2026 Lean
4.36.0 lower bound $W(k + \tfrac{1}{2}) \ge c\,k^{3/5}$ (`V3/C3`), determining
$W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$ and settling all three Chung–Graham 2020
challenges.

Two caveats separate this from a finished chapter: Karakuş’s Lean constant is
**ineffective** (proved by compactness), whereas Bui and McClenagan’s upper bounds are
**unrefereed, unformalized, and carry no explicit constant** (Wang, Dong, and Li’s
$(16\sqrt{2} + 38)\,x^{5/8}$ remains the sharpest explicit upper bound).
For the companion **covering waste** $C(x) = N_{\mathrm{cov}}(x) - x^2$ (where
$N_{\mathrm{cov}}(x)$ is the minimum number of unit squares covering $[0, x]^2$), Wang,
Dong, and Li’s $O(x^{5/8})$ also remains the best valid upper bound because Chung and
Graham (2020) Theorem 2 inherited their flawed $W_5$ recursion.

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
Karakuş’s Lean 4.36.0 proof of $c^*(k) \ge c\,k^{3/8}$ (`V3/C3`, ineffective constant)
and Hiroaki Hosono’s uniform $c^*(K) \le \lceil 25 K^{3/8}\rceil - 2$ for every
$K \ge 2$ (`#1249`, `V3/C1` with `C3`-grade clean-room checks) pin the order at
$c^*(k) = \Theta(k^{3/8})$, while Sungjoon Ryu’s $0.06285\,k^{1/3}$ ($k \ge 10^{24}$)
remains the sharpest **effective** lower bound.

{{CSTAR_CROSSOVER_PLOT}}

### Small-Grid Deficiency Staircase

{{CSTAR_STAIRCASE}}

### Asymptotic and Uniform Deficiency Bounds

{{CSTAR_TABLE}}

### Fixed-Deficit Exact Families

For small fixed deficits $c$, exact periodic covers and certificate chains establish
$s(k^2 - c) = k$ for every $k$ above a threshold—the finite face of Friedman’s
Conjecture 1. Deficits $c = 0\ldots 7$ are now verified at `V3/C3` above threshold:
`T-421` and `T-424`–`T-427` settle $c = 6$ for every $k \ge 9$ (closing the $k \ge 9$
tails of $c = 4$ and $c = 5$ by monotonicity alongside earlier small-$k$ `V3/C3`
covers), and `T-437`, `T-439`, `T-442`, and `T-443` settle $c = 7$ for every $k \ge 11$
at `V3/C3` (with Vachharajani’s Lean cells $k = 19\ldots 21$ registered as `T-444` at
`V0/C1`, values cross-confirmed via `T-442`).

{{FIXED_DEFICIT_TABLE}}

<a id="behavior-of-sn"></a>

## 3. Row Behavior Across Squares

Approaching an integer side from the **right** ($x \to k^+$) governs the first non-grid
packing $s(k^2 + 1) = k + \delta_k$ and the width of the exact grid-optimality shelf
$N(x) = k^2$ on $[k, k + \delta_k)$. Across the interior of a row
$n = k^2 + \lceil c k\rceil$ ($0 < c < 2$), any $W(x) = o(x)$ bound forces
$\lim_{k \to \infty}[s(k^2 + \lceil c k\rceil) - k] = c/2$, with global envelope
$s(n) - \sqrt{n} = O(n^{-1/5})$ and mid-row fluctuation $\Theta(k^{-2/5})$.
Consequently, every fixed-angle finite atlas family—Göbel’s strips, centered tilted
squares, Friedman’s off-centre constructions, and Karimi’s L-families—wastes $\Omega(k)$
area and is provably transient as $k$ grows.

{{ROW_ANATOMY_PLOT}}

### Just Above Integer Squares

{{ABOVE_INTEGER_TABLE}}

Unreviewed claims tracking $\delta_k = s(k^2 + 1) - k$ and $s(k^2 + m) - k$—including
Karakuş’s claimed $\delta_k \asymp k^{-2/5}$ ([`A-032`](#A-032)) and Daniel’s
compactness-free `ExplicitCoarse.lean` bounds ([`A-043`](#A-043))—are surfaced in the
[Pending Intake](#pending-intake) callout below.

### Universal Bounds, Transfer Laws, and Classical Families

{{SN_THEOREMS_TABLE}}

<a id="general-theorems"></a>

## 4. Other General Theorems

Beyond large-$n$ asymptotics, structural theorems govern attainment, algebraic degree
and Galois groups, local second-order rigidity versus positive-dimensional optimal
moduli spaces, continuous LP duality and method obstructions, and adjacent piercing and
hitting problems.

{{GENERAL_THEOREMS_TABLE}}

{{RELATED_ADJACENT_RESULTS}}

<a id="open-problems"></a>

## 5. Open Problems, Verification Gaps, and Historical Errata

The open-problems register below combines classical questions (Erdős–Graham,
Chung–Graham, Friedman DS7, Kearney–Shiu, Bui, Bašić–Slivková, Caoduro–Sebő, Wegner)
with the taxonomy, scope badges, and Lean proposition links from Evan Daniel’s
[Open Problems and Conjectures](https://evand.github.io/square-packing/problems.html)
and
[`Sqpack/Conjectures.lean`](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean),
updated against this repository’s verified December 2026 record.

{{OPEN_QUESTIONS_TABLE}}

{{PENDING_INTAKE}}

### Verification and Peer-Review Frontier

No 2025–2026 asymptotic theorem on this page carries human peer review or a retained
human oversight record (`V4/C4`). Both standing two-sided
orders—$W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$ and $c^*(k) = \Theta(k^{3/8})$—pair
Lean-checked ineffective lower bounds (`V3/C3`) with unrefereed upper bounds (neither
standing upper bound is formalized in a proof assistant).
Short-wall local Lean replays can promote Daniel `#1245`, Bian `#1143`, Karakuş `T-386`,
and `T-395` Lean (`think-iie2`). Although `T-424`–`T-427` and Wave 2B (`T-437`, `T-439`,
`T-442`, `T-443`) closed $c = 4\ldots 7$ at `V3/C3` above threshold and `T-383`/`T-455`
closed $n = 18$ at `V3/C3`, heavy independent replays remain pending for direct covers
`T-081` and `T-298`, Hosono `T-180`, Vachharajani `T-428` (`#1306` Lean $c = 6$) and
`T-444` (`#1331` Lean $c = 7$ cells), Lee `T-385` (`#1142` HOL Light $s(12) = 4$),
Bystrov `T-451` (`#1293` Lean $s(18)$), and Hosono `T-452` (`#1297` Lean $n = 11$ eight
layouts).

### Retracted Proofs and Historical Errata

Documented defects and folklore constants are kept visible here so neither human readers
nor automated tools repeat them as standing bounds.

{{ERRATA_TABLE}}

<p class="site-action-row site-more"><a class="site-action" href="frontier.html">Frontier Survey{{ARROW_RIGHT}}</a><a class="site-action" href="results.html">All Results{{ARROW_RIGHT}}</a><a class="site-action" href="atlas.html">Visual Atlas{{ARROW_RIGHT}}</a><a class="site-action" href="verification.html">Verification{{ARROW_RIGHT}}</a></p>

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
