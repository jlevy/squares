# The Review of Issue 1117 as Frozen: Verdicts, Evidence and Findings Before the Review Document

Lane r1117, bead `think-xmjq`, 2026-12-02. This is the packet's frozen record of what
the review found, written after the build, the axiom receipt, the controls, the source's
own checks and the read of both manuscripts, and before the review document under
`docs/project/reviews/`. Nothing of the record about this source was read beyond what
the plan lists; no review of it exists.

## Verdict per Claim

| | A: $W(k+\tfrac12) = \Omega(k^{3/5})$ | B: $c^*(k) = \Omega(k^{3/8})$ |
| --- | --- | --- |
| Lean declaration | `SquarePacking.WastedSpace.halfInteger_three_fifths` | `SquarePacking.Deficiency.cStar_three_eighths` |
| Statement faithful | yes; the Lean statement is stronger (every $k \in \mathbb{N}$, no threshold) | yes |
| Builds here | yes | yes |
| Axioms | `propext`, `Classical.choice`, `Quot.sound` only | the same three only |
| Vacuity | none found | none found |

What "builds here" is: the source's Lean files at the pin, compiled from source by Lean
4.36.0 against Mathlib `fc4f59e5` from Mathlib's prebuilt cache, every declaration
checked by Lean's kernel; then every project module replayed through the kernel by the
source's `verification/replay.sh`. This is a reproduction with the producer's code. No
second kernel implementation was run and no human has read the proof.

## What the Evidence Is

1. **Statement audit, frozen before any proof was read** (`statement-audit.md`). The
   Lean packing is the record's packing exactly; `minimumWaste` is $W$; `minimumSide`
   is $s$; `cStar` is $c^*$ for $k \ge 1$; no hypothesis; exponents real.
2. **The elaborated statements** (`receipts/probe.out`): with every implicit argument
   shown, the power is `HPow ℝ ℝ ℝ` through `Real.instPow`, the exponents are
   `3 / 5 : ℝ` and `3 / 8 : ℝ`, the side is `(↑k : ℝ) + (1 / 2 : ℝ)`. S3, S4 and S7 of
   the plan are confirmed.
3. **Build.** `lake build`: 94 project modules, exit 0, no warning, 8 min 58 s of wall
   on two CPUs, 5 min 52 s user and 55 s system. Mathlib's 9,116 prebuilt archives were
   already on the machine (another lane of this pass downloaded them from
   cache.mathlib.org at 05:09Z for the same revision); this lane downloaded none.
4. **Axioms.** `#print axioms` of both theorems and of the three further public
   theorems: `[propext, Classical.choice, Quot.sound]` each.
5. **The source's own checks, read first and run as published.**
   `verification/Axioms.lean`: exit 0. `verification/replay.sh`: 94 modules replayed,
   exit 0, 7 min 35 s of wall.
6. **Controls.** Mutated statements closed by the theorem's own term are refused as
   type mismatches: A with exponent $2/3$, A with side $k$, B with `cStar (k + 1)`, B
   with exponent $1/2$ (this last refusal printed its message through a pretty-printer
   timeout; its error is `Type mismatch` at the term). The unmutated twin compiles. Both
   statements proved by `sorry` are accepted with a warning and print `sorryAx`.
7. **A bridge in the review's own definitions** (`programs/lean/Bridge.lean`). With
   `R1117.square c θ` the set of points $c + u(\cos\theta, \sin\theta) +
   v(-\sin\theta, \cos\theta)$, $|u|, |v| \le \tfrac12$, and `R1117.Packs n x` saying
   that $n$ such squares lie in $[0,x]^2$ with pairwise disjoint topological interiors,
   Lean accepts, with the same three axioms:
   - `R1117.claim_A`: $\exists a > 0\ \forall k, n$: `Packs n (k + 1/2)` implies
     $n \le (k+\tfrac12)^2 - a\,k^{3/5}$;
   - `R1117.claim_B`: $\exists a > 0\ \exists K\ \forall k \ge K\ \forall c \le
     a\,k^{3/8}\ \forall x \in [0, k)$: not `Packs (k^2 - c) x`.

   Neither statement mentions a definition of the source. They are the two claims as
   the plan wrote them.
8. **Definition probes.** `R1117.tiltedPacking`: one square at $45°$ is a packing of
   the source's definition in side 2, and it contains $(1, 1.7)$, which no
   axis-parallel unit square centred at $(1,1)$ does. `minimumWaste_integer`:
   $W(k) = 0$, the source's own lemma, same axioms.
9. **Text search and closure.** No `sorry`, `axiom`, `native_decide` or other escape
   token in the 94 project files; `devtools.lean_closure` counts zero of each of its
   twelve tokens over the 93 modules of the two theorems' import closure, and Mathlib
   is the only outside import. All nine packages sit at the manifest's revisions, each
   equal to Mathlib's own manifest at the tag `v4.36.0`.

## The Mathematical Read

