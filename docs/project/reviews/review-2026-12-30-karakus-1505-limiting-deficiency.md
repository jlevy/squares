# Hakan Karakuş’s Sharp Grid-Deficiency Lower Bound and Conditional Limit (#1505): Stage 4 Review

**Date:** 2026-12-30 UTC. **Subject:** the two claims of issue
[#1505](https://github.com/jlevy/squares/issues/1505) by Hakan Karakuş (`Hakkush-07`),
backed by the manuscript `papers/the-limiting-grid-deficiency-in-square-packing.tex` and
Lean 4 modules in
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/fb098468dd0c894b28db1ca261bce46affb1d104)
pinned at commit `fb098468dd0c894b28db1ca261bce46affb1d104`:

1. **Claim 1 (A-049, unconditional):**
   $$\liminf_{k \to \infty} \frac{D(k)}{k^{3/8}} \ge \frac{64}{18^{3/8}} = 21.649744958\ldots \qquad\text{and}\qquad \liminf_{k \to \infty} \frac{c^*(k)}{k^{3/8}} \ge \frac{64}{18^{3/8}},$$
   giving $s(k^2 - \lfloor 21 k^{3/8} \rfloor) = k$ for all sufficiently large $k$, with
   no explicit starting grid (`WallSequence.critical_le_liminf`,
   `SharpLimit.grid_liminf`, `SharpLimit.below`).
2. **Claim 2 (A-050, conditional on A-024):**
   $$\lim_{k \to \infty} \frac{c^*(k)}{k^{3/8}} = \lim_{k \to \infty} \frac{D(k)}{k^{3/8}} = \frac{64}{18^{3/8}},$$
   giving $s(k^2 - \lfloor 22 k^{3/8} \rfloor) < k$ for all sufficiently large $k$
   (`SharpLimit.grid_limit`, `SharpLimit.deficiency_limit`, `SharpLimit.above`), under
   the explicit hypothesis `upper : limsup gridRatio atTop ≤ critical`, which
   `SharpLimit.grid_limsup_of_hosono` derives from Hiroaki Hosono’s Theorem 2 (#1249,
   A-024) taken as the eventual inequality
   $c^*(k) \le 64(\sqrt{2}/6)^{3/4} k^{3/8} + C k^{7/20}$.

**Reviewed at:** pinned upstream commit `fb098468dd0c894b28db1ca261bce46affb1d104` (tree
`7d536467119bcfe2cdeaaee4ae91acb9f9139569`) and the 26 files retained under
`packing/resources/web/karakus-1505-2026-12-29/square-packing/`.

**Reviewer:** Gemini (Google DeepMind), an AI reviewer at the strongest tier, extra-high
reasoning, run as the blind Stage 4 review lane `lane-r1505-1230` (bead `think-is5b`).
This lane audited the Lean statements before opening any proof module or the manuscript,
avoided all import-lane and triage notes until its findings and verdict were written,
ran no upstream code, and stores its clean-room scripts and receipts in
[`packing/resources/web/karakus-1505-review-2026-12-30/`](../../../packing/resources/web/karakus-1505-review-2026-12-30/README.md).
It is not a human oversight record, and no local Lean build ran in this lane.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Both claims are mathematically sound and faithfully stated in Lean, with zero
blocking, major, or minor mathematical defects found.** No vacuity or definition drift
appeared in the statement audit, every constant and algebraic step in the manuscript
checked out in clean-room re-derivation, and the static import closure is free of kernel
escapes across all 1,168 modules.
Local Lean 4.36.0 compilation and kernel replay did not run in this environment and
remain owed under `think-6eev`.

| Aspect | Claim 1 (A-049, lower bound) | Claim 2 (A-050, conditional limit) |
| --- | --- | --- |
| Primary Lean declarations | `WallSequence.critical_le_liminf`, `SharpLimit.grid_liminf`, `SharpLimit.below` | `SharpLimit.grid_limit`, `SharpLimit.deficiency_limit`, `SharpLimit.above`, `SharpLimit.grid_limsup_of_hosono` |
| Statement matches issue | yes | yes, conditional on Hosono’s Theorem 2 (A-024) |
| Non-degenerate `liminf`/`limsup` | yes (`normalized ≤ 18000` proved unconditionally) | yes (`gridRatio ≤ 18000` proved unconditionally) |
| Static import closure | 1,149 modules, 125,708 lines, 0 escape tokens (`WallSequence`) | 1,168 modules, 128,118 lines, 0 escape tokens (`SharpLimit`) |
| `Axioms.lean` and `Signatures.lean` | guarded to `[propext, Classical.choice, Quot.sound]` | guarded to `[propext, Classical.choice, Quot.sound]` |
| Local Lean build / replay here | not run (no Lean/elan in this lane; tracked on `think-6eev`) | not run (tracked on `think-6eev`); A-024 itself is unformalized |

- **Statements audited before proofs.** Your `Packing`, `minimumSide`, `cStar`,
  `packingDeficiency`, `deletionThreshold`, `gridRatio`, and `Coefficients.normalized`
  match the Squares Project definitions and Hiroaki Hosono’s Theorem 2 model
  identically. Because `Deficiency.Asymptotics.packingDeficiency_three_eighths_upper`
  proves $D(k) \le 18000\,k^{3/8}$ unconditionally from `k ≥ 10000^8`, Mathlib’s
  real-valued `Filter.liminf` and `Filter.limsup` are genuine finite limits and `upper`
  cannot hold vacuously via `sInf ∅ = 0`.
- **Static closure clean across 1,168 modules.** Running `devtools.lean_closure` on a
  fresh clone at `fb098468dd0c` gives 1,168 project modules (1,164 in `SquarePacking`, 4
  in vendored `AboveInt`), 128,118 lines, zero missing modules, `Mathlib` as the only
  external root, and zero hits on all 12 kernel-escape tokens.
  A broader scan finds zero `opaque`, `csimp`, or `partial def` declarations, only seven
  `maxHeartbeats` options, six `local notation "↑ₑ"` abbreviations, and eleven
  measure/finiteness instances.
- **Sharp constant re-derived from first principles.** Every power of 2 and 3 in the
  chain—ordered-covering sawtooth prices (O2)–(O5) and (O11)–(O15), staggered-contact
  gaps (W10)–(W11), simultaneous horizontal-vertical area comparison (W12)–(W13),
  phase-gain jump pricing (W14)–(W18) yielding $4\sqrt{8}$, open-list inequality (O16)
  with $c_{\rm open}^2 = 108/3125$, wall product $(l_s b_s)^3 H_s^2 \ge 2^{17} C^{-8}$,
  and four-wall AM–GM yielding $C^8 \ge 2^{45}/3^6 = 64^8/18^3$—verified both
  analytically and in exact Python rational arithmetic.
- **Additional `K(d)` corollaries verified.** The same modules prove five threshold
  results omitted from the issue text: unconditional $\limsup K(d)/d^{8/3} \le 9/32768$
  (`threshold_limsup`) and conditional $K(d) \sim (9/32768) d^{8/3}$,
  $K(d+1)/K(d) \to 1$, and Cesàro mean scaled gap $3/4096$ (`threshold_limit`,
  `threshold_asymptotic`, `step_limit`, `gap_mean`).

