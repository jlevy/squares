# Statement Audit of the Two Lean Theorems of Issue 1117, Frozen Before Any Proof Was Read

Lane r1117, bead `think-xmjq`, 2026-12-02. Source: `Hakkush-07/square-packing` at
`258736fca644fadeb8b562fccb0b3fea76d844e6` (tree `726919feacba1330207df3def236c3431ae70bf9`),
cloned into an empty scratch directory after the plan was frozen and pushed
(`plan-frozen-digest.txt`, commit `27e07a4ada`).

## What Was Opened, and What Was Not

Opened and read in full: `lean-toolchain`, `lakefile.toml`, `lake-manifest.json`,
`.gitignore`, `.github/workflows/verify.yml`, `verification/Axioms.lean`,
`verification/replay.sh`, `SquarePacking.lean`, `SquarePacking/WastedSpace.lean`,
`SquarePacking/Deficiency.lean`, `SquarePacking/Geometry/Basic.lean`,
`SquarePacking/Deficiency/Basic.lean`. The last two hold every definition the two
statements depend on; they also hold the short proofs of elementary lemmas about those
definitions (area bound, the integer grid, monotonicity, attainment of the least side),
which were therefore seen. The two theorem files hold the theorems' last steps, four and
five lines each, which name the lemmas they combine; those names were seen and nothing
behind them was opened.

Seen by text search only, one line per hit: the hits of the escape and shadowing tokens
below across all 100 Lean files, and the hits of the two theorem names.

Not opened: the other 95 Lean files (`Fourier/`, `Transport/`, the rest of `Geometry/`,
`Deficiency/` and `WastedSpace/`), `README.md`, `docs/`, both manuscripts and their TeX,
`CITATION.cff`.

## The Statements, Verbatim

`SquarePacking/WastedSpace.lean`, lines 18 to 20:

```lean
theorem halfInteger_three_fifths :
    ∃ c > (0 : ℝ), ∀ k : ℕ,
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + 1 / 2) := by
```

`SquarePacking/Deficiency.lean`, lines 23 and 24:

```lean
theorem cStar_three_eighths :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (cStar k : ℝ) := by
```

Neither has a hypothesis. Neither file declares a `variable` or a `universe`; the only
`variable` line in the closure, `{ι : Type*} {a b : ℝ}` in `namespace Packing` of
`Geometry/Basic.lean`, is closed before `packingNumber` and reaches neither statement.

## The Definitions in Their Closure

From `Geometry/Basic.lean`:

- `Point := ℝ × ℝ`; `rect a b := Icc 0 a ×ˢ Icc 0 b`, the closed rectangle
  $[0,a] \times [0,b]$.
- `UnitSquare` is a `center : Point` and an `angle : ℝ`, with no condition on either.
- `coord q p` subtracts the centre and rotates through `-q.angle`:
  $((p-c)\cdot(\cos\theta, \sin\theta),\ (p-c)\cdot(-\sin\theta, \cos\theta))$.
- `closedTile q := q.coord ⁻¹' (Icc (-1/2) (1/2) ×ˢ Icc (-1/2) (1/2))` and `openTile q`
  the same with `Ioo`: the closed and the open unit square with centre `q.center`
  turned through `q.angle`.
- `Packing ι a b` is a `tile : ι → UnitSquare` with
  `contained : ∀ i, (tile i).closedTile ⊆ rect a b` and
  `disjoint : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile`.
- `packingNumber a b : ℕ := Nat.findGreatest (fun n => Nonempty (Packing (Fin n) a b)) ⌊a * b⌋₊`.
- `minimumWaste x : ℝ := x * x - packingNumber x x`, the subtraction in `ℝ` after the
  cast of the natural number.

From `Deficiency/Basic.lean`:

- `feasibleSides n : Set ℝ := {x | 0 ≤ x ∧ Nonempty (Packing (Fin n) x x)}`.
- `minimumSide n : ℝ := sInf (feasibleSides n)`.
- `cStar k : ℕ := Nat.findGreatest (fun c => minimumSide (k ^ 2 - c) = k) (k ^ 2)`.

Everything else in the two statements is Lean core or Mathlib: `Nat.findGreatest`,
`Nat.floor`, `sInf` on `ℝ`, the real power `^` with a real exponent, `Nat.cast`,
`Filter.Eventually` along `Filter.atTop` on `ℕ`.

## The Plan's Questions, Answered

