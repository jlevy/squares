# Joost de Winter’s Exact Sides for 30 Counts Below 325 (#1385): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1385](https://github.com/jlevy/squares/issues/1385) (“Exact sides for the current
packings at 30 counts below 325”, filed 2026-12-23T12:08:44Z by Joost de Winter,
`@JoostdeWinter`; relates to #811; claims no new bounds).

| Pinned object | Identity |
| --- | --- |
| Repository | [JoostdeWinter/square-packing@f6ec49eba070](https://github.com/JoostdeWinter/square-packing/tree/f6ec49eba0703723670319d6638c524e2d33e554), commit `f6ec49eba0703723670319d6638c524e2d33e554`, root tree `58f8e88267f0d2b0731e7588c5368b077e1d1c0c` |
| Licence | MIT (`LICENSE`, 1,072 bytes, SHA-256 `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`, `Copyright (c) 2026 Joost de Winter`); archive code MIT, archive data CC BY 4.0 |
| Archive | `attachments/exact-sides-30.zip` (3,201,036 bytes), SHA-256 `adeb0fed762b70f1116187611df4e6ce9267aa89791064979a03ade65c8cb643`; 103 extracted files; internal `SHA256SUMS` covers all 102 other files (`102/102 OK`) |
| Key checker digests | `check.py`, `second_check.py`, `quick/{axes,bands,cosines,formulas_all,reject,wheels}.py`, `systems/{check,dual,formulas,poly,span}.py`, `three/check.py`, `earlier/pinwheels/check.py`, `earlier/bands/{check127,check299,three_angles}.py` — all 103 digests pinned in `custody.json` |

**Reviewer:** Gemini, run as a blind Stage 4 mathematical review and independent local
replay lane. Issue #1385 and `README.md` disclose that GPT-6.3 Astra (OpenAI Codex)
derived the equations, proofs, and main checkers, and Claude Opus 5.6 (Anthropic)
assembled the archive, added exact formula checks at 211 and 308, and wrote
`second_check.py`. This review lane belongs to a third distinct AI system family with
zero overlap with either producer model family.
No tracked file in `squares` was modified; only compact OR-18 receipts (`SUMMARY.json`,
`custody.json`, `replay_receipts.json`, `mutants_receipt.json`, and this review) are
staged. This is not a human oversight record.

## Summary for the Author

**Verdict: accept at `V3/C3` (`S3`, kind `exact-side`), confirmed as independently
re-implemented after reading the producer’s code (`clean_room: false`, zero shared code
or trial preconditioners) plus isolated local replay of the producer’s own checkers.
Zero blocking, major, or minor findings; five informational notes (F1–F5).**

- **All four mathematical claims hold across all 31 packings (30 counts below 325,
  including both `110listed` and `110` from #1372).** Line-by-line audit of `PROOF.md`,
  `FORMULAS.md`, `check.py`, `second_check.py`, and all 16 supporting Python modules
  found zero interval-rounding errors, sign slips, missing cases, or soundness gaps in:
  (1) exact integer Krawczyk root isolation (existence and uniqueness in a box of radius
  $10^{-160}$ to $10^{-330}$), (2) complete geometric feasibility across all 5,934
  squares, 642,429 unordered pairs, and 23,736 walls, (3) strict local minimality within
  the active coordinates of each reduced contact model (both first-order positive
  multipliers across 26 packings and second-order positive reduced curvature across 5
  packings), and (4) exact rational side formulas in at most three half-angle tangents.
- **Full local replay passed verbatim.** Under Python 3.14.7 (`-IB`):
  - `check.py` passed all 31 packings (5,934 squares, 642,429 pairs, 23,736 walls, 31
    reduced local minima, 31 short formulas) in `9.74 s` wall (`6.78 s` user CPU).
  - `check.py --reject` refused all `8/8` deliberate errors in `0.38 s` wall.
  - `second_check.py` independently rebuilt all 31 packings in `mpmath` at $\ge 200$
    digits in `2.15 s` wall (every smallest gap within rounding tolerance).
  - All 7 standalone pinwheel and band checkers (`earlier/pinwheels/check.py` at 211 and
    308, `three/check.py` at 155, 271, and 306, `earlier/bands/check127.py`, and
    `earlier/bands/check299.py`) passed verbatim.
- **Independent exact-interval reimplementation passed all 31/31 packings in
  `13.15 s`.** A standalone Python verifier sharing zero code and zero `trial*.json`
  preconditioners with the archive (computing its own `numpy` / 50-digit `mpmath`
  preconditioners and using exact arbitrary-precision integer interval arithmetic
  `[lo, hi]`) independently certified Krawczyk contraction
  ($\kappa \le 2.08 \times 10^{-9} \ll 1$, total step over radius
  $\le 5.00 \times 10^{-9} \ll 1$), outward-rounded interval geometry screening, and
  strict local minimality across all 31 packings, including an independent confirmation
  of $0.000056484 < d^2 L / d X_{118}^2 < 0.000056485$ at $n = 306$ via the inverse KKT
  block entry $(-B)_{118,118}$.
- **Symbolic formula, frontier, and witness audits match every claim.** All 31 formulas
  in `FORMULAS.md` match the checked polynomials identically (24/24 cosine systems, 5/5
  pinwheels including 211 and 308, 2/2 bands, plus the trigonometric identity
  $L = 6 + \cos\theta + (5 + \sin\theta)/\cos\theta$ at $n = 132$). Against the standing
  case files in `packing/frontier/n-*.md`, every one of the 30 listed exact sides lies
  strictly below the standing rational ceiling, with maximum absolute difference
  $4.1448 \times 10^{-15}$ at $n = 306$ ($\le 4.2 \times 10^{-15}$ as claimed; at all
  other 29 counts the difference is $\le 1.675 \times 10^{-19}$). Against the 30
  standing witnesses in `packing/witnesses/known-best/n-*.yaml`, 1-to-1 $D_4$ centre
  matching agrees to $1.691 \times 10^{-6}$ at $n = 306$ ($\le 1.7 \times 10^{-6}$) and
  $\le 2.785 \times 10^{-11}$ across the other 29 counts ($\le 3 \times 10^{-11}$).
- **12/12 independent negative mutant controls rejected.** Every adversarial mutation
  across box midpoints (`1e-185` shift), box radius inflation, contact constant shifts
  (`1e-12`), contact sign/multiplier flips (with contraction preserved), side shrinks
  (`1e-12`), a `1e-12` overlap between two non-touching free squares with all 30 contact
  equations untouched, formula coefficient corruptions (`n = 132` and `n = 211`),
  rounding-direction tampering (`n = 308`), and concave-saddle Hessian sign flips
  (`n = 208`) was strictly rejected.

## Claims by Status

*Decided* means independently verified by both line-by-line proof audit and our separate
exact-interval / symbolic program (sharing zero archive code or trial inverses).
*Replayed* means reproduced with the producer’s own scripts offline here.

| Claim of issue #1385 | Status | Result |
| --- | --- | --- |
| Unique isolated solution of contact equations in stated box (all 31 packings) | decided | true (exact integer `[lo, hi]` Krawczyk, independent preconditioners, $\max \kappa = 2.08 \times 10^{-9}$) |
| Complete geometric feasibility at the exact solution (5,934 squares, 642,429 pairs, 23,736 walls) | decided | true (outward-rounded fixed-point screening plus exact polynomial/ideal closure; zero float gaps) |
| Strict local minimum in active coordinates of each reduced contact model (31 packings) | decided | true (26 first-order positive-multiplier proofs + 5 second-order positive-curvature proofs; see F1) |
| Short exact rational formula in at most 3 half-angle tangents matches `FORMULAS.md` (31 packings) | decided | true (31/31 symbolic match + non-vanishing denominators on box; $n = 132$ trig identity exact) |
| Exact sides differ from standing listed sides by at most $4.2 \times 10^{-15}$ (30 listed counts) | decided | true (all 30 strictly below standing rational side; max diff $4.1448 \times 10^{-15}$ at $n = 306$) |
| Arrangements match standing witnesses under $D_4$ to $1.7 \times 10^{-6}$ (306) and $3 \times 10^{-11}$ (others) | decided | true (1-to-1 $D_4$ match: $1.691 \times 10^{-6}$ at 306, $\le 2.785 \times 10^{-11}$ at other 29) |
| `check.py`, `check.py --reject`, `second_check.py`, legacy standalone checkers, and `SHA256SUMS` pass | replayed | passed verbatim (`9.74 s`, `0.38 s`, `2.15 s`; `102/102` digests OK) |

## Mathematical Audit

### 1. Existence and Uniqueness in the Stated Box (Krawczyk Operator)

All three families verify the Banach contraction inequality for $G(y) = y - M F(y)$ on
the closed $\ell_\infty$ box $B(a, r) = \{y : \|y - a\|_\infty \le r\}$ purely in
arbitrary-precision integer arithmetic, with no trust placed in the floating-point or
stored preconditioner $M$:

$$\lvert (M F(a))_i \rvert + r \sum_j \sup_{y \in B} \lvert (I - M F'(y))_{ij} \rvert < r \qquad \text{for every } i.$$

Because every row sum $\kappa_i = \sup_{y \in B} \|(I - M F'(y))_i\|_1 < 1$, $G$ maps
$B$ strictly into its interior and is a strict $\ell_\infty$-contraction, yielding a
unique fixed point $y^* \in \operatorname{int}(B)$. Moreover
$\|I - M F'(y)\|_\infty < 1$ implies $M F'(y)$ is invertible everywhere on $B$, so both
$M$ and $F'(y^*)$ are invertible, and $G(y^*) = y^* \iff F(y^*) = 0$.

- **Cosine systems (24 packings; `quick/cosines.py`, `systems/check.py`):**
  `bound(f, x, r, D, d)` computes exact scaled midpoint values $D^d f(x/D)$ and outward
  monomial radii
  $\sum_t \lvert b_t \rvert (\prod_{i \in t}(\lvert x_i \rvert + r) - \lvert \prod_{i \in t} x_i \rvert)$,
  which is an exact triangle-inequality upper bound on
  $\sup_{y \in B} \lvert D^d (f(y/D) - f(x/D)) \rvert$ for degree $\le d$. Every
  polynomial has degree $\le 3$ (`bound(..., 3)`) and every partial derivative has
  degree $\le 2$ (`bound(..., 2)`). The upper-right block `R[:k, k:]` is checked to be
  identically zero and `eq[:k]` depends only on variables `0..k-1`, so the first $k$
  equations alone isolate the side-block coordinates (including $L = x_0$). Across all
  24 systems, producer contraction factors lie in
  $[6.16 \times 10^{-11}, 5.79 \times 10^{-10}]$, and our clean-room `[lo, hi]` interval
  verifier with independent `numpy` preconditioners gave
  $\kappa \in [4.01 \times 10^{-13}, 2.41 \times 10^{-10}]$.
- **Pinwheels (5 packings: 155, 211, 271, 306, 308; `quick/wheels.py`):** Every variable
  in $B$ satisfies $\lvert y_i \rvert < 20$ (`S = 10**170`, `r = 10**10`, real radius
  $10^{-160}$). Every contact polynomial has degree $\le 5$, and for $n = 306$ the KKT
  stationarity equations preserve degree $\le 5$ (removing one variable via
  differentiation and multiplying by a multiplier variable).
  The Hessian entrywise $\ell_1$ bound $H = 5 \cdot 4 \cdot 20^3 \max_p \|p\|_1$
  rigorously bounds $\|F_j'(y) - F_j'(a)\|_1 \le H r_{\text{real}}$ on
  $\lvert y_i \rvert \le 20$. The split test `2 * resid < r * Q * S^4` and
  `2 * (defect + ||M_k||_1 * r * H * S^3) < Q * S^4` implies
  $\lvert (M F(a))_k \rvert < r_{\text{real}}/2$ and $\kappa_k < 1/2$, hence strict
  contraction. Our clean-room verifier (ignoring `trial233.json` and `trial*.json`)
  confirmed all 5 pinwheels with
  $\kappa \in [1.33 \times 10^{-12}, 2.08 \times 10^{-9}]$.
- **Bands (2 packings: 127, 299; `quick/bands.py`, `earlier/bands/check{127,299}.py`):**
  Every variable satisfies $\lvert y_i \rvert < 32$ (`D = 10**250`, radius $10^{-242}$),
  and `quick/bands.py` uses the exact degree-5 Hessian bound
  $20 \cdot 32^3 \max_p \|p\|_1$ for Krawczyk contraction
  ($\kappa = 2.75 \times 10^{-30}$ at 127 and $7.22 \times 10^{-30}$ at 299; clean-room
  verifier with independent `numpy` preconditioners gave $\kappa = 3.17 \times 10^{-12}$
  and $9.67 \times 10^{-12}$). At $n = 299$, three exact 4-term linear polynomial
  identities among the 112 contact equations (`30-40+54-55 = 0`, `67-69+80-70 = 0`,
  `71-73+82-101 = 0`) are checked symbolically before removing dependent rows 55, 80,
  and 101 to obtain a square 109-by-109 system.

### 2. Geometric Feasibility (All 5,934 Squares, 642,429 Pairs, 23,736 Walls)

- **Fixed-point screening (`quick/axes.py`):** With $H = 10^{20}$,
  `rounded(a, w, scale)` asserts $w H \le \text{scale}$ and floors `a * H // scale`,
  guaranteeing each rounded coordinate `(x, y, c, s)` lies within $[-1/H, 2/H)$ (hence
  error $\le 2/H$) of its true value throughout $B$. For walls, four terms each
  contribute at most $2/H$, so `side + e * (coord - offset) - |c| - |s| > 8` proves
  strict wall clearance.
  For pairs, binning at $4H$ and testing $\lvert \Delta x \rvert \le 3H + 4$ and
  $\lvert \Delta y \rvert \le 3H + 4$ visits every pair whose true centres could lie
  within $3 > 2\sqrt{2}$ in both coordinates.
  For close pairs, the projection-versus-reach error is bounded by
  $(20 + 16 + 64/H)/H < 64/H$, so `abs(z) > size + 64*H` proves strict separation and
  `abs(z) + 64*H < size` proves strict violation of that separating line throughout $B$.
- **Exact close-case resolution:** Every unresolved wall or pair gap is evaluated as an
  exact polynomial on $B$. It is accepted only when its exact lower bound on $B$ is
  strictly positive, or when it is identically zero, an explicit equation of the system
  (up to sign), or an exact rational member of the polynomial ideal generated by the
  system (`systems/span.py`, using exact `Fraction` Gaussian reduction).
  No small rounded residual is ever treated as zero.
- **Band variation bound audit (F3):** In `quick/bands.py`, wall and pair strictness
  thresholds (`10^{-235} = 10^7 \cdot 10^{-242}`) rely on the comment-level bound that
  each corner polynomial changes by at most $10^7 r$ on $B$. Independent symbolic
  computation across all polynomials at $n = 127$ and $n = 299$ confirmed worst-case
  gradient $\ell_1$-norm $\le 1{,}117$ and Hessian $\ell_1$-norm $\le 2{,}378$, giving a
  safety factor above $4{,}000\times$.

### 3. Strict Local Minimality in the Reduced Model

- **Necessary contact inequalities:** Wall inequalities hold unconditionally.
  For every pair contact used in the dual proof, the checker proves that all remaining
  separating edges (all 7 other directed axes for distinct angles, or all 3 others for
  shared angles) are strictly negative throughout $B$, hence strictly violated in a
  neighbourhood of $y^*$. Thus any nearby feasible packing in the reduced model must
  satisfy $f_i(y) \ge 0$ for every active contact (and $f_i(y) = 0$ for every circle
  equation $c^2 + s^2 - 1 = 0$).
- **First-order positive multipliers (26 packings):** Using exact Neumann-series
  enclosures
  $\|(J^{-1} - M)\|_\infty \le \|E\|_\infty \|M\|_\infty / (1 - \|E\|_\infty)$ (and one
  exact midpoint refinement step $(I + E_a) M$ at $n = 105$ and $n = 272$, algebraically
  verified term by term, needed because $n = 105$ has smallest multiplier
  $\approx 2.55 \times 10^{-10}$), the checker proves $J^T \lambda = e_0$ with
  $\lambda_i > 0$ for every contact.
  Three special subcases are all sound:
  - At $n \in \{180, 181, 238\}$, one additional necessary contact
    $f \in \langle E \rangle$ is assigned a fixed rational weight $\mu = a / 10^8 > 0$,
    and interval arithmetic proves every remaining multiplier
    $(e_0 - \mu \nabla f)^T J^{-1} > 0$.
  - At $n = 211$, omitting two zero-weight contacts (indices 6 and 29) only enlarges the
    feasible set; proving strict local minimality on the remaining 28 contacts proves it
    on the full contact set.
  - At $n = 299$, restoring the three linearly dependent contacts (`55, 80, 101`) using
    their verified exact identities shifts all 112 multipliers simultaneously into
    strictly positive intervals while preserving $\sum \lambda_j \nabla E_j = e_0$.
- **Second-order positive curvature (5 packings: 176, 182, 208, 234, 306):** Where
  $\dim \ker J \in \{1, 2\}$, the KKT system includes $J^T \lambda = e_0$, all contact
  multipliers are verified strictly positive on $B$ (strict complementarity, forcing the
  critical cone to equal $\ker J$), and the Lagrangian Hessian
  $H = -\sum \lambda_i f_i''$ is proven positive definite on $\ker J$:
  - At $n \in \{176, 182, 208, 234\}$, the upper-right $v \times v$ block $B$ of the KKT
    Jacobian inverse
    $\mathcal{K}^{-1} = \begin{pmatrix} J & 0 \\ -H & J^T \end{pmatrix}^{-1}$ equals
    $-Z (Z^T H Z)^{-1} Z^T$ for any basis $Z$ of $\ker J$. Certifying a strictly
    positive diagonal entry ($\dim = 1$: 208, 234) or a strictly positive definite
    $2 \times 2$ principal minor by Sylvester’s criterion ($\dim = 2$: 176, 182) in $-B$
    proves $(Z^T H Z)^{-1} \succ 0$, hence $Z^T H Z \succ 0$.
  - At $n = 306$, `wheels.curvature` encloses the unit-normalized kernel vector
    $w \in \ker J$ ($w_{118} = 1$) via the last column of
    $\begin{pmatrix} J \\ e_{118}^T \end{pmatrix}^{-1}$ and evaluates
    $w^T H w = d^2 L / d X_{118}^2$ in exact integer interval arithmetic, proving
    $0.000056484 < d^2 L / d X_{118}^2 < 0.000056485$. Our clean-room verifier
    independently confirmed the same interval via $1 / (-B_{118,118})$ from the KKT
    inverse.

### 4. Short Formulas in at Most Three Angles

For each of the 24 cosine systems (`systems/formulas.py`), 5 pinwheels
(`quick/formulas_all.py`), and 2 bands (`earlier/bands/three_angles.py`), an affine
square subsystem of contacts in $L$ and intermediate positions yields $L = a/b$ by
Cramer’s rule in at most 3 half-angle tangents.
The checker verifies the exact polynomial identity $p b = q a$ and certifies that both
the Cramer denominator $b$ and formula denominator $q$ stay strictly away from zero on
$B$ (for cosine systems, proving $\lvert t(y) - \text{mid}/D \rvert < (3r + 1)/D$ for
$t = s/(1+c)$ with $c > 0$). Our independent symbolic audit confirmed 31/31 exact
matches between `FORMULAS.md` and the checked code/JSON, including
$L = 6 + \cos\theta + (5 + \sin\theta)/\cos\theta$ at $n = 132$, and the newly added
exact checks at $n = 211$ and $n = 308$.

## Findings

Zero **blocking**, zero **major**, and zero **minor** findings.
Five **note** items:

- **F1 (note) — Strict local minimality scope with non-core variables.** All 24 cosine
  systems have `side_block` $k < N$ (equations `k..N-1` place dependent squares or pin
  free/rattler coordinates to 50-digit rational constants), and all 5 pinwheels have 29
  to 96 unused `(X, T)` entries.
  Local minimality is proved strictly in the core/active variables (`0..k-1` or `idx`).
  For all reduced-model variables, this guarantees $L(y) \ge L(y^*)$ (no small movement
  can reduce $L$), with strict inequality $L(y) > L(y^*)$ whenever any core variable
  moves, while rattlers can move at fixed $L = L(y^*)$. This matches the author’s
  operational statement (“small movements that keep the shared angles and positions
  cannot reduce it”).
- **F2 (note) — Dead default entries in `systems/dual.py`.** `systems/dual.py` lines 224
  and 238 retain `157` and `304` in its `__main__` list although `root157.json` and
  `root304.json` are not in this archive.
  `check.py` calls `quick/cosines.py` directly and never invokes `systems/dual.py` as
  `__main__`.
- **F3 (note) — Hardcoded $10^7$ variation bound in band checkers.** `quick/bands.py`
  and `earlier/bands/check{127,299}.py` use a comment-level $10^7$ bound on corner
  polynomial gradient and Hessian norms rather than computing it per polynomial.
  Our independent symbolic audit verified true worst-case bounds $\le 1{,}117$
  (gradient) and $\le 2{,}378$ (Hessian), over $4{,}000\times$ below $10^7$, so
  soundness is unaffected.
- **F4 (note) — Minimal polynomials and `n = 110 (#1372)` scope.** As disclosed in
  #1385, minimal polynomials for $L$ are omitted (each $L$ is certified by Krawczyk root
  isolation plus a rational formula in $\le 3$ half-angle tangents).
  No new upper bound is claimed in #1385; the smaller packing at $n = 110$
  (`10.994566127502321755`, $2.217 \times 10^{-3}$ below standing `110listed`) is
  tracked separately in #1372.
- **F5 (note) — Model-family diversity and independence.** The archive credits OpenAI
  GPT-6.3 Astra and Anthropic Claude Opus 5.6; this review and its independent
  exact-interval reimplementation were produced by Gemini (distinct model family).

## Negative Mutant Controls

All 12 independent negative mutant controls (`mutants_receipt.json`) were strictly
rejected:

| ID | Mutation | Target | Outcome | Error reported |
| --- | --- | --- | --- | --- |
| `M1a` | Shift box midpoint by $10^{-185}$ | `systems/root68.json` | rejected | `ValueError: ('not a strict contraction', 0)` |
| `M1b` | Inflate box radius to $10^{-5}$ | `systems/root68.json` | rejected | `AssertionError: coordinate enclosure` |
| `M2` | Perturb contact equation constant by $10^{-12}$ | `systems/root103.json` | rejected | `ValueError: ('not a strict contraction', 0)` |
| `M3a` | Negate contact equation and inverse column (contraction passes) | `systems/root68.json` | rejected | `ValueError: ('contact necessity', 68)` |
| `M3b` | Negate Lagrange multiplier on 2nd-order case | `three/root306.json` | rejected | `ValueError: residual too large` |
| `M4a` | Shrink side $L$ by $10^{-12}$ on pinwheel | `three/root271.json` | rejected | `ValueError: residual too large` |
| `M4b` | Shrink side $L$ by $10^{-12}$ on band | `earlier/bands/n127.json` | rejected | `ValueError: pair` |
| `M5` | Tiny $10^{-12}$ overlap between two free squares (all 30 equations intact) | `earlier/pinwheels/root211.json` | rejected | `ValueError: pair 92 89` |
| `M6a` | Corrupt formula constant at $n = 132$ (`-12` to `-11`) | `systems/formulas.json` | rejected | `ValueError: ('identity',)` |
| `M6b` | Corrupt formula constant at $n = 211$ (`+1`) | `quick/formulas_all.py` | rejected | `ValueError: Cramer identity` |
| `M7` | Floor instead of ceiling on 18-place side at $n = 308$ | `sides.csv` | rejected | `AssertionError` |
| `M8` | Negate Hessian inverse block on 2nd-order case (concave saddle) | `systems/root208.json` | rejected | `ValueError: ('curvature', 208)` |

## Epistemic Classification Recommendation

- **Verification / Confirmation:** **`V3/C3`** (`interval-certified` / exact integer
  Krawczyk root isolation, exact polynomial/ideal geometric feasibility, exact
  Neumann-series and Sylvester local-minimality certificates, and exact Cramer side
  formulas; confirmed as independently re-implemented after reading the producer’s code
  with zero shared code or trial preconditioners, plus isolated replay of the producer’s
  own checkers and 12/12 negative mutant controls).
  Advancing to `V4/C4` requires a second distinct adversarial AI review and a retained
  human oversight record.
- **Significance / Kind / Novelty:** **`S3`** (*substantive machine audit / exact-side
  corpus completion across 30 counts below 325*), kind **`exact-side`**, novelty
  **`apparently-novel`** (for the exact algebraic contact-system isolations, short
  formulas, and local-minimality proofs; underlying arrangements remain credited to
  their listed finders and improvers).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
