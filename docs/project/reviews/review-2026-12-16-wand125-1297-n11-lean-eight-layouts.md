# wand125’s Lean 4 Proof of s(11) and of the Eight Optimal Layouts (#1297): Stage 4 Technical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1297](https://github.com/jlevy/squares/issues/1297) (“Lean 4 proof of the eight
optimal layouts for eleven squares (T-112, T-060)”, filed 2026-12-16T13:39:16Z by
`wand125`, no comments and no labels when read).
It asks the project to register “P1 Clip r9”, the folder `lean/n11-four-sections` of
[wand125/square-packing](https://github.com/wand125/square-packing/tree/e2c24cabb4c599878e75315a4e96ab9d556e2cb8/lean/n11-four-sections)
at commit `e2c24cabb4c599878e75315a4e96ab9d556e2cb8`, as a separate Lean formalization
of `T-060` (optimality) and of `T-112` (the equality case), credited to `wand125`.

**Reviewed at:** `main` at `fd7daf2538`.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1297` (bead `think-ngva`). The issue says “AI tools
assisted the work and this report” and names none, so whether the reviewer and the
producer are of different system families is not known.
The lane froze its plan and controls (`b2e043d55f`) before it opened the proof, its
clean-room checkers (`2510756f86`) before it opened the source’s programs, and its
findings (`400bd118b3`) before it wrote this document or read an earlier review of
either result. Programs, digests and receipts are in
[`packing/resources/web/wand125-1297-review-2026-12-16/`](../../../packing/resources/web/wand125-1297-review-2026-12-16/README.md).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It registers nothing.

## Summary for the Author

Thank you for a package that states its theorem in plain Lean in one audit file, pins
its toolchain, records its own two builds module by module, and says where its method
comes from. That made a partial replay possible inside a four-hour review.

- **The theorem says what the issue says.** `S11.Single.completed` is this project’s
  $s(11)$ problem with no hidden hypothesis: any real angle per tile, closed squares,
  disjoint interiors, the closed box, every tile side $a > 0$ and every real box side.
  Its $T$ is the record’s number, and its eight layouts are exactly the eight symmetric
  images of the Trump packing this project holds, by an exact computation of ours.
- **The trust base is the Lean kernel and nothing else of note.** We found no `sorry`,
  no declared axiom, no `native_decide`, no compiler-trusting attribute and no custom
  syntax in the 114 modules.
  The finite part is 205 `decide +kernel` checks on natural numbers.
- **We rebuilt 72 of your 114 modules, and every object matched yours byte for byte.**
  71 of them also pass the toolchain’s `leanchecker`. That covers all the geometry, so
  both theorems are checked here given the localization statement `Resolved Fits`.
- **We did not rebuild the witness chain that proves `Resolved Fits`.** On our host one
  `Run` module took ten minutes and ten gibibytes, and the second was killed by the
  host’s memory limit; 33 of the 205 kernel checks ran.
  For the remaining 42 modules we rely on your two recorded builds and on our reading of
  the sources.
- **One request.** “All eight are rotations and reflections of Trump’s packing” is not
  one displayed Lean statement; a reader assembles it from `describe` and the
  definitions of `eight`, `act` and `pose` ([Finding 1](#findings)). A corollary at the
  level of point sets would close that.
- **Two things only you can answer:** the licence of the new material, and which tools
  produced it ([Questions](#questions-for-the-author)).

## Claims by Status

*Replayed here* means compiled in this session from the pinned sources with the pinned
Lean and Mathlib, with `#print axioms` answering only `propext`, `Classical.choice` and
`Quot.sound`. *Per the author’s record* means the author’s two recorded builds say so
and this review audited the sources by reading and by scanning, without compiling that
part. *Recomputed* means decided by this lane’s clean-room code in exact arithmetic.
*Asserted* means stated in the issue and checked by nobody here.

| Claim of issue #1297 | Status | Result |
| --- | --- | --- |
| Optimality: eleven squares of side $a > 0$ fit in a box of side $L$ exactly when $L \ge aT$ | per the author’s record, audited by reading | the reduction to `Resolved Fits` was replayed here; the proof of `Resolved Fits` was compiled here only as far as `Run0` |
| Classification: at $L = aT$ there are exactly eight unlabelled layouts in a fixed box | per the author’s record, audited by reading | as above: `exact_pose`, `describe` and `count_eight` need the same `Resolved Fits` |
| Both claims, given the localization statement `Resolved Fits` | replayed here | `S11.Tri.exact_eleven`, `no_diagonal`, `which`, `eleven_count`, `near_pose` compiled; standard axioms only |
| $T$ is the record’s $s(11)$ | recomputed | same algebraic number as `T-060`’s, root of the same degree-8 polynomial |
| The eight layouts are the rotations and reflections of Trump’s packing | recomputed | the eight `act k b` images of `pose` equal, as unlabelled layouts over $\mathbb{Q}(u)$, the eight images of the project’s exact packing |
| 114 files and 6,819 lines in the closure of `TriFinal` | recomputed | 114 modules, 6,819 lines, 1,725,253 bytes, every digest equal to `Kit/ORDER.tsv` |
| 32 axiom queries return only the three standard axioms | replayed here for 22; per the author’s record for 10 | 22 answers here, each the three standard axioms and equal to the author’s row; the 10 queries of `CheckResolved` and `CheckFinal`, the four named theorems among them, need the whole chain |
| Two builds with equal object hashes | reproduced here for 72 of 114 | each of the 72 objects compiled here has the SHA-256 that both recorded builds give |
| Every module replayed with LeanChecker | replayed here for 71; per the author’s record for the rest | `leanchecker` passes on 71 of the 72 modules compiled here; `Run0` was left out for its memory, and 42 modules were not compiled |
| 4,257 files and 366,990 lines in the closure of `ElevenSquare.Optimality` | asserted | not counted here; the earlier project’s own census, in the packet of 6 October, gives 4,257 modules and 365,392 lines |

## Scope and Order of Work

The lane read the issue and the record on `main`, wrote and froze its plan, and only
then cloned the repository without a checkout and read the folder as data from Git
objects. The clean-room checkers for $T$ and for the eight layouts were written from the
record alone and frozen with their self-tests before the source’s Python was looked at.
The source’s Python was not run at any point.
The findings were frozen at 14:45 UTC while the last part of the replay was still
compiling; the outcome of that compilation is a measurement and is reported here as it
came out.

Custody: the folder’s tree is `053a2ce051e101eddbfee5b52eb488b3aeac78aa`, 163 files, 2.5
MB. All 162 entries of its `SHA256SUMS` and all 139 of `Kit/SHA256SUMS` verify.
The packet keeps a digest of every file and none of the files.

## The Statements, Unfolded

`Kit/audit/CheckFinal.lean` restates the main theorem with only three project names left
in it and offers `completed` as its proof.
This session did not elaborate that file, which needs the whole chain.
It did elaborate `CheckTriGeo.lean`, which has the same statement, character for
character, under the hypothesis `Resolved Fits`, and Lean accepted `exact_eleven h` as
its proof; `completed` is `exact_eleven resolved`. So the text below is the type of
`completed`, checked here.
The three names are short:

- `Independent101.Tile` is a triple of reals `x`, `y`, `angle`.
- `Wheel.square a t` is the set of points
  $(x + u\cos\theta - v\sin\theta,\; y + u\sin\theta + v\cos\theta)$ with
  $u, v \in [0, a]$: the closed square of side $a$ with one corner at $(x, y)$, turned
  by $\theta$.
- `Domino.Placed a W Z f` says every `Wheel.square a (f i)` lies in $[0,W] \times [0,Z]$
  and, for $i \ne j$, the topological interiors of the two squares are disjoint.

With those, `completed` says:

1. Exactly one real $p$ satisfies $0.3657693 < p < 0.3657694$ and
   $5p^8-10p^7-2p^6+14p^5+12p^4-6p^3+2p^2+2p-1 = 0$.
2. $T = (4+6p)/(1+2p-p^2)$ satisfies $3.8770835 \le T \le 3.8770836$.
3. For every real $a > 0$ and every real $L$: some `f : Fin 11 → Tile` has all eleven
   squares of side $a$ inside $[0,L]^2$ with pairwise disjoint interiors if and only if
   $aT \le L$.
4. For every real $a > 0$: the set of all sets $\{\,\text{square}_a(f\,i)\,\}$, over
   placements $f$ in the box of side $aT$, has `Set.ncard` equal to 8.

The questions the plan fixed in advance, and their answers:

| Question | Answer |
| --- | --- |
| Is each tile’s rotation free? | Yes: one unconstrained real angle per tile |
| Is disjointness of interiors, so that contact is allowed? | Yes: `Disjoint (interior …) (interior …)`, Mathlib’s topological interior |
| Is the box closed and fixed? | Yes: $0 \le q_1 \le L$ and $0 \le q_2 \le L$ for every point of every tile |
| Are there side conditions on $a$, $L$ or the tiles? | Only $a > 0$; $L$ ranges over all reals; no general-position or normalisation hypothesis |
| Is $T$ defined by the packing problem? | No: it is the explicit algebraic number above, so the equivalence is not circular |
| Can `ncard = 8` be a junk value? | No: `Set.ncard` is 0 on an infinite set, so 8 means finite with eight elements |
| Does a notation, coercion or shadowed name change the meaning? | None found: the package defines no notation, macro or syntax |

“Layout” is the set of the eleven closed squares as point sets.
The numbering of the tiles is forgotten, and so is the four-fold choice of angle and
corner that describes the same square.
“Fixed box” means the box is not moved: a packing and its mirror image are two layouts.
The count 8 is therefore the order of the symmetry group of the square, and says that
the optimal packing is unique up to that group and has no symmetry of its own.

The other three named theorems refine item 4:

- `exact_pose`: for a root $p$ and any family `S` of eleven unit squares in the box of
  side $T$, every tile has $\lvert s \rvert < c$ (no tile sits at exactly 45 degrees, so
  its normalised orientation is unambiguous), and some $k \in \mathrm{Fin}\,4$, Boolean
  $b$ and permutation $\sigma$ give `D4 T k b ∘ S ∘ σ = pose`.
- `describe`: a layout $P$ is a packing at side $aT$ if and only if exactly one
  $q \in \mathrm{Fin}\,4 \times \mathrm{Bool}$ has `zoom (eight d q) = P`.
- `count_eight`: item 4 for a given root.

We found no way in which the formal statement is weaker than the issue’s English, with
one qualification that is [Finding 1](#findings): that the eight are *rotations and
reflections of Trump’s packing* is carried by the definitions `eight`, `act`, `turn`,
`sw` and `pose`, which a reader has to open.

## The Trust Base

Read from Git objects with this lane’s frozen scanner (`r1297_lean_scan.py`, which
strips comments and strings and counts each token once) and, independently, with the
project’s `devtools.lean_closure`:

| Item | Found in the 114 modules of `Kit/src` |
| --- | --- |
| `sorry`, `admit`, `sorryAx` | 0 |
| `axiom` declarations | 0 |
| `native_decide`, `+native`, `Lean.ofReduceBool`, `Lean.reduceBool`, `Lean.trustCompiler` | 0 |
| `implemented_by`, `extern`, `unsafe`, `partial`, `opaque` | 0 |
| `elab`, `macro`, `syntax`, `notation`, `run_cmd`, `#eval`, `initialize` | 0 |
| `set_option` | only `maxHeartbeats` and `maxRecDepth` (2048, 4096, 8192); nothing that relaxes checking |
| `decide` | 259, of which 205 are `decide +kernel`, all in the 46 `Run*` and `TriGate*` modules |
| `instance` | 2, both `Decidable` instances by `infer_instance` |
| Imports outside the folder | 17 lines, all of Mathlib |

So what one trusts is the Lean 4.29.0-rc8 kernel, including its GMP-backed arithmetic on
`Nat` literals, which the 205 kernel checks lean on; the three standard axioms; and
Mathlib at the tag `v4.29.0-rc8`. The compiler is not trusted.
The toolchain is a release candidate.

**What `CheckFinal.lean` prints.** Five `example`s, each a restatement that must
typecheck against the named theorem, and five `#print axioms` lines for `completed`,
`reduce_one`, `exact_pose`, `describe` and `count_eight`. Across the seven audit inputs
there are 21 `example`s and 32 `#print axioms` queries, as the issue says.

**The integer witnesses.** Fifty generated modules hold 1,479,000 of the 1,725,253
bytes: packed hexadecimal literals that list, for each of 28,242 updates of a table of
bounds, which tiles and which separating directions justify it.
They are hints. Each `Run` module defines its state as
`advance prev rows … (by decide +kernel)`, and `advance` is a theorem-producing function
whose soundness lemma `replay_sound` was compiled and audited here.
A wrong literal makes the kernel check false and the module fails; it cannot make a
false statement pass.
The program that produced the literals is not in the folder ([Finding 3](#findings)).

**Size and reuse.** 64 hand-written modules of 6,285 lines and 50 generated ones of 534
lines. The coordinate model and the separation lemmas (`Tn5Width`, `WallModel` and
neighbours) come from the author’s earlier *Steps* development under its MIT notice.
Whether any module descends from `n11-optimality-lean`, the author’s contribution to the
earlier collaborative formalization, was not checked; the package names only *Steps*.

## The Proof Architecture

Read from `PROOF.md` and from the Lean modules; the mathematics below was not re-derived
by hand, and the argument’s correctness is Lean’s to certify.

1. **A tray slightly larger than optimal.** All work happens in a box of side
   $3.877084 > T$, so a packing at any side up to $T$ embeds.
2. **Twelve fixed marks.** Four near the corners at $(0.999, 0.999)$ and its rotations,
   four near the wall midpoints at distance 0.810, four inner ones at $(1.70, 1.70)$ and
   its rotations. A lemma in the style of Stromquist and Friedman shows every unit tile
   in the tray has a mark in its interior.
3. **A priority rule.** Each tile takes one mark by a fixed order (wall, corner, inner).
   Interiors are disjoint, so the eleven tiles take eleven distinct marks and one mark
   is spare; after the symmetries of the box, five assignments remain.
4. **The finite part.** For each assignment, integer intervals on $x$, $y$, $x+y$, $x-y$
   and on bands of the half-angle tangent are tightened by separating-axis tests between
   pairs of tiles, in three stages of 58, 116 and 232 bands.
   The trace has 28,242 updates.
   What survives lies inside eleven small windows around the Trump packing: the
   statement `Resolved Fits`, and from it `near_pose`.
5. **The local part.** Inside the windows, six corner inequalities and four straight
   lines, each crossing a chain of tiles between two walls, give four length
   inequalities whose slack is a sum of non-negative terms in the tilt differences.
   At side $T$ every term vanishes, which fixes all 33 coordinates: `exact_pose`.
6. **The lower bound.** A box of side $l < T$ is placed concentrically in the box of
   side $T$. The exact pose then puts a tile’s centre at distance $1/2$ from the left
   wall, which the gap $(T-l)/2$ forbids (`lower_if`).
7. **The count.** One tile contains the box centre in its interior, and its own centre
   lies on neither a midline nor a diagonal of the box.
   The eight symmetries therefore give eight different layouts (`eight_unique`), and
   `ncard = 8` follows.

**Top-level composition.** `completed` is `Tri.exact_eleven Tri.resolved`, and the other
three are the same pattern.
`exact_eleven`, `no_diagonal`, `which` and `eleven_count` take the localization
`Resolved Fits` as a hypothesis and were compiled here; `resolved` is
`terminal z28242 cover0`, the end of the witness chain.
Between the two halves there is one interface, the proposition `Resolved Fits`, and Lean
checks that the same proposition is produced and consumed.
We found no gap in the composition.

**Against the registered argument.** `T-060` rests on Ahmed’s proof of September 2026
(revision A1): a rational cap, a cover of 2,184 centre-cell patterns, 2,180 certified
exclusions, a symmetry reduction to one case, a capture graph, and a local isolation
lemma on 33 coordinates.
`T-112` is the same chain read at side exactly $T$, in prose.

| Part | P1 | Registered argument | Relation |
| --- | --- | --- | --- |
| Statement, $T$, Trump’s construction | the same | the same | shared |
| Overall shape | localize every packing near Trump’s, then prove local rigidity | the same shape | shared in outline |
| Localization | twelve marks, priority rule, five assignments, interval propagation | 2,184 patterns, 2,180 exclusion certificates, capture graph | independent of A1 |
| Method family of the localization | twelve-point covering and assignment | none in A1; present in Ahmed’s public revision A2, which credits it to anonymously contributed material | shared with A2, as the package says |
| Local rigidity | six corner inequalities and four cross-sections | isolation lemma from fourteen contact pairs and wall rows | independent |
| Equality case | a theorem, proved with the lower bound | a prose step at $S = T$ over the optimality proof | P1 replaces the step |
| Checking | Lean kernel only | Python certificates; the earlier Lean formalization trusts 13,308 `native_decide` axioms | different trust base |

P1 is therefore a second proof of both statements whose localization and rigidity
arguments do not pass through A1’s case analysis.
It is not independent in authorship of everything on the record: the marking framework
is credited to the anonymous contribution in A2, and `wand125` is credited in the
earlier Lean project.

## What This Review Decided With Its Own Programs

**$T$ (`r1297_endpoint.py`).** From the record alone: the resultant that eliminates $u$
has one factor of degree 8, equal to the published
$s^8-20s^7+178s^6-842s^5+1923s^4-496s^3-6754s^2+12420s-6865$, irreducible, with one root
in $(3.877, 3.878)$. Then on the source’s definition, transcribed by hand from
`ElevenPose.lean`: its polynomial has one root in $(0.3657693, 0.3657694)$, its `side p`
at that root is a root of the record’s polynomial, and an exact enclosure of the value
lies inside the record’s interval.
The two are the same algebraic number,
$T = 3.87708359002281417730789706010096270637645566846\ldots$

**The eight layouts (`r1297_layouts.py`).** The source’s `pose` and its eight images
under `act T k b` were transcribed into expressions over $\mathbb{Q}(u)$ and compared
with the eight images of `packing/cases/trump11/packing.py` under the symmetries of the
box, as sets of eleven squares, with squares compared by exact centre and exact
orientation modulo a quarter turn.

| Source layout $(k, b)$ | Valid by `sqpack.verify` | Image of the project’s packing |
| --- | --- | --- |
| $(0, \text{false})$ | yes | rotate-270 |
| $(0, \text{true})$ | yes | mirror-x |
| $(1, \text{false})$ | yes | identity |
| $(1, \text{true})$ | yes | transpose |
| $(2, \text{false})$ | yes | rotate-90 |
| $(2, \text{true})$ | yes | mirror-y |
| $(3, \text{false})$ | yes | rotate-180 |
| $(3, \text{true})$ | yes | anti-transpose |

The two sets of eight are equal.
Each image has 14 touching pairs and 20 container contacts, and the eight are pairwise
distinct as unlabelled layouts.
The registered witness `W-known-best-n011` agrees with the `transpose` image to
$3.9 \times 10^{-33}$ and with no other.
This is agreement of constants and closes the reading gap of Finding 1; it is not a
proof of either claim.

## The Replay, and Exactly What Ran

**Dependencies.** elan was installed into a new home directory in the scratchpad.
`leanprover/lean4:v4.29.0-rc8` installed and reports commit
`513160ea59dfd60defec325636bbc5215a8a6e7e`, the pin in `Kit/env/lean-toolchain`. In a
copy of `Kit/env`, whose `lakefile.toml` requires Mathlib and declares nothing else,
`lake exe cache get` fetched 8,192 cache files; the manifest was unchanged afterwards
and all nine packages sat at the manifest’s revisions.
Every host answered through the session proxy with no workaround.
These two steps had the proxy variables and a scratch `HOME`, and no credentials.

**What the build executes.** Read before running: the proof modules contain no `#eval`,
`run_cmd`, `initialize`, macro or elaborator, so compiling them runs Lean’s elaborator
and kernel and no code of the package.
The package’s own driver `Kit/verify.py` was not used.

**The proof build.** This lane’s driver `r1297_build.py` checks each module’s SHA-256
against `Kit/ORDER.tsv`, then runs `lean -j2 -R SRC -o M.olean -i M.ilean SRC/M.lean` in
dependency order under `/usr/bin/env -i` with only `PATH`, `HOME` and `LEAN_PATH` set,
so with no proxy and no credentials.
It records exit code, wall time, the object’s SHA-256 and the tail of the output.

| Run | Modules | Result |
| --- | --- | --- |
| Geometric half: the closure of `TriMain`, `TriRoute`, `TriPatch`, `TriGuardSound`, `TriNat` | 62 | all exit 0; all 62 object digests equal both builds in `evidence/builds.tsv`; 690.5 s of module wall time |
| Audits `AuditNat`, `CheckGuard`, `CheckPatch`, `CheckSolve`, `CheckTriGeo` | 5 | all exit 0; 22 `#print axioms` answers, each `[propext, Classical.choice, Quot.sound]` and equal to the author’s row |
| Statement mutants (control K3) | 5 | the unchanged audit exits 0; four mutants exit 1 |
| `leanchecker`, one module per process, on the objects of the run below, `Run0` left out | 71 | all exit 0, 1,324 s in total; the seven `TriGate58` modules took about three minutes each, so the kernel reductions were redone. A module name that does not exist fails, as a control |
| The whole of `Kit/ORDER.tsv` in order, with all seven audits requested | 114 | 72 exit 0: the 62 above again, then `TriSeed`, `TriSeed58`, the seven `TriGate58` modules and `Run0`; all 72 object digests equal both recorded builds. `Run960` was killed. 41 were not reached. The five audits above pass again; `CheckResolved` and `CheckFinal` were skipped because their imports were not built |

**Where the chain stopped, and why.** `Run0` compiled in 599 s and its process peaked
near 10 GiB of resident memory.
`Run960` was killed with signal 9 after 194 s by the session’s memory limit, at the
moment this lane’s own validation run started beside it; the kernel log names the `lean`
process. That is a resource failure of this host and says nothing about the module.
The route was stopped there.
At ten minutes a module, the 32 remaining `Run` modules alone need more than five hours
here, beyond this review’s four-hour limit, and a 10 GiB process cannot share this 16
GiB host with the other lanes’ validation runs.
The author’s record gives about 3 h 20 min for a whole build with replay and audits.

So the 42 modules from `Run960` to `TriFinal` were not compiled here: 41 generated
witness modules and the 30-line `TriFinal`. Of the 205 `decide +kernel` checks, the 33
in `Run0` and the seven `TriGate58` modules ran here.

**The kernel replay.** After the findings were frozen, this lane ran `leanchecker`, the
checker shipped in the pinned toolchain, on each compiled object except `Run0`
(`r1297_replay.py`). It reads a module’s declarations back from the object file and
sends each through the kernel again on top of the module’s imports.
All 71 pass. `Run0` was left out because its replay would again need about 10 GiB. The
author’s record uses `replayFromImports` from the same library through the package’s
driver; this lane used the stock binary.

So “replayed here” means, for 72 modules, elaboration and kernel checking by the `lean`
binary with object bytes equal to the author’s, and for 71 of them a second kernel pass
by `leanchecker`.

## Controls

Synthetic self-tests K0a to K0l passed before the freeze; `out/selftest.json` has them.
On the subject:

- **K1, a wrong side.** `4+7p` in place of `4+6p`: refused, not a root of the record’s
  polynomial.
- **K2, a moved tile.** One tile of one layout shifted by $10^{-9}$: refused, the set
  names seven of the eight images and the exact verifier calls the layout invalid.
- **K3, mutant statements in Lean.** Four copies of the audit’s statement, changed in
  one place each (`4+7p`; closed squares disjoint; count 4; upper enclosure 3.8770835),
  fail to elaborate, and the unchanged copy passes.
  A changed statement is a different type, so this shows only that the audit’s statement
  is the one Lean checked, digit for digit.
- **K4, the closure.** The import closure of `TriFinal` is exactly the 114 modules of
  `Kit/ORDER.tsv`, with every digest, line count and byte count equal.
- **K5, the axiom table.** `evidence/axioms.tsv` has 32 rows, each exactly the three
  standard axioms, and the four theorems the issue names are among them.

## Comparison With the Record on `main`

- `T-060` registers $s(11) = T$ at `V3`, `C3` on Ahmed’s proof.
  Its Lean evidence, `E-n011-lean-formalization-report`, is the source’s report of a
  private 7,920-module build that trusts 13,308 `native_decide` axioms.
  P1’s first claim is the same statement, generalised to tile side $a$, with no compiler
  trust.
- `T-112` registers uniqueness up to the eight symmetries at `V3`, `C2`, and says `C3`
  needs the step at $S = T$ mechanised or reviewed again by a distinct reviewer.
  P1’s second claim is that statement as a Lean theorem, by a different proof.
- The witness `W-known-best-n011` and the exact packing in `packing/cases/trump11/` are
  the objects P1’s `pose` was compared with above.
- Requests 317 and 775 in `result-requests.yaml` are the two the issue cites; this
  review edits neither.

## Findings

No finding blocks either claim.
Severity is this reviewer’s.

1. **Minor, presentation: the symmetry statement lives in definitions.** `completed`
   gives the count. `describe` gives a bijection with `Fin 4 × Bool` through `eight`, and
   `exact_pose` gives every family as a `D4`-and-relabelling image of `pose`. That `act`
   is the symmetry group of the box, and that `pose` is Trump’s packing, are read off
   the definitions; there is no theorem about isometries and no link to a cited
   construction. This review decided both by exact computation outside Lean.
2. **Note, trust base.** Kernel only, as [above](#the-trust-base); the kernel’s GMP
   arithmetic carries the 205 finite checks, and the toolchain is a release candidate.
3. **Note: the witness generator is absent.** Soundness does not depend on it, since
   every literal is checked by the kernel; reproducing or extending the search does.
4. **Note: `lake build` does not build the proof.** `Kit/env/lakefile.toml` declares no
   library; the documented route is the package’s Python driver.
   This review used its own driver.
5. **Note, for the owner and the author: no licence on the new material.** The
   repository’s `LICENSE.md` says there is no single licence and that a folder without
   one takes its nearest enclosing folder’s; neither `lean/n11-four-sections` nor
   `lean/` has one. `UPSTREAM-LICENSE.txt` (MIT, `wand125`) covers the reused *Steps*
   parts, and `REFERENCES.md` says it does not set the licence of the rest.
6. **Note: the package’s counts hold.** 114 modules, 6,819 lines, 7 audit inputs, 32
   axiom queries, 21 type checks.
   The LeanChecker replay of all 114 is the author’s record; the pass this lane made on
   the modules it compiled was added after the findings were frozen.
7. **Note, relation to the record.** P1 proves the statements of `T-060` and `T-112` by
   a route that is not the registered one.
   It does not mechanise the prose step at $S = T$ of the registered uniqueness
   argument; it makes that step unnecessary.

## Questions for the Author

1. Under what licence do you offer the new material?
2. Which tools, AI systems included, produced the Lean sources, the witness data and the
   prose?
3. Can the generator of the fifty witness modules be published?
4. Would you add a corollary at the level of sets: every layout at side $aT$ is the
   image of one named layout under an isometry of the box?
5. Which commits of *Steps*, and of `n11-optimality-lean` if any, do the reused parts
   come from?
6. Does the proof build unchanged on the stable 4.29.0 toolchain?
7. Can the raw build and LeanChecker logs behind `evidence/` be published?

## Open Questions for the Owner

Listed for decision; this review decides none of them.

1. Whether a second formalization is recorded, and as what: evidence on `T-060`, on
   `T-112`, on both, or not at all.
2. Whether it bears on `T-112`’s open `C3` condition, given that it replaces the prose
   step at $S = T$ with a different proof.
3. Credit: `wand125` asks for credit for the formalization; the marking framework is
   credited by A2 to an anonymous contribution; Trump, Ahmed and Levy are as recorded.
4. Evidence class and rungs for a kernel-only Lean proof with the replay stated
   [above](#the-replay-and-exactly-what-ran).
5. Licence and retention: 114 modules, 1.7 MB, no stated licence; this packet keeps
   digests and receipts only.
6. Whether to commission a full replay on a host with more memory and time: this lane’s
   stopped at `Run0`, 72 of 114 modules.
7. Independence of reviewer and producer: the tools behind the package are not named.

## What Was Not Checked

- `leanchecker` on `Run0`, left out for its memory.
- The 42 modules from `Run960` to `TriFinal`, and with them the audits `CheckResolved`
  and `CheckFinal`: not compiled here.
  The four named theorems were therefore not elaborated in this session.
- The package’s Python (`check.py`, `Kit/verify.py`, `integers.py`, `products.py` and
  the rest): not run, and read only as far as their headers.
- The proofs inside the 64 hand-written modules line by line; the review relies on Lean
  for them and read the statements, the definitions and the composition.
- The 1.48 MB of witness literals beyond their structure.
- `PROOF.md` as mathematics: read for the architecture, not refereed.
- The issue’s count of 4,257 files and 366,990 lines for the earlier formalization.
  The earlier project’s `PC_RESUME.md`, retained in the packet of 6 October, gives 4,257
  modules and 365,392 lines; the module counts agree and the line counts differ by
  1,598, which this review did not chase.
- Whether the proof builds on any toolchain other than the pinned one.
- The Japanese-language documents.

## What I Ran

From `packing/`, with the project interpreter; the Lean steps are
[above](#the-replay-and-exactly-what-ran).

- `r1297_selftest.py`: K0a to K0l, all pass.
- `r1297_lean_scan.py` over `Kit/src` and `Kit/audit`; `devtools.lean_closure` on
  `TriFinal`.
- `r1297_transcribe.py`, then `r1297_endpoint.py` and `r1297_layouts.py` on the subject
  and on the two mutants.
- `r1297_build.py` three times (geometric half, mutants, full chain) and
  `r1297_mutants.py`; `r1297_replay.py` once.
- `r1297_receipts.py` over the receipts.

Cost: about two hours of wall time from the first command to the pull request.
The Lean compilations used 3,452 s of processor time in total (518 s, 482 s and 2,453 s
for the three runs) and the `leanchecker` pass 1,324 s, about 1.3 CPU-hours together, on
a shared four-core host; the clean-room checks and scans took under a minute.
Peak resident memory was about 10 GiB, in `Run0`. The scratch toolchain and Mathlib
cache took about 11 GB of disk, removed at the end.

## Comparison With Earlier Reviews

Read after the findings were frozen.

- [The adversarial review of the uniqueness result](review-2026-10-06-n11-uniqueness-adversarial.md)
  (6 October) walked Ahmed’s proof at side exactly $T$ step by step, found no gap, and
  computed that no non-identity symmetry of the box maps the construction to itself, so
  the optimal packings are exactly eight as unlabelled configurations.
  This review’s exact comparison reaches the same eight from P1’s side: eight distinct
  layouts, equal to the eight images of the project’s packing.
  That review also noted that no Lean statement of the equality case existed and that a
  formal rung would need a new theorem.
  P1 supplies such a theorem, by another proof.
- [The statement audit of the earlier formalization](review-2026-10-06-n11-lean-formalization-statement-audit.md)
  (6 October) found `ElevenSquare.optimality` to state `T-060` faithfully, with
  `native_decide` on its critical path and no build here.
  The two formal statements of optimality agree in model (closed squares, free
  rotations, closed box, disjoint interiors) and in $T$, term for term in the
  polynomial; P1 parametrises a square by a corner and an angle where the earlier one
  uses a centre and a unit axis, and P1 adds the scale $a$ and the classification.
  This review did not check the two statements equivalent inside Lean.
- [Its adversarial review](review-2026-10-06-n11-lean-formalization-adversarial.md)
  objected to recording an unobserved external run as a verified replay.
  The same care applies here, and the table of claims says which part this session
  observed.

## Relation to the Import

Nothing is registered and no record is edited.
The import bead is `think-bx26`. The packet keeps this lane’s programs and receipts and
none of the source’s files.
A later pass that wants the full replay can start from `r1297_build.py`,
`r1297_replay.py` and the receipts, which name every module, its source digest and its
object digest.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
