# Poojan Vachharajani’s Lean 4 Proof of $s(k^2 - 6) = k$ for Every $k \ge 11$ (#1306): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1306](https://github.com/jlevy/squares/issues/1306), a registration request titled
`s(k^2-6)=k for all k >= 11: registration request`, filed 2026-12-16T18:40:03Z by Poojan
Vachharajani (`pj-mathematician`), with two comments when read.
It asks to register a Lean 4 proof of
`SqPack.isOptimal_sq_sub_six_from_eleven : 11 ≤ k → IsOptimal (k^2 - 6) k`: for every
integer $k \ge 11$, $k^2 - 6$ unit squares fit in a square of side $k$ and in no smaller
one.

| Pinned object | Identity |
| --- | --- |
| Repository | [pj-mathematician/square-packing-proofs@55900d3b](https://github.com/pj-mathematician/square-packing-proofs/tree/55900d3b29caf27c2defa5cdec1f3649547b29ac/k2minus6), commit `55900d3b29caf27c2defa5cdec1f3649547b29ac`, tree `0b6dd828d086090bd1b85d7f29435ac1abea949e`, authored 2026-12-16T18:22:27Z, Apache-2.0 |
| Folder `k2minus6/` | tree `23aa8481360a822e1b23286fd749d2396a76e096`, 133,889 files |
| Lake project `k2minus6/lean/SqPack` | tree `3ab048755cd3c354b2c2d313ed6adf066ba5539e`; 133,858 `.lean` files, 6,267,590,280 bytes, 55,859,931 lines |
| Release tag `v1.1.0` | annotated tag object `a92627fa3dd2a3c6a6afeab62c2b688e69be60f9`, which resolves to the commit above |
| Source manifest `k2minus6/SHA256SUMS` | SHA-256 `927ce7a82b777643009a5241f81d8c5d5b7d4b200cdca4fde9b6e9744a7453e7`; 133,861 lines, every one equal to the Git blob at the pin |
| Toolchain | Lean 4.36.0 (commit `611c117bfaf7`), Mathlib at `fc4f59e577fe` |
| Zenodo record `10.5281/zenodo.25303260` | not read: `zenodo.org` refused this session (F8) |

**Reviewed at:** `main` at `742df2e235` and, after the triage of this issue merged, at
`7474872a0f`. The branch was merged with `main` at `d4357a9089` before it was pushed;
that merge brought the intake record of a later issue, #1309, which is quoted under
[Stated Provenance](#stated-provenance) and not reviewed here.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1306` (bead `think-tivd`). The issue says the Lean
development was written with Anthropic Claude Fable 5.2 as prover and lead and OpenAI
GPT-6.2 Astra as reviewer and second prover, so **the reviewer and the lead producer are
of the same system family** (F9). The lane froze its plan and controls (`9a8d45ec15`),
then its own Lean statement of the claim and its register checker (`2b8a4553c2`), then
its findings (`4560cb9f4c`), before writing this document.
Programs, digests and receipts are in
[`packing/resources/web/vachharajani-1306-review-2026-12-16/`](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.

## Summary for the Author

**Verdict: no defect found in anything read or checked here.
The statement, the upper bound, the counting step and the family’s mass budget are
replayed here in two kernels.
The passage from fixed boards to every $k$ is replayed in part, and the finite
certificates that carry the lower bound are not replayed and cannot be inside this
project’s compute cap.** Thank you for a release that pins its commit, ships a manifest
that matches to the last file, and says in its README how large the build is.

- **The statement is the right one, and that is decided in Lean.** Before your source
  was opened this review wrote its own Lean statement of $s(k^2 - 6) = k$ over Mathlib
  alone. After reading `Basic.lean` it proved, against your definitions, that your
  `Packable` and `IsOptimal` are equivalent to its own, so your theorem implies the
  claim in the blind wording.
  Both kernels accept the proof.
- **The trust base is as you say, by reading.** A word search of all 133,861 files, with
  comments left in, finds no `sorry`, `axiom`, `native_decide`, `implemented_by`,
  `extern`, `unsafe`, `macro`, `elab`, `syntax`, notation or `#eval`. The lakefile is a
  plain Mathlib-dependent library.
  Every certificate is Lean source closed by `decide +kernel`.
- **The upper bound is replayed here for every $k$**, in Lean’s kernel and in `nanoda`.
- **The counting step and the budget of the family are replayed here in both kernels.**
  This review’s own file proves the theorem for every $k \ge 11$ from the four cells
  `IsOptimal 115 11`, `138 12`, `163 13` and `190 14` and one hypothesis for the family:
  that your weight on the board of side $k$ pays every closed unit square in it.
  So the dilation, the corner pads, the total of the weight and the identity that keeps
  the margin the same at every $k$ stand here without your build record.
- **The passage from fixed boards to every $k$ is replayed in part.** Of the 250 modules
  under `R35Spine`, 225 were built here.
  Three small hand-written modules passed this lane’s 7 GiB memory limit and were
  stopped (`R26CornerAtoms`, `R26CornerFloor`, `R31ThinVertex`), so the theorem that
  joins them, `isOptimal_sq_sub_six_large_of_three`, was read and not type-checked.
  One of the three splits into 75 kernel decisions of 3.4 GB with no change of
  statement, and builds that way ([The Replay](#the-replay)).
- **The certificates are not replayed.** They are 133,000 generated modules and 9.4
  million kernel decisions.
  Five were built here as samples; from their rates a full build is of the order of
  1,700 CPU-hours on this machine.
  For them the formal claim rests on your build record, and that record is a join of 83
  bundles of compiled output, not one build (F1).
- **Two statements of the issue do not match the folder.** “Build cost: ~11 CPU-hours”
  is not the cost of checking the theorem, which your README puts at days of CPU and
  hundreds of gigabytes (F2). “Full per-module exit codes” are not in `receipts/`; three
  exit codes are (F3).

## Claims by Status

*Replayed here* means formally proved in Lean and type-checked on this lane’s machine
from the pinned source.
*Per the author’s record* means formally proved by the author’s account (`receipts/`)
and audited here by reading.
*Recomputed* means decided by this lane’s own code.
*Read* means read and checked by no program.
*Asserted* means stated and checked by nobody here.

| Claim of issue #1306 | Status | Result |
| --- | --- | --- |
| The Lean statement is this project’s $s(k^2 - 6) = k$ | replayed here, in two kernels | `isOptimal_iff_refOptimal` and `r1306_bridge` type-check: the source’s predicate is equivalent to a reference written blind |
| Upper bound: $k^2 - 6$ squares fit at side $k$ | replayed here, in two kernels | `r1306_upper` type-checks for every $k$, from the source’s `packable_grid` |
| The counting step: a weight with every closed tile at least 1 and total below $n$ gives $s(n) \ge k$ | replayed here, in two kernels | `isOptimal_of_measure_cover` type-checks; 36,756 declarations in the second kernel |
| The family’s weight totals $(k^2 - 6)$ thresholds less a fixed margin, for every $k \ge 15$ | replayed here, in two kernels; recomputed | `Periodic.budget_exact` type-checks; the margin is 765,430,769,744 at every `extra` from 0 to 100,000 |
| Lower bound for every $k \ge 15$, given that the weight pays every tile of the board of side $k$ | replayed here, in two kernels | `r1306_large` type-checks, from the source’s `Periodic.optimal_of_wall_corner` |
| That the weight pays every tile at every $k$, given three closed facts about fixed boards | replayed in part; otherwise read | 225 of the 250 modules under `R35Spine` built; `isOptimal_sq_sub_six_large_of_three` itself not type-checked here |
| The three facts: `Near16`, `ThinAtlas.Coarse.Family`, `Crop.WallRoots` | per the author’s record | 116,187 modules, 2.20 million kernel decisions; one module built here as a sample |
| Lower bound at $k = 11, 12, 13, 14$ ($n = 115, 138, 163, 190$) | per the author’s record | 17,381 further modules, 7.22 million kernel decisions; four built here as samples; for 190 the join `Border14.optimal_of_border` type-checks here |
| The whole theorem for $k \ge 11$, given the family’s hypothesis and the four cells | replayed here, in two kernels | `r1306_conditional` and `r1306_claim` type-check; 37,024 declarations in the second kernel |
| Axioms `propext`, `Classical.choice`, `Quot.sound` only | replayed here for everything built; per the author’s record for the theorem | every report here agrees; the author’s receipt has 140 report lines, all standard |
| No `sorry`, no axiom of the project’s own, no `native_decide` in 133,858 files | recomputed | word search over all 133,861 files of the manifest, comments included: four lines, all comments |
| 133,858 modules, Lean 4.36.0, Mathlib pinned | recomputed | 133,858 `.lean` files; the theorem’s closure is 133,568 of them, none missing |
| “Full Lake build completed with 0 errors” | per the author’s record, and not as one build | 83 bundles of compiled output joined, two end builds of 46 s and 225 s (F1) |
| “Full per-module exit codes” in `receipts/` | read; not found | `EXITS.txt` has three lines (F3) |
| “Build cost: ~11 CPU-hours” | read; contradicted by the folder | the README gives 10.7 hours on 192 cores for one part of 83 (F2) |
| Seven open cases settled within $n \le 324$, and 190 held as T-421 | recomputed | 115, 138, 163, 219, 250, 283 and 318 are open on `main`, each with verified upper bound $k$; 190 is proved |
| Independent internal review by a second prover | read | `receipts/ASTRA_REVIEW_R41.md` is in the folder; not evaluated |

## Scope and Order of Work

The lane ran the blind protocol of
[result-import.md, Stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

1. **Plan and controls frozen** from the issue text alone:
   [`plan.md`](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/programs/plan.md)
   states eight hypotheses and eight subject controls.
2. **This lane’s programs frozen** before the source was cloned: a Lean file stating the
   claim over Mathlib alone, and a checker that reads this repository’s case files for
   every count from $k^2 - 6$ to $k^2$. The import-closure and escape-token audit of the
   [review of #1293](review-2026-12-16-bystrov-1293-s18-lean.md) was reused by digest.
3. **Custody.** The repository was cloned without checkout and read as Git blobs.
4. **Reading**: the lakefile, the manifest, the toolchain file and every build script
   first, then the definitions, then the chain of theorems from the top down.
5. **Controls and a partial replay**, under the limits of [The Replay](#the-replay).
6. **Findings frozen**, then the reviews of
   [#1261](review-2026-12-15-vachharajani-1261-s190-lean.md) and
   [#1290](review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md) were read
   for [the comparison](#comparison-with-earlier-reviews).

The findings were frozen while the replay was still running.
What it reached is frozen separately as `frozen/replay-addendum.txt` (`67655ae9fb`),
after the two reviews had been read; the frozen findings depend on none of it.
The addendum also records two notes that are not in the frozen findings (A1 and A2 under
[Findings](#findings)).

Disclosed in the plan: while looking for the register’s layout the lane printed the
first forty lines of the `T-421` entry, the same author’s $s(190) = 14$, and so had seen
that it is a weighted-area argument with a centre dilation, checked clean-room in C++,
with no Lean build replayed.

## The Statement

Read from `SqPack/Basic.lean` (SHA-256 `57f3d149…`, the file the
[review of #1261](review-2026-12-15-vachharajani-1261-s190-lean.md) read, byte for byte)
and `SqPack/R38CanonicalEleven.lean`:

```lean
abbrev Plane := Fin 2 → ℝ
structure USq where x : ℝ; y : ℝ; angle : ℝ
def USq.closedSet (s : USq) : Set Plane := {p | |s.u p| ≤ 1/2 ∧ |s.v p| ≤ 1/2}
def USq.openSet   (s : USq) : Set Plane := {p | |s.u p| < 1/2 ∧ |s.v p| < 1/2}
def box (L : ℝ) : Set Plane := {p | ∀ i, 0 ≤ p i ∧ p i ≤ L}
def IsPacking {n : ℕ} (L : ℝ) (s : Fin n → USq) : Prop :=
  (∀ i, (s i).closedSet ⊆ box L) ∧ ∀ i j, i ≠ j → Disjoint (s i).openSet (s j).openSet
def Packable (n : ℕ) (L : ℝ) : Prop := ∃ s : Fin n → USq, IsPacking L s
def IsOptimal (n : ℕ) (L : ℝ) : Prop := Packable n L ∧ ∀ L' : ℝ, Packable n L' → L ≤ L'

theorem isOptimal_sq_sub_six_from_eleven {size : ℕ} (lower : 11 ≤ size) :
    IsOptimal (size ^ 2 - 6) (size : ℝ)
```

Here `u p = (p 0 - x) cos angle + (p 1 - y) sin angle` and
`v p = -(p 0 - x) sin angle + (p 1 - y) cos angle`. Each point of the plan’s list:

- **The tile** is the full closed unit square in a frame turned by any real angle
  through `Real.cos` and `Real.sin`. No pose is missed and none is added; there is no
  restriction to axis-parallel squares.
- **Independence.** Centre and angle are fields of `USq`, one value per index.
- **Closed and open.** Containment is of the closed tile in the closed $[0, L]^2$, both
  coordinates. Disjointness is of the open tiles, so contact is allowed and the grid is
  admissible.
- **Indices.** Only `i ≠ j` are compared, over `Fin (size ^ 2 - 6)`.
- **Subtraction.** `size ^ 2 - 6` is truncated subtraction in ℕ. For `size ≥ 11` it is
  true subtraction; it truncates only for `size ≤ 2`, and no lemma of the chain is
  stated below `size = 7`.
- **Vacuity.** `L'` ranges over every real with no side hypothesis.
  The second half says every side that admits a packing is at least `size`, and the
  first half says `size` admits one: a minimum, attained.
- **Shadowing.** No file of the project declares a notation, an infix, a macro, a syntax
  or an elaborator. The 56 lines matching `instance` or `deriving` were all read: each is
  a `Decidable`, `DecidableEq` or `Repr` instance for a type the project defines.
  `Basic.lean` imports Mathlib and nothing else.

**Lean decides this as well.**
[`R1306Reference.lean`](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/programs/R1306Reference.lean),
frozen before the clone, states the claim in this lane’s words: tiles are images of
$\lvert u \rvert, \lvert v \rvert \le 1/2$ under a rotation and a translation of
$\mathbb R \times \mathbb R$, `Fits n L` asks for $n$ of them in $[0, L]^2$ with
pairwise disjoint open cores, and `RefOptimal n L` says `Fits n L` and that every side
that fits is at least `L`.
[`R1306Bridge.lean`](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/programs/R1306Bridge.lean),
written after reading, imports the source’s `Basic.lean` alone and proves:

```lean
theorem packable_iff_fits (n : ℕ) (L : ℝ) : SqPack.Packable n L ↔ Fits n L
theorem isOptimal_iff_refOptimal (n : ℕ) (L : ℝ) : SqPack.IsOptimal n L ↔ RefOptimal n L
theorem r1306_bridge (h : ∀ k : ℕ, 11 ≤ k → SqPack.IsOptimal (k ^ 2 - 6) (k : ℝ)) : Claim
```

All three type-check here with the three standard axioms, and `nanoda_bin` accepts the
export (13,718 declarations).

One limit remains. The hypothesis of `r1306_bridge` is this lane’s transcription of the
theorem’s type. That the theorem as compiled by the author has that type rests on the
source text and the shadowing search, because this lane did not compile
`R38CanonicalEleven`.

## The Trust Base

- **The build is plain.** `lakefile.toml` has three `lean_lib` entries (`SqPack` and the
  two vendored libraries) and one `require`, Mathlib at a commit.
  There is no script, no `extern_lib`, no FFI, no custom target or facet.
  The options are `pp.unicode.fun`, `relaxedAutoImplicit = false`, a linter set and
  `maxSynthPendingDepth = 3`.
- **The closure.** `SqPack.R38CanonicalEleven` imports 133,568 project modules, 6.26 GB,
  none missing; its external roots are `Mathlib`, `Init` and `Std`. One vendored module
  is in it, `SquarePackingArchive.Geometry`, a file of definitions; no module of the
  vendored `SquarePacking` library is (F5).
- **Escape tokens.** A word search with `git grep` over all 133,861 files, comments left
  in, for `sorry`, `sorryAx`, `admit`, `axiom`, `native_decide`, `ofReduceBool`,
  `reduceBool`, `ofReduceNat`, `trustCompiler`, `implemented_by`, `extern`, `unsafe`,
  `opaque`, `csimp`, `skipKernelTC`, `run_cmd`, `run_elab`, `run_meta`, `initialize`,
  `elab`, `elab_rules`, `macro`, `macro_rules`, `syntax`, `declare_syntax_cat`,
  `notation`, the infix family, `unseal`, `bv_decide`, `partial`, `unsafeCast`,
  `lcProof`, `addDecl`, `evalDecide`, `IO` and `dbg_trace` finds four lines.
  One is `sorryAx` in a comment about an old failed build; three are the English word
  “partial” in doc comments of a vendored library.
  A second search for `+native`, `native := true`, `#eval`, `#exit`, `meta`,
  `reduceNat`, `evalExpr` and the guillemet finds nothing in any Lean file.
  No file imports `Lean`.
- **The frozen audit**, which strips comments and counts tokens module by module, gives
  zero for every escape token over the 353 modules this lane set out to build.
  Its run over the whole closure was stopped at this lane’s 30-minute limit, undecided;
  the two word searches cover every file and are the stricter reading.
- **Options and attributes.** `set_option` sets `maxHeartbeats`, `maxRecDepth`, two
  profiler keys, `Elab.async` and linter keys, and no `debug` key.
  The only attributes are `@[simp]` and, in a vendored library outside the closure,
  `@[expose]`.
- **`decide +kernel`** occurs 9,421,692 times in the closure, in 127,967 modules.
  It asks the kernel to evaluate a `Decidable` instance to `true` by reduction and
  trusts no compiled code.
  The kernel’s built-in arithmetic on natural-number literals is trusted, as in any Lean
  proof.
- **No external certificate.** Nothing is read from a file at elaboration time.
  A certificate is a `noncomputable def` of data and a theorem that a Boolean checker
  returns `true` on it, with a soundness lemma for the checker in the closure.
  The generators are therefore outside the trust base.
- **The author’s axiom receipt** has 140 report lines over 138 names, each
  `[propext, Classical.choice, Quot.sound]`. It is not replayed here for the top
  theorem.

## The Proof, Link by Link

**One step turns a weight into the theorem.** `isOptimal_of_measure_cover` in
`MeasureCover.lean`: if a measure gives every closed unit square inside `box size` mass
at least 1, and `box size` mass below `count`, and `count ≤ size * size`, then
`IsOptimal count size`. Its proof takes a packing at a smaller side, moves each centre
$c$ to $(\text{size}/\text{side})\,c$ and keeps the angles.
The closed tiles become pairwise disjoint and stay in the box, so they would collect
more than the total.
The upper bound is `packable_grid`.

**The family is not an induction on $k$.** The top theorem splits on `size` with
`omega`:

| $k$ | Route | Declaration |
| --- | --- | --- |
| 11, 12 | two boards of their own, thresholds $10^9$, totals 114,999,612,260 and 137,949,368,268 | `T2.R6Exact11.isOptimal_115_11`, `T2.R6Exact12.isOptimal_138_12` |
| 13 | the corner fact `Near16` and a seam | `Seam13.canonical163_of_near` |
| 14 | `Near16`, border roots and border cells, on the weight of the author’s $s(190)$ release | `Border14.optimal_of_border` |
| every $k \ge 15$ | one argument with `extra = size - 15` a free natural number | `isOptimal_sq_sub_six_large_of_three` |

**The family $k \ge 15$** (`R26Periodic.lean`, `R27TwoFloors.lean`,
`R27SingleWall.lean`, `R35Spine.lean`). The weight on the board of side `extra + 15` is
the line table of the side-14 board with one period repeated `extra + 1` more times in
each coordinate, area of density 1 on $[5.8, k - 5.8]^2$, and four corner pads of side
7.42. A unit square reaches less than 0.71 from its centre in each coordinate, so it is
of one of three kinds:

- **near a corner**, where the board agrees with the fixed board of side 14 and
  `Seam13.Near16` bounds what it collects;
- **near one wall and far from the corners**, where an integer shift along the wall
  (`WallWindow.from_one_wall`, `finite_phase`, `canonical_window`) moves it into a
  window of the reference board of side 16, and `ThinAtlas.Coarse.Family` (thin angles)
  and `Crop.WallRoots` (thick angles, $10 \times 61 \times 4$ root boxes) bound what it
  collects there;
- **away from the walls**, where it sees area only.

The board’s symmetries fold every tile into one corner first (`Mirrors`). None of the
three facts mentions $k$: they are closed statements about boards of side 14 and 16, and
`size = extra + 15` is discharged by `omega`.

**Why one budget serves every $k$.** `Periodic.budget_exact` states, for every `extra`,

$$
\text{total}(\text{extra}) + 765{,}430{,}769{,}744 = \bigl((\text{extra} + 15)^2 - 6\bigr)
\cdot \text{unit}, \qquad \text{unit} = 2500 \cdot 29{,}000{,}002{,}910 .
$$

The threshold is $29{,}000{,}002{,}910 / 29$ line units, chosen so that one more unit of
side costs exactly what one more row of the count pays: $23{,}200{,}002{,}328 = 23.2
\cdot 29{,}000{,}002{,}910 / 29$. The margin is therefore the same at every $k$, about
0.0106 of one tile. This review recomputed the identity from the constants for `extra`
from 0 to 100,000 (`r1306_budget.py`).

**Where 11 enters.** Nothing in the argument selects 11; it is where the proved cells
stop. The same file states `isOptimal_sq_sub_six_of_four_cells` for $k \ge 7$ with
`IsOptimal 43 7`, `58 8`, `75 9` and `94 10` as hypotheses, and the source says they are
not proved.

**Where the weight is.** By this lane’s count of the closure:

| Part | Modules | Lean text | Kernel decisions |
| --- | ---: | ---: | ---: |
| Definitions and the counting step | 6 | 43 KB | 0 |
| The reduction for $k \ge 15$ (`R35Spine` and below) | 250 | 0.9 MB | 160 |
| `Near16`, the corner of the side-14 board | 71,637 | 1.83 GB | 1,717,940 |
| `ThinAtlas.Coarse.Family` | 4,596 | 66 MB | 117,437 |
| `Crop.WallRoots` | 39,949 | 257 MB | 366,347 |
| The whole family $k \ge 15$ | 116,187 | 2.15 GB | 2,201,838 |
| $n = 163$ and $n = 190$, beyond the family | 11,005 | 289 MB | 293,808 |
| $n = 115$ and $n = 138$ | 6,448 | 3.82 GB | 6,926,061 |
| The theorem | 133,568 | 6.26 GB | 9,421,692 |

Parts share modules, so the rows do not add.
The two smallest cases hold 61% of the text and 74% of the kernel decisions.

**Where the mathematics comes from**, as the source states it: the weighted-area
argument of the author’s $s(190)$ release.
At the pin the README names Nagamochi (2005), $s(k^2 - 1) = s(k^2 - 2) = k$, as the
closest earlier general result; the issue names Evan Daniel’s $k^2 - 3$ and $k^2 - 4$
(T-064, T-081) and Khalili and Gharabaghi’s $k^2 - 5$ (T-298).

## The Author’s Build Record

The folder’s README says the tree was not built on one machine: “We built it as 83
separately verified parts on such machines, each part’s compiled output pinned by hash,
and joined them on one machine with 500 GB of disk”, and “the 190 tree alone took 10.7
hours on one 192-core, 768 GB machine”.
The receipts agree with that account:

- `PARENTS.json` lists 83 bundles, each with a label, a SHA-256 pin and a file count;
- `tools/release_run.sh` and `tools/join_install.py`, read and not run, install the
  bundles’ compiled output and then build the two ends;
- `EXITS.txt` has three lines, `t2end build rc=0`, `v11release build rc=0` and
  `audit rc=0`, and `stages.txt` times the two builds at 46 and 225 seconds.

Lean does not re-check an imported `.olean` file.
The final job’s axiom report for the top theorem is therefore sound if each of the 83
part builds succeeded and each bundle is that build’s output.
The receipts state this by hash.
They do not show it: no log of a part build is in the repository (F4).

## What This Review Decided With Its Own Programs

- **The statement**, in Lean, against a reference written blind
  ([The Statement](#the-statement)).
- **The upper bound**, in Lean, for every $k$, in the source’s wording and in the
  reference’s (`R1306Upper.lean`).
- **The theorem for every $k \ge 11$ from the family’s hypothesis and four cells**, in
  Lean, cut at the highest point this lane could build ([The Replay](#the-replay)).
- **The closure.** A one-pass reader of import lines over Git blobs (`r1306_graph.py`)
  gives 133,568 modules, the sizes in the table above and the external roots.
- **The manifest.** All 133,861 lines of `SHA256SUMS` match the Git blobs at the pin,
  and every module of the closure is listed (`r1306_manifest.py`).
- **The budget** of the family, recomputed from its constants (`r1306_budget.py`).
- **The record.** `r1306_register.py` reads the case files for every count from
  $k^2 - 6$ to $k^2$, $k = 11$ to 18, and finds no bound that contradicts the theorem.

None of these decides a certificate.
The finite checks of the source were not re-implemented here.

## Controls

Five synthetic self-tests ran first and pass (`out/selftest.json`): the audit counts
each escape token in code position, counts none inside comments and strings, and names a
missing module; the register checker refuses a case directory holding an upper bound
below $k$ and accepts one that does not.

| Control | What it tests | Result |
| --- | --- | --- |
| K1 | natural subtraction | `k1_sub_true` and `k1_truncates_iff` type-check: for $k \ge 11$, $k^2 - 6 + 6 = k^2$, and $k^2 - 6 = 0$ exactly when $k \le 2$ |
| K2 | the reference bridge | type-checks in two kernels |
| K3 | the predicate is neither empty nor trivial | five theorems type-check against the source’s definitions: one square fits at side 1; two squares at one pose are no packing at any side; a second side cannot also be optimal; two squares do not fit at side 1; two squares in edge contact fit at side 2 |
| K4 | a wrong statement is refused | the statement offered for `IsOptimal (k^2 - 7) k` and for `IsOptimal (k^2 - 6) (k - 1)` is refused with a type mismatch each time |
| K5 | the axiom report is live | this setup prints `sorryAx` for a theorem proved by `sorry` and the axiom’s name for one proved from a declared axiom |
| K6 | the record does not contradict the theorem | accepted, [below](#comparison-with-the-record-on-main) |
| K7 | the manifest | 133,861 of 133,861 match |
| K8 | the step to all $k$ at its first $k$ | by reading: `isOptimal_sq_sub_six_large_of_three` takes `15 ≤ size` and three closed facts and nothing else, and `size = extra + 15` is discharged by `omega`. In Lean only as far as built: `r1306_large` takes `15 ≤ k` and the weight’s floors at every `extra` |

K4 was planned for the theorem’s proof term and was run on the statement taken as a
hypothesis, because the top module was not built.
It shows only that this lane’s transcription of the type is not also a proof of the two
neighbouring statements.

## The Replay

**What was reachable.** The toolchain `leanprover/lean4:v4.36.0` of an earlier lane was
reused; `lean --version` prints commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, the
pinned one, on Linux x86-64. Mathlib’s build cache came through the session’s proxy with
no workaround and no credential.

**How it ran.** Every step ran under `env -i` with `PATH`, `HOME` and
`LEAN_NUM_THREADS`, and under `unshare -n` once the cache was in place.
No script of the source was run.
Modules were written to the build directory from Git blobs, each checked against its
digest.
The machine has 16 GB shared with other lanes, so builds ran one module at a time
under a guard that stops Lean when its anonymous memory passes 7 GiB.

**A full replay was not attempted.** It cannot be made inside the cap of 40 CPU-hours
([what it would cost](#what-a-full-build-would-cost-here)).

**What was built.** 346 modules of the project have compiled output here, 314 of them in
the theorem’s closure of 133,568. They hold 2,209 of its 9,421,692 kernel decisions.
`out/replay/replay-summary.json` lists each with the digest of its source and of its
`.olean`.

| Part of the proof | Built here | What type-checks here |
| --- | ---: | --- |
| Definitions and the counting step (`MeasureCover`) | 6 of 6 | `packable_grid`, `isOptimal_of_measure_cover` |
| The family’s weight and budget (`R26Periodic`) | 22 of 22 | `budget_exact`, `optimal_of_wall_corner` |
| The 122 upright stencil modules (`R28StencilAll`) | 147 of 147 | `Upright.stencils`, a finite fact of the wall argument, on `propext` and `Quot.sound` alone |
| The corner statement and its fold (`W16Corners163`) | 62 of 62 | the definition of `Near16` and the lemmas that use it |
| The join for $n = 190$ (`R36Border190`) | 71 of 71 | `Border14.optimal_of_border`: `IsOptimal 190 14` from the corner fact, border roots and border cells |
| The reduction for $k \ge 15$ (`R35Spine`) | 225 of 250 | not `isOptimal_sq_sub_six_large_of_three` |
| Generated certificate modules | 5 of about 133,000 | three certificate modules and two data modules, as samples |

**What stopped.** Three modules of the reduction passed the memory guard.
Each is a small hand-written file.

| Module | Size | Where it was stopped |
| --- | ---: | --- |
| `R26CornerAtoms` | 1,770 bytes | 8.06 GB within about a minute, inside one kernel decision over 75 rows |
| `R31ThinVertex` | 7,274 bytes | 7.74 GB after about a minute |
| `R26CornerFloor` | 9,855 bytes | 7.07 GB after 258 seconds; it has no kernel decision |

None was retried with a higher limit, and where each would have peaked is not known.
The 25 modules of the reduction that were not built are these and the ones above them,
`R27TwoFloors` and `R35Spine` among them.

**One proof was split by this lane.** `R26CornerAtoms.checked` is
`(List.range 75).all rowPass = true`, proved by one `decide +kernel`. One row of it
takes about 30 seconds and 3.4 GB.
[`split_corner_atoms.py`](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/programs/replay/split_corner_atoms.py)
writes the source’s file with that one proof replaced by 75 kernel decisions and a
two-line assembly; every declaration keeps its name and type.
The split file elaborated here in 1,747 seconds at 3.5 GB, with `atom_identity` on the
three standard axioms, and `R26CornerMeasure` elaborated against it.
Those two are the only modules built from or against a text that is not the pin’s, and
no theorem of this lane’s depends on either.

**The cut, as built.** The plan was a conditional theorem at `R35Spine`: every
$k \ge 11$ from three closed facts and four cells.
`R35Spine` could not be built, so
[`R1306Conditional.lean`](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/programs/R1306Conditional.lean)
states it at the highest point that was, `R26Periodic`:

```lean
def Floors (extra : ℕ) : Prop :=
  (∀ tile : USq, tile.closedSet ⊆ box ((extra + 15 : ℕ) : ℝ) →
      R25Repair.pureStrip ((extra : ℝ) + 15) tile →
      (Periodic.unit : ENNReal) ≤ Periodic.raw extra tile.closedSet) ∧
  (∀ tile : USq, tile.closedSet ⊆ box ((extra + 15 : ℕ) : ℝ) →
      ¬ R25Repair.pureStrip ((extra : ℝ) + 15) tile →
      ((2500 * 29 * 999383514 : ℕ) : ENNReal) ≤ Periodic.raw extra tile.closedSet)

theorem r1306_conditional (floors : ∀ extra, Floors extra)
    (c115 : IsOptimal 115 11) (c138 : IsOptimal 138 12)
    (c163 : IsOptimal 163 13) (c190 : IsOptimal 190 14) (k : ℕ) (lower : 11 ≤ k) :
    IsOptimal (k ^ 2 - 6) (k : ℝ)

theorem r1306_claim (floors : ∀ extra, Floors extra) … : Claim
```

`Floors extra` says the weight on the board of side `extra + 15` pays every tile: the
full unit in a pure strip, the corner floor elsewhere, where the pads make up the rest.
`#print axioms` gives `[propext, Classical.choice, Quot.sound]` for all three theorems.
What this covers is the dilation, the pads, the total of the weight and the budget at
every $k$. What it leaves out is that `Floors extra` holds at every `extra` given the
facts about the boards of side 14 and 16: the periodic transfer, which is read and not
replayed.

**A second kernel.** The toolchain ships `leanexport` and `nanoda_bin`, a type checker
written in Rust and separate from Lean’s kernel.
With the three standard axioms the only ones permitted and any other a hard error:

| Export | Declarations | Result |
| --- | ---: | --- |
| `r1306_bridge`, `isOptimal_iff_refOptimal`, `packable_iff_fits` | 13,718 | no errors |
| `r1306_upper`, `r1306_upper_fits` | 13,850 | no errors |
| `isOptimal_of_measure_cover`, `not_packable_of_measure_cover` | 36,756 | no errors |
| `r1306_conditional`, `r1306_claim`, `r1306_large` | 37,024 | no errors |

The last export holds the kernel decisions of `R26Periodic`, so the second kernel has
evaluated those too.

**The frozen audit over the whole closure did not finish.** It was stopped at 35
minutes, past the lane’s limit for one computation, having read about a sixth of the
bytes. The two word searches under [The Trust Base](#the-trust-base) stand in its place.

### What a Full Build Would Cost Here

Five generated modules were built to measure the rate, three certificate modules and the
two data modules that one of them imports:

| Module | Kind | Source | Kernel decisions | Time | Memory |
| --- | --- | ---: | ---: | ---: | ---: |
| `W16Flat_5_44_1_G70` | `Near16`; the median by size of 41,031 like it | 30 KB | 26 | 47 s | 0.8 GB |
| `T2.Residual12.Batch127` | $n = 138$ | 370 KB | 567 | 272 s | 1.5 GB |
| `T2.Roots12.BS0of6_124` | $n = 138$ | 625 KB | 1,139 | 424 s | 1.7 GB |
| `T2.Roots12.DS0of6_000` and `_001` | data for the row above | 1.8 MB | 324 | 202 s | 1.7 GB |

That is 1.6 seconds per kilobyte of source for the first and about 0.7 for the two T2
certificate modules; the two data modules ran at 0.1. By source size the 1.83 GB under
`Near16` comes to about 800 CPU-hours, the 3.82 GB of $n = 115$ and 138 to about 750,
and the 0.6 GB not sampled to between 120 and 270: **of the order of 1,700 CPU-hours on
this machine**, before the cost of opening 133,000 modules, and with at least three
modules that need more than 7 GiB each.
Five modules support the order of magnitude and no more.
The figure agrees with the author’s 10.7 hours on 192 cores for one of 83 parts, and
with the 2,000 CPU-hours at which T-421 prices its own replay.

## Comparison With the Record on `main`

Facts only, from the case files at `7474872a0f`.

- **Seven counts are open with a gap.** For $n = 115$, 138, 163, 219, 250, 283 and 318
  the verified upper bound is $k$, the grid, and the verified lower bounds are
  10.978227, 11.985493, 12.984077, 14.974311, 15.975919, 16.977338 and 17.978598, from
  the lane of T-403.
- **$n = 190$ is proved**, 14 on both lanes, as T-421: the same author’s release
  `v1.0.0`, registered at `V3/C3` on a clean-room recheck of the cover, with the Lean
  build priced at about 2,000 CPU-hours and left as an unfinished confirmation.
- **Sixteen further counts would move by monotonicity.** At deficits 5 and 4 for
  $k = 11$ to 18 ($n = 116$, 117, 139, 140, 164, 165, 191, 192, 220, 221, 251, 252, 284,
  285, 319, 320) the case files report the value $k$ as proved and hold the case open,
  with a verified lower bound below $k$. A verified $s(k^2 - 6) = k$ gives each a
  verified lower bound of $k$.
- **Deficits 3 to 0 are proved** at every $k$ in that range.
- **The issue’s account of the record is accurate**: seven open cases within
  $n \le 324$, and 190 held as T-421.
- **No bound on `main` contradicts the theorem** at any count from $k^2 - 6$ to $k^2$
  for $k = 11$ to 18 (K6).

## Stated Provenance

All as the issue and the folder state it, and decided by nobody in this lane.

- **Credit name:** Poojan Vachharajani (`pj-mathematician`).
- **Lineage:** Mathlib; two vendored Apache-2.0 Lean libraries, H. Karakuş’s
  `square-packing` and chelokot’s `square-packing-archive`; Evan Daniel’s
  $s(k^2 - 3) = k$ and $s(k^2 - 4) = k$; Khalili and Gharabaghi’s reported
  $s(k^2 - 5) = k$; the author’s own $s(190) = 14$.
- **Overlapping work:** the issue body as read names Joost de Winter’s #1290 as an
  independent computer-assisted result for $10 \le k \le 31$ “building on T-421’s
  side-14 line weights”, and calls it a cross-check on $11 \le k \le 31$. De Winter’s
  comment on this issue, at 18:51:15Z, says the same of his own work, and the author’s
  reply at 18:57:59Z says the body was updated to say so.
- **Later, from the intake record on `main` and not read by this lane:** Hakan Karakuş
  opened #1309 at 20:10:09Z, for $s(75) = 9$, a rectangle bound and $s(k^2 - 6) = k$ for
  every $k \ge 9$, computer-assisted, with a Lean deduction whose coverage checks stay
  external by the issue’s own account.
  He commented on this issue at 20:16:29Z, and the author replied at 20:30:00Z that he
  will look into formalizing $k \ge 9$. The record holds no new commit of the source for
  that.
- **AI assistance:** Anthropic Claude Fable 5.2 as prover and lead, OpenAI GPT-6.2 Astra
  as reviewer and second prover, directed and verified by the author.
- **Limits stated:** $k = 7$ to 10 are not formalized.
- **Licence:** Apache-2.0 (`LICENSE` at the root).

## What the Checkers Share

This lane’s reference statement shares nothing with the source but Mathlib and the
mathematics of the claim.
It was written before the source was opened.

The bridge, the controls, the upper bound and the conditional theorem are proved from
the source’s own lemmas.
Their value is that they type-check here, on another machine and in another kernel.
The conditional theorem cuts the proof at `R26Periodic`, which is below the periodic
transfer and so short of the point where the certificates begin.

The two kernels share the exported declarations and nothing of their implementation.
Both use arbitrary-precision arithmetic on natural-number literals as a built-in, and
the certificates lean on exactly that.

The closure, manifest, budget and register programs are this lane’s and read the source
as data. The budget program transcribes its constants from the source, so it is a second
computation of the same arithmetic and not an independent derivation.

Reviewer and lead producer are of the same system family.
Where this review agrees with the source by reading, that agreement is weaker evidence
than the same reading by another family would be; where it agrees by a kernel, the
family does not matter.

## Findings

Severity is blocking, major, minor or note.
None is blocking.

- **F1, major, open, and no defect of the proof: the certificates were not replayed
  here, and the author’s kernel check is a join of 83 parts.** Everything that makes the
  lower bound true at a particular board is in the hypotheses of `r1306_conditional`:
  the two floors of the family and the four cells $n = 115$, 138, 163 and 190. This lane
  built none of them to completion.
  A full build is far above the project’s cap of 40 CPU-hours by the author’s own
  figures and by this lane’s samples.
  What “kernel-checked” means for the top theorem is therefore the record described
  under [The Author’s Build Record](#the-authors-build-record).
  The addendum makes this precise (A2): 225 of the 250 modules of the reduction built
  here, the module that joins them did not, and five generated modules of about 133,000
  were built as samples.
- **F2, minor, of the issue text: the stated cost is not the cost of checking the
  theorem.** “~11 CPU-hours for the final Lean verification run” can only describe the
  join, or one part’s wall time.
  The README gives 10.7 hours on 192 cores for the 190 tree alone.
- **F3, minor, of the issue text: “full per-module exit codes” are not in `receipts/`.**
  Three exit codes are.
- **F4, note: no log of a part build is published.** `PARENTS.json` pins 83 bundles by
  hash. The bundles and the logs of the builds that made them are not in the repository.
- **F5, note: the theorem uses one vendored module.** `SquarePackingArchive.Geometry`, a
  file of definitions, through `SqPack.ArchiveBridge`. The credit to the two vendored
  libraries is for the wider project.
- **F6, note: at the pin the root README’s DOI badge names `10.5281/zenodo.25241145`,**
  the record of `v1.0.0`. `main` of the source, two commits later, names 25303260. Those
  two commits change three Markdown files and no Lean file.
- **F7, note: `k2minus6/.ipynb_checkpoints/README-checkpoint.md`** is a stray editor
  copy of the README, identical to it.
- **F8, note: the Zenodo record could not be read.** `doi.org` redirects to
  `zenodo.org`, which answered this session 403 for the record page and for its API. No
  other route was tried, so the archive is not matched against the commit.
- **F9, note: reviewer and lead producer are of the same system family.**

Two more came from the replay, after the findings were frozen, and are recorded in the
addendum.

- **A1, note, of the build notes: three small modules of the reduction need more than 7
  GiB each, and the README does not say so.** `R26CornerAtoms`, `R26CornerFloor` and
  `R31ThinVertex` are 3 to 30 KB of source.
  Each passed this lane’s memory guard in one elaboration.
  The first holds one `decide +kernel` over 75 rows; split into 75 decisions it builds
  in 29 minutes at 3.5 GB. A reader with less than 8 GiB cannot build the reduction as
  published.
- **A2, note: the precision of F1**, as quoted there.

## Questions for the Author

1. Are the 83 bundles and the logs of their builds available, with the machine and the
   CPU time of each? With them a reviewer could rebuild one part and compare its output
   by hash.
2. What does “~11 CPU-hours” measure?
3. Where are the per-module exit codes the issue mentions?
4. What does the Zenodo record hold: the source tree, the compiled bundles, or both?
5. Is there a form of the finite checks that a program outside Lean could decide from
   the data alone, as the seed codes allowed for $s(190)$? The boards of side 11 and 12
   and the three facts of the family would each need one.
6. Is the 190 proof of this release meant to replace the tree of `v1.0.0`? It reaches
   the same weight through `Near16` and a border, not through `R20OneTree`.

## Open Questions for the Owner

This review decides none of these.

1. **Credit and priority against #1290.** De Winter filed #1290 at 11:11:41Z on 16
   December for $10 \le k \le 31$, by computer-assisted certificates and with no formal
   proof. This issue was filed at 18:40:03Z on a commit authored at 18:22:27Z, for every
   $k \ge 11$, in Lean.
   Both build on the line weights of T-421. The 21 counts for $11 \le k \le 31$ are
   claimed by both, $n = 94$ by #1290 alone, and every $k \ge 32$ by this issue alone.
   How the two are credited and ordered, and whether one entry cites the other, is open.
   The intake record on `main` adds a third claimant since this review’s findings were
   frozen: #1309, opened at 20:10:09Z, states the family for every $k \ge 9$.
2. **The evidence class without a replay.** The statement, the upper bound, the counting
   step and the family’s budget are type-checked here in two kernels, and the reduction
   in part. The certificates are the author’s record.
   T-421 was registered at `V3/C3` on a clean-room recheck of its cover; no such recheck
   exists for the boards of this release.
3. **Whether to pay for more, and for what.** The choices seen here: a full Lean build,
   far above the cap; a build of one part, such as the family $k \ge 15$ alone;
   clean-room programs for the finite checks, as for T-421; or the author’s bundles and
   part logs, if they are offered.
4. **How an infinite family is recorded.** One entry over every $k \ge 11$, or one per
   case file within $n \le 324$, and what the counts above 324 cite.
5. **What becomes of T-421’s unfinished confirmation.** This release proves
   `IsOptimal 190 14` again by a different certificate tree on the same weight; the
   pending replay is priced for the tree of `v1.0.0`.
6. **The sixteen counts that move by monotonicity**, and whether they are recorded with
   the family or left to assembly.
7. **Whether a reviewer of another system family is wanted** before registration (F9).
8. **Licence and retention.** Apache-2.0; 6.27 GB of Lean text, of which this packet
   keeps none.
9. **The Zenodo record**, which nobody here has read (F8).

## What Was Not Checked

- **The hypotheses of `r1306_conditional`.** `Floors extra` at every `extra`, and
  `IsOptimal` at 115, 138, 163 and 190. Under them sit the three closed facts `Near16`,
  `ThinAtlas.Coarse.Family` and `Crop.WallRoots` and the boards of side 11 and 12. Five
  generated modules of about 133,000 were built, as samples of cost and not of
  correctness.
- **The periodic transfer**, from the three facts to `Floors extra` at every `extra`: 25
  modules of the reduction, `R27TwoFloors` and `R35Spine` among them, were read and not
  built.
- **The three modules the memory guard stopped**, at any higher limit.
- **The source’s own `R26CornerAtoms.checked`** as one kernel decision; the split proof
  of the same statement is what built here.
- **The frozen audit over the whole closure**, which was stopped undecided.
- `SqPack.R38CanonicalEleven` itself, and so the top theorem as one type-checked
  constant.
- `leanchecker` on any module.
- The data of any board against a program outside Lean.
- The 83 bundles of `PARENTS.json`, which were not fetched.
- The author’s generators and build scripts, which were read where custody depends on
  them and not run.
- The second prover’s review in `receipts/ASTRA_REVIEW_R41.md`, beyond noting it.
- The two vendored libraries as works of their own, and the 290 modules of the project
  outside the theorem’s closure.
- The Zenodo record.
- `devtools.lean_closure`, which the plan named as a second reading of the closure, was
  not run.
- Mathlib and the two kernels themselves.
- Priority: whether the family was published earlier elsewhere was not searched.
- Issue #1309 and its source, and the two comments on this issue after 18:57:59Z, which
  are quoted from the intake record on `main` alone.

## What I Ran

| Run | Result | CPU |
| --- | --- | ---: |
| `r1306_selftest.py` | K0a to K0e pass | under 1 min |
| `r1306_register.py` on the case files of `main` | accepted; the window of every $k$ from 11 to 18 printed | under 1 min |
| `r1306_graph.py`, `r1306_closure_summary.py` | 133,858 modules read as Git blobs; closure 133,568, none missing | about 10 min |
| `r1306_manifest.py` | 133,861 of 133,861 lines match | about 5 min |
| Two `git grep` word searches over all files at the pin | four comment lines; none in a Lean file | under 5 min |
| `r1293_lean_audit.py` (frozen, reused) on 353 modules | zero escape tokens | about 2 min |
| `r1293_lean_audit.py` on the whole closure | stopped by the lane at 35 min, undecided | about 0.6 h |
| `r1306_budget.py` | the margin is 765,430,769,744 at every `extra` from 0 to 100,000 | under 1 min |
| Lean: `R1306Reference`, `R1306Bridge`, `R1306Controls`, `R1306Upper`, `R1306AxiomLive` | type-check; axiom reports as stated | about 2 min |
| Lean: `R1306Reject` | refused, two type mismatches | under 1 min |
| Lean: modules of the source through Lake, one at a time | 344 built in 21 runs; seven runs stopped by a memory guard, one by a wall cap | about 1.8 h |
| Lean: the split `R26CornerAtoms`, `R26CornerMeasure`, and `R26CornerFloor` until it was stopped | built in 1,747 s and 18 s; stopped at 258 s | about 0.6 h |
| Lean: `R1306Conditional`, `R1306Built` | type-check; every axiom report within the three standard axioms | under 1 min |
| `leanexport` and `nanoda_bin`, four exports | 13,718, 13,850, 36,756 and 37,024 declarations, no errors | about 2 min |
| `replay_summary.py` | 346 modules with compiled output, 314 in the closure | under 1 min |

Python 3.14.7, standard library only for this lane’s programs.
Lean took about 2.4 CPU-hours and the whole lane about 3.2, against the cap of 40.

## Comparison With Earlier Reviews

Read after the findings were frozen.

- **The [review of #1261](review-2026-12-15-vachharajani-1261-s190-lean.md)** (the same
  author’s $s(190) = 14$, T-421) decided the cover of the side-14 board with a
  clean-room C++ program from the 4,549 seed codes, audited 71,814 Lean files
  statically, and ran no Lean build.
  **Overlap:** `Basic.lean`, `MeasureCover.lean`, `FundedGrid.lean` and
  `FundedData.lean` have the same digests at this pin as that review recorded, so its
  reading of the definitions and of the counting step applies here unchanged, and this
  review reaches the same reading independently.
  Of the 71,823 files of the `s190` folder, 7,064 are byte-identical in `k2minus6`; the
  64,757 others, the generated tree under `R20OneTree`, are absent.
  **What this review adds:** the statement is tied to a blind reference in Lean, and the
  definitions, the counting step, the family’s budget and part of the reduction are
  type-checked here. **What that review has and this one lacks:** a clean-room decision
  of a finite cover. Its program decides the side-14 weight at threshold 999,219,331;
  this release’s `Near16` asks for 999,383,734 on the corner of the same board, and the
  boards of side 11, 12 and 16 are new, so that program does not carry over.
- **The
  [review of #1290](review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md)**
  (de Winter, $10 \le k \le 31$) re-derived the dilation step and the charging
  inequality by hand, decided the $n = 94$ certificate clean-room, and replayed the
  author’s C++ program for the other 20 counts.
  **Overlap in the claim:** the 21 counts with $11 \le k \le 31$. **Overlap in the
  method:** both families use the side-14 line table with one period repeated in the
  middle and area of density 1 on $[5.8, k - 5.8]^2$. The two line costs agree to the
  unit: $184{,}093{,}672{,}724 + 23{,}200{,}002{,}328\,(k - 14)$ in that review’s
  formula and in `Periodic.lineCost` here.
  **Where they differ:** de Winter’s threshold is 999,970,000 with corner squares of
  side 7.5 and a point orbit, and his margin is a concave quadratic that turns negative
  at $k = 34$; here the threshold is $29{,}000{,}002{,}910 / 29$ with pads of side 7.42
  and the margin is constant, which is what lets one statement cover every $k$. At
  $k = 11$ and 12 the two use different boards: totals 114,999,519,768 and
  137,926,833,388 there, 114,999,612,260 and 137,949,368,268 here.
  **What each has that the other lacks:** that review’s finding F2 is that twenty exact
  values rest on one C++ program for their geometry, and it asks for a second
  implementation or a formal proof.
  This release is a formal proof of those twenty and of every larger $k$, by a different
  weight, and its certificates are not replayed here.
  Neither review has decided the geometry of $k \ge 11$ with a program of its own.
- **The [review of #1293](review-2026-12-16-bystrov-1293-s18-lean.md)** (a Lean proof of
  $s(18)$) supplied the pattern and the frozen audit program.
  It replayed part of its subject’s trace modules; the share reached here is far
  smaller, because this subject is about 340 times as many modules.

## Relation to the Import

Nothing is registered and no record is edited.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files.
[The packet’s README](../../../packing/resources/web/vachharajani-1306-review-2026-12-16/README.md#for-a-full-replay)
gives the steps for a replay and the timings seen here.
The owner questions are with bead `think-tivd`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
