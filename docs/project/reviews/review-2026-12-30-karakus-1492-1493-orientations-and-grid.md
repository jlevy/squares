# Hakan Karakuş’s Orientation Hierarchy, Explicit Q-005 Bounds, and Above-Integer Grid Threshold (#1492 and #1493): Blind Stage 4 Review

**Date:** 2026-12-30 UTC. **Subjects:** the two issues
[#1492](https://github.com/jlevy/squares/issues/1492) (pending intake `A-048`, bead
`think-9mpy`, bearing on `A-045`, `Q-005`, and `Q-021`) and
[#1493](https://github.com/jlevy/squares/issues/1493) (pending intake `A-032`, bead
`think-hd1g`, bearing on `Q-015` and answering finding F5 of
[`review-2026-12-14-evand-1245-above-integer-lean.md`](review-2026-12-14-evand-1245-above-integer-lean.md))
by Hakan Karakuş (`Hakkush-07`). Both issues pin commit
`67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` of
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8)
(Lean 4.36.0, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, Apache-2.0 for Lean
code and CC BY 4.0 for manuscripts; `vendor/evand/` MIT).

**Reviewed at:** base commit `8341927b10` and pinned upstream commit
`67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (retained partially in
[`packing/resources/web/karakus-1491-1494-2026-12-28/`](../../../packing/resources/web/karakus-1491-1494-2026-12-28/README.md)
and read whole from a blob-filtered clone outside the worktree).

**Reviewer:** Gemini (Google DeepMind), an AI reviewer at the strongest tier, extra-high
reasoning, blind Stage 4 review lane `lane-r1492-1493-1230` (beads `think-9mpy` and
`think-hd1g`). This lane read only the GitHub issues, the retained snapshot, the pinned
upstream commit as data, and the published frontier registers; it did not read
`packing/campaign/result-requests.yaml` or any import-lane notes, and it ran no upstream
code. Its clean-room Python scripts and verification receipts live in
[`packing/resources/web/karakus-1492-1493-review-2026-12-30/`](../../../packing/resources/web/karakus-1492-1493-review-2026-12-30/README.md).
No human has reviewed this report, and no local Lean build or kernel replay ran here
because Lean and `elan` are not installed in this environment.

## Summary for the Author

**Both #1492 and #1493 pass blind mathematical, Lean-statement, and static-closure
review with zero Blocking and zero Major findings.** Every claimed Lean declaration
matches the repository’s square-packing definitions without vacuity or hidden
hypotheses, all 1,411 modules in the union import closure carry zero kernel-escape
tokens, and every explicit algebraic constant, numerical margin, and 2D geometric
construction checked out in clean-room Python verification.
Because Lean 4.36.0 is not installed in this environment, local `lake build` and kernel
replay did not run here, so both issues land at **V3/C1 (S4)** pending selective or full
local Lean replay for **V3/C3**.

### Issue #1492 Verdict (`A-048`, `A-045` Subsumption, `Q-005`, `Q-021`)

**Verdict:** **PASS at V3/C1 (S4)** (awaiting local Lean 4.36.0 build and kernel replay
for V3/C3); **0 Blocking, 0 Major, 1 Minor (F2), 4 Notes (F4, F5, F7, F8).** **`A-045`
is completely subsumed and strictly strengthened at `67b915fc4a47`.**

| Check | Result for #1492 (`A-048`) |
| --- | --- |
| Primary Lean modules | `NonintegerOptima/*`, `CompressionAngles/*`, `FixedOrientations/Improvement`, `Chords`, `TwoOrientationLower`, `Orientations`, `TwoOrientations`, `TwoOrientationAbove`, `TwoOrientationBelow`, `OrientationThreshold`, `SharpWaste/Gap/Strict`, `ThreeAngles`, `Finite/Goebel/Upper` |
| Statements faithful to packing model | Yes (48 of 48 audited public declarations; no vacuity, real exponents, exact `orientation` mod $\pi/2$ and `inclination` in $[0, \pi/4]$) |
| `A-045` subsumption | Complete: `Orientations.lean` retains $W_2(L) \le 36 L^{2/3}$ ($L \ge 4{,}000{,}000^3$), $W_3(L) \le 1800 L^{3/5}$ ($L \ge 2000^5$), and $W(L) \le 1800 L^{3/5}$ ($L \ge 2000^5$) verbatim; `TwoOrientations.two_orientation_all_sides` strengthens $W_2$ to $5 L^{2/3}$ for all $L \ge 0$ |
| Q-005 all-$L > 0$ splice | Arithmetically verified ($5 \cdot 2000^{1/3} = 50 \cdot 2^{1/3} < 63 < 1800$; exact integer check $250{,}000 < 250{,}047$); proved in issue prose, not as a single Lean theorem (F2) |
| Static closure (`1492_q005_explicit`) | 104 modules, 18,855 lines, 0 `vendor/evand/` modules, 0 `SharpWaste` modules, 0 escape tokens |
| Static closure (`1492_core_no_sharp`) | 264 modules, 51,273 lines, 7 `vendor/evand/` (`AboveInt.*`) modules, 0 `SharpWaste` modules, 0 escape tokens |
| Static closure (`1492_sharp_gap`) | 1,203 modules, 129,753 lines, 4 `AboveInt.*` modules, 1,060 `SharpWaste`/`ThreeAngles`/`FourAngles`/`Row` modules, 0 escape tokens |
| `Axioms.lean` and `Signatures.lean` | 48 of 48 in `Axioms.lean` (all `[propext, Classical.choice, Quot.sound]`); 48 of 48 in `Signatures.lean` |
| Local Lean build / kernel replay | Not run here (Lean/`elan` absent; trust boundary F8) |

### Issue #1493 Verdict (`A-032`, `Q-015`)

**Verdict:** **PASS at V3/C1 (S4)** (awaiting local Lean 4.36.0 build and kernel replay
for V3/C3); **0 Blocking, 0 Major, 1 Minor (F1), 4 Notes (F3, F4, F6, F8).** Positively
confirms that the order bounds, exact grid plateau, Gerko Theorem 3(a), and uniform
additive gap are **completely independent** of the sharp coefficient $A = 10/3^{3/5}$
and the `SharpWaste`/`Transition` machinery.

| Check | Result for #1493 (`A-032`) |
| --- | --- |
| Primary Lean modules | `GridThreshold` (plus `GridThreshold/*`), `OrientationThreshold`, `AboveGridWaste`, `Finite/UniformGap`, `Transition` (plus `Transition/*`) |
| Statements faithful to packing model | Yes (17 of 17 audited public declarations; no vacuity, unconditional upper bound via `Orientations.minimumWaste_three_fifths_upper`) |
| Independence of order bounds from sharp $A$ | Positively confirmed on the parsed import graph: `1493_order_and_gap` imports 0 modules from `SharpWaste`, `Transition`, `Row`, `FourAngles`, or `ThreeAngles` (matching `verification/Imports.lean#L43-L51`) |
| `vendor/evand/` dependence | Both `1493_order_and_gap` and `1493_transition_sharp` import the 7 `AboveInt.*` modules from `vendor/evand/above-int/` (Daniel’s `dcf08a68`, MIT): signed tile inequality, `nonSlitWaste`, and `SlitStability`. Neither imports `vendor/evand/Sqpack/` |
| Static closure (`1493_order_and_gap`) | 228 modules, 46,306 lines, 7 `AboveInt.*` modules, 0 `SharpWaste`/`Transition` modules, 0 escape tokens |
| Static closure (`1493_transition_sharp`) | 884 modules, 106,853 lines, 7 `AboveInt.*` modules, 650 `SharpWaste`/`Transition`/`Row`/`FourAngles` modules, 0 escape tokens |
| `Axioms.lean` and `Signatures.lean` | 16 of 17 in `Axioms.lean` (`minimumWaste_above_grid` omitted; its wrapper `above_grid_waste` is present); 15 of 17 in `Signatures.lean` (`minimumWaste_above_grid` and `minimumWaste_above_grid_of_obstruction` omitted; F6) |
| Local Lean build / kernel replay | Not run here (Lean/`elan` absent; trust boundary F8) |

Three operational highlights for the author and owner:

- **Stronger formalization than manuscript in `GridThreshold/StrictSign.lean`.** The
  manuscript `papers/one-more-square-above-a-grid.tex` proves the near-origin tile
  positivity by a compactness dichotomy, whereas `GridThreshold/StrictSign.lean` and
  `GridThreshold/FourCorners.lean` replace that step with an explicit quantitative
  threshold (`retentionThreshold = 10^{-12}`) and a Jacobian-1 four-corner area-matching
  map. Clean-room 2D quadrature confirms all four tile regimes, including an explicit
  exceptional tile with mass below 1 confirming why `nearGridLine` is necessary.
- **One manuscript sentence lags the Lean proof (F1).** Line 70 of
  `papers/one-more-square-above-a-grid.tex` still states that Lean takes the cited
  $O(x^{3/5})$ waste estimate as an input for the upper bound, whereas
  `OrientationThreshold.lean#L179-L183` (`minimumSide_extra_upper`) now proves it
  unconditionally from `Orientations.lean#L152`.
- **Two prose deductions are valid corollaries without standalone Lean wrappers (F2,
  F3).** Issue #1492’s all-$L > 0$ corollary $W(L) \le W^{(3)}(L) \le 1800 L^{3/5}$ and
  issue #1493’s Remark 29 corollary $W(x)/(x\varepsilon) = 2 - \varepsilon/x \to 2$ both
  follow by one- or two-line arithmetic from formalized theorems; both are candidly
  presented as deductions rather than named declarations.

## Scope

**In scope:**

- All mathematical and Lean claims of `#1492` (`A-048`), checking complete subsumption
  of `A-045` and bearing on `Q-005` and `Q-021`.
- All mathematical and Lean claims of `#1493` (`A-032`), including independence from the
  sharp coefficient $A = 10/3^{3/5}$, exact dependence on `vendor/evand/`, Gerko’s
  Theorem 3(a) and Remark 29, and bearing on `Q-015`.
- Every core model definition and every advertised public Lean declaration (48 for
  `#1492`, 17 for `#1493`), plus `verification/Axioms.lean`,
  `verification/Signatures.lean`, `verification/Imports.lean`, `docs/orientations.md`,
  `docs/adding-squares.md`, `docs/verification.md`, and the six corresponding LaTeX
  manuscripts under `papers/`.
- Full static import-closure and kernel-escape audits (`devtools.lean_closure`) across
  11 module groups covering 1,411 reachable modules (158,654 lines), single-pass
  comment-stripped directive scans (`set_option`, macros/notations/elaborators,
  `instance`, nonstandard axiom tokens), byte-for-byte custody checks against the 136
  retained files in `karakus-1491-1494-2026-12-28`, and clean-room Python algebraic,
  numerical, SAT-geometric, and 2D-quadrature verifications.

**Out of scope:**

- Issue `#1491` (`A-047`, uniform sharp leading waste $W(k+r) = 2\min\{kr,
  A(1-r)^{2/5}k^{3/5}\} + o(k^{3/5})$ across the full interval $r \in [0, 1]$) except
  where `#1492` (`SharpWaste.Gap.strict_comparison`, `ThreeAngles`) and `#1493`
  (`Transition`) invoke its exported theorems.
- Issue `#1494` (`T-584`, `T-585`, finite lower bounds), `#1446`
  (`Goebel/Cutoffs.lean`), and `#1505` (`A-049`/`A-050` at a later commit).
- Local Lean compilation (`lake build`), `#print axioms` execution, or independent
  kernel replay (`replayFromImports` / `nanoda_bin`), because Lean and `elan` are not
  installed in this environment.

## Statement and Model Audits

### Core Packing and Orientation Definitions

Every core definition in `SquarePacking/Geometry/Basic.lean`,
`SquarePacking/Deficiency/Basic.lean`, `SquarePacking/Geometry/AngularEnergy.lean`,
`SquarePacking/Geometry/LocalOrientation.lean`,
`SquarePacking/WastedSpace/UniformWaste.lean`,
`SquarePacking/WastedSpace/Orientations.lean`, and
`SquarePacking/WastedSpace/CompressionAngles/Interval.lean` matches the repository’s
standard Euclidean unit-square packing model:

- **Squares and packings (`Geometry/Basic.lean`).** `UnitSquare` holds a real center
  `center : ℝ × ℝ` and an unrestricted real angle `angle : ℝ`. `closedTile` is the image
  of $[-1/2, 1/2]^2$ under rotation by `angle` and translation by `center`; `openTile`
  is the image of $(-1/2, 1/2)^2$ and is proved equal to `interior closedTile`
  (`interior_closedTile`). A `Packing ι a b` maps `i : ι` to `tile i : UnitSquare` with
  `closedTile ⊆ rect a b = [0, a] × [0, b]` and pairwise disjoint `openTile`. This
  matches the repository’s definition of $s(n)$, $N(x)$, and $W(x)$ exactly.
- **Unrestricted extremal functions (`Geometry/Basic.lean`, `Deficiency/Basic.lean`).**
  `packingNumber a b` is the supremum of `n : ℕ` admitting a `Packing (Fin n) a b`
  (attained by `packingNumber_attained`), `minimumWaste x = x^2 - packingNumber x x`,
  and `minimumSide n = sInf {L ≥ 0 | Nonempty (Packing (Fin n) L L)}` (attained by
  `minimumSide_attained`).
- **Orientations and inclinations (`LocalOrientation.lean`, `AngularEnergy.lean`,
  `Orientations.lean`).** `orientation θ = ↑(4 * θ) : Real.Angle` identifies angles
  modulo $\pi/2$ (exact square symmetry).
  `inclination q = |((4 * q.angle : ℝ) :
  Real.Angle).toReal| / 4 ∈ [0, π/4]` further identifies $+\theta$ and $-\theta$ modulo
  $\pi/2$, so every lower bound on distinct inclinations (`NonintegerOptima.distinct`,
  `CompressionAngles.optimal_inclinations`) is strictly stronger than the same lower
  bound on distinct orientations modulo $\pi/2$.
- **Orientation-restricted extremal functions (`Orientations.lean`,
  `CompressionAngles/Interval.lean`).** `P.UsesAtMost m` means there is a `Finset
  Real.Angle` of cardinality $\le m$ containing `orientation (P.tile i).angle` for all
  `i`. `orientationPackingNumber m L` is the largest `n` admitting such a packing in
  $[0, L]^2$, `orientationWaste m L = L^2 - orientationPackingNumber m L`, and
  `CompressionAngles.side j n = sInf {L ≥ 0 | ∃ P : Packing (Fin n) L L, P.UsesAtMost j}`
  is proved attained for every $j \ge 1$ (`NonintegerOptima.side_attained`, handling
  angle collisions in compact limits without losing the cardinality bound).
- **Exponents and quantifiers.** All fractional powers use real `Real.rpow` (`(2 / 5 :
  ℝ)`, `(3 / 5 : ℝ)`, `(2 / 3 : ℝ)`, `(3 / 8 : ℝ)`, `(1 / 3 : ℝ)`), never truncated
  integer division. All existential constants sit outside `∀ᶠ k in Filter.atTop` or
  `∀ k ≥ K`, so constants are genuinely uniform.

### Audit of #1492 Declarations (`A-048`, `A-045`, `Q-005`, `Q-021`)

All 48 audited public declarations of `#1492` are faithful and non-vacuous:

1. **Exact characterization of two-orientation optima (`NonintegerOptima/Optimal.lean`,
   `Exceptions.lean`).** `NonintegerOptima.exact_optimum` (`Optimal.lean#L49`) proves
   `∀ᶠ n, CompressionAngles.side 2 n = minimumSide n ↔ ∃ k : ℕ, minimumSide n = k`.
   `NonintegerOptima.distinct` (`Exceptions.lean#L110`) proves that every large
   noninteger optimum has at least three distinct inclinations, derived from
   `NonintegerOptima.exceptions` (`Exceptions.lean#L79`), which shows that outside any
   two inclinations $S$ at least $c \cdot U(k, r)$ tiles remain, where
   $U(k, r) = \max(\sqrt{k}, (k^2 r)^{1/3})$.
2. **Sharp waste orders by orientation count (`Chords.lean`, `TwoOrientationLower.lean`,
   `Orientations.lean`, `TwoOrientations.lean`, `TwoOrientationAbove.lean`,
   `TwoOrientationBelow.lean`, `FixedOrientations/Improvement.lean`).**
   - One orientation: `one_orientation_linear` (`Chords.lean`) proves
     $W^{(1)}(k + r) = \Theta_r(k)$ for every fixed $r \in (0, 1)$, and
     `one_orientation_grid_plateau` (`OrientationThreshold.lean`) gives exact grid count
     $N^{(1)}(k + r) = k^2$ on $0 \le r < 1/2$ for large $k$.
   - Two orientations: `two_orientation_two_thirds` (`TwoOrientationLower.lean#L110`)
     and `two_orientation_above_bounds` (`TwoOrientationAbove.lean#L81`) give
     $W^{(2)}(k + r) = \Theta(\min(kr, k^{2/3}))$; `two_orientation_below_bounds`
     (`TwoOrientationBelow.lean`) gives $W^{(2)}(k - r) = \Theta(\max(\sqrt{k},
     (k^2 r)^{1/3}))$; `two_orientation_extra_lower`/`upper`
     (`OrientationThreshold.lean`) give $s^{(2)}(k^2 + 1) - k = \Theta(k^{-1/3})$; and
     `two_orientation_compression_bounds` gives strict-compression deletions
     $\Theta(k^{1/2})$.
   - Three orientations: `three_orientation_upper` (`Orientations.lean#L135`) and
     `orientationWaste_three_fifths` (`Orientations.lean`) give
     $W^{(3)}(k + r) = \Theta_r(k^{3/5})$; `three_orientation_extra_upper` gives
     $s^{(3)}(k^2 + 1) - k = \Theta(k^{-2/5})$; `CompressionAngles.three_bounds` and
     `three_explicit` (`CompressionAngles/Three.lean`, `Explicit.lean`) give
     strict-compression deletions $\Theta(k^{2/5})$, with explicit upper bound
     $\min(20 k^{2/5}, 15.24 k^{2/5} + 54 k^{1/5})$ for all $k \ge 1$.
   - Four orientations and the strict 3-vs-4 separation: `CompressionAngles.interval`
     (`Interval.lean#L53`) and `optimal_inclinations` (`Interval.lean#L108`) prove that
     for $18000 k^{3/8} \le m \le c k^{2/5}$,
     $k - 1 < \sqrt{n} \le s(n) \le s^{(4)}(n) < s^{(3)}(n) = k$ and every optimal
     packing of $n = k^2 - m$ squares uses at least four distinct inclinations.
     At fixed $r \in (0, 1)$, `SharpWaste.Gap.strict_comparison` (`Strict.lean#L156`)
     proves $\exists c > 1, \forall^\infty k, c \cdot W(k + r) \le W^{(3)}(k + r)$,
     while `three_orientation_excess_bound` (`ThreeAngles.lean`) bounds the ratio above
     by $1.0346$ (reflecting $(32/27)^{1/5} \approx 1.0345637$).
3. **Explicit Q-005 upper bounds and complete subsumption of `A-045`
   (`Orientations.lean`, `TwoOrientations.lean`, `Finite/Goebel/Upper.lean`).**
   - `two_orientation_upper` (`Orientations.lean#L124`): $W^{(2)}(L) \le 36 L^{2/3}$ for
     $L \ge 4{,}000{,}000^3$ (verbatim `A-045` theorem).
   - `two_orientation_all_sides` (`TwoOrientations.lean#L42`):
     $W^{(2)}(L) \le 5 L^{2/3}$ for every real $L \ge 0$ (strictly strengthens `A-045`).
   - `three_orientation_upper` (`Orientations.lean#L135`): $W^{(3)}(L) \le 1800 L^{3/5}$
     for $L \ge 2000^5$ (verbatim `A-045` theorem).
   - `minimumWaste_three_fifths_upper` (`Orientations.lean#L152`):
     $W(L) \le 1800 L^{3/5}$ for $L \ge 2000^5$ (verbatim `A-045` theorem).
   - `Goebel.side_two` and `Goebel.side_three` (`Finite/Goebel/Upper.lean#L162`):
     $s^{(2)}(n) \le \sqrt{n} + 3 n^{-1/6}$ and
     $s^{(3)}(n) \le \sqrt{n} + 1000 n^{-1/5}$ for every $n \ge 1$.
   - Every theorem listed in pending intake `A-045` (`Orientations.lean` and
     `OrientationThreshold.lean`) is present verbatim or strictly strengthened at
     `67b915fc4a47`. `A-045` is therefore completely subsumed by `A-048`.

### Audit of #1493 Declarations (`A-032`, `Q-015`)

All 17 audited public declarations of `#1493` are faithful and non-vacuous:

1. **Order-sharp threshold and exact grid plateau (`GridThreshold.lean`,
   `OrientationThreshold.lean`).** `exists_gridWasteObstruction` proves there exist
   $c_0, \varepsilon_0 > 0$ such that any packing of $n > k^2$ squares in
   $[0, k + \varepsilon]^2$ with $0 < \varepsilon \le \varepsilon_0$ has waste
   $E \ge c_0 \varepsilon^{-3/2}$. From $2k\varepsilon + \varepsilon^2 \ge E$ follow
   `grid_plateau_two_fifths` ($N(k + r) = k^2$ and $W(k + r) = 2kr + r^2$ for all
   $0 \le r \le c k^{-2/5}$, $k \ge K$), `minimumSide_extra_lower`
   ($s(k^2 + m) - k \ge c(k^{-2/5} + m/k)$ for $1 \le m \le k$), and
   `minimumSide_one_more_two_fifths` ($s(k^2 + 1) - k \ge c k^{-2/5}$).
   `OrientationThreshold.minimumSide_extra_upper` (`OrientationThreshold.lean#L179`)
   supplies the unconditional matching upper bound
   $s(k^2 + m) - k \le C(k^{-2/5} + m/k)$ via
   `Orientations.minimumWaste_three_fifths_upper`, closing Q-015’s exponent at
   $\beta = 2/5$.
2. **Above-grid waste: Gerko Theorem 3(a) (`AboveGridWaste.lean`).** `above_grid_waste`
   (`AboveGridWaste.lean#L88`) proves uniformly for $0 \le r \le 1/2$ and large $k$ that
   $c\,w \le W(k + r) \le W^{(3)}(k + r) \le 3600\,w$ where $w = \min(kr, k^{3/5})$.
3. **Uniform additive gap (`Finite/UniformGap.lean`).** `uniform_gap` proves for any
   $0 < \eta < 2$ that for all large $k$ and every $1 \le m \le \eta k$, setting
   $n = k^2 + m$ and $y = k + m/(2k)$, both $c k^{-2/5} \le s(n) - y$ and
   $s(n) - \sqrt{n} \le 1000 k^{-2/5}$ (plus the matching two-orientation bound with
   $k^{-1/3}$ and constant 3), uniformly over $1 \le m \le \eta k$.
4. **Sharp transition and leading constant $A = 10/3^{3/5}$ (`Transition.lean`,
   `Transition/FirstExtra.lean`, `Transition/Beyond.lean`,
   `Transition/Sublinear.lean`).** With
   `FourAngles.sideCoefficient = (10 / 3) * 3^(2/5 : ℝ) = 10 / 3^(3/5)`,
   `critical_grid_uniform` and `critical_grid_exact` extend exact grid optimality to all
   $r \le b k^{-2/5}$ with $b < A$; `first_extra_limit` and `first_extra_asymptotic`
   prove $s(k^2 + 1) - k \sim A k^{-2/5}$; `critical_waste_limit` and
   `above_critical_waste_limit` prove $W(k + r_k)/k^{3/5} \to 2\min(c, A)$ (with $2A$
   beyond the critical scale, attained by four orientations); `sublinear_extra_limit`
   proves $(s(k^2 + m_k) - \sqrt{k^2 + m_k}) k^{2/5} \to A$ for every
   $1 \le m_k = o(k)$; and `critical_count_limit` proves
   $(s(k^2 + m_k) - k) k^{2/5} \to A + b/2$ when $m_k / k^{3/5} \to b$.

## Static Closure and Axiom Audits

Clean-room script
[`r1492_1493_static_audit.py`](../../../packing/resources/web/karakus-1492-1493-review-2026-12-30/programs/r1492_1493_static_audit.py)
ran `devtools.lean_closure` on 11 target module groups at commit
`67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (Lean `leanprover/lean4:v4.36.0`). Full
compressed receipts sit in `receipts/closure-*.json.gz` and the summary in
`receipts/static-audit-summary.json`.

| Closure Group | Modules | Lines | Bytes | External `Mathlib` | `vendor/evand` | `SharpWaste` / `Transition` / `Row` / `3-4Angles` | Escape Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1492_three_orientations_upper_only` | 96 | 17,761 | 919,690 | 143 | 0 | 0 | 0 |
| `1492_q005_explicit` (`Orientations`, `TwoOrientations`) | 104 | 18,855 | 971,949 | 170 | 0 | 0 | 0 |
| `1492_core_no_sharp` | 264 | 51,273 | 2,636,104 | 544 | 7 | 0 | 0 |
| `1492_sharp_gap` (`SharpWaste.Gap.Strict`, `ThreeAngles`) | 1,203 | 129,753 | 6,118,348 | 2,327 | 4 | 1,060 | 0 |
| `1493_above_grid_waste_only` | 120 | 28,004 | 1,493,817 | 202 | 4 | 0 | 0 |
| `1493_grid_threshold_only` | 123 | 31,161 | 1,686,845 | 199 | 7 | 0 | 0 |
| `1493_order_and_gap` (`GridThreshold`, `OrientationThreshold`, `AboveGridWaste`, `UniformGap`) | 228 | 46,306 | 2,397,108 | 448 | 7 | 0 | 0 |
| `1493_transition_sharp` (`Transition`) | 884 | 106,853 | 5,129,655 | 1,759 | 7 | 650 | 0 |
| `1493_all` | 893 | 108,044 | 5,187,025 | 1,779 | 7 | 650 | 0 |
| `1492_1493_union_with_gap` | 1,411 | 158,654 | 7,529,198 | 2,775 | 7 | 1,137 | 0 |

Key static-audit outcomes:

- **Zero kernel-escape tokens across all 1,411 modules.** Every closure has
  `missing = []` and zero occurrences of all 12 escape classes (`sorry`, `admit`,
  `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `native_decide`, `partial`,
  `noncomputable` escapes checked by `devtools.lean_closure`, plus comment-stripped
  scanning for `sorryAx`, `Lean.ofReduceBool`, and `Lean.trustCompiler`).
- **Independence claims positively verified.**
  1. `1492_q005_explicit` (`Orientations` and `TwoOrientations`) imports **zero**
     `vendor/evand/` modules and **zero** `SharpWaste`/`Transition`/`Row`/`FourAngles`
     modules (104 modules, 18,855 lines total).
  2. `1493_order_and_gap` (`GridThreshold`, `OrientationThreshold`, `AboveGridWaste`,
     `Finite.UniformGap`) imports **zero** modules from `SharpWaste`, `Transition`,
     `Row`, `FourAngles`, or `ThreeAngles`. This directly confirms `#1493`’s claim that
     $s(k^2 + 1) - k = \Theta(k^{-2/5})$, the exact grid plateau, Gerko Theorem 3(a),
     and the uniform additive gap are independent of the sharp coefficient
     $A = 10/3^{3/5}$ (matching the negative-import checks in
     `verification/Imports.lean#L43-L51`).
  3. `1492_core_no_sharp` (including `NonintegerOptima` and `CompressionAngles`) also
     imports **zero** modules from `SharpWaste`/`Transition`/`Row`/`FourAngles`.
- **Exact `vendor/evand/` boundary.** Only the 7 `AboveInt.*` modules copied verbatim
  from Evan Daniel’s `dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532`
  (`vendor/evand/above-int/`, MIT) enter `#1492` and `#1493`, specifically `AboveInt`,
  `CoarseAboveInteger`, `RigidityAboveInteger`, `SignedTileBound`, `SlitEnergy`,
  `SlitStability`, and `SqrtAboveInteger`. They provide the unperturbed slit-weight tile
  bound (`one_sub_integral_extraSquareTest_le_sq`), `nonSlitWaste`, and `SlitStability`.
  Neither `#1492` nor `#1493` imports `vendor/evand/Sqpack/`.
- **Comment-stripped directive scan over the 1,411-module union.**
  - `set_option`: 14 hits, every single one `set_option maxHeartbeats <N> in` (600,000
    to 1,600,000), all inside `SharpWaste/Gap/` and `SharpWaste/Spans/` (F7). Zero in
    `1492_q005_explicit`, `1492_core_no_sharp`, or `1493_order_and_gap`.
  - `notation`, `infixl`/`infixr`, `prefix`/`postfix`, `syntax`, `macro`, `macro_rules`,
    `elab`, `elab_rules`: **0 hits**.
  - `instance`: 11 hits, all benign (`Measure.IsAddHaarMeasure` local instances on
    `Point`, `Countable`/`Fintype` on small finite grid indices, and `SFinite` on
    `pathMeasure`).
  - Nonstandard axiom tokens (`sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler`,
    `implemented_by`, `extern`, `native_decide`): **0 hits**.
- **`verification/Axioms.lean` and `verification/Signatures.lean` audit.**
  `verification/Axioms.lean` contains 2,420 `#guard_msgs (whitespace := lax) in #print
  axioms` blocks, all 2,420 parsed cleanly with 0 name mismatches and 0 nonstandard
  axioms (every block records `[propext, Classical.choice, Quot.sound]`).
  - `#1492`: **48 of 48** audited public declarations appear in `Axioms.lean` and **48
    of 48** appear in `Signatures.lean`.
  - `#1493`: **16 of 17** audited public declarations appear in `Axioms.lean` and **15
    of 17** appear in `Signatures.lean` (see F6 for the two intermediate omissions).
- **Retained-snapshot custody check.** All 136 of 136 files retained under
  `packing/resources/web/karakus-1491-1494-2026-12-28/square-packing/` match their
  SHA-256 digests in the cloned checkout at `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8`
  byte for byte (with a 1-byte mutation negative control caught).

## Mathematical Re-Derivations

All numerical, algebraic, geometric, and quadrature checks were implemented from scratch
in Python 3.14 using exact `Fraction` arithmetic and 50-digit `mpmath` in
[`r1492_orientations_checks.py`](../../../packing/resources/web/karakus-1492-1493-review-2026-12-30/programs/r1492_orientations_checks.py)
and
[`r1493_grid_checks.py`](../../../packing/resources/web/karakus-1492-1493-review-2026-12-30/programs/r1493_grid_checks.py),
with negative controls in each suite.

### Issue #1492 Re-Derivations (`r1492-math-checks.json`)

1. **Q-005 all-$L$ splice and `Goebel.side_three` splice.**
   - For $L \ge 2000^5 = 3.2 \times 10^{16}$, `three_orientation_upper` gives
     $W(L) \le W^{(3)}(L) \le 1800 L^{3/5}$.
   - For $0 < L < 2000^5$, `two_orientation_all_sides` gives
     $W^{(3)}(L) \le W^{(2)}(L) \le 5 L^{2/3} = 5 L^{1/15} L^{3/5} < 5 \cdot 2000^{1/3} L^{3/5}$.
     Exact integer verification: $(5 \cdot 2000^{1/3})^3 = 50^3 \cdot 2 = 250{,}000 <
     250{,}047 = 63^3$ (margin 47), giving $5 \cdot 2000^{1/3} = 62.99605249\dots < 63 <
     1800$. Negative control: $62^3 = 238{,}328 < 250{,}000$ fails.
   - In `Goebel.side_three`, the crossover
     $2000^5 < 13^{15} = 51{,}185{,}893{,}014{,}090{,}757$ holds with margin
     $19{,}185{,}893{,}014{,}090{,}757$, and the small-$n$ splice coefficient satisfies
     $3\sqrt{13} \approx 10.8167 < 1000$.
2. **`TwoOrientations.two_orientation_all_sides` ($W^{(2)}(L) \le 5 L^{2/3}$ for all
   $L \ge 0$).** Re-derived `Goebel.Bands.above_grid_fits`
   (`NearIntegers.lean#L121-L185`) exactly: with $v = k^{1/3}$ and $t = (2k)^{1/3}$,
   $t^2 \le (8/5)v^2$ follows from $(8/5)^3 = 512/125 > 4$; for $1 \le t \le 3$,
   $\frac{25}{8}t^2 - (t^3 + 1) = \frac{1}{8}[(3 - t)(8t^2 - t - 3) + 1] > 0$; for
   $t > 3$ with $g = 3/t$,
   $\frac{25}{8}t^4 - t^2(2k + 2 - g)g = \frac{1}{8}[t^2(t^2 - 9) + (3t - 8)^2 + 8] > 0$;
   and for $0 \le L < 1$, $L^2 \le L^{2/3} \le 5 L^{2/3}$.
3. **Three-orientation staircase (`Staircase/Height.lean`, `Staircase.lean`,
   `Staircase/Upper.lean`).**
   - IVT sign changes in `slope_exists`: for all $x \ge 4$ and $h \in [x^2, x^2 + 1]$,
     $G(5/4) \le 0$ and $G(4) \ge 0$ verified exactly across
     $x \in \{4, 10, 4\times 10^6\}$.
   - `quintic_frame` cost bound (`Staircase.lean#L70-L92`): substituting $t \le 4/v^2$,
     $m \le 2v^2$, $h \le 2v^4$, and $p \le 3/v$ yields
     $2 v^5 t + 4(11 m^2 p + 50 h p) \le [2(4) + 4(132 + 300)] v^3 = 1736 v^3 \le 1800 v^3$
     (exact margin $64 v^3$).
   - Concrete 2D SAT geometry verification of an upper staircase layer
     (`Staircase/Upper.lean` formulas with $t = 1/40$, $r = 8$,
     $m_{\mathrm{demo}} = 12$): 104 tiles (sheared rows at angle
     $\gamma = \arccos(1 - t)$ plus upright columns), all 5,356 pairs disjoint to
     50-digit precision (minimum clearance $-8.55 \times 10^{-50}$, exact touching
     within rounding). Negative control: nudging tile 1 by $-10^{-4}$ yields clearance
     $-9.75 \times 10^{-5}$, caught immediately.
4. **`NonintegerOptima`, `CompressionAngles`, and `ThreeAngles`.**
   - `NonintegerOptima/Upper.lean`: $422 \times 16 = 6752$; for $x = k^{1/7}$,
     $(k/x^4)^3 x = k^{10/7} < k^{3/2} = (\sqrt{k})^3$; for $x = (k/r)^{1/11}$,
     $(k/x^4)^3 x = k^2 r$ identically; and $((k/2)^{1/33})^3 = (k/2)^{1/11} \le x$
     gives the uniform $k^{-1/33}$ relative decay in `NonintegerOptima.decay`.
   - `CompressionAngles.three_explicit`: on $1 \le t \le 12$,
     $\max_t (4\sqrt{2 t^5} + 2)/t^2 = 19.6098\dots \le 19.7$, and at $t = 12$,
     $15.24 \cdot 144 + 54 \cdot 12 = 2842.56 < 2880 = 20 \cdot 144$. Witness margins:
     $146 \cdot 1.01^2 = 148.9346 < 150$ (`three_witness`) and
     $17000 \cdot 1.01^3 = 17515.117 < 18000$ (`four_witness`).
   - `ThreeAngles`: $(32/27)^{1/5} = 1.0345637159\dots < 1.0346$ (negative control:
     $1.0345$ is strictly below the true ratio).

### Issue #1493 Re-Derivations (`r1493-math-checks.json`)

1. **Modified two-coordinate slit weight `gridTest ε p` (`GridThreshold/Weight.lean`,
   `StrictSign.lean`).**
   - With the continuous 1-periodic piecewise-linear axial profile $p$ vanishing on
     $\lvert t - j \rvert \le 3/25 = 0.12$ and equal to 1 on $[0.20, 0.80]$, exact mean
     $\int_0^1 p = 17/25 = 0.68 \ge 3/5$, and for $\varepsilon \le 0.12$ exact
     `retainedMean` $\mu = 0.68 / (1 - \varepsilon)$. Exact product integration confirms
     $\int_{[0, k+\varepsilon]^2} \mathrm{gridTest}\,\varepsilon\,p = k^2$.
   - Clean-room 2D breakpoint-split Gauss–Legendre quadrature over closed unit squares
     confirms all four regimes at $\varepsilon = 0.002$ (and $0.0005$ near origin):
     - Upright ($\theta = 0$): maximum error from exact unit mass across four
       translations is $6.66 \times 10^{-16}$.
     - Near-grid-line and off-grid-center ($\min d_i \le 0.10$, $\max d_i \ge 0.05$,
       $\theta \in \{0.002, 0.005, 0.009\}$): minimum measured
       $(\int_Q H - 1)/(\varepsilon \theta^2) = 12.6874 \ge 4$, matching
       `gridTest_explicit_margin` (whose proof uses $17/4 = 4.25 > 4$).
     - Near-origin ($\max d_i < 0.05$, $\varepsilon = 0.0005$): minimum excess
       $\int_Q H - 1 = +7.85 \times 10^{-9} > 0$, matching `gridTest_signed_margin`.
     - Exceptional ($\min d_i > 0.10$): at center $(0, 0)$, $\theta = 0.008$,
       $\varepsilon = 0.002$, $\int_Q H = 0.999996772635 < 1$, giving a strict deficit
       $3.23 \times 10^{-6} \le 808 \varepsilon \theta^2 = 1.034 \times 10^{-4}$. This
       serves as both a positive check of `gridTest_deficit_le` and a negative control
       proving `nearGridLine` is strictly necessary for $\int_Q H \ge 1$.
2. **Four-corner area matching and cell cancellation (`FourCorners.lean`,
   `StrictSign.lean`, `Cells.lean`).**
   - Exact rational check on $(c, s) = (4/5, 3/5)$ confirms that the four-corner map
     $(r, t) \mapsto (a + (s/c)(a - t),\, a + (c/s)(a - r))$ preserves $u = cr - st$
     identically, shifts $v = sr + ct$ by $\xi/s + \zeta/c > 0$, and has exact Jacobian
     determinant $-1$ ($\lvert\det DF\rvert = 1$).
   - Constants in `StrictSign.lean`: $808 + 4 = 812$ (`signed_energy_bounds_explicit`)
     and $812 - 3 = 809$ (`signed_energy_bounds`, using $S \le S'$).
   - Cell balance in `Cells.lean`: $824\varepsilon \cdot D / (K\varepsilon) \le 1/4$
     holds identically for $K \ge 4 \cdot 824 \cdot D$, independent of $\varepsilon$.
3. **Exponents, `UniformGap`, `Transition` constant $A = 10/3^{3/5}$, and Gerko Remark
   29.**
   - Obstruction scaling: $c_0 \varepsilon^{-3/2} \le E \le 2 k \varepsilon \implies
     \varepsilon \ge (c_0 / (2k))^{2/5}$ since $1/(1 + 3/2) = 2/5$, giving waste scale
     $k \varepsilon \sim k^{3/5}$.
   - `UniformGap.lean` tangent bounds: exact rational verification for $1 \le m \le k$
     confirms $(k + \frac{m}{2k} - \frac{m^2}{4k^3})^2 = k^2 + m - \frac{m^2}{4k^2} -
     \frac{m^3}{4k^4} + \frac{m^4}{16k^6} < k^2 + m \le (k + \frac{m}{2k})^2$. Negative
     control: at $m = 0$, $s(k^2) - k = 0$, confirming the hypothesis $1 \le m$ is
     sharp.
   - Variational constant in `Transition`:
     $A = \frac{10}{3}\cdot 3^{2/5} = 10/3^{3/5} = 5.17281857971786558\dots$ and
     $2A = 10.34563715943573116\dots$ (two forms agree to $10^{-50}$). The exact minimum
     of $f(z) = 2z + 16\sqrt{2}\,z^{-3/2}$ on $z > 0$ occurs at
     $z^* = 2\cdot 3^{2/5} = 3.1036911478\dots$ where $f'(z^*) = 0$ and $f(z^*) = 2A$
     identically (to 50 digits).
   - `critical_count_limit` shift: $\sqrt{k^2 + m_k} - k = m_k / (\sqrt{k^2 + m_k} + k)
     = (m_k / k^{3/5}) k^{-2/5} / (2 + o(1)) \to (b/2) k^{-2/5}$, adding $b/2$ to $A$.
   - Gerko’s Remark 29: whenever $N(k + \varepsilon) = k^2$ (guaranteed by
     `grid_plateau_two_fifths` when $\varepsilon k^{2/5} \to 0$), the exact algebraic
     identity
     $W(x)/(x\varepsilon) = ((k+\varepsilon)^2 - k^2)/((k+\varepsilon)\varepsilon)
     = 2 - \varepsilon/x$ holds; along $\varepsilon = k^{-1/2}$ ($k\varepsilon = k^{1/2}
     \to \infty$, $\varepsilon k^{2/5} = k^{-1/10} \to 0$), $W(x)/(x\varepsilon) \to 2$.

## Findings

**Summary counts:** 0 Blocking, 0 Major, 2 Minor (F1, F2), 6 Notes (F3–F8).

### Minor Findings

- **F1 (Minor, #1493 manuscript drift: `papers/one-more-square-above-a-grid.tex#L70`).**
  Line 70 of `papers/one-more-square-above-a-grid.tex` states: *“For the upper bound,
  Lean uses the cited $O(x^{3/5})$ waste estimate as an input.”* At pinned commit
  `67b915fc4a47`, that caveat is obsolete:
  `SquarePacking/WastedSpace/OrientationThreshold.lean#L179-L183`
  (`minimumSide_extra_upper`) now proves the matching upper bound unconditionally from
  `Orientations.lean#L152` (`minimumWaste_three_fifths_upper`). Updating that sentence
  keeps the paper aligned with the Lean code.
- **F2 (Minor, #1492 Q-005 all-$L > 0$ prose splice:
  `SquarePacking/WastedSpace/Orientations.lean#L135-L155`,
  `TwoOrientations.lean#L42`).** Issue #1492 correctly notes that
  `two_orientation_all_sides` ($W^{(2)}(L) \le 5 L^{2/3}$ for $L \ge 0$) and
  `three_orientation_upper` ($W^{(3)}(L) \le 1800 L^{3/5}$ for $L \ge 2000^5$) together
  imply $W(L) \le W^{(3)}(L) \le 1800 L^{3/5}$ for every $L > 0$ (indeed $L \ge 0$),
  because $5 \cdot 2000^{1/3} = 50 \cdot 2^{1/3} < 63 < 1800$. While the issue presents
  this transparently as a prose deduction, no single Lean declaration currently states
  `∀ L ≥ 0, orientationWaste 3 L ≤ 1800 * L ^ (3 / 5 : ℝ)` (unlike `Goebel.side_three`
  at `SquarePacking/Finite/Goebel/Upper.lean#L162`, which does splice `side_two` and
  `three_large` into a single all-$n$ Lean theorem).
  Adding a 10-line Lean corollary would make the all-$L$ Q-005 bound directly
  machine-checked as one symbol.

### Notes

- **F3 (Note, #1493 Gerko Remark 29 prose corollary:
  `SquarePacking/WastedSpace/GridThreshold.lean#L97`).** Remark 29
  ($W(x)/(x\varepsilon) = 2 - \varepsilon/x \to 2$ when $k\varepsilon \to \infty$ and
  $\varepsilon k^{2/5} \to 0$) is an immediate one-line algebraic corollary of
  `grid_plateau_two_fifths`, not a separate Lean declaration.
- **F4 (Note, #1492 and #1493 ineffective constants on lower bounds).** All lower bounds
  in `#1492` and `#1493` (`NonintegerOptima.*`, `CompressionAngles.three_bounds`,
  `CompressionAngles.interval`, `two_orientation_lower`, `GridThreshold.*`,
  `above_grid_waste`, `uniform_gap`, `Transition.*`, `SharpWaste.Gap.strict_comparison`)
  carry ineffective existential constants and unnamed `Filter.atTop` thresholds coming
  from compactness (`Geometry/OrientationStability.lean` and
  `AboveInt/SlitStability.lean`). None gives an explicit numerical lower bound at any
  concrete finite $k$ or $n$. By contrast, all explicit upper bounds
  (`two_orientation_all_sides`, `three_orientation_upper`,
  `minimumWaste_three_fifths_upper`, `Goebel.side_two`, `Goebel.side_three`,
  `CompressionAngles.three_explicit`, `three_witness`, `four_witness`) and the
  single-tile signed-weight step (`GridThreshold/StrictSign.lean`,
  `retentionThreshold = 10^{-12}`) are explicit.
- **F5 (Note, #1492 legacy `A-045` threshold retained in four theorems).**
  `SquarePacking/WastedSpace/TwoOrientationAbove.lean#L81`
  (`two_orientation_above_bounds`) still carries the hypothesis `4000000 ^ 3 ≤ k` even
  though its proof body only needs `1 ≤ k`. Likewise, `TwoOrientationLower.lean#L110`
  (`two_orientation_two_thirds`), `FixedOrientations/Improvement.lean#L62`, and
  `OrientationThreshold.lean#L130` (`two_orientation_extra_upright`) still invoke the
  legacy $36 L^{2/3}$ ($4{,}000{,}000^3$) bound rather than `two_orientation_all_sides`
  ($5 L^{2/3}$, $L \ge 0$). None of these affects soundness.
- **F6 (Note, #1493 minor omissions in `verification/Axioms.lean` and
  `Signatures.lean`).** `SquarePacking.WastedSpace.minimumWaste_above_grid`
  (`SquarePacking/WastedSpace/AboveGridWaste.lean#L70`) is absent from both
  `verification/Axioms.lean` and `verification/Signatures.lean`; its immediate wrapper
  `above_grid_waste` (`AboveGridWaste.lean#L88`) is checked in both.
  `minimumWaste_above_grid_of_obstruction` (`GridThreshold/Obstruction.lean`) is checked
  in `Axioms.lean` but omitted from `Signatures.lean`.
- **F7 (Note, #1492 `set_option maxHeartbeats` confined to `SharpWaste`).** Fourteen
  `set_option maxHeartbeats` directives appear across the 1,411-module union (ranging
  from 600,000 to 1,600,000, including `SharpWaste/Gap/Strict.lean#L24` at 1,600,000),
  all within `SharpWaste/Gap/` and `SharpWaste/Spans/`. None appear in
  `1492_q005_explicit`, `1492_core_no_sharp`, or `1493_order_and_gap`, and
  `maxHeartbeats` raises only the elaboration timeout without relaxing kernel checks.
- **F8 (Note, Trust Boundary: no local Lean build or kernel replay in this lane).**
  Because Lean 4.36.0 and `elan` are not installed here, this review verified the
  statements, import closures, escape freedom, `Axioms.lean`/`Signatures.lean` source,
  and mathematics statically and in clean-room Python, without running `lake build`,
  `#print axioms`, or `replayFromImports`. Replaying `1492_q005_explicit` (104 modules,
  18,855 lines) and `1493_order_and_gap` (228 modules, 46,306 lines) locally is far
  cheaper than building the full 1,411-module union and would promote Q-005 and the
  order-sharp Q-015 results directly to **V3/C3** without waiting on `SharpWaste` or
  `Transition`.

## Trust Boundaries and Rung Assessment

| Boundary | Status in This Review | What Remains for V3/C3 |
| --- | --- | --- |
| Statement fidelity & model match | Verified (48 `#1492` + 17 `#1493` declarations) | Optional Lean bridge (`Packing ↔` independent definition) during replay |
| Static closure & 12 kernel-escape classes | Verified over all 1,411 modules (0 escapes, 0 missing) | Re-verify after local build via `#print axioms` |
| Mathematical & numerical clean-room checks | Verified (`r1492_orientations_checks.py`, `r1493_grid_checks.py`, negative controls pass) | Human refereeing (for peer-reviewed literature status) |
| Lean 4.36.0 kernel elaboration & replay | **Not run here** (Lean/`elan` absent) | Run `lake build` and `replayFromImports` on a Lean host (`think-hxer`); selective build of `1492_q005_explicit` (104 mods) and `1493_order_and_gap` (228 mods) first |

Under the repository’s verification ladder:

- **Now (this review):** Both `#1492` (`A-048`, subsuming `A-045`) and `#1493` (`A-032`)
  meet **V3/C1 (S4)** (independent mathematical, statement, and static-closure review
  with clean-room numerical/geometric verification; Lean source unbuilt locally).
- **After selective local Lean replay:** Building and replaying `1492_q005_explicit`
  (104 modules) promotes the explicit Q-005 upper bounds (`W_2 <= 5 L^{2/3}`,
  `W_3 <= 1800 L^{3/5}`, `W <= 1800 L^{3/5}`) to **V3/C3**; building and replaying
  `1493_order_and_gap` (228 modules) promotes `A-032`’s order-sharp threshold, exact
  grid plateau, Gerko Theorem 3(a), and `UniformGap` to **V3/C3**; building
  `1492_core_no_sharp` (264 modules) promotes `NonintegerOptima` and `CompressionAngles`
  to **V3/C3**; and building `Transition` (884 modules) and `SharpWaste.Gap.Strict`
  (1,203 modules) promotes the sharp-$A$ transition and 3-vs-4 strict waste gap to
  **V3/C3**.

## Recommended Frontier Updates

*(Recommendations only; this blind review lane did not modify any register YAML file.)*

### `packing/frontier/asymptotic-waste-bounds.yaml`

1. **`A-048` (`jlevy/squares#1492`, bead `think-9mpy`):**
   - Advance from unreviewed `pending_intake` to reviewed **V3/C1 (S4)** (citing this
     review
     `docs/project/reviews/review-2026-12-30-karakus-1492-1493-orientations-and-grid.md`
     and receipt packet `packing/resources/web/karakus-1492-1493-review-2026-12-30/`),
     retaining the note that local Lean 4.36.0 build/replay is still needed for
     **V3/C3** and that the all-$L > 0$ bound $W(L) \le 1800 L^{3/5}$ is a verified
     two-line prose splice of `two_orientation_all_sides` ($5 L^{2/3}$, $L \ge 0$) and
     `three_orientation_upper` ($1800 L^{3/5}$, $L \ge 2000^5$) rather than a single
     Lean theorem (F2).
   - Keep `A-048`’s sharp-constant 3-vs-4 separation
     (`SharpWaste.Gap.strict_comparison`) cross-linked to `A-047` (`#1491`) so readers
     see its 1,203-module dependency on `SharpWaste` vs the 104-module
     `1492_q005_explicit` and 264-module `1492_core_no_sharp` closures.
2. **`A-045` (`6e51f3b4`, bead `think-c2ve`):**
   - Mark **`A-045` as completely subsumed / superseded by `A-048`** at
     `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8`: every `Orientations.lean` and
     `OrientationThreshold.lean` theorem claimed in `A-045` is retained verbatim at
     `67b915fc4a47`, while `TwoOrientations.two_orientation_all_sides` strictly
     strengthens $W_2(L) \le 36 L^{2/3}$ ($L \ge 4{,}000{,}000^3$) to
     $W_2(L) \le 5 L^{2/3}$ for all $L \ge 0$.
3. **`A-032` (`jlevy/squares#1493`, bead `think-hd1g`):**
   - Advance from unreviewed `pending_intake` to reviewed **V3/C1 (S4)** at pin
     `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (citing this review and receipt packet),
     recording:
     - unconditional two-sided order bounds
       $\delta_k = s(k^2 + 1) - k = \Theta(k^{-2/5})$, exact grid optimality on
       $[k, k + c k^{-2/5})$, Gerko Theorem 3(a) (`above_grid_waste`), and uniform
       additive gap $s(k^2 + m) - k = \Theta(k^{-2/5} + m/k)$ for $1 \le m \le k$
       (`uniform_gap`) in a 228-module closure completely independent of
       `SharpWaste`/`Transition` (depending only on the 7 vendored `AboveInt.*` modules
       from Daniel’s `dcf08a68`);
     - sharp coefficient $A = 10/3^{3/5}$ (`first_extra_asymptotic`,
       `critical_grid_uniform`, `sublinear_extra_limit`, `critical_count_limit`) in the
       884-module `Transition` closure (sharing `SharpWaste` with `A-047`);
     - local Lean 4.36.0 build/replay still required for **V3/C3**.

### `packing/frontier/open-questions.yaml`

1. **`Q-005` (Formalized, peer-reviewed, explicit-constant upper bound
   $W(x) \le C x^{3/5}$):**
   - Keep `status: open_question` (until local Lean build/replay reaches V3/C3 and
     peer-reviewed publication exists), and update `current_state` and `related_ids` to
     add `A-048` and note that `A-048` subsumes `A-045` and passed blind Stage 4
     mathematical/statement/static-closure review at **V3/C1 (S4)** with explicit
     $W(L) \le W^{(3)}(L) \le 1800 L^{3/5}$ for $L \ge 2000^5$ (104-module closure,
     `vendor/evand`-free, plus verified prose splice to all $L \ge 0$ via
     $W^{(2)}(L) \le 5 L^{2/3}$).
2. **`Q-015` (Sharp above-integer exponent for $\delta_k = s(k^2 + 1) - k$):**
   - Keep `status: pending_review` (or advance to resolved-at-V3/C1 pending local Lean
     replay for V3/C3, per repository policy on unbuilt Lean proofs) and update
     `current_state` and `review_artifacts` to cite this review: blind Stage 4 review at
     **V3/C1 (S4)** confirms `A-032` at `67b915fc4a47` closes the exponent to
     $\beta = 2/5$ ($\delta_k = \Theta(k^{-2/5})$, exact grid shelf on
     $[k, k + c k^{-2/5})$, and uniform gap $\Theta(k^{-2/5} + m/k)$) unconditionally
     and independently of `SharpWaste`/`Transition` (228 modules), with sharp constant
     $A = 10/3^{3/5}$ in `Transition` (884 modules); local Lean replay remains the sole
     gate to **V3/C3**.
3. **`Q-021` (Bounded-orientation waste and unbounded angle diversity):**
   - Keep `status: partially_resolved`, add `A-048` to `related_ids`, and update
     `current_state` to record that at **V3/C1 (S4)** `A-048` settles both open parts
     (1) and (2): proving $W^{(1)}(k+r) = \Theta_r(k)$ (`Chords.one_orientation_linear`)
     and the sharp exponents $\alpha_1 = 1$, $\alpha_2 = 2/3$, $\alpha_m = 3/5$ for all
     $m \ge 3$ (plus $s^{(2)}(n) = s(n) \iff s(n) \in \mathbb{Z}$ for large $n$, $\ge 3$
     distinct inclinations at every large noninteger optimum, and $\ge 4$ on the
     compression window $18000 k^{3/8} \le m \le c k^{2/5}$). **Part (3),
     `OptimaNeedManyAngles` (unboundedly many orientations as $n \to \infty$), remains
     open.**

## Questions for the Author

1. **Standalone all-$L$ Q-005 theorem (F2):** Would you be willing to add a short Lean
   corollary in `SquarePacking/WastedSpace/Orientations.lean` (or
   `TwoOrientations.lean`) splicing `two_orientation_all_sides` and
   `three_orientation_upper` into a single declaration
   `∀ L ≥ 0, orientationWaste 3 L ≤ 1800 * L ^ (3 / 5 : ℝ)` (and the matching
   `minimumWaste` corollary), mirroring `Goebel.side_three`?
2. **Manuscript sync on `papers/one-more-square-above-a-grid.tex#L70` (F1):** Do you
   plan to update line 70 of `one-more-square-above-a-grid.tex` so it reflects that
   `OrientationThreshold.minimumSide_extra_upper` now discharges the $O(x^{3/5})$ upper
   bound unconditionally inside Lean?
3. **Minor cleanup items (F5, F6):** Are `minimumWaste_above_grid` (missing from
   `Axioms.lean` and `Signatures.lean`) and `minimumWaste_above_grid_of_obstruction`
   (missing from `Signatures.lean`) omitted intentionally because `above_grid_waste` and
   `exists_gridWasteObstruction` cover them, and do you plan to drop the unused
   `4000000 ^ 3 ≤ k` hypothesis in `TwoOrientationAbove.lean#L81`?
4. **Selective CI / replay targets (F8):** Because `1492_q005_explicit` (104 modules)
   and `1493_order_and_gap` (228 modules) are much smaller than the 884-module
   `Transition` and 1,203-module `SharpWaste.Gap.Strict` closures, do you have
   wall-clock timings from your build host for those two smaller module sets
   individually?

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