- **S1, what a packing is.** A Lean packing in side $x$ is a family of closed unit
  squares indexed by `Fin n`, each with any centre and any real angle, each closed
  square inside $[0,x]^2$, the open squares pairwise disjoint over distinct indices.
  The open square is the interior of the closed one, since `coord` is a rigid motion
  of the plane (the file proves it as `interior_closedTile`). Every rigid placement of
  $[0,1]^2$ is `closedTile` of some centre and angle, and conversely. Two indices
  cannot carry the same square, whose open square is nonempty. **The Lean packings in
  side $x$ are exactly the record's packings**: closed unit squares at any angles in
  $[0,x]^2$ with pairwise disjoint interiors, contact allowed. Neither direction loses
  anything. No restriction of angle, no closed-set disjointness, no strict containment.
- **S2, what $W$ is.** `packingNumber x x` is the greatest $n \le \lfloor x^2 \rfloor$
  for which a packing of $n$ squares exists, and $0$ if there is none besides the
  empty one. The cap $\lfloor x^2 \rfloor$ loses nothing: $n$ interior-disjoint unit
  squares in $[0,x]^2$ have total area $n \le x^2$. So `packingNumber x x` $= N(x)$ and
  `minimumWaste x` $= x^2 - N(x) = W(x)$ for every real $x \ge 0$. The maximum is a
  bounded search over naturals, not a supremum, so no `sSup` default enters; the
  subtraction is real.
- **S3, the side.** `(k : ℝ) + 1 / 2`: the sum is typed in `ℝ` by its first summand, so
  `1 / 2` is the real number. To be confirmed on the elaborated term at the build.
- **S4, the exponent.** `(3 / 5 : ℝ)` and `(3 / 8 : ℝ)` carry explicit type ascriptions
  and the base is `(k : ℝ)`, so the power is the real power with exponents $0.6$ and
  $0.375$. To be confirmed on the elaborated term at the build.
- **S5, the asymptotic notation.** A: $\exists c > 0\ \forall k \in \mathbb{N}$, with
  no threshold; this is **stronger** than the issue's $\Omega$, which allows finitely
  many exceptions. At $k = 0$ it reads $0 \le W(\tfrac12) = \tfrac14$. B:
  $\exists c > 0$, for all sufficiently large $k$ (`∀ᶠ k in atTop` on `ℕ` unfolds to
  $\exists K\ \forall k \ge K$), which is the issue's $\Omega$ exactly. In both the
  constant is chosen before $k$ and is strictly positive.
- **S6, $s$ and $c^*$.** `feasibleSides n` contains $n$ (the grid) and is bounded below
  by $0$, so `sInf` is its true infimum and `minimumSide n` $= s(n)$, the record's
  least side. `cStar k` is the greatest $c \le k^2$ with $s(k^2 - c) = k$, and $0$ if
  there were none; $c = 0$ always qualifies since $s(k^2) = k$. For $c \le k^2$ the
  natural subtraction `k ^ 2 - c` is exact, and the record's maximum ranges over the
  same $c$, so `cStar k` $= c^*(k)$ for every $k \ge 1$. The theorem is about `cStar`
  itself; no bridge outside Lean is needed.
- **S7, hypotheses.** None in either statement, no variable in scope, no instance
  argument. To be confirmed by `#check` with implicit arguments shown.
- **S8, shadowing.** No `notation`, `syntax`, `elab`, `macro`, `attribute`,
  `set_option` or `open ... in` anywhere in the 100 files (the 21 hits of `macro` are
  the words `macroscopic` and `macroPackingFlow`). Eight `instance` lines: `Countable`
  and `Fintype` instances for two index types of the proofs, `infer_instance` twice,
  and four `local instance : Measure.IsAddHaarMeasure (volume : Measure Point)` in
  proof files outside the closure; none is an instance of an order, a power or a cast.
  The `open` lines of the four statement files name `Set`, `MeasureTheory`, `ENNReal`,
  `Filter`, `Function` and `Topology` only. The names `minimumWaste`, `packingNumber`,
  `Packing`, `cStar`, `minimumSide` are the project's own and are the ones read above.
- **S9, closed against interior-disjoint.** The Lean packing is interior-disjoint in
  the closed container, the record's convention, so `minimumWaste` at exactly
  $k + \tfrac12$ is the record's $W(k+\tfrac12)$ and no step is missing.

**Reading, before the build.** `halfInteger_three_fifths` says claim A with $K = 0$,
which implies claim A. `cStar_three_eighths` says claim B. Both are stated in the
record's definitions of a packing, of $W$, of $s$ and of $c^*$. No definition makes
either statement trivially true: the packings are all the record's packings, the
exponents are real, the constants are positive and chosen first. Subject to the two
confirmations on the elaborated terms, **statement faithful: yes** for both, A in a
stronger form.

## Vacuity Hunt

Text search over `SquarePacking.lean`, `SquarePacking/` and `verification/` (100 Lean
files plus `Axioms.lean`), hits counted by line, each hit read:

