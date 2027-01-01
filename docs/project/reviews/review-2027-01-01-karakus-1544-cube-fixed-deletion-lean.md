# Hakan Karakuş’s Fixed-Deletion Theorem for Hypercubes at `da42491` (#1544): Stage 4 Review, First Slice, the Lean Track

**Date:** 2027-01-01 UTC. **Subject:** issue
[#1544](https://github.com/jlevy/squares/issues/1544), “Split Q-026 and record the
fixed-deletion proof for cubes”, opened 2027-01-01T13:41:25Z by Hakan Karakuş
(`Hakkush-07`), and the commit it pins,
[Hakkush-07/square-packing@da42491d](https://github.com/Hakkush-07/square-packing/tree/da42491d5415c590f08bab2ddeb1d154b51b87f9).

**Reviewed at:** `main` at `90f469ffc3`, where the issue is entered at triage pending
with three result keys and nothing registered, and
[Q-026](../../../packing/frontier/open-questions.yaml) is one open conjecture holding
both Evan Daniel’s rectangle monotonicity and his cube question, and names the
higher-dimensional results as “unreviewed external commits”; and the source at
`da42491d5415c590f08bab2ddeb1d154b51b87f9`. The record was read at `0ba22730e7`, before
that entry landed, and the frontier files are the same at both.

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane `lane-r1543` of the intake
pass of 1 January 2027 (bead `think-vciu`). This is the first slice of the stage 4
review and it is not blind: the issue, the record on `main` and the source’s manuscript
were read for their statements before the Lean files.
It builds the Lean library, runs the source’s checks, and reads the definitions and the
exported statements against the issue, the record and Daniel’s question as he states it.
**It does not read the proofs of the manuscript**, and it ran none of the source’s
Python or C++ checks.
Issues [#1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md) and
[#1545](review-2027-01-01-karakus-1545-piercing-density-lean.md) pin the same commit and
were reviewed in the same lane on the same build; the three reviews share one packet,
[`packing/resources/web/karakus-1543-1545-review-2027-01-01/`](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md).
This is not a human oversight record, and it decides no class, rung, credit or
registration, and not the split of Q-026. Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**The library at `da42491` builds here, each mathematical claim of the issue but one is
a Lean theorem that rests on `propext`, `Classical.choice` and `Quot.sound` alone, and
the one that is not, that $d = 3$ answers Daniel’s question as he wrote it, I derived in
Lean from your theorem.** All 2,952 modules compiled offline in one pass.
Every one of the 3,250 guards of your `verification/Axioms.lean` and the 1,109 examples
of `verification/Signatures.lean` passes, run under three import lists because of a
limit of this container, and the kernel replay passes for 2,951 of the 2,952 modules,
all 728 of the import closure of `HypercubePacking.lean` and all 159 of
`Deficiency/Rectangle.lean` among them.
I found no error in a statement.

| Claim of the issue | Lean theorem at the pin | Lean against the issue | Status |
| --- | --- | --- | --- |
| (a) for fixed $d \ge 2$ and $c \ge 0$ there is $K(d,c)$ with $s_d(k^d - c) = k$ for every integer $k \ge K(d,c)$ | `HypercubePacking.minimumSide_pow_sub_eventually` | the same | proved in Lean, replayed here, statement read |
| (b) $d = 3$ answers Daniel’s cube question; his open-cube formulation is equivalent | none in the source | `r1544_cubesGridOptimal` in the packet proves Daniel’s `CubesGridOptimal`, the Lean proposition of his vendored file, from (a) | derived in Lean here, on the three axioms; not a theorem of the source ([F1](#findings)) |
| (c) for $c = 1$ the result holds at every integer side at least two | `minimumSide_pow_sub_one` | the same, for all $d, k \ge 2$ | proved in Lean, replayed here, statement read |
| (d) $c_d^*(k) \ge 1 + \lfloor a_d c_2^*(k)\rfloor$ for $k \ge 2$, $a_d > 0$ depending only on $d$ | `cStar_transfer` | the same; $a_d$ is not given a value | proved in Lean, replayed here, statement read |
| (e) $c_d^*(k) = \Omega_d(k^{3/8})$, and eventually $c_d^*(k) \ge c$ for any fixed $c$ | `cStar_three_eighths`, with the planar `Deficiency.cStar_three_eighths` | the same, as “for some $c > 0$, eventually $c\,k^{3/8} \le c_d^*(k)$” | proved in Lean, replayed here, statement read |
| (f) the fixed-deletion theorem uses no external orientation certificates | the statement of (a) has no hypothesis | true: no certificate hypothesis, three axioms, and the source’s import check passes here | confirmed by reading and by the checks |
| (g) for each fixed positive integer $b$, $a \mapsto c^*_{\mathrm{rect}}(a,b)$ is eventually constant, under Daniel’s rectangle convention | `Deficiency.cStarRect_stabilizes`, `rectangleDeficiency_stabilizes`, `gridOptimalRect_iff` | the same, and the convention is Daniel’s `GridOptimalRect` by a Lean equivalence of the source | proved in Lean, replayed here, statement read |
| (h) rectangle monotonicity remains open | none | true of the source: no theorem states or proves Daniel’s `RectMonotone` | a statement of limits, confirmed by a search |

- **Daniel’s question, as he states it, is now a checked consequence.** His vendored
  file asks `CubesGridOptimal`: open unit cubes, placed by isometries of $\mathbb{R}^3$,
  in the open cube $(0,s)^3$. Your model has closed containment and disjoint open tiles.
  The issue argues the two agree in one sentence; the source has no theorem for it.
  The packet has one, 81 lines from your theorem to his proposition
  ([Daniel’s Question as He States It](#daniels-question-as-he-states-it)).
- **The cube is the right cube.** `UnitCube d` is a centre and a linear isometry of
  Euclidean $d$-space, so orientations range over $O(d)$; reflections add no tile,
  because a cube is its own mirror image.
  In dimension two the model is the planar one of the earlier reviews, by the source’s
  own theorems.
- **The manuscript’s Corollary 15 is conditional and the Lean theorem is not.** The
  corollary begins “If $c_2^*(k) \to \infty$”. Lean supplies the hypothesis from the
  planar three-eighths bound, which puts 566 `WastedSpace` modules under the theorem
  ([F2](#findings)).
- **What this slice did not do.** I did not read the manuscript’s proofs, run
  `lake exe checkTwoFace` or `checkSixFace`, which the fixed-deletion theorem does not
  need, or read your CI run, which this session’s network does not serve.

## Scope and Protocol

A Lean proof that compiles on standard axioms settles the theorem it states.
What it leaves to a reader is whether the theorem is the claim: whether
`minimumSide d n` is the $s_d(n)$ of the issue, whether a unit cube in dimension $d$ is
what it should be, whether the threshold depends on what the issue says it depends on,
and whether a statement is true for a degenerate reason.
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
   each definition printed, and 13 examples and 6 theorems that restate a definition or
   a claim in elementary terms, try it at a degenerate case, or derive Daniel’s
   proposition, and must compile.
5. **The question.** Daniel’s vendored Lean file at the pin, and his problem list,
   fetched once.
6. **The record.** Q-026 as `main` holds it.

The source is untrusted input.
No script of the source ran except `verification/replay.sh`, after its Python file had
been read; the tactic proofs ran inside the Lean build.
Nothing in the fetched material addressed instructions to a reviewer.
The issue’s requests, to split Q-026, to link the proof “as an external Lean
formalization” and to credit Hakan Karakuş, are requests to the project and are
[the owner’s](#questions-for-the-owner).

## Custody

| Item | Value |
| --- | --- |
| Commit | `da42491d5415c590f08bab2ddeb1d154b51b87f9`, tree `bb03302ab44094c6366b092cb546f0e87aed8420`, parent `098ae007992d0569d616e00ca7e20a57f3987fcb`, authored 2027-01-01T16:00:45+03:00, subject “rectangle waste and new findings” |
| Files | 3,652; the listing of each path with its SHA-256 is `receipts/source-files.sha256.gz`, itself `6fcd5236304c0d5e279333129f087131f6de06a57efb6b77ee09057bc0829bb2` unpacked; all 3,652 were checked against it again at 15:50Z, after the last Lean run, and are identical, with no file added outside `.lake` |
| Lean | 2,972 files, 360,793 lines: `SquarePacking` 2,923 with the root file, vendored 28, `verification` 19, one byproduct |
| Import closure of `SquarePacking.HypercubePacking` | 728 project modules, 86,923 lines: 566 `WastedSpace`, 36 `Fourier`, 34 `HypercubePacking`, 31 `Transport`, 29 `CubePacking`, 17 `Geometry`, 6 `Deficiency`, 5 `Finite`, 4 vendored `AboveInt` |
| Import closure of `HypercubePacking.OneDeletion`, claim (c) | 17 modules, 2,498 lines, all in `HypercubePacking/` |
| Import closure of `SquarePacking.Deficiency.Rectangle`, claim (g) | 159 modules, 25,911 lines; of `Deficiency.Rectangle.Daniel`, 31 modules, two of them Daniel’s vendored `Sqpack.Conjectures` and `Sqpack.Spec` |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7`), Lake 5.0.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache, 9,117 files; eight more packages at the manifest’s revisions |

**No file of the source is retained in the packet**, and the manuscript’s PDF is not
kept.

**What changed since `098ae00`.** The commit is one commit after the one the review of
#1535 built. 104 files differ; `lean-toolchain`, `lake-manifest.json`, `lakefile.toml`,
the workflow files, `verification/replay.py` and `replay.sh` are unchanged.

| Closure | Modules | Changed since `098ae00` |
| --- | ---: | --- |
| `HypercubePacking` | 728 | one, `WastedSpace/BelowInteger.lean`, modified with its exported statements kept |
| `HypercubePacking.OneDeletion` | 17 | none |
| the planar `Deficiency`, which holds `Deficiency.cStar_three_eighths` | 89 | none |
| `Deficiency.Rectangle` | 159 | six: `Rectangle.lean`, `Rectangle/Basic.lean`, `Rectangle/Padding.lean`, `StrictRectangle.lean` and `WastedSpace/TwoSided.lean` added, `BelowInteger.lean` modified |
| `Deficiency.Rectangle.Daniel` | 31 | four, all added: `Rectangle/Basic.lean`, `Rectangle/Daniel.lean`, `StrictRectangle.lean`, `Geometry/Sqpack.lean` |

So **the cube theorems of this issue were already in the tree at `098ae00`**, word for
word, and were built and replayed there by the earlier review, which did not read their
statements. The rectangle theorems are new at this pin: 43 files in
`Deficiency/Rectangle/` and `Deficiency/Rectangle.lean` were added.

## The Build

**The whole library built in one pass: 2,952 modules, ending
`Build completed successfully (24155 jobs)`, exit 0.** That is `lake build` of the
default target `SquarePacking`, which is more than the issue’s
`lake build SquarePacking.HypercubePacking`. It ran from 13:59:29Z to 14:51:57Z on three
cores, 3,148 s of wall and 8,788 s of CPU, and nothing was killed for memory.
The [review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#the-build)
has the table of the source’s own checks and the account of the container’s limit; what
bears on this issue is:

| Check | Result here |
| --- | --- |
| `lean --run verification/Imports.lean` | exit 0, “Checked 2924 project modules.” Among its assertions (line 273): `HypercubePacking` does not import `CubePacking.SixFace`, `CubePacking.Finite` or `CubePacking.TwentyTwo` |
| the source’s guards and examples, under three import lists | 3,250 of 3,250 and 1,109 of 1,109 pass; the three guards of the issue’s `Axioms.lean#L5468-L5481` and the five examples of `Signatures.lean#L7625-L7642` are among them |
| the kernel replay, every module | **2,951 of 2,952 replay**; the one that does not is the root module `SquarePacking`, which only imports the others and stops at “failed to read file” under the same limit |
| the replay of this issue’s closures | `HypercubePacking` 728 of 728; `Deficiency.Rectangle` 159 of 159; `Deficiency.Rectangle.Daniel` 31 of 31 |

## Axioms and Escapes

**Every theorem asked about rests on `[propext, Classical.choice, Quot.sound]`.**

| Check | Result |
| --- | --- |
| the source’s guards for `minimumSide_pow_sub_eventually`, `cStar_three_eighths`, `cStar_growth_transfer`, `cStar_transfer`, `minimumSide_pow_sub_one`, `gridOptimalRect_iff`, `cStarRect_stabilizes` and `rectangleDeficiency_stabilizes` | pass |
| `r1543_axioms.lean`: 83 theorems over the three issues, 38 of them for this one, 22 of which the source guards too | 83 of 83 on the three axioms |
| `r1543_all_axioms.lean`: every constant of every project module in the closures of the three issues, private ones included | 11,042 constants, 8,081 of them theorems, in 880 modules: the union of their axioms is the same three |
| text scan of the 728 files of the `HypercubePacking` closure, comments and strings removed | 10 hits of 38 escape tokens, all local notation: nine `local notation`, `local infix` and `local infixr` lines in `CubePacking/Dichotomy/Expressions.lean:90`–`98` and one `local macro` in `CubePacking/Dichotomy/Tests.lean:17`. No `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `partial` or `csimp` |
| the same for the 159 files of the `Deficiency.Rectangle` closure and the 31 of `Daniel` | 0 hits |
| `set_option` | three `maxHeartbeats` (600,000, 1,200,000, 1,600,000) in the `HypercubePacking` closure, one (800,000) in the rectangle closure |

The ten notation lines are in the files of the cubic dichotomy, which the closure
reaches through `CubePacking.Transfer`. A local notation changes how a file is read, not
what the kernel accepts; the statements audited below were read from Lean’s own print,
not from source text.
The four controls of the
[review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#axioms-and-escapes)
show that the guard fails when it should.

## The Definitions

Every definition under the theorems was printed by Lean (`receipts/statements.txt`) and
read. File and line are at the pin; files are under `SquarePacking/`.

| Symbol of the issue | Lean | Unfolded | Against the issue |
| --- | --- | --- | --- |
| a point, the container | `Point d := Fin d → ℝ`; `container d x := Icc 0 (fun _ => x)`, `HypercubePacking/Basic.lean:25` | the closed box $[0,x]^d$ | the cube of side $x$ |
| a unit $d$-cube “with arbitrary orientation” | `UnitCube d`, `Basic.lean:31` | a centre in $\mathbb{R}^d$ and `orientation : Euclidean d ≃ₗᵢ[ℝ] Euclidean d`, a linear isometry of Euclidean $d$-space | orientations range over $O(d)$, not $SO(d)$. That adds no tile: a reflection in a coordinate hyperplane maps the cube to itself |
| its closed and open tile | `closedTile`, `openTile`, `Basic.lean:46`, `:49`; `coord q p := q.frame (p - q.center)` | the points whose coordinates in the tile’s frame all lie in $[-\tfrac12, \tfrac12]$, or all in $(-\tfrac12, \tfrac12)$ | a unit cube; the open tile is the interior of the closed one (`interior_closedTile`, line 74) |
| $n$ cubes “with pairwise disjoint interiors” in side $x$ | `Packing d (Fin n) x`, `Basic.lean:97` | each closed tile in the container; the open tiles pairwise disjoint | the same; shared faces allowed |
| $s_d(n)$ | `minimumSide d n := sInf (feasibleSides d n)`, `HypercubePacking/Deficiency.lean:18` | the infimum of the $x \ge 0$ at which $n$ cubes pack | a real infimum over a set bounded below by 0. `r1544_fixed_deletion_elementary` restates (a) without it: $k^d - c$ cubes pack in side $k$ and in no nonnegative side below $k$ |
| $k^d - c$ | `k ^ d - c` in $\mathbb{N}$ | truncated subtraction: 0 when $c \ge k^d$ | with no cube the minimum side is 0, so the statement is false there; the threshold lies beyond (compiled examples) |
| $c_d^*(k)$, “the largest number of deletions that still force side $k$” | `cStar d k := packingDeficiency d k - 1`, `Deficiency.lean:36`; `packingDeficiency d k := k ^ d - strictPackingNumber d k` | one less than the number of cubes short of $k^d$ that fit in a side below $k$ | `le_cStar_iff` (line 114): for $d \ne 0$, $k > 0$ and $c \le k^d$, $c \le c_d^*(k)$ exactly when $s_d(k^d - c) = k$ |
| dimension two | `minimumSide_two`, `cStar_two`, `nonempty_packing_two_iff`, `HypercubePacking/Plane.lean:125`, `:146`, `:104` | the planar `minimumSide`, `cStar` and `Packing` | the planar model of the earlier reviews; the proof shows each `UnitCube 2` tile is a centre-and-angle square (`Plane.lean:34`) |
| Daniel’s rectangle convention | `GridOptimalRect a b c` of `vendor/evand/Sqpack/Conjectures.lean:214` | $ab - c$ squares packed in $a' \times b'$ with $a' \le a$ and $b' \le b$ force $a' = a$ and $b' = b$ | “one side may stay fixed while the other shrinks”, as the issue says |
| $c^*_{\mathrm{rect}}(a,b)$ | `cStarRect a b := rectangleDeficiency a b - 1`, `Deficiency/Rectangle/Basic.lean:24`; `rectangleDeficiency` is the smaller of the two `horizontalDeficiency` values, `Deficiency/Compression.lean:41` | one less than the least number of deletions after which the grid compresses in one direction, the other side held | `gridOptimalRect_iff` (`Deficiency/Rectangle/Daniel.lean:14`): for $a, b > 0$, `GridOptimalRect a b c` exactly when $c \le$ `cStarRect a b` |

## Statement Audit

Each statement below is Lean’s own print, with the types of numerals and coercions
shown.

### (a) Fixed Deletions

```lean
@HypercubePacking.minimumSide_pow_sub_eventually : ∀ {d : ℕ},
  (2 : ℕ) ≤ d → ∀ (j : ℕ), ∀ᶠ (k : ℕ) in Filter.atTop, HypercubePacking.minimumSide d (k ^ d - j) = (↑k : ℝ)
```

- **Quantifier order.** $d$ and $j$ are fixed first; “eventually in $k$” comes after
  both, so the threshold may depend on $d$ and $j$ and on nothing else.
  That is the issue’s $K(d,c)$.
- **Equality, not a bound.** The conclusion is $s_d(k^d - j) = k$ in $\mathbb{R}$.
  `r1544_fixed_deletion_elementary` unfolds it: there is $K$ such that for every
  $k \ge K$ a packing of $k^d - j$ cubes in side $k$ exists, and any packing of them in
  a side $x \ge 0$ has $x \ge k$.
- **The threshold is not named.** The proof takes it from a limit: $c_d^*(k) \to \infty$
  because $c\,k^{3/8} \le c_d^*(k)$ eventually (`HypercubePacking.lean:180`–`189`).
- **Where it cannot start.** At $k = 1$ and $j = 1$ no cube is left and the minimum side
  is 0. With $j \ge k^d$ the count is 0 and the statement fails, so $K(d,j)^d > j$ at
  least. In dimension one it is false: `minimumSide 1 (2 ^ 1 - 1) = 1`. All three compile
  as examples; $d \ge 2$ is needed and is assumed.
- **Dimension two is the planar statement.** With the source’s `minimumSide_two`, (a) at
  $d = 2$ reads $s(k^2 - j) = k$ eventually in the planar model (a compiled example).

### (c) One Deletion

```lean
@HypercubePacking.minimumSide_pow_sub_one : ∀ {d k : ℕ},
  (2 : ℕ) ≤ d → (2 : ℕ) ≤ k → HypercubePacking.minimumSide d (k ^ d - (1 : ℕ)) = (↑k : ℝ)
```

For all $d \ge 2$ and $k \ge 2$, with no “eventually”.
It is the manuscript’s Theorem 1. Its closure is 17 modules, none of them planar.
Instances compile at side 2: `minimumSide 2 3 = 2`, `minimumSide 3 7 = 2`,
`minimumSide 4 15 = 2`.

### (d) and (e) Transfer and Growth

```lean
@HypercubePacking.cStar_transfer : ∀ {d : ℕ},
  (2 : ℕ) ≤ d →
    ∃ a > (0 : ℝ),
      ∀ (k : ℕ), (2 : ℕ) ≤ k → (1 : ℕ) + ⌊a * (↑(HypercubePacking.cStar (2 : ℕ) k) : ℝ)⌋₊ ≤ HypercubePacking.cStar d k
@HypercubePacking.cStar_three_eighths : ∀ {d : ℕ},
  (2 : ℕ) ≤ d →
    ∃ c > (0 : ℝ), ∀ᶠ (k : ℕ) in Filter.atTop, c * (↑k : ℝ) ^ (3 / 8 : ℝ) ≤ (↑(HypercubePacking.cStar d k) : ℝ)
```

- **The transfer.** $a$ is chosen after $d$ and before $k$, so it depends on $d$ only,
  and the inequality holds at every $k \ge 2$. The floor is the natural-number floor of
  a nonnegative real. `cStar 2 k` is the planar $c^*(k)$ by `cStar_two`. The manuscript
  sets $a_d = C_d/2$ with $C_d$ the constant of its Theorem 2, and so does the proof
  (`HypercubePacking.lean:133`–`136`).
- **The waste form.** `minimumWaste_transfer` (line 110) is the manuscript’s Theorem 2:
  for each $d \ge 2$ there is $C > 0$ with $C\,W_2(x) \le W_d(x)$ for all real
  $x \ge 1$.
- **The growth.** $\Omega_d(k^{3/8})$ is stated as: for some $c > 0$, eventually
  $c\,k^{3/8} \le c_d^*(k)$. The constant depends on $d$. The planar input is
  `Deficiency.cStar_three_eighths` (`Deficiency.lean:23`), the same shape without $d$.
- **No upper bound is claimed.** The issue leaves “the sharp growth rate open for
  $d \ge 3$”, and no Lean statement of this issue bounds $c_d^*$ above.

### (f) No Certificate

The source has theorems that take a certificate as a hypothesis, for instance
`cStar_three_transfer (cover : CubePacking.Dichotomy.Covered)`
(`HypercubePacking.lean:39`), where `Covered` is a finite check the source’s
`lake exe checkTwoFace` decides outside Lean.
The statement of (a) has no such hypothesis, its axioms are the three, and the source’s
import check passes.
So the claim is true as stated.
It does not mean the closure avoids the cubic files.
29 `CubePacking` modules are under `HypercubePacking.lean`, the dichotomy’s own files
among them, because the same root file exports the theorems that do take `Covered` as a
hypothesis.
What the import check asserts is that the `SixFace`, `Finite` and `TwentyTwo`
directories are not under it.

### (g) and (h) Rectangles

```lean
@Deficiency.cStarRect_stabilizes : ∀ {b : ℕ}, (0 : ℕ) < b → ∃ c, ∀ᶠ (a : ℕ) in Filter.atTop, cStarRect a b = c
@Deficiency.rectangleDeficiency_stabilizes : ∀ {b : ℕ},
  (0 : ℕ) < b →
    ∃ d,
      IsLeast {n | ∃ w, (0 : ℕ) < w ∧ horizontalDeficiency w b = n} d ∧
        ∀ᶠ (a : ℕ) in Filter.atTop,
          rectangleDeficiency a b = d ∧ horizontalDeficiency a b = d ∧ d < horizontalDeficiency b a
@gridOptimalRect_iff : ∀ {a b c : ℕ},
  (0 : ℕ) < a → (0 : ℕ) < b → (UnitSquarePacking.Conjectures.GridOptimalRect a b c ↔ c ≤ cStarRect a b)
```

- **Eventually constant.** For each $b > 0$ there is $c$ with `cStarRect a b = c` for
  all large $a$; the constant may depend on $b$. The longer statement says which
  constant: the least horizontal deficiency over all widths at height $b$, eventually
  attained by compressing the long side.
- **Daniel’s convention.** `gridOptimalRect_iff` ties the source’s threshold to the
  proposition of Daniel’s vendored file, so the rectangle statements are about his
  $c^*(a,b)$.
- **Monotonicity is open, and it is one inequality.** Daniel’s conjecture is the
  proposition `RectMonotone` (`Conjectures.lean:219`). No theorem of the source states
  or proves it. `r1544_rectMonotone_iff` in the packet shows what it is in the source’s
  terms: `RectMonotone` holds exactly when `cStarRect a b ≤ cStarRect (a + 1) b` for all
  $a, b \ge 1$. Stabilisation for large $a$ neither proves nor refutes it.

## Daniel’s Question as He States It

The issue links lines 222 to 233 of `vendor/evand/Sqpack/Conjectures.lean` at the pin.
They read, in full:

```lean
/-- `n` open unit cubes, placed by isometries of `ℝ³`, pack disjointly in the open cube `(0, s)³`
(formal-conjectures' style, one dimension up). -/
def CubePacks (n : ℕ) (s : ℝ) : Prop :=
  ∃ e : Fin n → (EuclideanSpace ℝ (Fin 3) ≃ᵢ EuclideanSpace ℝ (Fin 3)),
    (Pairwise fun i j => Disjoint (e i '' {p | ∀ t, 0 < p t ∧ p t < 1})
      (e j '' {p | ∀ t, 0 < p t ∧ p t < 1})) ∧
    ∀ i, e i '' {p | ∀ t, 0 < p t ∧ p t < 1} ⊆ {p | ∀ t, 0 < p t ∧ p t < s}

/-- **Cubes** (question; stated here): for each `c`, `s₃(k³ − c) = k` for all large `k`.  Even
`c = 1` seems not to be in print. -/
def CubesGridOptimal : Prop :=
  ∀ c : ℕ, ∃ K : ℕ, ∀ k ≥ K, ∀ s : ℝ, CubePacks (k ^ 3 - c) s → (k : ℝ) ≤ s
```

His problem list, fetched once (40,271 bytes, SHA-256
`05d37c4a94b76fd8c2075d124f39c77b1290d0f8204f03111f8ee54ae725bafb`, last revised
2026-12-19 by its own footer), has the two as separate entries of its section 8:

> **Rectangles, one side at a time** (conjecture, all $a, b$). For an $a \times b$ grid,
> let $c^*(a, b)$ be the most squares one can remove while the grid stays optimal (no
> smaller $a' \times b'$ box).
> Is $c^*(a, b)$ nondecreasing in each of $a$ and $b$ separately?
> This is half a step of Friedman’s conjecture.
> A related, easier-looking case keeps the height fixed and lets the width grow.
> 
> **Cubes** (question, large $n$). Is $s_3(k^3 - c) = k$ for all large $k$, for each
> fixed $c$? Even $c = 1$ seems not to be in print for unit cubes in a cube.

|  | Daniel’s `CubesGridOptimal` | The source’s (a) at $d = 3$ |
| --- | --- | --- |
| a cube | the image of $(0,1)^3$ under an isometry of Euclidean 3-space, a bijection that preserves distance and need not be linear | a centre and a linear isometry |
| containment | the open cube inside the open box $(0,s)^3$ | the closed tile inside the closed box $[0,s]^3$ |
| disjointness | of the open cubes | of the open tiles |
| $s$ | any real | $x \ge 0$ in `feasibleSides` |
| what is asserted | $k \le s$ whenever $k^3 - c$ cubes pack in side $s$, for all $k \ge K(c)$ | $s_3(k^3 - c) = k$ eventually |

**The Lean theorem of the source is not Daniel’s proposition; it implies it, and that
implication is now checked.** `r1543_instances_1544.lean` holds four theorems, 81 lines,
on the three axioms:

1. `r1544_closure_openTile`: the closure of an open tile is the closed tile.
2. `r1544_daniel_tile`: each of Daniel’s open cubes is the open tile of a `UnitCube 3`.
   The isometry is affine by the Mazur–Ulam theorem of Mathlib; its linear part is the
   orientation and the image of $(\tfrac12,\tfrac12,\tfrac12)$ is the centre.
3. `r1544_cubePacks_packing`: `CubePacks n s` gives a `Packing 3 (Fin n) s`. An open
   cube inside the open box has its closure inside the closed box.
4. `r1544_cubesGridOptimal : CubesGridOptimal`, from `minimumSide_pow_sub_eventually` at
   $d = 3$, with $K = \max(K_0, c + 1)$ so that at least one cube is present and the
   side is therefore nonnegative.

That is the issue’s sentence “his open-cube formulation is equivalent because taking
closures preserves disjoint interiors”, in the direction the answer needs.
The other direction, that a packing in the source’s model gives one of Daniel’s in any
larger open box, is not needed for his proposition, which asserts only the lower bound,
and I did not derive it.

## Bearing on the Record

- **Q-026** asks two things in one row: “Is rectangle deficiency $c^*(a, b)$
  nondecreasing in $a$ and $b$ separately?
  Does $s_3(k^3 - c) = k$ hold for large $k$?” Lean answers the second, for every fixed
  $c$ and every dimension $d \ge 2$, and not the first.
  Daniel’s list has them as separate entries, as the issue says.
  Whether the row is split is [the owner’s](#questions-for-the-owner).
- **The row’s `current_state`** lists what “unreviewed external commits by Karakuş
  report” at `79e7a2e`: $s_d(k^d - 1) = k$, $W_d(x) \ge C_d W_2(x)$ and
  $c_d^*(k) \ge 1 + \lfloor a_d c_2^*(k)\rfloor$ among them.
  At `da42491` those three are `minimumSide_pow_sub_one`, `minimumWaste_transfer` and
  `cStar_transfer`, built, replayed and read here.
  The row does not mention the fixed-deletion theorem, which was in the same file at
  `79e7a2e` already; `HypercubePacking.lean` was last changed in `f87a048`, authored
  2026-12-13T00:05:34+03:00, and `OneDeletion.lean` in `04a7ec6` of 10 December.
- **A-014** on `main` is the planar input of the growth statement:
  $c^*(k) \ge c\,k^{3/8}$ for large $k$, with `lean_ref`
  `SquarePacking.Deficiency.cStar_three_eighths`, review-audited at another pin.
  `HypercubePacking.cStar_three_eighths` is that theorem carried through
  `cStar_transfer`, and at $d = 2$ the fixed-deletion theorem is a consequence of A-014
  alone.
- **The same row** notes that T-427 gives $c^*(a,b) \ge 6$ only under a
  strict-both-sides definition and that “Daniel’s GridOptimalRect also excludes boxes
  with one side equal and the other strictly smaller”.
  The rectangle theorems of this issue use Daniel’s convention itself, by
  `gridOptimalRect_iff`.
- The row says cubes and hypercubes are “outside this 2D repository’s verification
  scope”. This slice built and read them all the same; what that means for the register
  is the owner’s.

## Findings

None is an error in a Lean statement.

**F1. The source has no theorem for Daniel’s proposition.** The issue says $d = 3$
“answers Daniel’s cube question” and argues the equivalence of the formulations in
prose. A search of the tree finds `CubesGridOptimal` and `CubePacks` only in Daniel’s
vendored file (`vendor/evand/Sqpack/Conjectures.lean:224`, `:232`). The claim is true:
`r1544_cubesGridOptimal` proves the proposition from the source’s theorem.
Until the source carries such a theorem, a record that says the question is answered
rests on this packet’s derivation for the last step.

**F2. The manuscript’s Corollary 15 is conditional; the Lean theorem is not.** The issue
cites “Theorem 2 and Corollary 15” of *From square packing to hypercube packing*. By the
manuscript’s shared counter these are “Wasted-volume transfer” and “Transfer of growth”,
and the latter reads: “If $c_2^*(k) \to \infty$, then for every fixed $d \ge 2$ and
every fixed integer $j \ge 0$, $s_d(k^d - j) = k$ for all sufficiently large $k$.” The
manuscript does not prove the hypothesis.
Lean does, in `Deficiency.cStar_three_eighths`, and that is why the closure of the
fixed-deletion theorem holds 566 `WastedSpace` modules.
A reader of the manuscript alone has a conditional statement; the unconditional one is
Lean’s.

**F3. The cube theorems predate this pin.** The 34 `HypercubePacking` modules of the
closure are unchanged since `098ae00`. The earlier review built and replayed them
without reading them.
Nothing follows for their truth; it dates them.

**F4. Orientations are $O(d)$.** `UnitCube.orientation` (`Basic.lean:33`) is any linear
isometry, reflections included.
For cubes that is the same family of tiles as rotations alone.
It would matter for a tile without mirror symmetry, which this library does not pack.

## What Did Not Go to Plan

- **Three errors in the first compile of my instance file**: a name that needed its
  namespace, twice, and a rewrite that needed the goal unfolded first.
  Each was in my text and not in the source; the receipt is the run that exits 0.
- **The bridge to Daniel’s proposition was first checked against placeholders**, while
  the build was still running, and then against the built library.
  Only the second run is a receipt.

The container’s limit and the three import lists are described in the
[review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#what-did-not-go-to-plan).

## What Remains for Later Slices

- **The manuscript’s proofs**, 588 lines of LaTeX: the strip measure in dimension $d$,
  the square-extraction and gap lemmas, the compactness step.
  Lean checked the formal versions; nobody here read either.
- **A second reading of the definitions**, by a reader who is not this one, and of the
  81-line bridge.
- **The certificate-dependent results**, which this issue does not claim: the explicit
  cubic coefficient behind `Dichotomy.Covered`, `lake exe checkTwoFace` and
  `checkSixFace`, and the results the record lists at `79e7a2e` and `a0a6adb`.
- **The rectangle paper.** `papers/sharp-grid-deficiency-in-rectangles.tex` was added at
  this pin. The issue does not cite it and I did not read it; the rectangle library has
  89 new guards, all passing, and statements beyond the two the issue links.
- **The source’s CI run** 53142014397, which this session’s network does not serve.

Two claims of the issue have no Lean statement in the source: (b), which the packet
supplies, and (h), which is a statement that something is open.

## Cost

The build and the whole-library replay served the three issues at once.
Their cost is stated once, in the packet’s
[README](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md#cost):
about 16,500 s of CPU, which is 4.6 hours, for the three reviews together.
Divided equally, this issue’s share is about 5,500 s, 1.5 CPU-hours.
The closures of this issue are the largest of the three: their 783 modules replayed in
1,668 s. This repository’s own validation is not counted.
The budget for the lane was 14 CPU-hours for the three issues and the cap is 40 per
item.

## Questions for the Owner

This lane decides none of them.

1. **Is Q-026 split?** The issue asks for two entries, “as in §8 of Evan Daniel’s
   problem list”, and the list does have two.
   One half is answered in Lean and the other is open.
   The split, the numbering and the wording are the owner’s.
2. **Is the cube question recorded as answered, and on what?** The source proves
   $s_d(k^d - c) = k$ eventually in its own model.
   Daniel’s proposition follows by the derivation in this packet (F1), which the source
   does not contain. Is that enough, or is the author asked to add the theorem first?
3. **Is a higher-dimensional result registered here, or linked?** The row calls cubes
   “outside this 2D repository’s verification scope”, and the issue asks only that the
   entry “link the following proof as an external Lean formalization”.
   This slice built it and read its statements.
   Does that change what the entry says, and does the planar specialisation at $d = 2$,
   $s(k^2 - j) = k$ eventually, bear on any planar row?
4. **What rung does a replayed Lean proof earn here?** The build, the guards, the axiom
   sweep and the replay are in the packet for `da42491`. The definitions were read by
   one AI reviewer.
   [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds) asks
   for a retained build receipt, an axiom receipt and an audit of statement fidelity; is
   this packet with this review that record, and is a second definition reading owed
   first?
5. **Is rectangle stabilisation recorded?** It is a theorem about Daniel’s $c^*(a,b)$
   and a step toward the “easier-looking case” his list names.
   The monotonicity half of Q-026 stays open either way.
6. **Does the manuscript need its own review**, given F2?
7. **Credit and disclosure.** The issue asks: “Please credit Hakan Karakuş.
   I used ChatGPT and Codex in developing the arguments and formalizing them in Lean.”
   The manuscript says ChatGPT “assisted in developing and explaining the mathematical
   arguments” and Codex “assisted with the Lean formalization and preparation of the
   manuscript”. How are these recorded?
8. **Is the source retained**, and who answers the author?
   The issue had no comment when it was read, and this lane posted nothing.

## Questions for the Author

1. Would you add a theorem that proves `UnitSquarePacking.Conjectures.CubesGridOptimal`?
   `r1544_cubesGridOptimal` in the packet is one way, and you are welcome to it.
2. Should the manuscript’s Corollary 15 cite the planar theorem that discharges its
   hypothesis, so that the paper states what Lean proves?
3. Is a value for $a_d$, or for $K(3, c)$ at small $c$, within reach?
4. Was run 53142014397 at `da42491` exactly?

## What I Ran

The runs shared with the other two issues, the setup, the build, the source’s checks and
the replay, are listed in the
[review of #1543](review-2027-01-01-karakus-1543-rectangle-waste-lean.md#what-i-ran).
Those of this issue:

| Run | Printed | CPU |
| --- | --- | ---: |
| `r1543_axioms.lean`, the 38 names of this issue | 38 of 38 on the three axioms | with the 83 |
| `r1543_statements.lean`, the hypercube and rectangle statements and definitions | exit 0 | with the 135 |
| `r1543_instances_1544.lean` | exit 0; 13 examples and 6 theorems; `r1544_cubesGridOptimal` on the three axioms | 6 s |
| `r1543_scan.py` on the three closures of this issue | 10 local notation lines in the hypercube closure, 0 elsewhere | seconds |
| one fetch of Daniel’s problem list | HTTP 200, 40,271 bytes | none |

## Reproduction

The packet’s
[README](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md)
gives the commands in order, from a clone of the source at `da42491`, what each printed,
and what a container with a higher mapping limit can skip.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
