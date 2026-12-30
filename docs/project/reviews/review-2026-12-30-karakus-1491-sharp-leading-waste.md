# Hakan Karakuş’s Sharp Leading-Order Wasted Space in Lean (#1491): Stage 4 Review

**Date:** 2026-12-30 UTC. **Subject:** the sharp leading-order waste formula and its six
consequences in issue [#1491](https://github.com/jlevy/squares/issues/1491) by Hakan
Karakuş (Hakkush-07), pinned at
[Hakkush-07/square-packing `67b915fc`](https://github.com/Hakkush-07/square-packing/tree/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8)
(pending intake `A-047`, bead `think-5u5y`): uniformly for $0 \le r \le 1$,
$W(k + r) = 2\min\{kr, A(1 - r)^{2/5}k^{3/5}\} + o(k^{3/5})$ with
$A = 10/3^{3/5} = 5.1728185797\ldots$, together with fixed-fraction limits (proposed
solution to `Q-006`), the critical transition and exact grid count below $Ak^{-2/5}$
(bearing on `Q-015`), the below-integer relative law for $\delta k^{3/7} \to \infty$,
the subsequential limit set $[0, 2A]$, necessity and sufficiency of four orientations,
and the uniform side expansion $s(n) = \sqrt{n} + A\rho(n)^{2/5}n^{-1/5} + o(n^{-1/5})$.
All claims are asymptotic; none bears on a finite count $n \le 324$.

**Reviewed at:** `main` at `8341927b10` and upstream commit
`67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (tree `0b8e3d242fef`).

**Reviewer:** Gemini (Google DeepMind), an AI reviewer at the strongest tier, extra-high
reasoning, the blind Stage 4 review lane `lane-r1491-1230` (bead `think-5u5y`). This
lane read only issue `#1491`, the retained primary source packet
[`packing/resources/web/karakus-1491-1494-2026-12-28/`](../../../packing/resources/web/karakus-1491-1494-2026-12-28/README.md),
and a local clone of the pinned upstream commit treated strictly as data.
It read no import-lane notes or `result-requests.yaml` commentary, completed its Lean
statement audit before opening any proof module or manuscript, and froze its findings
and verdict before reading `asymptotic-waste-bounds.yaml` or `open-questions.yaml` for
record identifiers. Clean-room programs and receipts live in
[`packing/resources/web/karakus-1491-review-2026-12-30/`](../../../packing/resources/web/karakus-1491-review-2026-12-30/README.md).
No local Lean 4 build ran here, and this review is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: `accepted-with-notes` (static and mathematical Stage 4 review; local Lean
build and kernel replay pending on `think-hxer`).**

**Every Lean statement matches issue `#1491` faithfully, the 1,468-module import closure
has zero kernel-escape tokens across all twelve checks, every claimed theorem appears in
both `verification/Axioms.lean` (with only `[propext, Classical.choice, Quot.sound]`)
and `verification/Signatures.lean`, and every algebraic constant, upper-bound geometry
step, and lower-bound reduction re-derived here holds without defect.**

| Check | Result | Evidence |
| --- | --- | --- |
| Statement faithfulness (35 public theorems) | Faithful (several strictly stronger) | Audited before reading proofs or manuscripts |
| Definitions (`Packing`, `minimumWaste`, `minimumSide`, `orientationWaste`) | Standard, non-vacuous, arbitrary real angles and centres | `Geometry/Basic.lean`, `Deficiency/Basic.lean`, `Orientations.lean` |
| Static closure (`WastedSpace` and `Row`) | 929 modules, 112,307 lines, 0 escapes | `receipts/lean-closure-ws-row.json.gz` |
| Static closure (all 7 `#1491` entry modules) | 1,468 modules, 163,988 lines, 0 escapes | `receipts/lean-closure-all-targets.json.gz` |
| Extra static scan (`admit`, `opaque`, `partial`, `notation`, `macro`, `instance`) | 0 escapes, 0 shadowing; 14 `maxHeartbeats` bumps | `receipts/static-audit-summary.json` |
| Axiom and signature coverage (`67b915fc`) | 35/35 in `Axioms.lean` (standard 3 axioms), 35/35 in `Signatures.lean` | `receipts/static-audit-summary.json` |
| Clean-room math checks and 5 negative controls | All passed, all 5 controls tripped | `receipts/math-checks.json` |
| Local Lean 4.36.0 build and kernel replay | **Not run here** (Lean/Elan absent; est. 4–6 CPU-hours) | Queued on `think-hxer` |

- **No blocking defects were found.** Your upper-bound manuscript
  (`a-four-orientation-upper-bound-for-square-packing.tex`) is self-contained and was
  re-derived end to end, including direct 60-digit `Decimal` verification of the
  ordinary layers and ramp-tent reset profile at the exact Lean threshold
  $m = 512^8 = 2^{72}$.
- **Why mixing cannot beat the leading term.** Your lower-bound architecture in
  `Transition/` and `SharpWaste/` resolves the mixing obstruction cleanly: the product
  slit test $H(x,y) = 1 - (1 - a(y)\phi(x))(1 - b(x)\phi(y))$ avoids double-counting at
  slit intersections, a clearance buffer isolates reserved slit holes from contacts that
  pay for wrapped-line variation, and strict concavity of $p \mapsto p^{3/5}$ forces
  $c_k(2 - p_h - p_v) + A(p_h^{3/5} + p_v^{3/5}) \ge 2\min(c_k, A)$, with equality only
  at the pure endpoints $p = 0$ or $p = 2$.
- **Two major trust boundaries remain open.** First, Lean 4.36.0 has not yet compiled or
  replayed the 1,468-module closure on this project’s infrastructure (`F1`, tracked on
  `think-hxer`). Second, unlike the upper-bound paper, both lower-bound manuscripts
  defer their deep geometric-analytic lemmas (`DirectionTests`, `Joint estimate`,
  `OffSlit`, and the 3-orientation width contradiction) to the Lean library (`F2`), so
  complete trust in those ~1,100 geometric modules rests on the upcoming kernel replay.

Questions for you appear at the [end](#questions-for-the-author).

## Scope

**In scope:**

- The main uniform formula and all six consequences claimed in `#1491`, pinned at
  `Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8`.
- Exact byte verification of all 136 files retained in
  `packing/resources/web/karakus-1491-1494-2026-12-28/square-packing/` against commit
  `67b915fc4a47` (all 136 files match with 0 mismatches).
- Pre-proof statement audit of the core geometric definitions and all 35 public theorem
  declarations across `SquarePacking/WastedSpace.lean`, `WastedSpace/Row.lean`,
  `WastedSpace/Transition.lean`, `WastedSpace/BelowInteger/Relative.lean`,
  `WastedSpace/FourAngles/Envelope.lean`, `WastedSpace/ThreeAngles.lean`, and
  `WastedSpace/SharpWaste/Gap/Strict.lean`.
- Static import-closure and kernel-escape audit (`devtools.lean_closure` plus extra
  construct scan) over the full transitive closure of both (`WastedSpace`, `Row`) and
  all seven `#1491` entry modules, plus full audit of `verification/Axioms.lean`,
  `verification/Signatures.lean`, `verification/Imports.lean`, `verification/replay.py`,
  and `.github/workflows/verify.yml` read as data.
- Mathematical audit and clean-room Python re-derivation of
  `papers/a-four-orientation-upper-bound-for-square-packing.tex`,
  `papers/sharp-waste-at-a-fixed-fractional-part.tex`, and
  `papers/the-first-extra-square-and-the-waste-transition.tex`, cross-checked against
  the core Lean proof modules.

**Out of scope:**

- Executing `lake build`, `verification/Axioms.lean`, `verification/Signatures.lean`, or
  `verification/replay.sh` (Lean/Elan is not installed here; queued on `think-hxer`).
- Line-by-line mathematical re-derivation of the ~1,098 internal geometric-analytic Lean
  modules inside `SharpWaste/`, `Transition/`, and `BelowInteger/` beyond their
  interfaces and top-level deductions (see `F2`).
- Sibling issues pinned to the same commit (`#1492` / `A-048`, `#1493` / `A-032`,
  `#1494` / `T-584` and `T-585`, and `#1446`), and later commits such as `#1505` /
  `A-049`.

## Statement Audit

All definitions and public theorem signatures below were read directly from the pinned
commit before opening any manuscript or proof body.

### Core Definitions

- **Packings (`SquarePacking/Geometry/Basic.lean:27-166`).** `UnitSquare` holds an
  unconstrained `center : ℝ × ℝ` and `angle : ℝ`. `coord` subtracts `center` and rotates
  by `-angle`; `closedTile` and `openTile` are the preimages of $[-1/2, 1/2]^2$ and
  $(-1/2, 1/2)^2$ (`interior_closedTile` proves `interior q.closedTile = q.openTile`,
  and `volume_closedTile` gives area 1). `Packing ι a b` requires
  `(tile i).closedTile ⊆ [0, a] × [0, b]` and pairwise disjoint `openTile`s. This
  matches standard square packing (arbitrary real translations and rotations, shared
  boundaries permitted).
- **Packing count, waste, and minimum side (`Geometry/Basic.lean:236-256`,
  `Deficiency/Basic.lean:74-126`).** `packingNumber a b` is
  `Nat.findGreatest (fun n => Nonempty (Packing (Fin n) a b)) ⌊a * b⌋₊`; area bounds
  guarantee `n ≤ a * b`, so the search cap loses nothing for $a, b \ge 0$.
  `minimumWaste x` is `x * x - packingNumber x x` in `ℝ`, matching $W(x) = x^2 - P(x)$.
  `minimumSide n` is `sInf {x | 0 ≤ x ∧ Nonempty (Packing (Fin n) x x)}`, attained by
  compactness (`minimumSide_attained`).
- **Orientation budgets (`Geometry/LocalOrientation.lean:26`,
  `WastedSpace/Orientations.lean:23-46`, `CompressionAngles/Interval.lean:18-22`).**
  `orientation θ : Real.Angle := ↑(4 * θ)` identifies angles modulo $\pi/2$ (the exact
  symmetry group of a unit square, verified by `closedTile_add_quarter_turn`).
  `Packing.UsesAtMost P j` asks for a `Finset Real.Angle` of cardinality at most $j$
  covering all tile orientations.
  `orientationPackingNumber j L`, `orientationWaste j L`, and
  `CompressionAngles.side j n` allow the orientation set to be chosen freshly for each
  board $L$ or count $n$, matching $P^{(j)}(L)$, $W^{(j)}(L)$, and $s^{(j)}(n)$.
- **Constants and grid gap (`FourAngles/Optimized.lean:19`, `FourAngles/Upper.lean:20`,
  `FourAngles/Trial.lean:19`, `FourAngles/Inverse.lean:21`,
  `SharpWaste/Spans/Minimum.lean:23`, `ThreeAngles/Optimize.lean:21`).**
  - `sideCoefficient := 10 / 3 * (3 : ℝ) ^ (2 / 5 : ℝ)` $= 10 / 3^{3/5} = A$.
  - `FourAngles.scaleFactor Δ := 12 * Real.sqrt 2 * Δ` and
    `FourAngles.coefficientAt r := 10 / 3 * scaleFactor (1 - r) ^ (2 / 5 : ℝ)`
    $= 2 A (1 - r)^{2/5}$ (since $(12\sqrt{2})^2 = 288 = 2^5 \cdot 3^2$, formalized in
    `FourAngles.twice_coefficient`).
  - `optimizer r := (scaleFactor (1 - r)) ^ (2 / 5 : ℝ)` $= \tfrac{3}{10} F(r)$.
  - `gridGap n := (⌈√n⌉₊ : ℝ) - √n`, matching
    $\rho(n) = \lceil\sqrt{n}\rceil - \sqrt{n}$.
  - `ThreeAngles.scaleFactor Δ := 16 * Real.sqrt (4 / 3) * Δ` and
    `ThreeAngles.coefficientAt r := 10 / 3 * ThreeAngles.scaleFactor (1 - r) ^ (2 / 5 : ℝ)`
    $= (32/27)^{1/5} \cdot \text{FourAngles.coefficientAt } r$.

### Claim-by-Claim Statement Faithfulness

Every exponent is explicitly typed as `: ℝ` (`Real.rpow`), no theorem carries hidden
hypotheses or vacuous domains, and all quantifiers match the issue’s claims:

| Issue `#1491` claim | Lean declaration and location | Audit result |
| --- | --- | --- |
| Uniform row formula $W(k+r) = 2\min\{kr, A(1-r)^{2/5}k^{3/5}\} + o(k^{3/5})$ for $0 \le r \le 1$, unrestricted and $\le 4$ orientations | `WastedSpace.uniform_row_waste` (`Row.lean:20-25`) | **Faithful.** Quantifies `∀ᶠ k in atTop, ∀ r ∈ Icc 0 1`, directly giving uniform $o(k^{3/5})$ including $r = r_k$, $r = 0$, and $r = 1$, for both `minimumWaste` and `orientationWaste 4`. |
| 1. Fixed fractional part limits $2A(1-r)^{2/5}$ and half-integer $\frac{10}{3}(6\sqrt{2})^{2/5}$ | `minimumWaste_fixed_fraction_asymptotic` (`WastedSpace.lean:105`), `fixed_fraction_waste_limits` (`:126`), `halfInteger_waste_limit` (`:136`), `SharpWaste.Spans.half_coefficient` (`Minimum.lean:75`) | **Faithful.** Both `~[atTop]` and `Tendsto` forms for `minimumWaste` and `orientationWaste 4`; rational enclosure $7.84052681683115 < F(1/2) < 7.84052681683116$. |
| 2. Critical scale $2\min\{c, A\}$, exact grid $P(k+r) = k^2$ on $[0, b k^{-2/5}]$ ($b < A$), and $s(k^2+1) - k \sim A k^{-2/5}$ | `critical_waste_limit` (`Transition.lean:70`), `critical_grid_uniform` (`:80`), `critical_grid_exact` (`:91`), `first_extra_limit` (`:102`), `first_extra_asymptotic` (`:108`) | **Faithful.** `critical_grid_uniform` holds uniformly over all $0 \le r \le b k^{-2/5}$ for any fixed $b < A$; `critical_waste_limit` includes $c = 0$ and $c = A$. |
| 3. Below-integer relative estimate $W(k+1-\delta) \sim 2A\delta^{2/5}k^{3/5}$ for unrestricted packings when $\delta \to 0$, $\delta k^{3/7} \to \infty$ | `BelowInteger.relative_lower` (`Relative.lean:26`), `BelowInteger.relative_waste` (`:43`) | **Faithful and strictly stronger (`F5`).** Covers all $r_k \in [0, 1)$ with $(1 - r_k) k^{3/7} \to \infty$ (not just $\delta \to 0$), retaining exact grid waste $2k r_k + r_k^2$ near $r = 0$. |
| 4. Subsequential limits of $W(L)/L^{3/5}$ equal $[0, 2A]$ and $\limsup = 2A$ | `waste_envelope` (`Row.lean:79`), `four_orientation_waste_envelope` (`:87`) | **Faithful.** Exact set equality to `Icc 0 (2 * sideCoefficient)` and `limsup = 2 * sideCoefficient` for both models. |
| 5. Four orientations attain sharp coefficient; three have strict excess bounded away from 0 per fixed $r \in (0, 1)$, yet $< 3.46\%$ eventually | `SharpWaste.Gap.strict_gap` (`Strict.lean:143`), `count_gain` (`:147`), `many_outside` (`:151`), `strict_comparison` (`:156`); `three_orientation_comparison` (`ThreeAngles.lean:22`), `three_orientation_excess_bound` (`:38`) | **Faithful.** `strict_comparison` gives $\exists c > 1$ (depending on $r$) with $c W(k+r) \le W^{(3)}(k+r)$ eventually; `three_orientation_excess_bound` gives $W^{(3)}(k+r) < 1.0346 W(k+r)$ eventually. |
| 6. $s(n) = \sqrt{n} + A\rho(n)^{2/5}n^{-1/5} + o(n^{-1/5})$ and $s(k^2+1) - s(k^2)$ unique largest jump in $(k^2, (k+1)^2]$ | `uniform_side_limits` (`Row.lean:39`), `later_jumps_small` (`:48`), `first_jump_largest` (`:54`) | **Faithful.** `n ∈ Ioo (k^2) ((k+1)^2)` on `ℕ` spans $k^2 + 1 \le n \le (k+1)^2 - 1$, covering every later step including $(k+1)^2 - 1 \to (k+1)^2$. |

## Static Closure and Axiom Audit

Using `devtools.lean_closure` (via `programs/r1491_static_audit.py`) on a local clone of
`Hakkush-07/square-packing` at `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (no checkout,
no upstream code executed):

- **Toolchain and pins.** `lean-toolchain` pins `leanprover/lean4:v4.36.0`.
  `lakefile.toml` declares `relaxedAutoImplicit = false`,
  `weak.linter.mathlibStandardSet = true`, four libraries (`SquarePacking`,
  `FineGridTable`, `Sqpack` under `vendor/evand`, and `AboveInt` under
  `vendor/evand/above-int`), and one external requirement (`mathlib` at `v4.36.0`,
  `lake-manifest.json` rev `fc4f59e577fe`, plus Mathlib’s eight standard dependencies:
  `plausible`, `LeanSearchClient`, `importGraph`, `proofwidgets`, `aesop`, `Qq`,
  `batteries`, `Cli`).
- **Closure sizes.**
  - Core pair (`SquarePacking.WastedSpace`, `SquarePacking.WastedSpace.Row`): **929
    modules** (`SquarePacking`: 922, `AboveInt`: 7), **112,307 lines**, **5,384,036
    bytes**, `missing = []`, external imports `{'Mathlib': 1834}` only.
  - All seven `#1491` entry modules (`WastedSpace`, `Row`, `BelowInteger.Relative`,
    `ThreeAngles`, `SharpWaste.Gap.Strict`, `Transition`, `FourAngles.Envelope`):
    **1,468 modules** (`SquarePacking`: 1,461, `AboveInt`: 7), **163,988 lines**,
    **7,761,999 bytes**, `missing = []`, external imports `{'Mathlib': 2891}` only.
  - Subtree breakdown of the 1,468-module closure: `SharpWaste` (974), `Transition`
    (72), `FourAngles` (65), `BelowInteger` (52), `GridThreshold` (32), `ThreeAngles`
    (29), `CompressionAngles` (28), `OrientationThreshold` (21), `TiltScales` (20),
    `Finite` (20: 13 `Goebel` modules for the small-$n$ fallback in
    `FourAngles/Inverse.lean`, `GridCutoffs` for `Row/StartingGrid.lean`, and 5 general
    measure/projection modules reached via `WastedSpace/Slicing.lean`), `Fourier` (36),
    `Transport` (31), `Geometry` (17), `Deficiency` (7), and Evan Daniel’s vendored
    `AboveInt` (7 modules, 7,308 lines).
    Zero `FineGridTable`, `CubePacking`, `HypercubePacking`, `Piercing`, or external
    certificate-table dependencies enter the closure.
- **Twelve kernel-escape tokens (with comments stripped).** Across all 1,468 modules:
  `\bsorry\b`, `^\s*axiom\b`, `\bnative_decide\b`, `\bofReduceBool\b`,
  `\bimplemented_by\b`, `@\[extern`, `debug\.skipKernelTC`, `\bunsafe\b`, `\+native\b`,
  `\bnative\s*:=\s*true\b`, `\breduce(?:Bool|Nat)\b`, and `\btrustCompiler\b` are
  **every single one 0**.
- **Extra static construct scan across all 1,468 modules.** Zero occurrences of `admit`,
  `opaque`, `partial`, `csimp`, `notation`/`prefix`/`infix`/`postfix`, or
  `syntax`/`macro`/`elab`. Exactly 14 `set_option` directives appear, all strictly
  `maxHeartbeats` adjustments (`600000` to `1600000`), and 11 `instance` declarations
  appear, all benign (`Measure.IsAddHaarMeasure` on `volume : Measure Point`,
  `Countable`, `Fintype` on local finite index types, and `SFinite` on `pathMeasure`),
  with zero shadowing of numeric orders, casts, or powers.
- **Verification suite inspection (`Axioms.lean`, `Signatures.lean`, `Imports.lean`,
  `replay.py`, `verify.yml`).**
  - `verification/Axioms.lean` (blob `a2da568d54cf`, 12,100 lines) holds 2,420
    `#guard_msgs` and `#print axioms` checks.
    **All 2,420** expect subsets of `{propext, Classical.choice, Quot.sound}` (zero
    `sorryAx`, zero `Lean.ofReduceBool`, zero custom axioms).
    **All 35** public `#1491` target theorems are explicitly checked there with
    `[propext, Classical.choice, Quot.sound]`.
  - `verification/Signatures.lean` (blob `aea2eea8edb4`, 6,258 lines) instantiates **all
    35** public `#1491` target theorems with explicit types and hypotheses so any hidden
    assumption would fail compilation.
  - `verification/Imports.lean` (blob `4c35567fd5e6`) verifies architectural separation,
    including that `FourAngles`, `Orientations`, `GridThreshold`, and earlier order
    bounds do not depend on `SharpWaste`, `Transition`, `Row`, or `BelowInteger`.
  - `verification/replay.py` invokes `LeanChecker.replayFromImports` in a fresh process
    for every module in `SquarePacking`, `Sqpack`, and `AboveInt`.

## Mathematical Re-Derivation

All algebraic identities, constants, variational optimizations, exponent windows, and
concrete finite geometry checks below were independently re-derived and tested in
[`programs/r1491_math_checks.py`](../../../packing/resources/web/karakus-1491-review-2026-12-30/programs/r1491_math_checks.py)
(standard library only; receipt in `receipts/math-checks.json`).

### 1. Constants and Exact Integer Fifth-Power Certificates

- $A = 10/3^{3/5} = \tfrac{10}{3} \cdot 3^{2/5} = 5.1728185797178655\ldots$ satisfies
  $A^5 = 100000/27$. Since $(12\sqrt{2})^2 = 288 = 2^5 \cdot 3^2$,
  `FourAngles.coefficientAt r` $= \frac{10}{3}(12\sqrt{2}(1-r))^{2/5} = 2A(1-r)^{2/5}$.
- At $r = 1/2$, $F(1/2)^5 = (10/3)^5 \cdot 72 = 800000/27$; exact integer fifth powers
  verify $7.84052681683115 < F(1/2) < 7.84052681683116$ (matching
  `SharpWaste/Spans/Minimum.lean:75-76`).
- For three orientations, $B_r = 16\sqrt{4/3}(1-r)$ satisfies
  $(B_r / A_r)^2 = (1024/3)/288 = 32/27$, so the ratio is
  $(32/27)^{1/5} = 1.0345637159435731\ldots < 1.0346$ (exact integer fifth powers
  confirm `ThreeAngles.factor_bounds` and
  $8.11152455857607 < F_3(1/2) < 8.11152455857608$). As an algebraic curiosity (`F7`),
  $(2A)^5 = (32/27) \cdot 10^5$, so $2A = 10 \cdot (32/27)^{1/5}$ exactly.
- For the deletion corollary (`BelowInteger/Deletions.lean`),
  $A / 2^{2/5} = \frac{10}{3}(3/2)^{2/5} = F(1/2)/2 = 3.9202634084\ldots$; for the
  starting-grid limit (`Row/StartingGrid.lean`),
  $A^{5/2} = 100\sqrt{30}/9 = 60.8580619450\ldots$.

### 2. Four-Orientation and Three-Orientation Upper Bounds (Re-Derived in Full)

`papers/a-four-orientation-upper-bound-for-square-packing.tex` is self-contained and
every step holds:

1. **Band geometry.** Take $t = 1/m$, $D = \sqrt{1 + t^2}$, and an upright $B \times B$
   corner grid with $B = k + 1 - n$, surrounded by two bands of height $u = (n+t)/D$ and
   lengths $L' = B + u \le L = k + 1 - \Delta$ and $B$. Choosing
   $n = \lceil \Delta + (\Delta + t)/(D - 1) \rceil$ yields
   $h = n - \Delta \approx 2\Delta/t^2$. Each stack of $n$ squares with edges
   $(1, -t)/D$ and $(t, 1)/D$ occupies an exact parallelogram strip of $X$-width $D$
   ($X = x - ty$) and height $u$, losing area $uD - n = t$ per stack, or $2Lt$ across
   both bands. By $180^\circ$ and $90^\circ$ symmetry (both preserving orientations
   modulo $\pi/2$), all four trapezoidal ends are copies of
   $T(w, u) = \{(x, y) : 0 \le y \le u,\; 0 \le x \le w + ty\}$, using only the four
   slopes $\{0, -t, s, s - t\}$ where $c = 1 - t$, $p = \sqrt{2t - t^2}$, $s = p/c$.
2. **Exact target-drop identity.** With
   $\Phi(W, H, v) = WH + \frac{1}{2}tH^2 - \frac{1}{2}sm^2 + \frac{1}{2}mv$ and
   $W' = W - 1 + td$, algebra confirms Equation (2) identically whenever $tm = 1$:
   $$\Phi(W, H, v) - \Phi(W', H - d, v') - mb - (H - d) = (W - m + 1)d + m\left(d - b - \frac{1 + v' - v}{2}\right) + \frac{t}{2}(d - m)^2.$$
   The remaining height $H$ cancels identically, making each layer’s cost local.
3. **Ordinary layers and drift.** Substituting the right ($e=0$) and left ($e=1$)
   schedules yields step cost $mp(2 + u/2) + O(m\delta + 1)$ for both parities and the
   exact pair drift recurrence $z_{i+1} = (1 - p^2)z_i + 4p + 2p^2$. Direct 60-digit
   `Decimal` evaluation at the exact Lean threshold $m = 512^8 = 2^{72}$ (where
   $\eta = p^{1/4} \le 1/256$) confirms $W' \in [W_*(v'), W_*(v') + 4t]$, step cost
   within $1.08 \times 10^{-5}$ relative error of $mp(2 + u/2)$, the exact identity
   $C_e + P_e\sigma = C_e^{-1} - P_e tu$ (giving $C_e \le d_0 \le 1$), row separation
   $\zeta \cdot 2(1/d_0 - 1) < 5 C_e t^2$, and top clearance $Y' < M$.
4. **Ramp-tent reset.** Alternating $N = \lceil 1/\eta \rceil$ ramps $u_R = 1 - z$ and
   tents $u_T = \min\{z/A, (1-z)/(1-A)\}$ with $A = (1 + \eta/N)^{-1}$ yields the exact
   displacement
   $V_{2N}(x) = (v_* - \eta)z + \frac{N}{A(1-A)}(z - A)_+ = (v_* + N)z - N u_T(x)$,
   whose final triangle has exact area $m\eta/2$ and satisfies
   $V_{2N}(x) \ge N - K(m - x)$ throughout $[0, m]$ (verified to 40+ digits in
   `Decimal`), so upright cap columns recover the wedge up to $O(m\eta^2)$ and restore
   the cut at $O(\eta p)$ per unit height of the run.
5. **Optimization and uniform envelope.** Four walls of height $2\Delta/t^2$ at loss
   $2p \approx 2\sqrt{2t}$ per unit height give $2Lt + 16\sqrt{2}\Delta t^{-3/2}$,
   uniquely minimized at $t = (12\sqrt{2}\Delta/L)^{2/5}$ with value
   $\frac{10}{3} A_r^{2/5} L^{3/5}$. Capping $x = \min\{(X/a)^{1/20}, (X/32)^{1/16}\}$
   for $X \ge 32 \cdot 512^{20} = 2^{185}$ yields Proposition 2 (`FourAngles.envelope`)
   with explicit remainder $29000 R^{9/20} X^{11/20} + 130\sqrt{X}$ and, upon taking
   $X = \sqrt{n}$, Theorem 4 (`FourAngles.inverse`) for $n \ge 2^{370}$ (with the
   $s^{(3)}$ fallback giving $610000 n^{-9/40}$ for all $n \ge 1$).
6. **Three-orientation variant.** Taking $t = 1/(2\ell)$, $m = 3\ell$, $q = 2t/3$,
   $p = \sqrt{2q - q^2} \approx \sqrt{4t/3}$ keeps a single positive slope $s$ on both
   layers. Exact algebra confirms the modified target-drop identity ($tm = 3/2$), pair
   drift $22p/9$, pair cost $(5/3 + 17/9)mp = \frac{32}{9}mp$ over rise $\frac{4}{3}m$
   (hence $\frac{8}{3}p$ per unit height), and four-wall cost
   $\frac{64}{3}\sqrt{4/3}\Delta t^{-3/2}$, yielding $B_r = 16\sqrt{4/3}\Delta$ and the
   exact factor $(32/27)^{1/5}$.

### 3. Sharp Fixed-Fraction Lower Bound and Three-Orientation Strict Gap

- **Variational balance (`SharpWaste/Spans/Minimum.lean`, `Balance.lean`,
  `Estimate.lean`).** Given `DirectionTests` (Lemma 2 of
  `sharp-waste-at-a-fixed-fractional-part.tex`): six normalized variation costs satisfy
  $B_v + B_h + T_v + T_h + N_v + N_h \le 2w + s$ (simultaneous charging across both
  directions using trimmed contact uniqueness `GapUniqueness.lean` and midpoint area
  $\frac{1}{2}w^2\lvert d\rvert$ `GapArea.lean`, which supplies the sharp factor 2) and
  $4(1 - r) \le a p(a)(T + N) + \omega(s)$ for $(B_v, T_h, N_v)$ and $(B_h, T_v, N_h)$
  with $a = B/2 + s$, $D(a) = 2\sqrt{2a}$, and $p(a) = D(a)/16 = a/(2D(a))$. Choosing
  $D = 2\sqrt{2a}$ equalizes the peak-truncation cost $a/(2D)$ and the secant-return
  bound $\frac{1}{2}\cdot\max_m\frac{1}{2}m(1 - m/D)_+ = D/16$ (with the extra $1/2$
  coming from signed excursion variation on disjoint sign masks).
  Dividing by $a p(a)$ yields $B + T + N \ge 2a + 16\sqrt{2}(1-r)/a^{3/2} - 3s$. Exact
  polynomial expansion verifies
  $$3x^3\bigl(C_r(x^2) - F(r)\bigr) = (x - y)^2(6x^3 + 12x^2y + 8xy^2 + 4y^3) \ge 0$$
  ($x = \sqrt{a}$, $y = \sqrt{a_*}$, $y^5 = 12\sqrt{2}(1-r)$), proving both the sharp
  minimum $F(r)$ and unique attainment at $a = a_*$. Adding both directions gives
  $w \ge F(r) - \tfrac{7}{2}s$. The secant bound
  $(\sec y - \sec x)_+ \le ((x+y)/2 + 2b^3)\lvert y - x\rvert$ was verified across
  10,404 grid pairs on $0 \le x, y \le b \le 1/2$ (max ratio $0.99701$).
- **Three-orientation rigidity and strict gap (`ThreeAngles/Coefficients.lean`,
  `Gap/MeshConflict.lean`, `Gap/Strict.lean`).** Under a hypothetical three-orientation
  sharp sequence, normalizing $b = B_v/(2a_*)$, $t = 3T_h/(2a_*)$, $n = 3N_v/(2a_*)$,
  $s = L^{1/5}\alpha_{\max}/\sqrt{2a_*}$ gives $b^2 t \ge s$ and $b s n \ge 1$, hence
  $b^3 t n \ge 1$. Using $\log u \le u - 1$ forces $3b + t + n \ge 5$ per direction; the
  joint budget $\le 10$ forces strict equality $b = t = n = s = 1$ in both directions
  (at $r = 1/2$, forcing $L^{2/5}\alpha_2 \to 72^{1/5}$ and
  $L^{1/5}\alpha_3 \to \sqrt{2 \cdot 72^{1/5}} = 48^{1/5}$, verified via
  $32 \cdot 72 = 2304 = 48^2$). That rigidity drives the mesh-conflict contradiction
  $S/64 \le U / L^{4/5} \le C(a_*, S)\,b$ (`Gap/MeshConflict.lean:73`) once
  $b < S/(64\,C(a_*, S))$ ($\approx 1.97 \times 10^{-10}$ at $r = 1/2$), with $C$
  independent of $b$.

### 4. Why Mixing the Grid and Tilted Bands Cannot Beat the Leading Term

The central difficulty highlighted in `#1491` is ruling out a hybrid packing near an
integer ($L = k + r$, $c_k = r k^{2/5}$) that mixes grid-like rows with tilted bands.
Our audit of `papers/the-first-extra-square-and-the-waste-transition.tex` and
`Transition/` (`SlitTest.lean`, `ClearedSlits.lean`, `SlitWindows.lean`,
`ContactBudget.lean`, `Criterion.lean`, `Mixture.lean`, `Stability.lean`,
`ExactGrid.lean`, `Beyond.lean`, and `TiltScales/OffSlit.lean`) confirms every link in
the mixing obstruction:

1. **Non-overlapping slit reserve (`SlitTest.lean`, `ClearedSlits.lean`).** Using
   $\phi(x) = 1 - \mathbf{1}_{\{\{x\} \ge r\}}/(1 - r)$ (mean zero on $[0, 1]$,
   $\int_0^{k+r} \phi = r$, $\int_0^1 \lvert\phi\rvert = 2r$) and Lipschitz masks
   $a(y), b(x) \in [0, 1]$ selecting unwrapped lines, the product test
   $$H(x, y) = 1 - (1 - a(y)\phi(x))(1 - b(x)\phi(y))$$ satisfies
   $H(x, y) \le \mathbf{1}_{\mathrm{active}}(x, y)$ everywhere for $0 \le r \le 1/2$
   (verified across 400 extremal grid combinations; negative control 3 confirms a naive
   additive test reaches 2 at slit intersections and fails).
   Moreover, $H$ decomposes identically as a convex combination of $1 - w_x$, $1 - w_y$,
   and Evan Daniel’s joint test $1 - w_x w_y$, transferring his $8 r \alpha_Q^2$ tile
   estimate to the masked union.
   Reserving only slit holes cleared of tiles with inclination $\ge k^{-29/120}$ within
   radius $100 k^{3/40}$ loses only
   $O_M(k^{-2/5 + 6/40 + 29/120}) = O_M(k^{-1/120}) = o(1)$ on the $E$ scale, giving
   $c_k(2 - p_h - p_v) \le \sigma + \varepsilon$ where $\sigma = \lvert S\rvert/E$.
2. **Disjoint charging (`SlitWindows.lean`, `ContactBudget.lean`).** Long windows on
   wrapped lines sit where the parallel mask vanishes, while remaining windows trim
   profiles at threshold $L^{-7/30} = k^{-28/120} \gg k^{-29/120}$ (exponent gap
   $1/120$). Cleared slit holes therefore incur zero variation cost, so the wrapped-line
   variation charges exclusively against the **remaining** waste $w - \sigma$:
   $B_h + T_h + B_v + T_v \le 2(w - \sigma + \varepsilon)$.
3. **Concavity rules out mixing (`Mixture.lean`).** For wrapped fraction $p \in (0, 1]$,
   rescaling the fixed-fraction optimizer yields
   $2pt + 16\sqrt{2}/t^{3/2} \ge 2 A p^{3/5}$ (`weighted_minimum`). Summing both
   directions gives $\sigma + A(p_h^{3/5} + p_v^{3/5}) \le w + \varepsilon$. Because
   $p \mapsto p^{3/5}$ is **strictly concave** on $[0, 1]$,
   $p_h^{3/5} + p_v^{3/5} \ge p_h + p_v$ with strict inequality on $(0, 1)$ (negative
   control 5 shows a convex exponent would let mixtures beat $2\min(c_k, A)$). Adding
   the slit inequality yields
   $$w + 2\varepsilon \ge c_k(2 - p_h - p_v) + A(p_h^{3/5} + p_v^{3/5}) \ge c_k(2 - p) + A p \ge 2\min(c_k, A).$$
4. **Exact grid count below $A$ (`Stability.lean`, `ExactGrid.lean`, `OffSlit.lean`).**
   When $c_k \le b < A$ and $w \le 2c_k + \varepsilon$, the linear slack yields
   $(A - c_k)(Y/E) \le (A - c_k)(w - \sigma) \le (2A + c_k)\varepsilon$ (exact algebra
   verified), forcing off-slit waste $Y/E \to 0$. Conversely,
   `TiltScales.off_slit_obstruction` proves that any packing with $n > k^2$ at small $r$
   and $kr^3 \le \eta$ satisfies $r^{3/2} Y \ge \eta$, hence
   $Y/E \ge \eta / A^{3/2} > 0$, contradicting stability and forcing $P(k+r) = k^2$
   uniformly on $0 \le r \le b k^{-2/5}$.
5. **Uniformity across $[0, 1]$, side inversion, and below-integer relative law.**
   `Row/Uniform.lean` proves `extra_lower` ($w \ge F(r) - o(1)$ for every packing with
   $n > k^2$) by compactness on $[0, 1]$ (`uniform_of_sequences`): interior limits use
   an interval $[a/2, a]$ (`Row/Interior.lean`), $r \to 0$ splits at finite $c_k$ (exact
   grid forces $c_k \ge A$) vs $c_k \to \infty$ (`UnwrappedBound.lean` at
   $\tau = k^{-1/3}$ forces $1 - p_h, 1 - p_v = O(c_k^{-1} + k^{-1/15}) \to 0$, so
   `Beyond.lean` gives $w \ge 2A - o(1)$). `Row/Inverse.lean` inverts `extra_lower`
   directly at $L = s(n)$ using subadditivity
   $\rho^{2/5} \le (1-r)^{2/5} + (L-\sqrt{n})^{2/5}$, and `Row/Jumps.lean` uses
   monotonicity of $\rho(n)$ on $(k^2, (k+1)^2]$ to show every later jump is
   $o(k^{-2/5})$. Finally, `BelowInteger/Relative.lean` rescales $Q = 2\Delta$,
   $L = Q x^{30}$ (exact identities $Q x^9 = (Q L^{3/7})^{7/10}$ and
   $F(1/2) Q x^{18} = F(r) L^{3/5}$) for the lower bound, and pairs it with a
   growing-orientation block construction (`BelowInteger/Upper.lean`) whose rounding
   parameter $t = (12\sqrt{2}\Delta/L)^{1/10}$ satisfies
   $(t^3/\Delta)^{10} = (12\sqrt{2})^3/(\Delta^7 L^3) \to 0 \iff \Delta L^{3/7} \to \infty$
   (overcoming the $130\sqrt{L}$ barrier at $\Delta \asymp L^{-1/4}$ of the
   four-orientation bound).

## Findings

No blocking defect was found.
Eight findings are recorded below (two major trust-boundary and exposition findings, two
minor scope/effectiveness findings, and four notes).

- **F1 (Major: unbuilt locally).
  No local Lean 4 build, axiom verification, or kernel replay has run yet.** Lean/Elan
  is not installed in this review environment, and the full 1,468-module (163,988-line)
  closure is estimated at 4–6 CPU-hours.
  Static closure inspection (`devtools.lean_closure` plus extra scan) confirms zero
  kernel escapes and standard-axiom guards in `verification/Axioms.lean` (2,420 blocks)
  and `verification/Signatures.lean` (6,258 lines), and upstream CI
  (`actions/runs/52400983798`) is reported green by the author, but **nothing was
  compiled or replayed locally**. Local build and kernel replay (`think-hxer`) are
  required before assigning a kernel-verified rung.
- **F2 (Major: non-self-contained lower-bound prose).
  The two lower-bound manuscripts defer their core geometric-analytic engine to Lean.**
  Whereas `papers/a-four-orientation-upper-bound-for-square-packing.tex` is
  mathematically self-contained, both
  `papers/sharp-waste-at-a-fixed-fractional-part.tex` (lines 48–52) and
  `papers/the-first-extra-square-and-the-waste-transition.tex` (lines 110–114) take
  their main geometric inputs (`DirectionTests`, the 3-orientation width estimates in
  Equation (7), `Joint estimate`, `OffSlit`, `UnwrappedBound`, and `BelowInteger`
  relative estimates) from Lean (`SharpWaste/`, 974 modules; `Transition/`, 72 modules;
  `BelowInteger/`, 52 modules).
  The top-level deductions were fully verified here, but a human referee cannot verify
  the underlying 164k-line geometric engine from the LaTeX manuscripts alone; trust in
  those lemmas depends directly on the Lean kernel replay (`think-hxer`).
- **F3 (Minor: non-effective lower bounds and large explicit upper thresholds).** All
  lower bounds (`uniform_row_waste`, `fixed_fraction_waste_limits`,
  `critical_grid_uniform`, `first_extra_asymptotic`, `BelowInteger.relative_waste`,
  `SharpWaste.Gap.strict_gap`) are purely asymptotic (`∀ᶠ k in atTop`) with no effective
  starting threshold $k(\varepsilon)$, inheriting compactness from local orientation
  stability and subsequence arguments (`Row/Profile.lean:39`, `Gap/Strict.lean:29`).
  Similarly, `strict_comparison` establishes $\exists c(r) > 1$ with no numerical lower
  bound on the three-orientation excess (the contradiction parameter
  $b < S/(64\,C(a_*, S))$ is $\approx 1.97 \times 10^{-10}$ at $r = 1/2$ under a
  zero-gap hypothesis, not a bound on the gap itself).
  On the upper side, `FourAngles.envelope` (`FourAngles/Envelope.lean:67`) is explicit
  but applies for $L \ge 32 \cdot 512^{20} = 2^{185}$ (`FourAngles.inverse` for
  $n \ge 2^{370}$). Nothing in `#1491` gives bounds at finite $n \le 324$ or supersedes
  explicit finite lower bounds.
- **F4 (Minor: open boundary regimes).** Three natural boundary questions remain open
  (as the papers explicitly acknowledge): (i) whether exact grid optimality
  $P(k + A k^{-2/5}) = k^2$ holds at the crossover itself
  (`the-first-extra-square-and-the-waste-transition.tex`, §3, line 295); (ii) the
  below-integer gap between $\Delta \gg k^{-3/7}$ (`BelowInteger/Relative.lean:43`,
  which requires unbounded orientations beyond $\Delta \asymp k^{-1/4}$) and the
  deficiency scale $\Delta \asymp k^{-5/8}$; and (iii) whether $W^{(3)}(k+r)/k^{3/5}$
  converges or attains $(32/27)^{1/5} F(r)$.
- **F5 (Note: stronger formal statements and additional results).**
  `BelowInteger.relative_waste`
  (`SquarePacking/WastedSpace/BelowInteger/Relative.lean:43`) is strictly stronger than
  Consequence 3 in `#1491`, holding over all $r_k \in [0, 1)$ with
  $(1 - r_k) k^{3/7} \to \infty$ rather than only $\delta \to 0$. In addition,
  `Row.lean` and `Transition.lean` formalize `moving_fraction_waste_limits`,
  `later_jumps_small`, `linear_addition_limit`, `starting_grid_least`,
  `starting_grid_limit` ($K_\alpha(\Delta) \sim A^{5/2}(1 - \alpha/2)\Delta^{-5/2}$),
  `above_critical_waste_limit`, `sublinear_extra_limit`, and `critical_count_limit`.
- **F6 (Note: closure composition and `Slicing` coupling).** Adding the five secondary
  entry modules to (`WastedSpace`, `Row`) expands the closure from 929 modules (112,307
  lines) to 1,468 modules (163,988 lines).
  Seven modules come from Evan Daniel’s vendored `AboveInt` library
  (`vendor/evand/above-int/`, 7,308 lines, zero escapes), and five general
  measure/projection modules under `SquarePacking.Finite` enter solely through
  `WastedSpace.Slicing` (re-exported by `WastedSpace.lean` for the $25/4$ slicing
  appendix). No external certificate table (`FineGridTable`) enters the closure.
- **F7 (Note: exact algebraic relation between $2A$ and the 3-vs-4 factor).** Both
  fifth-power identities $(2A)^5 = (32/27)\cdot 10^5$ and $(F_3(r)/F(r))^5 = 32/27$ hold
  exactly, so $2A = 10 \cdot (32/27)^{1/5}$ to all digits (`10.34563715943573...` vs
  `1.03456371594357...`). All decimal truncations in `#1491` and all rational enclosures
  in `Minimum.lean` and `ThreeAngles/Coefficient.lean` are verified exact.
- **F8 (Note: provenance and AI disclosure).** Issue `#1491` discloses ChatGPT
  assistance for mathematical arguments and Codex assistance for Lean formalization, and
  credits Bui (2025), McClenagan (2026), and Evan Daniel (#1245). This review is itself
  an AI Stage 4 audit and does not constitute human peer review.

## Trust Boundaries and Rung Assessment

| Layer | Status here | What remains trusted or unverified |
| --- | --- | --- |
| Lean statement faithfulness | **Audited** (pre-proof, 35 public theorems) | None at the statement layer; exact match to standard $P(L)$, $W(L)$, $s(n)$, $W^{(j)}(L)$ |
| Static closure and escape audit | **Audited** (`devtools.lean_closure` and extra scan over 1,468 modules) | Static text scan is not a Lean parse or typecheck (`F1`) |
| Four-orientation and three-orientation upper bounds | **Re-derived in full** with 60-digit `Decimal` check at $m = 2^{72}$ | Human peer review |
| Lower-bound top-level reductions and mixing obstruction | **Re-derived in full** with clean-room Python verification | Deep ~1,098-module geometric engine (`SharpWaste`, `Transition`, `BelowInteger`) not re-derived line by line in prose (`F2`) |
| Lean 4.36.0 build, `Axioms.lean`, `Signatures.lean`, `replay.sh` | **Not run here** (queued on `think-hxer`, est. 4–6 CPU-hours) | Upstream CI (`actions/runs/52400983798`) is author-reported only (`F1`) |
| Human mathematical oversight | **None** | Required for any human-reviewed or peer-reviewed record rung |

**Rung assessment:** On the project’s verification ladder, `#1491` (`A-047`) currently
stands at **static and mathematical Stage 4 audited (`accepted-with-notes`), unbuilt
locally**. Until `think-hxer` executes `lake build`,
`lake env lean verification/Axioms.lean`, `lake env lean verification/Signatures.lean`,
and `verification/replay.sh` on the pinned commit `67b915fc4a47`, the formal proof must
not be recorded as locally kernel-replayed.
Once `think-hxer` passes cleanly, the formal claim will hold with standard axioms
`[propext, Classical.choice, Quot.sound]` under the Lean 4.36.0 kernel and Mathlib
`fc4f59e5` (still without an independent second kernel or human peer review).

## Recommended Frontier Updates

No YAML files were modified by this review lane.
Recommended updates for the coordinator or owner:

- **`packing/frontier/asymptotic-waste-bounds.yaml` (`A-047`).** Keep `A-047` in
  pending-build status until `think-hxer` completes local Lean build and kernel replay.
  Update `status_note` to record that blind Stage 4 static and mathematical review
  (`review-2026-12-30-karakus-1491-sharp-leading-waste.md`) returned
  `accepted-with-notes` with zero blocking defects: all 35 public Lean statements match
  `#1491`, the 1,468-module (163,988-line) closure has 0 hits across all 12
  kernel-escape tokens and 35/35 standard-axiom coverage in `Axioms.lean` and
  `Signatures.lean`, the four- and three-orientation upper bounds were re-derived in
  full, and the mixing obstruction and lower-bound reductions hold; local Lean 4.36.0
  build and replay (`think-hxer`) and human review remain pending.
- **`packing/frontier/open-questions.yaml` (`Q-006`).** Recommend changing `status` from
  `open_question` to `pending_review` (matching `Q-015`’s convention when Stage 4 static
  and mathematical audit passes while local Lean replay awaits compute), adding
  `docs/project/reviews/review-2026-12-30-karakus-1491-sharp-leading-waste.md` to
  `review_artifacts`, and updating `current_state` to note that `A-047` passed Stage 4
  static and mathematical review (`accepted-with-notes`) for
  $\lim_{k\to\infty} W(k+r)/k^{3/5} = 2A(1-r)^{2/5}$ (half-integer
  $7.8405268168\ldots$), with local kernel replay (`think-hxer`) and human review
  remaining before `Q-006` can be marked resolved.
- **`packing/frontier/open-questions.yaml` (`Q-015`).** Keep `status: pending_review`,
  add `docs/project/reviews/review-2026-12-30-karakus-1491-sharp-leading-waste.md` to
  `review_artifacts`, and note in `current_state` that `A-047` (`#1491`) passed blind
  Stage 4 static and mathematical review (`accepted-with-notes`, awaiting `think-hxer`),
  supplying not only the sharp exponent $\beta = 2/5$ (also reviewed separately on
  `think-hd1g` for `#1493`) but the sharp coefficient $s(k^2+1) - k \sim A k^{-2/5}$ and
  exact grid shelf $[k, k + b k^{-2/5}]$ for every fixed $b < A$.

## Questions for the Author

1. **Self-contained prose for the lower-bound engine (`F2`).** Do you plan to write a
   self-contained preprint containing the proofs of `DirectionTests`, the simultaneous
   charging budget (`CommonCharge`), the `Transition` joint slit-and-angular selection,
   and the `Gap` mesh-conflict argument so a human mathematician can referee the lower
   bound independently of reading 164,000 lines of Lean?
2. **Tightening the explicit upper-bound threshold (`F3`).** `FourAngles.envelope`
   requires $L \ge 32 \cdot 512^{20} = 2^{185}$ (and `FourAngles.inverse` requires
   $n \ge 2^{370}$), driven by $\eta \le 1/256$. Can the wall-reset constants be
   tightened to bring the explicit threshold into a practically inspectable range?
3. **Orientation budget for the below-integer relative law (`F4`).**
   `FourAngles.envelope` carries a $130\sqrt{L}$ remainder that limits relative
   precision with four orientations to $\Delta L^{1/4} \to \infty$, whereas
   `BelowInteger.relative_waste` reaches $\Delta k^{3/7} \to \infty$ by letting the
   number of orientations grow.
   Do four orientations suffice down to $\Delta k^{3/7} \to \infty$, or is there a
   genuine orientation obstruction between $k^{-1/4}$ and $k^{-3/7}$?
4. **Decoupling `WastedSpace.lean` from `WastedSpace.Slicing` (`F6`).**
   `WastedSpace.lean` imports `WastedSpace.Slicing`, pulling five `SquarePacking.Finite`
   modules into the closure of the asymptotic theorems.
   Would splitting the finite $25/4$ slicing appendix out of `WastedSpace.lean` simplify
   targeted builds of `#1491`?
5. **Independent kernel replay and publication.** Has the full `67b915fc` tree been
   checked with an independent Lean kernel such as `lean4lean`, and has any human
   mathematician read the `SharpWaste` and `Transition` proofs?

## Verdict

- **Verdict:** **`accepted-with-notes`** (Stage 4 static and mathematical review).
- **Lean statements and static closure:** All 35 public theorems match `#1491`
  faithfully; zero kernel-escape tokens across 1,468 modules (163,988 lines); 35/35
  standard-axiom entries in `verification/Axioms.lean` and 35/35 signature checks in
  `verification/Signatures.lean`.
- **Mathematics:** The four- and three-orientation upper bounds are re-derived in full
  and verified; the lower-bound variational optimizations, mixing obstruction, stability
  argument, side-length inversion, and 3-orientation rigidity hold as written.
- **Remaining gate:** Local Lean 4.36.0 build, axiom/signature execution, and
  `replay.sh` kernel replay at `67b915fc4a47` (`think-hxer`), followed by human review
  before any human-verified rung.

## Reproduction

All clean-room checks and static audits live in
[`packing/resources/web/karakus-1491-review-2026-12-30/`](../../../packing/resources/web/karakus-1491-review-2026-12-30/README.md)
and reproduce with Python 3.14 via `uv run --frozen --all-extras --group dev python`
from `packing/`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