All eight findings below are notes.
Questions for you appear at the [end](#questions-for-the-author).

## Scope

**In scope:**

- Issue #1505’s two claims (A-049 and A-050), their Lean declarations, and every
  definition in their statement closure (`Geometry/Basic.lean`, `Deficiency/Basic.lean`,
  `Deficiency/Asymptotics.lean`, `Deficiency/Coefficients/Limits.lean`,
  `Deficiency/Wall.lean`, `Deficiency/WallSequence.lean`, `Deficiency/SharpLimit.lean`,
  `Deficiency/SharpLimit/Bounds.lean`, and
  `Deficiency/Thresholds/{Basic,Growth,Endpoints,Excursions,Limits,Gaps,GapMean,Numerical}.lean`).
- The unmentioned fixed-deletion threshold $K(d)$ corollaries in `SharpLimit.lean` and
  `SharpLimit/Bounds.lean`, and the scalar budget uniqueness theorem in `Wall.lean`.
- Static import closure, kernel-escape audit, and verification-file coverage
  (`verification/Axioms.lean`, `verification/Signatures.lean`,
  `verification/Imports.lean`, `lean-toolchain`, `lakefile.toml`, `lake-manifest.json`,
  `.github/workflows/verify.yml`) at commit `fb098468dd0c894b28db1ca261bce46affb1d104`.
- Mathematical re-derivation of
  `papers/the-limiting-grid-deficiency-in-square-packing.tex` and structural
  cross-checking against the Lean proof modules (`Ordered/`, `OrderedCover.lean`,
  `OpenList/`, `Sampling/`, `MovingWindows.lean`, `PhysicalWindows.lean`,
  `WallAllocation/`, `WallShift.lean`, `WallPrice/`, `WallSequence/`, `Wall/`,
  `CompressionAngles/Four.lean`).
- Interface alignment between `SharpLimit.grid_limsup_of_hosono` and Hiroaki Hosono’s
  Theorem 2 (A-024, #1249).

**Out of scope:**

- Local compilation of the 1,168 Lean modules, local `#print axioms`, and local kernel
  replay (no Lean/elan installation exists in this environment; tracked on
  `think-6eev`).
- Re-auditing Hosono’s Theorem 2 proof itself (already reviewed blind in
  [`review-2026-12-14-wand125-1249-deficiency-upper.md`](review-2026-12-14-wand125-1249-deficiency-upper.md)).
- Unrelated results in `Hakkush-07/square-packing@fb098468dd0c` (finite counts, cube
  packing, hypercube packing, sharp waste away from integers, signed-block upper error
  term $O(k^{1/3})$, and effective two-angle deletion bounds).
- Editing frontier registers (`packing/frontier/*.yaml`) or issue trackers.

## Statement and Model Audit

Every definition appearing in the public theorem statements was audited before reading
the manuscript or the proof modules.

### Geometric Model and Deficiency Definitions

- **Packings (`Geometry/Basic.lean:24-184`).** `UnitSquare` stores a center in
  $\mathbb{R} \times \mathbb{R}$ and an unconstrained real angle `angle : ℝ`.
  `closedTile` and `openTile` are the preimages of $[-\tfrac12, \tfrac12]^2$ and
  $(-\tfrac12, \tfrac12)^2$ under the rigid motion `coord` (translation by `-center` and
  rotation by `-angle`). `Packing ι a b` requires `(tile i).closedTile ⊆ rect a b`
  ($[0, a] \times [0, b]$) and pairwise disjoint `openTile` interiors.
  That matches the Squares Project packing model and Hosono’s A-024 model identically:
  closed unit squares, arbitrary real rotations, pairwise disjoint open interiors,
  closed container.
- **Minimum side (`Deficiency/Basic.lean:67-146`).** `feasibleSides n` is
  `{x | 0 ≤ x ∧ Nonempty (Packing (Fin n) x x)}`, proved closed
  (`isClosed_feasibleSides`) by compactness of tile parameters, nonempty (`x = n` works
  via `integerGrid`), and bounded below by `0`. Hence
  `minimumSide n := sInf (feasibleSides n)` is an attained true minimum
  (`minimumSide_attained`, `minimumSide_le_iff`), monotone in `n`, with
  `minimumSide (k ^ 2) = k` and `minimumSide 0 = 0`.
- **$D(k)$ and $c^*(k)$ (`Deficiency/Basic.lean:148-199`).**
  - `strictPackingNumber k := Nat.findGreatest (fun n => minimumSide n < k) (k ^ 2)` is
    $P(k^-) = \max\{n \le k^2 : s(n) < k\}$.
  - `packingDeficiency k := k ^ 2 - strictPackingNumber k` is $D(k)$.
  - `cStar k := Nat.findGreatest (fun c => minimumSide (k ^ 2 - c) = k) (k ^ 2)` is
    $c^*(k)$.
  - `packingDeficiency_eq_cStar_add_one` proves `packingDeficiency k = cStar k + 1` for
    every `k > 0`, and `tendsto_minimumWaste_left` proves
    $\lim_{x \to k^-} W(x) = D(k)$.
- **Normalized ratios and critical constant.**
  - `Wall.critical := 64 / (18 : ℝ) ^ (3 / 8 : ℝ)` (`Wall.lean:22`). The exponent has
    explicit `: ℝ` type ascription, preventing natural-number division truncation.
  - `Coefficients.normalized k := packingDeficiency k / (k : ℝ) ^ (3 / 8 : ℝ)`
    (`Coefficients/Limits.lean:18`).
  - `Thresholds.gridRatio k := cStar k / (k : ℝ) ^ (3 / 8 : ℝ)`
    (`Thresholds/Growth.lean:18`).
- **Fixed-deletion threshold $K(d)$ (`Thresholds/Basic.lean:33-72`,
  `Thresholds/Excursions.lean:19-22`, `Thresholds/Gaps.lean:19`).**
  - `deletionThreshold d := sInf {k : ℕ | 1 ≤ k ∧ ∀ n ≥ k, d ≤ cStar n}`.
    `Thresholds.le_iff_minimumSide` proves for `1 ≤ k` that
    `deletionThreshold d ≤ k ↔ d < k ^ 2 ∧ ∀ n ≥ k, minimumSide (n ^ 2 - d) = n`,
    matching Corollary 1’s “least integer $K > \sqrt{d}$ such that $s(k^2 - d) = k$ for
    all $k \ge K$” (including $K(0) = 1$).
  - `Thresholds.normalized d := deletionThreshold d / (d : ℝ) ^ (8 / 3 : ℝ)`,
    `stepRatio d := deletionThreshold (d + 1) / (deletionThreshold d : ℝ)`, and
    `gapRatio d := (deletionThreshold (d + 1) - deletionThreshold d) / (d : ℝ) ^ (5 / 3 : ℝ)`.

### Non-Vacuity of Real-Valued `Filter.liminf` and `Filter.limsup`

In Mathlib, `ℝ` is a `ConditionallyCompleteLinearOrder`, not a `CompleteLattice`. On
`ℝ`, `Filter.limsup u atTop` is defined as `sInf {a : ℝ | ∀ᶠ k, u k ≤ a}`, which
evaluates to the junk default `sInf ∅ = 0` when `u` is unbounded above.
Had `gridRatio` lacked an unconditional upper bound, the hypothesis
`upper : limsup gridRatio atTop ≤ critical` could have been vacuously true (`0 ≤ 21.65`)
for an unbounded sequence, and `tendsto_of_le_liminf_of_limsup_le` would have required
supplying `IsBoundedUnder (· ≤ ·)` as a hypothesis.

The formalization closes this trap unconditionally:

1. `WastedSpace.CompressionAngles.four_witness` (`CompressionAngles/Four.lean:33-75`)
   constructs a four-orientation strict compression for every `k ≥ 10000^8` with
   $(k : \mathbb{R})^2 - n \le 18000\,k^{3/8}$ (using `17000 * (101/100)^3 ≤ 18000`).
2. `Deficiency.packingDeficiency_three_eighths_upper` (`Asymptotics.lean:23-30`) deduces
   `packingDeficiency k ≤ 18000 * k ^ (3 / 8)` for `k ≥ 10000^8`, giving
   `Coefficients.normalized_eventually_le` (`Asymptotics.lean:51`) and
   `Thresholds.grid_upper` (`Thresholds/Growth.lean:45`).
3. Both `Thresholds.grid_bdd : IsBoundedUnder (· ≤ ·) atTop gridRatio` and
   `Thresholds.grid_bdd_below : IsBoundedUnder (· ≥ ·) atTop gridRatio`
   (`Thresholds/Endpoints.lean:29-34`) are proved unconditionally—and the same holds for
   `Coefficients.normalized` and `Thresholds.normalized` (`normalized_upper`,
   `normalized_lower`, using `cStar_three_eighths` from A-014 for the lower bound on
   `gridRatio`).
4. `SharpLimit.grid_limit` passes `grid_bdd` and `grid_bdd_below` directly to
   `tendsto_of_le_liminf_of_limsup_le` (`SharpLimit.lean:27-29`), and
   `WallSequence.obstruction` passes
   `isBoundedUnder_of_eventually_le normalized_eventually_le` to
   `frequently_lt_of_liminf_lt` (`WallSequence.lean:36-37`).

Thus `liminf Coefficients.normalized atTop`, `liminf gridRatio atTop`,
`limsup gridRatio atTop`, and `limsup Thresholds.normalized atTop` are all genuine
finite limits with no `sInf ∅` or `sSup ∅` degeneracy.

### Public Theorem Inventory and `Signatures.lean` Check

Every declaration pinned in `verification/Signatures.lean:5899-5957` matches the source
theorems in `WallSequence.lean`, `SharpLimit/Bounds.lean`, and `SharpLimit.lean` with no
extra hypotheses, hidden section variables, or type-class shadowing:

| Declaration | File and line | Hypotheses | Mathematical statement |
| --- | --- | --- | --- |
| `WallSequence.critical_le_liminf` | `WallSequence.lean:66` | none | $\liminf D(k)/k^{3/8} \ge 64/18^{3/8}$ |
| `SharpLimit.grid_liminf` | `SharpLimit/Bounds.lean:25` | none | $\liminf c^*(k)/k^{3/8} \ge 64/18^{3/8}$ |
| `SharpLimit.threshold_limsup` | `SharpLimit/Bounds.lean:38` | none | $\limsup K(d)/d^{8/3} \le 9/32768$ |
| `SharpLimit.below` | `SharpLimit.lean:67` | $0 \le a < C_*$ | Eventually $s(k^2 - \lfloor a k^{3/8}\rfloor) = k$ (in particular $a = 21$) |
| `SharpLimit.critical_between` | `SharpLimit.lean:87` | none | $21 < 64/18^{3/8} < 22$ |
| `SharpLimit.hosono_coefficient` | `SharpLimit/Bounds.lean:42` | none | $64(\sqrt{2}/6)^{3/4} = 64/18^{3/8}$ |
| `SharpLimit.grid_limsup_of_hosono` | `SharpLimit/Bounds.lean:52` | eventual Hosono bound | $\limsup c^*(k)/k^{3/8} \le 64/18^{3/8}$ |
| `SharpLimit.grid_limit` | `SharpLimit.lean:27` | `upper` | $c^*(k)/k^{3/8} \to 64/18^{3/8}$ |
| `SharpLimit.deficiency_limit` | `SharpLimit.lean:36` | `upper` | $D(k)/k^{3/8} \to 64/18^{3/8}$ |
| `SharpLimit.above` | `SharpLimit.lean:77` | `upper`, $C_* < a$ | Eventually $s(k^2 - \lfloor a k^{3/8}\rfloor) < k$ (in particular $a = 22$) |
| `SharpLimit.threshold_limit` | `SharpLimit.lean:31` | `upper` | $K(d)/d^{8/3} \to 9/32768$ |
| `SharpLimit.threshold_asymptotic` | `SharpLimit.lean:42` | `upper` | $K(d) \sim (9/32768)\, d^{8/3}$ |
| `SharpLimit.step_limit` | `SharpLimit.lean:53` | `upper` | $K(d+1)/K(d) \to 1$ |
| `SharpLimit.gap_mean` | `SharpLimit.lean:59` | `upper` | $\frac{1}{n}\sum_{d=1}^n \frac{K(d+1)-K(d)}{d^{5/3}} \to \frac{3}{4096}$ |

In `SharpLimit.above`, `k ^ 2 - ⌊a * k ^ (3 / 8)⌋₊` uses natural-number subtraction,
which clamps to `0` if `⌊a * k^(3/8)⌋₊ > k^2`. The proof does not exploit clamping:
`deficiency_limit` yields `packingDeficiency k ≤ ⌊a * k^(3/8)⌋₊` eventually, giving
`k ^ 2 - ⌊a * k^(3/8)⌋₊ ≤ strictPackingNumber k`, and `a * k^(3/8) < k^2` holds for all
$k > a^{8/13}$ (for $a = 22$, all $k \ge 7$).

## Static Closure and Axiom Audit

All static checks ran on a fresh blob-filtered clone of
`https://github.com/Hakkush-07/square-packing` checked out at
`fb098468dd0c894b28db1ca261bce46affb1d104`, using `devtools.lean_closure` and clean-room
script
[`r1505_static_audit.py`](../../../packing/resources/web/karakus-1505-review-2026-12-30/programs/r1505_static_audit.py)
(receipt
[`static-audit.json`](../../../packing/resources/web/karakus-1505-review-2026-12-30/receipts/static-audit.json)).

- **Custody match.** Every one of the 26 files retained under
  `packing/resources/web/karakus-1505-2026-12-29/square-packing/` matches the pinned
  commit `fb098468dd0c` byte for byte (`0` mismatches).
- **Build pins.** `lean-toolchain` pins `leanprover/lean4:v4.36.0`; `lakefile.toml`
  requires only `mathlib` at `v4.36.0` (manifest commit `fc4f59e5`) with
  `relaxedAutoImplicit = false` and standard Mathlib linters enabled.
- **Import closures.**
  - `SquarePacking.Deficiency.SharpLimit` + `WallSequence`
    ([`lean-closure-sharplimit.json.gz`](../../../packing/resources/web/karakus-1505-review-2026-12-30/receipts/lean-closure-sharplimit.json.gz)):
    **1,168 modules**, **128,118 lines**, **5,977,227 bytes**, **0 missing modules**,
    only external root **`Mathlib`** (2,384 imports), **0 hits** on all 12 kernel-escape
    tokens (`sorry`, `axiom`, `native_decide`, `ofReduceBool`, `implemented_by`,
    `@[extern`, `debug.skipKernelTC`, `unsafe`, `+native`, `native := true`,
    `reduceBool`/`reduceNat`, `trustCompiler`).
  - `SquarePacking.Deficiency.WallSequence` alone
    ([`lean-closure-wallsequence.json.gz`](../../../packing/resources/web/karakus-1505-review-2026-12-30/receipts/lean-closure-wallsequence.json.gz)):
    **1,149 modules**, **125,708 lines**, **5,870,243 bytes**, **0 missing**,
    **`Mathlib`** only (2,351 imports), **0 escape tokens**.
  - Namespace breakdown of the 1,168 modules: `SquarePacking.WastedSpace` (736),
    `SquarePacking.Deficiency` (342), `SquarePacking.Fourier` (36),
    `SquarePacking.Transport` (30), `SquarePacking.Geometry` (17),
    `SquarePacking.Finite` (3), and vendored `AboveInt` (4).
  - The 19 modules in `SharpLimit \ WallSequence` are `SharpLimit`, `SharpLimit.Bounds`,
    eight `Thresholds.*` modules, six `Steps.*` modules, and three `Finite.*` modules
    pulled in through `Thresholds/Excursions.lean` importing `Steps/Envelope.lean` (none
    of which depend on external certificates).
  - The 4 vendored `AboveInt` modules under `vendor/evand/above-int/` enter along
    `WallSequence -> ... -> WastedSpace.GridThreshold.Cells -> AboveInt.SlitEnergy`; all
    4 have zero escape tokens, zero options/notations/instances, and import only
    `Mathlib` and `SquarePacking`.
- **Closure-wide construct scan (1,168 modules).** Zero occurrences of `opaque`,
  `@[csimp]`, `partial def`, `sorry`, or `axiom`. Only 7 `set_option` lines (all
  `maxHeartbeats` bumps between 600,000 and 1,600,000), 6
  `local notation "↑ₑ" => ENNReal.ofReal` lines inside `WallSequence/` proofs, and 11
  benign `instance` declarations (`IsFiniteMeasure`, `SFinite`, `IsAddHaarMeasure`,
  `Countable`, `Fintype`). No coercion, order, or power instance is shadowed.
- **Verification-file coverage.**
  - `verification/Axioms.lean` contains 2,823 `#guard_msgs` `#print axioms` checks,
    every one of which asserts only `[propext, Classical.choice, Quot.sound]`. It covers
    all 9 public theorems of `SharpLimit.lean`, all 4 of `SharpLimit/Bounds.lean`, both
    of `WallSequence.lean`, and the 4 main theorems of `Wall.lean` (`critical_pow`,
    `coefficient_of_mesh`, `feasible_iff`, `critical_allocation`, lines 1783–1816 and
    3318–3666).
  - `verification/Imports.lean:64-67` forbids `Deficiency.SharpLimit` from importing the
    earlier lower-bound or signed-block modules (`Coefficients.Paths`,
    `Coefficients.Charging`, `Coefficients.Middle`, `Coefficients.Blocks`). Our static
    audit independently confirms none of the four appears in the 1,168-module closure.
  - Because Lean did not execute here, `Axioms.lean`, `Signatures.lean`, `Imports.lean`,
    and `replay.sh` remain **unverified by local execution** until `think-6eev` runs the
    Lean 4.36.0 build.

## Mathematical Re-Derivation of the Sharp Lower Bound

We re-derived the full proof chain of
`papers/the-limiting-grid-deficiency-in-square-packing.tex` (§§1–13) and tested every
constant, exponent, and finite inequality in
[`r1505_math_checks.py`](../../../packing/resources/web/karakus-1505-review-2026-12-30/programs/r1505_math_checks.py)
(receipt
[`math-checks.json`](../../../packing/resources/web/karakus-1505-review-2026-12-30/receipts/math-checks.json)).

### 1. Scales and Normalization (§1)

Assume strict compressions inside $[0, k]^2$ with $D \le E = C k^{3/8}$ and
$k \to \infty$. Set
$$e = E^{-1/3},\quad d = e^2 = E^{-2/3},\quad \nu = E^{-5/6},\quad \mu = E^{-1/2},\quad \delta = E^{-1/12},$$
$$R = \frac{E}{e} = E^{4/3} = d^{-2},\qquad X = \frac{E}{d} = E^{5/3},\qquad Y = \frac{k}{EX} = C^{-8/3}.$$
The five angle scales satisfy $\nu \ll d \ll \mu \ll e \ll \delta$ with consecutive
ratios $E^{1/6}, E^{1/6}, E^{1/6}, E^{1/4} \to \infty$, and $d^2 R = 1$ matches the
vertical phase primitive
$\tfrac12 \int_J g^2 \to \tfrac12 \int_0^1 \lvert u(r) \rvert^2\,dr$ on a strip $J$ of
height $R$ when $g/d \to \lvert u \rvert$.

### 2. Local Rigidity, Wave Identity, and Concentration (§§2–4)

- **Local angle rigidity and phase transport (§2).** Compactness on a $B(0, 10)$ limit
  tiling plus the affine-gap lower bound $\int_0^q h \ge \tfrac12 q^2 \lvert h' \rvert$
  across each transversal edge contact bounds orientation jumps in $B(z, 4)$ by
  $O(w(z))$, giving $\int w = O(E)$ and $\sum \alpha_Q^2 = O(E^2)$. Smoothing the capped
  orientation vector $\mathbf{m}$ at fixed radius $r$ gives $\mathbf{G}$ with
  $\lVert \nabla \mathbf{G} \rVert_1 \lesssim_r E$ and transport velocity $f$ with
  $D_h \phi_h = D_v \phi_v = -(\sec g - 1) + O_r(w)$ where $g \le h = o(\delta)$.
- **Wave identity and dyadic band bound (§3).** Expanding
  $\int \psi(u(x - z_x), u(y - z_y))\,\mathbf{e}(x + y)$ over tiles in $B_2(z)$ via the
  sinc factors $T(\cos\theta + \sin\theta) = -\theta + O(\alpha^2)$,
  $T(\cos\theta - \sin\theta) = +\theta + O(\alpha^2)$, and first moments
  $-1/(2\pi\mathrm{i}) + O(\alpha)$ reproduces eq.
  (1) with exact signs:
  $$\int Z \left(-a^2 \psi + \frac{a}{2\pi\mathrm{i}}(\psi_t - \psi_s) + \frac{\psi_{st}}{(2\pi\mathrm{i})^2}\right)\,ds\,dt = 0.$$
  In particular, constant vertical phase and $t$-only horizontal phase force
  $Z' = -2\pi\mathrm{i} a Z$, i.e.
  $\mathbf{e}(\phi_h(x, y + t/d)) \approx \zeta \mathbf{e}(-t\theta/d)$, matching the
  rotation sign of `UnitSquare.coord` in `Geometry/Basic.lean:33`.
- **Dyadic exponent check (§3.2–3.3).** On $E^{-19/10} \le u \le E^{-1/4}$, balancing
  section error $O(E/h)$ and scaled transverse predictor gradient $O(hE/u)$ at
  $h = \sqrt{u} \le E^{-1/8} \ll \delta$ yields
  $\lvert \{u \le \alpha \le 2u\} \rvert \lesssim E^2 u^{-3/2}$ whenever
  $E \sqrt{u} \to \infty$ (at $u = E^{-19/10}$, $E\sqrt{u} = E^{1/20} \to \infty$).
  Below $E^{-19/10}$, $k^2 (E^{-19/10})^2 = E^{23/15} = E^{-2/15} X = o(X)$. Summing
  dyadic bands gives both (3)
  ($\sum_{\alpha_Q \le \eta d} \alpha_Q^2 \lesssim \sqrt{\eta}\,X + o(X)$) and (4)
  ($\int \min(g, Ke)^2 = o(E^2)$, using $e^2 E^{1/2} = E^{-1/6}$ above $E^{-1/4}$).
  Partitioning axes into length-$R$ intervals concentrates each middle band into
  $O_\rho(1)$ strips (§3.4), and on sampled columns the straight primitive
  $\phi_v(x, Y') + \tfrac12 \int_{-\infty}^{Y'} g(x, t)^2\,dt$ vanishes modulo 1 in
  $L^1$ up to $o(X)$ (§4.2).

### 3. Ordered Covering With One Universal Cut (§5, Proposition 1)

This is the first mechanism that doubles the effective wall constraint over earlier
separated-direction estimates:

- **Sawtooth gap price (O2) and clipping.** For $F_z(v) = \{v - z\} - \tfrac12$ and
  $p = \{w - v\} \in (0, 1)$, $q = 1 - p$, $F_z(w) - F_z(v)$ equals $p$ on an arc of
  length $q$ (with $F_z(w) + F_z(v) \in (-q, q)$) and $-q$ on an arc of length $p$ (with
  sum in $(-p, p)$), giving
  $$\mathcal{G}_p(A, B) = 2 \sup_z \{A F_z(w) - B F_z(v)\} = \max\{q\lvert A - B \rvert + p(A + B),\; p\lvert A - B \rvert - q(A + B)\}$$
  exact (verified across 2,000 numerical trials to max error $3.9 \times 10^{-11}$).
  Clipping $C_t(A) = \operatorname{sgn}(A)(\lvert A \rvert - t)_+$ never increases
  $\mathcal{G}_p$, and changing cuts once obeys
  $\lvert F_{z_-}(v) - F_{z_+}(v) \rvert \le 1 - \operatorname{dist}(z_- - z_+, \mathbb{Z})$
  ((O3), verified across 5,000 trials).
- **Single dividing column (O4) $\to$ (O5).** If prefix $1\dots j$ misses $z_-$ and
  suffix $j+1\dots k$ misses $z_+$, summing $C_i L_i = C_i (F_z(w_i) - F_z(v_i))$ by
  parts with cut $z_-$ on the prefix and $z_+$ on the suffix yields
  $D_* \le G_*/2 + (1 - \delta) M_*$, bounding $\delta \le \eta_* = o(1)$. Hence for
  every split $j$, $\min(m_-(j), m_+(j)) \le 2\eta_*$. At the first $j$ where the
  decreasing prefix miss $m_-(j)$ drops to or below the increasing suffix miss $m_+(j)$,
  each step changes either miss by at most $\max \lvert L_i \rvert = o(1)$, forcing
  $\max(m_-(j), m_+(j)) \le 2\eta_* + 2\max\lvert L_i \rvert = o(1)$. The single cut $j$
  is chosen purely from the column arcs before any periodic test $h$ is specified.
- **Translated row labels and exact cancellation (O11)–(O14).** On a good horizontal
  strip of height $H = \lceil E^{5/9} \rceil$ with $\ell = X^{-1}$,
  $b = H\ell \asymp E^{-10/9}$, and floor $t = \ell E^{-19/36}$, all five auxiliary
  ratios have exact negative powers of $E$ ($-1/18, -1/36, -1/36, -5/9, -1/18$; matching
  Lean’s `OrderedCover.lean` exponents $k^{-1/96}$ and $k^{-5/8}$ via
  $E \asymp k^{3/8}$). Advancing the strip origin by $Y_{i+1} = Y_i + L_i$ makes
  $\varphi_i = \{v_i - Y_i\}$ satisfy $\{\varphi_i - \varphi_{i+1}\} = p_i$ and selects
  the same tile with the same weight $W(z+j)$ and same offset $s_i = F_z(\varphi_i)$ on
  entry and exit. Consequently, when summing $g_i(z)$ across all interfaces
  $i = 0, \dots, k$, the slope terms $\pm s_i \tan\theta$ cancel identically, leaving
  exactly $1 - \cos\theta \le \theta^2/2$ per interior column and proving
  $\sum T_i \le \sum A_i^2 + o(\ell)$. Weight shifting between $\omega(x + s_i)$ and
  $\omega(x + s_{i+1})$ adds at most $6pu$ to branch 1 and $6qu$ to branch 2
  ($u = C b / H^2$), which is absorbed as $O(u/t) = O(E^{-1/36})$ uniformly down to
  arbitrarily short overlaps (verified across 10,000 adversarial trials including
  $p = 10^{-12}$, and confirmed against Lean’s sharper `Ordered.Price.dominant` lemma in
  `Ordered/Price.lean:159-189`).
- **Strict compression forces a peak (§5.9).** Strict shortening below $k$ caps central
  chords on every horizontal line at $k - 1$, forcing
  $1 \le \text{holes} + \sum_{\rm central}(\sec\alpha - 1) + \sum_{\rm end}\text{length}$.
  Testing against a periodic $h_0$ supported away from $0 \pmod 1$ gives
  $H \int_0^1 h_0 - o(H) \le O(H X \max\lvert A_i \rvert)$, hence $M_* \gtrsim \ell$.

### 4. Simultaneous Horizontal and Vertical Area Budget (§§6–10, eq. (W12)–(W13), (O17))

This is the second mechanism that reaches the sharp constant: avoiding double-counting
uncovered area across horizontal and vertical variations.

- **Local phase recovery and transported slope (§§6–7).** On good horizontal labels
  (Hardy–Littlewood maximal control of $b_h$), $\mathbf{e}(\phi_h)$ is nearly constant
  on boxes of radius $M/e$; integrating $\mathbf{e}(p+q)A(ep)B(eq)$ by parts in rotated
  coordinates recovers
  $\mathbf{e}(\phi_v) \approx c\,\mathbf{e}(X\sin\beta + Y(1-\cos\beta))$ with $L^1$
  error $O(K/e^2)$ (§6.4–6.5; signs verified against `UnitSquare.coord`). Averaging
  $Z = P(g)\mathbf{e}(\phi_v)$ at width $U = E^{1/9}$ defines
  $s = \operatorname{Im}(\overline{C_0} C_1)/(2\pi)$ with $\lVert D_v s \rVert_1 = o(E)$
  because $(U\tau)^{-1} = E^{-1/90} \to 0$ at $\tau = E^{-1/10}$ (§7.1). Following the
  vertical flow $D_v$ between two good horizontal trajectories at vertical separation
  $h = \lambda/e^2$ yields the exact intersection Jacobian
  $\partial x' / \partial x = J_{t_*}(Z_2)(1 + f(Z_2)^2)/(1 + f(Z'_1)^2)$ (re-derived
  from scratch by differentiating the autonomous flow identity; cross terms
  $\pm f(Z'_1) f(Z_2)$ cancel identically), establishing (W4).
- **Staggered contacts and midpoint gap bound (§8, (W10)–(W11)).** Long windows have
  width $T = E^{1/8}$ (with $U/T = E^{-1/72} \to 0$) and short tubes have width $U$
  anchored outside retained parallel long windows.
  On a staggered horizontal row pair with nominal horizontal shift
  $p \in [\rho, 1-\rho]$ ($q = 1 - p$), the left overlap (length $p$) has midpoint
  $x_i - q/2$ and the right overlap (length $q$) has midpoint $x_i + p/2$, yielding
  $2(m_L - m_R) = A_- + A_+ - 2 m L_0 s_+ + o(\omega) = Y_0 + o(\omega)$ via summation
  by parts of $s_+$ (W10). Together with $2 m_L \ge p X_0$, $2 m_R \ge q X_0$, and
  trimmed unweighted gap area $F_0 \ge p m_L + q m_R$, eliminating $m_L$ or $m_R$ gives
  $2 F_0 \ge \max\{p X_0 - q Y_0,\; q X_0 + p Y_0\} \ge \max\{\min(X_0, \lvert Y_0 \rvert),\; \rho(X_0 + \lvert Y_0 \rvert)\}$,
  and
  $\min(\lvert u - v \rvert, \lvert u + v \rvert) = \lvert \lvert u \rvert - \lvert v \rvert \rvert$
  proves (W11) (verified across 5,000 trials).
- **Joint local comparison on a test square (§9, (W12)–(W13)).** On a fixed square $S$
  of side $M_0$ with uncovered area $\varepsilon \to 0$ in its 10-enlargement, the
  limiting tiling is axis-parallel.
  Every contact is either horizontal (driving only $\partial_y G_1$, seen only by
  vertical tubes) or vertical (driving only $\partial_x G_1$, seen only by horizontal
  tubes). Marked staggered contacts are excluded from $D_{\rm out}$ by slab half-width
  $1/8 > r$, and their $\eta$-trimmed gaps collapse onto compact interior subsegments
  disjoint from thin rectangles around all unmarked contacts.
  Unmarked contacts with $q_f \le \rho$ contribute $O_{M_0}(\rho)$; unmarked contacts
  with $\rho < q_f < 1 - \rho$ would be detected and suppressed; remaining unmarked
  contacts have $q_f \ge 1 - \rho$ and obey $2(1 - 2\rho) q_f d_f \le 2 q_f^2 d_f$,
  while their disjoint affine gaps satisfy
  $\sum_{\rm unmarked} \tfrac12 q_f^2 d_f \le (1 - \sigma)\varepsilon$ with
  $\sigma = \lim \lvert \mathcal{V} \cap S \rvert / \varepsilon$. Thus
  $$2(1 - 2\rho) D_{\rm out}(S) + 4 \lvert \mathcal{V} \cap S \rvert \le (4(1 - \sigma) + 4\sigma + C_{M_0}\rho + o(1))\varepsilon.$$
  Integrating over translations gives (W12); averaging short-tube anchors over $(U, h)$
  with
  $\mathrm{d}\mathcal{M}_y = \frac{2}{hE} w_0 \lvert \Delta \Phi \rvert\,\mathrm{d}P_0$
  gives (W13):
  $$2L + 2B + 2\mathcal{T} + \lVert \mathcal{M}_x \rVert + \lVert \mathcal{M}_y \rVert \le 4 + o(1).$$
  Splitting the low, middle, and high+transverse budgets across the four walls yields
  (O17): $\sum_{s=1}^4 (2 l_s + 2 b_s + H_s) \le 4$.

### 5. Jump Pricing, Open-List Inequality, and Four-Wall AM–GM (§§11–13)

- **Jump price $4\sqrt{8}$ (§11, Proposition 2).** Between two sampled columns with
  limiting scaled tilts $u_1, u_2$ ($\Delta = u_2 - u_1$,
  $z = \lvert \Delta \rvert > 0$), shifting height by $\sigma h$
  ($\sigma = \operatorname{sgn}\Delta$, $h = \lambda/d$) produces target real phase
  increment $Q(y_2) - Q(y_1) \equiv +z\lambda \pmod 1$ (sign verified from
  $\zeta = \mathbf{e}(-Q)$ and $D(y) = \zeta(y)\mathbf{e}(\Delta d y)$). By
  $\iint B_* w_0 \Delta\Phi = o(hE)$ and $2u_+ = \lvert u \rvert + u$, each one-sided
  positive increment $\iint_{\mathcal{G}} (g_2 - g_1)$ pays at most
  $\tfrac14 hE \mathcal{M}_y(W^+) + o(hE)$ ((W15)–(W16), valid for both signs of
  $y_2 - y_1$). Weighting $(Q(y_2) - Q(y_1))_+$ by $P_* = (1 - \widehat{M}_2/(D_0 e))_+$
  uses $\max_{v \ge 0} v(1 - v/D_0) = D_0/4$ and $e h E = \lambda R$ to give
  $G_* \le (D_0 / 32)\mathcal{M}_y(W^+) + \text{err}$, while the lower bound gives
  $G_* \ge z(\lvert I \rvert - \mathcal{T}_h(W^+)/(2 D_0) - \text{err})$. Setting
  $D_0 = \sqrt{8z}$ and multiplying by $32 / D_0 = 4\sqrt{8/z}$ yields
  $4\sqrt{8z} \le 2t + n$, hence eq.
  (18):
  $$4\sqrt{8} \sum_J \int_0^1 \sum_i \sqrt{\lvert u_{i+1}(r') - u_i(r') \rvert}\,dr' \le H_s.$$
- **Sharp open-list inequality (§13.1, (O16)).** For $p = (0, p_1, \dots, p_m)$ with
  envelope $M_p(z) = \max_{\lvert p_j \rvert \le z} \lvert p_j \rvert$ and jump cost
  $D_p = \sum \sqrt{\lvert p_j - p_{j-1} \rvert}$, sorting magnitudes and capping at 1
  reduces to $0 = x_0 < \dots < x_n = U \le 1$. Combining
  $r^3(1 - r^2) \le c_{\rm open} = \tfrac25 (3/5)^{3/2}$ ($c_{\rm open}^2 = 108/3125$,
  exact polynomial certificate verified) with $a^{4/3} + b^{4/3} + a^2 b \le 1$ for
  $a + b = 1$ (proved via $1/(1+s+s^2) + 1/(1+t+t^2) - a > (2t - 1)^2(1 + t)/3 \ge 0$;
  strict for all $a, b > 0$) yields the telescoping step
  $x^2 d + U d \le c_{\rm open}\sqrt{d} + U^{5/3}((x+d)^{4/3} - x^{4/3})$, summing to
  $\int_0^1 M_p(z)^2\,dz \le c_{\rm open} D_p$. Equality holds at $p = (0, 3/5)$
  ($\text{LHS} = \text{RHS} = 18/125$); 20,000 random and perturbed lists stayed at or
  below 1.0000000 of the bound.
- **Two open lists, cap optimization, and AM–GM (§13.3–13.4).** At a single height $y$
  supporting the universal split $I_-, I_+$, sampling columns in $I_-$ and $I_+$ at cap
  levels $A z_i$ and reading the two lists inward from the two exterior zeros discards
  only the single jump crossing the split, giving
  $\int_0^1 (F_- + F_+)\,dz \le A^{3/2} c_{\rm open} H_s / (8\sqrt{8})$ and hence
  $$l_s b_s \ge 4 Y A \left(1 - \frac{A^{3/2} c_{\rm open} H_s}{16\sqrt{8}}\right) \qquad (\forall A > 0).$$
  Maximizing at $A^{3/2} = 32\sqrt{8}/(5 c_{\rm open} H_s)$ gives
  $$(l_s b_s)^3 H_s^2 \ge 64 Y^3 \cdot \frac{27}{125} \cdot \frac{1024 \cdot 8}{25} \cdot \frac{3125}{108} = 2^{17} Y^3 = 2^{17} C^{-8}.$$
  By (O17), some wall satisfies $2 l_s + 2 b_s + H_s \le 1$. Applying AM–GM to three
  copies of $2 l_s/3$, three of $2 b_s/3$, and two of $H_s/2$ gives
  $$(l_s b_s)^3 H_s^2 \le \left(\frac{3}{16}\right)^6 \left(\frac{1}{4}\right)^2 = \frac{3^6}{2^{28}},$$
  with exact polynomial uniqueness certificate
  $\frac{27}{256} - H(1 - H)^3 = \frac{1}{256}(4H - 1)^2((4H - 5)^2 + 2)$
  (`Wall/Budget.lean:43`). Comparing bounds forces
  $$C^8 \ge \frac{2^{45}}{3^6} = \frac{64^8}{18^3} = \frac{35{,}184{,}372{,}088{,}832}{729}, \qquad C \ge \frac{64}{18^{3/8}} = 21.6497449580096469\ldots$$
  Exact eighth-power margins confirm $21 < C_* < 22$:
  $2^{45} - 21^8 \cdot 3^6 = 7{,}611{,}507{,}614{,}663 > 0$ and
  $22^8 \cdot 3^6 - 2^{45} = 4{,}820{,}139{,}718{,}912 > 0$.

### 6. Manuscript-to-Lean Architecture Comparison

Cross-checking the Lean proof modules against the manuscript confirmed that Lean proves
the same geometric argument while tightening two analytic transitions cleanly (F4):

1. **No weak convergence or Radon–Nikodym differentiation.** Instead of enumerating
   rational triples $(a, K, \lambda)$ and differentiating weak limits of measures
   (§10.2, §11.5), Lean uses a one-parameter cutoff sequence $s_j = \mathrm{step}(j)$
   with $(a, K, \lambda) = (s_j^2, s_j^{-2}, s_j^4)$, proves an exact finite-scale jump
   bound in $\mathbb{R}_{\ge 0}^\infty$ (`WallPrice.priced_jump`,
   `WallPrice/Price.lean:24-62`, independently checked across 5,000 parameter points in
   `r1505_math_checks.py`), and integrates via three nested applications of Fatou’s
   lemma over `meanMass` (`WallPrice.local_to_wall`, `WallPrice/Fatou.lean:51-76`).
2. **Interior cap mesh.** Instead of the right Riemann sum on $z_i = i/n$ with an
   $O_{\epsilon, A}(1/n)$ error bound (§13.3 eq.
   (O22)), Lean samples $m$ interior points $z_i = (i + 1)/(m + 1)$
   (`Sampling/Spatial.lean:22`, `Sampling.lean:45`), so the discrete average lies below
   $\int_0^1 F(z)\,dz$ directly while replacing $2$ by $2 m/(m + 1) \to 2$.

## Hosono Interface and Conditional Limit Audit

We compared `SharpLimit.grid_limsup_of_hosono` (`SharpLimit/Bounds.lean:52-67`) directly
against Hiroaki Hosono’s Theorem 2 (#1249, A-024, audited in
[`review-2026-12-14-wand125-1249-deficiency-upper.md`](review-2026-12-14-wand125-1249-deficiency-upper.md)):

```lean
theorem grid_limsup_of_hosono {C : ℝ}
    (upper : ∀ᶠ k : ℕ in atTop, (cStar k : ℝ) ≤
      64 * (Real.sqrt 2 / 6) ^ (3 / 4 : ℝ) * (k : ℝ) ^ (3 / 8 : ℝ) +
        C * (k : ℝ) ^ (7 / 20 : ℝ)) :
    limsup gridRatio atTop ≤ critical
```

- **Exact model match.** Hosono’s Theorem 2 constructs packings of $K^2 - C$ closed unit
  squares with arbitrary rotations and pairwise disjoint open interiors in a square of
  side strictly less than $K$, proving
  $c^*(K) \le 64(\sqrt{2}/6)^{3/4} K^{3/8} + O(K^{7/20})$ as $K \to \infty$ through the
  integers. That is the exact one-sided eventual inequality parameterized by `{C : ℝ}` in
  `grid_limsup_of_hosono`.
- **Exact algebraic equivalence.** Both `SharpLimit.hosono_coefficient` and our
  clean-room script verify
  $$64\left(\frac{\sqrt{2}}{6}\right)^{3/4} = 64\left(\frac{2}{36}\right)^{3/8} = \frac{64}{18^{3/8}}, \qquad \frac{7}{20} - \frac{3}{8} = -\frac{1}{40}$$
  to 58 decimal places (`|diff| = 0E-58`) and exact eighth powers.
- **No hidden assumptions in `SharpLimit` deductions.** Given `upper`, `grid_limit`
  combines `grid_liminf` and `upper` using unconditional `grid_bdd` and
  `grid_bdd_below`; `deficiency_limit` shifts by $1/k^{3/8} \to 0$; `threshold_limit`,
  `threshold_asymptotic`, `step_limit`, and `gap_mean` use the exact inversion
  identities in `Thresholds/Endpoints.lean`, `Thresholds/Limits.lean`, and
  `Thresholds/GapMean.lean`, with exact rational constants
  $C_*^{-8/3} = (2^{45}/3^6)^{-1/3} = 9/32768$ and $(8/3)(9/32768) = 3/4096$, requiring
  no monotonicity of $c^*(k)$.

## Findings

All eight findings are **notes**. Zero blocking, major, or minor mathematical defects
were found against A-049 or A-050.

- **F1 (note). No local Lean build ran in this lane.** Lean/elan is absent from this
  review environment, so `lake build`, `verification/Axioms.lean`,
  `verification/Signatures.lean`, `verification/Imports.lean`, and
  `verification/replay.sh` were audited statically rather than executed locally.
  Machine-checked confirmation of the 1,168-module proof remains owed under
  `think-6eev`.
- **F2 (note). A-050 depends on unformalized A-024.** `SharpLimit.grid_limit`,
  `deficiency_limit`, `above`, `threshold_limit`, `threshold_asymptotic`, `step_limit`,
  and `gap_mean` (`SharpLimit.lean:27-85`) all take
  `upper : limsup gridRatio atTop ≤ critical` as an explicit hypothesis.
  Supplying it via `grid_limsup_of_hosono` invokes Hosono’s Theorem 2 (#1249, A-024),
  which is review-audited (`V3/C1`, `S4`) but not formalized in Lean (and carries an
  implicit folder-level licence, #1249 finding F2). A-050 therefore stands no higher
  than A-049 and A-024 combined.
- **F3 (note). Both claims are ineffective.** Neither A-049 nor A-050 gives an explicit
  starting grid $k_0$. Compactness enters the local orientation estimate (§2.1), the
  axis-parallel limiting tiling on test squares (§9), and diagonal subsequence selection
  (§10.2, `WallSequence/Stable.lean`), while scale ratios decay as slowly as $E^{-1/90}$
  and $E^{-1/72}$ (§7.1, §8.1). Neither result supersedes effective lower bounds such as
  Ryu’s explicit $k^{1/3}$ bound (A-011) on finite ranges, and the effective $k^{3/8}$
  constant half of Q-010 stays open.
- **F4 (note). Proof architecture differences between manuscript and Lean.** Lean
  replaces the manuscript’s rational-triple weak measure limits and Lebesgue
  differentiation (§10.2, §11.5) with a one-parameter cutoff $s_j = \mathrm{step}(j)$,
  finite-scale `WallPrice.priced_jump`, and three nested Fatou steps
  (`WallPrice/Fatou.lean:51-76`), and replaces the right Riemann sum on $i/n$ (§13.3 eq.
  (O22)) with $m$ interior points $(i+1)/(m+1)$ (`Sampling/Spatial.lean:22`). Both
  arguments are valid; the Lean variant is cleaner.
- **F5 (note). Unmentioned `K(d)` threshold corollaries and wall-allocation uniqueness.**
  Issue #1505 omits the five fixed-deletion threshold theorems in
  `SharpLimit/Bounds.lean:38` and `SharpLimit.lean:31-63` (`threshold_limsup`,
  `threshold_limit`, `threshold_asymptotic`, `step_limit`, `gap_mean`) and the scalar
  budget uniqueness theorem `Wall.critical_allocation` (`Wall.lean:73-77`), all of which
  are proved and guarded in `verification/Axioms.lean:1813-1816,3608-3651`.
- **F6 (note). Vendored `AboveInt` and 19 extra modules in `SharpLimit`.** Four modules
  from `vendor/evand/above-int/`
  (`AboveInt.{CoarseAboveInteger,SignedTileBound,SlitEnergy,SlitStability}`) enter the
  `WallSequence` import closure via `WastedSpace.GridThreshold.Cells`, and 19 extra
  modules (`Thresholds.*`, `Steps.*`, and 3 `Finite.*` modules via
  `Thresholds/Excursions.lean`) enter `SharpLimit` beyond `WallSequence`. All are clean
  with zero escape tokens and no external certificate dependencies.
- **F7 (note). Minor documentation and notation items.**
  - In `papers/the-limiting-grid-deficiency-in-square-packing.tex:41`, `\prooflink`
    points to floating `blob/main/...` rather than the pinned commit `fb098468dd0c`.
  - In the manuscript, $\delta$ is reused a third time in §13.2 (`line 1697`,
    $\delta(x) = (-\phi_v(x,y)) \bmod 1$) without mention in the Guide to local notation
    (`lines 1812-1821`), and $b$ is reused for $9/32768$ in §13.5 (`line 1791`).
  - Two small helper theorems in `Wall.lean` (`critical_pos` at line 24 and
    `Budgets.coefficient` at line 45) are not individually listed in
    `verification/Axioms.lean`, though all downstream theorems (`critical_pow`,
    `coefficient_of_mesh`, `feasible_iff`, `critical_allocation`, and all `WallSequence`
    and `SharpLimit` theorems) are guarded.
- **F8 (note). Boundary case $a = C_*$ remains open.** `SharpLimit.below` covers
  $0 \le a < C_*$ and `SharpLimit.above` covers $a > C_*$; the exact rounding behavior
  at $a = C_*$ (whether $D(k) - C_* k^{3/8}$ stays positive or changes sign) depends on
  subleading terms and remains open.

## Trust Boundaries and Rung Assessment

### Verdict

- **Claim 1 (A-049, unconditional sharp lower bound
  $\liminf D(k)/k^{3/8} = \liminf c^*(k)/k^{3/8} \ge 64/18^{3/8}$):** **Mathematically
  sound and faithfully formalized; pending local Lean 4.36.0 build and kernel replay
  (`think-6eev`).** Every step of the manuscript’s proof chain and every constant
  checked out under clean-room re-derivation, and the 1,149-module Lean closure has zero
  kernel escapes and non-degenerate real `liminf` typing.
- **Claim 2 (A-050, conditional sharp limit
  $\lim c^*(k)/k^{3/8} = \lim D(k)/k^{3/8} = 64/18^{3/8}$):** **Mathematically sound
  conditional on Hosono’s Theorem 2 (A-024); pending local Lean build of A-049
  (`think-6eev`), and bounded above by A-024’s unformalized status.** The interface
  `SharpLimit.grid_limsup_of_hosono` matches A-024’s statement and packing model
  exactly, and the conditional limit and $K(d)$ deductions are sound.

### Trust Boundaries and Ladder Rungs

| Item | Current standing after this review | Remaining gap / next rung |
| --- | --- | --- |
| **A-049** (unconditional lower bound) | **`V3/C1` (mathematical review audited, static Lean closure clean, not yet built locally)** | Local Lean 4.36.0 build, `#print axioms`, `verification/Signatures.lean`, and `replay.sh` (`think-6eev`) would lift A-049 to machine-checked Lean reproduction (matching A-014’s evidence class); human oversight or a second kernel would still be required for `V4/C4` or rung 5. |
| **A-050** (conditional limit) | **Conditional `V3/C1`**, capped by $\min(\text{A-049}, \text{A-024})$ | Even after `think-6eev` builds A-049 locally, A-050 relies on unformalized A-024 (`V3/C1`, `S4`). An unconditional machine-checked limit requires formalizing an upper-bound construction achieving $64/18^{3/8}$ (such as Hosono’s §10 construction or Karakuş’s signed-block proposal) in Lean. |

Both claims are **asymptotic theorems** with no explicit threshold $k_0$; neither
affects any finite count $n \le 324$, and neither belongs in `results.yaml` until
theorem-family registration (`think-kqi1`) is decided.
No human has reviewed this proof here.

## Recommended Frontier Updates

Do not apply these edits in this lane; they are recommendations for the records lane
once the review is accepted:

1. **A-049 (`packing/frontier/asymptotic-waste-bounds.yaml`):**
   - **Recommended status now:** promote from unreviewed pending intake to
     **`evidence_class: review_audited` (mathematical audit + clean static Lean closure,
     pending local Lean 4.36.0 build `think-6eev`)**, `effectiveness: ineffective`,
     `exponent: 0.375`, linking this review artifact.
   - **Recommended significance:** **`S4`** (matching sharp constant $64/18^{3/8}$ via
     ordered-covering universal split and coupled horizontal-vertical area accounting,
     raising the lower constant from ineffective $\Omega(k^{3/8})$ in A-014 and
     unreviewed `8.21721907` in A-046 to the exact upper-bound constant of A-024).
   - **Record notes:** note that A-049 supplies every constant below $64/18^{3/8}$ (in
     particular $21$) for A-014, supersedes A-046’s `8.21721907` lower-bound claim, and
     also implies the unconditional threshold bound $\limsup K(d)/d^{8/3} \le 9/32768$
     (`SharpLimit.threshold_limsup`). Record explicitly that local Lean
     compilation/replay awaits `think-6eev`.
2. **A-050 (`packing/frontier/asymptotic-waste-bounds.yaml`):**
   - **Recommended status now:** promote to **`evidence_class: review_audited`
     (conditional on A-024; Lean deduction pending local build `think-6eev`)**,
     `effectiveness: ineffective`, `exponent: 0.375`, linking both this review and
     [`review-2026-12-14-wand125-1249-deficiency-upper.md`](review-2026-12-14-wand125-1249-deficiency-upper.md).
   - **Recommended significance:** **`S4`** (establishes the exact limiting ratio
     $\lim c^*(k)/k^{3/8} = \lim D(k)/k^{3/8} = 64/18^{3/8}$ and the inverse threshold
     asymptotic $K(d) \sim (9/32768) d^{8/3}$ together with A-024).
   - **Record notes:** keep the conditional standing explicit (dependent on unformalized
     A-024 and awaiting local Lean build of A-049).
3. **Q-010 (`packing/frontier/open-questions.yaml`):**
   - **Recommended status:** keep `status: open_question` because Q-010 has **two
     parts** and its first part—an **effective** explicit constant $c > 0$ and explicit
     cutoff $k_0$ with $c^*(k) \ge c\,k^{3/8}$ for all $k \ge k_0$—remains open (pending
     review of A-046’s proposed effective $23^3 d^8 \le (2k)^3$ bound).
   - **Recommended `current_state` update:** record that the **second part** (existence
     and exact value of $\lim_{k\to\infty} c^*(k)/k^{3/8} = 64/18^{3/8}$) is now
     **review-audited (`V3/C1`)** by combining A-049 (Karakuş #1505, blind mathematical
     and Lean-statement review passed; local Lean 4.36.0 build queued on `think-6eev`)
     and A-024 (Hosono #1249, review-audited `V3/C1`, unformalized).

## Questions for the Author

1. **Formalizing the upper bound.** Do you plan to formalize Hosono’s §10 upper-bound
   construction (or your signed-block upper bound with $O(k^{1/3})$ error) in Lean so
   that `SharpLimit.grid_limit` becomes an unconditional theorem with no `upper`
   hypothesis?
2. **Subleading error and sign of $D(k) - C_* k^{3/8}$.** With Hosono’s $O(k^{7/20})$
   upper error and your proposed $O(k^{1/3})$ signed-block error, what order do you
   expect for the true subleading term $D(k) - C_* k^{3/8}$, and can the wall-allocation
   uniqueness ($l_s = b_s = 3/16$, $H_s = 1/4$) yield a stability theorem for
   near-optimal strict compressions?
3. **Pinned links and notation table.** Would you pin `\prooflink` in
   `papers/the-limiting-grid-deficiency-in-square-packing.tex` (line 41) to a release
   tag or commit hash rather than `blob/main`, and add the §13.2 reuse of $\delta(x)$
   and §13.5 reuse of $b$ to the Guide to local notation?
4. **Independent kernel replay and human review.** Has the `fb098468dd0c` build been
   checked with a second Lean kernel (such as `lean4lean`), and has a human
   mathematician read §§5–13 of the manuscript?

## Reproduction

All clean-room programs and receipts live in
[`packing/resources/web/karakus-1505-review-2026-12-30/`](../../../packing/resources/web/karakus-1505-review-2026-12-30/README.md).
From `packing/`:

```bash
uv run --frozen --all-extras --group dev python \
  resources/web/karakus-1505-review-2026-12-30/programs/r1505_math_checks.py \
  resources/web/karakus-1505-review-2026-12-30/receipts/math-checks.json

uv run --frozen --all-extras --group dev python -m devtools.retained_data check \
  resources/web/karakus-1505-review-2026-12-30
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
