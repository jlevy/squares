# Hakan Karakuş’s Two Asymptotic Lower Bounds in Lean (#1117): Stage 4 Review

**Date:** 2026-12-02 UTC. **Subject:** the two claims of issue
[#1117](https://github.com/jlevy/squares/issues/1117) by Hakan Karakuş (Hakkush-07),
each with a manuscript and a Lean 4 declaration in
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/258736fca644fadeb8b562fccb0b3fea76d844e6)
at the commit the issue pins, `258736fc`: the wasted area at half-integer sides
satisfies $W(k + \tfrac12) = \Omega(k^{3/5})$, and the deficiency satisfies
$c^*(k) = \Omega(k^{3/8})$. Both are asymptotic statements; neither bears on a count
$n \le 324$.

**Reviewed at:** `main` at `950c56cb41` (the merge of #1122) and the pin above.

**Reviewer:** Claude (Anthropic), an AI reviewer at the strongest tier
(`tbd-strong-max`), the blind stage 4 review lane r1117 of the intake pass of 2 December
2026 (bead `think-xmjq`), prompted separately from the import lane and sharing none of
its context beyond the brief and the committed record.
The lane cannot see its own reasoning setting and does not state one.
It read the source as data, froze its plan before cloning the source and its statement
audit before reading any proof, and keeps its programs and receipts in
[`packing/resources/web/karakus-1117-review-2026-12-02/`](../../../packing/resources/web/karakus-1117-review-2026-12-02/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Both Lean theorems say what the issue says, build here, and use only the three
standard axioms.** No vacuity was found, and no step of either manuscript was shown
wrong.

|  | $W(k+\tfrac12) = \Omega(k^{3/5})$ | $c^*(k) = \Omega(k^{3/8})$ |
| --- | --- | --- |
| Lean declaration | `SquarePacking.WastedSpace.halfInteger_three_fifths` | `SquarePacking.Deficiency.cStar_three_eighths` |
| Statement faithful | yes, and stronger: every $k \in \mathbb{N}$, no threshold | yes |
| Builds here | yes | yes |
| Axioms | `propext`, `Classical.choice`, `Quot.sound` | the same three |
| Vacuity | none found | none found |

- **The statements were audited before any proof was read.** Your `Packing` is a family
  of closed unit squares at any centres and any real angles, inside $[0,x]^2$, with
  pairwise disjoint open squares.
  That is exactly the packing this record uses for $s(n)$. `minimumWaste x` is $x^2$
  less the largest count, `minimumSide` is a true infimum, and `cStar k` is the largest
  $c \le k^2$ with $s(k^2 - c) = k$. The exponents are real numbers and the constants
  are chosen before $k$.
- **The build reproduced.** From a clone at the pin, under Lean 4.36.0 and Mathlib
  `fc4f59e5`: `lake build` compiled all 94 project modules with no warning in under nine
  minutes on two CPUs.
  `#print axioms` gives the three standard axioms for both theorems and for your three
  further public theorems.
  Your `verification/Axioms.lean` and `verification/replay.sh` both pass here, the
  second over all 94 modules.
- **Both claims also hold in a statement that mentions none of your definitions.** This
  review wrote its own definition of a packing in Lean and derived the two claims for it
  from your theorems. Lean accepts both with the same three axioms
  ([The Bridge](#the-bridge)).
- **The controls behave.** Four mutated statements are refused as type mismatches, and a
  `sorry` proof is reported as `sorryAx`.
- **The second manuscript was re-derived in full** and holds as written.
  Of the first, this review re-derived the four-copy reduction, the mixed-mode identity
  and the choice of parameters, and read the rest; the error terms of the Fourier
  estimates were read for structure and not re-derived
  ([The Mathematics, Read](#the-mathematics-read)).

The findings are all notes.
The one that matters most to a reader is that the constants are not effective, so
neither theorem gives a number at any particular $k$ (F2). Your result also settles all
three of Chung and Graham’s challenges, two of them by refutation, which the manuscript
does not say (F4). Questions are at the [end](#questions-for-the-author).

This is a reproduction with your own Lean source, checked by Lean’s kernel, and one AI
read of the manuscripts.
No human has reviewed the proof here, and no second kernel implementation was run.

## Scope

**In scope:** the two claims of the issue, the two Lean declarations it names with every
definition their statements depend on, the build pins, the source’s two checking
scripts, and the main line of the two manuscripts.

**Out of scope:**

- The three further public theorems at the pin, beyond their statements and axioms (F3).
- The matching upper bounds of Bui, McClenagan and Ryu, which the source does not
  formalize and the issue says so.
- The two commits after the pin.
  From their messages and file lists only: `07ca7183` “add s(k^2-1)=k paper and
  formalization” adds `SquarePacking/StripMeasure/` (eight modules),
  `papers/strip-measure.pdf` and six `#print axioms` lines, among them
  `StripMeasure.minimumSide_sq_sub_one`; `56e7e0f3` “add cube packing results” adds
  `SquarePacking/CubePacking/` (29 modules), a manuscript
  `from-square-packing-to-cube-packing` and 17 further lines, among them
  `CubePacking.cStar_three_eighths` and `CubePacking.minimumSide_cube_sub_eventually`.
  The head changes one file of the statements’ closure, `Deficiency/Basic.lean`, by
  adding one lemma (`Packing.card_le_strictPackingNumber`); no definition changes.
  Nothing in either commit was reviewed.
- Where asymptotic theorems sit in the record, and at which rungs.
  That is the owner’s question ([For the Owner](#for-the-owner)).

## The Two Claims

In the record’s definitions
([`asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml)):
a packing in side $x$ is a finite family of closed unit squares, each any rigid motion
of $[0,1]^2$, inside $[0,x]^2$, with pairwise disjoint interiors; $N(x)$ is the largest
size, $W(x) = x^2 - N(x)$, $s(n)$ is the least side holding $n$ squares, and
$c^*(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$.

- **Claim A.** There are $a > 0$ and $K$ with $W(k + \tfrac12) \ge a\,k^{3/5}$ for every
  integer $k \ge K$.
- **Claim B.** There are $a > 0$ and $K$ with $c^*(k) \ge a\,k^{3/8}$ for every integer
  $k \ge K$: no square of side below $k$ holds $k^2 - c$ unit squares when
  $c \le a\,k^{3/8}$.

**Against the record.** The record’s only lower bound at a worst-case side is Roth and
Vaughan’s $W(a) \gg (\lVert a \rVert a)^{1/2}$, which is $\gg k^{1/2}$ at half-integers,
and its upper bounds stand at $O(x^{3/5})$ (Bui 2025, McClenagan 2026). Claim A raises
the lower exponent at half-integers from $1/2$ to the exponent of the upper bound, so
with either construction $W(k+\tfrac12) = \Theta(k^{3/5})$. The record’s `open_problem`
says the growth rate “is unknown, even for half-integer side lengths”; a correct proof
of A settles that. For $c^*$ the record holds Ryu’s reported lower bounds of orders
$\log k$, $k^{1/4}$ and $k^{1/3}$ and his reported upper bound of order $k^{3/8}$, and
says the exponent “is reported to lie in $[1/3, 3/8]$”. Claim B raises the lower end to
$3/8$, which with Ryu’s upper bound gives $c^*(k) = \Theta(k^{3/8})$. The upper bound is
itself reported and unrefereed.

## What the Lean Statements Say

The audit is
[`frozen/statement-audit.md`](../../../packing/resources/web/karakus-1117-review-2026-12-02/frozen/statement-audit.md),
frozen at 09:13:59Z before any proof file, manuscript or README was opened.
It read the two theorem files and the two files that hold every definition in their
statements, `Geometry/Basic.lean` and `Deficiency/Basic.lean`.

```lean
theorem halfInteger_three_fifths :
    ∃ c > (0 : ℝ), ∀ k : ℕ,
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + 1 / 2)

theorem cStar_three_eighths :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (cStar k : ℝ)
```

- **A packing.** `UnitSquare` is a centre and a real angle, with no condition.
  `closedTile` and `openTile` are the preimages of $[-\tfrac12, \tfrac12]^2$ and its
  interior under the rigid motion that subtracts the centre and turns through the
  negative of the angle.
  `Packing ι a b` asks each closed tile to lie in $[0,a] \times [0,b]$ and the open
  tiles to be pairwise disjoint over distinct indices.
  Every packing of the record is one of these and conversely.
  Nothing restricts the angles, the disjointness is of interiors, and the container is
  closed.
- **$W$.** `packingNumber a b` is `Nat.findGreatest` of “a packing of `Fin n` exists” up
  to $\lfloor ab \rfloor$. The cap loses nothing, since $n$ interior-disjoint unit
  squares in the rectangle have area $n \le ab$. It is a bounded search over naturals,
  so no supremum default enters.
  `minimumWaste x` is $x \cdot x$ less the cast count, subtracted in $\mathbb{R}$.
- **$s$ and $c^*$.** `minimumSide n` is `sInf` of the sides $x \ge 0$ that hold $n$
  squares, a nonempty set bounded below, so a true infimum.
  `cStar k` is `Nat.findGreatest` of $s(k^2 - c) = k$ up to $k^2$, where the natural
  subtraction is exact and $c = 0$ always qualifies.
  It equals the record’s $c^*(k)$ for $k \ge 1$.
- **The numbers.** The exponents carry the ascription `: ℝ` and the base is a cast
  natural, so the power is the real power.
  The side is a real sum.
  The build’s probe prints the elaborated terms and confirms each: `HPow ℝ ℝ ℝ` through
  `Real.instPow`, `(3 / 5 : ℝ)`, `(↑k : ℝ) + (1 / 2 : ℝ)`.
- **The quantifiers.** A: one $c > 0$ for every natural $k$, with no threshold, which is
  stronger than the issue’s $\Omega$. B: one $c > 0$ and all sufficiently large $k$.
- **Hypotheses and shadowing.** Neither statement has a hypothesis, a variable in scope
  or an instance argument.
  The project declares no `notation`, `syntax`, `macro`, `elab`, `attribute` or
  `set_option`, and no instance of an order, a power or a cast.

No definition makes either statement trivially true.
The two trivial readings the plan named are both excluded: an axis-parallel packing
would give $W = k + \tfrac14$ and $c^* = 2k - 2$, and a natural-number exponent `3 / 5`
would be $0$.

## The Build and the Axiom Receipt

| step | result | wall | CPU (user + system) |
| --- | --- | --- | --- |
| elan, Lean 4.36.0 (`611c117b`), packages, Mathlib cache unpacked | exit 0 | 5 min 11 s | 1 min 35 s + 35 s |
| `lake build` on two CPUs | 94 project modules, exit 0, no warning | 8 min 58 s | 5 min 52 s + 55 s |
| the review’s probe (`#check`, `#print`, `#print axioms`) | exit 0 | 16 s | 3 s + 2 s |
| the source’s `verification/Axioms.lean` | exit 0 | 7 s | 2 s + 2 s |
| the source’s `verification/replay.sh` | 94 modules replayed, exit 0 | 7 min 35 s | 2 min 19 s + 1 min 53 s |

- **The pins.** `lean-toolchain` names `leanprover/lean4:v4.36.0`. The lakefile is a
  plain `lakefile.toml` with one library and one requirement, Mathlib at `v4.36.0`, and
  no script, hook or link argument.
  The manifest pins Mathlib at `fc4f59e5`, which `git ls-remote` of
  `leanprover-community/mathlib4` reports as that tag, and eight inherited packages.
  After Lake’s fetch each of the nine checkouts sits at its pinned revision, from its
  upstream URL, and equals the entry of Mathlib’s own manifest at the tag
  (`receipts/packages.txt`).
- **The cache.** `lake exe cache get` found Mathlib’s 9,116 prebuilt archives already on
  the machine and downloaded none: another lane of this pass had fetched them from
  cache.mathlib.org at 05:09Z for the same Mathlib revision.
  Each archive is named by Mathlib’s hash of a source file and its imports.
  Mathlib’s own modules were therefore not compiled here; the project’s 94 were.
- **The axioms.** `#print axioms` prints `[propext, Classical.choice, Quot.sound]` for
  `halfInteger_three_fifths`, for `cStar_three_eighths`, and for
  `uniformWaste_three_fifths`, `minimumWaste_fixed_fraction_three_fifths` and
  `tendsto_minimumWaste_left_cStar`.
- **The source’s own checks** were read before they ran.
  `Axioms.lean` holds five `#print axioms` under `#guard_msgs`, so it fails if a list
  differs. `replay.sh` runs Lean’s `replayFromImports` on each project module in a fresh
  process.
- **Escape tokens.** A text search of the project’s Lean files finds no `sorry`,
  `admit`, `axiom`, `native_decide`, `ofReduceBool`, `implemented_by`, `extern`,
  `unsafe`, `opaque`, `csimp` or `skipKernelTC`; the ten hits of `axiom` are the lines
  of `verification/Axioms.lean`. This repository’s `devtools.lean_closure` counts zero
  of each of its twelve tokens over the 93 modules the two theorems import, with Mathlib
  the only outside import (`receipts/lean-closure-summary.txt`).

**What this is.** A reproduction with the producer’s Lean source: Lean’s kernel checked
every declaration at the build and again at the replay.
It trusts the Lean 4.36.0 kernel, the toolchain binary from releases.lean-lang.org, and
Mathlib’s prebuilt objects.
It is not an independent re-implementation, and no second kernel was run.

### Controls

Each control restates a theorem from the frozen audit and closes it with the theorem’s
own term. The unmutated twin compiles, so a refusal below is caused by its mutation.

| control | expected | observed |
| --- | --- | --- |
| A with exponent $2/3$ | refused | `Type mismatch`, printing both types |
| A with side $k$ | refused | `Type mismatch`, printing both types |
| B with `cStar (k + 1)` | refused | `Type mismatch`, printing both types |
| B with exponent $1/2$ | refused | `Type mismatch`; the message’s pretty-printer timed out |
| both statements by `sorry` | accepted, `sorryAx` listed | warning, then `[propext, sorryAx, Classical.choice, Quot.sound]` |

### The Bridge

[`programs/lean/Bridge.lean`](../../../packing/resources/web/karakus-1117-review-2026-12-02/programs/lean/Bridge.lean)
defines a packing without any definition of the source:

```lean
def square (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| ≤ 1 / 2 ∧ |v| ≤ 1 / 2 ∧
    p = (c.1 + u * Real.cos θ - v * Real.sin θ, c.2 + u * Real.sin θ + v * Real.cos θ)}

def Packs (n : ℕ) (x : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, square (c i) (θ i) ⊆ Icc (0 : ℝ) x ×ˢ Icc (0 : ℝ) x) ∧
    ∀ i j, i ≠ j → Disjoint (interior (square (c i) (θ i))) (interior (square (c j) (θ j)))
```

It proves that every such packing is a `Packing` of the source, and from the source’s
two theorems derives:

```lean
theorem claim_A : ∃ a : ℝ, 0 < a ∧ ∀ k n : ℕ, Packs n ((k : ℝ) + 1 / 2) →
    (n : ℝ) ≤ ((k : ℝ) + 1 / 2) ^ 2 - a * Real.rpow (k : ℝ) ((3 : ℝ) / (5 : ℝ))

theorem claim_B : ∃ a : ℝ, 0 < a ∧ ∃ K : ℕ, ∀ k : ℕ, K ≤ k → ∀ c : ℕ,
    (c : ℝ) ≤ a * Real.rpow (k : ℝ) ((3 : ℝ) / (8 : ℝ)) →
    ∀ x : ℝ, 0 ≤ x → x < (k : ℝ) → ¬ Packs (k ^ 2 - c) x
```

Lean accepts both, and `#print axioms` gives the three standard axioms for each.
These are claims A and B as the plan wrote them, with the interior taken as Mathlib’s
topological `interior`. The bridge uses the source’s elementary lemmas, which the kernel
checks with everything else; it is not independent of the source’s proof, only of its
definitions.

The converse, added after the findings were frozen
([`BridgeConverse.lean`](../../../packing/resources/web/karakus-1117-review-2026-12-02/programs/lean/BridgeConverse.lean)):
`R1117.packs_iff` proves that `Packs n x` holds exactly when a `Packing (Fin n) x x` of
the source exists, so the two definitions are equivalent and the bridge loses nothing;
and `R1117.packs_grid` gives `Packs (k * k) k`, so the review’s definition is not empty.
Both print the three standard axioms.

Two probes go with it.
`R1117.tiltedPacking` is one square at $45°$ as a packing of the source’s definition in
side 2, containing the point $(1, 1.7)$ that no axis-parallel unit square centred at
$(1,1)$ contains: rotation is not excluded by a hidden condition.
And `minimumWaste_integer`, the source’s own lemma, gives $W(k) = 0$ with the same
axioms.

## The Mathematics, Read

If the statements are faithful, the build passes and the axioms are standard, the two
theorems hold whatever the manuscripts say.
The read below is what lets a person follow the proof, and where a mismatch between a
paper’s claim and its Lean statement would show.
None showed.

### The Second Manuscript: Deficiency, Re-Derived in Full

*The cost of shrinking a perfectly tiled square* reduces claim B to three estimates of
the first manuscript.
Every step of the reduction was re-derived here and holds.

1. **Setting.** An integer rectangle $a \times b$ and a packing lying in
   $[0, a - \varepsilon] \times [0, b]$, with waste $E = ab - n \ge 1$ measured in the
   whole rectangle. A packing of $m$ squares in side $x_0 < k$ is such a packing with
   $a = b = k$ and $E = c^*(k) + 1$.
2. **Chords.** A horizontal line through the middle band of a tile of inclination
   $\alpha$, the heights within $r = (\cos\alpha - \sin\alpha)/2$ of its centre, cuts a
   chord of length $\sec\alpha \ge 1$. Chords of distinct tiles have disjoint interiors
   in a width below the integer $a$, so at most $a - 1$ tiles have their middle band at
   a given height. This is the only place the integer side enters, and it is where it
   must: at a non-integer width the count loses nothing.
3. **The missing unit.** At every height, $1 \le a - m(y)$ equals the uncovered length,
   plus the excess $\sec\alpha - 1$ of each middle chord, plus the lengths of the end
   chords. Integrated over $H$, the heights at distance at least $\tfrac14$ from the
   integers, this gives $b/2 \le E + (1 + \eta^{-2})\mathcal{A} + 2\sum_{\mathcal M}
   \alpha_Q$, using that the end chords of a tile have total area $\tan\alpha \le
   2\alpha$. Here $\mathcal{A} = \sum \alpha_Q^2$ and $\mathcal M$ is the set of nearly
   aligned tiles with an end chord at a height of $H$.
4. **Marked tiles are displaced.** If a height of $H$ cuts an end section of a tile with
   $\alpha \le \tfrac1{16}$, the tile’s vertical offset from the integer grid is at
   distance at least $\tfrac18$ from the integers at every one of its points, so the
   whole tile lies in the set $B(y)$ where the vertical phase differs from $1$ by at
   least $\tfrac12$.
5. **The charge.** $\sum_{\mathcal M} \alpha_Q \le \int_0^b \beta(y)\,\lvert B(y)
   \rvert\,dy$, with $\beta(y)$ the largest inclination on the line.
   The first manuscript gives $\int \beta \lesssim E$ and
   $\lvert B(y) \rvert \lesssim E/t +
   \mathcal{A}_{\le Kt}$, so $b \lesssim E^2 + E^2/t + E\,\mathcal{A}_{\le Kt}$.
6. **The exponent.** With $t \asymp E^{-2/3}$ and small-angle rigidity,
   $\mathcal{A}_{\le E^{-2/3}} \lesssim E^{5/3}$, both terms are $E^{8/3}$, so
   $b \lesssim E^{8/3}$.

The Lean follows the same line: `SmallAngleNecessity` is step 5’s inequality with the
constant $2(1 + 257A + 2LD)$, where $257 = 1 + 16^2$ is the paper’s $1 + \eta^{-2}$.

### The First Manuscript: Wasted Space

*The cost of half a unit in square packing* has three parts.

**The reduction, re-derived.** Four translates of a packing of side $s = k + \tfrac12$
fill a square of the integer side $2k + 1$ with waste $E = (2k+1)^2 - 4n \equiv 1
\pmod 4$, so $E \ge 1$, and no tile interior meets the seam $y = s$. A vertical phase is
defined on the plane: $e^{2\pi i (y - v_Q)}$ inside a nearly aligned tile with intrinsic
height $v_Q$, and $e^{2\pi i y}$ elsewhere.
It is $1$ in the integer grid below the packing and $e^{2\pi i s} = -1$ on the whole
seam. The defect corollary bounds the length on which the phase differs from $1$ by a
fixed amount, which gives $2s \lesssim E/\tau + \mathcal{A}_{\le C_1\tau}$. The
half-integer side is used exactly here: at an integer side the seam’s phase is $1$ and
the argument gives nothing, as it must, since $W(k) = 0$.

**Transport, read and found sound.** Along a vertical path the phase drifts by
$1 - \sec\theta \approx -\theta^2/2$ per unit height inside a tile of angle $\theta$ and
by at most the uncovered length otherwise.
Paths that meet too much local waste are stopped, and their endpoints occupy length
$O(E/\tau)$ on any section.
A change of phase of size 2 across a width $2s$ therefore costs waste or angular energy.
With the coarse bound $\mathcal{A} \lesssim E^2$, which the paper derives from
$\lVert g \rVert_2 \le \lVert \nabla g \rVert_1$ for a regularized inclination field,
this is $k \lesssim E^2$: Roth and Vaughan’s square-root bound, which the Lean also
proves as `halfInteger_sqrt`. The local estimate underneath, that two tiles near a point
differ in orientation by at most a constant times the uncovered area nearby, is proved
by compactness: in the limit of vanishing waste the tiles cover a disk, a path crosses
finitely many shared edges, and each gap between two facing edges has area at least half
the squared length times the slope difference.

**Small-angle rigidity, the new estimate.** For a packing of waste $E \ge 1$ in an
integer rectangle, $\mathcal{A}_{\le E^{-2/3}} \lesssim E^{5/3}$. The idea that makes it
work, re-derived here: for integers $m, n$ with $mn \ne 0$ and a tile $Q$ of small angle
$\theta$,

$$\int_Q e^{2\pi i (mx + ny)}\,dx\,dy = e^{2\pi i (m x_Q + n y_Q)}\,S(a)\,S(b) =
-\theta^2\, e^{2\pi i (m\phi_x + n\phi_y)} + O(M\lvert\theta\rvert^3),$$

with $S(t) = \sin(\pi t)/(\pi t)$, $a = m\cos\theta + n\sin\theta$,
$b = -m\sin\theta + n\cos\theta$, and $(\phi_x, \phi_y)$ the centre less
$(\tfrac12, \tfrac12)$. Since $S$ vanishes at nonzero integers, $S(a) \approx (-1)^m
(n/m)\theta$ and $S(b) \approx -(-1)^n (m/n)\theta$. A mixed Fourier mode therefore
weighs each tile by its squared tilt, and over an integer rectangle the modes integrate
to zero up to the waste.
So the tilt-weighted distribution of the tiles’ positions modulo one has small mixed
Fourier coefficients.
The transport of the previous paragraph, run in both directions, predicts that same
distribution to be concentrated near a pair of predicted phases.
A product of Fejér kernels measures the concentration both ways, and the two estimates
together bound the energy.

**The exponent, re-derived.** The two estimates combine to

$$\frac{\mathcal{A}_{\le T/E}}{E^2} \lesssim \frac1M + \frac1T + \frac{MT}{E} +
\frac{R}{E} + \frac{MR^2}{E^2} + \frac{T}{R},$$

with $T$, $M$, $R$ free.
In powers of $E$ the best choice makes every term $E^{-1/3}$, at $T = M = E^{1/3}$,
$R = E^{2/3}$: the paper’s choice.
No choice does better, and the exponent is forced three separate ways, by the terms
$(1/T, T/R, R/E)$, by $(1/T, 1/M, MT/E)$ and by $(1/T, 1/M, T/R, MR^2/E^2)$. So the
inequality as stated gives $k \lesssim E^{5/3}$ and no more, and the second manuscript’s
$E^{8/3}$ follows the same way.

**Read for structure, not re-derived:** the flow derivative estimates, the mixed
derivative lemma, the nine error terms of the Fourier upper bound and the terms of the
lower bound. This review did not check them line by line and found nothing in them it
believes wrong. Their correctness here rests on the Lean build.

**Consistency, a heuristic of this review.** With $E \asymp k^{3/5}$, the waste the
known constructions reach, the rigidity bound allows angular energy $E^{5/3} \asymp k$
at tilts up to $E^{-2/3} \asymp k^{-2/5}$. A stack of $L$ squares tilted by about
$L^{-1/2}$ carries energy of order one, so order $k$ stacks of length $k^{4/5}$ or more
fit the bound with nothing to spare.
This was not read from the cited constructions.

### What the Review’s Program Checks

[`r1117_manuscript_checks.py`](../../../packing/resources/web/karakus-1117-review-2026-12-02/programs/r1117_manuscript_checks.py),
standard library only, tests the elementary steps and decides nothing about the
theorems: the two exponent optimisations in exact rationals with a certificate; the
mixed-mode identity against a quadrature at 108 cases, the error at most
$0.39\,M\lvert\theta\rvert^3$; the chord profile and the end-section area; the
marked-tile lemma on 17,438 marked configurations, the least distance found
$0.188 \ge \tfrac18$; the drift identity and the parity of the four-copy waste.
Its four controls fail as they must.

## Novelty Against the Literature

- **The record** holds no lower bound on $W$ with exponent above $1/2$ at any side, and
  none on $c^*$ above $1/3$.
- **A web search** on 2 December 2026 for a lower bound on the wasted area beyond Roth
  and Vaughan’s found Bui’s two preprints and McClenagan’s, all on the upper side or on
  simplifying Roth and Vaughan’s proof, and no lower bound of exponent above $1/2$. A
  search for the two manuscripts’ titles found no copy outside the source repository,
  whose `citations.bib` lists both as unpublished manuscripts.
  A search is not a proof of absence.
- **Chung and Graham’s challenges.** The author’s version of Chung and Graham’s
  *Efficient packings of unit squares in a large square*, §5, page 12, fetched from the
  first author’s page and read here (SHA-256 `cb038b08…a1a`, not retained), prints:
  Challenge 1, show $W(x) = o(x^{3/5})$; Challenge 2, show $W(x) = O(x^{3/5-c})$ for
  some fixed $c > 0$; Challenge 3, show $W(N + \tfrac12) \gg N^{1/2+c}$ for some fixed
  $c > 0$; with rewards “also given for disproving the above assertions”.
  The record lists that paper as not retrieved.
  Claim A is Challenge 3 with $c = \tfrac1{10}$, and it refutes Challenges 1 and 2.
- **Dates.** The wasted-space result entered the source repository on 28 November 2026
  (`e12e5458`), the deficiency result on 29 November (the pin), and the issue was opened
  on 30 November.

If the two theorems hold, both are new and both close a question the record states as
open. This review found no earlier source for either.

## Findings

All nine are notes. None is blocking, major or minor against either claim.

- **F1 (note). The Lean statement of A is stronger than the issue’s.** It holds for every
  natural $k$ with no threshold (`SquarePacking/WastedSpace.lean`, line 18). The
  manuscript’s Theorem 1 says every $k \ge 1$.
- **F2 (note). The constants are not effective.** Both theorems are $\exists c > 0$ with
  no number, and B has an unnamed threshold.
  The local orientation estimate is proved by contradiction and compactness, in the
  paper (Lemma 5) and in Lean (`exists_orientationDist_le_localWaste`,
  `Geometry/OrientationStability.lean`, line 99), so no constant can be read off the
  proof. Claim B therefore says nothing about any particular $k$ and does not replace
  Ryu’s explicit bounds on their stated ranges.
- **F3 (note). The pin proves more than the issue claims.** `uniformWaste_three_fifths`
  gives one $c > 0$ with $W(x) \ge c \min(p, p^{3/5})$, $p = x \lVert x \rVert$, for
  every real $x > 0$, and the same for rectangles with
  $P = \max(a \lVert b \rVert, b \lVert a \rVert)$: Roth and Vaughan’s exponent $1/2$
  raised to $3/5$ at every side.
  `minimumWaste_fixed_fraction_three_fifths` gives $W(k + r) \ge c_r k^{3/5}$ for each
  fixed $0 < r < 1$. `tendsto_minimumWaste_left_cStar` gives
  $\lim_{x \to k^-} W(x) = c^*(k) + 1$, the identity this record uses.
  `halfInteger_sqrt` is the square-root bound at half-integers.
  These were audited only as far as their statements read and their axioms print.
- **F4 (note). The result settles all three of Chung and Graham’s challenges.** The
  README and the manuscript say it answers Challenge 3 and that $3/5$ is the smallest
  exponent of a uniform upper bound.
  They do not say that it refutes Challenge 1, $W(x) = o(x^{3/5})$, or name Challenge 2.
- **F5 (note). The $\Theta$ statements rest on unformalized upper bounds,** as the issue
  says. For B the upper bound is Ryu’s reported and unrefereed $O(k^{3/8})$. The
  manuscript cites Ryu’s cube-root preprint as `10.5281/zenodo.23213564`; the record
  holds that preprint’s version 1.0 as `10.5281/zenodo.23212059`. The difference was not
  chased.
- **F6 (note). Stale references in docstrings.** `Geometry/AngularEnergy.lean`, line 162,
  and `Fourier/IntegerRigidity.lean`, line 12, cite “Proposition 3”;
  `WastedSpace/Seam.lean`, line 11, cites “draft v0.8”. The manuscript at the pin
  numbers small-angle rigidity as Proposition 4.
- **F7 (note). The source’s CI could not be read from here.** The session’s GitHub API
  reaches only this repository, so the runs the issue cites are the author’s statement.
  The same three steps ran here.
- **F8 (note, on this review).
  The frozen audit miscounts the files.** The pin holds 95 Lean files: 93 modules, the
  root `SquarePacking.lean` and `verification/Axioms.lean`. The audit says 100, and that
  95 were unopened where 89 were.
  Nothing else in it depends on the count.
- **F9 (note, on this review).
  Deviations from the plan.** Package revisions were checked by `git ls-remote`, by
  Lake’s fetch and against Mathlib’s manifest, not through the REST API. The Mathlib
  cache was already on the machine.
  The bridge was added to the plan’s probes.
  The mutation of B to `cStar (k + 1)` was added after the exponent mutation printed its
  refusal through a timeout.
  No negative control of the replay script was run.

## Questions for the Author

1. **Effective constants.** Can the compactness step of the local orientation lemma be
   replaced by an explicit estimate, such as Roth and Vaughan’s or the path version in
   Bui’s Lemma 4.1 that you cite, so that $c$ and the threshold of `cStar_three_eighths`
   become numbers? An explicit threshold would let your bound be compared with Ryu’s on
   his ranges.
2. **Challenges 1 and 2.** Do you agree that Theorem 1 refutes Chung and Graham’s
   Challenge 1 as well as Challenge 2, and would you say so?
3. **An all-$k$ form of B in Lean.** The manuscript’s Theorem 1 is
   $c^*(k) + 1 \ge c\,k^{3/8}$ for every positive $k$. The proof passes through exactly
   that, for `horizontalDeficiency`. Would you expose it as a public theorem about
   `packingDeficiency`, so the paper’s statement has its Lean counterpart?
4. **Sharpness of the uniform bound.** Is $W(x) \asymp \min(p, p^{3/5})$ with
   $p = x \lVert x \rVert$ expected at every side?
   Just below an integer the lower bound tends to zero while $W$ tends to
   $c^*(k) + 1 \asymp k^{3/8}$, so the two theorems describe different regimes.
   Is there a single statement that covers both?
5. **The Fourier error terms.** Which of the terms of your master inequality do you
   regard as the true obstruction?
   This review finds the exponent $1/3$ forced three separate ways.
6. **Review and publication.** Do you plan a preprint server or a journal, and has
   anyone outside the AI-assisted workflow read the first manuscript’s Sections 4 to 7?
7. **A second kernel.** Has the build been replayed by an independent checker such as
   lean4lean?
8. **The docstrings** of F6.

## Verdict

**Claim A, $W(k + \tfrac12) = \Omega(k^{3/5})$:** the Lean statement is faithful to the
claim in the record’s definitions and stronger; it builds here from the pinned source;
its axioms are the three standard ones; no vacuity was found.
Reproduced with the producer’s Lean source and checked by Lean’s kernel; the claim also
holds in the review’s own definition of a packing by the bridge.

**Claim B, $c^*(k) = \Omega(k^{3/8})$:** the same four answers, with the statement
exactly the issue’s.

**The manuscripts:** the second is correct as written, re-derived in full, given the
three estimates it imports.
The first is coherent and its main line was followed; its Fourier error terms were not
re-derived.

Nothing here is a human review, and nothing reaches the record’s rungs that need one.

## For the Owner

Facts for the questions the triage left open.
None is decided here.

- **What a record of these would change.** The `open_problem` text of
  `asymptotic-waste-bounds.yaml` says the growth rate is unknown even at half-integer
  sides, that the only worst-case lower bound is $\Omega(\sqrt{x})$, and that the
  exponent of $c^*(k)$ is reported to lie in $[1/3, 3/8]$. Each sentence would change.
  No count $n \le 324$ is touched.
- **How this compares with the register’s formalizations.** T-234 stands at V0/C0
  because no build of it is retained here, and its `next_rung` asks for a build from
  retained bytes with an axiom receipt.
  This review holds such a build and receipt, but from a clone at the pin, bound by
  `programs/source-files.sha256`, since stage 2 retention is the import lane’s. The
  licences permit retention: Apache-2.0 for the Lean source and scripts, CC BY 4.0 for
  the manuscripts.
- **Whether a Lean build decides without a mathematical review.** For these two theorems
  the statement audit, the build, the axioms and the bridge are in hand.
  The mathematical read covers the second manuscript wholly and the first in part.
- **Significance.** Claim A answers a named challenge of Chung and Graham and refutes
  two others, and determines the worst-case exponent of $W$. Claim B determines the
  exponent of $c^*$ given Ryu’s reported upper bound.
- **What it does not supersede.** Ryu’s explicit lower bounds keep their ranges (F2).
- **The pin and the head.** The head adds two result families and one lemma to a closure
  file, with no change to a definition this review audited.
- **The reply.** The author asks for independent verification.
  The summary above is written to be shared.

## What I Ran

- **CPU.** About 15 CPU-minutes in all against the cap of 40 CPU-hours: 2 min 10 s of
  setup, 6 min 47 s of build, 4 min 16 s of the source’s checks, and under two minutes
  of probes, controls and the Python checks.
  At most two CPUs at a time.
- **Disk.** About 10.7 GB of scratch at the peak: 3.1 GB of toolchain and 7.6 GB of the
  project with Mathlib unpacked; 22 GB stayed free.
- **Network.** github.com for the clone and the nine packages, releases.lean-lang.org
  for the toolchain; nothing from cache.mathlib.org by this lane.

## After the Freeze

The findings were frozen at 09:42:17Z
([`frozen/findings-frozen-digests.txt`](../../../packing/resources/web/karakus-1117-review-2026-12-02/frozen/findings-frozen-digests.txt))
with the receipts.
Written after it: this document, the packet’s README, and the sections
[Novelty](#novelty-against-the-literature), [For the Owner](#for-the-owner) and
[Questions](#questions-for-the-author) in their present wording.
One run was made after the freeze: `BridgeConverse.lean`, the converse of the bridge and
a grid witness, compiled against the same build (`frozen/after-freeze-digests.txt`). No
finding changed. One receipt the freeze lists was removed after it,
`receipts/lean-closure.json`: the hosted test `tests/test_lean_closure.py` binds every
committed closure receipt to modules retained under `packing/resources/web/`, and this
review retains none of the source.
The first hosted run of this branch failed on exactly that test.
The receipt’s digest stays in the freeze list, the tool reproduced its bytes when run
again, and `receipts/lean-closure-summary.txt` holds its totals.

Two things were seen earlier than the protocol’s order strictly allows, and are
disclosed.
The two theorem files hold the theorems’ last proof steps, four and five lines
each, beside their statements.
And the two definition files hold short proofs of elementary lemmas beside the
definitions. Both were read at the statement audit.

## Comparison With Earlier Reviews

No earlier review of this source exists in the record, and none was read.
The record’s reviews of Ryu’s lower bounds
([8 October](review-2026-10-08-quarter-cube-proof-chains.md) and
[2 November 2026](review-2026-11-02-ryu-quarter-cube-strongest-tier.md)) concern
different proofs of weaker bounds on the same quantity and were not read for this
review; what the record’s register says of them was read before the plan, in
`asymptotic-waste-bounds.yaml`.

The register entries T-234 and T-235, read before the plan for how the record treats
Lean evidence, are formalizations recorded as reported and not built here.
This review holds a build with an axiom receipt.

## Reproduction

The packet’s
[README](../../../packing/resources/web/karakus-1117-review-2026-12-02/README.md) gives
the commands.
`programs/r1117_lean_replay.sh` is the Lean replay as one script; the three
freezes verify with `sha256sum -c` from the packet’s directory.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
