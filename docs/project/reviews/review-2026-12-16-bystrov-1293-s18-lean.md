# Viktor Bystrov’s Lean 4 Formalization of $s(18) = (7+\sqrt7)/2$ (#1293): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1293](https://github.com/jlevy/squares/issues/1293), a registration request titled
`Lean verification of s(18) = (7 + √7)/2 for arbitrary rotations`, filed
2026-12-16T11:50:35Z by `ViktorBystrov72`, with no comments when read.
It asks to register a Lean 4 proof of the theorem `ConjectureLab.Pack18.exact_side`: for
every real $L$, 18 closed unit squares fit in $[0, L]^2$ with pairwise disjoint
interiors if and only if $L \ge (7+\sqrt7)/2$.

| Pinned object | Identity |
| --- | --- |
| Repository | [ViktorBystrov72/math@b8287ded](https://github.com/ViktorBystrov72/math/tree/b8287deda6c948f3b35261734ecb865404a672c3/research/pack-18-squares/formal), commit `b8287deda6c948f3b35261734ecb865404a672c3`, tree `55256985d6995d3fc6b0acac92799a3f7fa6e093`, 900 files, MIT licence |
| Release asset `packing18-lean.tar.xz` | 313,511,944 bytes, SHA-256 `75d8c52a9f6608ab5080ed9b66fa84eef82dde27687dcec7ac9acd1ab76db045`: the 900 files and 276 traces |
| Toolchain | Lean 4.36.0 (commit `611c117bfaf7`), Mathlib at `fc4f59e577fe` |
| Paper | aiXiv:2612.04117v1; only its abstract page was read |

**Reviewed at:** `main` at `2c49c014e2` and the pins above.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1293` (bead `think-hema`). The issue says OpenAI
Codex agents developed the Lean proofs and the verification tools, so the reviewer and
the producer are of different system families.
The lane froze its plan and controls (`d3985b1c33`), then its clean-room checkers
(`5e4e4b50db`), then its findings (`5377fe5239`), before writing this document.
Programs, digests and receipts are in
[`packing/resources/web/bystrov-1293-review-2026-12-16/`](../../../packing/resources/web/bystrov-1293-review-2026-12-16/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.

## Summary for the Author

**Verdict: no gap found; the upper bound and the whole reduction are replayed here, the
187 exclusions are replayed in part.** Thank you for a submission that states its
theorem, its trust base, its lineage and its limits plainly, and that ships a negative
test.

- **The statement is the right one.** `Admissible` is this project’s packing of 18
  squares: full closed unit squares, one real centre and one real angle each, closed
  containment, open-interior disjointness, distinct indices, no side condition on $L$.
  `exact_side` is the iff for every real $L$.
- **The trust base is as you say.** Over the 390 modules of the theorem’s import closure
  there is no `sorry`, `axiom`, `native_decide`, `implemented_by`, `extern`, `unsafe` or
  compiler-trusting reduction.
  The five metaprogram modules that read the traces were read in full: they add
  kernel-checked declarations and nothing else.
- **The upper bound is formally proved and replayed here**, in Lean’s kernel on Linux
  x86-64 and in a second kernel (`nanoda`), and recomputed exactly by this review’s own
  code. The construction is Hämäläinen’s eight-tilt layout.
- **The reduction is formally proved and replayed here, in both kernels.** This review
  wrote its own Lean file that imports none of your trace modules and proves
  `(∀ i, Excluded i) → ∀ L, (∃ x y θ, Admissible L x y θ) ↔ (7 + √7)/2 ≤ L`. So the
  cover, the ownership argument, the passage from 1,330 triples to 187 classes and the
  window argument all stand here without your build record.
- **The cover and the class count are also reproduced clean-room.** An exact checker
  written before your source was opened accepts the 21 marks at your side and
  contraction, and an orbit counter confirms that your 187 representatives are one per
  class.
- **The 187 exclusions are replayed in part.** Built here from the pinned source and the
  asset’s traces: 27 of the 45 obstruction modules, which exclude 149 of the 187
  classes, 118 of them also in the second kernel; and 14 of the 223 leaf modules, which
  complete none of the 18 leaf classes.
  For the rest the formal claim rests on your `verification.txt`. A full replay is
  inside the project’s compute cap and was outside this review’s timebox; whether it
  runs is the owner’s decision.
- **Nothing blocking and no defect of the proof was found.** One minor finding is a
  stale link in the formal folder’s README.

## Claims by Status

*Replayed here* means formally proved in Lean and type-checked on this lane’s machine
from the pinned source.
*Per the author’s record* means formally proved by the author’s account
(`verification.txt`) and audited here by reading.
*Recomputed* means decided by this lane’s clean-room code in exact arithmetic.
*Asserted* means stated and checked by nobody here.

| Claim of issue #1293 | Status | Result |
| --- | --- | --- |
| Upper bound: 18 squares fit at $L = (7+\sqrt7)/2$ | replayed here, in two kernels; recomputed | `upper_bound` and this lane’s `r1293_upper` type-check; 153 pairs and 18 containments hold exactly in $\mathbb Q(\sqrt7)$ |
| Lower bound: no packing at $L < (7+\sqrt7)/2$ | per the author’s record; reduction replayed here in two kernels; exclusions replayed in part | `Excluded i` type-checks here for 149 of 187 classes, 118 of them in both kernels; for the other 38, among them all 18 leaf classes, it is the author’s record |
| Exact value, the iff for every real $L$ | follows in Lean from the two bounds; status of the lower bound | `r1293_conditional` type-checks here in two kernels |
| The statement is the project’s $s(18)$ | read; control K6 | faithful on every point of the plan’s list |
| Axioms `propext`, `Classical.choice`, `Quot.sound` only | replayed here for the core; per the author’s record for `exact_side` | 16 reports here agree; `terminal_count` uses `propext` alone |
| 390 local modules, Lean 4.36.0, Mathlib pinned | recomputed | closure of 390 modules, none missing; same Lean commit here |
| 21-point cover | replayed here, in two kernels; recomputed | `Rack.cover` type-checks; the frozen hitting checker accepts |
| 1,330 triples reduce to 187 classes | replayed here, in two kernels; recomputed | `canonical` and `routes_checked` type-check; the representatives are a transversal |
| 428 regions | replayed here | `terminal_count` and `checked_partitions` type-check; recounted from the text |
| 178 regions by shared obstructions; 250 by 151 direct, 39 chord and 60 face arguments | recounted from the text; proofs per the author’s record | every count matches; 27 of 45 obstruction modules and 14 of 223 leaf modules built here |
| 276 prepared certificates | recomputed | 276 traces, each read by one command; the asset’s digest and manifest check |
| 13.6 CPU-hours of `leanchecker` over 390 modules | asserted | not replayed |
| The negative test rejects a false conclusion | replayed here with this lane’s own copy | two kernel errors, one per decoder |

## Scope and Order of Work

The lane ran the blind protocol of
[result-import.md, Stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

1. **Plan and controls frozen** from the issue text alone:
   [`plan.md`](../../../packing/resources/web/bystrov-1293-review-2026-12-16/programs/plan.md)
   states nine hypotheses and seven subject controls.
2. **Clean-room checkers frozen** before the source was cloned: a Lean import-closure
   and escape-token audit, and an exact packing checker over $\mathbb Q(\sqrt d)$. The
   exact hitting checker and orbit counter of the
   [review of #1287](review-2026-12-16-gold14526-1287-n18-n19-lower.md) were reused by
   digest.
3. **Custody.** The repository was cloned without checkout and read as Git blobs.
   The asset came in one unauthenticated download.
4. **Reading**, then the checkers and controls, then a toolchain and a partial replay.
5. **Findings frozen**, then the [review of #1050](review-2026-11-20-mira-1050-n18.md)
   was read for [the comparison](#comparison-with-earlier-reviews).

The findings were frozen while the replay of the trace modules was still running, and
what that replay reached was frozen separately as an addendum
(`frozen/replay-addendum.txt` in the packet).
The frozen findings depend on none of it.

After the checker freeze the self-test’s two Lean fixtures were moved from Python
strings into files, to satisfy this repository’s gate against JavaScript in Python,
which reads Lean’s `=>` as an arrow function.
The two checkers are unchanged and the self-test’s output is the same; the packet’s
README has the digests.

Before the findings freeze the lane had seen more of the review of #1050 than its plan
disclosed: the `T-383` record and the case page, read for the comparison with the
record, summarize that review’s counts and its verdict.

## The Statement

```lean
def place (x y θ u v : ℝ) : ℝ × ℝ :=
  (x + u * Real.cos θ - v * Real.sin θ, y + u * Real.sin θ + v * Real.cos θ)

def Admissible (L : ℝ) (x y θ : Fin 18 → ℝ) : Prop :=
  (∀ i u v, |u| ≤ 1/2 → |v| ≤ 1/2 →
      (place (x i) (y i) (θ i) u v).1 ∈ Set.Icc 0 L ∧
      (place (x i) (y i) (θ i) u v).2 ∈ Set.Icc 0 L) ∧
  ∀ i j, i ≠ j → ∀ u v a b, |u| < 1/2 → |v| < 1/2 → |a| < 1/2 → |b| < 1/2 →
      place (x i) (y i) (θ i) u v ≠ place (x j) (y j) (θ j) a b

theorem exact_side (L : ℝ) :
    (∃ x y θ : Fin 18 → ℝ, Admissible L x y θ) ↔ (7 + Real.sqrt 7) / 2 ≤ L
```

This is the definition as `verification.txt` prints it and as the source has it, with
binders shortened. Each point the plan listed, checked by reading:

| Point | Finding |
| --- | --- |
| The tile | the image of $[-1/2, 1/2]^2$ under a rotation and a translation: the full closed unit square |
| The angle | any real, through `Real.cos` and `Real.sin`; no slope or half-angle parametrization that could miss a pose |
| Independence | `x`, `y` and `θ` are functions on `Fin 18`; nothing is shared between tiles |
| Containment | both coordinates in the closed interval `Set.Icc 0 L`, for the closed tile |
| Disjointness | strict inequalities on both tiles, so open interiors; boundary contact is allowed |
| Indices | `i ≠ j`, so the predicate is not vacuously false |
| The side | `L : ℝ` with no hypothesis; the iff is stated for negative and tiny `L` as well |
| The constant | `(7 + Real.sqrt 7) / 2` |
| Shadowing | no declaration of the closure redefines `Real`, `Set`, `Fin`, absolute value, `cos`, `sin` or `sqrt`; the only notations are local to two modules outside the statement |

The theorem is the iff, so it gives both that the infimum is $(7+\sqrt7)/2$ and that it
is attained, which is this repository’s $s(18)$.

Control K6 evaluated the predicate as written, by a method different from the exact
checker’s: 120-digit decimals, containment at the four corners, and for each ordered
pair the area of the intersection by polygon clipping.
It agrees with the exact checker on the construction, on the box lowered by $10^{-30}$
and on every single-axis move of $10^{-30}$.

## The Trust Base

**What the theorem rests on:** Lean’s kernel, including its arithmetic on natural-number
literals, which the proof’s Boolean checks use heavily; Mathlib at the pinned revision;
the axioms `propext`, `Classical.choice` and `Quot.sound`; and, for the statement that
the build succeeded, whoever ran it.

**The scan.** This lane’s audit read the 390 modules of the import closure of
`ConjectureLab.SquarePacking18` as Git blobs at the pin (27,495 lines, none missing,
external imports from Lean and Mathlib only) and counted tokens outside comments and
strings.

| Token | Count | Reading |
| --- | ---: | --- |
| `sorry`, `admit`, `axiom`, `native_decide`, `+native`, `ofReduceBool`, `reduceBool`, `trustCompiler`, `implemented_by`, `extern`, `unsafe`, `opaque`, `csimp`, `skipKernelTC`, `run_cmd`, `run_elab`, `initialize`, `macro`, `syntax`, `#eval` | 0 each | none present, in the closure or in any of the commit’s 468 Lean files |
| `decide` | 813 | 751 as the tactic `decide +kernel`; 62 as the function `decide` inside a Boolean checker or the plain tactic on a small fact |
| `elab`, `meta`, `partial`, `addDecl` | 9, 15, 5, 3 | all in five metaprogram modules, read in full |
| `notation`, `infixl` | 4, 3 | local, in `PackingEndpoint` and `FastVertex` |
| `instance` | 4 | `Decidable` instances |
| `set_option` | three keys | `Elab.async`, `maxHeartbeats`, `maxRecDepth` only |

`devtools.lean_closure` gives the same closure and zero for each of its twelve patterns.
`lakefile.toml` sets no option.

`decide +kernel` asks the kernel to evaluate a decision procedure to `true` and accepts
the proof `Eq.refl true`. It trusts no compiled code, which is why no
`Lean.ofReduceBool` appears among the axioms.

**The metaprograms.** `Decode`, `BuildIndex`, `GuardRead`, `BranchRead` and `SparseRead`
define the commands that read a trace (`#check18`, `#exclude18`, `#enclose18`,
`#bound18`, `#seed18`, `#branch18`, `#corners18` and two index commands).
Each reads one `.p18` file, decodes it, builds a term that applies lemmas proved in the
project to the decoded data, and adds it with `Lean.addDecl` as a theorem or a
definition. `Lean.addDecl` type-checks the declaration in the kernel.
They add no axiom, start no process, read no other file, and write only an optional
progress log when two environment variables are set.

**The 276 certificates are therefore hints.** A wrong trace can make a module fail to
build. It cannot make a false theorem pass, because the statement the decoder emits is
checked by the kernel against lemmas whose proofs are in the closure.
This review’s negative test shows the mechanism on one input (see
[Controls](#controls)).

**Axioms.** `verification.txt` prints 17 reports: `[propext, Classical.choice,
Quot.sound]` for `exact_side` and 15 others, and `[propext]` for `terminal_count`. The
16 reports this review obtained on the core agree with it wherever the names coincide.

## The Proof, Link by Link

`H` is $(7+\sqrt7)/2$ and `U` is $4822876/10^6$, which is $3.4 \times 10^{-7}$ above
`H`.

| Link | Declarations | Checked here |
| --- | --- | --- |
| The statement in angles equals a packing by tiles | `admissible_iff`, `exists_admissible_iff`, `fits_angles_iff` | read; built; second kernel |
| Upper bound | `verified` (a Boolean checker over integer pairs $a + b\sqrt7$, by `decide +kernel`), `check_sound`, `upper_bound`, `isPacking.enlarge` | read; built; second kernel; recomputed exactly |
| Only the window $4 < L \le U$ matters | `window` ($9/2 < H < U$), `lower_real` | read; built; second kernel |
| Every unit square in the box holds a mark within 0.499995 of its centre, in its own maximum norm | `Rack.cover` over 78 slabs of `RackData`, `Fits.has_owner` | built; second kernel; recomputed clean-room |
| Nearest marks are distinct, so 18 tiles leave 3 of 21 marks unowned | `Owns`, `assignment`, `three_unused`, `exists_triple` | read; built; second kernel |
| The 1,330 triples reduce to 187 classes under the eight symmetries | `Mirror.transport`, `routes_checked`, `canonical` | read; built; second kernel; recomputed clean-room |
| If every class is excluded, a centred packing gives $H \le L$ | `Excluded`, `centered_of_exclusions`, `side_from_support` | read; built; second kernel |
| 169 classes fall to 45 shared obstructions | `Clip.Impossible`, `Clip.exclude_many`, 45 `Mask` modules | lemma built and in the second kernel; 27 of 45 modules built here, excluding 149 classes; 15 of them, 118 classes, also in the second kernel |
| 18 classes fall region by region, 250 leaves | `checked_partitions`, `CutTree.sound`, `checked_class`, `Leaf`, 18 `Class` modules | lemmas built and in the second kernel; 14 of 223 leaf modules built here; no class complete |
| The 63 blocks cover all 187 classes | `Block.complete`, `all_exclusions` | lemma built and in the second kernel; the final check not built here |

Points worth stating, since each is a place a proof of this kind can go wrong:

- **Nothing is assumed about an omitted mark.** `Scene L holes p` asks that each owned
  mark be a nearest mark of its tile and within the contraction, and that owned tiles
  have disjoint interiors.
  It says nothing of the three marks in `holes`, so no exclusion can use that an omitted
  mark lies outside every tile.
  That was the condition the review of #1287 could not check for a different submission
  by the same method.
- **There is no scaling step.** The box $[0, L]^2$ is centred in $[0, U]^2$ and the
  cover is proved once on the larger box.
  `Excluded i` quantifies over every $L$ with $4 < L < H$.
- **The symmetry reduction is proved, not assumed.** `Mirror.transport` carries a scene
  to its image under a swap or a flip, with the permutation of marks given by a table,
  and `routes_checked` is a kernel evaluation over all $a < b < c$.
- **Where the exact constant enters.** The 45 obstructions hold for every $L \le U$ and
  never mention `H`. In the 18 leaf classes a region either has no scene at all or
  forces a support configuration from which `side_from_support` derives $H \le L$,
  through $(L-3)^2 + (L-4)^2 \ge 4$. The known optimal packings must sit in such
  regions, and they do (see [Controls](#controls)).
- **Small $L$ needs no area argument.** A packing at $L \le 4$ is a packing at $9/2$ by
  enlarging the box, and $9/2$ is inside the window.
- **`all_428_regions` is an inventory.** It pairs `terminal_count`, a fact about the
  partition table, with `all_terminals`, which follows from `all_exclusions` for any
  region whatever. The theorem that carries the proof is `all_exclusions`.

Recounted from the Lean text: 187 classes hold 428 regions.
45 mask blocks name 169 classes holding 178 regions, no class twice.
The other 18 classes (0, 8, 22, 53, 54, 55, 82, 85, 86, 92, 100, 115, 130, 132, 133,
137, 139, 143) hold 250 regions, 114 of them in class 53, and cite 250 leaf theorems:
151 direct, 60 by faces, 39 by a chord.
Every count in the issue is matched.

## What This Review Decided With Its Own Programs

| Check | Program | Result |
| --- | --- | --- |
| Closure and escape tokens | `r1293_lean_audit.py` (frozen) | 390 modules, none missing, zero escape tokens |
| The construction | `r1293_upper.py` (frozen) on a hand transcription of `Construction.lean` | accepted: 18 unit directions, containment, 153 pairs; 26 pair contacts, 14 wall contacts, 8 tilted squares |
| Which layout | `devtools.measure_identity` | identical to `W-known-best-n018`: side difference exactly 0, largest displacement $4.4 \times 10^{-16}$, 8 tilts at 24.2952° in both |
| The cover | `r1287_hitting.py` (frozen) at side 4822876/10⁶, contraction 99999/100000 | accepted, 187 leaves, 49 s |
| The classes | `r1287_orbits.py` (frozen) | 187 by enumeration and by Burnside; the source’s representatives are one per class |
| The inventory | `r1293_counts.py` (after reading) | every stated count matched |
| The reduction | `R1293Conditional.lean` (after reading) | type-checks in Lean and in `nanoda`; axioms as stated |

**The construction is Hämäläinen’s eight-tilt packing**, the layout the record holds as
`W-known-best-n018`. It is not the six-tilt layout of Mira Cult’s report, which this
review transcribed and checked separately for contrast (6 tilted squares, 24 pair
contacts, 12 wall contacts), and it is not a seven-tilt layout.
The formalization contains one construction.

**The marks are Mira Cult’s.** The 21 integers in `RackCheck.lean` are that layout on
$[0, 2000]^2$, scaled to `U`.

## Controls

Each was stated in the plan before the source was opened, except the last three.

| Control | Expected | Outcome |
| --- | --- | --- |
| K0a to K0g, synthetic self-tests of both frozen checkers | pass | all pass |
| K1: the box lowered by $10^{-30}$ | refused | refused; squares 4, 9, 10, 11, 12 and 13 leave the box |
| K2: each square moved $10^{-30}$ toward the centre along each axis | refused where the square is in contact | squares 1 and 10 (0-indexed) each have a free move; the other 16 have none |
| K3: one mark deleted, once per symmetry orbit (5 runs) | refused with an exact pose | refused each time, each with an exact unhit pose |
| K4: the contraction tightened to 0.98999 | as measured | refused, unhit pose at $t = 17/64$ |
| K5: one class representative removed; one replaced by a symmetric image of another | refused | refused both times |
| K6: the Lean predicate transcribed and evaluated by another method | agreement | agrees on the construction, K1 and K2 |
| K7: the author’s negative test | read | read, and this lane’s own copy run: two kernel errors |
| Known packings against the traces (after reading) | no `Impossible` trace holds a real packing | none does, of 169 |
| A first run of K6 (after reading) | agreement | disagreed on four squares; the cause was this lane’s area threshold, corrected and recorded |
| A real trace relabelled to claim a real packing impossible (after the freeze) | refused | refused by the decoder at its first stage; the same trace untouched is accepted |

**K7.** `R1293Reject.lean` feeds both decoders a trace of 8 bytes with a well-formed
header that claims tile 0 alone, unrestricted, on a grid of size 8, is impossible.
`#check18` and `#exclude18` each stop with `(kernel) application type mismatch`: the
decoder built the term the trace asks for and the kernel refused it.
This is an illustration on one input.
The decoders need no proof of their own, because nothing they add escapes the kernel.

**Known packings.** Hämäläinen’s packing and the six-tilt packing, centred in the `U`
box under all eight symmetries, leave marks {4, 10, 16} or their mirror {5, 10, 15}
unowned, which is class 53. No tile has tied nearest marks, and the greatest distance to
an owner is 0.44046, inside 0.499995. Of the 169 traces whose header claims
`Impossible`, neither packing satisfies the restrictions of any.
The check is not vacuous: the eight-tilt packing satisfies the header of `Leaf53_95.p18`
and `Seed53Tight.p18`, the six-tilt one that of `Leaf53_0.p18`, each a leaf closed by a
chord guard. A sound proof must leave real packings in guard regions, and this one does.
Only trace headers were read for this control; it is not clean-room.

**The relabelled trace.** `1ffe00.p18` proves that no scene owns marks 9 to 20 alone.
Its first integer, the mask, was replaced by `0x1efbef`, the marks Hämäläinen’s packing
owns, so that it claims a real packing cannot exist.
`#check18` stops with “rejected cut” in five seconds, before any term reaches the
kernel: the decoder recomputes each step of the trace and found one that no longer
holds. The untouched trace, through the same file, is accepted in 94 seconds.
The refusal here is the decoder’s own check, which is not trusted; K7 is the case that
reaches the kernel.

**K4** agrees with the review of #1050, which found the same layout’s cover to hold at
contraction $1 - 3/400$ and fail at $1 - 1/100$.

## The Replay

**What was reachable.** elan 4.5.0, the toolchain `leanprover/lean4:v4.36.0` and the
Mathlib build cache all came through the session’s proxy with no workaround and no
credential. `lean --version` here prints version 4.36.0, `x86_64-unknown-linux-gnu`,
commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`: the author’s commit, on a different
platform from the author’s Apple silicon.

**How it ran.** Every step ran under `env -i` with `PATH`, `HOME` and
`LEAN_NUM_THREADS=1`, and under `unshare -n` once the downloads were done.
No script of the source was run.
The only code of the source that executed is its Lean modules, elaborated by Lean, after
the five metaprogram modules had been read in full.

**A full replay was not attempted.** The author’s record gives 13.6 CPU-hours for
`leanchecker` alone and “many hours” for a first build; this lane had four hours of wall
time on a shared four-core machine.
Each module was one `lake build` with a 30-minute cap.
The first command, a single build of all core modules, was stopped by the lane after 29
minutes, 17 of them inside one module, and replaced by builds smallest grid first.

**The core, complete.** Of the 96 modules of the closure outside `Verified/`, 94 were
built here from source; the other two, `AllClasses` and the top-level module, import
every trace module. This lane’s own file
[`R1293Conditional.lean`](../../../packing/resources/web/bystrov-1293-review-2026-12-16/programs/R1293Conditional.lean)
imports no trace module and proves:

```lean
theorem r1293_upper (L : ℝ) (h : (7 + Real.sqrt 7) / 2 ≤ L) :
    ∃ x y θ : Fin 18 → ℝ, Admissible L x y θ

theorem r1293_conditional (excluded : ∀ i, Excluded i) (L : ℝ) :
    (∃ x y θ : Fin 18 → ℝ, Admissible L x y θ) ↔ (7 + Real.sqrt 7) / 2 ≤ L
```

`#print axioms` gives `[propext, Classical.choice, Quot.sound]` for both and for 13 of
the source’s theorems under them, and `[propext]` for `terminal_count`.

**A second kernel.** The toolchain ships `leanexport` 3.1.0 and `nanoda_bin` 0.4.17, a
type checker written in Rust and separate from Lean’s own kernel.
With `propext`, `Classical.choice` and `Quot.sound` the only permitted axioms and any
other axiom a hard error, it checked:

| Export | Declarations | Result | Time |
| --- | ---: | --- | ---: |
| `upper_bound` and everything under it | 11,672 | no errors | 13 s |
| `r1293_conditional` and `r1293_upper` | 17,941 | no errors | 60 s |
| `checked_partitions`, `checked_class`, `Block.complete`, `Clip.exclude_many`, `CutTree.sound`, `Clip.scene_to_instance`, `routes_checked`, `terminal_count`, `Rack.cover`, `canonical` | 13,923 | no errors | 57 s |

**The trace modules, in part.** 41 of the 294 trace modules were built here, each
reading its trace from the asset: 56.7 MB of the 911.3 MB of traces, at 132 seconds of
wall per megabyte on a machine shared with other lanes.
None failed and none reached the 30-minute cap.

| Kind | Built here | What they prove |
| --- | ---: | --- |
| Obstruction modules (`Mask…`) | 27 of 45 | `Excluded i` for 149 of the 187 classes |
| The same, exported and checked by `nanoda_bin` | 15 of those 27 | `Excluded i` for 118 classes, in two kernels; 14,395 to 15,007 declarations and 88 to 285 s each |
| Leaf modules | 14 of 223 | 14 leaf theorems; no leaf class complete |
| Seed and class modules | 0 of 26 | nothing |

The obstruction modules were taken first, smallest trace first, because each closes
whole classes.
The 38 classes not excluded here are the 18 leaf classes and 20 classes of
the 18 obstruction modules not built.
The leaf classes hold every region closed by a chord or face guard, so the part of the
proof that forces the constant $(7+\sqrt7)/2$ is not replayed here.
At the rate seen, the modules not built would take about 31 hours of single-thread wall
on this machine as loaded.

**What is not replayed here** is therefore `Excluded i` for those 38 classes, and the
final `decide +kernel` of `AllClasses` that the 63 blocks cover all 187.

## Comparison With the Record on `main`

Facts only, from `main` at `2c49c014e2`.

- **$n = 18$ is open, with `reported_status: proved`.** Verified upper bound
  $(7+\sqrt7)/2$ (`E-lifted-q7-upper`, witness `W-known-best-n018`). Verified lower lane
  $4 + \sqrt2/2 = 4.70710678\ldots$ (`T-396`, `V3/C3`). Reported lower lane
  $(7+\sqrt7)/2$ (`T-383`, Mira Cult, optimality, `V0/C1`).
- **The claim is `T-383`’s value by `T-383`’s method, proved in Lean.** Same 21 marks,
  same 187 classes, same 428 regions.
- **The issue’s account of the record is accurate**: the case reports the exact value
  and lists a verified lower bound of $4 + \sqrt2/2$.
- **The review of #1287 noted a paper by Bystrov on 18 squares as a source the record
  does not hold.** This issue is that work’s submission.

## Stated Provenance

All as the issue states it, and decided by nobody in this lane.

- **Credit name:** Viktor Bystrov, for the Lean formalization.
- **Lineage:** Pertti Hämäläinen for the construction (1980); Evan Daniel for an earlier
  Lean check of the upper bound; Mira Cult for the computer-assisted lower-bound
  argument, whose marks, case division and geometric arguments the proof uses.
- **AI assistance:** the author selected the problem and directed the formalization;
  OpenAI Codex agents developed the Lean proofs and verification tools, ran the checks,
  and drafted the paper and the submission.
  The paper’s abstract page names OpenAI Codex as author.
- **Limits stated:** the proof establishes the minimum and its attainment and does not
  classify the optimal configurations; the build and the replays use one Lean kernel.
- **Licence:** MIT on the repository, whose `LICENSE` file is in the asset as well; CC
  BY 4.0 on the paper.

## What the Checkers Share

This lane’s frozen programs import nothing from the source and were written before any
of its files was opened.
They share with it the mathematics of the statement and, for the cover and the classes,
the 21 marks as input.

`R1293Conditional.lean` shares everything with the source below the hypothesis: it is
the source’s own proof with the exclusions cut out.
Its value is that it type-checks here, on another platform and in another kernel.

The two kernels share the exported declarations and nothing of their implementation.
Both use arbitrary-precision arithmetic on natural-number literals as a built-in.

The partial replay of trace modules is the source’s code and the source’s traces,
checked by Lean’s kernel here.
A formal proof replayed by the same kernel is a reproduction with the producer’s
toolchain; what makes it stronger than a replay of an ordinary program is that the
kernel, and not the producer’s code, decides.

## Findings

Severity is blocking, major, minor or note.

- **F1, major, open, and no defect of the proof: the full build was not replayed here.**
  The 187 exclusions are the whole computational content of the lower bound.
  Modules built here exclude 149 of the 187 classes, 118 of them in two kernels; none of
  the 18 leaf classes is among them.
  For the rest, that they type-check is the author’s record.
  By the author’s figures a full replay costs over 13.6 CPU-hours, inside the project’s
  40 CPU-hour cap and outside this lane’s timebox.
  At the rate seen here the modules not built would take about 31 hours on this machine
  as loaded, so the margin under the cap is not wide.
- **F2, note: the author’s record is a summary from one machine.** `verification.txt`
  says the build “reused previously checked modules”.
  It records no build from clean and no second platform.
  The core now has both, from this review.
- **F3, note: one kernel in the author’s record.** The build and `leanchecker` are both
  Lean’s kernel, as the issue says.
  The toolchain ships a second one, which checked the 17,941 declarations under the
  reduction in a minute.
  After the freeze it also checked 15 obstruction theorems, in 88 to 285 seconds each,
  about what Lean takes to build the same module, so a second-kernel pass over the trace
  modules looks practical.
- **F4, note: the proof is not reproducible from the Git commit alone.** The 276 traces,
  911 MB unpacked, live only in the release asset.
  Commit and asset digest have to be pinned together, as the issue does.
- **F5, minor: a stale link.** The formal folder’s `README.md` links the release under
  `ViktorBystrov72/lean-conjecture-lab`; the issue’s link, which works, is under
  `ViktorBystrov72/math`.
- **F6, note: `all_428_regions` reads as more than it is.** 250 regions are excluded one
  by one; the other 178 belong to classes excluded whole.
  The issue’s wording (“shared obstructions rule out 178 regions”) is accurate.
- **F7, note: the construction is Hämäläinen’s**, the record’s own witness.
- **F8, note: what is new.** The marks, the classes and the region table follow Mira
  Cult’s study, which `PartitionData.lean` cites at commit `78bec6aa`. New here: every
  step is a kernel-checked theorem, and the way the 428 regions are closed is the
  formalizer’s own (see [the comparison](#comparison-with-earlier-reviews)).
- **F9, note: authorship.** The issue attributes the Lean proofs, the tools, the paper
  and the submission text to OpenAI Codex agents under the author’s direction.
- **F10, note: the cover has little slack.** It holds at contraction 0.99999 and fails
  at 0.98999. That is a property of the marks.
- **F11, note: elaboration reads files and environment variables.** Read in full, it
  does nothing else. Anyone replaying the build should still run it without network or
  credentials, as was done here.
- **F12, note, after the freeze: a wording in the frozen findings is too strong.** They
  say `decide` occurs 813 times “always as `decide +kernel`”. 751 are; 62 are the
  function `decide` inside Boolean checkers or the plain tactic on small facts.
  Neither form trusts compiled code, and the axiom reports and the second kernel bear
  that out for the core.

## Questions for the Author

1. Is there a log of a build from clean, with no reused modules, and one on Linux
   x86-64?
2. What are the peak memory and wall time of the slowest modules?
   Here `Shared1280` with `Access1280` took 22 minutes and `Shared1024` with
   `Access1024` 16, on a loaded machine.
3. Has any trace module been checked by a second kernel, `nanoda` or `lean4lean`?
4. Does `prepare.py` reproduce the 276 traces bit for bit on another platform?
5. Does the MIT licence cover the traces in the release asset, and what covers the data
   derived from Mira Cult’s study?
6. The formal folder’s README names another repository for the release.
   Which is canonical?

## Open Questions for the Owner

None is decided here.

1. **Whether and how to register**, and at what kind.
2. **Credit**: among the formalizer (Bystrov), the argument (Mira Cult), the
   construction (Hämäläinen), the earlier Lean check of the upper bound (Evan Daniel),
   and the stated AI authorship.
3. **Evidence class and rungs** for a formal proof whose reduction is replayed here in
   two kernels and whose exclusions are replayed in part.
4. **Whether to fund the full replay**, over 13.6 CPU-hours by the author’s figures and
   about 31 hours more at the rate seen here, and whether a second-kernel pass over the
   trace modules is wanted.
5. **What becomes of `T-383`**, and of the verified lower lane at 18 (`T-396`).
6. **Licence**: MIT on the repository and the asset’s copy of it, CC BY 4.0 on the
   paper, and `Mira-Cult/math` unlicensed by the `T-383` record.
7. **Retention**: a 313 MB asset kept by digest only (`OR-18`).
8. **How this bears on issue #1287**, weaker bounds at 18 by the same marks.
9. **Whether intake reads the paper.**

## What Was Not Checked

- `Excluded i` for 38 of the 187 classes, the 18 leaf classes among them
  ([The Replay](#the-replay)).
- `leanchecker` on any module.
- The whole of `exact_side` as one type-checked theorem.
- The author’s `prepare.py`, `search.cpp`, `guards.py` and generators.
  They produce hints, not proof, and were not read.
- The paper’s PDF.
- Mathlib and the two kernels themselves.
- Evan Daniel’s Lean check of the upper bound and Mira Cult’s proof text, which are not
  this review’s subject.

## What I Ran

| Run | Result | CPU |
| --- | --- | ---: |
| `r1293_selftest.py` | K0a to K0g pass | under 1 min |
| `r1293_lean_audit.py` on the closure and on all 468 files | zero escape tokens | under 1 min |
| `devtools.lean_closure` on the same root | 390 modules, all patterns zero | under 1 min |
| `r1293_upper.py`: construction, K1, K2; six-tilt | accepted; refused; two free squares; accepted | under 1 min |
| `devtools.measure_identity` | identical to `W-known-best-n018` | under 1 min |
| `r1287_hitting.py`: the cover, K3 five times, K4 | accepted; refused; refused | about 5 min |
| `r1287_orbits.py`: classes, K5 twice | 187, transversal; refused twice | under 1 min |
| `r1293_counts.py`, `r1293_known_packings.py`, `r1293_transcribed.py` | counts matched; no real packing in an `Impossible` trace; K6 agrees | under 2 min |
| Lean: core modules built from source | 94 of 96 built; the two left need every trace module | about 1.2 h |
| Lean: `R1293Conditional.lean`, `R1293Reject.lean` | 16 axiom reports; two kernel errors | under 1 min |
| Lean: `R1293Relabelled.lean`, `R1293Unaltered.lean` | refused; accepted | 1 min |
| `leanexport` and `nanoda_bin`, three exports of the core | 11,672, 17,941 and 13,923 declarations, no errors | about 2 min |
| `leanexport` and `nanoda_bin`, obstruction theorems | 15 theorems, 14,395 to 15,007 declarations each, no errors | about 0.8 h |
| Lean: trace modules | 41 of 294 built, none failed: 27 obstruction and 14 leaf modules | about 2.1 h |

Python 3.14.7, standard library only for this lane’s programs.
The whole lane used about 5 CPU-hours, against the cap of 40.

## Comparison With Earlier Reviews

Read after the findings were frozen.

- **The [review of #1050](review-2026-11-20-mira-1050-n18.md)** (Mira Cult, the informal
  proof, `T-383`) decided the construction, the covering lemma and the 187 classes with
  its own programs, re-derived every rule of the source’s kernel by hand, and replayed
  all 428 terminals with the source’s code.
  Its own refuter closed none of six sampled cases, so it left the 428 terminals on one
  implementation, and it named what would change that: “a second implementation of the
  kernel and guards, or a formal proof of their rules”.
  The present submission is a formal proof of the whole argument, rules and instances
  alike.
- **What this review adds to that one.** The reduction, which the earlier review
  re-derived by hand, is now a theorem type-checked here in two kernels.
  The exclusions, which rested on patch-generated C++, rest in this submission on Lean’s
  kernel; this review replayed part of them and read how they are assembled.
- **The split of the 428 regions differs.** The earlier review records 181 refuted
  classes over 235 terminals and six kept classes (53, 55, 82, 92, 115, 137) over 193.
  Here 169 classes fall to 45 shared obstructions, and 18 classes, the six among them,
  are closed leaf by leaf.
  The six have the same region counts in both (114, 15, 20, 19, 19, 6). The guard counts
  differ: the earlier table gives 46 chord and 58 two-face terminals in the six classes,
  the formalization 39 chord and 60 face leaves in all.
  A leaf the informal proof closed by a guard may be closed directly here, or the
  reverse; this review did not map them one to one.
- **Agreements.** Both reviews find the known packings only in class 53 and only in
  guard regions. Both find the cover’s margin between $1 - 3/400$ and $1 - 1/100$. The
  earlier review counted 26 touching pairs in the eight-tilt packing; so does this one.
- **The [review of #1287](review-2026-12-16-gold14526-1287-n18-n19-lower.md)** (weaker
  bounds at 18 and 19 by the same method) supplied the frozen hitting checker and orbit
  counter reused here.
  It could not check what its solver assumes of an omitted mark; for this submission the
  answer is in `Scene` and is the safe one.
- **The [review of #1261](review-2026-12-15-vachharajani-1261-s190-lean.md)** (a Lean
  proof of $s(190) = 14$) was read for the shape of a Lean audit.
  It did not run the Lean build; this one ran part of it.

## Relation to the Import

Nothing is registered and no record is edited.
The packet keeps this lane’s programs and receipts and none of the source’s files or
traces. A full replay can start from the asset by digest;
[the packet’s README](../../../packing/resources/web/bystrov-1293-review-2026-12-16/README.md#for-a-full-replay)
gives the steps and the timing seen here.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
