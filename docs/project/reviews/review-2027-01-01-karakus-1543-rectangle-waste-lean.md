# Hakan Karakuş’s Two-Sided Rectangle Waste Bound at `da42491` (#1543): Stage 4 Review, First Slice, the Lean Track

**Date:** 2027-01-01 UTC. **Subject:** issue
[#1543](https://github.com/jlevy/squares/issues/1543), “Two-sided rectangle waste
without Nagamochi’s Lemma 1 (Q-009)”, opened 2027-01-01T13:27:17Z by Hakan Karakuş
(`Hakkush-07`), and the commit it pins,
[Hakkush-07/square-packing@da42491d](https://github.com/Hakkush-07/square-packing/tree/da42491d5415c590f08bab2ddeb1d154b51b87f9).

**Reviewed at:** `main` at `90f469ffc3`, where the issue is entered at triage pending
with three result keys and nothing registered,
[Q-009](../../../packing/frontier/open-questions.yaml) is an open question, and
[E-001](../../../packing/frontier/general-theorems.yaml) records Nagamochi’s Lemma 1 as
false and his Theorem 1 as unproved; and the source at
`da42491d5415c590f08bab2ddeb1d154b51b87f9`. The record was read at `0ba22730e7`, before
that entry landed, and the frontier files are the same at both.

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane `lane-r1543` of the intake
pass of 1 January 2027 (bead `think-vciu`). This is the first slice of the stage 4
review and it is not blind: the issue, the record on `main` and the source’s own guide
were read before the Lean files.
It builds the Lean library, runs the source’s checks, and reads the definitions and the
exported statements against the issue, the record and Nagamochi’s theorem as published.
**It does not read the proof**, and it ran none of the source’s Python or C++ checks.
Issues [#1544](review-2027-01-01-karakus-1544-cube-fixed-deletion-lean.md) and
[#1545](review-2027-01-01-karakus-1545-piercing-density-lean.md) pin the same commit and
were reviewed in the same lane on the same build; the three reviews share one packet,
[`packing/resources/web/karakus-1543-1545-review-2027-01-01/`](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md).
This is not a human oversight record, and it decides no class, rung, credit or
registration. Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**The library at `da42491` builds here, each of the three displayed claims of the issue
is a Lean theorem that rests on `propext`, `Classical.choice` and `Quot.sound` alone,
and $\nu$ and $\Delta$ are Nagamochi’s.** All 2,952 modules compiled offline in one
pass. Every one of the 3,250 guards of your `verification/Axioms.lean` and the 1,109
examples of `verification/Signatures.lean` passes, run under three import lists because
of a limit of this container, and the kernel replay passes for 2,951 of the 2,952
modules, all 94 of the import closure of `WastedSpace/TwoSided.lean` among them.
I found no error in a statement.

| Claim of the issue | Lean theorem at the pin | Lean against the issue | Status |
| --- | --- | --- | --- |
| (a) for every fixed $K > 0$ and all sufficiently large real $a, b$: $\nu(a,b) < ab - K(\Delta(a) + \Delta(b))$, with no restriction on the aspect ratio | `strict_rectangle_arbitrary_multiple` | the same: for each $K > 0$ there is $B$ such that the inequality holds whenever $a \ge B$ and $b \ge B$ | proved in Lean, replayed here, statement read |
| (b) $K = 1$ is Q-009 | `strict_rectangle_sum` | the same, and it is the question as the record asks it; it is not Nagamochi’s Theorem 1, which is for all $a, b \ge 2$ | proved in Lean, replayed here, statement read |
| (c) $ab - \nu(a,b) \ge c \min\lbrace T, T^{3/8}\rbrace$, $T = \max\lbrace b\Delta(a), a\Delta(b)\rbrace$, for all real $a, b > 0$ | `two_sided_rectangle_waste` | the same, with one $c > 0$ for all $a, b > 0$; $c$ is not given a value | proved in Lean, replayed here, statement read |
| (d) “The proof gives no numerical cutoff. It leaves open whether $K = 1$ works for every $a, b \ge 2$.” | none needed | true of the Lean statements: $B$ and $c$ are bound by $\exists$ and no theorem names a value | a statement of limits, confirmed by reading |

- **The theorem answers the question the record asks and leaves Nagamochi’s theorem
  where it was.** Q-009 asks whether the sum inequality holds “for large $a, b$”, and
  `strict_rectangle_sum` says it does.
  Nagamochi’s Theorem 1 claims it for all real $a, b \ge 2$; between 2 and the unnamed
  $B$ nothing is proved, and no value of his lower bound for $s(N)$ at a given $N$
  follows ([F1](#findings)).
- **The step from the uniform bound to any fixed multiple is in the issue and in the
  proof, and not in a theorem.** I stated it and derived it in Lean from
  `two_sided_rectangle_waste`: for all $a, b \ge 1$,
  $ab - \nu(a,b) \ge c\,\min(a,b)^{3/8}\,(\Delta(a) + \Delta(b))$. It shows what a
  cutoff would take: a value for $c$ ([F2](#findings)).
- **The degenerate readings are harmless.** The sum inequality is false at $a = b = 1$,
  so a threshold is needed, and no threshold serves every $K$ at once; both are compiled
  examples here. $\Delta$ is written with the natural-number ceiling, which is the
  ordinary one for $a \ge 0$ ([F3](#findings)).
- **What this slice did not do.** I did not read the proof, which is 94 modules and
  17,437 lines of Lean under the three theorems, or the earlier paper the issue cites.
  I did not read your CI run, which this session’s network does not serve.

## Scope and Protocol

A Lean proof that compiles on standard axioms settles the theorem it states.
What it leaves to a reader is whether the theorem is the claim: whether
`strictRectPackingNumber` and `leftFract` are the $\nu$ and $\Delta$ of the issue and of
Nagamochi’s paper, whether “sufficiently large” is quantified as the issue says, and
whether a statement is true for a degenerate reason.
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
   each definition printed, and 13 examples and 5 theorems that restate a definition or
   a claim in elementary terms, or try it at a degenerate case, and must compile.
5. **The literature.** Nagamochi’s 2005 paper and Karakuş’s 2026 paper as this
   repository archives them; nothing was fetched for this issue.
6. **The record.** Q-009, E-001, G-001, T-007 and T-427 as `main` holds them.

The source is untrusted input.
No script of the source ran except `verification/replay.sh`, after its Python file had
been read; the tactic proofs ran inside the Lean build.
Nothing in the fetched material addressed instructions to a reviewer.
The issue’s requests, to pin `da42491`, to register under Q-009 and to credit Hakan
Karakuş, are requests to the project and are [the owner’s](#questions-for-the-owner).

## Custody

| Item | Value |
| --- | --- |
| Commit | `da42491d5415c590f08bab2ddeb1d154b51b87f9`, tree `bb03302ab44094c6366b092cb546f0e87aed8420`, parent `098ae007992d0569d616e00ca7e20a57f3987fcb`, authored 2027-01-01T16:00:45+03:00, subject “rectangle waste and new findings” |
| Files | 3,652; the listing of each path with its SHA-256 is `receipts/source-files.sha256.gz`, itself `6fcd5236304c0d5e279333129f087131f6de06a57efb6b77ee09057bc0829bb2` unpacked; all 3,652 were checked against it again at 15:50Z, after the last Lean run, and are identical, with no file added outside `.lake` |
| Lean | 2,972 files, 360,793 lines: `SquarePacking` 2,923 with the root file, vendored 28, `verification` 19, one byproduct |
| Import closure of `SquarePacking.WastedSpace.TwoSided` | 94 project modules, 17,437 lines: 35 `Fourier`, 30 `Transport`, 17 `Geometry`, 6 `Deficiency`, 4 `WastedSpace`, 2 `Finite` |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7`), Lake 5.0.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache, 9,117 files; eight more packages at the manifest’s revisions |

**No file of the source is retained in the packet.**

**What changed since `098ae00`.** The commit is one commit after the one the review of
#1535 built. 104 files differ: 49 added and 55 modified, 8,374 lines inserted and 417
deleted. `lean-toolchain`, `lake-manifest.json`, `lakefile.toml`, the workflow files,
`verification/replay.py` and `replay.sh` are unchanged, so the toolchain and the Mathlib
pin are the ones already built once.
`verification/Axioms.lean`, `Signatures.lean` and `Imports.lean` grew by 628, 578 and 37
lines. Of the 94 modules under this issue’s theorems, three differ:

| File | Change | Bearing |
| --- | --- | --- |
| `SquarePacking/WastedSpace/TwoSided.lean` | added, 207 lines | the three theorems of the issue |
| `SquarePacking/Deficiency/StrictRectangle.lean` | added, 81 lines | the definition of $\nu$ |
| `SquarePacking/WastedSpace/BelowInteger.lean` | modified, 42 lines in and 21 out | a private lemma’s conclusion was sharpened, `minimumRectWaste_below_integer_real` (line 107) is new, and `minimumRectWaste_below_integer_three_eighths` (line 135) was proved again from it with its statement unchanged |

The other 91 hold the same text as at `098ae00`, where all of them were built and
replayed by the earlier review.
`BelowInteger.lean` is also in the covering closure that review read; the statement it
exported there is the same, and its guard and example pass here.

## The Build

**The whole library built in one pass: 2,952 modules, ending
`Build completed successfully (24155 jobs)`, exit 0.** That is `lake build` of the
default target `SquarePacking`, which is more than the issue’s
`lake build SquarePacking.WastedSpace.TwoSided`. It ran from 13:59:29Z to 14:51:57Z on
three cores, 3,148 s of wall and 8,788 s of CPU, and nothing was killed for memory.
The log has 17 warnings, all linter notes in the vendored `vendor/evand/Sqpack/`.

| Check of the source’s workflow | Result here |
| --- | --- |
| `lean --run verification/Imports.lean` | exit 0, “Checked 2924 project modules.” |
| `lake env lean verification/Axioms.lean` and `Signatures.lean`, as written | exit 1 each, “failed to read file”: a limit of this container, below |
| the two files with line 1 narrowed, three runs each | **3,250 of 3,250 guards and 1,109 of 1,109 examples pass**; the six guards of the issue’s `Axioms.lean#L5802-L5830` and the six examples of `Signatures.lean#L158-L187` are among them |
| the checks that are new at this pin | 126 guards and 85 examples; all pass |
| `bash verification/replay.sh --jobs 3` | exit 1 after 29 s: it stops at the first failure, which is the root module `SquarePacking`, the 28th it reaches; 29 modules passed and 2,922 were not run |
| the same replay program on every module, not stopping | **2,951 of 2,952 replay**; the one that does not is the root module `SquarePacking`, which only imports the others and stops at “failed to read file” under the same limit |

**The limit.** A plain Lean file that imports the whole library maps more files into
memory than this container allows a process (`vm.max_map_count` is 65,530). I did not
change that kernel setting.
Both check files begin `import SquarePacking`. I ran each three times with that one line
replaced and nothing else changed: with the `WastedSpace` and `Deficiency` imports of
`SquarePacking.lean`, with the rest except `SquarePacking.CubePacking.Asymptotics`, and
with that module alone.
A check counts as passed when it has no error in one of the runs; Lean reports a missing
name as an error, so a check cannot pass where its theorem is absent.
At `098ae00` two lists were enough; the library has grown by 47 modules.

**The replay.** The source’s `replay.py` starts one fresh `lean --stdin` per module,
which runs `LeanChecker.replayFromImports` on it: the kernel checks again every
declaration the module’s `.olean` holds, over the environment of its imports.
`r1543_replay.py` reads the same check program out of the source’s file at run time and
does not stop at a failure.
It ran from 15:11Z to 15:47Z with three workers, 2,104 s of wall and 6,118 s of CPU. No
module was killed for memory: `Finite.FineGrid.Certificate`, which needed the machine to
itself in the review of #1535, replayed in 47 s beside two others.
The root module fails as any file that imports the whole library fails here; it declares
nothing, and every module it imports was replayed on its own.
The 94 modules of the closure of `TwoSided.lean` all replay, in 210 s summed over
modules.

## Axioms and Escapes

**Every theorem asked about rests on `[propext, Classical.choice, Quot.sound]`.**

| Check | Result |
| --- | --- |
| the source’s guards for the six theorems of `TwoSided.lean` and the five of `StrictRectangle.lean` | pass |
| `r1543_axioms.lean`: 83 theorems over the three issues, 21 of them for this one, 13 of which the source guards too | 83 of 83 on the three axioms |
| `r1543_all_axioms.lean`: every constant of every project module in the closures of the three issues, private ones included | 11,042 constants, 8,081 of them theorems, in 880 modules: the union of their axioms is the same three |
| text scan of the 94 files of this closure, comments and strings removed | 0 of 38 escape tokens: no `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `partial`, `csimp`, no `elab`, `macro`, `syntax` or `notation`; no `set_option` |
| text scan of all 2,972 Lean files | 19 hits, none in this closure |

In this toolchain `#print axioms` reads an imported theorem’s axioms from what the
compiler recorded in the `.olean`, so the guard’s answer was computed by the build here.
Four controls show the guard can fail:

| Control | Expected | Got |
| --- | --- | --- |
| a false statement, $\nu(1,1) = 1$, closed by `sorry` in a plain file under the source’s guard form | exit 1 | exit 1, `sorryAx` named |
| the same kind of statement in a compiled `module` file, guarded from a plain file through an import, the path every guard of the source takes | exit 1 | exit 1, `sorryAx` named two theorems away |
| the source’s guard for `strict_rectangle_sum`, unchanged | exit 0 | exit 0 |
| the same with `Quot.sound` struck from the expected message | exit 1 | exit 1 |

## The Definitions

Every definition under the three theorems was printed by Lean
(`receipts/statements.txt`) and read.
File and line are at the pin.

| Symbol of the issue | Lean | Unfolded | Against the issue and Nagamochi |
| --- | --- | --- | --- |
| a packing of $n$ unit squares in an $x \times y$ rectangle | `Packing (Fin n) x y`, `Geometry/Basic.lean:163` | $n$ tiles, each a centre in $\mathbb{R}^2$ and an angle in $\mathbb{R}$; each closed tile lies in $[0,x] \times [0,y]$; the open tiles are pairwise disjoint | arbitrary rotations, shared boundaries allowed. `r1543_packing_elementary` restates it with no constant of the source: coordinates, sines and cosines only. It is also Evan Daniel’s vendored `PacksRect` (`packsRect_iff`, `Geometry/Sqpack.lean:26`) |
| “fit in some rectangle of width $x < a$ and height $y < b$” | `FitsStrictRectangle a b n`, `Deficiency/StrictRectangle.lean:28` | $\exists\, x\, y,\ 0 \le x < a,\ 0 \le y < b$, and a packing of $n$ in $x \times y$ | both inequalities strict, as the issue says, and as in Nagamochi: “packed into the inside of an $a' \times b'$ rectangle $R$ with $a' < a$ and $b' < b$” |
| $\nu(a,b)$ | `strictRectPackingNumber a b`, `StrictRectangle.lean:32` | `Nat.findGreatest (FitsStrictRectangle a b) (packingNumber a b)` | the largest such $n$. The search bound is the closed-rectangle count and cuts nothing off: for $a, b > 0$, $n \le \nu(a,b)$ exactly when $n$ squares fit (`r1543_le_nu_iff`, from the source’s `strictRectPackingNumber_attained`, line 38) |
| $\Delta(t) = t + 1 - \lceil t \rceil$ | `leftFract`, `WastedSpace/TwoSided.lean:26` | `a + 1 - ⌈a⌉₊`, the natural-number ceiling cast to $\mathbb{R}$ | equal to the issue’s for $a \ge 0$; $\Delta(k) = 1$ at every natural $k$; $0 < \Delta(a) \le 1$ for $a > 0$ (`leftFract_pos`, `leftFract_le_one`). See [F3](#findings) |
| $T$ | `let T := max (b * leftFract a) (a * leftFract b)` | a local abbreviation inside the statement | the same |
| $T^{3/8}$ | `T ^ (3 / 8 : ℝ)` | the real power | the same; $T > 0$ when $a, b > 0$ |
| “all sufficiently large real $a, b$” | `∃ B : ℝ, ∀ {a b : ℝ}, B ≤ a → B ≤ b → …` | one threshold, for both sides | both sides at least $B$; $a$ and $b$ are otherwise independent, so no aspect ratio enters |
| the closed-rectangle count, used in the proof and in the search bound | `packingNumber a b`, `Geometry/Basic.lean:236` | `Nat.findGreatest` of “$n$ pack in $[0,a] \times [0,b]$” up to $\lfloor ab \rfloor$ | the definition the [review of #1535](review-2026-12-31-karakus-1535-square-covering-lean.md) read, unchanged |

## Statement Audit

Each statement below is Lean’s own print, with the types of numerals and coercions
shown.

### (a) Any Fixed Multiple

```lean
@WastedSpace.strict_rectangle_arbitrary_multiple : ∀ {K : ℝ},
  (0 : ℝ) < K →
    ∃ B,
      ∀ {a b : ℝ},
        B ≤ a →
          B ≤ b → (↑(strictRectPackingNumber a b) : ℝ) < a * b - K * (WastedSpace.leftFract a + WastedSpace.leftFract b)
```

- **Quantifier order.** $K$ is fixed first and $B$ is chosen after it, so $B$ may depend
  on $K$ and on nothing else.
  That is the issue’s “for every fixed $K > 0$, all sufficiently large real $a, b$”.
- **It has to be so.** No single $B$ serves every $K$: the right-hand side goes to
  $-\infty$ with $K$ while $\nu \ge 0$. The negation of the uniform form compiles as an
  example here (R7 of `r1543_instances_1543.lean`).
- **Strictness and types.** The inequality is strict and is between reals: $\nu$ is a
  natural number cast up, and nothing is truncated.
- **Aspect ratio.** None appears.
  A thin rectangle with one side below $B$ is outside the statement, whatever the other
  side.

### (b) The Sum, Q-009

```lean
WastedSpace.strict_rectangle_sum : ∃ B,
  ∀ {a b : ℝ},
    B ≤ a → B ≤ b → (↑(strictRectPackingNumber a b) : ℝ) < a * b - WastedSpace.leftFract a - WastedSpace.leftFract b
```

- It is (a) at $K = 1$, by one line of rewriting (`TwoSided.lean:205`).
- **Without $\nu$.** `r1543_q009_elementary` restates it with the definitions unfolded:
  there is $B$ such that for all $a, b \ge B$, whenever $n$ unit squares are packed in
  $[0,x] \times [0,y]$ with $0 \le x < a$ and $0 \le y < b$,
  $n < ab - (a + 1 - \lceil a\rceil) - (b + 1 - \lceil b\rceil)$. It compiles from the
  source’s theorem on the three axioms.
- **A threshold is needed.** At $a = b = 1$ nothing fits a smaller rectangle, so
  $\nu = 0$, and the right-hand side is $-1$; the negation of the inequality there
  compiles (R6). Nagamochi’s hypothesis is $a, b \ge 2$.
- **The threshold is not named.** The proof takes $B$ from a limit: a $B$ beyond which
  $c\,m^{3/8} > 2K$ (`TwoSided.lean:162`–`165`), with $c$ the constant of (c).

### (c) The Uniform Bound

```lean
WastedSpace.two_sided_rectangle_waste : ∃ c > (0 : ℝ),
  ∀ {a b : ℝ},
    (0 : ℝ) < a →
      (0 : ℝ) < b →
        have T := max (b * WastedSpace.leftFract a) (a * WastedSpace.leftFract b);
        c * min T (T ^ (3 / 8 : ℝ)) ≤ a * b - (↑(strictRectPackingNumber a b) : ℝ)
```

- **One constant for all positive sides.** $c$ is chosen before $a$ and $b$, and the
  hypotheses are $a > 0$ and $b > 0$ only, as the issue says.
- **Small sides are not vacuous.** For $ab \le 1$, $\nu = 0$ (`r1543_nu_small`) and the
  bound reads $c \min\lbrace T, T^{3/8}\rbrace \le ab$, a true statement about a
  constant at most 1 and not an empty one.
  For $a \le 0$ Lean’s $\nu$ is 0 by convention (R5) and no theorem speaks of it.
- **The one-sided form.** `strict_width_waste` (line 65) is the issue’s “first require
  only $x < a$, allowing $y \le b$”: with $t = b\Delta(a)$,
  $c\min\lbrace t, t^{3/8}\rbrace \le ab - n$ for every packing of $n$ squares in
  $x \times y$. The two-sided theorem is that one used in both directions.
- **Two more statements, not in the issue’s displays.** At integer sides,
  `strict_rectangle_integer_waste` (line 123) gives
  $ab - \nu(a,b) \ge c\,\max(a,b)^{3/8}$. When $T \le 1/2$,
  `strict_rectangle_small_defect` (line 137) gives the exact value
  $ab - \nu(a,b) = b\Delta(a) + a\Delta(b) - \Delta(a)\Delta(b)$, which is the grid.
- **Against the earlier definitions.** At integer squares $\nu(k,k)$ is the strict
  packing number of the deficiency library (`strictRectPackingNumber_integer_square`,
  `StrictRectangle.lean:70`), so $k^2 - \nu(k,k) = c^*(k) + 1$, the quantity the earlier
  reviews read.

## Nagamochi’s Theorem as Published

The paper is archived here, and nothing was fetched.
From
[`nagamochi-2005-packing-unit-squares-in-a-rectangle.raw.md`](../../../packing/resources/papers/nagamochi-2005-packing-unit-squares-in-a-rectangle.raw.md),
lines 62 to 68, with the extraction’s glyph codes resolved:

> For two positive real numbers $a$ and $b$, let $\nu(a, b)$ denote the maximum number
> of unit squares that can be packed into the inside of an $a' \times b'$ rectangle $R$
> with $a' < a$ and $b' < b$. A trivial upper bound on $\nu(a, b)$ is $\nu(a, b) < ab$.
> In this paper, we prove the following result.
> 
> **Theorem 1** For real numbers $a, b \ge 2$,
> $\nu(a, b) < ab - (a + 1 - \lceil a \rceil) - (b + 1 - \lceil b \rceil)$.

|  | Nagamochi’s Theorem 1 | `strict_rectangle_sum` |
| --- | --- | --- |
| $\nu$ | the maximum over rectangles strictly smaller on both sides | the same |
| the correction | $(a + 1 - \lceil a\rceil) + (b + 1 - \lceil b\rceil)$ | the same |
| range | all real $a, b \ge 2$ | all real $a, b \ge B$, for some $B$ that is not named |
| proof | rests on Lemma 1, which is false for every $a > 3$, $b > 2$ (E-001) | does not use it; rests on the uniform bound (c) |

So “without Lemma 1” changes two things.
The inequality is now a theorem, where since E-001 it was a claim with a broken proof.
And its range is smaller than the one Nagamochi claimed: the theorem starts at an
unnamed $B$, and the part between 2 and $B$ is as open as before.
Karakuş’s 2026 paper asked the question this answers, in its last section: “Can the two
boundary corrections be combined without creating a square of mass at most 1?” The Lean
proof does not combine two strip measures; it goes through the waste bound.

## Bearing on the Record

- **Q-009** asks: “Does $\nu(a, b) < ab - \Delta(a) - \Delta(b)$ hold for large $a, b$
  despite Lemma 1 being false?”
  `strict_rectangle_sum` is that statement, with “large” read as both sides at least
  $B$. Its `current_state` ends “the general two-sided sum bound for real $(a, b)$
  remains open”; at the pin that sentence is answered for large sides and stands for
  $2 \le a, b < B$.
- **E-001** says Nagamochi’s “Theorem 1 at full strength (T-007) is unproved rather than
  disproved”. That stays true.
- **T-007**, Nagamochi’s lower bound for $s(N)$ at $4 \le N \le 324$, V0 and C1, is not
  moved: a theorem with an unnamed threshold gives no value at any given $N$.
- **G-001**, the one-sided bound $\nu(a,b) < ab - \max(\Delta(a), \Delta(b))$ for
  $a, b \ge 3$, keeps its explicit range, which the new theorem does not have.
- **T-427** (G-024) gives $\nu(a,b) \le ab - 7$ for integers $a, b \ge 14$.
  `strict_rectangle_integer_waste` is stronger in the limit and weaker in hand: its
  constant has no value.
- **A-014**, $c^*(k) \ge c\,k^{3/8}$ for large $k$, is the integer diagonal of
  `strict_rectangle_integer_waste`, by $k^2 - \nu(k,k) = c^*(k) + 1$ as above.
  Off the diagonal and at real sides `main` has no lower bound on $ab - \nu(a,b)$ that
  grows with the sides.
- **A-033** is the row, not yet reviewed, that tracks the source’s bound below an
  integer “plus rectangle counterparts”.
  `BelowInteger.lean` is its file, and this commit changes it; [Custody](#custody) says
  how. This slice does not review A-033.

## Findings

None is an error in a Lean statement.

**F1. The theorem is the question as recorded, and it is not Nagamochi’s Theorem 1.**
`strict_rectangle_sum` (`TwoSided.lean:202`) holds for $a, b \ge B$ with $B$ bound by
$\exists$. The issue says so in its own words.
A register row that cites it should carry the range “sufficiently large” and should not
be read as restoring T-007.

**F2. The issue’s chain from the uniform bound to any multiple is not a named theorem.**
The issue argues
$\min\lbrace T, T^{3/8}\rbrace \ge m^{3/8}s \ge \tfrac12 m^{3/8}(\Delta(a) + \Delta(b))$
for $m = \min(a,b) \ge 1$. The same steps are inside the proof of (a)
(`TwoSided.lean:158`–`200`) and are not exported.
`r1543_multiple_explicit` in the packet states the result and derives it from
`two_sided_rectangle_waste` in 40 lines: there is $c > 0$ such that for all
$a, b \ge 1$, $ab - \nu(a,b) \ge c\,\min(a,b)^{3/8}(\Delta(a) + \Delta(b))$. Nothing is
lost; it is the form from which a cutoff $B(K)$ would follow once $c$ has a value.

**F3. $\Delta$ is written with the natural-number ceiling.** `leftFract`
(`TwoSided.lean:26`) is `a + 1 - ⌈a⌉₊`. For $a \ge 0$ that is the issue’s
$a + 1 - \lceil a\rceil$ (a compiled example); for negative $a$ the two part, for
instance Lean’s value at $-3$ is $-2$. The uniform bound assumes $a, b > 0$ and the
other two choose $B$ themselves, at least 1 in the proof, so no statement depends on the
difference.

**F4. A file of an earlier reviewed closure was modified, with no change to what it
exported there.** `WastedSpace/BelowInteger.lean` is in the covering closure of #1535.
Its private lemma `near_integer_height_bound` (line 24) now concludes with
$W\max(1,W)^{5/3}$ in place of $\max(1,W)^{8/3}$, and the public
`minimumRectWaste_below_integer_three_eighths` keeps its statement; the source’s example
for it is the same text as at `098ae00` and passes.

## What Did Not Go to Plan

- **Two import lists no longer suffice.** The source’s two check files could be run
  under two lists at `098ae00`. At this pin the larger list no longer loads: both runs
  under it stopped at line 1, and the other two ran to no purpose.
  Three lists load; the counts above are from those.
- **One replay cannot be run here.** The root module `SquarePacking` imports everything
  and cannot be loaded by a plain file under the same limit; it declares nothing.
- **One of my statement prints named three definitions in the wrong namespace** and
  exited 1 on its first run.
  The names were corrected and it exits 0; the receipt is from the final run.

## What Remains for Later Slices

- **The proof.** Lean checked it; nobody here read it.
  Its route, by the source’s guide and by what the theorems call, is a rigidity theorem
  for real rectangles (`exists_realRectangleRigidity`, `Fourier/RealRigidity.lean:13`),
  the closed-rectangle bound in $\min(p, p^{3/5})$ (`uniformWaste_of_rigidity`,
  `WastedSpace/BoundaryCost.lean:155`) and the below-integer bound in $b^{3/8}$
  (`minimumRectWaste_below_integer_real`).
- **A second reading of the definitions**, by a reader who is not this one.
- **A cutoff.** Whether $K = 1$ holds for every $a, b \ge 2$ is open, as the issue says.
- **The source’s CI run** 53142014397, which the issue links and this session’s network
  does not serve.
- **The earlier paper** the issue cites, arXiv 2609.37410; this review used the copy of
  Karakuş’s 2026 paper archived here and did not compare the two.

Every claim of the issue has a Lean statement.
The one step that has none of its own is the chain of F2.

## Cost

The build and the whole-library replay served the three issues at once.
Their cost is stated once, in the packet’s
[README](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md#cost):
about 16,500 s of CPU, which is 4.6 hours, for the three reviews together.
Divided equally, this issue’s share is about 5,500 s, 1.5 CPU-hours.
The part that can be attributed is small: the 94 modules of this closure replayed in 210
s, and this issue’s probes, instances and controls took under a minute of CPU. This
repository’s own validation is not counted.
The budget for the lane was 14 CPU-hours for the three issues and the cap is 40 per
item.

## Questions for the Owner

This lane decides none of them.

1. **Does Q-009 close, and as what?** Lean proves the statement the row asks, for sides
   beyond an unnamed threshold.
   Does the row close, or is it revised to the part that is left, the range from 2 to
   $B$ and Nagamochi’s Theorem 1 at full strength?
2. **What is registered?** The sum inequality, the arbitrary multiple, the uniform bound
   $c\min\lbrace T, T^{3/8}\rbrace$, or all three; and under which row, given that no
   constant and no threshold has a value?
3. **What rung does a replayed Lean proof earn here?** The build, the guards, the axiom
   sweep and the replay are in the packet for `da42491`. The definitions were read by
   one AI reviewer.
   [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds) asks
   for a retained build receipt, an axiom receipt and an audit of statement fidelity; is
   this packet with this review that record, and is a second definition reading owed
   first?
4. **Do E-001 and T-007 change wording?** Neither changes status by this result.
   E-001 could say that the inequality of Theorem 1 is now proved for large sides.
5. **Credit and disclosure.** The issue asks: “Please credit Hakan Karakuş.
   I used ChatGPT and Codex in developing the argument and formalizing it in Lean.”
   How is that recorded?
6. **Is the source retained**, and who answers the author?
   The issue had no comment when it was read, and this lane posted nothing.

## Questions for the Author

1. Would you export the middle step of F2 as a theorem?
   It is the statement a later explicit cutoff would start from.
2. Is a value for $c$ within reach of the same proof, and with it a $B$ for $K = 1$?
3. Was run 53142014397 at `da42491` exactly?
4. Is the arXiv paper’s question in its last section the one quoted above?

## What I Ran

| Run | Printed | CPU |
| --- | --- | ---: |
| `r1543_setup.sh`: elan, Lean 4.36.0, nine packages, Mathlib’s cache | exit 0; 9,117 cache files | 136 s |
| `r1543_build.sh`, once, offline | exit 0; 2,952 modules; 24,155 jobs | 8,788 s |
| `r1543_probe.sh source`: the source’s three check files as written | 0, 1, 1 | 8 s |
| the two check files under the two import lists of the review of #1535 | the larger list does not load; discarded | 319 s |
| `r1543_split_imports.py` and `r1543_probe.sh split` | 3,250 of 3,250 guards, 1,109 of 1,109 examples | 641 s |
| `r1543_probe.sh replay`: the source’s `replay.sh --jobs 3` | exit 1 at the root module; 29 passed, 2,922 not run | 85 s |
| `r1543_replay.py`: the source’s replay check on every module | 2,951 of 2,952; the root module cannot load | 6,118 s |
| `r1543_axioms.lean`, `r1543_all_axioms.lean` | 83 of 83; 11,042 constants; three axioms | 17 s |
| `r1543_statements.lean` | 135 prints: 62 statements, 20 of them again with types shown, and 53 definitions | 7 s |
| `r1543_instances_1543.lean` | exit 0; 13 examples and 5 theorems | 6 s |
| the four controls | `sorry` exit 1; `sorry` across an import exit 1; the source’s guard exit 0; the guard with an axiom struck exit 1 | 10 s |
| `r1543_scan.py`, `r1543_closure.py`, `r1543_diff.py`, `r1543_anchors.py` | 0 escape tokens in the closure; 3 of 94 modules changed; 108 of 108 anchors | seconds |

## Reproduction

The packet’s
[README](../../../packing/resources/web/karakus-1543-1545-review-2027-01-01/README.md)
gives the commands in order, from a clone of the source at `da42491`, what each printed,
and what a container with a higher mapping limit can skip.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
