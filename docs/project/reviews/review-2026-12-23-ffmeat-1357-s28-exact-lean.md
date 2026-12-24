# FFMeat’s Lean 4 Proof That Ellsworth’s Packing of 28 Squares Is Optimal (#1357): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1357](https://github.com/jlevy/squares/issues/1357), titled
`Exact minimum and uniqueness for 28 unit squares, Lean 4 proof of optimality of Ellsworth’s packing`,
filed 2026-12-21T06:48:28Z by `FFMeat`, with no comments when read.
It asks to register a Lean 4 proof of `Sq28.squares_in_squares_28`: 28 closed unit
squares, each free to turn and move, fit in a closed square of side $L$ exactly when

$$L \ge L_\star = \frac{7 + 6t - t^2}{1 + 2t - t^2} = 5.8244446166740592969586\ldots,$$

with $t$ the root in $(0.27, 0.28)$ of $t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1$. That
is $s(28) = L_\star$, the side of David Ellsworth’s 2025 packing.
The issue also claims that the minimizer is unique up to board symmetry and relabeling,
and a stability bound for every side up to 5.82445. The record’s verified bounds at 28
are $5.74678933893 < s(28) \le 5.82444461667406$, so the claim would settle an open case
and was read as an extraordinary one.

> **2026-12-24 update:** the 18 evaluations this review did not run were replayed after
> it merged, and all 18 returned `true`, so each of the 27 has now returned `true` on
> this machine. `Sq28.Solution` was then compiled here, and Lean’s axiom report for the
> top theorem equals the producer’s. See
> [Addendum (2026-12-24)](#addendum-2026-12-24-replay-of-the-remaining-18-evaluations).
> The text between here and the addendum is the review as merged and still says 9 of 27.

| Pinned object | Identity |
| --- | --- |
| Repository | [FFMeat/packing-28-unit-squares@d0f86062](https://github.com/FFMeat/packing-28-unit-squares/tree/d0f86062a086592834b87d587424d96d3a505299), commit `d0f86062a086592834b87d587424d96d3a505299`, the root commit, tree `cabe69ec7d9c2656bbaeb6db425acd9a0815cf9d`, authored 2026-12-21T06:46:41Z; 158 files, 1,681,963 bytes |
| Lake project `lean/` | tree `df62cebdfcbeef070b9143255e6112f5bc141ac1`; 121 `.lean` files, 717,109 bytes, 12,210 lines; 116 modules and five test files. One more Lean file, `audit/PlainStatement.lean`, lies outside it |
| Top theorem | `lean/Sq28/Solution.lean`, SHA-256 `2c91a7339a25ff9f56454281724df334b35046b01a7bf3620c7e03d842538da5` |
| Source manifest `SHA256SUMS` | SHA-256 `c2c8a926020a3cf9b609d2401c4d34422085cc0aba68a9ff95e75170f813c3be`; 157 lines, every one equal to the file at the pin |
| Later revision the issue cites for prose | `701037a9670cbc4d0fabf4546495adae3f502174`, the only ref (`main`); it differs from the pin in `PROOF.md`, `README.md`, `SHA256SUMS` and `results/README.md` and in nothing else |
| Tag | none |
| Licence | none: no licence file and no licence statement in either revision (F4) |
| Toolchain | Lean 4.36.0 (commit `611c117bfaf7`), Mathlib at `fc4f59e577fe` |

**Reviewed at:** `main` at `5b04d6786f`, merged into the branch before its last push.
The plan and the programs were frozen at `08087d5372`. Between the two, `main` gained
the triage of this issue and two reviews, and no frontier case changed.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1357` (bead `think-9s5t`). The issue says OpenAI
Codex chose the case, developed the argument, wrote the Lean formalization and the
checkers, and ran the checks, so **the reviewer and the producer are of different system
families** (F7). The lane froze its plan, controls, exact programs and its own Lean
statement of the claim before the source was cloned (`62d4af0b1f`), then the checkers it
wrote from the source’s prose before opening any of its programs (`ed8860b356`), then
its findings (`518b766ae6`) before reading the earlier reviews at 28 squares.
Programs, digests and receipts are in
[`packing/resources/web/ffmeat-1357-review-2026-12-23/`](../../../packing/resources/web/ffmeat-1357-review-2026-12-23/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It decides neither credit nor evidence class; both are listed under
[Open Questions for the Owner](#open-questions-for-the-owner).

## Summary for the Author

**Verdict: no defect found in anything read or checked here.
The statement is the right one, the upper bound is confirmed by an exact route that owes
nothing to your code, and everything in your proof that does not depend on the 27
compiled evaluations was rebuilt here in Lean’s kernel.
Of the 27 evaluations, 9 were recomputed here and returned `true`; the other 18 were not
completed here, for want of compute and for no other reason.** Thank you for a release
that pins a commit, ships a manifest that matches to the last file, states its trust
boundary in the first screen, and says that no external replay is claimed.

- **The statement is the right one, and that is decided in Lean.** Before your
  repository was cloned this review wrote its own Lean statement of the claim over
  Mathlib alone, with squares given by centre and angle.
  After reading `Solution.lean` it proved that the type of `Sq28.squares_in_squares_28`,
  copied character for character, implies that statement.
  The predicate was also tried at small sizes: one square fits at side 1, two do not.
- **The upper bound holds exactly, by a route of this repository.** The standing witness
  of Ellsworth’s packing was lifted to exact elements of $\mathbb{Q}(t)$ and decided at
  exactly $L_\star$: 28 squares inside the board, 378 pairs with disjoint interiors.
  Your `Sq28.upper_bound` was also rebuilt in the kernel.
- **Everything except the evaluations is kernel-checked here.** All 86 modules that need
  no evaluation were rebuilt from the pinned files, on `propext`, `Classical.choice` and
  `Quot.sound` only, and the five test files pass.
  This review then proved its own theorem, `R1357.claim_of_checks`: if your 27 Boolean
  expressions are `true`, the claim holds in the blind wording.
  So the covering lemma, the census of 9,094 classes, the soundness of the search, the
  168 contact certificates and the transfer to the literal board stand here without your
  build record.
- **The 27 evaluations are where the trust lies, as you say.** Each is `decide +native`:
  compiled code computes a Boolean and Lean records the answer as an axiom.
  The C that Lean emitted here for your six computational modules has the six digests of
  your record. The refinement evaluation ran here in 16 CPU-seconds; the 8 first-pass
  evaluations completed here cost 1.6 to 2.1 times the seconds of your log, on a machine
  other lanes were loading.
- **Your data agree with what this review derived on its own.** The 9,094 masks in
  `DiscreteCases.lean` are exactly one representative of each class of this review’s own
  enumeration; your marks, reference centres, upright flags, route lists and row counts
  match what it computed from your prose and from this repository’s witness.
- **One thing would stop a Linux reader of your instructions** (F3): `check.py` passes
  `-M3800`, and on Linux that threshold counts the mapped Mathlib files, so
  `Sq28.Global.AllMasks` aborts with a memory exception.
  It builds with `-M5800`.

What remains is for the owner: how a lower bound resting on compiled evaluations is
classed, whether the full replay is ordered, and credit.
There are four small [questions for you](#questions-for-the-author).

## Claims by Status

Each claim is marked **verified here** (decided by this review’s own program or by Lean
on this machine), **verified by reading**, or **not checked**.

| Claim of the issue | Status | Basis |
| --- | --- | --- |
| The pin exists, and the later revision changes prose only | verified here | clone, manifest, `git diff` |
| The top theorem states $s(28) = L_\star$ for arbitrary rotations and translations of closed unit squares in a closed square, with disjoint topological interiors | verified here | `R1357Bridge.lean`, K4, K5 |
| One root of the sextic lies in $(0.27, 0.28)$; the side is $5.8244446166740592969586\ldots$ | verified here | K1, exact, and `Sq28.root_unique`, `Sq28.side_bounds` in the kernel |
| Ellsworth’s packing is a packing at exactly $L_\star$ | verified here, twice | K2 in $\mathbb{Q}(t)$; `Sq28.upper_bound` in the kernel |
| Geometry and search soundness use the three standard axioms only | verified here | 62 axiom reports of `Sq28.Proofs`, 13 of the tests, 12 of the lane’s file |
| 35,960 omitted-label sets, 9,094 classes | verified here | K8 by enumeration and by Burnside; the Lean census in the kernel |
| The claim follows from the 27 evaluations | verified here | `R1357.claim_of_checks`, three standard axioms |
| The 27 evaluations return `true` | verified here for 9, not checked for 18 | [The Replay](#the-replay) |
| The final theorem depends on the three standard axioms and 27 generated assertions | verified by reading | the producer’s `results/theorem-axioms.txt`; `Sq28.Solution` cannot be built without all 27 |
| No `sorry`, declared axiom, `native_decide`, `implemented_by`, `extern` or `unsafe` | verified here | `r1357_tokens.py`, a word search of every file, comments included |
| Uniqueness up to board symmetry and relabeling | verified here conditional on the evaluations | `Sq28.Global.unique_at_optimum` in the kernel; the symmetry count decided exactly |
| Stability through side 5.82445; 12 tiles near $30.29^\circ$, 16 near $0^\circ$ | verified here conditional on the evaluations | `Sq28.stability_of_checks`, `Sq28.ranges_of_checks` in the kernel |
| 116 modules built, five tests, 114 modules replayed by `leanchecker` | not checked | the producer’s log; `leanchecker` was not run here |
| Two C++ checkers agree on 9,094 verdicts, 118,946 and 92,460 nodes | verified here as shipped data, not rerun | K8 on the two ledgers; neither is a Lean premise |
| Producer run of 30,753 s, about 7.38 CPU-hours | verified by reading | `results/wall-time.txt`: 25,707 s user, 864 s system |

## Scope and Order of Work

The order is the blind protocol’s, and each step is a commit on this branch.

1. **Plan and controls** (`62d4af0b1f`), before the clone.
   Read by then: the issue, this repository’s case record and witness at 28, the claim
   fields of T-192, T-423, T-440, T-446, T-447 and T-448, and the review of issue 1306
   as the pattern for a large Lean proof.
   The exact programs K0 to K3 and the Lean statement `R1357Reference.lean` were frozen
   with it.
2. **The clone**, without checkout, and the pin.
   The source’s prose was read first: `README.md`, `PROOF.md`, `lean/README.md`,
   `lean/FINITE.md`, `lean/COVER.md` and `results/README.md`, with the shipped ledgers
   and logs as data.
3. **Checkers written from the prose** (`ed8860b356`), before any Lean, C++ or Python
   file of the source was opened: the 32 marks, the census, a numerical sweep of the
   covering lemma, and the reference labels and contact rows.
4. **The source’s Lean**, from the top theorem down, the two build scripts before
   anything was run, then the partial replay with the lane’s own driver.
5. **Findings** (`518b766ae6`), frozen while the queue of evaluations was still running,
   then the earlier reviews at 28 for the
   [comparison](#comparison-with-earlier-reviews), then this document.

No script of the source was executed.
Its Lean was elaborated, and for the evaluations compiled and run, by the lane’s own
driver. `lean/check.py` and `lean/finite.py` were read and their Lean flags copied into
that driver; the C++ checkers, `verify.py` and `audit/run.py` were neither run nor read
beyond their names.

## The Statement

The top theorem, as it stands in `lean/Sq28/Solution.lean` at the pin, names nothing but
Mathlib:

```lean
theorem squares_in_squares_28 :
    ∃ r : ℝ, 27/100 < r ∧ r < 28/100 ∧
      r^6 + 8*r^5 - 13*r^4 - 4*r^3 + 3*r^2 - 4*r + 1 = 0 ∧
      (∀ x : ℝ, 27/100 < x → x < 28/100 →
        x^6 + 8*x^5 - 13*x^4 - 4*x^3 + 3*x^2 - 4*x + 1 = 0 → x = r) ∧
      ∀ L : ℝ,
        (∃ (o : Fin 28 → ℝ × ℝ) (θ : Fin 28 → ℝ),
          let Q : Fin 28 → Set (ℝ × ℝ) := fun i =>
            (fun x : ℝ × ℝ =>
              ((o i).1 + x.1 * Real.cos (θ i) - x.2 * Real.sin (θ i),
               (o i).2 + x.1 * Real.sin (θ i) + x.2 * Real.cos (θ i))) ''
            (Set.Icc 0 1 ×ˢ Set.Icc 0 1)
          (∀ i, Q i ⊆ Set.Icc 0 L ×ˢ Set.Icc 0 L) ∧
          ∀ i j, i ≠ j → Disjoint (interior (Q i)) (interior (Q j))) ↔
        (7 + 6*r - r^2) / (1 + 2*r - r^2) ≤ L
```

Point by point against this project’s definition of $s(n)$:

- **Each square has its own corner `o i` and angle `θ i`**, both arbitrary reals.
  A tile is the image of $[0,1]^2$ under a rotation followed by a translation, so it is
  a closed unit square, and every closed unit square is such an image.
  No lattice, no finite set of angles, no bound on the corner.
- **The board is the closed square $[0, L]^2$**, and containment is of the whole closed
  tile.
- **Tiles may touch.** Disjointness is of topological interiors, taken in Mathlib’s
  product topology on $\mathbb{R} \times \mathbb{R}$.
- **The equivalence is for every real $L$**, so the set of feasible sides is exactly
  $[L_\star, \infty)$ and its least element is $L_\star$. For $L < 0$ the left side is
  false since the board is empty.
- **The root is pinned down inside the statement**: it exists, lies in the bracket and
  is the only root there.
- **No hypothesis**, and no definition of the source appears in the type.

**Verified here in Lean (K4).** `R1357Reference.lean`, frozen before the clone, states
the claim with tiles given by centre and angle, $\lvert u\rvert, \lvert v\rvert \le 1/2$
in the tile’s frame, and quantifies over every root of the sextic in the bracket.
`R1357Bridge.lean` copies the type above as `SourceStatement` and proves
`SourceStatement → R1357.Claim`, importing Mathlib and no module of the source.
Lean reports `propext`, `Classical.choice` and `Quot.sound`. The copy equals the
source’s text, 709 characters, by a comparison in `r1357_tokens.py`.

**One limit.** `Sq28.Solution` was not compiled here, since it imports the 27
evaluations. In it the top theorem is `Original.statement_of_least Original.optimum`.
Lean did check here that `Original.statement_of_least`, applied to a proof of the
minimum, has the copied type: the lane’s conditional theorem feeds it to the bridge.

**Controls on the predicate (K5).** In `R1357Controls.lean`, over the same definitions:
`Fits 1 1` holds; `¬ Fits 2 1` holds, which needs that a unit square inside the unit
board has the board’s centre and that the centre is interior to it; and the source’s
statement, taken as a hypothesis, gives `¬ Fits 28 5 ∧ Fits 28 6`. `R1357Mutant.lean`
offers the bridge as a proof of the claim with 27 squares, with a changed numerator, and
with a strict inequality, and Lean refuses all three.
A refusal shows that the bridge’s type is checked, not that those statements are false.

The source proves the same statement in a second shape, `audit/PlainStatement.lean`
(`IsLeast` and `sInf`). It was read and not built.

## The Trust Base

**By search and by reading.** `r1357_tokens.py` searches all 158 files at the pin,
comments left in, for 35 whole words and five marks: `sorry`, `sorryAx`, `admit`,
`axiom`, `native_decide`, `ofReduceBool`, `reduceBool`, `ofReduceNat`, `trustCompiler`,
`implemented_by`, `extern`, `unsafe`, `opaque`, `csimp`, `run_cmd`, `run_elab`,
`initialize`, `builtin_initialize`, `elab`, `elab_rules`, `macro`, `macro_rules`,
`syntax`, `declare_syntax_cat`, `notation`, `infix`, `prefix`, `postfix`, `partial`,
`unsafeCast`, `lcProof`, `addDecl`, `IO`, `meta`, `evalExpr`, `#eval`, `#exit`,
`#reduce` and the two guillemets.
In the 122 Lean files it finds one hit: the English word “initialize” in a comment of
`StaticSound.lean`. The other hits are in the prose and in the Python driver’s own list
of forbidden words.

- **Attributes** are `@[simp]` (31) and `@[inline]` (20). There are four instances,
  arithmetic on the integer linear forms of `Linear.lean`.
- **Options** are `maxRecDepth` and `maxHeartbeats` only.
- **Characters.** The Lean files use 53 distinct non-ASCII characters, all ordinary
  mathematical symbols; none is a format, control or combining character.
- **The lakefile** (`lakefile.toml`) declares one library and one dependency, Mathlib at
  the pinned commit, and nothing else.
- **`decide +native` occurs in exactly 27 modules**, `ReplayBridge`, `ReplayBand00` to
  `ReplayBand20`, `ReplayFocus`, `ReplayMedium`, `ReplayFine`, `ReplayMixed` and
  `ReplayExtra`. Each holds one theorem of the shape
  `passedX : <closed Boolean expression> = true`, and the source’s `check.py` refuses a
  build in which any of those files differs from the template in `finite.py`.
- **`decide +kernel` occurs 171 times in the Lean files**, 134 in the modules and 37 in
  the tests. It is evaluation by the kernel’s own reduction and adds no axiom.
  (The frozen findings say 173, which counted two mentions in files that are not Lean.)
- **The evaluated code works in 64-bit machine integers.** `Fixed.lean`,
  `Arithmetic.lean`, `Wide.lean` and `Interpolate.lean` prove magnitude bounds that rule
  out overflow, against Lean’s model of `Int64`. The compiled code is then trusted to
  implement that model, which is part of what the 27 axioms assert.

**Verified here.** The axiom reports this machine printed:

- `Sq28.Proofs`, the source’s report module for the kernel-only part: 62 declarations,
  61 on `propext`, `Classical.choice`, `Quot.sound` or a subset, one on none.
- The five test files: 13 declarations, the same three axioms.
- The lane’s `R1357Conditional.lean`: 12 declarations, among them
  `R1357.claim_of_checks`, `Sq28.least_of_checks`, `Sq28.stability_of_checks`,
  `Sq28.Global.unique_at_optimum`, `Sq28.local_rigidity` and `Sq28.upper_bound`, the
  same three axioms.
- `Sq28.Discrete.passedBridge` and each first-pass evaluation replayed here: the three
  standard axioms and its own `…._native.decide.ax_1_1`, as the source’s record says.

**The report is live (K6).** On this setup `#print axioms` names `sorryAx` for a theorem
closed by `sorry`, a compiler axiom for one closed by `decide +native`, and nothing for
one closed by `decide +kernel`.

**Not checked here:** the axiom report of `Sq28.squares_in_squares_28` itself, since
`Sq28.Solution` imports all 27 evaluations.
The producer’s `results/theorem-axioms.txt` lists the three standard axioms and the 27
generated ones, 30 names.

## The Proof Link by Link

The table follows the argument from the root to the literal statement.
“Kernel here” means the module was rebuilt on this machine and its axiom report read.

| Link | What it says | Where | Status |
| --- | --- | --- | --- |
| Root and side | one root in the bracket; $L_\star$ between two 23-digit rationals | `Root`, `Parameters` | kernel here; K1 |
| Upper bound | the 28-tile design is a packing at $L_\star$ | `Design`, `Linear`, `Upper` | kernel here; K2 |
| Separation | two unit squares with disjoint interiors are separated by an edge normal of one of them | `Separation`, `Axes` | kernel here |
| Covering | every unit square in a board of side at most $B = 5.82445$ has one of 32 marks within 0.4995 of its centre in the larger of its two frame coordinates | `Global.Sweep`, `Rack`, `Blocks`, `Return`, `Assignment` | kernel here, `Blocks` in 31 pieces; K9 |
| Labels | a nearest mark lies strictly inside its tile, so the labels are distinct; 4 of 32 stay unused | `Global.Assignment` | kernel here |
| Census | under the two mid-line reflections the 35,960 unused sets fall into 9,094 classes, listed as bit masks | `DiscreteCases`, `Global.Census`, `AllMasks`, `Canonical` | kernel here; K8 and the data check |
| Realization | a real packing with a given class satisfies the integer constraint system: initial boxes, own-mark and other-mark rules, nearest-mark rules, pairwise separation on an angular grid | `Global.Angles` to `Global.Realize` | kernel here |
| Search soundness | if the search returns `some`, no realization exists, or, for the reference class only, every centre is within 1749996/4000000 of the reference | `Clip` to `SearchSound`, `BatchSound`, `Checklist` | kernel here |
| First pass | the search returns `some` on all 9,094 masks, in 26 batches | `ReplayBand00` to `20`, `ReplayFocus`, `Medium`, `Fine`, `Mixed`, `Extra` | compiled evaluation; 8 of 26 recomputed here |
| Refinement | from the 7/16 boxes, all angles again on a 205-bin grid: centres within 7996/4000000 and angles in the bins next to the reference | `ReplayBridge`, `Global.Capture`, `Rotation`, `Reduction` | compiled evaluation, recomputed here; the rest kernel here |
| Local rigidity | 168 lists of multipliers on 116 contact rows, one for each tile, component (two centre coordinates and the turn) and sign, bound each signed error by $h/10000 + 232h^2 + 9.968\,(L - L_\star)$, where $h \le 1/250$ is the largest error; at $L_\star$ that forces $h = 0$ | `Contacts`, `Residual`, `Dual`, `DualData`, `Rigidity` | kernel here; K10 |
| Minimum | a packing at $L \le L_\star$ is a packing at $L_\star$ on the concentric board, so it is the reference, and the reference has a tile in the corner of the board of side $L_\star$ | `Minimum`, `Certification` | kernel here |
| Transfer | corner and angle on $[0, L]^2$ against centre and axis on the centred board | `Original`, `Exact` | kernel here; K4 |

Three remarks from the reading.

- **Budget exhaustion fails closed.** `search` returns `none` when its node budget or
  depth runs out, and the evaluated expression requires `isSome`. A test in
  `tests/Boundary.lean`, rebuilt here, checks that a search with no budget cannot pass.
- **The reference class is the only one allowed to be captured.** The capture flag is
  computed from the mask itself, as equality with `refMask` on all 32 labels, and
  `Classified` yields `capture = true` together with the boxes.
- **The hints are not trusted.** `ContactData.lean` says its 116 contact hints came from
  a script `candidates.py`, which is not in the repository; every hint is checked by a
  kernel decision in the same file, and the 168 multiplier lists likewise in
  `DualData.lean`.

## Author’s Build Record

The issue and `results/` describe one producer run on arm64 macOS with one worker: 116
modules, five tests, 27 evaluations, `leanchecker` on 114 modules, 30,753.18 s elapsed
“including pauses”, and `results/wall-time.txt` with 25,707.40 s user and 863.86 s
system, which is the 7.38 CPU-hours the issue states.
That file’s real-time field reads 554.45 s; `results/README.md` says it conflicts with
the driver’s timer and that the cause is unresolved.
No timer is an input to the proof.

Checked against it here:

- **The six generated C files have the producer’s digests.** `results/artifacts.json`
  lists SHA-256 values for `Sq28.Integer.c`, `Fixed.c`, `Clip.c`, `Cap.c`, `Propagate.c`
  and `Search.c`; the files Lean emitted on this x86-64 Linux machine have the same six.
- **The elapsed times of two kernel modules are pauses** (F5). The log’s `Checking`
  lines put 3,078 s on `Global.Blocks` and 452 s on `Global.Width`; here they cost 368
  and 2 CPU-seconds. The issue does say the total includes pauses.
- **The evaluations cost more here than there.** The log’s differences sum to 25,576 s
  for the 27 evaluation modules; the ratio measured here is in
  [The Replay](#the-replay).
- **Not rerun:** `leanchecker`, the type audit of the 27 generated declarations
  (`finite.inspect_types`), and the two C++ checkers.

## What This Review Decided With Its Own Programs

All programs are in the packet; each prints a receipt under `out/after-freeze/`.

**The algebra (K1, `r1357_algebra.py`, 13 checks).** The sextic is irreducible over
$\mathbb{Q}$ (it is irreducible modulo 13) and has four real roots, one in the bracket.
In the power basis of $\mathbb{Q}(t)$,
$L_\star = 23/4 - t^2 + \tfrac{17}{2}t^3 - \tfrac{15}{4}t^4 - \tfrac12 t^5$. It is a
root of the record’s minimal polynomial
$s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615$, which is irreducible, and it
equals the closed form $2(t^4 + 3t^3 - 4t^2 - t + 3)/(1 - t^2)^2$ used in the review of
issue 1260. Its expansion begins 5.82444461667405929695862875884838; the witness’s side,
the issue’s digits and the record’s reported value are truncations of it, the record’s
verified display is its ceiling at 14 places, and the record’s exact rational form lies
about $6 \cdot 10^{-20}$ above it (F8).

**The packing (K2, `r1357_packing.py`).** The standing witness
`packing/witnesses/known-best/n-028.yaml` gives 28 centres and angles to 58 digits.
Each coordinate was recognized as an element of $\mathbb{Q}(t)$ (16 half-integers, 16 of
the form $L_\star$ less a half-integer, 24 by an integer relation found at 40 decimal
places), each axis as $(1, 0)$ or $(\sin\varphi, \cos\varphi)$ with
$\varphi = 2\arctan t$, and the recognized values agree with the witness to
$5.2 \cdot 10^{-58}$. Then, with exact zero tests and exact signs:

- all 28 squares lie in $[0, L_\star]^2$, with 20 wall contacts;
- all 378 pairs have disjoint interiors, by a separating edge normal; 52 pairs touch, 40
  of them along parallel sides and 12 between a square parallel to the board and a
  tilted one;
- 16 squares are parallel to the board and 12 tilted.

The same decision refuses four mutants in the self-test (K0e): the board smaller by
$10^{-40}$, a square pushed $10^{-40}$ into a neighbour, a duplicated square, a wall
square turned. A board larger by $10^{-40}$ is accepted, with fewer wall contacts.

**The register (K3, `r1357_register.py`).** Over all 324 case files no verified bound
contradicts the claim by monotonicity.
One bound would move: the verified lower bound at 29, now 5.82124430693, is below
$L_\star$ (F9).

**The census (K8, `r1357_census.py`).** From the prose’s 32 marks alone: 35,960 sets of
four unused labels; 9,094 classes under the four maps, by enumeration and by Burnside (8
classes of size 1, 196 of size 2, 8,890 of size 4); the set $\{7, 12, 19, 24\}$ is the
least of its class and is number 8958 in sorted order, the number the issue gives its
one local case. The two shipped ledgers each list identifiers 0 to 9093 once, agree on
every verdict, and give 9,093 `EMPTY` and one `LOCAL` at 8958.

**The covering lemma, numerically (K9, `r1357_cover.py`).** On the lane’s own grid of
1,698 directions and with radius 0.4992, every gap of the cover lies outside the domain
of centres; removing a mark, or shrinking the radius to 0.45, opens gaps.
This is a floating sweep and proves nothing; the kernel proof is the source’s.

**The reference (K9 and K10, `r1357_reference.py`).** On this repository’s witness:
every square’s nearest mark is unique, the 28 labels are distinct, the largest nearest
distance is 0.498222 < 0.4995, and the unused labels are $\{8, 14, 17, 23\}$, the mirror
image of $\{7, 12, 19, 24\}$. The exact contacts of K2 give 40 wall rows and, on 44 of
the 52 touching pairs, 76 pair rows: the 116 rows the issue names.

**The Lean data as text (`r1357_leandata.py`, written after reading, 11 checks).**

- `markData` is the lane’s 32 marks at scale 4,000,000.
- The 72 blocks of `DiscreteCases.lean` hold 9,094 distinct masks of 28 set bits, and
  their unused labels are exactly one representative, the least, of each of the lane’s
  9,094 classes. So the list the evaluations run over is complete, by a count that does
  not pass through Lean.
- The five route lists hold 78, 11, 14, 6 and 4 masks, disjoint, leaving 8,981 on the
  coarse route.
- `refData` is within 1.99 units of 1/4,000,000 of the lane’s exact centres after the
  reflection in the vertical mid-line, and `upright` is true exactly on the labels of
  the 16 parallel squares.
- `ContactData.lean` holds 40 wall rows on 20 tile-and-wall contacts and 76 pair rows on
  44 pairs; `DualData.lean` holds 168 multiplier lists, one for each tile, coordinate
  and sign.

**The symmetry of the packing (`r1357_symmetry.py`, written after reading).** The exact
packing is carried to itself by the quarter turns and the half turn and by no
reflection. It therefore has two images under the eight symmetries of the board, and the
source’s four maps reach both.

## Controls

| Control | Decides | Result |
| --- | --- | --- |
| K0a to K0f | the lane’s exact arithmetic, on cases with known answers | all pass |
| K1 | the algebra of the side | accepted, 13 of 13 |
| K2 | Ellsworth’s packing at exactly $L_\star$ | valid; four mutants refused |
| K3 | the claim against every case file | accepted; one bound would move (F9) |
| K4 | the statement, by a Lean bridge to the blind reference | proved, three standard axioms |
| K5 | the predicate is neither empty nor trivial | `Fits 1 1`, `¬ Fits 2 1`, side 5 refused and side 6 granted; three mutants refused |
| K6 | the axiom report is live | `sorryAx` and the compiler axiom are both named |
| K7 | stability against the record | no contradiction; see [the comparison](#comparison-with-the-record-on-main) |
| K8 | the counts of the case analysis | 35,960 and 9,094 reproduced; ledgers consistent |
| K9 | shipped data, as far as documented | marks, labels and cover accepted; the exact recheck of rational certificates was dropped (below) |
| K10 | contact counts | 40 wall rows and 76 pair rows from K2’s exact contacts |

**One planned control was not run.** K9 was to recheck a sample of the 168 rational
combinations exactly.
`proof/stress.json` holds 168 lists of `[row, multiplier]` but neither the rows nor
their order, so no checker could be written from the prose alone, and the note frozen
with the checkers says so.
The combinations are checked by the kernel in `DualData.lean`, rebuilt here.

## The Replay

**Setup.** Lean 4.36.0 from an earlier lane’s toolchain and a Mathlib already built at
the pinned commit, used read-only.
The lane’s driver `programs/replay/replay.py` elaborates one module per `lean` process
with an empty environment, no network, one thread, and the flags of the source’s
`check.py` (`-j1 -DwarningAsError=true`, `-M3800`, and `-M2200 --load-dynlib` for an
evaluation). It samples the process once a second and stops it at 6 GiB resident or at
the cap.

**The kernel-only part: complete.**

- All 86 modules of the source that import no evaluation were rebuilt: 85 from the
  pinned files unchanged, and `Sq28.Global.Blocks` in 31 pieces (next item).
  117 `lean` runs, 1,046 CPU-seconds, largest resident set 4,698 MB.
- **`Global.Blocks` was split**, since the producer’s log priced it above the lane’s
  limit for one computation.
  `split_blocks.py` copies each of its 31 blocks, statement and proof term byte for
  byte, into a module of its own, renaming `private theorem blockNN` so that it can be
  imported, and keeps the source’s statement and proof term of `tangent_cover`. Every
  module downstream is the source’s file unchanged.
  The pieces cost 9.7 to 13.8 CPU-seconds each, so the split turned out not to be
  needed.
- **`Global.AllMasks` aborted under the source’s `-M3800`** (F3) and was rebuilt with
  `-M5800`: 339 CPU-seconds, 4,698 MB resident, 2,235 MB anonymous.
  The modules after it were built with the same flag.
- The five test files pass.
- `R1357Conditional.lean` proves `R1357.claim_of_checks` and prints the 12 axiom reports
  quoted above. It imports all of Mathlib beside the rebuilt modules; its resident set
  peaked at 6,495 MB, of which 280 MB were anonymous, so the 6 GiB stop was read on
  anonymous memory for this one file of the lane’s (F11).

**The evaluations: 9 of 27.** The shared library was built from the C emitted here, with
the flags of `finite.py` and the compiler bundled with the toolchain.
The queue ran cheapest first by the producer’s seconds, two at a time, each under a cap
of 30 CPU-minutes, inside the lane’s budget of 3.5 CPU-hours.
“Masks” is the number of the 9,094 classes the evaluation decides, read from the
source’s tables.

| Evaluation | Masks | Producer, s | Result here | CPU here, s | Ratio | Runs stopped here |
| --- | --- | --- | --- | --- | --- | --- |
| `Bridge` | refinement | 16 | `true` | 16 | 0.99 | none |
| `Band00` | 1,280 | 1,027 | not run | n/a | n/a | none |
| `Band01` | 1,152 | 1,024 | not run | n/a | n/a | none |
| `Band02` | 512 | 957 | not run | n/a | n/a | none |
| `Band03` | 384 | 1,204 | not run | n/a | n/a | none |
| `Band04` | 896 | 1,044 | not run | n/a | n/a | none |
| `Band05` | 896 | 1,011 | not run | n/a | n/a | none |
| `Band06` | 512 | 902 | not run | n/a | n/a | none |
| `Band07` | 256 | 1,035 | not run | n/a | n/a | none |
| `Band08` | 256 | 1,057 | not run | n/a | n/a | none |
| `Band09` | 768 | 993 | not run | n/a | n/a | none |
| `Band10` | 384 | 921 | not run | n/a | n/a | none |
| `Band11` | 372 | 632 | `true` | 1,106 | 1.75 | none |
| `Band12` | 249 | 1,069 | not run | n/a | n/a | none |
| `Band13` | 122 | 886 | not run | n/a | n/a | none |
| `Band14` | 114 | 1,038 | not run | n/a | n/a | none |
| `Band15` | 126 | 663 | `true` | 1,374 | 2.07 | none |
| `Band16` | 255 | 411 | `true` | 754 | 1.84 | 602 CPU-s, wall limit |
| `Band17` | 114 | 664 | `true` | 1,420 | 2.14 | none |
| `Band18` | 120 | 681 | `true` | 1,344 | 1.97 | none |
| `Band19` | 115 | 488 | `true` | 910 | 1.87 | 189 CPU-s, by hand |
| `Band20` | 98 | 728 | `true` | 1,406 | 1.93 | none |
| `Focus` | 78 | 2,066 | not run | n/a | n/a | none |
| `Medium` | 11 | 504 | `true` | 790 | 1.57 | 186 CPU-s, by hand |
| `Fine` | 14 | 1,391 | not run | n/a | n/a | none |
| `Mixed` | 6 | 925 | not run | n/a | n/a | none |
| `Extra` | 4 | 2,239 | not run | n/a | n/a | none |

- **Not run:** `Band00`, `Band01`, `Band02`, `Band03`, `Band04`, `Band05`, `Band06`,
  `Band07`, `Band08`, `Band09`, `Band10`, `Band12`, `Band13`, `Band14`, `Focus`, `Fine`,
  `Mixed`, `Extra`.
- **Stopped runs of evaluations that later completed** are in the last column; none of
  them returned a value.
- **The queue ended at the lane’s stop of 3.5 CPU-hours.** The next in line, `Band13`,
  would have passed it.
- **CPU.** The completed evaluations took 9,120 CPU-seconds and the stopped runs 977.
  The largest resident set of an evaluation was 1,881 MB.
- **Each completed evaluation printed its axiom report:** `propext`, `Classical.choice`,
  `Quot.sound` and its own `…._native.decide.ax_1_1`.

**What the replayed evaluations cover.** The 8 first-pass evaluations completed here
decide 1,211 of the 9,094 classes, 13.3 percent by count and 18.7 percent of the first
pass by the producer’s seconds.
The reference class, number 8958, is decided by `Band19`, which is among them: its
capture in the 7/16 boxes and the refinement from those boxes (`Bridge`) were both
recomputed here. The source’s five finer routes hold 113 classes and 7,125 producer
seconds, more than a quarter of the first pass; of those, `Medium` was completed here.

## What a Full Replay Would Cost

The 27 evaluation modules sum to 25,576 s in the producer’s log.
The 8 first-pass evaluations completed here took 1.6 to 2.1 times their producer
seconds, so the whole set is of the order of 11 to 15 CPU-hours on this machine as it
was loaded, in 27 independent pieces that can run side by side.
Part of that ratio may be the load: CPU time here was measured on four cores shared with
other lanes, at a load average between 3 and 40. The limit of 30 CPU-minutes for one
computation is too low for a full replay on this machine: at the largest ratio measured,
all 18 evaluations not completed would pass it, and at the smallest, 4 would.
`Focus` (2,066 s), `Fine` (1,391 s) and `Extra` (2,239 s) were never queued for that
reason. The kernel-only part adds 18 CPU-minutes.
That is inside the owner’s cap of 40 CPU-hours an item and outside this lane’s 4.

A replay does not remove the trust in compiled code; it shows that a second machine,
operating system and C toolchain compute the same 27 Booleans from byte-identical C. A
different kind of check would be the source’s two C++ checkers, which share its
reduction and data, or a search written independently of both.

## Comparison With the Record on `main`

**Bounds.** The claim lies inside the record’s interval at 28 and equals its upper end
to every recorded digit.
If accepted it supersedes the verified lower bound of T-440 ($5.74678933893$, issue
1325\) and the earlier ones, among them the continuous-pose report T-192 ($1149/200$),
whose replay issue 780 still tracks as blocked on compute.

**Local isolation, T-423.** The review of issue 1260 verified clean-room that
Ellsworth’s packing is isolated at the fixed side $L_\star$ in five boxes, with 116
exact contacts and 168 nonnegative dual rows.
The source’s local half has the same shape and the same counts, and credits Gold14526
for it; its rows and multipliers are its own Lean data, checked by the kernel.

**Centre-only stability, T-447.** That result says: if every centre is within 7/16 of
its reference and the board is the centred one of side $L_\star + 2h$ with
$h \le 10^{-4}$, then centres are within $17h$ and tangents within $22h$. In the
source’s units that is $8.5\,(L - L_\star)$ and $11\,(L - L_\star)$ for
$L - L_\star \le 2 \cdot 10^{-4}$. The source’s first pass captures the reference class
in the same 7/16 box, so its refinement and local steps cover ground that T-447 already
covers by other code.
The source’s stability theorem is global, with no box hypothesis, holds for
$L - L_\star \le 5.4 \cdot 10^{-6}$, and gives $10.1\,(L - L_\star)$ for centres and for
angles in radians. Both are upper bounds and neither contradicts the other; T-447’s
constant for centres is the smaller.

**Near-axis exclusion, T-448.** At any side up to 5.82445 at least four tiles are tilted
by more than $\arctan(73/5000) \approx 0.84^\circ$. The source’s `count_tilts` gives
twelve tiles between $30.288^\circ$ and $30.295^\circ$ at such a side, which agrees.

**Translates.** At a side $L > L_\star$ the packing may be translated by up to
$(L - L_\star)/2$ inside the centred board.
Such a translate satisfies the stability bound, so the theorem does not exclude it.

**Uniqueness.** The record marks the case `locally-rigid`, verified.
The source’s uniqueness is global, up to four maps and relabeling, which equals
uniqueness up to all eight symmetries by the exact symmetry check above.

**A consequence by monotonicity.** $s(29) \ge s(28)$, so an accepted claim would raise
the verified lower bound at 29 from 5.82124430693 to $L_\star$ (F9).

**Later reports that cite this one.** Issues 1363 (Joost de Winter, $s(29) > 5.849$) and
1373 (Yubin Kim, $s(29) > 5.890$ and bounds at 41 and 42) say they use the mark method
of this source; `main` reviews both in
[one document](review-2026-12-23-de-winter-1363-kim-1373-lower-bounds-n29-n41-n42.md)
and registers neither.
Both bounds are above $L_\star$ and below the verified upper bound at 29, so they are
consistent with the claim.
This lane read that review’s first screen and the three lines that name this source, and
no more.

## Stated Provenance

- **Credit name:** FFMeat, with the request “Please retain David Ellsworth’s credit for
  the 2025 packing.”
- **AI assistance, from the issue:** “OpenAI Codex selected the 28-square case,
  developed the argument, wrote the Lean formalization and verification code, and
  prepared the exposition and figure.
  The same AI system ran the checks in separate sessions.”
- **Lineage the source names:** Ellsworth for the configuration; Gold14526 for the local
  contact and centre-isolation arguments (issues 1260 and 1314); Michael Lingzhi Li and
  wlo2 for assigning interior marks and splitting into cases, at 26 and 27 squares;
  Migael Strydom and Joost de Winter for bounding positions by orientation and
  propagating separation; the Squares Project for the record and the previous lower
  bound (issue 1325).
- **What the issue says is not done:** “No external replay or human expert review is
  claimed.”
- **The commit** is authored under a GitHub no-reply address; nothing else identifies
  the submitter.

## What the Checkers Share

- **Lean and the two C++ checkers** share the reduction, the marks, the reference, the
  angular grids and the local argument, by the issue’s own account.
  They differ in clipping, propagation and branching, and reach different node counts.
- **The evaluations and the kernel-only part** share the definitions of the search: the
  kernel proves the search sound as a Lean function, and the compiled code is trusted to
  compute that function.
- **This review and the source** share Lean, Mathlib and, for the evaluations, the Lean
  compiler; the C compiler, operating system and processor differ from the producer’s.
  The lane’s own programs share nothing with the source’s code: K1 to K3 used this
  repository’s witness and case files, and K8 to K10 the source’s prose.
- **The bridge** takes the source’s statement as text; it would not notice if
  `Solution.lean` proved a different statement under the same name, which is why the
  conditional theorem is taken from the source’s modules and not from the text.

## Findings

No blocking finding.

**Major**

- **F1. The lower bound rests on 27 compiled evaluations.** Lean’s kernel does not check
  them; each enters the theorem as an axiom named
  `Sq28.Discrete.passedX._native.decide.ax_1_1`. The issue states this and it is not a
  defect of the proof.
  Everything else is kernel-checked, on the producer’s machine and here.
- **F2. Nobody but the producer has run all 27 evaluations.** The issue says no external
  replay is claimed. This review recomputed 9 of them; see
  [What a Full Replay Would Cost](#what-a-full-replay-would-cost).

**Minor**

- **F3. `check.py` would stop on Linux.** Its `-M3800` aborts `Global.AllMasks` with
  `lean::memory_exception` at 3.8 GB resident, of which 1.3 GB anonymous; the mapped
  Mathlib files count toward Lean’s threshold here.
  `-M5800` suffices.
- **F4. No licence and no tag.** The packet retains no file of the source: it quotes the
  top statement and regenerates the split of `Global.Blocks` from the pin.
- **F5. The producer’s per-module times include unmarked pauses**, 3,078 s on
  `Global.Blocks` and 452 s on `Global.Width` against 368 and 2 CPU-seconds here.

**Notes**

- **F6.** The issue links its exposition and timing note at a later revision than the
  pin; only four documentation files differ.
- **F7.** Reviewer and producer are of different system families.
- **F8.** The record’s exact verified upper bound at 28 is a rational about
  $6 \cdot 10^{-20}$ above $L_\star$, and the standing witness carries a numerical
  receipt. K2 is an exact decision at $L_\star$ itself.
- **F9.** By monotonicity the claim would raise the verified lower bound at 29. No
  recorded bound contradicts the claim.
- **F10.** The lane’s first runs of the evaluations used a wall limit of 30 minutes on a
  machine at load 20 to 40; one run was stopped by it and two by hand before the
  coordinator said the limit is CPU time.
  Those runs cost 977 CPU-seconds and are listed in the table.
- **F11.** The 6 GiB stop was read on resident memory for the source’s modules and on
  anonymous memory for the lane’s one file that imports all of Mathlib.
- **F12.** `ContactData.lean` names a hint generator, `candidates.py`, that is not in
  the repository. Nothing rests on it.

## Questions for the Author

1. Would you add a licence, and a tag at the pinned commit?
2. Would you raise `-M3800` in `check.py`, or note that it holds on macOS only?
3. Can `candidates.py` be published, for completeness?
4. `proof/stress.json` lists multipliers by row number.
   Is the order of the 116 rows the order of `contactHints` in `ContactData.lean`?

## Open Questions for the Owner

This review decides none of these.

1. **Evidence class.** How is a lower bound classed whose 27 finite facts are compiled
   evaluations recorded as Lean axioms, when everything else is kernel-checked and was
   rebuilt here, and 9 of the 27 evaluations returned `true` here?
2. **Full replay.** Is the replay of the remaining 18 evaluations ordered?
   This review’s estimate is of the order of 11 to 15 CPU-hours on a machine loaded as
   this one was. And is a second route wanted before any status change: the source’s two
   C++ checkers, or a search written independently?
3. **Credit.** FFMeat asks that Ellsworth’s credit for the packing be retained.
   The issue says an AI system chose the case and did the work at FFMeat’s direction,
   and names the lineage quoted under [Stated Provenance](#stated-provenance).
4. **Uniqueness and stability.** Are they recorded, and how do they stand beside T-423,
   T-447 and T-448?
5. **Consequences.** The lower bound at 29 by monotonicity, and whether the verified
   upper bound at 28 becomes the algebraic number.
6. **Licence.** The source repository states none.
   This packet retains no source file; anything more would need the author’s word.
7. **Issue 780.** If the claim is accepted, does the tracked replay of T-192 lapse?

## What Was Not Checked

- 18 of the 27 evaluations: `Band00`, `Band01`, `Band02`, `Band03`, `Band04`, `Band05`,
  `Band06`, `Band07`, `Band08`, `Band09`, `Band10`, `Band12`, `Band13`, `Band14`,
  `Focus`, `Fine`, `Mixed`, `Extra` not run.
- The axiom report and the build of `Sq28.Results`, `Sq28.Solution` and `Sq28`, which
  import all 27.
- `leanchecker` on any module, and any second kernel.
- The type audit of the generated axioms as the source runs it (`finite.inspect_types`);
  for the evaluations replayed here the driver’s log holds Lean’s own axiom report.
- The two C++ checkers, `verify.py`, `audit/run.py` and every other Python file of the
  source except `lean/check.py` and `lean/finite.py`, which were read.
- `audit/PlainStatement.lean`, read and not built.
- The source repository’s description and licence field on GitHub: its API was refused
  for this session, and the refusal was not routed around.
  Refs, commits and files were read by `git`.
- The exposition `PROOF.md` as mathematics.
  It was read to write the checkers of step 3; the proof reviewed is the Lean one.

## What I Ran

Times are CPU on a shared four-core x86-64 Linux machine whose load average ran between
3 and 40.

| Step | Command | Result | CPU |
| --- | --- | --- | --- |
| K0 | `r1357_selftest.py` | all pass | seconds |
| K1 | `r1357_algebra.py CASE WITNESS` | ACCEPTED | seconds |
| K2 | `r1357_packing.py WITNESS` | VALID | about a minute |
| K3 | `r1357_register.py packing/frontier` | ACCEPTED | seconds |
| K8 | `r1357_census.py` on the two ledgers | ACCEPTED | seconds |
| K9 | `r1357_cover.py` | ACCEPTED | half a minute |
| K9, K10 | `r1357_reference.py WITNESS` | ACCEPTED | about a minute |
| Data | `r1357_leandata.py SRC/lean WITNESS` | ACCEPTED, 11 of 11 | 8 s |
| Symmetry | `r1357_symmetry.py WITNESS` | stabiliser of order 4 | seconds |
| Word search | `r1357_tokens.py SRC OUT BRIDGE` | one hit in the Lean files, a comment; the top statement equals the bridge’s copy | seconds |
| K4 to K6 | `replay/controls.sh` | reference, bridge and controls elaborate; three mutants refused | under a minute |
| Kernel-only replay | `replay/replay.py … Sq28.Proofs`, with `split_blocks.py` | 86 modules, 117 runs | 1,046 s |
| Tests | `lean … tests/*.lean` | five pass | 7 s |
| Conditional theorem | `lean … R1357Conditional.lean` | proved, three standard axioms | 5 s |
| Shared library | `replay/native.sh` | six C files with the producer’s digests | 3 s |
| Evaluations | `replay/queue.sh`, two workers | 9 of 27 `true` | 9,120 s, and 977 s in stopped runs |
| Whole lane |  |  | about 3.4 CPU-hours of 4, of which 16 minutes are an allowance for runs outside the driver’s log |

## After the Freeze

`frozen/findings.txt` was written while the queue of evaluations was running.
Against it, this document differs in four places, and in no verdict or severity:

- **Evaluations.** The frozen text has one completed, `Bridge`; eight first-pass
  evaluations completed after it, all `true`.
- **Cost.** The frozen estimate of a full replay, 10 to 14 CPU-hours, rested on one
  stopped run. The estimate here rests on eight completed ones.
- **A count.** The frozen text says 173 uses of `decide +kernel`; the Lean files hold
  171, and the other two are mentions in files that are not Lean.
- **Two additions from later reading:** F12, and owner question 7 on issue 780.

## Comparison With Earlier Reviews

The reviews of issues 1260 and 1314 were read after the findings were frozen.

- **Issue 1260** (Gold14526, 15 December 2026) gave the record T-423 and the closed form
  $2(t^4 + 3t^3 - 4t^2 - t + 3)/(1 - t^2)^2$ on the same sextic.
  That review reconstructed the packing exactly, as K2 does here with separate code, and
  found 116 exact contacts and 168 dual rows, the counts of the source’s local half.
  It also recorded that the submission carried no licence for newly authored files and
  retained no third-party bytes; the same holds here.
- **Issue 1314** (Gold14526, 17 December 2026) gave T-446, T-447 and T-448. Its second
  pass asked how angles are confined from centres alone and listed what a verifier must
  show. The source answers the global form of that question by a different route, the
  nearest-mark labels and the search over 9,094 classes, and uses a refinement on 205
  angular bins where that archive used 211. The bound 5.82445 is the same number in
  both: it is the side to which T-448 applies and the side of the source’s board $B$.
- **Neither review claimed the lower bound $L_\star$.** The findings frozen here did not
  change on reading them.

## Relation to the Import

This is the stage 4 record for issue 1357. It adds no registry row.
On `main` the triage row for the issue in `packing/campaign/result-requests.yaml` queues
its two results, the exact value and the uniqueness with stability, under bead
`think-94pq`, where the owner’s decisions are held.
What would follow, if the owner decides to import, is for the import lane: an entry for
the exact value with the evidence class the owner chooses, the fate of the lower bounds
it supersedes, the consequence at 29, and the credit line.
The packet holds what such an entry would cite.

## Addendum (2026-12-24): Replay of the Remaining 18 Evaluations

**The 18 evaluations this review left unrun were replayed after it merged, and all 18
returned `true`. None was stopped and none failed.** With the 9 of
[The Replay](#the-replay), each of the 27 compiled evaluations of the pinned source has
now returned `true` on this machine, and all 9,094 classes are decided here: 1,211 by
the first replay and 7,883 by this one.
The nine of the first replay were then run again and returned `true` again, each with a
compiled module byte-identical to the first replay’s. With all 27 compiled,
`Sq28.Results`, `Sq28.Solution` and the source’s root file were built here, and Lean’s
axiom report for `Sq28.squares_in_squares_28` names `propext`, `Classical.choice`,
`Quot.sound` and the 27 generated assertions: the same 30 names, in the same order, as
the producer’s `results/theorem-axioms.txt`. This addendum records what was run and what
came out. It states no rung and changes no registry record.
But for a pointer under the opening paragraph, the sections above stand as they were
merged on 23 December, with their count of 9 of 27.

**Run:** 2026-12-23T10:56Z to 2026-12-24T02:23Z by the same lane, `lane-r1357`, under
bead `think-f2nh`, on the same shared four-core machine.
Receipts, programs and digests are in
[`replay-remaining-2026-12-23/`](../../../packing/resources/web/ffmeat-1357-review-2026-12-23/replay-remaining-2026-12-23/)
of the packet; `sha256sum -c digests.txt` from that directory checks them.

### The Record on `main`

Between the review and this addendum `main` registered the claim as T-465, with the
evidence entries `E-n028-ffmeat-1357-lean-report` and
`E-n028-ffmeat-1357-lean-partial-replay`. As read at `main` `85f32eaf16`, those entries
say that this lane recomputed 9 of the 27 evaluations and that the other 18 had not been
rebuilt here, at an estimated 11 to 15 CPU-hours.
They record no replay of the evaluations by anyone else.
This addendum supplies those 18, at a measured 14.97 CPU-hours.
It edits none of those entries; what they say after this is for the owner and the import
lane.

### Setup

- **Source.** A fresh `git clone --no-checkout`, the pin
  `d0f86062a086592834b87d587424d96d3a505299` with tree
  `cabe69ec7d9c2656bbaeb6db425acd9a0815cf9d` extracted into an empty directory, 158
  files. `sha256sum -c SHA256SUMS`: 157 of 157 lines hold.
- **Toolchain.** The same Lean 4.36.0 (commit `611c117bfaf7`) and the same Mathlib build
  at `fc4f59e577fe`, both read-only.
- **Driver.** `programs/replay/replay.py` as merged, unchanged: one `lean` process for
  each module, empty environment, no network, one thread, the source’s flags, a stop at
  6 GiB resident.
- **Shared library.** The 12 modules under `Sq28.Routes` were rebuilt and the six C
  files emitted again; `native.sh` built the library.
  Its seven digests equal those of the first replay line for line; the six of the C
  files are the ones the review compared with the producer’s record.
- **Limits, set by the lane’s coordinator inside the owner’s 40 CPU-hours for an item.**
  At first 90 CPU-minutes for one evaluation and 14 CPU-hours for the lane; from 13:30Z,
  after the first ratios were reported, 120 CPU-minutes and 17 CPU-hours for the 18; a
  further 4 CPU-hours for the nine re-runs and the top theorem; 150 CPU-minutes for
  `Extra`, which ended inside 120.
- **Scheduling.** Cheapest first by the producer’s seconds.
  One evaluation at a time while other lanes were computing, two when they left room,
  three for four minutes by a fault of the lane’s scheduler; `Extra` with nothing of the
  lane’s beside it. The lane’s `governor.sh` paused its own younger evaluation with
  `SIGSTOP` when the load rose and resumed it later, which changes wall time and not CPU
  time.

### The Evaluations

“Classes” is the number of the 9,094 classes the evaluation decides.
“Load” is the mean one-minute load average while the evaluation was in flight, the
lane’s own processes included; for the four that ran before the sampling began it is the
value at the start. The last column is the first replay, from [The Replay](#the-replay).

| Evaluation | Classes | Producer, s | Result in this replay | CPU here, s | Ratio | Load | Runs that did not complete | First replay, CPU s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `Bridge` | refinement | 16 | `true` | 19 | 1.19 | 1.9 at start | none | `true`, 16 |
| `Band00` | 1,280 | 1,027 | `true` | 2,074 | 2.02 | 2.4 | none | not run |
| `Band01` | 1,152 | 1,024 | `true` | 2,280 | 2.23 | 3.8 | none | not run |
| `Band02` | 512 | 957 | `true` | 2,018 | 2.11 | 2.7 | none | not run |
| `Band03` | 384 | 1,204 | `true` | 3,103 | 2.58 | 2.9 | none | not run |
| `Band04` | 896 | 1,044 | `true` | 2,865 | 2.74 | 2.5 | none | not run |
| `Band05` | 896 | 1,011 | `true` | 2,450 | 2.42 | 4.3 | none | not run |
| `Band06` | 512 | 902 | `true` | 2,075 | 2.30 | 4.0 at start | none | not run |
| `Band07` | 256 | 1,035 | `true` | 2,500 | 2.42 | 2.5 | none | not run |
| `Band08` | 256 | 1,057 | `true` | 3,039 | 2.88 | 2.6 | none | not run |
| `Band09` | 768 | 993 | `true` | 2,796 | 2.82 | 4.9 | none | not run |
| `Band10` | 384 | 921 | `true` | 2,439 | 2.65 | 3.9 at start | none | not run |
| `Band11` | 372 | 632 | `true` | 1,398 | 2.21 | 4.0 | none | `true`, 1,106 |
| `Band12` | 249 | 1,069 | `true` | 2,985 | 2.79 | 2.8 | none | not run |
| `Band13` | 122 | 886 | `true` | 1,887 | 2.13 | 3.4 at start | none | not run |
| `Band14` | 114 | 1,038 | `true` | 2,673 | 2.57 | 2.8 | none | not run |
| `Band15` | 126 | 663 | `true` | 1,764 | 2.66 | 6.9 | none | `true`, 1,374 |
| `Band16` | 255 | 411 | `true` | 1,164 | 2.83 | 2.0 | none | `true`, 754 |
| `Band17` | 114 | 664 | `true` | 1,789 | 2.69 | 3.1 | none | `true`, 1,420 |
| `Band18` | 120 | 681 | `true` | 1,500 | 2.20 | 3.3 | none | `true`, 1,344 |
| `Band19` | 115 | 488 | `true` | 1,354 | 2.77 | 7.5 | none | `true`, 910 |
| `Band20` | 98 | 728 | `true` | 1,810 | 2.49 | 3.7 | none | `true`, 1,406 |
| `Focus` | 78 | 2,066 | `true` | 5,056 | 2.45 | 2.5 | none | not run |
| `Medium` | 11 | 504 | `true` | 1,095 | 2.17 | 3.7 | none | `true`, 790 |
| `Fine` | 14 | 1,391 | `true` | 4,068 | 2.92 | 3.0 | none | not run |
| `Mixed` | 6 | 925 | `true` | 2,804 | 3.03 | 1.9 at start | none | not run |
| `Extra` | 4 | 2,239 | `true` | 6,793 | 3.03 | 2.4 | none | not run |

- **All 18 returned `true`, and so did the nine run again**, each printing its axiom
  report: `propext`, `Classical.choice`, `Quot.sound` and its own
  `…._native.decide.ax_1_1`.
- **No run was stopped, by the driver or by hand, and none failed.**
- **CPU.** The 18 took 53,906 CPU-seconds, 14.97 CPU-hours, against 20,789 producer
  seconds: 2.59 times, from 2.02 (`Band00`) to 3.03 (`Mixed`, `Extra`). `Extra` took
  6,793 CPU-seconds, 113 minutes.
- **The ratio is higher than in the first replay**, which measured 1.57 to 2.14. It does
  not follow the load: `Band13` cost 2.13 times at a load near 4 and `Extra` 3.03 times
  at 2.4 with nothing of the lane’s beside it.
  The eight first-pass evaluations run in both replays cost 1.12 to 1.54 times their own
  first-replay CPU, from the same C and the same library, so the difference lies in the
  machine as it was during this run, not in the evaluations.
  The cause was not found; no step of this replay depends on it.
- **Memory.** Each of the 27 evaluations peaked between 1,741 and 1,977 MB resident.

### The Nine of the First Replay, Run Again

`Sq28.Solution` imports all 27 evaluation modules, and the nine compiled in the first
replay were deleted with its scratch tree, so the nine were run again.
All nine returned `true`, in 11,892 CPU-seconds against 9,120 in the first replay.
Each compiled module has the SHA-256 the first replay recorded for it: two runs of the
same nine evaluations, twelve hours or more apart, wrote the same nine files.
So all 27 evaluations were also computed within this one run, in 65,798 CPU-seconds,
18.28 CPU-hours, against the 25,576 seconds of the producer’s log.

### The Kernel-Only Part and the Top Theorem

- **All 86 modules that import no evaluation were rebuilt from the pinned files
  unchanged:** 86 `lean` runs, 1,118 CPU-seconds, largest resident set 4,752 MB
  (`Sq28.Global.AllMasks` under `-M5800`, as before).
  `Sq28.Global.Blocks` was compiled whole this time, in 385 CPU-seconds and 3,088 MB
  resident, so no module of this build is a piece cut by the lane.
- **The three modules that import the evaluations were then compiled:** `Sq28.Results`
  (1.2 CPU-seconds), `Sq28.Solution` (3.3 CPU-seconds, 2,836 MB resident) and the root
  file `Sq28` (1.8 CPU-seconds, 2,606 MB), from the pinned files, under `-M5800` and the
  stop at 6 GiB resident, which no process reached.
  With them all 116 modules of the source have been compiled on this machine in one
  build.
- **The axiom report of the top theorem.** The root file ends with
  `#print axioms Sq28.squares_in_squares_28`. Lean printed 30 names here: `propext`,
  `Classical.choice`, `Quot.sound`, and one
  `Sq28.Discrete.passedX._native.decide.ax_1_1` for each of the 27 evaluations.
  The list equals the producer’s `results/theorem-axioms.txt` name for name and in
  order; `out/axioms.txt` holds it.
- **What was retained of the other reports.** The root file prints 16 axiom reports and
  the driver keeps the last 6,000 characters of Lean’s output.
  Those hold the last four reports whole, for `Sq28.Original.optimum`,
  `Sq28.Original.criterion`, `Sq28.Original.minimum` and the top theorem, and the four
  lists are equal. The first 12 were printed and not kept.

### What This Changes in the Review Above

- **[Claims by Status](#claims-by-status).** “The 27 evaluations return `true`” is now
  verified here for all 27. “The final theorem depends on the three standard axioms and
  27 generated assertions” was verified by reading; Lean has now printed that report on
  this machine. Of the row on the producer’s build, the 116 modules have been built here;
  `leanchecker` has still not been run.
  Uniqueness and stability were verified conditional on the evaluations, which are the
  27 that have now all returned `true` here.
- **[What Was Not Checked](#what-was-not-checked).** The first item is done.
  So is the second, the build and axiom report of `Sq28.Results`, `Sq28.Solution` and
  `Sq28`. The other items stand: no `leanchecker`, no second kernel, no type audit as
  the source runs it, neither C++ checker, and no search written independently.
- **[Findings](#findings).** F2 recorded that nobody but the producer had run all 27
  evaluations; this lane has now run them.
  F1 stands as written, and so do the other findings.
- **[Open Questions for the Owner](#open-questions-for-the-owner).** Question 1 was put
  with 9 of the 27 evaluations returned `true` here and now stands with all 27. The
  estimate in question 2 is replaced by a measurement, and the replay it asks about has
  been run; its second half stands, and so do the other five questions.
- **What a replay shows is unchanged.** The 27 Booleans were computed here from C that
  is byte-identical to the producer’s, on a second machine, operating system and C
  toolchain. Each is still recorded as an axiom, and Lean’s kernel checked none of them.

### Deviations

- **Three of the lane’s evaluations ran at once for four minutes** (14:07Z to 14:11Z),
  and two ran at times while the load was above 2, against the rule of that hour.
  The scheduler was corrected and the governor added; `out/notes.txt` has the times.
- **The scheduler was restarted seven times** to change its rule, its caps or its queue.
  No restart touched an evaluation in flight.
- **Two re-runs and the kernel-only rebuild ran before `Extra`**, beside `Focus`, so
  that `Extra` could run with nothing of the lane’s beside it.
- **`top.sh` was started by hand**, with a cap of 2,600 CPU-seconds for each of its
  three modules, so that the lane stayed inside its 21 CPU-hours whatever they cost.
  They took 6 CPU-seconds together.
- **Load was sampled once a minute from 13:33Z only.** For `Band13`, `Band06`, `Band10`
  and most of `Mixed` the lane has its own readings of `uptime`, about every ten
  minutes, in `out/notes.txt`.

### What I Ran in the Addendum

| Step | Command | Result | CPU |
| --- | --- | --- | --- |
| Source | clone, `git archive`, `sha256sum -c SHA256SUMS` | 157 of 157 lines hold | seconds |
| Modules under `Sq28.Routes`, with C | `replay/replay.py --emit-c Sq28.Routes` | 12 modules | 18 s |
| Shared library | `replay/native.sh` | seven digests equal to the first replay’s | seconds |
| The 18 evaluations | `queue2.sh` with `governor.sh`, each one `replay/replay.py --dynlib` | 18 of 18 `true` | 53,906 s |
| Kernel-only part | `kernel.sh` | 74 more modules, 86 in all | 1,100 s |
| Re-runs of the first nine | `queue2.sh` | 9 of 9 `true`, compiled modules byte-identical to the first replay’s | 11,892 s |
| Top theorem | `top.sh` | `Sq28.Results`, `Sq28.Solution` and `Sq28` compiled; axiom report equal to the producer’s | 6 s |
| Tally | `tally2.py` | `out/summary.json` and the table above | seconds |
| Whole lane, in the driver’s logs |  | 116 `lean` runs, none stopped, none failed | 66,923 s, 18.59 CPU-hours of 21 |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing. -->
