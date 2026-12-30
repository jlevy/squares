# Xingchen Li’s Three-Phase Below-Integer Wasted-Area Bounds (#1506): Stage 4 Review

**Date:** 2026-12-30 UTC. **Subject:** the four claims of issue
[#1506](https://github.com/jlevy/squares/issues/1506) by Xingchen Li (`lixc21`,
Department of Automation, Tsinghua University), backed by a manuscript
(`paper/main.tex`, 1,971 lines) and a standalone Lean 4 formalization (`SquarePacking/`,
23 modules, 33,798 lines) in
[lixc21/square-packing](https://github.com/lixc21/square-packing/tree/4070f3cc76f126a5db341c4f28f7589e13ab83e0)
at pinned commit `4070f3cc76f126a5db341c4f28f7589e13ab83e0` (pending intake A-051 to
A-054, bearing on Q-004, Q-005, and Q-010). All four claims are asymptotic statements;
none alters any small-$n$ count $n \le 324$.

**Reviewed at:** `main` at `8341927b10` and the upstream pin `4070f3cc`.

**Reviewer:** Gemini (Google DeepMind), an AI reviewer at the strongest tier, extra-high
reasoning, the blind Stage 4 mathematical review lane `lane-r1506-1230` (bead
`think-o8tz`). This lane read only issue #1506 and a clean clone of the upstream source
at `4070f3cc` before writing its statement audit, findings, and verdict, reading no
import-lane notes or `result-requests.yaml`. It read the upstream source as data, ran no
upstream script, and performed no local Lean build (Lean 4 / `elan` is not installed in
this environment). Clean-room Python 3.14 programs and receipts live in
[`packing/resources/web/li-1506-review-2026-12-30/`](../../../packing/resources/web/li-1506-review-2026-12-30/README.md).
This is an AI mathematical and static-closure review, not a kernel replay and not a
human peer-review record.

## Summary for the Author

**The mathematical proof in `paper/main.tex` is sound across all three phases, the Lean
4 statements in `SquarePacking/Main.lean` faithfully encode the below-integer packing
problem, and static analysis finds zero escape tokens across all 23 Lean files.** Every
explicit Lean constant reported in #1506 matches exact rational recomputation to all
reported digits, and every inequality in Appendix A’s constant table (Table 2,
`tab:constants`) holds.
Three caveats bound what can be certified right now: no Lean 4 build ran here (and the
repository ships no `#print axioms` script or CI workflow), the manuscript’s definition
of $c^*(k)$ is shifted by $+1$ relative to the standard deficiency definition, and the
all-real-$x$ upper bound $W_2(x) \le C x^{3/5}$ is proved only in the manuscript (Lean
covers $\delta \in (0, \tfrac12]$).

| Claim | Lean 4 declaration (`4070f3cc`) | Lean constant | Manuscript constant | Static / math verdict |
| --- | --- | --- | --- | --- |
| A-051: Three-phase law on $\delta \in (0, \tfrac12]$ | `SquarePacking.main_three_phase_theorem` | $c_{\mathrm{lb}} \approx 8.2251 \times 10^{-171}$, $C_{\mathrm{ub}} = 2 \times 10^{24}$ | $c = 10^{-20}$, $C = 10^6$ | Sound mathematically; statement faithful; Lean build pending (F1) |
| A-052 (Q-004): Effective half-integer lower bound | `SquarePacking.minWastedArea_three_fifths_lb` at $\delta = \tfrac12$ | $2^{-2/5} c_{\mathrm{lb}} \approx 6.2335 \times 10^{-171}$ | $10^{-20}$ ($k \ge 1$); $5 \times 10^{-18}$ ($k \ge 2 \times 10^4$) | Holds; manuscript Cor. A.1(2) relies on unstated unrounded $c_3 \approx 5.39 \times 10^{-20}$ (F4); Lean build pending |
| A-053 (Q-005): Explicit $O(x^{3/5})$ upper bound | `SquarePacking.explicit_three_fifths_ub` ($\delta \in (0, \tfrac12]$ only) | $C_{\mathrm{ub}} = 2 \times 10^{24}$ on $\delta \in (0, \tfrac12]$ | $10^6$ for all real $x \ge 1$ | Manuscript extension to $\delta \in (\tfrac12, 1)$ verified; above-integer half not in Lean (F3); Lean build pending |
| A-054 (Q-010 effective half): Effective $k^{3/8}$ lower bound | `SquarePacking.phase_I_lower_bound` (for $W_2(k-\delta)$, not `cStar`) | $c_{\mathrm{phase1}} \approx 2.5248 \times 10^{-93}$ (for $W_2(k-\delta)$) | $5 \times 10^{-19}$ (for $\lim_{\delta\to 0^+} W_2(k-\delta)$) | Off-by-one mismatch with standard $c^*(k)$ (F2); yields $c^*_{\mathrm{std}}(k) + 1 \ge a_1 k^{3/8}$; Lean build pending |

- **Definitions and statements are faithful.** `SquarePacking/Basic.lean` models a
  packing as a finite set of arbitrarily rotated open unit squares inside $[0, L]^2$
  with pairwise disjoint open interiors, equivalent to closed unit squares with pairwise
  disjoint interiors. `minWastedArea L` is a true minimum (nonempty set bounded below by
  $0$), and all exponents in `threePhaseEnvelope` are explicitly typed in $\mathbb{R}$.
- **Static closure is clean, but no kernel replay ran here.** `devtools.lean_closure`
  finds 22 modules in `SquarePacking.Main`’s closure (33,795 lines; 33,798 lines across
  all 23 `.lean` files), `Mathlib` at `fc4f59e5` (`v4.36.0`) as the sole external
  import, and zero occurrences of all 12 kernel-escape tokens (`sorry`, `axiom`,
  `native_decide`, `ofReduceBool`, `implemented_by`, `@[extern`, `debug.skipKernelTC`,
  `unsafe`, `+native`, `native := true`, `reduceBool`/`reduceNat`, `trustCompiler`),
  plus zero `opaque`, `admit`, `csimp`, `notation`, `syntax`, `macro`, or `elab`.
  Because Lean 4 is unavailable here and the repository ships no `#print axioms` check
  or CI run (F1), kernel compilation and axiom confirmation remain open until a local
  build runs.
- **Exact rational recomputation matches every Lean number in #1506.** All 26 named
  rational constants across `SquarePacking/` evaluate cleanly in `fractions.Fraction`,
  matching `c_phase1`, `c_phase2`, `K0_phase3`, `c_phase3`, `c_lb`,
  $2^{-2/5} c_{\mathrm{lb}}$, and `C_ub` to all 5 reported significant digits.
- **Two issues in Corollary A.1 need revision before citing manuscript constants on the
  frontier.** First, `paper/main.tex` (lines 306 and 1916) equates $c^*(k)$ with
  $\lim_{\delta \to 0^+} W_2(k - \delta)$, which equals $c^*_{\mathrm{std}}(k) + 1$
  under the standard deficiency definition
  $c^*_{\mathrm{std}}(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$ (F2). Second, Corollary
  A.1(2)’s $W_2(k + \tfrac12) \ge 10^{-20} k^{3/5}$ does not follow from Theorem 1.1
  with rounded $c = 10^{-20}$ (since $(k+1)^{3/5}(\tfrac12)^{2/5} < k^{3/5}$ for every
  $k \ge 2$), though it does hold from the unstated unrounded constant
  $c_3 \approx 5.390 \times 10^{-20}$ (F4).

## Scope

**In scope:**

- GitHub issue [#1506](https://github.com/jlevy/squares/issues/1506) and all four
  claimed results (A-051 to A-054, bearing on Q-004, Q-005, and Q-010).
- The pinned upstream tree
  `lixc21/square-packing@4070f3cc76f126a5db341c4f28f7589e13ab83e0` (32 files total:
  `lean-toolchain`, `lakefile.toml`, `lake-manifest.json`, 23 Lean modules,
  `paper/main.tex`, `paper/main.pdf`, and metadata).
- Full statement and model audit of `SquarePacking/Basic.lean`, `Main.lean`,
  `UpperBound.lean`, `LowerBound.lean`, `UpperBound/RegionPacking.lean`, and all named
  constant definitions across `Foundations.lean`, `LevelSetMask.lean`,
  `CharacteristicFlow.lean`, and `Lower/*.lean`.
- Static import closure and 12-token escape scan via `devtools.lean_closure`.
- Clean-room exact recomputation of every explicit constant in both Lean and
  `paper/main.tex` Appendix A Table 2 (`tab:constants`) and Corollary A.1(1)–(4).
- Line-by-line mathematical re-derivation of `paper/main.tex` Sections 2–6 and Appendix
  A, including upper-bound bent-cut chaining, lower-bound tilt-gradient conservation,
  disjoint level-set localization, characteristic-flow phase tracking, diagonal
  rigidity, and all manuscript-only extensions.

**Out of scope:**

- Running `lake build`, `#print axioms`, or a second Lean kernel (Lean 4 / `elan` is not
  installed in this environment).
- Editing frontier YAML registers or running `tbd` (owned by the coordinator / import
  lane).
- Comparing against pending unreviewed submissions from other authors beyond what is
  already committed in `asymptotic-waste-bounds.yaml` and `open-questions.yaml`.

## Statement and Model Audit

Every public definition entering the main theorems lives in `SquarePacking/Basic.lean`
(lines 27–57) and `SquarePacking/Main.lean` (lines 33–55), with the constants defined in
`SquarePacking/UpperBound.lean` and `SquarePacking/LowerBound.lean`.

```lean
structure UnitSquare where
  center : Fin 2 → ℝ
  angle : ℝ

def UnitSquare.openRegion (q : UnitSquare) : Set (Fin 2 → ℝ) :=
  {x | let dx := x 0 - q.center 0
       let dy := x 1 - q.center 1
       let u := Real.cos q.angle * dx + Real.sin q.angle * dy
       let v := -Real.sin q.angle * dx + Real.cos q.angle * dy
       |u| < (1 : ℝ) / 2 ∧ |v| < (1 : ℝ) / 2}

structure Packing (L : ℝ) where
  squares : Finset UnitSquare
  inBox : ∀ q ∈ squares, ∀ x ∈ q.openRegion, 0 ≤ x 0 ∧ x 0 ≤ L ∧ 0 ≤ x 1 ∧ x 1 ≤ L
  pairwiseDisjoint : (squares : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion

def wastedArea {L : ℝ} (P : Packing L) : ℝ :=
  L ^ 2 - (P.squares.card : ℝ)

noncomputable def minWastedArea (L : ℝ) : ℝ :=
  sInf (Set.range (fun P : Packing L => wastedArea P))

noncomputable def threePhaseEnvelope (k : ℕ) (δ : ℝ) : ℝ :=
  max ((k : ℝ) ^ ((3 : ℝ) / 8))
    (max ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11))
         ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)))
```

Audit of the geometric and analytic model:

1. **Open versus closed unit squares.** `Packing.inBox` requires
   `q.openRegion ⊆ [0, L]^2`. Because `[0, L]^2` is closed and the closure of
   `q.openRegion` is `q.closedRegion`, `q.openRegion ⊆ [0, L]^2` holds if and only if
   `q.closedRegion ⊆ [0, L]^2`. Likewise, `q.openRegion` is the topological interior of
   `q.closedRegion`, so `PairwiseDisjoint UnitSquare.openRegion` matches the record’s
   requirement of pairwise interior-disjoint closed unit squares.
   On the upper-bound side, `UpperBound/RegionPacking.lean` defines `RegionPacking Ω`
   with `closedRegion ⊆ Ω` and `Disjoint openRegion`, proves `squares_injective`, and
   converts losslessly into `Packing L` via `RegionPacking.toPacking` (preserving
   `card`).
2. **Duplicate exclusion and arbitrary rotations.** `UnitSquare` stores
   `(center, angle)` with `angle : ℝ` unquotiented, so two distinct values of
   `UnitSquare` could represent the same rotated square (e.g. angles differing by
   $\pi/2$ or $2\pi$). However, `UnitSquare.center_mem_openRegion` proves
   `q.center ∈ q.openRegion` for every `q`, so any two `UnitSquare` values with
   overlapping open regions violate `pairwiseDisjoint`. A valid `Finset UnitSquare`
   therefore contains no geometric duplicates, and `P.squares.card` equals the exact
   count of packed unit squares.
   Arbitrary rotations are permitted; `Basic.lean:321–350` constructs an explicit
   rotated single-square witness `rotatedUnitSquarePacking` with
   $(\cos\theta, \sin\theta) = (\tfrac{12}{13}, \tfrac{5}{13})$ inside
   $[0, 2 - \tfrac14]^2$.
3. **Well-definedness of `minWastedArea`.** `Basic.lean:178, 218–238` constructs
   `Packing.empty L` (proving `Set.range wastedArea` is nonempty) and
   `wastedArea_nonneg` (using Lebesgue measure of disjoint open unit squares of volume 1
   inside $[0, L]^2$, proving `0 ≤ wastedArea P` for every `L : ℝ`). Hence `sInf` never
   falls back to a junk default; because `P.squares.card ∈ {0, ..., ⌊L^2⌋}`, the range
   is finite and `minWastedArea L` equals the exact minimum $L^2 - N(L)$.
4. **Real exponents and quantifiers.** In `threePhaseEnvelope`, every base is cast to
   `ℝ` and positive (`k ≥ 2`, `0 < δ`), and every exponent carries an explicit `: ℝ`
   ascription (`(3 : ℝ) / 8`, `(6 : ℝ) / 11`, `(3 : ℝ) / 11`, `(3 : ℝ) / 5`,
   `(2 : ℝ) / 5`), ruling out integer-division truncation.
   The main theorems in `SquarePacking/Main.lean:33–55` are:

```lean
theorem main_three_phase_theorem (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    c_lb * threePhaseEnvelope k δ ≤ minWastedArea ((k : ℝ) - δ) ∧
    minWastedArea ((k : ℝ) - δ) ≤ C_ub * threePhaseEnvelope k δ

theorem main_three_phase_packing_theorem (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    (∀ P : Packing ((k : ℝ) - δ), c_lb * threePhaseEnvelope k δ ≤ wastedArea P) ∧
    (∃ P : Packing ((k : ℝ) - δ), wastedArea P ≤ C_ub * threePhaseEnvelope k δ)

theorem minWastedArea_three_fifths_ub (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    minWastedArea ((k : ℝ) - δ) ≤ C_ub * (k : ℝ) ^ ((3 : ℝ) / 5)
```

5. **Scope omissions relative to #1506 and the manuscript.** Neither `s(n)` nor `c*(k)`
   is defined anywhere in `SquarePacking/`, so Claim 4 is formalized only as the uniform
   below-integer waste bound `phase_I_lower_bound` (`c_phase1 * k^(3/8) ≤ wastedArea P`)
   and `minWastedArea_three_eighths_lb` (`c_lb * k^(3/8) ≤ minWastedArea (k - δ)`).
   Likewise, `explicit_three_fifths_ub` and `minWastedArea_three_fifths_ub` require
   `δ ≤ 1 / 2` and do not cover the above-integer half $\delta \in (\tfrac12, 1)$ (F3).
6. **Build pins and missing axioms script.** `lean-toolchain` pins
   `leanprover/lean4:v4.36.0`; `lakefile.toml` sets `autoImplicit = false`,
   `relaxedAutoImplicit = false`, `maxHeartbeats = 800000`, and declares a single
   library `SquarePacking` with `mathlib` at `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`
   (matching `v4.36.0` in `lake-manifest.json`). The repository ships **no**
   `Axioms.lean` or `#print axioms` verification file and **no** `.github/workflows/` CI
   logs (F1).

## Static Closure and Explicit Constants Recomputation

### Import Closure and Escape Scan

Running `devtools.lean_closure` on `SquarePacking.Main` at commit `4070f3cc` (summary in
[`receipts/lean-closure-summary.txt`](../../../packing/resources/web/li-1506-review-2026-12-30/receipts/lean-closure-summary.txt),
full report SHA-256 `62acfc0957c137031dea6b86bd05b5ec2da720fa4cb71de39836a3b9fc22a89a`)
plus an independent static scan across all 23 `.lean` files
([`programs/r1506_lean_constants.py`](../../../packing/resources/web/li-1506-review-2026-12-30/programs/r1506_lean_constants.py))
confirms:

- **Closure size:** 22 modules (33,795 lines) in `SquarePacking.Main`’s closure; only
  the 3-line root umbrella `SquarePacking.lean` sits outside it (23 files, 33,798 lines
  total, matching #1506 to the exact line).
- **External imports:** `Mathlib` only (22 import lines), `missing = []`.
- **Escape tokens:** `0` hits across all 12 tokens (`\bsorry\b`, `^\s*axiom\b`,
  `\bnative_decide\b`, `\bofReduceBool\b`, `\bimplemented_by\b`, `@\[extern`,
  `debug\.skipKernelTC`, `\bunsafe\b`, `\+native\b`, `\bnative\s*:=\s*true\b`,
  `\breduce(?:Bool|Nat)\b`, `\btrustCompiler\b`), and `0` hits for `admit`, `opaque`,
  `csimp`, `notation`, `syntax`, `macro`, `elab`, or `#print axioms`.
- **Options and instances:** 8 `set_option maxHeartbeats` lines (ranging from `800000`
  to `2400000` in `PhaseDefect.lean` and `SmoothedMode.lean`) and 1 `instance`
  declaration (`Foundations.lean:67`, `instIsNegInvariantVolumeFin2`, a proved property
  of 2D Lebesgue measure).
  Neither affects kernel soundness.

### Exact Recomputation of All Lean Constants

[`programs/r1506_lean_constants.py`](../../../packing/resources/web/li-1506-review-2026-12-30/programs/r1506_lean_constants.py)
evaluates every named constant in `SquarePacking/` in exact `fractions.Fraction` and
60-digit `decimal.Decimal` arithmetic
([`receipts/lean-constants-audit.json`](../../../packing/resources/web/li-1506-review-2026-12-30/receipts/lean-constants-audit.json)).
All 26 constants are strictly positive exact rationals, and every approximation cited in
#1506 matches to all 5 reported significant digits:

| Constant | Lean location | Exact rational value (12 sig. figs.) | Active branch / comparison |
| --- | --- | --- | --- |
| `K1_mol2D`, `K2_mol2D`, `K3_mol2D` | `Lower/Geometry.lean:792–794` | $84$, $924$, $9240$ | Numerical $L^1$ norms of `mol2D_unit`: $3.04$, $14.19$, $83.72$ |
| `C_loc` | `Lower/OrientationRigidity.lean:24` | $5.00000000000 \times 10^{7}$ | Paper uses $2 \times 10^7$ |
| `C_con` | `Lower/OrientationRigidity.lean:27` | $1.34400000336 \times 10^{12}$ | $20 \cdot 84 \cdot (2 + 16 C_{\mathrm{loc}})$ |
| `C_sob` | `Foundations.lean:875` | $7.05600003528 \times 10^{23}$ | $(25/64) C_{\mathrm{con}}^2$ |
| `C_AS` | `Foundations.lean:1372` | $8.06400002016 \times 10^{13}$ | $60 C_{\mathrm{con}}$ |
| `c_floor` | `Foundations.lean:2362` | $4.42885485314 \times 10^{-26}$ | Winner: $1/(32 C_{\mathrm{sob}} + 1)$ |
| `C_mask` | `LevelSetMask.lean:31` | $2.16773760542 \times 10^{18}$ | $(200 K_1^2 + 200 K_2 + 200 K_1 + 100) C_{\mathrm{con}} + K_1$ |
| `C_mask_weighted` | `LevelSetMask.lean:34` | $2.66112000665 \times 10^{16}$ | $(3000 + 200 K_1) C_{\mathrm{con}}$ |
| `C_flux` | `LevelSetMask.lean:37` | $8.96223554241 \times 10^{19}$ | $1 + 41 C_{\mathrm{mask}} + 28 C_{\mathrm{mask\_weighted}}$ |
| `C_fl`, `C_fl_acc` | `Lower/BadSets.lean:33, 36` | $1.61280000403 \times 10^{14}$, $4.30080001075 \times 10^{16}$ | $120 C_{\mathrm{con}}$, $60 + 32000 C_{\mathrm{con}}$ |
| `C_sec`, `C_pred` | `Lower/BadSets.lean:39, 42` | $4.33628161084 \times 10^{16}$, $9.32473999926 \times 10^{29}$ | Linear and quadratic flow constants |
| `C_mode` | `Lower/PredictedPhase.lean:132` | $4.27029122135 \times 10^{29}$ | $2000 (K_1 + 1)(C_{\mathrm{con}}^2 + C_{\mathrm{con}} + C_{\mathrm{sob}} + 1)$ |
| `C_rig1`, `C_rig2` | `CharacteristicFlow.lean:51, 55` | $3.41624203695 \times 10^{31}$, $9.00602373805 \times 10^{48}$ | Diagonal rigidity constants |
| `C_def` | `CharacteristicFlow.lean:60` | $1.15113340727 \times 10^{78}$ | Winner: $100 / c_{\mathrm{floor}}^3$ (vs $3.345 \times 10^{73}$) |
| `C_A` | `CharacteristicFlow.lean:65` | $1.84181345163 \times 10^{80}$ | $10000 C_{\mathrm{sob}} + 160 C_{\mathrm{def}}$ |
| `c_phase1` | `LowerBound.lean:46` | $2.52484723864 \times 10^{-93}$ | Winner: main corner-zone branch; matches #1506 (`2.5248e-93`) |
| `c_phase2` | `LowerBound.lean:53` | $4.51990876830 \times 10^{-117}$ | Winner: main $D^{11/3}$ branch; matches #1506 (`4.5199e-117`) |
| `K0_phase3` | `LowerBound.lean:59` | $3.06968908604 \times 10^{77}$ | Winner: $1/(16 C_{\mathrm{AS}} c_{\mathrm{phase1}})$; matches #1506 (`3.0697e+77`) |
| `c_phase3` | `LowerBound.lean:63` | $8.22509110162 \times 10^{-171}$ | Winner: `c_phase1 / K0_phase3`; matches #1506 (`8.2251e-171`) |
| `c_lb` | `LowerBound.lean:70` | $8.22509110162 \times 10^{-171}$ | Equals `c_phase3`; matches #1506 (`8.2251e-171`) |
| $2^{-2/5} c_{\mathrm{lb}}$ | Derived at $\delta = \tfrac12$ | $6.23345342189 \times 10^{-171}$ | Matches #1506 (`6.2335e-171`) |
| `C_ub` | `UpperBound.lean:1143` | $2.00000000000 \times 10^{24}$ | Covers $k < 10^{24}$ grid and $k \ge 10^{24}$ ($2.88 \times 10^{18} + 32$) |

Why `c_lb` in Lean is $10^{150}$ times smaller than the manuscript’s $10^{-20}$ (F6):
Lean uses a $C^5$ polynomial mollifier $(7/\pi)(1-r^2)_+^6$ with coarse rational bounds
`K1_mol2D = 84`, `K2_mol2D = 924`, `C_loc = 5e7`, and avoids irrational fractional
powers inside `def` by replacing $c \le B^{1/p}$ with $c \le B$ (using $c^p \le c$ for
$c \in (0, 1]$ and $p > 1$) across `c_floor`, `c_phase1`, `c_phase2`, and `c_phase3`.
That keeps every exported Lean constant an elementary rational expression at the cost of
roughly 150 orders of magnitude.

### Exact Recomputation of Manuscript Appendix A Table 2 and Corollary A.1

[`programs/r1506_manuscript_audit.py`](../../../packing/resources/web/li-1506-review-2026-12-30/programs/r1506_manuscript_audit.py)
re-derives every entry of `paper/main.tex` Appendix A Table 2 (`tab:constants`, lines
1882–1909) from the proof text in Sections 2–6
([`receipts/manuscript-audit.json`](../../../packing/resources/web/li-1506-review-2026-12-30/receipts/manuscript-audit.json)):

| Paper constant | Proof formula / source | Clean-room recomputation | Table 2 claim | Status |
| --- | --- | --- | --- | --- |
| $K_1, K_2$ | $\varphi_1(x) = \frac{5}{\pi}(1-r^2)_+^4$ (App. A.1) | $K_1 = \frac{256}{63} \approx 4.0635$; $K_2 \le \frac{8640}{343} \approx 25.1895$ (true $\approx 20.17$) | $K_1 < 4.1$, $K_2 < 26$ | Exact |
| $C_P, C_P'$ | 2D $L^1$ Poincaré (App. A.1) | $5\sqrt{2} \approx 7.0711$; $2\sqrt{2}/\sqrt{0.16\pi} \approx 3.9894$ | $< 7.1$, $\le 4$ | Exact |
| $C_{\mathrm{loc}}$ | $9/(0.056 \cdot 0.003^2)$ (Lemma 2.3) | $1.7857 \times 10^7$ | $2 \times 10^7$ | Holds |
| $C_{\mathrm{con}}$ | $20 K_1(\tfrac{\pi}{2} + 4\pi C_{\mathrm{loc}})$ | Exact $2.04253 \times 10^{10}$; with $K_1 = 4.1$: $2.0609 \times 10^{10}$ | $\approx 2.0425 \times 10^{10} < 2.1 \times 10^{10}$ | Exact |
| $C_{\mathrm{Sob}}$ | $\frac{25}{64} C_{\mathrm{con}}^2$ (Cor. 2.4) | From $2.1 \times 10^{10}$: $1.7227 \times 10^{20}$ | $\le 1.73 \times 10^{20}$ | Holds |
| $c_0$ | $\frac{3}{800 C_{\mathrm{con}}}$ (Lemma 2.5(2)) | Exact $1.8360 \times 10^{-13}$; from $2.1 \times 10^{10}$: $1.7857 \times 10^{-13}$ | $\ge 1.78 \times 10^{-13}$ | Holds |
| $C_{\mathrm{flux}}$ | $1 + (2176 + 98 K_1) C_{\mathrm{con}}$ (Prop. 4.3) | $K_1$ coeff $97.013 < 98$; $2577.8 C_{\mathrm{con}} \le 5.413 \times 10^{13}$ | $\le 2600 C_{\mathrm{con}} \le 5.46 \times 10^{13}$ | Holds |
| $C_{\mathrm{fl}}, C_{\mathrm{fl}}'$ | Lemma 5.2(1)–(2) | $5.5479 C_{\mathrm{con}}$, $528.79 C_{\mathrm{con}}$ | $\le 6 C_{\mathrm{con}}$, $\le 540 C_{\mathrm{con}}$ | Holds |
| $C_{\mathrm{sec}}, C_{\mathrm{pred}}$ | Lemma 5.2(3)–(4) | $18.375 C_{\mathrm{con}}$ (sum coeff $17.93$), $231.0 C_{\mathrm{con}}^2$ | $\le 20 C_{\mathrm{con}}$, $\le 240 C_{\mathrm{con}}^2$ | Holds |
| $C_{\mathrm{mode}}$ | Lemma 5.3(3) (dominated by $40\pi/c_0$) | $34{,}491.3 C_{\mathrm{con}}^2$ ($K_1=4.1$); $34{,}489.5 C_{\mathrm{con}}^2$ (exact) | $\le 3.5 \times 10^4 C_{\mathrm{con}}^2$ | Holds |
| $C_{*,1}, C_{*,2}$ | Prop. 5.4 Steps 1–2 | $23{,}087 C_{\mathrm{con}}$, $4{,}932{,}043 C_{\mathrm{con}}^2$ (rounded inputs); $4{,}545{,}157 C_{\mathrm{con}}^2$ (exact, Bound C) | $\le 3.0 \times 10^4 C_{\mathrm{con}}$, $\le 5.0 \times 10^6 C_{\mathrm{con}}^2$ | Holds (tight 1.36% margin on rounded $C_{*,2}$, F5) |
| $C_{\mathrm{def}}(\epsilon), C_{\mathrm{A}}$ | Prop. 5.4 Step 3 | $1.357 \times 10^{35}/\epsilon$ (rounded inputs); $C_{\mathrm{A}} = 4 C_{\mathrm{def}}(0.10)$ | $\le 2.0 \times 10^{35}/\epsilon$, $\le 8.0 \times 10^{36}$ | Holds |
| $c_1$ (Phase I) | $(32 C_{\mathrm{vert}}' C_{\mathrm{con}})^{-3/8}$ | $9.732 \times 10^{-19}$ (from Table 2); $1.170 \times 10^{-18}$ (exact) | $\ge 5 \times 10^{-19}$ | Holds |
| $c_2$ (Phase II) | $((3/16)/C_4)^{3/11}$ | $8.216 \times 10^{-19}$ (linear $2.06 \times 10^{-16}$, large-$a$ $5.58 \times 10^{-17}$) | $\ge 5 \times 10^{-19}$ | Holds |
| $k_0$ (Phase III) | $\lceil (120 C_{\mathrm{con}} c_1)^{-8/11} \rceil$ | Exact $C_{\mathrm{con}}$ gives $19{,}925.49 \to 19{,}926$ (using $2.1 \times 10^{10}$ gives $19{,}528$) | $19{,}926$ | Holds using exact $C_{\mathrm{con}}$ (F5) |
| $c_3$ (Phase III) | $\min(c_1 k_0^{-9/40}, \dots)$ | Small-$k$: $5.390 \times 10^{-20}$; large-$k$ min: $8.929 \times 10^{-17}$ | $\ge 10^{-20}$ | Holds |
| $C_1, C_1', C$ | Lemmas 3.2–3.3, Sec. 3.3 | Depth-1: $80.0 \le 85$; depth-0: $12{,}289 \le 12{,}500$; Sec. 3.3 max $< 3.18 \times 10^5$ | $12{,}500$, $20{,}000$, $10^6$ | Holds |

## Mathematical Re-Derivation

Every section of `paper/main.tex` was read in full and re-derived from scratch, with all
elementary algebra and parameter inequalities independently cross-checked in
`programs/r1506_manuscript_audit.py`.

### Upper Bound (Section 3 and `SquarePacking/UpperBound*`)

The unified construction retains an axis-aligned core $[0, k - b]^2$ (zero waste) and
absorbs $\delta$ in two tilted border strips of width $W = b - \delta$ and lengths
$k - b$ and $L = k - \delta$. In each strip, solving
$b\cos\theta_1 + \sin\theta_1 = b - \delta$ forces
$\theta_1 \asymp \max(1/b, \sqrt{\delta/b})$, explaining why the linear overhang
$+\sin\theta_1$ creates a floor $\theta_1 \gtrsim 1/b$ as $\delta \to 0^+$.

1. **Single bent-cut block (Lemma 3.1).** Mixing tilted columns at slope $T$ with a
   lower-right staircase of $0^\circ$ rows bends the right cut inward from $T$ to
   $T' = T - \kappa$ ($\kappa = q^2 d / z$). Disjointness in shear coordinates
   $\xi = x + T\tilde y$, double counting of the $M P$ squares, and roof containment all
   hold. The exact signed area identity (3.2) was re-derived and tested numerically
   against exact Shoelace polygon area across 180 parameter combinations covering
   $T \in [10^{-3}, 0.05]$ and $z \in [4 T^3, T]$, agreeing to machine precision (max
   relative error $6.21 \times 10^{-16}$); mutating the sign of the $-(w+\eta)^2/(2zd)$
   term is detected with error $> 1$ (control 3).
2. **Two-level slab chaining (Lemmas 3.2 and 3.3).** Slicing $[0, W_{\mathrm{int}}]$
   into fixed-width slabs of length $\le \lfloor \frac12 T_0^{-3} \rfloor$ keeps
   $T_m \in [0.84 T_0, T_0]$ across every slab.
   Choosing $N_0 = \lceil r_0 + 0.55 \rceil$ and $N_m = N_{m-1} + 2$ ($m \ge 1$) forces
   the initial drop $Y_1 < Y_0$ (eq.
   (3.5)), splitting the transition band $[Y_1, Y_0]$ into a zero-waste integer
   rectangle and one rotated step wall of height $\le 6.6 T_0^{-2}$, while bounding
   subsequent step jumps $|Y_m - Y_{m-1}|$. Packing the four walls per slab at depth 1
   with slope $s = \frac12 \sqrt{T_{\mathrm{init}}}$ checks out numerically
   ($80.0 \le 85$ at depth 1; $12{,}289.2 \le 12{,}500$ at depth 0; real-width right
   band in Lemma 3.3 gives $C_1' = \frac32 C_1 + 42 < 20{,}000$).
3. **Three-phase parameter schedule and all-real-$x$ extension (Section 3.3 and
   Corollary A.1(4)).** Balancing $k\theta_1 + bT + b\theta_1/T + T^{-3/2}$ gives the
   three regimes of Table 1 in Section 3.3 with breakpoints $\delta = k^{-5/8}$ and
   $\delta = k^{-3/7}$. Testing 84 points across
   $k \in \{10^4, 10^4+1, 10100, 2\times 10^4, 10^5, 10^8\}$ and
   $\delta \in (0, 1)$—including $\delta \in (\tfrac12, 1)$ up to $1 - 10^{-6}$—finds
   zero hypothesis failures in Lemmas 3.2–3.3 and Section 3.3, with maximum coefficient
   $3.18 \times 10^5$ against the three-phase envelope and $2.32 \times 10^5$ against
   $x^{3/5}$ (for $x \in [1, 10^4]$, the $\lfloor x \rfloor \times \lfloor x \rfloor$
   grid wastes $< 79.63\,x^{3/5}$). The manuscript’s extension to
   $W_2(x) \le 10^6 x^{3/5}$ for all real $x \ge 1$ holds as written; it is simply not
   yet formalized in Lean (F3).

### Lower Bound (Sections 2, 4, 5, and 6)

1. **Pinwheel extension, tilt-gradient conservation, Sobolev, and sawtooth (Section
   2).** The pinwheel exterior extension tiles $\mathbb{R}^2 \setminus [0, L]^2$ with
   zero added void, aligning $Q_{\mathrm{BL}}$ to $(0, L)$ and $Q_{\mathrm{BR}}$ to
   $(0, 0)$. In Lemma 2.3, Step 1’s three-case horizontal-slice argument for the open
   void wedge $W_{\mathrm{mid}}$ is airtight: convexity and disjointness keep any third
   square entering $W_{\mathrm{mid}}$ flanked by $S$ and $S'$ at both guarding heights
   $y_1, y_2$, and each of cases (i)–(iii) forces $y_{\max} - y_1$ or $y_2 - y_{\min}$
   below $1/2$, contradicting $y_{\max} - y_{\min} \ge 1$. Step 2’s pigeonhole circle
   chain over $|\mathcal{F}| \le 10$ squares yields
   $C_{\mathrm{loc}} \ge 9/(0.056 \cdot 0.003^2) \approx 1.786 \times 10^7 < 2 \times 10^7$.
   The 2D Gagliardo–Nirenberg–Sobolev step (Corollary 2.4) and the $1$-periodic sawtooth
   projection surplus (Lemma 2.5, including the waste floor
   $D \ge c_0 = \frac{3}{800 C_{\mathrm{con}}}$) hold cleanly.
2. **Disjoint level-set product mask and fixed-phase flux (Section 4).** Slicing the
   single smoothed tilt field $\tilde s = \varphi_{0.05} * \vartheta$ into pairwise
   disjoint open dyadic bands
   $\Omega_m = \{\frac{1}{16}\theta_m < \tilde s < \frac14\theta_m\}$ yields the shared
   additive budget $\sum_m B_m \le C_{\mathrm{con}} D$. Every combinatorial coefficient
   in Lemma 4.1(M1)–(M4)—including the 1-, 2-, and 3-factor Frobenius sums
   $(\frac{68}{15} K_1^2 + \frac{24}{5} K_2) C_{\mathrm{con}} D$ for
   $\|D^3 G\|_{L^1, F}$ and the radial collar bound (4.2)—checks out identically.
   In Lemma 4.2, the square moments, near-lattice positivity
   ($0.993 \cos^2(0.42\pi) \approx 0.0614 > 0.06$ for $\delta \le 0.35$), second-order
   $L^1$ Poincaré inequality, and four-corner IBP (where the shift $\frac\delta 2$ gives
   $+\sin^2(\pi\delta)/(4\pi^2) \ge 0$ at all four corners of $[0, L]^2$, verified
   numerically to $7.7 \times 10^{-5}$) all hold, giving Proposition 4.3 with
   $C_{\mathrm{flux}} \le 2600 C_{\mathrm{con}}$.
3. **Characteristic-flow phase tracking and diagonal rigidity (Section 5).** Lemma 5.1’s
   distributional axial current has zero normal jump across all four edges of each
   square. Lemma 5.2’s characteristic flow bounds $|E_{\mathrm{bad}}^{\mathrm{H}}(x)|$,
   tracks $u_h \overline{w_h}$ along good trajectories (noting that vertical edges carry
   zero jump and horizontal edges of both interior and exterior pinwheel squares enter
   the disjoint-square $L^1$ contraction bound with Jacobian $\ge 0.10$ and segment
   length $< 0.33$), and produces the section-defect bound (5.4) and weighted prediction
   bound (5.5). Lemma 5.3’s backward-label map $\Psi(x, y) = (x_0, y_0)$ is a global
   $C^3$ diffeomorphism ($\det D\Psi \ge (\partial_1 x_0)(\partial_2 y_0) > 0$,
   fixed-point contraction $|g'| \le 9\tau^2 < 0.01$), and differentiating the transport
   PDE cancels $\pm v_\tau (\partial_1 \Phi_{\mathrm{vert}})^2$ identically.
   Every term of Proposition 5.4 (zero-endpoint IBP, Terms 1–4, 2D FTC overlap
   multiplicity $(2+\sqrt{2})(0.4+\sqrt{2}) \approx 6.194 < 7$, far-shell
   $\Lambda$-cancellation, and Step 3’s $L \ge \frac{1}{8 c_0}$ check where
   $(c_0 L)^{2/3} \ge \frac14 \iff L \ge \frac{1}{8 c_0}$) re-derives without error.
4. **Synthesis of Phases I–III (Section 6).**
   - *Phase I:* Horizontal-slice counting on $M_{\mathrm{mid}}$ forces
     $|G_{\mathrm{mid}}| \ge \frac18 k$ for $k \ge 16$; every $y \in G_{\mathrm{mid}}$
     hits a corner zone $C_Q$ of measure $2\sin\theta_Q$, and squares with
     $\sin\theta_Q \le \frac{1}{100}$ satisfy
     $\dist(c_{Q,2}, \mathbb{Z} + \frac12) \ge 0.3699$, hence
     $|u_v - 1| > 1.78 > \frac18$ throughout $Q$. Multiplying
     $|Z_{\mathrm{vert}}^{**}| \lesssim D^{5/3}$ by the slice-supremum integral
     $\lesssim D$ yields $k \lesssim D^{8/3}$, i.e., $D \ge c_1 k^{3/8}$ for all
     $k \ge 2$ and $\delta \in (0, \frac12]$.
   - *Phase II:* Pairing fixed-phase flux (Proposition 4.3) with
     $|\mathcal{A}_{0.03}| \le C_{\mathrm{A}} k D^{5/3}$ inside the sawtooth bound
     yields $\frac38 k\delta \le C_3 D + C_4 D^{11/3}/k$, giving
     $D \ge c_2 \min(k\delta, k^{6/11}\delta^{3/11})$ on $\delta \in (0, 0.35]$.
   - *Phase III:* Phase I’s $D \ge c_1 k^{3/8}$ guarantees
     $\Lambda = \frac{40 C_{\mathrm{con}} D}{L} \ge \frac{\delta^2}{L^2}$ for all
     $k \ge k_0 = \lceil (120 C_{\mathrm{con}} c_1)^{-8/11} \rceil = 19{,}926$, allowing
     diagonal rigidity (5.8) inside the sawtooth bound all the way down to
     $\delta = k^{-3/7}$, yielding
     $\frac38 k\delta \le (1 + C_{*,1}) D + C_{*,2}\sqrt{80 C_{\mathrm{con}}} D^{5/2}/k^{1/2}$
     and hence $D \ge c_3 k^{3/5}\delta^{2/5}$.
   - *Small-$k$ gap:* $0.35 < k^{-3/7}$ occurs only for $2 \le k \le 11$
     ($0.35^{-7/3} \approx 11.58$; Lean relaxes this to $k \le 16$), where the envelope
     is $< 3 k^{3/8}$, covered by $c = \min(\frac13 c_1, c_2, c_3)$.

### Manuscript-Only Extensions (Corollary A.1(2)–(4))

- **Corollary A.1(2) (half-integer lower bound):** Substituting $k \mapsto k + 1$ and
  $\delta = \tfrac12$ gives
  $W_2(k + \tfrac12) = W_2((k + 1) - \tfrac12) \ge c_3 (k + 1)^{3/5}(\tfrac12)^{2/5}$.
  For $k = 1$, $(k+1)^{3/5} 2^{-2/5} = 2^{1/5} \approx 1.149 > 1$, but for **every**
  $k \ge 2$, $(1 + 1/k)^{3/5} 2^{-2/5} \le (3/2)^{3/5} 2^{-2/5} \approx 0.9666 < 1$
  (approaching $2^{-2/5} \approx 0.7579$). Theorem 1.1 with rounded $c = 10^{-20}$
  therefore gives only $7.578 \times 10^{-21} k^{3/5}$, not $10^{-20} k^{3/5}$. The
  claimed $10^{-20} k^{3/5}$ is nonetheless **true**, because the unrounded
  $c_3 = c_1 k_0^{-9/40} \approx 5.390 \times 10^{-20}$ gives
  $2^{-2/5} c_3 \approx 4.085 \times 10^{-20} > 10^{-20}$ (and for $k \ge 20{,}000$,
  $k + 1 \ge 20{,}001 > k_0 = 19{,}926$, so the active Phase III branches give
  $\ge 6.767 \times 10^{-17} k^{3/5} > 5 \times 10^{-18} k^{3/5}$) (F4).
- **Corollary A.1(3) (deficiency $c^*(k)$):** `paper/main.tex` (lines 306 and 1916)
  defines
  $c^*(k) := \max\{m \in \mathbb{Z}_{\ge 0} : N(k - 0^+) \le k^2 - m\} = \lim_{\delta \to 0^+} W_2(k - \delta)$.
  Under the standard literature and Squares Project definition
  $c^*_{\mathrm{std}}(k) := \max\{c \ge 0 : s(k^2 - c) = k\}$, one has
  $N(k - 0^+) = k^2 - c^*_{\mathrm{std}}(k) - 1$ and hence
  $\lim_{\delta \to 0^+} W_2(k - \delta) = k^2 - M(k) = c^*_{\mathrm{std}}(k) + 1$ (for
  example at $k = 2$: $s(2) = s(3) = s(4) = 2$ and $s(1) = 1$ give
  $c^*_{\mathrm{std}}(2) = 2$, whereas $N(2 - 0^+) = 1$ and
  $\lim_{\delta \to 0^+} W_2(2 - \delta) = 3$). See Finding F2 for the exact numerical
  consequence on $c^*_{\mathrm{std}}(k)$.
- **Corollary A.1(4) (global $W_2(x) \le 10^6 x^{3/5}$ for $x \ge 1$):** Holds
  mathematically across all real $x \ge 1$, as verified above, but is not formalized in
  Lean on $\delta \in (\tfrac12, 1)$ (F3).

## Findings

No blocking mathematical error was found in the proof of the three-phase theorem.
Three major findings (one verification-boundary limit and two scope/definition
mismatches affecting Claims 3 and 4), three minor findings, and four notes are recorded
below.

### Blocking

None.

### Major

- **F1 (Major — Verification limit; repository root and `SquarePacking/`). No local Lean
  4 build ran here, and the upstream repository ships no `#print axioms` check or CI
  workflow.** Lean 4 / `elan` is absent from this environment, so `lake build` and
  `#print axioms SquarePacking.main_three_phase_theorem` were not independently
  executed. Static inspection of all 23 `.lean` files finds zero escape tokens, but the
  repository contains zero `#print axioms` commands (`grep` count 0) and no
  `.github/workflows/` directory.
  The author’s build and axiom reports in #1506 (`lake build --wfail`,
  `[propext, Classical.choice, Quot.sound]`) therefore remain author-reported until
  replayed in a Lean 4.36.0 environment.
- **F2 (Major — Claim 4 / Q-010; `paper/main.tex:306, 1916` and
  `SquarePacking/LowerBound.lean:98, 1211`). Off-by-one definition mismatch for $c^*(k)$
  against the standard deficiency definition.** `paper/main.tex` equates $c^*(k)$ with
  $\lim_{\delta \to 0^+} W_2(k - \delta)$, which is $c^*_{\mathrm{std}}(k) + 1$ in the
  standard definition $c^*_{\mathrm{std}}(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$ used by
  Ryu (2026), Karakuş (2026), and this project’s frontier (A-014, Q-010). From
  $W_2(k - \delta) \ge a_1 k^{3/8}$ alone, one obtains only
  $c^*_{\mathrm{std}}(k) \ge a_1 k^{3/8} - 1$—nonpositive until $k > a_1^{-8/3}$
  ($k > 6.35 \times 10^{48}$ for $a_1 = 5 \times 10^{-19}$; $k > 8.46 \times 10^{246}$
  for Lean’s `c_phase1` $\approx 2.5248 \times 10^{-93}$), and giving
  $c^*_{\mathrm{std}}(k) \ge \frac{a_1}{2} k^{3/8}$ unconditionally only for
  $k \ge (2/a_1)^{8/3}$ ($4.03 \times 10^{49}$ in the manuscript; $5.37 \times 10^{247}$
  in Lean). Even importing the external theorem $s(k^2 - 1) = k$
  ($c^*_{\mathrm{std}}(k) \ge 1$ for all $k \ge 2$, not proved in this source) yields
  only $c^*_{\mathrm{std}}(k) \ge \frac{a_1}{2} k^{3/8}$ for all $k \ge 2$, not
  $a_1 k^{3/8}$, because $c^*_{\mathrm{std}}(k) + 1 \ge a_1 k^{3/8}$ fails to force
  $c^*_{\mathrm{std}}(k) \ge a_1 k^{3/8}$ when $1 < a_1 k^{3/8} \le 2$. (In the
  manuscript, half of the unrounded $c_1 \approx 1.170 \times 10^{-18}$ from exact
  $C_{\mathrm{con}}$ is $5.85 \times 10^{-19} > 5 \times 10^{-19}$, whereas half of the
  Table 2 rounded $c_1 \approx 9.73 \times 10^{-19}$ is
  $4.87 \times 10^{-19} < 5 \times 10^{-19}$.) Lean defines neither $s(n)$ nor `cStar`.
- **F3 (Major — Claim 3 / Q-005; `SquarePacking/UpperBound.lean:1217` and
  `SquarePacking/Main.lean:51` vs `paper/main.tex:136, 1034, 1917`). The all-real-$x$
  upper bound $W_2(x) \le C x^{3/5}$ is manuscript-only on $\delta \in (\tfrac12, 1)$.**
  Both `explicit_three_fifths_ub` and `minWastedArea_three_fifths_ub` require
  `hδ1 : δ ≤ 1 / 2`, leaving above-integer side lengths $x \in (k, k + \tfrac12)$
  unformalized in Lean.
  Our audit verified that the manuscript’s extension of Phase III to
  $\delta \in [k^{-3/7}, 1)$ and the $\lfloor x \rfloor \times \lfloor x \rfloor$ grid
  on $[1, 10^4]$ hold mathematically, yielding $W_2(x) \le 10^6 x^{3/5}$ for all real
  $x \ge 1$ on the manuscript side (issue #1506 accurately notes that Lean covers
  $(0, \tfrac12]$).

### Minor

- **F4 (Minor — Claim 2 / Q-004; `paper/main.tex:1901, 1915`). Corollary A.1(2) omits
  the unrounded $c_3$ needed to absorb $2^{-2/5}$.** Because
  $(k + 1)^{3/5}(\tfrac12)^{2/5} < k^{3/5}$ for every $k \ge 2$, substituting Table 2’s
  stated $c = 10^{-20}$ or $c_3 \ge 10^{-20}$ into Theorem 1.1 yields only
  $7.578 \times 10^{-21} k^{3/5}$. The stated bound
  $W_2(k + \tfrac12) \ge 10^{-20} k^{3/5}$ holds only through the unstated unrounded
  value $c_3 = c_1 k_0^{-9/40} \approx 5.390 \times 10^{-20}$
  ($2^{-2/5} c_3 \approx 4.085 \times 10^{-20} > 10^{-20}$). Likewise, the
  $k \ge 2 \times 10^4$ constant $5 \times 10^{-18}$ omits its intermediate
  active-branch bound ($6.767 \times 10^{-17}$). Issue #1506 correctly applies
  $2^{-2/5}$ to Lean’s `c_lb` ($6.2335 \times 10^{-171}$).
- **F5 (Minor — `paper/main.tex:1690, 1897, 1901`). Tight margin on $C_{*,2}$ and
  exact-$C_{\mathrm{con}}$ sensitivity of $k_0 = 19{,}926$.** Recomputing Proposition
  5.4 with Table 2’s rounded inputs ($K_1 = 4.1$, $K_2 = 26$,
  $C_{\mathrm{mode}} = 35{,}000 C_{\mathrm{con}}^2$) gives
  $C_{*,2} \approx 4{,}932{,}043\, C_{\mathrm{con}}^2$, a $1.36\%$ margin below
  $5.0 \times 10^6 C_{\mathrm{con}}^2$ (widening to $9.1\%$ with exact $K_1, K_2$ and
  Bound C for $\iint \rho_{\Lambda'}^2 \lvert\psi - u_{\mathrm{pred}}\rvert$). In
  addition, $k_0 = \lceil (120 C_{\mathrm{con}} c_1)^{-8/11} \rceil = 19{,}926$ requires
  the exact value $C_{\mathrm{con}} \approx 2.04253 \times 10^{10}$ (not Table 2’s upper
  bound $2.1 \times 10^{10}$, which would give an unsafe $19{,}528$). Listing the
  intermediate subterms of $C_{*,2}$ and noting the lower bound on $C_{\mathrm{con}}$
  would make Appendix A self-auditing.
- **F6 (Minor — `paper/main.tex:1903` vs `SquarePacking/LowerBound.lean:46–70`).
  150-order-of-magnitude gap between manuscript and Lean lower constants.** The
  manuscript’s $c = 10^{-20}$ and $C = 10^6$ are not checked by Lean; Lean formalizes
  the weaker rational constants `c_lb` $\approx 8.2251 \times 10^{-171}$ and `C_ub`
  $= 2 \times 10^{24}$. Any frontier entry citing both must distinguish which constant
  is formalized and which is manuscript-only.

### Notes

- **F7 (Note — `SquarePacking/Basic.lean:27–57, 321–350`).** The Lean packing model
  (`UnitSquare`, `openRegion`, `Packing`, `wastedArea`, `minWastedArea`,
  `threePhaseEnvelope`) is faithful to unrestricted 2D unit-square packing, excludes
  duplicates, allows arbitrary real rotations, avoids `sInf` vacuity, and uses real
  exponentiation.
- **F8 (Note — Exact constant agreement).** Clean-room `Fraction` recomputation matches
  every Lean decimal approximation in #1506 (`c_phase1`, `c_phase2`, `K0_phase3`,
  `c_phase3`, `c_lb`, $2^{-2/5} c_{\mathrm{lb}}$, `C_ub`) to all 5 reported significant
  digits.
- **F9 (Note — Lean elaboration options).** `lakefile.toml` and 8 Lean modules set
  `maxHeartbeats` up to `2400000`, and `Foundations.lean:67` declares one helper
  `instance` (`instIsNegInvariantVolumeFin2`). None weakens soundness.
- **F10 (Note — Lean upper-bound threshold).** `SquarePacking/UpperBound.lean:1159`
  splits at $k < 10^{24}$ (axis-aligned $(k-1)^2$ grid giving $\le 2 \times 10^{24}$) vs
  $k \ge 10^{24}$ (three-phase bent-cut packing giving coefficient
  $32 + 16 \times 10^{16} \cdot 18 = 2.88 \times 10^{18} + 32 \le 2 \times 10^{24}$).

## Trust Boundaries and Rung Assessment

Two distinct evidence tracks sit inside #1506, with different trust boundaries:

1. **Manuscript track (`paper/main.tex`, constants $c = 10^{-20}$, $C = 10^6$, and
   Corollary A.1(1)–(4)):** Checked here by one blind AI mathematical re-derivation plus
   clean-room Python verification of Appendix A Table 2 (`tab:constants`), exact polygon
   area identities, and 84 upper-bound regime points.
   Under the project’s epistemics ladder, this supports **review-audited prose
   (V1/C1)**—no independent human referee has checked the manuscript, and the manuscript
   constants $c = 10^{-20}$ and $C = 10^6$ are not machine-checked.
2. **Lean 4 track (`SquarePacking/`, constants `c_lb` $\approx 8.2251 \times 10^{-171}$,
   `C_ub` $= 2 \times 10^{24}$, domain $\delta \in (0, \tfrac12]$):** Audited statically
   here (`devtools.lean_closure`: 22 modules, 0 escape tokens across 12 rules, Mathlib
   only; faithful statements in `Basic.lean` and `Main.lean`; exact `Fraction` constant
   verification), but **not yet compiled or axiom-checked locally** because Lean 4 /
   `elan` is unavailable here and the upstream repo ships no `Axioms.lean` or CI log
   (F1). Until a local Lean 4.36.0 build (`lake build`), a `#print axioms` receipt
   confirming `[propext, Classical.choice, Quot.sound]`, and a definition bridge (as in
   the 2 December 2026 Karakuş review) are retained, the Lean track stays at **V0/C1**
   (reported build, statically clean and mathematically audited), not V3/C3. Once that
   local Lean 4.36.0 replay and axiom check pass, A-051, A-052 (with
   $2^{-2/5} c_{\mathrm{lb}}$), A-053 (restricted to $\delta \in (0, \tfrac12]$ with
   `C_ub`), and A-054 (stated for $W_2(k - \delta) = c^*_{\mathrm{std}}(k) + 1$ with
   `c_phase1`) will be ready for **V3/C3** (still below V4/C4, which requires a second
   adversarial review and a human oversight record).

## Recommended Frontier Updates

Do not apply these edits directly from this lane; the coordinator or import lane should
weigh them alongside Stage 2 retention and a follow-up Lean 4.36.0 replay bead:

### `packing/frontier/asymptotic-waste-bounds.yaml`

Record A-051 to A-054 with **separate, explicit scope and constant labels** for the Lean
4 statements versus the manuscript extensions, keeping `evidence_class: review_audited`
(or `pending_intake` with review artifact attached until the local Lean 4.36.0 build
completes):

- **A-051 (actor `W`, unified three-phase law on $\delta \in (0, \tfrac12]$):**
  - *Scope:* Every integer $k \ge 2$ and $\delta \in (0, \tfrac12]$, matching two-sided
    bounds
    $c \max(k^{3/8}, k^{6/11}\delta^{3/11}, k^{3/5}\delta^{2/5}) \le W_2(k - \delta) \le C \max(\dots)$,
    establishing the intermediate phase $\Theta(k^{6/11}\delta^{3/11})$ on
    $[k^{-5/8}, k^{-3/7}]$ and both transition scales.
  - *Constants:* Lean `SquarePacking.main_three_phase_theorem` (`c_lb`
    $\approx 8.2251 \times 10^{-171}$, `C_ub` $= 2 \times 10^{24}$, build pending);
    manuscript Theorem 1.1 / Appendix A ($c = 10^{-20}$, $C = 10^6$, review-audited
    prose).
  - *Credit:* Xingchen Li (`xingchen-li`), noting Karakuş (Dec 2026) proposed the
    three-phase profile.
- **A-052 (actor `W`, effective half-integer lower bound — Q-004):**
  - *Scope:* Half-integers $W_2(k + \tfrac12) \ge c_{\mathrm{half}} k^{3/5}$ for every
    integer $k \ge 1$.
  - *Constants:* Lean `SquarePacking.minWastedArea_three_fifths_lb` at
    $\delta = \tfrac12$, $k \mapsto k + 1$ gives
    $2^{-2/5} c_{\mathrm{lb}} \approx 6.2335 \times 10^{-171}$ (build pending);
    manuscript Corollary A.1(2) gives $10^{-20}$ for all $k \ge 1$ (via unrounded
    $c_3 \approx 5.39 \times 10^{-20}$, F4) and $5 \times 10^{-18}$ for
    $k \ge 2 \times 10^4$ (review-audited prose).
- **A-053 (actor `W`, explicit $O(x^{3/5})$ upper bound — Q-005):**
  - *Scope split (F3):* Lean `SquarePacking.explicit_three_fifths_ub` /
    `minWastedArea_three_fifths_ub` covers only the below-integer half
    $\delta \in (0, \tfrac12]$ ($W_2(k - \delta) \le 2 \times 10^{24} k^{3/5}$ for
    $k \ge 2$, build pending); manuscript Corollary A.1(4) extends to all real $x \ge 1$
    with $W_2(x) \le 10^6 x^{3/5}$ (review-audited prose, not formalized in Lean on
    $\delta \in (\tfrac12, 1)$).
- **A-054 (actor `c_star`, effective $k^{3/8}$ lower bound — Q-010 effective half):**
  - *Scope and off-by-one correction (F2):* State the primary proved inequality as
    $\lim_{\delta \to 0^+} W_2(k - \delta) = k^2 - M(k) = c^*(k) + 1 \ge a_1 k^{3/8}$
    for every integer $k \ge 2$, with Lean `SquarePacking.phase_I_lower_bound` giving
    $a_1 = c_{\mathrm{phase1}} \approx 2.5248 \times 10^{-93}$ (build pending) and the
    manuscript giving $a_1 = 5 \times 10^{-19}$ (review-audited prose).
    Record the exact translation to standard $c^*(k) = \max\{c : s(k^2 - c) = k\}$:
    $c^*(k) \ge a_1 k^{3/8} - 1$ unconditionally (hence
    $c^*(k) \ge \frac{a_1}{2} k^{3/8}$ for $k \ge (2/a_1)^{8/3}$, or for all $k \ge 2$
    when combined with $s(k^2 - 1) = k$, A-036). Note that Ryu’s A-011
    ($0.06285 k^{1/3}$ for $k \ge 10^{24}$) remains vastly stronger numerically on all
    concrete $k$ up to $\sim 10^{400}$.

### `packing/frontier/open-questions.yaml`

- **Q-004 (effective lower constant for $W(k + \tfrac12) \ge c k^{3/5}$):** Do not mark
  fully `settled` until the local Lean 4.36.0 replay of `SquarePacking` passes; update
  `current_state` to cite A-052 (status `pending_review` or `partially_resolved`),
  noting both the review-audited manuscript constants ($10^{-20}$ for $k \ge 1$,
  $5 \times 10^{-18}$ for $k \ge 2 \times 10^4$) and the Lean constant
  $2^{-2/5} c_{\mathrm{lb}} \approx 6.2335 \times 10^{-171}$ awaiting local Lean build.
  Once the local Lean build passes, Q-004 can move to `settled` (at V3/C3).
- **Q-005 (formalized, peer-reviewed, explicit-constant $W(x) \le C x^{3/5}$):** Keep
  `open_question` (or `pending_review`): A-053 supplies a review-audited manuscript
  bound $W_2(x) \le 10^6 x^{3/5}$ for all real $x \ge 1$ and a Lean formalization with
  $C_{\mathrm{ub}} = 2 \times 10^{24}$ restricted to $\delta \in (0, \tfrac12]$ (build
  pending; above-integer $\delta \in (\tfrac12, 1)$ not in Lean, and unrefereed).
  Note coexistence with pending Karakuş A-045 / A-048 ($1800 L^{3/5}$).
- **Q-010 (effective $k^{3/8}$ lower constant and limiting ratio $c^*(k)/k^{3/8}$):**
  Keep `open_question` (or `partially_resolved` once the local Lean build passes): A-054
  resolves the effective-constant half in principle via $c^*(k) + 1 \ge a_1 k^{3/8}$
  ($a_1 = 5 \times 10^{-19}$ manuscript; $a_1 \approx 2.5248 \times 10^{-93}$ Lean,
  build pending), translating to $c^*(k) \ge \frac{a_1}{2} k^{3/8}$ for
  $k \ge (2/a_1)^{8/3}$ (or all $k \ge 2$ via A-036 $s(k^2 - 1) = k$), while the
  limiting-ratio half remains open here (pending Karakuş A-049 / A-050).

## Verdict

Separating the Lean 4 formalization from the manuscript across all four claims:

- **A-051 (three-phase law on $\delta \in (0, \tfrac12]$):**
  - *Manuscript ($c = 10^{-20}, C = 10^6$):* **Accepted as review-audited prose
    (V1/C1).** The full proof in Sections 2–6 and Appendix A re-derives cleanly with all
    Table 2 inequalities verified (noting the tight 1.36% margin on rounded $C_{*,2}$
    and exact $C_{\mathrm{con}}$ requirement for $k_0$, F5).
  - *Lean 4 (`main_three_phase_theorem`, `c_lb` $\approx 8.2251 \times 10^{-171}$,
    `C_ub` $= 2 \times 10^{24}$):* **Statement faithful, static closure clean (0/12
    escapes), constants exact; local Lean 4.36.0 build and `#print axioms` replay
    required before V3/C3 (F1).**
- **A-052 (Q-004, effective half-integer lower bound):**
  - *Manuscript ($10^{-20}$ for $k \ge 1$; $5 \times 10^{-18}$ for
    $k \ge 2 \times 10^4$):* **Accepted as review-audited prose (V1/C1)**, with the
    minor qualification that Corollary A.1(2) relies on unrounded
    $c_3 \approx 5.39 \times 10^{-20}$ rather than Table 2’s rounded $10^{-20}$ (F4).
  - *Lean 4 (`minWastedArea_three_fifths_lb` at $\delta = \tfrac12$, giving
    $2^{-2/5} c_{\mathrm{lb}} \approx 6.2335 \times 10^{-171}$):* **Statement faithful
    and constant exact; local Lean build pending (F1).**
- **A-053 (Q-005, explicit $O(x^{3/5})$ upper bound):**
  - *Manuscript ($W_2(x) \le 10^6 x^{3/5}$ for all real $x \ge 1$):* **Accepted as
    review-audited prose (V1/C1)**; extension across $\delta \in (\tfrac12, 1)$ and
    $[1, 10^4]$ verified.
  - *Lean 4 (`explicit_three_fifths_ub`, `C_ub` $= 2 \times 10^{24}$):* **Covers only
    $\delta \in (0, \tfrac12]$ (F3);** statement faithful on that domain, local Lean
    build pending (F1).
- **A-054 (Q-010 effective half, $k^{3/8}$ lower bound):**
  - *Manuscript ($5 \times 10^{-19} k^{3/8}$) and Lean 4 (`phase_I_lower_bound`,
    `c_phase1` $\approx 2.5248 \times 10^{-93}$):* **Accepted for
    $\lim_{\delta \to 0^+} W_2(k - \delta) = c^*_{\mathrm{std}}(k) + 1$, with a Major
    correction (F2) on $c^*_{\mathrm{std}}(k)$:** as written, neither proves
    $c^*_{\mathrm{std}}(k) \ge a_1 k^{3/8}$ for all $k \ge 2$; both yield
    $c^*_{\mathrm{std}}(k) \ge a_1 k^{3/8} - 1$ unconditionally and
    $c^*_{\mathrm{std}}(k) \ge \frac{a_1}{2} k^{3/8}$ for all $k \ge 2$ when combined
    with $s(k^2 - 1) = k$ (Lean defines neither $s$ nor `cStar`, and local Lean build is
    pending, F1).

## Questions for the Author

1. **Shipped axioms check and CI.** Would you add a small `Axioms.lean` file with
   `#guard_msgs` around `#print axioms SquarePacking.main_three_phase_theorem` (and
   `main_three_phase_packing_theorem`, `phase_I_lower_bound`,
   `explicit_three_fifths_ub`) plus a GitHub Actions workflow running
   `lake build --wfail` so external reviewers can verify the build and axiom list
   automatically?
2. **Deficiency $c^*(k)$ convention (F2).** In `paper/main.tex` lines 306 and 1916,
   $c^*(k)$ is defined as $\lim_{\delta \to 0^+} W_2(k - \delta)$, which equals
   $c^*_{\mathrm{std}}(k) + 1$ in the standard $s(k^2 - c) = k$ convention used by Ryu
   and Karakuş. Would you distinguish
   $D(k) = c^*(k) + 1 = \lim_{\delta \to 0^+} W_2(k - \delta)$ from $c^*(k)$ in the
   manuscript and restate Corollary A.1(3) as $c^*(k) + 1 \ge 5 \times 10^{-19} k^{3/8}$
   (or $c^*(k) \ge 2.5 \times 10^{-19} k^{3/8}$ via $s(k^2 - 1) = k$)?
3. **Extending Lean’s upper bound to all real $x \ge 1$ (F3).** Your manuscript notes
   that Phase III applies verbatim to $\delta \in [k^{-3/7}, 1)$, which we verified.
   Do you plan to relax `hδ1 : δ ≤ 1 / 2` in `SquarePacking/UpperBound.lean` so
   `explicit_three_fifths_ub` covers every real $x \ge 1$ directly in Lean?
4. **Appendix A Table 2 presentation (F4, F5).** Would you display the unrounded
   $c_3 \approx 5.39 \times 10^{-20}$ (and the $k \ge k_0$ active-branch constant
   $\approx 8.93 \times 10^{-17}$) in Table 2 (`tab:constants`) so Corollary A.1(2)
   follows directly from the table, and record the subterm breakdown of $C_{*,2}$
   (currently $4.93 \times 10^6$ vs $5.0 \times 10^6 C_{\mathrm{con}}^2$ under rounded
   inputs) together with the exact $C_{\mathrm{con}}$ lower bound used for
   $k_0 = 19{,}926$?
5. **Tightening Lean’s `c_lb`?** Replacing `c^p ≤ c` by rational root bounds (or tighter
   rational $L^1$ norms for `mol2D_unit` than `84, 924`) would improve `c_lb` by well
   over 100 orders of magnitude with small local edits.
   Is tightening the Lean constants planned, or do you prefer keeping the simple
   rational definitions as is?
6. **External peer review.** Have any human mathematicians outside the AI-assisted
   workflow checked Sections 3–6 of `paper/main.tex` or reviewed the Lean formalization?

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
