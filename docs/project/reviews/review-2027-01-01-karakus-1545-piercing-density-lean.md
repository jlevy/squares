# Hakan Karakuş’s Piercing Density of Unit Squares at `da42491` (#1545): Stage 4 Review, First Slice, the Lean Track

**Date:** 2027-01-01 UTC. **Subject:** issue
[#1545](https://github.com/jlevy/squares/issues/1545), “Sharp piercing density for unit
squares (Bašić–Slivková conjecture, Q-027)”, opened 2027-01-01T13:47:05Z by Hakan
Karakuş (`Hakkush-07`), and the commit it pins,
[Hakkush-07/square-packing@da42491d](https://github.com/Hakkush-07/square-packing/tree/da42491d5415c590f08bab2ddeb1d154b51b87f9).

**Reviewed at:** `main` at `90f469ffc3`, where the issue is entered at triage pending
with two result keys and nothing registered,
[Q-027](../../../packing/frontier/open-questions.yaml) is one open conjecture holding
both the Bašić–Slivková asymptotic and Wegner’s conjecture for squares, and it and
[G-022](../../../packing/frontier/general-theorems.yaml) name an earlier commit of this
proof as unreviewed; and the source at `da42491d5415c590f08bab2ddeb1d154b51b87f9`. The
record was read at `0ba22730e7`, before that entry landed, and the frontier files are
the same at both.

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane `lane-r1543` of the intake
pass of 1 January 2027 (bead `think-vciu`). This is the first slice of the stage 4
review and it is not blind: the issue, the record on `main`, the source’s guide and the
manuscript’s statements were read before the Lean files.
It builds the Lean library, runs the source’s checks, and reads the definitions and the
exported statements against the issue, the record and the conjecture as published.
**It does not read the proofs of the manuscript**, and it ran none of the source’s
Python or C++ checks.
Issues [#1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md) and
[#1544](review-2027-01-01-karakus-1544-cube-fixed-deletion-lean.md) pin the same commit
and were reviewed in the same lane on the same build; the three reviews share one
packet,
[`packing/resources/web/karakus-1543-1545-review-2027-01-01/`](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md).
This is not a human oversight record, and it decides no class, rung, credit or
registration. Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**The library at `da42491` builds here, the conjecture of Bašić and Slivková as they
published it is a Lean theorem that rests on `propext`, `Classical.choice` and
`Quot.sound` alone, and the piercing numbers are theirs.** All 2,952 modules compiled
offline in one pass.
Every one of the 3,250 guards of your `verification/Axioms.lean` and the 1,109 examples
of `verification/Signatures.lean` passes, run under three import lists because of a
limit of this container, and the kernel replay passes for 2,951 of the 2,952 modules,
all 109 of the import closure of `Piercing/Planar.lean` among them.
I found no error in a statement.

| Claim of the issue | Lean theorem at the pin | Lean against the issue | Status |
| --- | --- | --- | --- |
| (a) the Bašić–Slivková conjecture, $\pi(U_n) \sim \tfrac{2}{\sqrt3} n^2$, with interior hits | `Piercing.Planar.tendsto_interior` | the same: $\tau^\circ(n)/n^2 \to 2/\sqrt3$ over integer $n$, which is the published “$\sim$” | proved in Lean, replayed here, statement read |
| (b) $\pi(U_n) = \tfrac{2}{\sqrt3} n^2 + O(n)$ | none of that shape | follows from (d); `r1545_linear_error` and `r1545_bigO` in the packet derive it, with the constant $4\sqrt2/\sqrt3$ | derived in Lean here, on the three axioms; not a theorem of the source ([F1](#findings)) |
| (c) allowing boundary hits gives the same leading constant | `density_eq`, with `Piercing.tendsto_closed_density` and `tendsto_interior_density` | the same: both ratios tend to `density 2`, and `density 2 = 2 / √3` | proved in Lean, replayed here, statement read |
| (d) $\tfrac{2}{\sqrt3}\max(L - \sqrt2, 0)^2 \le \tau(L) \le \tau^\circ(L) \le \lfloor 2L^2/\sqrt3 \rfloor$ for every real $L \ge 1$ | `finite_bounds` | the same | proved in Lean, replayed here, statement read |

- **The theorem is the conjecture that was published.** Section 6 of the 2018 paper
  states: “Conjecture.
  For $n \to \infty$, we have $\pi(U_n) \sim \frac{2}{\sqrt3} n^2$.” `tendsto_interior`
  is that statement, for the family the paper defines: all open unit squares that fit in
  the square of side $n$, in any orientation, pierced by points in their interiors.
  The packet restates it in Mathlib’s own notation for asymptotic equivalence, derived
  from your theorem ([The Conjecture as Published](#the-conjecture-as-published)).
- **The issue’s display says more than the conjecture, and is true.** The $O(n)$ is not
  in a theorem of the source; it is a consequence of `finite_bounds` and the manuscript
  says so in one sentence.
  Here it is a compiled theorem: for every real $L \ge 1$,
  $\tfrac{2}{\sqrt3}L^2 - \tfrac{4\sqrt2}{\sqrt3}L \le \tau(L) \le \tau^\circ(L) \le \tfrac{2}{\sqrt3}L^2$.
- **At integer sides the published upper bound is the smaller one.** Bašić and
  Slivková’s Theorem 3 is below your $\lfloor 2n^2/\sqrt3 \rfloor$ at every $n$ from 3
  to 100,000, and the two never contradict your lower bound.
  What is new in the finite bounds is the lower one ([F2](#findings)).
- **What this slice did not do.** I did not read the manuscript’s proofs, audit the
  periodic rigidity and strictness theorems beyond printing them, or read your CI run,
  which this session’s network does not serve.
  The 109 modules of the closure were checked by Lean and by nobody else.

## Scope and Protocol

A Lean proof that compiles on standard axioms settles the theorem it states.
What it leaves to a reader is whether the theorem is the claim: whether
`interiorNumber 2 n` is the $\pi(U_n)$ of Bašić and Slivková, whether a hit is an
interior hit, whether the marks and the squares range over the right sets, and whether a
statement is true for a degenerate reason.
This slice is that reading, with a build under it.

1. **Custody.** The repository was cloned without a checkout and the pinned commit
   exported with `git archive` into an empty directory.
   The build files were read before anything ran, and the commit was compared with
   `098ae00`, the commit the
   [review of #1535](review-2026-12-31-karakus-1535-square-covering-lean.md) built.
2. **Build.** The pinned toolchain and Mathlib’s cache were fetched under `env -i` with
   the session proxy and no credential.
   Every later step ran under `env -i` inside `unshare -n`, on three cores.
3. **Axioms and escapes.** The source’s guards, this review’s own axiom print, a sweep
   of every constant in the closures of the three issues, a text scan of all 2,972 Lean
   files, and four controls.
4. **Statements.** Each claimed theorem printed with numeral and coercion types shown,
   each definition printed, and 8 examples and 3 theorems that restate a definition or a
   claim in elementary terms, or try it at a degenerate case, and must compile.
5. **The conjecture.** The 2018 paper as this repository archives it, and the PDF the
   source cites, fetched once and found to be the same file.
6. **The record.** Q-027, G-022 and T-087 as `main` holds them.

The source is untrusted input.
No script of the source ran except `verification/replay.sh`, after its Python file had
been read; the tactic proofs ran inside the Lean build.
Nothing in the fetched material addressed instructions to a reviewer.
The issue’s requests, to pin `da42491`, to track the result apart from Wegner’s
conjecture and to credit Hakan Karakuş, are requests to the project and are
[the owner’s](#questions-for-the-owner).

## Custody

| Item | Value |
| --- | --- |
| Commit | `da42491d5415c590f08bab2ddeb1d154b51b87f9`, tree `bb03302ab44094c6366b092cb546f0e87aed8420`, parent `098ae007992d0569d616e00ca7e20a57f3987fcb`, authored 2027-01-01T16:00:45+03:00, subject “rectangle waste and new findings” |
| Files | 3,652; the listing of each path with its SHA-256 is `receipts/source-files.sha256.gz`, itself `6fcd5236304c0d5e279333129f087131f6de06a57efb6b77ee09057bc0829bb2` unpacked; all 3,652 were checked against it again at 15:50Z, after the last Lean run, and are identical, with no file added outside `.lake` |
| Lean | 2,972 files, 360,793 lines: `SquarePacking` 2,923 with the root file, vendored 28, `verification` 19, one byproduct |
| The piercing directory | `SquarePacking/Piercing/`: 153 files and `Piercing.lean` |
| Import closure of `SquarePacking.Piercing.Planar` | 109 project modules, 11,679 lines: 99 `Piercing`, 9 `HypercubePacking`, 1 `Geometry` |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7`), Lake 5.0.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache, 9,117 files; eight more packages at the manifest’s revisions |

**No file of the source is retained in the packet**, and neither PDF is kept.

**What changed since `098ae00`.** The commit is one commit after the one the review of
#1535 built. 104 files differ; `lean-toolchain`, `lake-manifest.json`, `lakefile.toml`,
the workflow files, `verification/replay.py` and `replay.sh` are unchanged.
**None of the 109 modules of this closure differs.** The piercing proof was in the tree
at `098ae00`, word for word, and was built and replayed there by the earlier review,
which did not read its statements.
In the source’s history `Piercing/Planar.lean` was added and last changed in `f87a048`,
authored 2026-12-13T00:05:34+03:00, the commit Q-027 and G-022 name; the directory
`Piercing/` and the manuscript were last changed in `570d273` of 21 December.
Both commits are ancestors of the pin.

The closure is small and self-contained: it holds no `WastedSpace`, `Fourier` or
`Deficiency` module, and nothing of the planar packing theory but one geometry file.

## The Build

**The whole library built in one pass: 2,952 modules, ending
`Build completed successfully (24155 jobs)`, exit 0.** That is `lake build` of the
default target `SquarePacking`, which is more than the issue’s
`lake build SquarePacking.Piercing.Planar`. It ran from 13:59:29Z to 14:51:57Z on three
cores, 3,148 s of wall and 8,788 s of CPU, and nothing was killed for memory.
The [review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#the-build)
has the table of the source’s own checks and the account of the container’s limit; what
bears on this issue is:

| Check | Result here |
| --- | --- |
| `lean --run verification/Imports.lean` | exit 0, “Checked 2924 project modules.” |
| the source’s guards and examples, under three import lists | 3,250 of 3,250 and 1,109 of 1,109 pass; the two guards of the issue’s `Axioms.lean#L8152-L8160` and the two examples of `Signatures.lean#L7848-L7852` are among them, and so are the guard and the example for `finite_bounds`, at `Axioms.lean:8075` and `Signatures.lean:7819` |
| the kernel replay, every module | **2,951 of 2,952 replay**; the one that does not is the root module `SquarePacking`, which only imports the others and stops at “failed to read file” under the same limit |
| the replay of this issue’s closure | 109 of 109, in 239 s summed over modules |

## Axioms and Escapes

**Every theorem asked about rests on `[propext, Classical.choice, Quot.sound]`.**

| Check | Result |
| --- | --- |
| the source’s guards for `density_eq`, `finite_bounds`, `tendsto_interior`, `triangular_of_eq`, `strict_cost_of_interior`, `periodic_triangulation`, `density_upper` and `density_bounds` | pass |
| `r1543_axioms.lean`: 83 theorems over the three issues, 24 of them for this one, 17 of which the source guards too | 83 of 83 on the three axioms |
| `r1543_all_axioms.lean`: every constant of every project module in the closures of the three issues, private ones included | 11,042 constants, 8,081 of them theorems, in 880 modules, 1,248 of the constants in `Piercing`: the union of their axioms is the same three |
| text scan of the 109 files of this closure, comments and strings removed | 0 of 38 escape tokens: no `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `partial`, `csimp`, no `elab`, `macro`, `syntax` or `notation`; no `set_option` |

The source’s guide says “Lean proves both theorems without external computations”.
That agrees with what is here: no `native_decide`, no certificate hypothesis, three
axioms. The four controls of the
[review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#axioms-and-escapes)
show that the guard fails when it should.

## The Definitions

Every definition under the theorems was printed by Lean (`receipts/statements.txt`) and
read. File and line are at the pin; files are under `SquarePacking/`.

| Symbol of the issue | Lean | Unfolded | Against the issue and the paper |
| --- | --- | --- | --- |
| a unit square “with arbitrary orientation” | `UnitCube 2`, `HypercubePacking/Basic.lean:31` | a centre in $\mathbb{R}^2$ and a linear isometry of the Euclidean plane | every rotated unit square, and nothing else: reflections give the same squares |
| “contained in an $n \times n$ square” | `q.closedTile ⊆ container 2 L` | the closed square inside $[0,L]^2$ | the paper’s “open unit squares that can be fitted inside a given $n \times n$ square”. Whether the open square lies in the closed box, the open square in the open box, or the closed square in the closed box, the family is the same (example P4b) |
| a point “meeting” a square, interior hits only | `p ∈ q.openTile` | every coordinate of $p$ in the square’s frame strictly between $-\tfrac12$ and $\tfrac12$ | the paper’s “containing none of the chosen points in its interior”; the open tile is the interior of the closed one (`interior_closedTile`, `Basic.lean:74`) |
| a set of points that pierces $U_L$ | `IsInteriorUnavoidable L S`, `Piercing/Numbers.lean:26` | `S` is a finite set of points of the plane, and every unit square inside $[0,L]^2$ has a point of `S` in its open tile | the paper chooses points “inside the square”; Lean lets them lie anywhere. It makes no difference: the marks strictly inside the box already pierce (example P5) |
| $\tau^\circ(L)$, and $\pi(U_n) = \tau^\circ(n)$ | `interiorNumber 2 L`, `Numbers.lean:39` | `sInf {n \| ∃ S, IsInteriorUnavoidable L S ∧ S.card = n}` over the naturals | the least size of a piercing set. The infimum is over a nonempty set and is attained (`exists_interior_cover`, `Piercing/Compactness.lean:84`; `interiorNumber_attained`, `Numbers.lean:48`), so it is not the value 0 that Lean gives an empty infimum |
| $\tau(L)$, boundary hits allowed | `closedNumber 2 L`, `Numbers.lean:35`, with `IsUnavoidable` (line 22) | the same with `p ∈ q.closedTile` | the closed convention; attained likewise (line 42) |
| the limiting density | `density 2`, `Piercing/Density/Bounds.lean:25` | `sSup` of $\tau(L)/L^2$ over real $L \ge 1$ | a supremum by definition, bounded above (`ratio_le_density`, line 72), and the limit of both ratios by `tendsto_closed_density` and `tendsto_interior_density` (`Density/Limits.lean:38`, `:42`). See [F3](#findings) |
| $L$, $n$ | `L : ℝ`; `(n : ℝ)` for `n : ℕ` | real sides; integer sides cast | the finite bounds are for real $L \ge 1$, the limit of (a) is over integers, as in the paper |
| $\max(L - \sqrt2, 0)^2$, $\lfloor 2L^2/\sqrt3 \rfloor$ | `max (L - √2) 0 ^ 2`, `⌊2 / √3 * L ^ 2⌋₊` | natural-number power and natural-number floor of a positive real | the same |

## Statement Audit

Each statement below is Lean’s own print, with the types of numerals and coercions
shown.

### (a) The Limit at Integer Sides

```lean
Piercing.Planar.tendsto_interior : Filter.Tendsto
  (fun n => (↑(Piercing.interiorNumber (2 : ℕ) (↑n : ℝ)) : ℝ) / (↑n : ℝ) ^ (2 : ℕ)) Filter.atTop
  (nhds ((2 : ℝ) / √(3 : ℝ)))
```

- **The sequence.** $n$ runs over the naturals; the numerator is $\tau^\circ(n)$ cast to
  a real, the denominator $n^2$. At $n = 0$ Lean divides by zero and gets 0, which a
  limit at infinity does not see.
- **The convention.** Interior hits, the paper’s.
- **Without the density.** The statement does not mention `density`; it is about the
  piercing number itself.
- **Unfolded.** Example P1 restates $\tau^\circ(L) \le n$ with no constant of the
  piercing library: there is a finite set of at most $n$ points of the plane that meets
  the open tile of every unit square whose closed tile lies in $[0,L]^2$.

### (c) and (d) The Density and the Finite Bounds

```lean
Piercing.Planar.density_eq : Piercing.density (2 : ℕ) = (2 : ℝ) / √(3 : ℝ)
@Piercing.Planar.finite_bounds : ∀ {L : ℝ},
  (1 : ℝ) ≤ L →
    (2 : ℝ) / √(3 : ℝ) * max (L - √(2 : ℝ)) (0 : ℝ) ^ (2 : ℕ) ≤ (↑(Piercing.closedNumber (2 : ℕ) L) : ℝ) ∧
      Piercing.closedNumber (2 : ℕ) L ≤ Piercing.interiorNumber (2 : ℕ) L ∧
        Piercing.interiorNumber (2 : ℕ) L ≤ ⌊(2 : ℝ) / √(3 : ℝ) * L ^ (2 : ℕ)⌋₊
```

- **The three inequalities are the issue’s display**, in order: the lower bound is
  between reals, the other two between naturals.
- **The hypothesis $L \ge 1$ is needed for the statement to say anything.** Below side
  one no unit square fits and both numbers are 0 (example P7); at $L = 1$ both are 1
  (example P6, from the theorem and the source’s `one_le_closedNumber`).
- **For $1 \le L \le \sqrt2$ the lower bound is 0** and says nothing; the upper bound
  there is 1 or 2.
- **The general statement.** `finite_bounds` is `density_bounds 2` with the density
  replaced by its value; `density_bounds` (`Density/Bounds.lean:107`) is the same
  display in every dimension $d$ with $\sqrt d$ and `density d`. The source gives the
  density a value in dimension one (`density_one`, `Density/Limits.lean:60`: 1) and in
  dimension two.
- **The same constant for closed hits.** `tendsto_closed_density 2` and
  `tendsto_interior_density 2` give $\tau(L)/L^2 \to$ `density 2` and
  $\tau^\circ(L)/L^2 \to$ `density 2` as real $L \to \infty$; `density_eq` gives the
  value.

### (b) The Linear Error Term

The source has no theorem with an $O$. The packet derives two from `finite_bounds`, on
the three axioms:

```lean
theorem r1545_linear_error {L : ℝ} (hL : 1 ≤ L) :
    2 / √3 * L ^ 2 - 4 * √2 / √3 * L ≤ closedNumber 2 L ∧
    (closedNumber 2 L : ℝ) ≤ interiorNumber 2 L ∧
    (interiorNumber 2 L : ℝ) ≤ 2 / √3 * L ^ 2

theorem r1545_bigO :
    (fun n : ℕ => (interiorNumber 2 n : ℝ) - 2 / √3 * (n : ℝ) ^ 2) =O[atTop]
      (fun n : ℕ => (n : ℝ))
```

The first is the issue’s display with the constant named, $4\sqrt2/\sqrt3 \approx 3.27$,
for every real $L \ge 1$ and both conventions.
The second is the display itself.

### Two More Theorems of the Manuscript

The manuscript’s table of formal results lists two theorems the issue does not claim.
Both were printed and are on the three axioms; their statements were read and the
definitions under them, `PeriodicCover`, `cost`, `marked` and `IsTriangular`, were
printed or read in source, and not unfolded further.

```lean
@Piercing.Planar.triangular_of_eq : ∀ {P : Piercing.PeriodicCover 2},
  P.cost = 2 / √3 → Piercing.Planar.IsTriangular (Piercing.Planar.marked P)
@Piercing.Planar.strict_cost_of_interior : ∀ {P : Piercing.PeriodicCover 2},
  (∀ (q : HypercubePacking.UnitCube 2), ∃ p ∈ Piercing.Planar.marked P, p ∈ q.openTile) → 2 / √3 < P.cost
```

A `PeriodicCover` is a finite set of marks repeated over a countable group of periods
with a fundamental domain of positive finite volume, hitting every closed unit square of
the plane; its `cost` is marks per unit volume (`Piercing/Density.lean:22`, `:36`). The
first theorem says a periodic set of cost exactly $2/\sqrt3$ is an isometric copy of the
unit triangular lattice; the second, that a periodic set hitting every open unit square
costs strictly more.
The manuscript’s corollary on disks has Lean files under `Piercing/Planar/Disk/`, which
are outside the closure of `Planar.lean` and were not read.

## The Conjecture as Published

The paper is B. Bašić and A. Slivková, “On optimal piercing of a square”, *Discrete
Applied Mathematics* 247 (2018). This repository archives it as
[`basic-slivkova-2018-optimal-piercing-square.pdf`](../../../packing/resources/papers/basic-slivkova-2018-optimal-piercing-square.pdf)
with a raw extraction.
The source’s guide cites an author’s copy at `people.dmi.uns.ac.rs`; fetched once, it is
227,113 bytes with SHA-256
`1b1d32e9e88710e27142bf600216bda34d1fa71b8191eaf87c35422908fb63c0`, byte for byte the
archived file.

The abstract defines the problem:

> given an $n \times n$ square $ABCD$, determine the minimum number of points that need
> to be chosen inside the square $ABCD$ such that there does not exist a unit square
> inside the square $ABCD$ containing none of the chosen points in its interior.
> […] if $U_n$ denotes the collection of all open unit squares that can be fitted inside
> a given $n \times n$ square, the value that we are looking for is the piercing number
> of the collection $U_n$, denoted by $\pi(U_n)$.

Section 6, “A conjecture about asymptotical tightness”, on page 17, reads in full:

> For the end, let us say that, though exact formula for $\pi(U_n)$ (or $\pi(U_x)$) may
> not be easy to find, we believe that the upper bound (2) is asymptotically tight.
> 
> **Conjecture.** *For $n \to \infty$, we have* $\pi(U_n) \sim \dfrac{2}{\sqrt3} n^2$.

|  | The paper | Lean |
| --- | --- | --- |
| the family | all open unit squares that fit in the $n \times n$ square; the proofs turn them through every angle | every `UnitCube 2` whose closed tile lies in $[0,n]^2$ |
| a hit | a chosen point in the interior of the square | `p ∈ q.openTile` |
| the points | chosen inside $ABCD$ | any finite set; those strictly inside suffice |
| the claim | $\pi(U_n) \sim \tfrac{2}{\sqrt3}n^2$ as $n \to \infty$ | $\tau^\circ(n)/n^2 \to 2/\sqrt3$ |

**What is proved is the conjecture, and more.** `r1545_equivalent` in the packet states
it in Mathlib’s notation for asymptotic equivalence and derives it from
`tendsto_interior`:

```lean
theorem r1545_equivalent :
    (fun n : ℕ => (interiorNumber 2 n : ℝ)) ~[atTop] (fun n : ℕ => 2 / √3 * (n : ℝ) ^ 2)
```

The “more” is the linear error term, the real sides, the closed convention and the
explicit finite bounds.

**Against the paper’s own bounds.** The conjecture says the paper’s upper bound (2) is
asymptotically tight.
That bound is Theorem 3,
$\pi(U_n) \le n\bigl(\lceil \tfrac{2}{\sqrt3}(n + 1 - 2\sqrt2)\rceil + 1\bigr)$, and
Corollary 4 gives $\pi(U_n) = n^2$ for $n \le 7$. `r1545_consistency.py` compares them
with the Lean bounds at integer sides, in 80-digit arithmetic:

| $n$ | $n^2$ | Lean lower bound | Theorem 3 | Lean upper bound |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 9 | 3 | 9 | 10 |
| 7 | 49 | 37 | 49 | 56 |
| 8 | 64 | 51 | 72 | 73 |
| 20 | 400 | 399 | 440 | 461 |

No side from 1 to 100,000 has the Lean lower bound above the published upper bound, or
the Lean upper bound below $n^2$.

## Bearing on the Record

- **Q-027** asks two things in one row: “Does $\pi(U_n) \sim \tfrac{2}{\sqrt3} n^2$?
  Does Wegner’s $\tau \le 2\nu - 1$ hold for arbitrary-size axis-parallel squares?”
  Lean answers the first and says nothing on the second.
  Whether the row is split is [the owner’s](#questions-for-the-owner).
- **The row’s `current_state`** says “Karakuş’s unregistered Lean commit f87a048 (noted
  in G-022) reports rho_2 = 2/sqrt(3) (unreviewed here; c2dc512 also reports 3D cube
  piercing bounds 52/3 <= tau\*_3(3) <= 18)”. At `da42491` the first is `density_eq`,
  built, replayed and read here, with the limit in the paper’s own convention beside it.
  The three-dimensional piercing bounds the row mentions at `c2dc512` are not part of
  this issue and were not read.
- **G-022** records $\pi(U_n) = n^2$ for $n \le 7$ and
  $\pi(U_n) \lesssim \tfrac{2}{\sqrt3} n^2$ from the paper.
  Both stay: the first is not a Lean theorem of this issue, and the second is now
  matched from below. Its note ends “Karakuş’s f87a048 also reports a Lean proof of rho_2
  = 2/sqrt(3) (unregistered)”.
- **T-087**, the paper’s lower bounds for $s(37)$ and $s(61)$, is not touched.
  The Lean upper bound at real sides is weaker than the paper’s count there.

## Findings

None is an error in a Lean statement.

**F1. The issue’s display is not a theorem of the source.**
$\pi(U_n) = \tfrac{2}{\sqrt3}n^2 + O(n)$ appears in the issue and, as “in particular”,
in the manuscript’s theorem on finite squares.
The source exports the limit (`Planar.lean:52`) and the finite bounds
(`Planar.lean:39`). The step between is three lines of algebra,
$(L - \sqrt2)^2 \ge L^2 - 2\sqrt2 L$, and it compiles as `r1545_linear_error`. Nothing
is lost; a named theorem would let a record cite the display.

**F2. At integer sides the finite upper bound is not the best known.** Theorem 3 of the
2018 paper is smaller than $\lfloor 2n^2/\sqrt3 \rfloor$ at 99,998 of the sides from 1
to 100,000, every one from 3 on: 9 against 10 at $n = 3$, 440 against 461 at $n = 20$.
For $n \le 20$ the Lean lower bound is also below the trivial $n^2$. So at small sides
the finite bounds add nothing to G-022, and a row that quotes them should say that they
are the asymptotic statement with its error term, for all real sides.
By arithmetic on the two theorems, not checked in Lean: Theorem 3 is at most
$\tfrac{2}{\sqrt3}n^2 - 0.11\,n$, and the Lean lower bound is at least
$\tfrac{2}{\sqrt3}n^2 - 3.27\,n$, so the error term is of order exactly $n$ and is
negative.

**F3. `density` is a supremum by definition.** `density d` is `sSup` of the closed
ratios over $L \ge 1$ (`Density/Bounds.lean:25`). A reader of `density_eq` alone could
take it for a statement about a supremum.
It is also the limit, in both conventions, by the two theorems of `Density/Limits.lean`,
and `tendsto_interior` does not go through the name at all.

**F4. The proof predates this pin, and the record already points at it.** No module of
the closure changed since `098ae00`; `Planar.lean` is as it was at `f87a048`, the commit
the record names, and nothing under `Piercing/` is newer than 21 December 2026. What the
issue adds is the request, not new Lean.

## What Did Not Go to Plan

- **A consistency program stopped at $n = 1$** on its own guard against rounding at an
  integer, because $\max(1 - \sqrt2, 0)$ is exactly 0. The case was named in the program
  and it runs to 100,000.

The container’s limit and the three import lists are described in the
[review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#what-did-not-go-to-plan).
The three instance files for this issue compiled at the first run.

## What Remains for Later Slices

- **The manuscript’s proofs**, 775 lines of LaTeX: the reduction to periodic sets, the
  triangulation, the averaging over moving squares, the sharp triangle inequality with
  its endpoint estimates.
  Lean checked the formal versions; nobody here read either.
- **A second reading of the definitions**, by a reader who is not this one.
- **The periodic theorems and the disk corollary**, which the issue does not claim:
  `triangular_of_eq`, `strict_cost_of_interior` and `Piercing/Planar/Disk/`.
- **The rest of `Piercing/`**: 55 modules outside this closure, in the directories
  `Eleven`, `Grid`, `Jump`, `SideThree` and `Planar/Disk` among others.
  The three-dimensional bounds the record mentions are somewhere among them; this slice
  read none.
- **The published version.** The archived PDF is the authors’ copy; it was not compared
  with the journal’s pages.
- **The source’s CI run** 53142014397, which this session’s network does not serve.

One claim of the issue has no Lean statement in the source: the display (b), which the
packet supplies.

## Cost

The build and the whole-library replay served the three issues at once.
Their cost is stated once, in the packet’s
[README](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md#cost):
about 16,500 s of CPU, which is 4.6 hours, for the three reviews together.
Divided equally, this issue’s share is about 5,500 s, 1.5 CPU-hours.
The part that can be attributed is small: the 109 modules of this closure replayed in
239 s, and this issue’s probes and instances took under a minute of CPU. This
repository’s own validation is not counted.
The budget for the lane was 14 CPU-hours for the three issues and the cap is 40 per
item.

## Questions for the Owner

This lane decides none of them.

1. **Is Q-027 split?** The issue asks that the piercing asymptotic be tracked
   “separately from Wegner’s conjecture for axis-parallel squares of arbitrary sizes”.
   One half is answered in Lean and the other is open.
2. **Does the first half close, and how is G-022 revised?** Lean proves the conjecture
   as published. Does G-022’s $\lesssim$ become an equality of leading terms, with the
   linear error term, and does it keep the paper’s Theorem 3 beside the new bounds,
   given F2?
3. **Is a piercing result registered, and as what?** The register is of packing; the row
   is “adjacent”. Is this a general theorem, a revision of G-022, or outside?
4. **What rung does a replayed Lean proof earn here?** The build, the guards, the axiom
   sweep and the replay are in the packet for `da42491`. The definitions were read by
   one AI reviewer.
   [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds) asks
   for a retained build receipt, an axiom receipt and an audit of statement fidelity; is
   this packet with this review that record, and is a second definition reading owed
   first?
5. **Does the manuscript need its own review?** For the theorems Lean states, its proofs
   are not needed. It is the readable account, and the rigidity and strictness theorems
   are claimed there and not in the issue.
6. **Credit and disclosure.** The issue asks: “Please credit Hakan Karakuş.
   I used ChatGPT and Codex in developing the arguments and formalizing them in Lean.”
   The manuscript says ChatGPT “assisted in developing and explaining the mathematical
   arguments” and Codex “assisted with the Lean formalization and preparation of the
   manuscript”. How are these recorded?
7. **Is the source retained**, and who answers the author?
   The issue had no comment when it was read, and this lane posted nothing.

## Questions for the Author

1. Would you export the linear error term as a theorem, in the shape of the issue’s
   display? `r1545_linear_error` and `r1545_bigO` in the packet are one way.
2. Is the coefficient of the linear term known, or bounded better than between $-3.27$
   and $-0.11$?
3. Does the upper bound construction reach Theorem 3 of the 2018 paper at integer sides,
   or is $\lfloor 2L^2/\sqrt3 \rfloor$ what the comparison of boxes gives?
4. Was run 53142014397 at `da42491` exactly?

## What I Ran

The runs shared with the other two issues, the setup, the build, the source’s checks and
the replay, are listed in the
[review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#what-i-ran).
Those of this issue:

| Run | Printed | CPU |
| --- | --- | ---: |
| `r1543_axioms.lean`, the 24 names of this issue | 24 of 24 on the three axioms | with the 83 |
| `r1543_statements.lean`, the piercing statements and definitions | exit 0 | with the 135 |
| `r1543_instances_1545.lean` | exit 0; 8 examples and 3 theorems, the three on the three axioms | 5 s |
| `r1545_consistency.py 100000` | no contradiction; Theorem 3 smaller at 99,998 sides | seconds |
| `r1543_scan.py` on this closure | 0 escape tokens, no `set_option` | seconds |
| one fetch of the cited PDF | HTTP 200, 227,113 bytes, the archived file | none |

## Reproduction

The packet’s
[README](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md)
gives the commands in order, from a clone of the source at `da42491`, what each printed,
and what a container with a higher mapping limit can skip.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