| token | hits | what they are |
| --- | --- | --- |
| `sorry`, `admit` | 0 | |
| `axiom` | 10 | all in `verification/Axioms.lean`: five `#print axioms` and their expected messages |
| `native_decide`, `decide +native`, `bv_decide`, `ofReduceBool`, `ofReduceNat`, `reduceBool`, `trustCompiler` | 0 | |
| `implemented_by`, `extern`, `unsafe`, `opaque`, `csimp`, `export` | 0 | |
| `partial` | 14 | prose and identifiers about partial derivatives; no `partial def` |
| `skipKernelTC`, `debug.`, `addDeclWithoutChecking`, `run_cmd`, `run_meta`, `#eval`, `initialize`, `meta`, `import all`, `unseal` | 0 | (`#eval` appears once in `verification/replay.sh`, the kernel replay) |
| `elab`, `syntax`, `notation`, `attribute`, `set_option`, `omit` | 0 | |
| `macro` | 21 | `macroscopic`, `macroPackingFlow`; no macro declaration |
| `instance` | 8 | above, S8 |
| `decide` | 2 | `by decide : 2 ≠ 0` and a `Fintype` instance of a four-element type; kernel `decide` |
| `Fact` | 2 | one `Fact (0 < 2 * Real.pi)` proved in place, inside a proof; one word `Factor` |
| `deriving` | 1 | `deriving DecidableEq` on a four-constructor type |

No escape token occurs in the project's Lean source. The count by this repository's
`devtools.lean_closure` is taken at the build stage and reported with it.

## Build Pins

- `lean-toolchain`: `leanprover/lean4:v4.36.0`, an official release name.
- `lakefile.toml`: one library, `SquarePacking`; one requirement, `mathlib` of scope
  `leanprover-community` at `rev = "v4.36.0"`; `leanOptions` set `pp.unicode.fun`,
  `relaxedAutoImplicit = false`, two linter options and `maxSynthPendingDepth = 3`.
  No script, no `extern_lib`, no link argument, no hook. There is no `lakefile.lean`.
- `lake-manifest.json`: Mathlib at `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` from
  `https://github.com/leanprover-community/mathlib4`, which `git ls-remote` of that
  URL reports as the tag `v4.36.0`; eight inherited packages (plausible,
  LeanSearchClient, import-graph, ProofWidgets4, aesop, quote4, batteries, lean4-cli),
  each at its `leanprover-community` or `leanprover` URL, none a fork. Their revisions
  are compared with Mathlib's own manifest at that tag once Lake has fetched it.
- **Deviation from the plan.** The plan said each revision would be asked of the GitHub
  REST API. This session's API reaches only `jlevy/squares` (HTTP 403 elsewhere), so
  the Mathlib tag was resolved by `git ls-remote` and the other eight are checked
  against Mathlib's manifest and by Lake's own fetch at the pinned revision. For the
  same reason the GitHub Actions runs the issue reports at the pin could not be read;
  the issue's statement that they passed is the author's.

## Statements in the Same Files That the Issue Does Not Name

Seen while reading the two theorem files, and listed as facts; they are outside the
issue's two claims:

- `SquarePacking.WastedSpace.uniformWaste_three_fifths`: one $c > 0$ with
  $c \min(p, p^{3/5}) \le W(x)$ for every real $x > 0$, $p = x \lVert x \rVert$
  (`integerDistance x := |x - round x|`), and the same for rectangles with
  `rectangleBoundaryDefect a b` (a definition not read). If it holds as read, it raises
  Roth and Vaughan's exponent $1/2$ in $(\lVert a \rVert a)^{1/2}$ to $3/5$ at every
  side, of which claim A is the half-integer case.
- `SquarePacking.WastedSpace.minimumWaste_fixed_fraction_three_fifths`: for each fixed
  $0 < r < 1$, $W(k + r) \ge c\,k^{3/5}$ for all large $k$.
- `SquarePacking.Deficiency.tendsto_minimumWaste_left_cStar`:
  $\lim_{x \to k^-} W(x) = c^*(k) + 1$ for $k \ge 1$, the identity the record uses.

`verification/Axioms.lean` prints the axioms of these three and of the two claimed
theorems, each expected to be `propext`, `Classical.choice`, `Quot.sound`.

## The Source's Own Checks, Read Before Running

- `.github/workflows/verify.yml`: `leanprover/lean-action@v1` with the build and
  Mathlib's cache, then `lake env lean verification/Axioms.lean`, then
  `lake env bash verification/replay.sh`.
- `verification/Axioms.lean` imports `SquarePacking` and holds five `#print axioms`
  under `#guard_msgs`, so it fails if any axiom list differs from the three.
- `verification/replay.sh` runs, for every project module, `lean --stdin` on a
  three-line program that imports `LeanChecker` and calls `replayFromImports` on the
  module. It executes Lean only, on the built objects. It can be run as it is.
