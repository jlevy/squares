# Hakan Karakuş’s Square-Covering Library at `098ae00` (#1535): Stage 4 Review, First Slice, the Lean Track

**Date:** 2026-12-31 UTC. **Subject:** issue
[#1535](https://github.com/jlevy/squares/issues/1535), “Sharp asymptotics for square
covering and the Karabash–Soifer conjecture (Q-008)”, opened 2026-12-31T15:59:03Z by
Hakan Karakuş (`Hakkush-07`), and the commit it pins,
[Hakkush-07/square-packing@098ae007](https://github.com/Hakkush-07/square-packing/tree/098ae007992d0569d616e00ca7e20a57f3987fcb).

**Reviewed at:** `main` at `07d252f638`, where the issue is entered at triage pending
with five result keys, [G-021](../../../packing/frontier/general-theorems.yaml) gives
$C(x) \le (16\sqrt 2 + 38)\,x^{5/8}$ as the best valid covering bound, and
[Q-008](../../../packing/frontier/open-questions.yaml) is open in both halves; and the
source at `098ae007992d0569d616e00ca7e20a57f3987fcb`.

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane `lane-r1535` of the intake
pass of 31 December 2026 (bead `think-w0kt`). This is the first slice of the stage 4
review and it is not blind: the issue, the watch read of this commit on `main` and the
source’s own guides were read before the Lean files.
It builds the Lean library, runs the source’s checks, and reads the definitions and the
exported statements against the issue, the record and the conjecture as published.
**It does not read the proofs of the two manuscripts**, and it ran none of the source’s
Python or C++ checks.
Its programs and what they printed are in
[`packing/resources/web/karakus-1535-review-2026-12-31/`](../../../packing/resources/web/karakus-1535-review-2026-12-31/README.md).
It is not a human oversight record, and it decides no class, rung, credit or
registration. Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**The library at `098ae00` builds here, each of the five claims of the issue is a Lean
theorem that rests on `propext`, `Classical.choice` and `Quot.sound` alone, and the
definitions say what the issue says.** All 2,905 modules compiled offline, the 335
covering files among them.
Every one of the 3,126 guards of your `verification/Axioms.lean` and the 1,029 examples
of `verification/Signatures.lean` passes, run under two import lists because of a limit
of this container, and the kernel replay passes for 2,904 of the 2,905 modules, the one
left being the root file, which declares nothing.
I found no error in a statement.

| Claim of the issue | Lean theorem at the pin | Lean against the issue | Status |
| --- | --- | --- | --- |
| (a) $C(L) = O(L^{3/5})$ uniformly, with at most three orientations | `excess_three_fifths_upper`, `three_orientation_upper` | stronger: $C^{(3)}(L) \le 614400\,L^{3/5}$ for every real $L \ge 1$ | proved in Lean, replayed here, statement read |
| (b) the order of $C(L)$ in three ranges of $\Delta$ | `profile_theta`, with `profile_lower`, `profile_upper`, `Profile.first`, `middle`, `last` | the same; the upper half is for unrestricted covers, from $L \ge 10^{80}$ | proved in Lean, replayed here, statement read |
| (c) $C(L) = K L^{3/5}\Delta^{2/5} + o(L^{3/5})$, $K = 20/3^{3/5}$ | `sharp_additive`, `sharp_relative`, `sharp_upper`, `sharp_lower` | the same, and an explicit upper bound for every $L \ge 1$ | proved in Lean, replayed here, statement read |
| (d) $C \sim W$ uniformly away from the integers; $C(k+\tfrac12) \sim W(k+\tfrac12) \sim 10(2/3)^{3/5}k^{3/5}$ | `half_integer_asymptotics`, `fraction_comparison`, `relative_comparison`, `excess_le_waste`, `waste_le_excess` | the half-integer display is the same; the uniform asymptotic is stated along sequences, not as one uniform theorem | proved in Lean, replayed here; the uniform form differs in shape and follows ([F1](#findings)) |
| (e) $\Pi(k) - k^2 \sim K k^{3/5} \sim s(k^2+1)^2 - k^2$; the square-root conjecture fails | `grid_thresholds`, `extra_limit`, `extra_not_sqrt`, `extra_sqrt_lower` | the same; the disproof holds for every orientation budget | proved in Lean, replayed here, statement read |

- **The conjecture you disprove is the one that was published.** Soifer’s article states
  $P(n) = n^2 + \Theta(n^{1/2})$ for “the smallest number $P(n)$ of unit squares that
  can cover a square of side length $n + \varepsilon$”. `extra_not_sqrt` refutes the
  upper half and `extra_sqrt_lower` proves the lower half, so the conjecture fails
  because the true order, $k^{3/5}$, is larger.
  The article does not quantify $\varepsilon$; the disproof holds for every positive
  choice of it ([The Conjecture as Published](#the-conjecture-as-published)).
- **Two statements of the write-ups have no Lean theorem of the same shape.** The
  issue’s “asymptotic to the packing waste uniformly away from the integers” is in Lean
  along sequences $k + r_k$; I derived the uniform form in Lean from your theorems, in
  83 lines, to check that nothing is lost.
  The second manuscript’s “the set of subsequential limits of $C(L)/L^{3/5}$ is exactly
  $[0, K]$” has no Lean statement.
- **The explicit constants are far from the asymptotic regime.** $614400\,L^{3/5}$ is
  below the grid’s $3L$ only for $L > 1.9 \times 10^{13}$, and below Wang, Dong and Li’s
  $(16\sqrt2 + 38)\,x^{5/8}$ only for $x > 10^{160}$. They are what Lean proves and they
  are stated as such; a register row that quotes them should say so.
- **What this slice did not do.** I did not read the manuscripts’ proofs, run
  `verification/external/square-covering/`, or read your CI run, which this session’s
  network does not serve.
  The 1,297 modules of the covering closure were checked by Lean and by nobody else.

## Scope and Protocol

A Lean proof that compiles on standard axioms settles the theorem it states.
What it leaves to a reader is whether the theorem is the claim: whether `number`,
`excess`, `enlargement` and `minimumWaste` are the $N$, $C$, $\Pi$ and $W$ of the issue,
and whether a statement is true for a degenerate reason.
This slice is that reading, with a build under it.

1. **Custody.** The repository was cloned without a checkout and the pinned commit
   exported with `git archive` into an empty directory.
   The build files were read before anything ran.
2. **Build.** The pinned toolchain and Mathlib’s cache were fetched under `env -i` with
   the session proxy and no credential.
   Every later step ran under `env -i` inside `unshare -n`, on three cores.
3. **Axioms and escapes.** The source’s guards, this review’s own axiom print, a sweep
   of every constant in the covering closure, a text scan of all 2,925 Lean files, and
   four controls.
4. **Statements.** Each claimed theorem printed with numeral and coercion types shown,
   each definition printed, and 32 examples that restate a definition or a claim in
   elementary terms, or instantiate it at a small case, and must compile.
5. **The conjecture.** The cited PDF, fetched once.
6. **The record.** G-021 and Q-008 as `main` holds them.

The source is untrusted input.
No script of the source ran except `verification/replay.sh`, after its Python file had
been read; the tactic proofs ran inside the Lean build.
Nothing in the fetched material addressed instructions to a reviewer.
The issue’s requests, to pin `098ae00`, to register under Q-008 and G-021 and to credit
Hakan Karakuş, are requests to the project and are
[the owner’s](#questions-for-the-owner).

## Custody

| Item | Value |
| --- | --- |
| Commit | `098ae007992d0569d616e00ca7e20a57f3987fcb`, tree `60248bff8d3f8aa395fcf993c2c2b5e453e3078e`, authored 2026-12-31T15:57:14+03:00, subject “square covering” |
| Files | 3,603; the listing of each path with its SHA-256 is `receipts/source-files.sha256.gz`, itself `55ff28ee9aae4500a8c8d10147ab5e669f79cb4a407aff95fa6b36ffd3eb49b6` unpacked; the files were identical after the last run |
| Lean | 2,925 files, 354,133 lines: `SquarePacking` 2,877, vendored 28, `verification` 19, one byproduct |
| The covering directory | `SquarePacking/SquareCovering/`: 335 files, 36,958 lines |
| Import closure of `SquarePacking.SquareCovering` | 1,297 project modules, 152,359 lines: 335 covering, 849 `WastedSpace`, 36 `Fourier`, 31 `Transport`, 17 `Geometry`, 15 `Finite`, 7 `Deficiency`, 7 vendored `AboveInt` |
| Other files | 174 `.txt`, 135 `.py`, 94 `.cpp`, 79 `.md`, 44 `.pdf`, 43 `.tex` |
| Licence | Apache-2.0 for the Lean source, the verification scripts and the build configuration; CC BY 4.0 for the manuscripts, guides and figures; MIT and Apache notices for the vendored code |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7`), Lake 5.0.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache, 9,117 files; eight more packages at the manifest’s revisions |

**No file of the source is retained in the packet.** Its licences allow retention;
retaining it belongs to stage 2 and is not done here.

The closures differ much in size, which matters for what a reader has to trust.
The three-orientation bound of claim (a) needs 18 project modules and 2,564 lines.
The disproof in `Order.lean` needs 119 modules and 18,088 lines and imports no
`WastedSpace` module, so it does not rest on the packing asymptotics.
The sharp law in `Sharp/Limits.lean` needs 900 modules and 103,223 lines, 527 of them
the packing library’s.

**The packing definitions are the ones this project has already read.** Nine files are
byte-identical at `67b915f`, `fb09846`, `6628225` and `098ae00`: `Geometry/Basic.lean`,
`Deficiency/Basic.lean`, `Geometry/LocalOrientation.lean` and
`WastedSpace/UniformWaste.lean`, which hold the definitions, and the five that state the
packing theorems the comparisons call.
The first two commits are the pins of the reviews of
[#1491](review-2026-12-30-karakus-1491-sharp-leading-waste.md) and
[#1505](review-2026-12-30-karakus-1505-limiting-deficiency.md).
Between `6628225` and `098ae00`, 396 files change; 34 of them are existing
`WastedSpace/SharpWaste` files, where `angleKernel` is redefined, as the watch read on
`main` records.

## The Build

**The whole library built: 2,905 modules, the last pass ending
`Build completed successfully (24061 jobs)`, exit 0.** That is `lake build` of the
default target `SquarePacking`, the command of the source’s workflow
(`.github/workflows/verify.yml`, `leanprover/lean-action` with `build: true`). It took
four passes, because of this container and not of the source
([What Did Not Go to Plan](#what-did-not-go-to-plan)).

| Pass | Target | Result | Wall | CPU |
| --- | --- | --- | ---: | ---: |
| 1 | `SquarePacking` | 2,898 modules built; one killed for memory; exit 1 | 3,472 s | 9,490 s |
| 2 | `SquarePacking` | Lake killed for memory; nothing built | 89 s | 17 s |
| 3 | `SquarePacking.Finite.FineGrid.Certificate` alone | built; exit 0 | 73 s | 82 s |
| 4 | `SquarePacking` | the last six modules; exit 0, 24,061 jobs | 14 s | 24 s |

The 2,905 modules are 2,877 of `SquarePacking`, 14 of `Sqpack`, 7 of `AboveInt` and 7 of
`CenteredMaximal`; all 335 covering modules were built in pass 1. The build ran from
17:04:23Z to 18:12:21Z. The log has 17 warnings, all linter notes in the vendored
`vendor/evand/Sqpack/`, and no warning in `SquarePacking`.

The module that needed a third pass, `Finite/FineGrid/Certificate.lean`, is a kernel
decision over 280 literals.
It is outside the covering closure and its compiler peaked above 7.3 GiB.

### The Source’s Own Checks

| Check of the source’s workflow | Result here |
| --- | --- |
| `lean --run verification/Imports.lean`, the import graph read from source | exit 0, “Checked 2877 project modules.” |
| `lake env lean verification/Axioms.lean`, as written | exit 1, “failed to read file”: a container limit, see below |
| `lake env lean verification/Signatures.lean`, as written | exit 1, the same |
| the two files with line 1 narrowed, two runs each | **3,126 of 3,126 guards and 1,029 of 1,029 examples pass**; the 299 covering guards and the 105 covering examples pass in the first run |
| `bash verification/replay.sh --jobs 3` | exit 1: 29 modules replayed, then it stops at the root module `SquarePacking`, the same limit |
| the same replay program on every module, not stopping | 2,902 of 2,905 in one run; two were killed for memory and **both pass alone**; the root module cannot be loaded here and declares nothing |

**The limit.** A plain Lean file that imports the whole library maps about 66,000 files
into memory, and this container allows a process 65,530 mappings (`vm.max_map_count`). I
did not change that kernel setting.
Both check files begin `import SquarePacking`. I ran each twice with that one line
replaced and nothing else changed: once with every import of `SquarePacking.lean` except
`SquarePacking.CubePacking.Asymptotics`, and once with that module alone, which is the
import that brings in all of Mathlib.
A check counts as passed when it has no error in one of the two runs; Lean reports a
missing name as an error, so a check cannot pass where its theorem is absent.
Under the first list 3,057 guards and 1,024 examples pass; the other 69 and 5 pass under
the second, and none fails both.

The import check matters to claim (e): it asserts that `SquareCovering.Order`,
`Profile.Order`, `Comparison` and `Inverse.Deletions` do not import the `Sharp`
directory, which is the issue’s “the order bounds alone suffice for the disproof”.

**The replay.** The source’s `replay.py` starts one fresh `lean --stdin` per module,
which runs `LeanChecker.replayFromImports` on it: the kernel checks again every
declaration the module’s `.olean` holds, over the environment of its imports.
It stops at the first failure, and the first module in its order to fail is the root.
`r1535_replay.py` reads the same check program out of the source’s file at run time,
lists the modules by the same rule, and does not stop.
In its run 2,902 modules replayed.
`Finite.FineGrid.Certificate` and `Finite.Goebel.FixedFraction` exited on signal 9, the
kernel’s memory kill; the second was running beside the first and is in the covering
closure. Run alone, `FixedFraction` replayed in 2 s. `Certificate` was killed again
alone, and replayed in 39 s once the Mathlib build files outside its import closure had
been deleted from the memory file system, as the last Lean run of the session; its
process peaked near 8.5 GiB. So **2,904 of 2,905 modules replayed, each in some run, and
all 1,297 of the covering closure among them**. The root `SquarePacking.lean` holds 29
imports and a comment; there is nothing in it to replay.

## Axioms and Escapes

**Every theorem asked about rests on `[propext, Classical.choice, Quot.sound]`.**

| Check | Result |
| --- | --- |
| the source’s 299 covering guards | pass |
| `r1535_axioms.lean`: 82 theorems, those of the issue’s five linked files, the definitions’ basic lemmas and the packing theorems the comparisons call | 82 of 82 on the three axioms |
| `r1535_all_axioms.lean`: every constant of every project module in the covering closure, private ones included | 13,744 constants, 10,414 of them theorems, in 1,294 modules: the union of their axioms is the same three |
| text scan of the 1,297 files of the covering closure, comments and strings removed | 0 of 38 escape tokens: no `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `partial`, `csimp`, no `elab`, `macro`, `syntax` or `notation` |
| `set_option` in the covering closure | three, all `maxHeartbeats` (600,000, 1,200,000, 1,600,000) in `WastedSpace/SharpWaste/Spans/`; none in the 335 covering files |
| text scan of all 2,925 Lean files | 19 hits, none in the covering closure: one `run_cmd`, one `elab`, two `macro`, 15 notations, in `Finite/FineGrid`, `CubePacking` and `Deficiency/WallSequence`; `maxHeartbeats` 45 times, `maxRecDepth` 16, `linter.concreteInstances false` 53 |

Three of the 1,297 modules declare nothing and only import.
The covering files use `import all` 14 times, in `Lower/` and `Sharp/`; that opens
another module’s private declarations to a proof and is not a way around the kernel.

In this toolchain `#print axioms` reads an imported theorem’s axioms from what the
compiler recorded in the `.olean`, so the guard’s answer was computed by the build here.
Four controls show the guard can fail:

| Control | Expected | Got |
| --- | --- | --- |
| a false statement, $N(1) = 2$, closed by `sorry` in a plain file under the source’s guard form | exit 1 | exit 1, `sorryAx` named |
| the same in a compiled `module` file, guarded from a plain file through an import, the path every guard of the source takes | exit 1 | exit 1, `sorryAx` named two theorems away |
| the source’s guard for `extra_not_sqrt`, unchanged | exit 0 | exit 0 |
| the same with `Quot.sound` struck from the expected message | exit 1 | exit 1 |

## The Definitions

**Each definition unfolds to Mathlib in a few lines and none is degenerate on the range
the theorems use.** Lines are in `SquarePacking/` at the pin; `anchors` in the packet’s
`constants.json` checks 60 file-and-line citations of this review against the tree.

| Symbol | Lean | What it says |
| --- | --- | --- |
| a tile | `UnitSquare`, `closedTile` (`Geometry/Basic.lean:29`, `:64`) | a centre in $\mathbb R^2$ and a real angle; the tile is the closed set of points whose coordinates, after subtracting the centre and rotating by the angle, lie in $[-\tfrac12, \tfrac12]^2$ |
| the target | `rect L L` (`Geometry/Basic.lean:27`) | the closed square $[0, L]^2$ |
| a cover | `Covers` (`SquareCovering/Basic.lean:29`) | every point of the target is in some tile; no containment and no disjointness is asked, so tiles may overlap and cross the walls |
| orientation budget | `UsesAtMost tile b` (`Basic.lean:33`) | the set of values $4\theta_i \bmod 2\pi$ has at most $b$ elements, $b \in \mathbb N \cup \{\infty\}$; the values are chosen per cover |
| $N(L)$, $N^{(3)}(L)$ | `number ⊤ L`, `number 3 L` (`Basic.lean:152`) | the infimum in $\mathbb N$ of the $n$ for which $n$ tiles within the budget cover $[0,L]^2$ |
| $C(L)$ | `excess b L` (`Basic.lean:155`) | $N_b(L) - L^2$ as a real number |
| $\Delta$ | `(⌈L⌉₊ : ℝ) - L` | the natural-number ceiling, cast to the reals before the subtraction; $0$ at integers |
| $\Pi(k)$ | `enlargement b k` (`Enlargement.lean:85`) | the infimum in $\mathbb N$ of $\{N_b(k + \varepsilon) : \varepsilon > 0\}$ |
| $\Pi(k) - k^2$ | `extra b k` (`Strict.lean:25`) | as a real number |
| $S(n)$ | `side b n` (`Enlargement.lean:25`) | the supremum of $\{0\} \cup \{L > 0 : n \text{ tiles cover } [0,L]^2\}$ |
| $W(L)$ | `minimumWaste L` (`Geometry/Basic.lean:255`) | $L \cdot L$ minus the largest number of unit squares that pack in $[0,L]^2$: closed tiles inside, open tiles pairwise disjoint |
| $s(n)$ | `minimumSide n` (`Deficiency/Basic.lean:77`) | the infimum of the sides $x \ge 0$ whose square packs $n$ tiles |
| distance to the integers | `integerDistance x` (`WastedSpace/UniformWaste.lean:21`) | $\lvert x - \operatorname{round} x \rvert$ |
| $K$ | `Sharp.coefficient` (`Sharp/Minimum.lean:17`) | `20 / (3 : ℝ) ^ (3 / 5 : ℝ)`, with $K^5 = 20^5/27$ proved; $10.345637159435 < K < 10.345637159436$ |
| the three ranges | `envelope`, `profile` (`Profile/Envelope.lean:19`, `:23`) | $\min\{L\Delta,\ \max\{L^{6/11}\Delta^{3/11},\ L^{3/5}\Delta^{2/5}\}\}$ |

What makes these the intended objects, each checked by an example that compiles
(`r1535_instances.lean`):

- **The infima and suprema are attained, not junk.** `number_attained`: for a budget
  $b \ge 1$, $N_b(L)$ tiles do cover.
  `number_le_iff`: for $L \ge 0$, $N_b(L) \le n$ exactly when $n$ tiles cover.
  Example D1 unfolds that to Mathlib alone: $n$ centres and $n$ angles such that every
  $(x, y)$ with $0 \le x, y \le L$ satisfies the two absolute-value inequalities of some
  tile. `enlargement_isLeast`: $\Pi(k)$ is the least element of its set, and
  `enlargement_stable` gives a $\delta > 0$ with $N(k + \varepsilon) = \Pi(k)$ for all
  $0 < \varepsilon \le \delta$, so “the fewest tiles that cover a side strictly greater
  than $k$” is exactly what it is.
  `side_attained` does the same for $S(n)$, $n \ge 1$.
- **Every exponent is a real number.** With numeral types shown, Lean prints
  `L ^ (3 / 5 : ℝ)`, `(10 : ℝ) ^ (13 : ℕ)` and `((↑⌈L⌉₊ : ℝ) - L) ^ (2 / 5 : ℝ)`. No
  exponent is a natural-number quotient, which would be zero, and no subtraction is
  truncated.
- **Small cases come out right.** $N(1) = 1$, $N^{(3)}(2) = 4$, $3 \le N(\tfrac32) \le
  4$, $2 \le \Pi(1) \le 4$, and at every positive integer $k$ the excess, $\Delta$ and
  the profile are all zero.
- **The degenerate values lie outside every theorem.** $N(0) = 1$. For $L < 0$ the
  target is empty and $N(L) = 0$, so the “excess” is negative; for a budget of zero no
  cover exists and `number 0 1 = 0`, the infimum of the empty set.
  Every theorem of record assumes $b \ge 1$, or fixes $b = 3$ or $b = \top$, and assumes
  $L \ge 1$ or is stated at infinity.
  Bases of real powers are $L \ge 1$, $\Delta \ge 0$ or a natural number, never
  negative.
- **The asymptotic symbols hide no sign.** Mathlib’s $O$, $\Theta$ and $o$ compare
  norms; $C(L) \ge 0$ for $L \ge 0$ (`excess_nonneg`) and $\Pi(k) - k^2 \ge 1$
  (`one_le_extra`), so the norms are the quantities.
- **Three orientations are three per cover.** The three values of $4\theta \bmod 2\pi$
  may differ from one side $L$ to the next, as the source’s guide says (“chosen afresh
  for each target”). The theorems do not claim three fixed directions.

## Statement Audit

Each statement below is the source’s text at the pin; `receipts/statements.txt` has
Lean’s own printing of 67 statements, and of 21 of them again with types shown.

### (a) The Three-Fifths Upper Bound

```lean
-- SquareCovering/Construction/UpperBound.lean:69, :86
theorem three_orientation_upper (hL : 1 ≤ L) :
    let δ := (⌈L⌉₊ : ℝ) - L
    excess 3 L ≤ min (3 * L * δ)
      (614400 * max (√L) (L ^ (3 / 5 : ℝ) * δ ^ (2 / 5 : ℝ)))
theorem excess_three_fifths_upper {b : ℕ∞} (hb : 3 ≤ b) (hL : 1 ≤ L) :
    excess b L ≤ 614400 * L ^ (3 / 5 : ℝ)
```

**Stronger than the claim, and as the source states it.** The issue says $O(L^{3/5})$
“uniformly in the side length, even with at most three orientations”.
Lean gives an explicit constant for every real $L \ge 1$ and every budget $b \ge 3$,
$b = \top$ included, with no “sufficiently large”.
In elementary form, compiled here: for every real $L \ge 1$,
$N^{(3)}(L) \le L^2 + 614400\,L^{3/5}$. The constant 614400 is as the manuscript’s
“Formal proofs” section and the source’s guide state it.

### (b) The Three Ranges

```lean
-- SquareCovering/Profile/Order.lean:110, :78; Profile/Envelope.lean:115
theorem profile_theta : excess ⊤ =Θ[atTop] profile
theorem profile_lower :
    ∃ C > (0 : ℝ), ∀ {b : ℕ∞} {L : ℝ}, 1 ≤ b → 1 ≤ L → profile L ≤ C * excess b L
theorem profile_upper {L : ℝ} (hl : 10 ^ 80 ≤ L) :
    excess ⊤ L ≤ 3000000000000 * profile L
```

**The same as the claim.** $\Theta$ at infinity over real $L$ means one pair of
constants for all large $L$ whatever $\Delta$ is, which is the manuscript’s “uniformly
for large nonintegral $L$”; at integers both sides are zero.
`Profile.first`, `middle` and `last` identify the profile with $L\Delta$,
$L^{6/11}\Delta^{3/11}$ and $L^{3/5}\Delta^{2/5}$ on $\Delta \le L^{-5/8}$,
$L^{-5/8} \le \Delta \le L^{-3/7}$ and $\Delta \ge L^{-3/7}$, the transitions the issue
names. Two limits of scope, both stated by the source: the lower half holds for every
budget $b \ge 1$ and every $L \ge 1$, while the upper half is for unrestricted covers
only and is proved from $L \ge 10^{80}$ with the constant $3 \times 10^{12}$. For three
orientations the upper bound is `three_orientation_upper`, with $\sqrt L$ in the
maximum, which is the manuscript’s Theorem 2.

### (c) The Sharp Law

```lean
-- SquareCovering/Sharp/Limits.lean:66, :44, :27; Sharp/Upper.lean:21
theorem sharp_additive :
    (fun L : ℝ => excess ⊤ L -
      Sharp.coefficient * (L ^ (3 / 5 : ℝ) * (⌈L⌉₊ - L) ^ (2 / 5 : ℝ))) =o[atTop]
      (fun L : ℝ => L ^ (3 / 5 : ℝ))
theorem sharp_relative {α : Type*} {l : Filter α} {L : α → ℝ}
    (hl : Tendsto L l atTop)
    (apart : Tendsto (fun i => (⌈L i⌉₊ - L i) * L i ^ (3 / 7 : ℝ)) l atTop) :
    Tendsto (fun i => excess ⊤ (L i) /
      (L i ^ (3 / 5 : ℝ) * (⌈L i⌉₊ - L i) ^ (2 / 5 : ℝ))) l (𝓝 Sharp.coefficient)
theorem sharp_lower {ε : ℝ} (pe : 0 < ε) :
    ∀ᶠ L : ℝ in atTop, 1 ≤ (⌈L⌉₊ - L) * L ^ (3 / 7 : ℝ) →
      (Sharp.coefficient - ε) * (L ^ (3 / 5 : ℝ) * (⌈L⌉₊ - L) ^ (2 / 5 : ℝ)) ≤
        excess ⊤ L
theorem sharp_upper {L : ℝ} (hl : 1 ≤ L) :
    excess ⊤ L ≤ Sharp.coefficient * (L ^ (3 / 5 : ℝ) * (⌈L⌉₊ - L) ^ (2 / 5 : ℝ)) +
      10 ^ 13 * L ^ (11 / 20 : ℝ)
```

**The same as the claim.** `sharp_additive` is the issue’s display: for every
$\varepsilon > 0$, for all large real $L$,
$\lvert C(L) - K L^{3/5}\Delta^{2/5} \rvert \le \varepsilon L^{3/5}$, integers and both
transition ranges included.
`sharp_relative` is “the error is $o(L^{3/5}\Delta^{2/5})$ whenever
$\Delta L^{3/7} \to \infty$”, for any family of sides and any filter.
`sharp_upper` is the manuscript’s formal statement, for every $L \ge 1$ with the
remainder $10^{13} L^{11/20}$, as stated.
The sharp law is for unrestricted covers; no theorem gives the constant for three
orientations, and the issue claims none.

### (d) Covering Against Packing

```lean
-- SquareCovering/SharpComparison.lean:48, :32, :92; Comparison.lean:22, :32
theorem half_integer_asymptotics :
    (fun k : ℕ => excess ⊤ (k + 1 / 2)) ~[atTop]
      (fun k : ℕ => minimumWaste (k + 1 / 2)) ∧
    (fun k : ℕ => minimumWaste (k + 1 / 2)) ~[atTop]
      (fun k : ℕ => 10 * (2 / 3 : ℝ) ^ (3 / 5 : ℝ) * (k : ℝ) ^ (3 / 5 : ℝ))
theorem fraction_comparison {r : ℕ → ℝ} {c : ℝ} (hc : c ∈ Ioo (0 : ℝ) 1)
    (lim : Tendsto r atTop (𝓝 c)) :
    (fun k => excess ⊤ (k + r k)) ~[atTop] (fun k => minimumWaste (k + r k)) ∧
    (fun k => minimumWaste (k + r k)) ~[atTop]
      (fun k : ℕ => Sharp.coefficient * (1 - c) ^ (2 / 5 : ℝ) * (k : ℝ) ^ (3 / 5 : ℝ))
theorem relative_comparison {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ioo (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop) :
    (fun k => minimumWaste (k + r k)) ~[atTop]
      (fun k => min (2 * k * r k + r k ^ 2) (excess ⊤ (k + r k)))
theorem excess_le_waste {δ : ℝ} (hd : 0 < δ) :
    ∃ C > (0 : ℝ), ∀ᶠ L : ℝ in atTop, δ ≤ integerDistance L →
      ∀ {b : ℕ∞}, 3 ≤ b → excess b L ≤ C * minimumWaste L
theorem waste_le_excess {δ : ℝ} (hd : 0 < δ) :
    ∃ C > (0 : ℝ), ∀ᶠ L : ℝ in atTop, δ ≤ integerDistance L →
      ∀ {b : ℕ∞}, 1 ≤ b → minimumWaste L ≤ C * excess b L
```

**The half-integer display is the same; the uniform asymptotic has a different shape.**
`half_integer_asymptotics` is the issue’s
$C(k+\tfrac12) \sim W(k+\tfrac12) \sim 10(2/3)^{3/5}k^{3/5}$ word for word, and
$K \cdot (\tfrac12)^{2/5} = 10(2/3)^{3/5}$ exactly, between $7.840526816831$ and
$7.840526816832$. `excess_le_waste` and `waste_le_excess` are a uniform two-sided
comparison: for each $\delta > 0$, constants that work for every large $L$ at distance
at least $\delta$ from the integers.
The asymptotic equivalence $C \sim W$ is stated only along sequences $k + r_k$: with
$r_k \to c \in (0,1)$ in `fraction_comparison`, and for any $r_k \in (0,1)$ with
$(1 - r_k)k^{3/7} \to \infty$ in `relative_comparison`. The issue’s “uniformly away from
the integers” is the statement that for every $\delta, \varepsilon > 0$ and all large
$k$, every $r \in [\delta, 1 - \delta]$ has
$\lvert W(k + r) - C(k + r) \rvert \le \varepsilon\, C(k + r)$. That follows from
`relative_comparison` and `excess_three_fifths_upper` by choosing a worst $r$ for each
$k$. `r1535_uniform_comparison` in the packet is that derivation in Lean, on the same
three axioms, so the claim is proved; the source does not state it.

The comparison is not claimed near integers, and Lean says why: `inverse_square_waste`
gives $W(k + k^{-2}) = 2/k + k^{-4}$ for $k \ge 3$, and `inverse_square_contrast` gives
$C(k + k^{-2})/k^{3/5} \to K$.

### (e) Strict Enlargement and the Conjecture

```lean
-- SquareCovering/GridThresholds.lean:50; Sharp/Enlargement.lean:19;
-- Order.lean:48, :36; Strict.lean:69
theorem grid_thresholds :
    extra ⊤ ~[atTop] (fun k : ℕ => Sharp.coefficient * (k : ℝ) ^ (3 / 5 : ℝ)) ∧
    (fun k : ℕ => Sharp.coefficient * (k : ℝ) ^ (3 / 5 : ℝ)) ~[atTop]
      (fun k : ℕ => 2 * k * (minimumSide (k ^ 2 + 1) - k)) ∧
    (fun k : ℕ => 2 * k * (minimumSide (k ^ 2 + 1) - k)) ~[atTop]
      (fun k : ℕ => minimumSide (k ^ 2 + 1) ^ 2 - (k : ℝ) ^ 2)
theorem extra_limit :
    Tendsto (fun k : ℕ => extra ⊤ k / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (𝓝 Sharp.coefficient)
theorem extra_not_sqrt {b : ℕ∞} (hb : 1 ≤ b) :
    ¬ extra b =O[atTop] (fun k : ℕ => √(k : ℝ))
theorem extra_theta {b : ℕ∞} (hb : 3 ≤ b) :
    extra b =Θ[atTop] fun k : ℕ => (k : ℝ) ^ (3 / 5 : ℝ)
theorem extra_sqrt_lower :
    ∃ c > (0 : ℝ), ∀ {b : ℕ∞} {k : ℕ}, 1 ≤ b → 1 ≤ k → c * √(k : ℝ) ≤ extra b k
```

**The same as the claim.** `grid_thresholds` is the issue’s three-way equivalence, and
`extra_equivalent_area` extends the last term to $s(k^2 + m)^2 - k^2$ for every
eventually positive $m = o(k^{3/5})$. `extra_not_sqrt` says: for every budget $b \ge 1$,
there is no constant $C$ with $\Pi_b(k) - k^2 \le C\sqrt k$ for all large $k$. It is in
`Order.lean`, whose closure has no `Sharp` and no `WastedSpace` module.

## The Conjecture as Published

The issue cites `https://www.wfnmc.org/mc20101.pdf#page=10`. Fetched once on
2026-12-31T17:08:13Z: 213,940 bytes, 12 pages, SHA-256
`9bc3813f50d17f410565292498d2fb57e4669a06a2d1a72239c13c3b51357aa9`. It is Alexander
Soifer, “Building a Bridge III: from Problems of Mathematical Olympiads to Open Problems
of Mathematics”, *Mathematics Competitions* 23(1), 2010, pp.
27–38. The file states no open licence and is not retained.
Page 10 of the file is printed page 36.

Printed page 36:

> Right after the Cover-Up Problem 1, I created the *Cover-Up Squared Problem*.
> Naturally, a square of side $n$ can be covered by $n^2$ unit squares.
> When, however, I let the side length increase merely to $n + \varepsilon$, I found a
> new open problem:
> 
> **Cover-Up Squared Problem 5.** [13]. Find the smallest number $P(n)$ of unit squares
> that can cover a square of side length $n + \varepsilon$.

and, after the earlier bounds, “**Karabash-Soifer’s Theorem 14.** [15].
$P(n) = n^2 + O(n^{7/11})$.” Printed page 37:

> The Cover-Up Squared Problem remains open, both in search for the asymptotically
> lowest possible solution and for exact values for small $n$. Mitya and I have
> conjectured:
> 
> **Cover-Up Square Conjecture 14.** [15]. $P(n) = n^2 + \Theta(n^{1/2})$.
> 
> We write $f(n) = \Theta(g(n))$ if asymptotically $f(n)$ and $g(n)$ are of the same
> order, i.e., $f(n) = O(g(n))$ and $g(n) = O(f(n))$.

Reference [13] is Soifer, “Cover-Up Squared”, *Geombinatorics* XIV(4), 2005, 221–226;
[15] is Karabash and Soifer, “Note on Covering Square with Equal Squares”,
*Geombinatorics* XVIII(1), 2008, 13–17.

**What Lean negates.** The conjecture is a two-sided order statement about $P(n) - n^2$.
`extra_not_sqrt` negates its upper half, $P(n) - n^2 = O(\sqrt n)$. `extra_sqrt_lower`
proves its lower half, $\sqrt n = O(P(n) - n^2)$. So the conjecture is false, and false
in one direction: the cost of a strict enlargement is of order $n^{3/5}$
(`extra_theta`), with constant $K$ (`extra_limit`), and $n^{3/5}/\sqrt n = n^{1/10}$ is
unbounded.

**Is $P(n)$ the quantity Lean measures?** On the natural reading, yes, and on the others
the disproof still holds.

- **The article does not quantify $\varepsilon$.** The natural reading is the count for
  every sufficiently small $\varepsilon > 0$, which is $\Pi(n)$: `enlargement_stable`
  shows the count is constant on an interval $(n, n + \delta]$.
- **Any other positive $\varepsilon$ only raises the count.** $N$ is monotone, so
  $N(n + \varepsilon) \ge \Pi(n)$ for every $\varepsilon > 0$. An example in the packet
  proves from `extra_not_sqrt` that for every sequence of positive increments
  $\varepsilon(k)$, fixed or shrinking, $N(k + \varepsilon(k)) - k^2$ is not
  $O(\sqrt k)$.
- **The model is the permissive one.** Lean’s tiles may turn, overlap and overhang.
  The article’s Figure 12 shows an upright grid beside tilted columns of unit squares
  that cross the boundary, and a model that forbade any of the three would only raise
  $P(n)$. Open against closed tiles does not change $\Pi$: shrinking a cover by a factor
  close to one turns closed tiles into subsets of open ones and still covers a side
  above $n$.
- **The same holds with one orientation budget or three.** `extra_not_sqrt` is for every
  $b \ge 1$.

**What was not read.** The conjecture’s original source is [15], the 2008
*Geombinatorics* note, which is not online and not in this project’s archive.
Soifer’s article is by one of its two authors and attributes the statement to [15]; this
review compared Lean with the article and with nothing earlier.
The article’s Theorem 14, $P(n) = n^2 + O(n^{7/11})$, agrees with what the retained
[Chung and Graham 2009](../../../packing/resources/papers/chung-graham-2009-packing-equal-squares-into-a-large-square.raw.md)
reports of Karabash and Soifer.

## Bearing on the Record

This section says which Lean statement meets which line of the record.
It changes no record, and what the record should then say is
[the owner’s](#questions-for-the-owner).

| On `main` | Lean at `098ae00` | Relation |
| --- | --- | --- |
| Q-008, first half: is $C(x) = O(x^{3/5})$ for all $x$? | `excess_three_fifths_upper`: $C_b(x) \le 614400\,x^{3/5}$ for every $x \ge 1$, $b \ge 3$ | answers it, yes, for every $x \ge 1$; below $1$ the question has no content, see under the table |
| Q-008, second half: is $C(x) = \Theta(W(x))$ on domains bounded away from integers, such as $x = k + \tfrac12$? | `excess_le_waste` and `waste_le_excess` for each $\delta > 0$; `half_integer_comparison` | answers it, yes, in exactly that form |
| the same, sharpened | `half_integer_asymptotics`, `fraction_comparison` | $\Theta$ becomes $\sim$, with the common constant $K(1-c)^{2/5}$ |
| G-021: $C(x) \le (16\sqrt2 + 38)\,x^{5/8}$ for sufficiently large $x$, “best valid upper bound on record” | `excess_three_fifths_upper`, `sharp_upper` | a smaller exponent, with explicit constants and no “sufficiently large”; numerically smaller only beyond $x \approx 10^{160}$ and $10^{150}$ |
| G-021’s note: “no valid $O(x^{3/5})$ proof for covering waste $C(x)$ is on record” | `excess_three_fifths_upper` | such a proof now exists in Lean and was replayed here |
| G-021’s note: unrestricted $C = \Theta(W)$ is false, at $x = k + k^{-2}$ | `inverse_square_waste`, `inverse_square_contrast` | the note’s example, formalized, with the same value $2/k + k^{-4}$ |
| no line of the record | `profile_theta`, `sharp_additive`, `grid_thresholds`, `extra_not_sqrt`, the inverse law `side_additive`, `deletion_bounds` | new: the record holds no lower bound and no order for $C$, and no statement of the Karabash–Soifer conjecture |

**“For all $x$” can only mean $x \ge 1$.** $N(0) = 1$ and $N(1) = 1$ are compiled here
and `number_mono` makes $N$ monotone, so $C(x) = 1 - x^2$ on $[0, 1]$, which tends to
$1$ as $x \to 0$ while $x^{3/5} \to 0$. No bound $c\,x^{3/5}$ holds down to zero, for a
reason that has nothing to do with the problem.
Lean’s hypothesis $L \ge 1$ is the natural range, and Q-008 read as a statement at
infinity is answered with room to spare.

**The two constants are as stated.** $614400$ is in `three_orientation_upper` and
`excess_three_fifths_upper` for every $L \ge 1$; $10^{13} L^{11/20}$ is the remainder of
`sharp_upper` for every $L \ge 1$. Neither is a small number ([F3](#findings)).

**The packing rows.** A-047 to A-050 cite `67b915f` and `fb09846`. This build is of
`098ae00` and of no earlier tree.
It includes the packing theorems the comparisons call, `first_extra_limit`,
`moving_fraction_waste_limits`, `relative_waste` and `minimumWaste_away_from_integers`,
which are among the 82 printed on the three axioms.

## Findings

None is an error in a theorem.

- **F1. The uniform $C \sim W$ of the issue is not a Lean statement.** The issue says
  “asymptotic to the packing waste $W(L)$ uniformly away from the integers”.
  `SharpComparison.lean:32` and `:92` state it along sequences.
  The uniform form follows and is derived in the packet (`r1535_uniform_comparison`). A
  theorem of that shape in the source would let the claim be cited as stated.
- **F2. One statement of the second manuscript has no Lean theorem.** “The set of
  subsequential limits of $C(L)/L^{3/5}$ is exactly $[0, K]$”
  (`papers/the-leading-cost-of-covering-a-square.tex`, the comparison section).
  It follows from `sharp_additive` and `moving_fraction_excess_limit`
  (`Sharp/Fractions.lean:59`), since $K\Delta^{2/5}$ takes every value of $[0, K]$; that
  step was not machine-checked.
- **F3. The explicit constants say nothing below astronomical sides.**
  $614400\,L^{3/5} < 3L$, the grid’s bound, only for $L > 1.898 \times 10^{13}$, and
  $10^{13} L^{11/20} < 3L$ only for $L > 6.74 \times 10^{27}$. Against G-021’s
  $60.627\,x^{5/8}$ the two bounds are smaller only beyond $x = 10^{160.2}$ and
  $10^{149.6}$. The upper half of `profile_theta` is proved from $L \ge 10^{80}$ with
  the constant $3 \times 10^{12}$ (`Profile/Order.lean:113`), and `deletion_bounds` from
  $k \ge 10^{80} + 1$ with $2 \times 10^{27}$ (`Inverse/Deletions.lean:54`). The source
  says so (“deliberately coarse”, `Sharp/Upper.lean:20`). These are true statements;
  they are asymptotic results with a constant attached, and a row should not present
  them as practical bounds.
- **F4. The manuscripts are not what Lean checks.** Both say “The formal proofs use
  finite estimates and make some different choices of parameters”, and the guide says
  the Lean proofs use “no external computations, cited estimates or manuscript-only
  steps”. So the Lean development is a separate proof of the same theorems, and reading
  it is not a review of the manuscripts.
- **F5. The CI run could not be read.** The issue says “All 34 CI jobs passed” and links
  run 52968689716. This session’s network serves the GitHub API for this repository
  only; one request was refused and no other route was tried.
  Stated, not checked.
- **F6. The original source of the conjecture is not on record.** See
  [above](#the-conjecture-as-published).

## What Did Not Go to Plan

All six are facts about this container, or about my use of it.
The packet’s README gives the programs for each.

1. **Disk.** About 3 GiB was free, less than Mathlib’s unpacked build of 6.8 GiB. That
   build directory was a symbolic link into a memory file system; nothing else left the
   scratch directory. Lake’s per-module `setup.json` files, 1.5 MB each and read once,
   were deleted three minutes after use by a guard loop, and four static libraries of
   the toolchain that only linking needs were removed.
2. **Memory.** The memory file system counts against the session’s limit of 13.4 GiB.
   `Finite/FineGrid/Certificate.lean` was killed at 5.6 GiB in pass 1 and, alone, at 6.0
   GiB in pass 2. For pass 3 the 95,550 Mathlib build files outside that module’s import
   closure, 4.9 GiB, were moved into a compressed archive, and they were restored before
   pass 4, where Lake found every module but the last six up to date.
3. **The mapping limit**, as [above](#the-sources-own-checks): the two check files ran
   under two import lists, and the replay with this review’s driver.
4. **A mistake of mine, caught.** The first two-list run stopped at Lean’s default cap
   of 100 errors and my report read the unreached lines as passes.
   The run was repeated with the cap lifted, and the report now refuses a truncated
   output.
5. **Two modules were killed during the replay** and passed when run again, one alone
   and one alone with less in memory, as [above](#the-sources-own-checks).
   A module counts as replayed here if it passes in some run.
6. **The root module was not replayed.** `SquarePacking.lean` is 29 imports and a
   comment and declares nothing.

## What Remains for Later Slices

**If the definitions are right, the Lean proofs make the manuscripts’ proofs unnecessary
for the theorems Lean states.** A second slice is then about the definitions and about
what Lean does not state, and not about re-deriving 152,359 lines.

- **A second reader of the definitions.** This reading is by one AI reviewer.
  The trust it carries is in [The Definitions](#the-definitions) and in the 32 examples;
  a human or a second model should read the same 15 definitions and the five statements
  cold.
- **The manuscripts.** Not read beyond the theorem statements: 1,115 and 2,154 lines of
  TeX. Their proofs matter only where they claim more than Lean: F2, any constant, and
  the proof ideas a reader would cite.
  Whether they need their own review is the owner’s.
- **The source’s other checks.** `verification/external/square-covering/three_angles.py`
  and `blocks.py`, which sample pieces of the constructions, and the workflow’s other
  jobs were not run. The guide says the Lean proofs do not depend on them.
- **The library outside the covering closure.** It was built, guarded and replayed here
  as part of the whole, and its statements were not read in this slice.
- **The 2008 note [15]**, if a copy can be had.
- **Retention.** The source is not retained on `main`.

## Cost

| Step | Wall | CPU |
| --- | ---: | ---: |
| toolchain, packages and Mathlib’s cache | 68 s | 142 s |
| the build, four passes, three cores | 3,648 s | 9,614 s |
| setting Mathlib files aside and restoring them | about 200 s | about 450 s |
| the source’s checks under two import lists | 366 s | 380 s |
| the kernel replay of all modules, three workers, and the two re-runs | 1,994 s | 5,622 s |
| probes, controls, scans and failed first attempts | not summed | about 600 s |
| **total** |  | **about 16,800 s, 4.7 CPU-hours** |

The toolchain download was not timed and is not in the first row.
Of the third row, the archive step was timed, at 120 s of wall and 358 s of CPU; the
verification and the restore were not, and the row is an estimate.
The last row is an estimate too: it holds the probes that were run several times while
they were being written, the mapping counts, the source listing taken twice and the
first, truncated two-list run.
This repository’s own validation is not counted.

The budget for this lane was 12 CPU-hours and the item’s cap is 40. The watch read and
the intake entry that preceded this lane built and ran nothing.

## Questions for the Owner

This lane decides none of them.

1. **Is a covering result registered, and as what?** The register is of packing.
   These are theorems on an adjacent problem that G-021 and Q-008 already carry.
   Are they A-rows, a revision of G-021, a new general theorem, or outside the register?
2. **How are Q-008 and G-021 revised?** Lean answers both halves of Q-008 as asked and
   gives a smaller exponent than G-021. Does Q-008 close, and does G-021 keep Wang, Dong
   and Li’s bound beside the new one, given [F3](#findings)?
3. **What rung does a replayed Lean proof earn here?** The build, the guards, the axiom
   sweep and the replay are in the packet for `098ae00`, a build here.
   The definitions were read by one AI reviewer.
   [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds) asks
   for a retained build receipt, an axiom receipt and an audit of statement fidelity; is
   this packet with this review that record, and is a second definition reading owed
   first?
4. **Do the manuscripts need their own review?** For the theorems Lean states, their
   proofs are not needed.
   They are the readable account, and F2 is theirs alone.
5. **Is the disproof of the Karabash–Soifer conjecture recorded, and how?** The record
   has no statement of the conjecture.
   The published form was checked against Soifer’s 2010 article, not against the 2008
   note.
6. **Credit and disclosure.** The issue asks: “Please credit Hakan Karakuş.
   I used ChatGPT and Codex in developing the arguments and formalizing them in Lean.”
   Both manuscripts say they were “prepared with AI assistance”.
   The issue credits the methods to #1491, the Hexagon manuscript and X. Li’s work in
   #1506. How are these recorded?
7. **Do the packing rows move?** A-047 to A-050 are pinned at `67b915f` and `fb09846`.
   The base definitions are unchanged at `098ae00` and 34 `SharpWaste` files are not.
   Does any row’s pin move to the commit that was built here?
8. **Is the source retained**, and who answers the author?
   The issue had no comment when it was read, and this lane posted nothing.

## Questions for the Author

1. Would you add a theorem with the shape of the issue’s sentence, $C \sim W$ uniformly
   on sides at distance at least $\delta$ from the integers?
   `r1535_uniform_comparison` in the packet is one way.
2. Is a Lean statement of the limit set $[0, K]$ planned?
3. Have you seen the 2008 *Geombinatorics* note, and is the conjecture there the one
   Soifer’s article prints?
4. Was run 52968689716 at `098ae00` exactly?
5. Are smaller constants than $614400$ and $10^{13}$ within reach of the same proofs?

## What I Ran

| Run | Printed | CPU |
| --- | --- | ---: |
| `r1535_setup.sh`: elan, Lean 4.36.0, nine packages, Mathlib’s cache | exit 0; 9,117 cache files | 142 s |
| `r1535_build.sh`, four times, offline | exits 1, 137, 0, 0; 2,905 modules; 24,061 jobs | 9,614 s |
| `r1535_probe.sh source`: the source’s three check files as written | 0, 1, 1 | 8 s |
| `r1535_two_imports.py` and `r1535_probe.sh two` | 3,126 of 3,126 guards, 1,029 of 1,029 examples | 380 s |
| `r1535_probe.sh replay`: the source’s `replay.sh` | exit 1 at the root module, 29 replayed | 80 s |
| `r1535_replay.py`: the same check on every module, then on the two killed for memory | 2,902 of 2,905, then 2 of 2; the root module fails to load | 5,622 s |
| `r1535_axioms.lean`, `r1535_all_axioms.lean` | 82 of 82; 13,744 constants; three axioms | 9 s |
| `r1535_statements.lean` | 67 statements, 21 of them typed, 34 definitions | 4 s |
| `r1535_instances.lean` | exit 0; 32 examples and one theorem | 7 s |
| the four controls | `sorry` exit 1; `sorry` across an import exit 1; the source’s guard exit 0; the guard with an axiom struck exit 1 | 12 s |
| `r1535_scan.py`, `r1535_closure.py`, `r1535_constants.py` | 0 escape tokens in the closure; 60 of 60 anchors | seconds |

## Reproduction

The packet’s
[README](../../../packing/resources/web/karakus-1535-review-2026-12-31/README.md) gives
the commands in order, from a clone of the source at `098ae00`, what each printed, and
what a container with more disk and a higher mapping limit can skip.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