- **Paper 2 (deficiency), re-derived in full.** Every step from the three estimates it
  imports from paper 1 to $b \lesssim E^{8/3}$ holds as written: the chord count
  $m(y) \le a - 1$, the identity for the missing unit of width, the integral over the
  middle halves $H$, the end-section area $\tan\alpha \le 2\alpha$, the marked-tile
  lemma, the charge $\sum_{\mathcal M} \alpha_Q \le \int \beta(y)\,|B(y)|\,dy$, and the
  choice $t \asymp E^{-2/3}$. The integrality of the side is used where it must be
  (a width strictly below the integer $a$ holds at most $a - 1$ unit chords).
- **Paper 1 (wasted space).** Re-derived: the four-copy reduction ($E \equiv 1 \bmod
  4$, the seam's phase $e^{2\pi i s} = -1$), the deduction $2s \lesssim E/\tau +
  \mathcal{A}_{\le C_1 \tau}$ from the defect corollary, the mixed-mode identity
  $\int_Q e(mx + ny) = e(mx_Q + ny_Q)\,S(a)S(b) = -\theta_Q^2\, e(m\phi_x + n\phi_y) +
  O(M\theta^3)$, and the parameter choice: the master inequality gives $k \lesssim
  E^{5/3}$ and nothing better, the exponent $1/3$ being forced three separate ways.
  Read and found sound, not re-derived line by line: the compactness proof of local
  orientation control, the regularized fields, the stopped-flow lemma and the defect
  corollary. Read for structure only: the flow derivative estimates, the mixed
  derivative lemma and the error terms of the Fourier upper and lower bounds.
- **No step was shown wrong**, and none was found that this review believes wrong.
- **N1 holds**: the half-integrality enters through the seam's phase and through
  $E \ge 1$; at an integer side the phase change is zero and the argument gives
  nothing. **N2 is void**: neither theorem carries a number. **N3 holds.**
- `programs/r1117_manuscript_checks.py` tests the elementary steps (M1 to M6) with
  four controls that fail as they must.

## Findings

All are notes; none is blocking, major or minor against either claim.

- **F1 (note).** The Lean statement of A is stronger than the issue's: every natural
  $k$, no threshold. The manuscript's Theorem 1 says every $k \ge 1$.
- **F2 (note). The constants are not effective.** Both theorems are $\exists c > 0$ with
  no number, and B adds an unnamed threshold. The local orientation estimate is proved
  by contradiction and compactness in the paper (Lemma 5) and in Lean
  (`exists_orientationDist_le_localWaste`), so no constant can be read off the proof.
  Claim B therefore says nothing about any particular $k$, and does not replace Ryu's
  explicit bounds on their stated ranges.
- **F3 (note). The pin holds more than the issue claims.** Three further public
  theorems with the same axioms: `uniformWaste_three_fifths`
  ($W(x) \ge c \min(p, p^{3/5})$, $p = x\lVert x \rVert$, every real $x > 0$, and the
  rectangle form), `minimumWaste_fixed_fraction_three_fifths`, and
  `tendsto_minimumWaste_left_cStar` ($\lim_{x \to k^-} W(x) = c^*(k) + 1$). The first
  raises Roth and Vaughan's exponent $1/2$ to $3/5$ at every side. A by-product,
  `SquarePacking.halfInteger_sqrt`, is the square-root bound at half-integers. None of
  these was audited beyond its statement and its axioms.
- **F4 (note). Chung and Graham's three challenges.** The author's version of Chung
  and Graham 2020, §5, page 12, read here, prints Challenge 1 ($W(x) = o(x^{3/5})$),
  Challenge 2 ($W(x) = O(x^{3/5-c})$) and Challenge 3 ($W(N + \tfrac12) \gg
  N^{1/2+c}$), with rewards also for disproof. Claim A is Challenge 3 with
  $c = 1/10$, and it refutes Challenges 1 and 2. The source says the first and, for
  Challenge 2, only that $3/5$ is the smallest exponent of a uniform upper bound.
- **F5 (note).** The $\Theta$ statements of the issue and README rest on upper bounds
  the source does not formalize, as the issue says. For B the upper bound is Ryu's
  reported, unrefereed $O(k^{3/8})$.
- **F6 (note).** Lean docstrings cite "Proposition 3" and "draft v0.8"; the manuscript
  at the pin numbers small-angle rigidity as Proposition 4.
- **F7 (note).** The GitHub Actions runs the issue cites could not be read from this
  session (the API reaches only this repository). The same three steps were run here.
- **F8 (note, on this review).** The frozen statement audit miscounts the Lean files:
  the pin holds 95 (93 modules, the root `SquarePacking.lean`, and
  `verification/Axioms.lean`), not 100, and 89 were unopened at the freeze, not 95.
- **F9 (note, on this review).** Deviations from the plan: package revisions were
  checked by `git ls-remote`, by Lake's fetch and against Mathlib's manifest, not
  through the REST API; the Mathlib cache was already on the machine; the bridge was
  added to the plan's probes; a second mutation of B was added after the first printed
  through a timeout; no negative control of the replay script was run.

## Not Done

No second kernel (lean4lean or another checker); no human review; the upper bounds;
the two commits after the pin (an $s(k^2 - 1) = k$ paper with `StripMeasure/`, and cube
packing results with `CubePacking/`), listed from their messages and file lists only.
