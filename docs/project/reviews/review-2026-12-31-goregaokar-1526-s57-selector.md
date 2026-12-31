# Goregaokar’s Claim That $s(57) \ge 2027/256$ by a Measure of Shifted Directional Selectors (#1526): Stage 4 Review With an Audit of the Verifier, a Complete Run and a Clean-Room Evaluator

**Date:** 2026-12-31 UTC. **Subject:** issue
[#1526](https://github.com/jlevy/squares/issues/1526) (“s(57) >= 2027/256: registration
request”), filed 2026-12-31T02:17:19Z by `Manishearth`, open with the label `intake` and
no comment when read at 03:35Z. Its credit name is Manish Goregaokar.
The reporter is new to the project and says so: the work was done with agents, the
reporter has a physics background, and “this type of math is not my main deal”.
The issue credits Joost de Winter for the method
([#1485](https://github.com/jlevy/squares/issues/1485), building on
[#1454](https://github.com/jlevy/squares/issues/1454)) and Hakan Karakuş for the
standing bound ([#1333](https://github.com/jlevy/squares/issues/1333)), and says the
witness, the Rust verifier and the Lean file were made “using agents (mostly Gemini
models + some Claude Opus)”.

**The material is public and was read.** Everything the claim uses is in three folders
of one repository.

| Pinned object | Identity |
| --- | --- |
| The source | [Manishearth/agentic-math@28c6d3c7](https://github.com/Manishearth/agentic-math/tree/28c6d3c7f0f28f16fb181078a300288c382da24d), commit `28c6d3c7f0f28f16fb181078a300288c382da24d` (2026-12-31T02:16:53Z, the 38th commit, all by one author and dated within six hours), tree `9e385ebb1a3b038aca7ad200fcac77d9f68847d8`, 88 files; Apache-2.0, `LICENSE` SHA-256 `c71d239d…0ab4`. The head when cloned was `f63d0413e87a`, two commits later, which change none of the files named here |
| The witness | `squares/lower/n57/witness.json`, 333,019 bytes, SHA-256 `6f9862483d0e5cf11093898376039d4f41f186eb01339c0859153b32ea0ae9dd`, as the issue states it; folder tree `213d5c73706b56b9167894d7740581dbf81908e0` |
| The proof text | `squares/lower/n57/PROOF.md` (145 lines) `3649b5da…c47d`; `README.md` `03033231…6c6c`; `SHA256SUMS` `893d9f9c…95b3` |
| The verifier | `squares/rust/selector-verify/`, tree `77ecd7fc5c125e317952ce10832a0b6c01b1e2c0`: `src/verify.rs` (1,468 lines) `b4d9ea3c…a85f`, `src/geometry.rs` (300) `a5dac91d…1365`, `src/fixed.rs` (171) `d2820588…15ee`, `src/witness.rs` (156) `cee7e684…513f`, `src/main.rs` (280) `249f707a…47d2`, `src/lib.rs` (366) `4cb04a54…8b53`; `Cargo.toml` `4b841e61…6451`, `Cargo.lock` `1f07c760…ba07` |
| The Lean deduction | `squares/lean/Squares/Lower/Selector.lean` (1,102 lines) `a3669b5b…3f6b` and its one local import `Squares/Geometry.lean` (311 lines) `5288b869…5425`; `lean-toolchain` `leanprover/lean4:v4.37.0`, Mathlib at `b19a33db3379` |
| The method’s source | de Winter’s `s58_proof/PROOF.md` and `verify.cpp` at [JoostdeWinter/square-packing@c1e86ec5](https://github.com/JoostdeWinter/square-packing/tree/c1e86ec56c124257a32ed5da6a04dd1cafee2b07/s58_proof), as `main` retains them in [`de-winter-s58-s93-s217-selectors-2026-12-28`](../../../packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/README.md) |
| The reviewed checkers it was compared with | Karakuş’s `selectors.cpp` `4d69f12b…7cb7`, `lines.cpp` `bb8a081e…8e5c` and `93/verify.cpp` `d9c4ffad…eb8c` at [Hakkush-07/square-packing@27aca0cc](https://github.com/Hakkush-07/square-packing/tree/27aca0cc4a750ae5af757594885c0ef335f905af/verification/external/seven-deletions), the digests `verifiers.yaml` records for `V-karakus-1333-source-verify` |

**Reviewed at:** `main` at `c6da1605b0` (the merge of #1525), merged with `main` at
`d9aa435ddd` (the merge of #1528) before the last push.
That merge brings the issue’s row in `result-requests.yaml`, at triage pending under
bead `think-5d6y` with nothing retained or registered, and no review of it.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 review lane `lane-r1526` (bead `think-00o7`). The issue says the reporter’s
agents were mostly Gemini models and in part Claude Opus, so this reviewer’s family
overlaps part of the assistance the work had (F14). Nothing was frozen by commit before
the source was read; the order in which things were read, written and run is under
[Scope and Order of Work](#scope-and-order-of-work).
Programs, digests and receipts are in
[`packing/resources/web/goregaokar-1526-review-2026-12-31/`](../../../packing/resources/web/goregaokar-1526-review-2026-12-31/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit, order
or novelty.

## Verdict

**The computation the claim rests on reproduces here in full, and the program that does
it was read line by line with no defect found in what it decides.** The verifier, built
here from the pinned source against its locked dependencies and run with no network and
an empty environment, certified 726,223 boxes with none left uncovered and none
discarded, to depth 33, and printed `VERDICT: VERIFIED — s(57) >= 2027/256`. Every count
of its eight slabs equals the issue’s and the source’s. The witness is the stated file.
Its mass with all eight images is $244791572345/2^{32} = 56.99497935\ldots$, below 57 by
$21563527/2^{32}$, by this lane’s exact arithmetic as well as the verifier’s. The claim
is $s(57) \ge 2027/256$, not strict, and that is what the argument gives; $2027/256$
exceeds the standing $3957/500$ by exactly $127/32000$.

**What the claim then rests on is the soundness of one Rust program of 2,741 lines,
which is the reporter’s own and which nothing on `main` can stand in for.** It is an
independent implementation of de Winter’s method of #1485, with the same constants and
the same seven steps, in another language and with a different search.
`main` holds #1485 at `V0/C0` and has not read its argument or run its checker, and de
Winter’s checker reads an integer side, so it cannot read this witness.
Karakuş’s checkers, which `main` audited for #1333, handle a narrower kind of shift and
fixed boards. No retained or reviewed checker can decide coverage for this table (F4).

**What was checked without the reporter’s code** is the mass, the shape of the table,
the claim itself at sampled tiles, and the verifier’s bounds against those claims.
An evaluator written here from the definition, with exact rationals, evaluated the claim
at 1,000,000 random tiles, descended from the 400 lowest, and searched again around the
places where the verifier itself finds the table tightest.
No tile claims less than 1. The least found claims $1.0000257$, at a tilt of
$2.4 \times 10^{-7}$ beside the point $(3/2, 15/4)$; the random search alone had stopped
at $1.000156$, and it was the verifier’s output that pointed to the lower places.
That is a search for a counterexample that found none, not a proof of coverage.

**The verifier’s box bounds were then tested directly against the evaluator** (F7). On
465 boxes of every size, which the unmodified verifier printed with its lower bound for
each, the evaluator’s claim at 18,600 tiles inside them is never below the bound, and
for nearly half the boxes the least claim sampled is within $10^{-6}$ of it.

**The argument was read in full and holds, with one statement of `PROOF.md` that is
wrong as written and harmless** (F6): the box bound is not jointly concave in position
and tilt; it is concave in position for each tilt and in tilt for each position, which
is what the eight-corner test needs and what de Winter’s Lemma 3 states.
Of 23 altered copies of the witness, the verifier refused the 22 that should be refused,
among them one in which a single weight is lowered by $7128/2^{26}$, just far enough
that the tightest tile found claims $0.99999$ (F8). The Lean theorem was built here and
depends on the three standard axioms; it proves the deduction from a mass bound and a
coverage hypothesis for any table of this kind, and is not instantiated with this table
(F9).

Nothing found blocks the claim.
What remains is that coverage is decided by one program by one author, read once.

## Claims by Status

*Verified here* means decided by this lane’s own program or by a run made here.
*Replayed here* means the reporter’s program, read first, was run here and gave the
stated result. *Verified by reading* means read in the source at the pin and checked by
no program. *Not checked* means stated by the reporter and not examined beyond that.

| Claim of issue #1526 | Status | Result |
| --- | --- | --- |
| “Lower bound $s(57) \ge 2027/256 = 7.91796875$ for unrestricted unit-square packings with independent rotations and disjoint interiors” | replayed here, given the verifier | F1, F4, F5; the deduction from mass and coverage verified here in Lean (F9) |
| Both lower lanes at 57 hold $3957/500$, from Karakuş’s `T-438` | verified here | `packing/frontier/n-057.md` and `T-438` at `V3/C3` |
| The improvement is $127/32000 = 0.00396875$ | verified here | exact; the side is below 8, the standing upper bound |
| “991-segment” measure, “676 zero-shift line-measure segments and 315 segments with non-zero 14-ray shifts” | verified here | F3 |
| “threshold $\theta = 1$ and exact $D_4$-symmetrized total mass $M = 244{,}791{,}572{,}345/4{,}294{,}967{,}296$”, margin $21{,}563{,}527/4{,}294{,}967{,}296$ | verified here | F3 |
| The repository, the pin and the licence | verified here | Apache-2.0; the repository’s head was two commits past the pin when cloned, with no file of the claim changed |
| The witness’s SHA-256 | verified here | equal; the bytes are the committed blob, which has CRLF line ends (F10) |
| `sha256sum -c squares/lower/n57/SHA256SUMS` | replayed here | 9 of 9 `OK` from the repository’s root |
| “exact `BigRational` structural and total-mass check” | verified by reading | `witness.rs:77–156` |
| “exact `i128` fixed-point (`SCALE = 2^40`, zero floating-point decisions in any bound, release `overflow-checks = true`)” | verified by reading | no `f64` outside printing, timing and tests; `Cargo.toml` sets the profile |
| “3D adaptive 8-corner concave branch-and-bound over $[R(t), L/2]^2 \times (0, 1]$ using Step 6 near-critical affine charts on $(0, 1/128]$ and 7 regular slabs” | verified by reading | the root boxes cover the domain; “concave” as in F6 |
| “`726,223` verified boxes, `0` pruned, `max_depth = 33`, `0` uncovered boxes” | replayed here | equal, slab by slab |
| “in ~43 seconds wall-clock” | not checked | 170 s here on two threads, 309 CPU-seconds |
| “passes `12/12` `cargo test --release` tests, including negative soundness tests” | replayed here | 12 passed, 0 failed |
| The `squares-verify` CI run on `03263ff`; “only `PROOF.md` changed since” | the run not opened; the difference verified here | `git diff 03263ff 28c6d3c` names `PROOF.md` only |
| Lean “proves the abstract directional-selector counting reduction (`Squares.Lower.selectorMeasure_no_packing_lt`: Hahn-Banach disjointness, dilation + small rotation, $D_4$ fundamental-domain reduction) with zero `sorry` and zero `native_decide`” | verified here | built; F9 |
| “`Squares/Verify.lean` reports only `[propext, Classical.choice, Quot.sound]`, and `lake env leanchecker Squares.Verify` exits `0`” | verified here for the selector module only | this lane’s own axioms file and `leanchecker Squares.Lower.Selector`; `Verify.lean` imports the whole library, which was not built |
| The Lean CI run on `9fb8002`; “`squares/lean/` unchanged since” | the run not opened; the difference verified here | `git diff 9fb8002 28c6d3c -- squares/lean` is empty |
| “`selector-verify` is the sole checker in the repository for the concrete 3D coverage step; `Selector.lean` covers only the abstract counting reduction” | verified by reading | F4, F9 |
| “No second independent coverage checker is included in the repository” | verified by reading | F13: the history names one that is not published |
| “Uses the 14-ray directional-selector framework introduced by Joost de Winter in #1485” | verified by reading | F2: the same constants and steps as de Winter’s `s58_proof` |
| “Developed by Manish Goregaokar using agents (mostly Gemini models + some Claude Opus)” | not checked | as the issue states it; `ATTRIBUTIONS.md` names Gemini only (F14) |

## Scope and Order of Work

1. **Before the source was cloned** the lane read the issue as data, the Stage 4 section
   of `result-import.md`, the entry `T-438`, the case file for 57, and the review of
   #1424 for the form of a review.
2. **Custody, with nothing run.** The repository was cloned without checkout and the pin
   checked out into a fresh directory; file list, sizes, digests, licence, `SHA256SUMS`
   and the history were read.
3. **The reading.** `PROOF.md` in full; de Winter’s `s58_proof/PROOF.md` and
   `verify.cpp` as `main` retains them, in full, for comparison; then the six Rust files
   in full, with `Cargo.toml` and `Cargo.lock`. The audit under
   [The Audit, by Reading](#the-audit-by-reading) was done at this step, before any
   program of the source was run.
4. **The build and the complete run**, then this lane’s mass program.
5. **The evaluator.** `r1526_claim.py` was written after step 3, so its author had read
   the proof text and the Rust source; it takes nothing from either except the meaning
   of the witness’s fields, and it is built on the definition of a claim and not on the
   verifier’s formulas (its docstring says so).
   Its four self-tests, then the search for a tile of least claim.
6. **Lean.** `Geometry.lean` and `Selector.lean` were read for every definition and
   statement and for escape tokens before the build; the build, the axioms and
   `leanchecker` followed.
7. **Controls** and the source’s own tests; then, from the verifier’s output on the
   control with a raised threshold, the comparison of its tightest boxes with the
   evaluator, the closer search, the control `tightest`, and the test of its box bounds
   on boxes of every size.
8. **Karakuş’s checkers of #1333** were fetched at the pin `verifiers.yaml` records and
   read for one question only: whether any of them can read this witness.
   That was done last, when the draft’s account of what `main` has reviewed was checked
   against the review of #1333.

The complete run and every control used the unmodified source.
No copy of the verifier was changed.

## The Claim Against the Record on `main`

At `main` the case file `packing/frontier/n-057.md` holds $3957/500 = 7.914$ in both
lower lanes and 8 as the upper bound, the grid with seven cells removed.

| Entry | Kind | Class | What it holds |
| --- | --- | --- | --- |
| `T-438` | lower bound | `V3/C3` | Karakuş’s $s(57) > 3957/500$ (#1333), by ordinary line measures and disks, `lines.cpp` |
| `T-576` | optimality | `V0/C0` | de Winter’s $s(58) = 8$ (#1485), the method this claim uses; neither the argument nor `verify.cpp` audited or run on `main`; review bead `think-x5cg` |
| `T-577`, `T-578` | optimality | `V0/C0` | de Winter’s $s(93) = 10$ and $s(217) = 15$ (#1486), same program |

No register entry and no review names #1526. Its row in `result-requests.yaml`, entered
while this review ran, holds the claim as stated and not checked, at triage pending
(`think-5d6y`), and names this review’s bead.
The claim contradicts nothing recorded: $7.914 < 7.91796875 < 8$.

**Is this a kind of measure `main` has reviewed?** In part.
The review of #1333 audited Karakuş’s “integrated directional selectors”, which are this
kind of object: horizontal rows of selectors $q_X(v) = X v_1 + h v_2 + f(v)$ weighted by
length in $X$, with all eight images, and the lemma that two disjoint closed tiles claim
no selector in common.
Its results stand at `V3/C3`: `T-438` and the exact values for 114 to 189. What it
audited is narrower in the shift $f$: `93/verify.cpp` fixes three ray parameters (1, 2,
8\) with two values each and one board, and `selectors.cpp` gives each shifted row a
single number. Here, as in #1485, each row carries fourteen independent values, on the
rays $(\pm 8, 1)$, $(\pm 4, 1)$, $(\pm 2, 1)$, $(\pm 1, 1)$, $(\pm 1, 2)$, $(\pm 1, 4)$,
$(\pm 1, 8)$, and the values on $(a, b)$ and $(-a, b)$ are unrelated, which is what the
issue calls chiral. No shifted row of this witness is of the narrower kind: in none do
the values on the parameter-4 rays interpolate their neighbours.
So the counting argument is one `main` has reviewed; the claim test for fourteen rays
(Steps 4 to 6 below) is one `main` has recorded and not reviewed.

## Material and Identity

- **The clone.** One directory, made for it; `git clone --no-checkout`, then the pin.
  The repository’s head was two commits past the pin by then; they add a second Rust
  crate and a claim about 42 squares, and change no file this claim uses.
  Nothing in the clone was run before it was read, and what was run ran with an empty
  environment, no credentials and no network interface.
- **The files.** 88 files at the pin.
  The claim uses `squares/lower/n57/` (4 files, 362,849 bytes), the crate
  `squares/rust/selector-verify/` (8 files), and two Lean files with the Lean project’s
  three configuration files.
  The rest is not this claim: fifteen Lean files of upper bounds and their witnesses, a
  second lower-bound module `MarkCover.lean`, and a folder `graphs/` on another subject.
- **The witness.** JSON, one object: `schema`, `n = 57`, `side_num = 2027`,
  `side_den = 256`, `threshold_num = threshold_den = 1`, `coord_denom = 512`,
  `weight_denom = 67108864`, `shift_denom = 128`, and 991 rows, each with a height
  `h_num`, an interval `a_num`, `b_num`, a weight and two lists of seven shift values.
- **Line ends (F10).** The blob has CRLF line ends, 23,797 of them, while the
  repository’s `.gitattributes` says `*.json text eol=lf`. A fresh checkout therefore
  shows the file as modified.
  The stated digest is of the committed bytes, which is what was read.
- **`SHA256SUMS`** covers the witness, `Cargo.toml`, `Cargo.lock` and the six source
  files, with paths from the repository’s root; all nine verify.
  It does not cover `PROOF.md` or the folder’s `README.md`.
- **Whose code (F2).** The verifier is Rust, written for this claim; the history shows
  it arriving whole in one commit and being cleaned in two more.
  It shares no text with de Winter’s C++ or Karakuş’s. Its mathematics is de Winter’s
  `s58_proof`, step for step and constant for constant: the fourteen rays and their
  lengths $\lceil 100\sqrt{(a^2 + b^2)/2}\,\rceil = 571, 292, 159, 100$, the constants
  $65/256$ and $65535/262144$ of the small-tilt charts, the curvature constant
  $\min(2t, 0.65)$, the clamp factors 16 and $\max(64, 16/t_1)$, lengths in units of
  $2^{-40}$, weights over $2^{26}$, shifts over 128, and tilt ranges cut at
  $1/128, 1/8, 1/4, 1/2$. `PROOF.md` and the issue say so.
  What differs: a JSON table with its own interval per row where de Winter’s has one
  partition for all heights; a side that need not be an integer; a search that splits
  boxes as it goes where de Winter’s replays a stored tree; and simpler charts at small
  tilt.
- **Licence and disclosure.** Apache-2.0. `ATTRIBUTIONS.md` credits de Winter for the
  method, this project for frontier data under CC BY 4.0, and says the work was done
  “with substantial assistance from AI coding agents (Google Gemini models via
  Antigravity)”.

## The Argument, From the Table to the Claim

**The theorem.** Let $L = 2027/256$. For every $L' < L$, 57 unit squares with disjoint
interiors do not fit in a square of side $L'$. Hence $s(57) \ge L$.

**The objects.** A *selector* is a function $q$ on the plane with $q(cv) = c\,q(v)$ for
every real $c$. A closed unit square $Q$ *claims* $q$ when, for every direction $v$, the
number $q(v)$ lies in the shadow of $Q$ along $v$, the interval
$\{p \cdot v : p \in Q\}$. A point $p$ gives the selector $v \mapsto p \cdot v$, and $Q$
claims it exactly when $p \in Q$; a selector is a point that may sit at a different
place for each direction.
A *row* of the table is a height $h$, an interval $[a, b]$, a weight $w$ and a shift
$f$: the selectors $q_X(v) = X v_1 + h v_2 + f(v)$ for $X \in [a, b]$, where $f$ is odd,
homogeneous, zero on both axes, given on fourteen rays and linear between neighbouring
rays. A tile’s *claim on a row* is $w$ times the length of the set of $X$ it claims, and
its *claim* $W$ is the sum over all rows and over the eight images of the tile under the
symmetries of the board.

| Step | In my words | Status |
| --- | --- | --- |
| 1. Room | A packing in side $L' < L$, dilated by $L/L'$ with each tile kept at unit size about its centre and then turned by one small common angle, gives 57 pairwise disjoint closed tiles inside $[0, L]^2$, none parallel to the board | proved in Lean, built here (`exists_strictly_tilted_closed_disjoint`); also in the review of #1333 for Karakuş’s `Tilt.lean` |
| 2. Exclusivity | Two disjoint closed tiles claim no selector in common: a line separates them strictly, and along its normal their shadows are disjoint | proved in Lean, built here (`claims_disjoint_of_closed_disjoint`) |
| 3. Counting | For each row the sets of $X$ claimed by different tiles are disjoint subsets of $[a, b]$, so the 57 claims on it total at most $w(b - a)$; the same holds for each image; so $\sum_j W(Q_j) \le M = 8 \sum w (b - a)$. $W$ is unchanged when a tile is replaced by an image, so if $W \ge \theta$ on tiles with centre in $[R(t), L/2]^2$ and slope $t = \tan(\text{angle}) \in (0, 1]$ it is $\ge \theta$ on every tile of Step 1, and $57\,\theta \le M$ | proved in Lean, built here (`selectorMeasure_no_packing_lt`), with coverage as a hypothesis |
| 4. Eighteen directions | For a row with a shift, a tile claims $q_X$ if and only if the shadow condition holds on 18 directions: the two axes, the fourteen rays and the tile’s two edge normals. Each gives an interval of $X$, except the vertical axis, which gives a yes or no. For a row without a shift the two edge normals suffice | proved by reading; tested here on 300 intervals against 520 directions |
| 5. A box from its corners | On a box of positions and tilts, each interval end, lowered or raised by $C\,\Delta t^2/8$ where $C$ bounds its second derivative in $t$, is concave or convex in $t$ and linear in position; so a sum over a fixed set of row images of $w \cdot \min(\text{length}, c \cdot \text{meets})$ has its least value on the box at one of 8 corners | proved by reading, with F6; one inequality also checked numerically here |
| 6. Tilts near zero | For $t \le 1/128$ the steep normal’s bounds, which behave like $1/t$, are taken in coordinates $x = c + \sigma t$ around each critical coordinate $c$, where they are bounded below by functions linear in $t$ | proved by reading; the two elementary bounds also checked numerically here |
| 7. Arithmetic | Integers at scale $2^{40}$ in 128 bits, each quantity rounded in the direction that lowers the claim; overflow aborts | verified by reading |
| Coverage | $W \ge 1$ on the whole domain: 726,223 boxes, each certified by Steps 4 to 7 | rests on the Rust computation, replayed here; sampled here by the evaluator |
| Mass | $M = 244791572345/2^{32} < 57$ | verified here |

**Step 4 in more detail, since no earlier review on `main` covers it.** Fix a tile with
centre $c$ and edge normals $n_1, n_2$. Its shadow along $v$ is centred at $c \cdot v$
with half width $(\lvert n_1 \cdot v\rvert + \lvert n_2 \cdot v\rvert)/2$, which is
linear in $v$ on each of the four sectors cut by the lines through $n_1$ and $n_2$.
$q_X(v) - c \cdot v$ is linear in $v$ on each of the sectors cut by the sixteen lines of
the shift. On a sector of the common refinement both sides of
$\lvert q_X(v) - c \cdot v\rvert \le \text{half width}$ are linear, so the condition
holds on the sector if and only if it holds on its two bounding rays, and oddness halves
the rays. The bounding rays are the 18 directions.
On an axis the shift is zero, so the horizontal axis gives $\lvert X - c_1\rvert \le R$
and the vertical axis gives $\lvert h - c_2\rvert \le R$, with $R$ the half width of the
tile’s bounding box; the second does not involve $X$, and the verifier carries it as the
factor `meets`. For a row with no shift the selector is the point $(X, h)$, and a point
is in the tile exactly when the two edge-normal conditions hold.
I derived the 17 interval formulas of `PROOF.md` from this and they agree, including the
exchange of the two half widths between the four images that preserve orientation and
the four that reverse it.

**Step 5, and why eight corners suffice.** Inside a box the position is
$x = (1 - \lambda)(a_0 + b_0 t) + \lambda (a_1 + b_1 t)$, so that near $t = 0$ a box can
follow the walls and the critical lines.
For fixed $t$ each interval end is linear in $(\lambda_x, \lambda_y)$. For fixed
$(\lambda_x, \lambda_y)$ its second derivative in $t$ is bounded: by
$\tfrac12 + 2\max(0, \pm\beta)$ for the flat normal, by $2N/t_0^3$ for the steep one,
and by $\tfrac{L_k}{A_k}\min(2 t_1, 0.65)$ for a ray’s half width, where $\beta$ is the
box’s largest rate of drift.
Subtracting $C(t - m)^2/2$ from an upper end, with $m$ the middle of the tilt range,
gives a function that is concave in $t$ and below the true end, and that at both ends of
the range equals the end minus $C\,\Delta t^2/8$. A minimum of such ends minus a maximum
of the convex lower ends is concave in $t$ for fixed position and concave in position
for fixed $t$. A function with those two properties is at least its least value at the 8
corners: move $t$ to the worse end of its range, then the position to the worse corner.
The second derivatives were derived again here; $R(t)$ is concave on $[0, 1]$, the bound
$(r/2t)'' \le 1/t^3$ holds, and the ray bound holds with room
(`programs/r1526_bounds.py`: slack at least $0.097$ on the part not settled by algebra).

**The sum over a set of row images.** A piece’s true contribution is never negative, and
the bound $\min(\text{hi} - \text{lo}, c \cdot \text{meets})$ never exceeds it: when
`meets` is negative the tile claims nothing on that image and the bound is negative.
So the sum of the bounds over any set of pieces chosen for the box, and not for the
point, is at most $W$ everywhere on the box.
The verifier takes the pieces whose bound is nonnegative at all 8 corners and then adds,
greedily, pieces of mixed sign that raise the least corner.

**Strictness and boundaries.** The claim is $\ge$ and the argument gives $\ge$: Step 1
needs $L' < L$, and nothing is said at $L$ itself.
Tiles are closed and disjoint after Step 1, so touching tiles and tiles parallel to the
board never reach the coverage step.
The coverage domain is nevertheless closed where it can be: positions from the wall
$x = R(t)$ to the middle line $x = L/2$ inclusive, and tilt up to $t = 1$ inclusive.
Rows that end on the middle line meet their images there, and the mass counts each image
in full, as the counting of Step 3 does.

**The symmetry.** The table is kept and the tile is moved, by eight maps.
The four that reverse orientation exchange the two lists of shift values and the two ray
half widths. The domain is the quarter $[R, L/2]^2$ and not an eighth of the board,
because the reflection is used up in bringing the slope into $(0, 1]$; `PROOF.md`
attributes that to the chiral shifts, which is not the reason, and the domain is right
either way.

## The Verifier

### What It Decides, and in What Arithmetic

`selector-verify verify witness.json` exits 0 only if the mass check passes and every
root box of all eight slabs is certified.
The mass is computed in arbitrary-precision rationals and must be strictly below
$n\theta$. Coverage is decided in `i128` integers: lengths and slopes at scale $2^{40}$,
weights as integer numerators.
`sqrt` is an integer Newton iteration with a floor and a ceiling.
A box is certified when the least of its 8 corner sums is at least the threshold,
rounded up.
An uncertified box is split along the axis the program judges most useful and
is recorded as uncovered at depth 48; one uncovered box fails the run.

- **Nothing about the claim is built in.** The side, the count, the threshold and the
  three denominators are read from the witness.
  The side enters through `CompiledWitness::compile` (`geometry.rs:153–160`), the
  reflections, the critical coordinates of the small-tilt charts and the upper edge of
  every root box. The control that raises the side by $1/512$ is refused.
- **Dependencies.** Six direct: `num-bigint 0.4.8`, `num-rational 0.4.2`,
  `num-traits 0.2.19` for the mass, `rayon 1.12.0` for threads, `serde 1.0.230` and
  `serde_json 1.0.158` for reading; 22 crates in `Cargo.lock`, all from crates.io, all
  fetched here by checksum under `--locked`. The decision path of coverage uses `rayon`,
  and `num-bigint` in three places: the threshold’s scaling (`geometry.rs:174–178`) and
  the wide fallbacks of two fixed-point helpers when a product would not fit in 128 bits
  (`fixed.rs:79–88`, `:157–168`).
- **No `unsafe`** in the crate.
- **No floating point in a decision.** `f64` occurs in `main.rs` for printing and
  timing, and in tests.
- **Overflow.** `[profile.release]` sets `overflow-checks = true`, so an overflow aborts
  the run and cannot wrap into a wrong bound.
  `PROOF.md`’s budget of $2^{83}$ therefore bears on whether a run finishes, not on
  whether a finished run is sound; this one finished.

### The Audit, by Reading

No defect was found in what the program decides.
What was checked, by reading the code against the argument above:

- **Rounding.** Row ends inward, upper ends of intervals down, lower ends up, penalties
  up, the threshold up, weights down where the length is positive and up where it is
  negative (`verify.rs:279–286`).
- **The 17 intervals** of `eval_segment_for_g` (`verify.rs:560–936`) against my
  derivation, for images of both orientations and on each of the four tilt ranges of the
  shift.
- **Curvature constants** against the second derivatives, with $\beta$ taken as the
  larger drift of the two edges of the box.
- **The small-tilt charts** (`build_step6_1d_charts`, `verify.rs:1146–1252`): the
  critical coordinates are $1/2$, $h \pm 1/2$ and $L - h \pm 1/2$; the strips abut with
  no gap, start at or below the wall and end at the middle line; the program takes for
  the strips’ width the largest power of two, at most $1/128$, at which neighbouring
  strips do not overlap, and for this table that is $1/128$.
- **The partition.** Tilt ranges $(0, 1/128]$, then seven ranges to 1, cut at every
  slope where the shift changes sector; each split yields two boxes that share a face.
- **`is_outside_domain`** discards a box only when it lies wholly outside the wall at
  both ends of its tilt range; in the complete run it discarded none.
- **Subset selection** as under The Argument.
- **Divisors and ranges** that `debug_assert!` would check are right without it (F12).

### What It Assumes

That `rustc 1.100.1` compiles integer arithmetic faithfully, that the 22 crates are what
their checksums say, and that the reading above is right.
It was built here once, with one compiler, on one machine.

## The Table Without the Verifier

`programs/r1526_mass.py`, standard library only, exact rationals:

| Quantity | Value |
| --- | --- |
| Rows | 991: 676 with no shift, 315 with one; 315 distinct shifts |
| Heights | 110 distinct, from $139/256$ to $2027/512 = L/2$ |
| Intervals | $a \ge 1/4$, $b \le L/2$; lengths $21/512$, $42/512$ and $86/512$; no two rows of one height and shift overlap |
| Weights | all positive, at most $108252133/2^{26}$ |
| Shifts | at most $168/128$ in absolute value |
| Mass of the rows | $244791572345/2^{35}$ |
| With eight images | $M = 244791572345/2^{32} = 56.99497935012914\ldots$ |
| $57 - M$ | $21563527/2^{32} = 0.00502064987\ldots$ |
| Of which rows with a shift | $25883635945/2^{31} = 12.0530\ldots$ |
| $2027/256 - 3957/500$ | $127/32000$ |

**The evaluator.** `programs/r1526_claim.py` computes the claim of a tile from the
definition: the eight images by explicit maps of the tile, the shift by locating a
direction among the rays, and for each row the interval of $X$ allowed by the 18
directions. It takes the tile’s angle through $s = \tan(\text{angle}/2)$, so that the
normals are rational and the whole computation is exact for rational $x$, $y$, $s$. Its
self-tests (`out/selftest.txt`) check it against things it does not use: for rows with
no shift the interval equals the chord of the tile at height $h$ (400 tiles); for rows
with a shift, points inside the interval pass 520 directions and points outside fail one
(300 intervals, 600 outside points); the exact and the binary64 versions agree to
$2 \times 10^{-15}$; and the claim is equal for all eight images of a tile (42
comparisons).

**The search** (`programs/r1526_scan.py`, `out/scan.txt`). One million random tiles in
the domain, a fifth on each wall and a tenth in the corner, half with tilt uniform and
half with tilt log-uniform down to $2^{-20}$: the least claim is $1.000595$, 16 are
below $1.001$, the median is $1.042$, and none is below 1. Descents from the 400 lowest,
with the 40 lowest ends evaluated exactly: least $1.000155874$ at
$(x, y, t) = (2.708354, 3.489057, 0.222963)$. This search did not find the tightest
place.

**Where the verifier finds the table tightest.** With the threshold raised to
$5001/5000$ the verifier refuses the table and prints the boxes it could not certify at
depth 48, in four tilt ranges.
`programs/r1526_tight.py` evaluates the claim at the middle of each of the 32 and
descends from it (`out/tight-sharp.txt`); `programs/r1526_local.py` then makes 24
descents of varied scale from each of 27 distinct ends, those of the first search
included (`out/local.txt`). The lowest places:

| Least exact claim | Near $(x, y)$ | Tilt $t$ |
| --- | --- | --- |
| $1.000025678$ | $(1.5000001, 3.7500000)$ | $2.4 \times 10^{-7}$ |
| $1.000065223$ | $(3.704952, 3.232548)$ | $0.854869$ |
| $1.000142913$ | $(1.520551, 3.834918)$ | $0.083966$ |
| $1.000155874$ | $(2.708354, 3.489057)$ | $0.222963$ |
| $1.000342729$ | $(2.278026, 3.250446)$ | $0.713554$ |

No exact claim is below 1. The first of these is a tile almost parallel to the board
with its centre within $10^{-7}$ of $(3/2, 15/4)$. Both coordinates are critical ones of
Step 6: the table has rows at heights 1 and $13/4$, and an upright tile centred there
has two of its sides along images of them.

**The verifier’s bound against the claim inside a box** (F7). The verifier prints a box
with its bound only when it gives up on the box.
So the threshold was raised, which changes no claim, and the depth limited: eleven runs
of the unmodified verifier with thresholds $1001/1000$, $51/50$ and $6/5$ and depth
limits from 0 to 20 printed 704 boxes with a lower bound for each, the first eight it
gave up on in each range of tilt.
`programs/r1526_boxes.py` evaluates the claim at 40 tiles inside each box that is wider
than the rounding of the printed log: the middle, the eight corners of the box drawn in
by that rounding, and 31 random points, 18,600 in all, and a tile beside the lowest of
each box again in exact arithmetic (`out/boxes.txt`).

| Depth of the box | Boxes | Least of (lowest claim sampled − bound) | Greatest |
| --- | ---: | --- | --- |
| 0 | 30 | $0.67$ | $1.04$ |
| 3 | 55 | $2.7 \times 10^{-10}$ | $1.3 \times 10^{-4}$ |
| 6 | 119 | $2.7 \times 10^{-10}$ | $3.6 \times 10^{-2}$ |
| 9 | 60 | $2.7 \times 10^{-10}$ | $5.0 \times 10^{-5}$ |
| 12 | 101 | $2.7 \times 10^{-10}$ | $6.4 \times 10^{-2}$ |
| 16 | 50 | $2.7 \times 10^{-10}$ | $4.8 \times 10^{-5}$ |
| 20 | 50 | $5.1 \times 10^{-6}$ | $1.4 \times 10^{-2}$ |

No claim is below its box’s bound.
For the 435 boxes below the roots the median of the difference is $3.7 \times 10^{-6}$,
and for 47% of them it is under $10^{-6}$: the bound is a lower bound and a close one.
The value $2.7 \times 10^{-10}$ is the rounding of the nine printed decimals, on boxes
in the corner of the board where the claim is constant at $1.002442360$ and the verifier
prints `1.002442360`. 239 boxes were too thin for the log’s six decimals and were left
out.

## The Complete Run

Built with `cargo build --release --locked --offline -j 2` after one `cargo fetch
--locked` into a private directory; 15.5 s, exit 0. The run:

```sh
unshare -n env -i PATH=/usr/bin:/bin selector-verify verify witness.json --threads 2
```

It differs from the documented `cargo run --release -- verify …` in two ways: the binary
is run directly, and `--threads 2` keeps it to the two cores this lane had.

| Slab | Tilt range | Root boxes | Certified, stated | Certified, here | Depth, stated | Depth, here | Uncovered |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (Step 6) | $(0, 1/128]$ | 110,224 | 131,857 | 131,857 | 17 | 17 | 0 |
| 1a | $(1/128, 1/64]$ | 100 | 145,954 | 145,954 | 30 | 30 | 0 |
| 1b | $(1/64, 1/32]$ | 100 | 108,081 | 108,081 | 31 | 31 | 0 |
| 1c | $(1/32, 1/16]$ | 100 | 78,051 | 78,051 | 33 | 33 | 0 |
| 1d | $(1/16, 1/8]$ | 100 | 61,787 | 61,787 | 31 | 31 | 0 |
| 2 | $(1/8, 1/4]$ | 100 | 62,996 | 62,996 | 25 | 25 | 0 |
| 3 | $(1/4, 1/2]$ | 100 | 65,301 | 65,301 | 28 | 28 | 0 |
| 4 | $(1/2, 1]$ | 100 | 72,196 | 72,196 | 30 | 30 | 0 |
| **All** |  | 110,924 | 726,223 | 726,223 | 33 | 33 | 0 |

Exit 0; 170.1 s of wall time and 308.9 CPU-seconds.
The mass and margin it prints equal F3’s. The source’s own tests,
`cargo test --release --locked --offline`: 12 passed, 0 failed, 19 CPU-seconds.

## Damaged Witnesses

`programs/r1526_mutate.py` writes each damaged copy and, for those that damage coverage,
records a tile in the domain whose exact claim on the damaged table is below the
threshold, found with the evaluator.
Such a table is not a certificate, so a sound verifier must refuse it.
The unmodified verifier was then run on each (`out/controls/`).

| Control | What is changed | Exact claim of the recorded tile | The verifier |
| --- | --- | --- | --- |
| `tightest` | the weight of row 203 lowered by $7128/2^{26}$ | $0.99999$, at the tightest tile found, in $(0, 1/128]$ | refused; slab 0 fails and the other seven pass |
| `slab-0` to `slab-7` | one weight lowered, by between $51115/2^{26}$ and $1238895/2^{26}$, so that the least tile the first search found in one tilt range claims just under 1; one control per range | $0.99990$ in each | all eight refused; in each, the range of the recorded tile is among those that fail |
| `row-removed` | row 647 removed | $0.96398$ | refused, all eight ranges fail |
| `shift-altered` | one of the 14 shift values of row 775 changed by $64/128$ | $0.99830$ | refused |
| `side-raised-512` | side $4055/512$, rows unchanged | $0.99504$ | refused |
| `side-raised-256` | side $2028/256$, rows unchanged | $0.99157$ | refused |
| `chirality` | the two lists of shift values exchanged in every row | $0.90117$ | refused |
| `threshold-sharp` | threshold $5001/5000$ | $1.000156$, the least of the first search | refused, in four ranges |
| `threshold-raised` | threshold $1001/1000$ | the same | refused, in all eight |
| `mass-above` | the weight of row 21 raised by $250739/2^{26}$, so that $M = 57 + 27/2^{32}$ | none needed | refused at the mass check, before any box |
| five malformed copies | a negative weight; $a = b$; a fractional height; a missing shift list; a zero denominator | none: not a table | each refused when read |
| `unknown-field` | one extra field at the top and one in a row | none: the table is the original | accepted, 726,223 boxes (F11) |

That is 23 copies: 22 refused with exit 1, and the one that should pass passes.
No single weight can be raised to make the mass exactly 57, since no row’s unit of mass
divides the margin; by reading, the mass check refuses equality (`witness.rs:138`: the
margin must be positive).
The brief for this review named five controls: a weight lowered under a known tight
tile, a row removed, a shift altered, the side raised by a small step, and the mass
pushed above 57. All five are here; the per-range controls, the two thresholds, the
exchange of the shift lists and `tightest` were added as the work went.
The recorded tiles come from the first search, except that of `tightest`, which was made
after the verifier’s own output had shown where the table is tightest.

## The Lean Deduction

**What the theorem says.** For every natural number $n$, reals $L$ and $\theta > 0$, and
every finite list of pieces: if the total mass is below $n\theta$, and every unit square
in the fundamental domain for side $L$ has claimed weight at least $\theta$, then for
every $L'$ with $0 < L' < L$ there is no packing of $n$ unit squares in side $L'$.

```lean
theorem selectorMeasure_no_packing_lt (n : ℕ) (L θ : ℝ) (pieces : List SelectorPiece)
    (_hθ : 0 < θ) (hmass : totalMass pieces < (n : ℝ) * θ)
    (hbound : ∀ s : UnitSquare, InFundDomain L s → θ ≤ claimedWeight L pieces s) :
    ∀ L' : ℝ, 0 < L' → L' < L → NoPacking n L'
```

- A piece is a height, an interval with $a \le b$, a weight $w \ge 0$ and *any*
  homogeneous function $f$; nothing restricts $f$ to fourteen rays.
- `claimedWeight` is the sum, over the eight symmetries $g$ and the pieces, of $w$ times
  the Lebesgue measure of the set of $X \in [a, b]$ for which the image of the square
  under $g$ claims $q_X$, with “claims” quantified over every direction.
- `totalMass` is $8 \sum w (b - a)$.
- `InFundDomain L s` says the closed square lies in $[0, L]^2$, its centre has both
  coordinates at most $L/2$, and $0 < \sin \le \cos$ for its angle.
- `NoPacking n L'` denies a family of $n$ unit squares, each contained in the closed
  container and pairwise with disjoint interiors (`Geometry.lean`).

**What it assumes.** Coverage, `hbound`, is a hypothesis.
The file does not mention 57, $2027/256$ or the witness, and nothing in the repository
instantiates `pieces` with the table.
The eighteen-direction reduction and Steps 5 to 7 are not in Lean.
So the link between the quantity the Rust program bounds and `claimedWeight` is Step 4,
by reading.

**The build.** Toolchain `v4.37.0` and Mathlib’s cache were reachable.
The two files were staged alone with the project’s `lakefile.toml`, manifest and
toolchain file, and `Squares.Lower.Selector` was built with no network: 5,326 jobs, exit
0\. This lane’s own file prints the theorem’s statement as the kernel holds it and its
axioms:

```text
'Squares.Lower.selectorMeasure_no_packing_lt' depends on axioms: [propext, Classical.choice, Quot.sound]
```

and the same three for `claims_disjoint_of_closed_disjoint`,
`exists_strictly_tilted_closed_disjoint`, `exists_d4_fundDomain`,
`pieceClaimLowerBound_of_endpoints` and `Squares.containedIn_iff_center`.
`lake env leanchecker Squares.Lower.Selector` exits 0. A scan of both files for `sorry`,
`axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `#eval`, `run_cmd`,
`initialize`, `IO.`, and for `macro`, `elab` and `syntax` declarations finds none;
`decide` is used only for the eight-element group’s identities.
Every definition and statement was read; the proof bodies were read in part and are what
the kernel checked.

## Findings

No finding is blocking.

**F1. The complete run reproduces (replayed here).** 726,223 certified boxes, none
uncovered, none discarded, depth 33, exit 0; every count of the eight slabs equals the
reporter’s.

**F2. The verifier is the reporter’s own code and de Winter’s method (verified by
reading).** No text is shared with de Winter’s or Karakuş’s checkers, and the language
differs. The steps and every constant are those of de Winter’s `s58_proof`, which the
issue and `PROOF.md` credit.
A defect in the method itself would therefore be common to this program and to de
Winter’s; a defect of implementation would not.

**F3. The table and its mass are as stated (verified here).** 991 rows, 676 and 315;
$M = 244791572345/2^{32}$; $57 - M = 21563527/2^{32}$; two programs agree, this lane’s
and the verifier’s.

**F4. Coverage rests on one program, and no retained or reviewed checker can read the
witness (the main fact about the evidence).** De Winter’s `verify.cpp` reads an integer
side between 2 and 16 and one partition shared by all heights (`verify.cpp:44`,
`:235–238`); `main` has not built or read it in any case.
Of Karakuş’s audited checkers, `lines.cpp` has no shifts, `selectors.cpp` takes an
integer side and one number per shifted row (`selectors.cpp:309–339`), and
`93/verify.cpp` asserts its one board and three ray parameters (`93/verify.cpp:462`,
`:508`). What this review adds without the reporter’s code is F3, the evaluator’s
searches (no tile below 1), and F7. None of these is a second proof of coverage.

**F5. No defect found in what the verifier decides (verified by reading).** The list is
under [The Audit, by Reading](#the-audit-by-reading).

**F6. `PROOF.md` says the box bound is “jointly concave”, which is false as written and
does not matter (verified by reading; minor, a matter of presentation).** The paragraph
“8-corner concavity and subset accumulation” of Step 5 (`PROOF.md:87`) says every
penalized upper bound “is concave … on $[0, 1]^2 \times [t_0, t_1]$” and concludes that
the sum “is jointly concave on the box”.
It is not: the flat-normal end contains $v(\lambda, t)\,t$ with $v$ linear in $\lambda$
at fixed $t$, hence a term $\lambda t\,(a_1 - a_0)$, whose Hessian in $(\lambda, t)$ is
indefinite whenever the box has width.
What holds is concavity in the position parameters for each $t$ and in $t$ for each
position, and that is enough for the 8-corner minimum, as de Winter’s Lemma 3 states it
(“concave in each variable when the other two are fixed”). The code computes the 8
corners and is right.

**F7. The verifier’s bounds agree with an evaluator that shares none of its code
(verified here; the strongest evidence this review adds).** On 465 boxes of depths 0 to
20 the claim at 18,600 tiles inside is never below the verifier’s bound for the box, and
the bound is close: within $10^{-6}$ of the least sampled claim for 47% of the boxes
below the roots.
On the 32 boxes of depth 48 where the verifier finds the table tightest,
the evaluator’s claim at the middle is within $6.3 \times 10^{-6}$ of the verifier’s
bound for 30; for the other two, boxes thinner than the log’s rounding, the middle as
read from the log claims $0.003$ more than the bound.
The two programs compute the claim by different routes, so a wrong formula, a wrong
image or a wrong sign in either would show here.
What this does not test is a region the verifier never printed.

**F8. Every damaged witness that should be refused is refused (replayed here).** 22 of
22, and the sharpest by a margin of $10^{-5}$ in the claim: the control `tightest`
lowers one weight by $7128/2^{26}$ and is refused in the one tilt range that holds the
deficient tile, with the other seven ranges passing as before.

**F9. The Lean theorem is general and is not applied to this table (verified here by
building; verified by reading as to what it leaves out).** It proves Steps 1 to 3 for
any pieces, with coverage as a hypothesis and the standard axioms only.
It does not contain the table, the eighteen-direction reduction or any bound of Steps 5
to 7. The issue says the same: “this one doesn’t really hinge on Lean”.

**F10. The witness is committed with CRLF line ends against the repository’s own
attribute (verified here; minor).** `.gitattributes` has `*.json text eol=lf`, the blob
has CRLF, and Git reports the file as modified in a fresh clone and warns that it will
rewrite it. The stated digest is of the committed bytes.
A later commit that normalizes the file would change its digest without changing a
number in it; the same holds for `squares/upper/witnesses/n536.json`.

**F11. The reader accepts fields it does not know, and does not check the schema name
(verified by reading and by one control; minor).** `witness.rs:12–62` derives the reader
without `deny_unknown_fields`, and `schema` is read and never compared.
A copy with one extra field at the top and one in a row is accepted and gives the
original’s result. Nothing unsound follows, since every field the decision uses is
required and typed: negative weights, an empty interval, a fractional coordinate, a
missing list and a zero denominator are each refused.
Rows are not required to lie on the board; the counting argument holds for a row
anywhere, so that is safe.

**F12. Three safeguards are off in the released build, and one library setting would
turn a failure into a pass (verified by reading; minor, none reachable from the command
line).** `debug_assert!` at `fixed.rs:23`, `:30`, `:103`, `:124`, `:153` and
`geometry.rs:81` checks positive divisors, the range of the slope and that a direction
lies in the sector used; release builds omit them.
By reading, each holds on every call.
`verify_root_box` (`verify.rs:1092–1106`) records an uncovered box only while fewer than
`max_uncovered_report` are recorded and returns once that many are; with the value 0 a
failing run would report no uncovered box and pass.
The command line always uses 8 and offers no flag for it.

**F13. The source’s history names a second checker that is not published (verified by
reading; for information).** Commit `8dc5f51` added to the folder’s README that a
“separate internal Rust checker (sharing no code with `selector-verify`)”, using
outward-rounded `f64` interval arithmetic, had passed with 15,653,370 boxes in 181
minutes on 6 threads; commit `234eda7` removed the paragraph, “keep n=57 verification
notes scoped to public checker”.
At the pin the text says only `selector-verify` is in the repository, which is accurate.
That run cannot be examined and is not counted here.

**F14. The two disclosures of AI assistance differ, and part of it is of this reviewer’s
family (for information).** The issue: “mostly Gemini models + some Claude Opus”.
`ATTRIBUTIONS.md`: “Google Gemini models via Antigravity”.
Which parts Claude models wrote is not stated.

**F15. The stated time was not reproduced (not checked; minor).** “~43 seconds
wall-clock” against 170 s here on two threads of a shared machine, 309 CPU-seconds; the
counts are equal, so only the machine differs.

**F16. The table has little room, and none for a larger side (verified here; for
information).** The least claim found is $1.0000257$, so coverage holds with at most
$2.6 \times 10^{-5}$ to spare, against a mass margin of $0.0050$ in 57. A random search
of a million tiles did not come within $10^{-4}$ of that place.
With the side raised by $1/512$ and the rows unchanged, the evaluator finds a tile
claiming $0.995$ and the verifier refuses the table.

## What Second-Method Evidence Would Look Like

- **An independent decision of coverage** for this table: a second program, by another
  hand, that bounds the claim on boxes covering the domain.
  The evaluator of this packet computes the exact claim at a point; what it lacks is a
  bound between points.
  A Lipschitz bound for $W$ in position and tilt, with a grid fine enough for a slack of
  $2.6 \times 10^{-5}$, would do it; near $t = 0$, where the slack is least, it needs
  the charts of Step 6 or their equivalent.
  This lane did not price it beyond noting that the slack is small.
- **De Winter’s checker generalized to a rational side** and a per-row interval would be
  a second implementation of the same bounds, once `think-x5cg` has read it.
- **The reporter’s unpublished interval checker** (F13), published and read.
- **A second reader** of Steps 4 to 6, of another system family or a human, given that
  the method’s only readings on `main` are this one and whatever `think-x5cg` produces.

## Questions for the Reporter

1. `PROOF.md` Step 5 says “jointly concave”.
   Would you state the two separate concavities, as de Winter’s Lemma 3 does (F6)?
2. Is the second, interval-arithmetic checker of commit `8dc5f51` something you would
   publish (F13)?
3. `witness.json` has CRLF line ends against `.gitattributes` (F10). Which bytes do you
   want to stand as the witness?
4. Would you add `deny_unknown_fields` and a check of `schema`, and make
   `max_uncovered_report = 0` an error (F11, F12)?
5. Which parts of the work did which family of model write (F14)?

## Open Questions for the Owner

This review decides none of these.

1. **Registration and rung.** Nothing is registered for #1526; its request row is at
   triage pending. As facts for the decision: the complete run was replayed with the
   stated counts; the verifier was audited by reading with no defect found; the mass was
   recomputed exactly; a clean-room evaluator found no tile below 1 and no box whose
   bound exceeds a claim inside it; 23 controls behaved as they should; the Lean
   deduction was built.
   Against that: one verifier, the reporter’s; no second method; one reading, by a
   reviewer whose family overlaps the reporter’s assistance.
2. **Whether the class of shifted selectors with fourteen rays needs a method-level
   second review before anything registers at `V3`.** `T-576`, `T-577` and `T-578` use
   the same method through de Winter’s program and wait on `think-x5cg`. This review
   read the method’s argument in full for this claim and found it sound, with F6. It did
   not read de Winter’s `verify.cpp` for soundness, only for comparison.
   Whether this reading counts toward those entries, and whether theirs should come
   first, is the owner’s.
3. **Supersession at 57 and how Karakuş is shown.** `T-438` holds $s(57) > 3957/500$ at
   `V3/C3` in both lower lanes.
   If this claim registers, the reported lane, the verified lane or both would move by
   $127/32000$; `T-438` also covers 42, 74 and 93, which this claim does not touch.
4. **Credit name and the AI disclosure.** The issue gives “Manish Goregaokar” with the
   account `Manishearth`, credits de Winter for the method and Karakuş for the prior
   bound, and states AI assistance in two different wordings (F14).
5. **Whether the source is retained and the repository watched.** It is Apache-2.0. The
   claim’s files are 362,849 bytes for the witness folder and about 100 KB for the crate
   and the two Lean files.
   This packet retains none of them.
6. **The “other goodies”.** The issue says: “The linked repo has some other goodies that
   I’ll get around to cleaning up and reporting.”
   As facts: the repository at the pin also holds fifteen Lean files of upper bounds
   (among them `N536.lean`, described in `ATTRIBUTIONS.md` as a “new verified packing”
   of side $23.65659870130244613$, and formalizations for 54, 178 and twelve other
   counts), a second lower-bound module `MarkCover.lean`, and a folder on graph theory.
   The head when cloned, two commits past the pin, adds a crate `mark-cover` and, by its
   commit message, a “verified n=42 certificate (s(42) >= 6.90)”; `T-438` holds
   $s(42) > 6.875$. None of this was read for this review.
7. **Whether the reporter is sent this review and the five questions.**

## What Was Not Checked

- The soundness of the verifier beyond one reading and the tests described.
  It is not formally verified, and no copy of it was mutated.
- Coverage by any second program.
  The evaluator samples.
- The Lean proof bodies line by line; the kernel checked them.
  `Squares/Verify.lean` and the rest of the Lean library were not built.
- De Winter’s `verify.cpp` for soundness, and Karakuş’s checkers beyond their input
  formats.
- The two CI runs the issue links, the reporter’s timing, and how the table was found
  (“LP search”).
- No other compiler than `rustc 1.100.1` and no other machine.
- Everything else in the repository.

## What I Ran

Linux x86-64, 4 cores shared with another lane, at most 2 used; `rustc` and `cargo`
1.100.1; Lean 4.37.0 through `elan` 4.5.0; this lane’s Python 3.14.7 with `-I`; source
code with an empty environment and no network interface.

| What | CPU |
| --- | --- |
| Build, the complete run, the source’s tests | 24 s, 309 s, 19 s |
| Mass, the evaluator’s self-tests, three numerical checks of inequalities | about 75 s |
| The first search: a trial, then 1,000,000 tiles and 400 descents | about 1,640 s |
| 23 altered witnesses: making them, and the verifier on each | 170 s and 4,459 s |
| The verifier at raised thresholds and limited depths, 11 runs and one stopped | about 1,300 s |
| The evaluator on the printed boxes, the tightest boxes and the closer search | 39 s, 92 s, 332 s |
| Lean: fetching and unpacking the cache; the build; axioms and `leanchecker` | 97 s; 14 s; 3 s |
| **Total** | **about 8,600 s, 2.4 CPU-hours** |

The lane’s limit was 8 CPU-hours.
The two local validation tiers are not in the table.

Commands are in the packet’s README under “To Repeat”.
The toolchains, caches, build directories and clones this lane made were removed
afterwards.

## Relation to the Import

Nothing is imported or registered by this review.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
files or build products; the witness and the source are recorded by digest.
[The packet’s README](../../../packing/resources/web/goregaokar-1526-review-2026-12-31/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-00o7`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
