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

<h2 id="wasted-space" class="site-title">1. Wasted Space $W(x)$</h2>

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

<h2 id="deficiency" class="site-title">2. Deficiency $c^*(k)$ (Just Below Integers)</h2>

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

### Small-$k$ Deficiency Staircase

{{CSTAR_STAIRCASE}}

### Asymptotic and Uniform Bounds on $c^*(k)$

{{CSTAR_TABLE}}

### Fixed-Deficit Exact Families $s(k^2 - c) = k$

For small fixed deficits $c$, exact periodic covers and certificate chains establish
$s(k^2 - c) = k$ for every $k$ above a threshold—the finite face of Friedman’s
Conjecture 1.

{{FIXED_DEFICIT_TABLE}}

<h2 id="behavior-of-sn" class="site-title">3. Behavior of $s(n)$ Across Rows</h2>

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

### Just Above Integer Squares ($\delta_k = s(k^2 + 1) - k$ and $s(k^2 + m) - k$)

{{ABOVE_INTEGER_TABLE}}

{{PENDING_INTAKE}}

### Universal Finite-$n$ Bounds, Transfer Laws, and Classical Families

{{SN_THEOREMS_TABLE}}

<h2 id="general-theorems" class="site-title">4. Other General Theorems</h2>

Beyond large-$n$ asymptotics, structural theorems govern attainment, algebraic degree
and Galois groups, local second-order rigidity versus positive-dimensional optimal
moduli spaces, continuous LP duality and method obstructions, and adjacent piercing and
hitting problems.

{{GENERAL_THEOREMS_TABLE}}

{{RELATED_ADJACENT_RESULTS}}

<h2 id="open-problems" class="site-title">5. Open Problems, Verification Gaps, and Historical Errata</h2>

The open-problems register below combines classical questions (Erdős–Graham,
Chung–Graham, Friedman DS7, Kearney–Shiu, Bui, Bašić–Slivková, Caoduro–Sebő, Wegner)
with the taxonomy, scope badges, and Lean proposition links from Evan Daniel’s
[Open Problems and Conjectures](https://evand.github.io/square-packing/problems.html)
and
[`Sqpack/Conjectures.lean`](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean),
updated against this repository’s verified December 2026 record.

{{OPEN_QUESTIONS_TABLE}}

### Verification and Peer-Review Frontier

No 2025–2026 asymptotic theorem on this page carries human peer review or a retained
human oversight record (`V4/C4`). Both standing two-sided
orders—$W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$ and $c^*(k) = \Theta(k^{3/8})$—pair
Lean-checked ineffective lower bounds (`V3/C3`) with unrefereed upper bounds
(unformalized for $W(x)$). Short-wall local Lean replays can promote Daniel `#1245`,
Bian `#1143`, Karakuş `T-386`, and `T-395` Lean (`think-iie2`), whereas heavy replays
remain pending for `T-081`, `T-298`, `T-180`, and Vachharajani `#1306`.

### Retracted Proofs and Historical Errata

Documented defects and folklore constants are kept visible here so neither human readers
nor automated tools repeat them as standing bounds.

{{ERRATA_TABLE}}

<p class="site-action-row site-more"><a class="site-action" href="frontier.html">Frontier Survey{{ARROW_RIGHT}}</a><a class="site-action" href="results.html">All Results{{ARROW_RIGHT}}</a><a class="site-action" href="atlas.html">Visual Atlas{{ARROW_RIGHT}}</a><a class="site-action" href="verification.html">Verification{{ARROW_RIGHT}}</a></p>

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
