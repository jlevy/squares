# De Winter’s Claim That $s(720) = 27$, With a Wall-to-Wall Chain in Every Packing and No Turned Square at Two Empty Units (#1512): Stage 4 Review With an Audit of the Checker and Complete Runs

**Date:** 2026-12-30 UTC. **Subject:** issue
[#1512](https://github.com/jlevy/squares/issues/1512) (“s(720) = 27 and a chain of 27
squares in every optimal packing”), filed 2026-12-30T08:32:33Z by Joost de Winter
(`JoostdeWinter`), open, with no label and no comment when it was read.
Its credit line: “The method and the original checker are by asa.jp.
GPT-6.3 Astra did the work under my direction.
Claude Opus 5.6 repeated the full check, read the arguments for the two extra results,
and tested the weights with a separate program.”

**The material is public and was read.** Everything the three claims use is in one
folder of `JoostdeWinter/square-packing`.

| Pinned object | Identity |
| --- | --- |
| The source | [JoostdeWinter/square-packing@7577cdc9](https://github.com/JoostdeWinter/square-packing/tree/7577cdc91669bc8c8fbb7403019f7b5c915b40e2/s720_proof), commit `7577cdc91669bc8c8fbb7403019f7b5c915b40e2`, tree `6cf4b53e8fea5d8644fbd894a07c9e71f230916b`; folder `s720_proof`, tree `b92e4e1c3c2823431156ce396c28dbe15e718f8a`, 46 files; the pin was the head of the default branch when fetched |
| The table | `side27.txt` SHA-256 `4377dbe0ab417003666fd1c30e2d3ac9feaa6eea3d8fffe5705269c684c38da9`, 338 lines, header `FINITE 27 24 4294967296` |
| The checker | `verify.c` SHA-256 `37d5802a65dc63f04120a05d315560998800f28e775b1a694452d07b3ee8dca9`, 644 lines; the text between `#include <stdint.h>` and `#ifndef NO_MAIN` has SHA-256 `11edeab82e1b99324e50137580a4233ed5b22c1d6951194e9c3e9aa15a66283b` |
| Its driver and notes | `replay.py` `d012e3cf…a2b2`; `extend/CHECK24.md` `32492e2a…6786`, `extend/AllTilts.md` `8dd08500…debf`, `extend/SmallTilt.md` `69ebdc9d…2923`, `extend/Arithmetic.md` `95b53104…f30f`; `rigorous/CORE-PROOF.md` `9d27e0f7…8607` (asa.jp’s) |
| The two structural notes | `CHAINS.md` `111859b3…933d` (112 lines), `ALIGNMENT.md` `364d5de8…84fe` (132 lines); their programs `contacts.py`, `strip_check.py`, `rectangles.py`, `rectangle/corners.py` |
| The second measure the rectangle statement uses | `rectangle/cover_c9.txt` `21221da2e7aa658e97f1c7dca6bc50461cf09bc59fa7f1fcd4bf5d085af5d178`, asa.jp’s, from `asa20261224/squares-k2-minus-9` at `fe374ed5898eb224bfd5237345328c46210ced64` by the folder’s account |
| The checker’s ancestors | asa.jp’s `verify_exact.c` `b6b4fd2e…6efc`, the checker the review of #1405 audited, present in the same repository as `s476_proof/original/certificates/verify_exact.c`; de Winter’s faster check of #1416, `s476_proof/src/cover.h` `6dc131ce…9819` and `src/search.c` `40fbdbb9…e4ae` |

`out/identity.txt` of the packet has every digest of the folder.

**Reviewed at:** `main` at `57f524a7e9`, where the plan was frozen.
`main` at `e9efff9b6e` was merged before the last push.
Since the plan it adds the intake’s triage of this issue and of #1513 in three campaign
files and the review of #1513, which does not mention this issue or its checker and was
not read for this review.
It adds no review of this issue.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1512` (bead `think-jxhi`). The issue says GPT-6.3
Astra did the reporter’s work, which is another system family, and that the reporter’s
own second check was made with a model of this reviewer’s family (F19). The lane froze
its plan and controls (`3464f79df8`) before any long run and before the proof notes and
the table were read, and its findings (`bc2503d659`) before this document was finished.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1512-review-2026-12-30/`](../../../packing/resources/web/de-winter-1512-review-2026-12-30/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit, order
or novelty.

## Verdict

**The computation that $s(720) = 27$ rests on reproduces here in full, in both of its
arithmetic paths, and the program that performs it was read line by line with no defect
found.** The folder’s driver, unmodified, built the unmodified checker here and ran it
over all 3,048,192 starting boxes twice, once on its eight-lane path and once on its
scalar path: no box left open, no trap, and both runs end in
`PROVED: s(27^2-9) = s(720) = 27`. Every count of every start column equals the
reporter’s logs. The table is the stated file and its mass is
$445301986169899/618475290624 = 720 - 3.607 \cdot 10^{-4}$ by exact arithmetic of three
programs.

**The lower bound then rests on the soundness of one C program of 644 lines**, which is
not a checker that `main`’s reviews audited.
Its line bounds descend from asa.jp’s checker, audited in the review of #1405; its area
estimate is new: 547 lines differ from that checker, and the routines that bound what a
square loses when its edges cross cell boundaries (`crossings`, `sharp`, the jump
tables) occur in no earlier checker this project has read.
This review is the first to read it in full.
Of 29 errors planted in copies of it, 27 were detected by a test built here; of the
other two, one cannot change a bound by more than a few ticks by this lane’s reading and
the other turned out to weaken the copy without making it wrong.
On 28,302 boxes of six tables the unchanged program’s bound never exceeded an exact
value of the measure at 176,714 squares, in either path.
A reading and tests are not a proof: the program is not formally verified, and no second
implementation of the coverage decision exists.

**The chain statement holds as a consequence of that coverage, by a proof read here step
by step.** It uses nothing but the side-27 certificate.
**The no-turned-square statement holds on the same footing for rectangles with both
sides at most 27.** For a rectangle with a side of 28 or more its proof uses asa.jp’s
covering theorem for one periodic measure at every side from 38 up, which is the result
of #1450: on `main` at `V0/C0`, read by no review, and replayed by the source itself in
one start column of nineteen.
That part is only as strong as that result.

| Claim | Upper bound | Lower bound or argument | Status |
| --- | --- | --- | --- |
| $s(720) = 27$ | the grid of side 27 less nine cells, on `main` | replayed here from the reporter’s program, both paths; mass verified here; the program audited here, not proved | **reproduced here with the reporter’s own checker (`same-implementation`); not independently re-implemented** |
| $s(n) = 27$ for $721 \le n \le 729$ | the grid | already on `main`: $s(721) = 27$ at `V3/C2` (`T-540`), $s(722) = 27$ at `V3/C3` (`T-442`, `T-443`), and monotonicity | **not new** |
| Every packing of 720 in side 27 has a chain of 27 unturned squares wall to wall; chains in both directions from 725 | not applicable | `CHAINS.md` §1 and §2, and one number of §3 | **proved by reading, given the coverage above** |
| At most two empty units in a whole-number rectangle: no turned square | sharp at three, by a turned square in an emptied $2 \times 2$ corner | `ALIGNMENT.md` §1 to §3 | **proved by reading given the coverage above, for both sides at most 27; for a longer side, given asa.jp’s covering theorem of #1450, which is not reviewed** |
| $s(k^2 - 9) = k$ for every $k \ge 27$ | the grids | $k = 27$ here; 28 and 29 from #1498, 30 from #1496, 31 from #1490, 32 and up from #1450 | **not examined beyond $k = 27$; the five other pieces are at `V0/C0` on `main`** |

| Question | Answer | How |
| --- | --- | --- |
| Are the table and the checker the stated files? | **yes, verified here** | SHA-256 of all 46 files; the folder’s `SHA256SUMS` checks 45 of 45 |
| Is the mass below 720? | **yes, verified here** | exact fractions by the 1424 packet’s table program, the C loader and the folder’s `replay.py --mass-only`: $720 - M = 223079381/618475290624$ |
| Does a complete run of the unmodified checker pass? | **yes, verified here, twice** | eight-lane path 650 CPU-seconds, scalar path 780 CPU-seconds, one thread each, exit 0 |
| Do the runs equal the reporter’s? | **yes, verified here** | bounds, accepted boxes and skipped boxes of all 14 start columns, and the least accepted bound, of `replay.log` and `scalar.log` |
| Is every closed unit square in the open board at least 1? | **verified by those runs, given the checker; not verified apart from it** | outside the checker: every upright square exactly, the limit of small tilt at every start of the mesh, and 10,896 exact squares at points, none below 1 |
| Is the checker sound? | **no defect found by reading and by test; not formally verified** | F4 to F10 |
| Is it an audited checker, or close to one? | **no** | F4: 547 lines of `diff` against the audited one; identical in its core to the checkers of #1496, #1498 and the folder `s1590_proof`, none reviewed |
| Does the checker refuse damaged tables? | **yes, verified here** | F9 |
| Do the hand proofs hold? | **yes as read; the points written out here are listed** | F12, F13 |
| Do their computed facts hold? | **yes, verified here** | every number of `CHAINS.md` and `ALIGNMENT.md` by a program of this lane, and by the folder’s four programs run here |
| Does the claim contradict `main`? | **no, verified here** | standing side 27 at 720 to 729; no registered lower bound above 27 |

## Claims by Status

*Verified here* means decided by this lane’s own program or by a run made here.
*Replayed here* means the reporter’s program, read first, was run here and gave the
stated result. *Proved by reading* means a written proof was read step by step and every
step either follows as written or was written out here and is listed.
*Verified by reading* means read in the source at the pin and checked by no program.
*Not checked* means stated by the reporter and not examined beyond that.

| Claim of issue #1512 or of the folder | Status | Result |
| --- | --- | --- |
| “Removing nine squares from the 27 × 27 grid leaves a packing of 720 in side 27” | on `main` | the grid is the standing packing at 720 to 729 |
| “A square with side below 27 cannot hold 720 unit squares” | replayed here, given the checker | F1; the reduction to coverage proved by reading (`README.md:11–20`) |
| “So s(720) = 27, and s(n) = 27 for every n from 720 to 729” | as above | 721 to 729 are on `main` already |
| Total weight $445301986169899/618475290624 = 719.99964$ | verified here | F3 |
| “Every unit square inside it, at every position and angle, covers a weight of at least 1” | replayed here, given the checker | F1; at points outside the checker, F11 |
| “The proof at side 27 uses no numerical result from another side” | verified by reading | the driver reads `side27.txt` and `verify.c` only; the checker reads one table |
| “Together with #1490, #1496, #1498 and asa.jp’s result in #1450, this gives s(k² − 9) = k for every k ≥ 27” | not checked beyond $k = 27$ | F15 |
| Chain of 27 unturned squares in every packing of 720 in side 27 | proved by reading, given coverage | F12 |
| “Each square in the chain shares part of an edge with the next” | proved by reading | an arc of the graph is a shared edge segment of positive length (`CHAINS.md:17`) |
| “With 725 or more squares there are such chains in both directions” | proved by reading; the number verified here | $M + H/D = 724.512 < 725$ with $H = 465109856748$ and $D = 24 \cdot 2^{32}$ |
| The table of `CHAINS.md` §3 for 720 to 729 (60 entries) | verified here as arithmetic; its derivation read | F14; not a claim of the issue |
| No turned square at two empty units or fewer | proved by reading, given coverage; for a side above 27 given #1450 | F13 |
| “With three empty units a turned square is possible” | proved by reading | $\sqrt 2 < 2$; the empty area is $4 - 1 = 3$ |
| “For rectangles with a side above 27, the proof uses asa.jp’s covering theorem” | verified by reading | `ALIGNMENT.md:45`; `rectangle/README.md:17` |
| `ALIGNMENT.md` Theorems 2 and 3, its grid counts, `LONG.md` | read; arithmetic verified here; not claims of the issue | F16 |
| “`python -IB replay.py --threads 4` … took 10 minutes on two cores” | not checked as a timing | 650 and 780 CPU-seconds here on one thread |
| `replay.log`: 274,908,440 bounds, 138,705,365 accepted, least bound 4,332 ticks | replayed here | equal, column by column |
| `scalar.log`: 293,439,574 bounds, least bound 1,787 ticks | replayed here | equal, column by column |
| “Both runs were made with signed-overflow and shift traps enabled” | verified by reading and here | the flags of `replay.py:9–10`; the runs here used them |
| The geometric core “byte-identical … to the checker for 891 and 1671” (`Changes.md:3`) | verified here | one SHA-256, `11edeab8…283b`, for four checkers of the repository |
| `upright.py`: least limiting weight $1 + 1864951/2473901162496$ at mesh indices 144, 144 | verified here | the same number and place by this lane’s scan of 97,969 starts |
| `audit/clip.py`: 777 poses, 5,439 comparisons | replayed here | the folder’s log, to the last digit |
| `tests.py`: 15 rejection tests | replayed here | equal |
| “Claude Opus 5.6 repeated the full check … and tested the weights with a separate program” | not checked | `repeat.log` was not used; the floating-point search the README describes is not in the folder |
| “GPT-6.3 Astra did the work under my direction” | not checked | as the issue states it |

## Scope and Order of Work

1. **Before any long run and before the notes were read,** the lane read the issue and
   its (empty) comment list, the reviews of #1405 with its addendum, #1416 and #1424 and
   the packet of the last; cloned the repository at the pin into a fresh directory; read
   `README.md`, `Changes.md`, `replay.py`, `verify.c` once, the two full logs and the
   diffs of `verify.c` against its siblings; and froze what must hold and twelve
   controls, E0 to E11 (`3464f79df8`). `programs/controls-plan.json` says what had been
   seen by then.
2. **Then, in this order:** the record on `main` at 720 to 729 and for #1450, #1490,
   #1496, #1498 and #1501, which are register entries and no reviews; the table through
   the 1424 packet’s table program, unchanged (shape, mass, every upright square, the
   small-tilt limits, 10,896 squares at points); `CHECK24.md`, `AllTilts.md`,
   `SmallTilt.md`, `Arithmetic.md` and `verify.c` a second time against them;
   `CHAINS.md` and `ALIGNMENT.md`; this lane’s recomputation of their numbers, written
   before the folder’s four programs for them were opened; those programs; the two
   complete runs; the programs for the tests of the checker (`r1512_shim.c`,
   `r1512_diff.py`, `r1512_mutate.py`, `r1512_plant.py` and four smaller ones), all
   after reading and labelled so; the controls.
3. **Findings and receipts were frozen** (`bc2503d659`) before this document was
   finished. A draft of it was begun while the last controls ran.
4. **Only then** did the lane read what `main` had recorded about the issue in the
   meantime, the intake’s triage (under
   [Relation to the Import](#relation-to-the-import)), and merge `main`.

No review of this issue exists on `main`, and none was read.
The intake’s triage of the issue was merged to `main` while this review ran; it was not
read until step 4. Three things differ from the frozen plan.
Control E5’s fourth damaged table, a line set to zero, never reaches the search: the
loader refuses it (F17). Control E8 gained two tables and one kind of box after the
first tally, to detect two planted errors the first corpora missed; the unchanged
checker was run on them too (F8). The sanitizer control ran on three start columns, not
one, and gained a build that traps unsigned overflow.

## The Claim Against the Record on `main`

`out/register.json`, by `programs/r1512_register.py` on the published witness manifest
and `results.yaml`: the standing side is 27, of tier `grid`, at every count from 720 to
729; nothing contradicts the claim; no verified exact value is registered at 720.

- **At 722,** `T-442` and `T-443` hold $s(k^2 - 7) = k$ at `V3/C3`, so $s(n) = 27$ for
  $722 \le n \le 729$ is on `main`.
- **At 721,** `T-540` holds asa.jp’s $s(k^2 - 8) = k$ for $k \ge 24$ at `V3/C2`, and
  `T-441` a lower bound at `V3/C3`.
- **At 720,** three entries name the count, all lower bounds at `V0/C0` (`T-550`,
  `T-584`, `T-591`).

So the one new value at side 27 is $s(720) = 27$.

## Material and Identity

The folder’s 46 files were written out of Git objects at the pin and hashed; its own
`SHA256SUMS` lists 45 of them and all 45 check.
`out/identity.txt` has the digests, the line counts and the relatives of the checker.
The pin is the commit the issue links, made 2026-12-30T09:27:04+01:00, five minutes
before the issue.

**The packet keeps none of the source’s files** (`OR-18`), apart from 29 diffs of one to
six lines each that say how the mutated copies differ from `verify.c`.

## The Argument for $s(720) = 27$

1. **The upper bound** is the grid of side 27 with nine cells removed.
2. **The reduction** (`README.md:11`). If 720 unit squares packed in side $\ell < 27$,
   place that board concentrically in $D = (0, 27)^2$, dilate by $1 < r < 27/\ell$, and
   in each enlarged tile take the concentric unit square of the same orientation.
   These 720 closed unit squares are pairwise disjoint and lie strictly inside $D$.
3. **The certificate** is a nonnegative measure $\mu$ on $D$: an area density constant
   on cells of side $1/24$ and a length density constant on segments of length $1/24$ of
   the internal lines $x = i$ and $y = i$, $1 \le i \le 26$, with no mass on the walls.
   The file stores one quarter of the cells, a $324 \times 324$ array symmetric in its
   diagonal, and the lines $x = 1$ to $13$; reflections and the exchange of coordinates
   give the rest. With $A$ and $B$ the sums of the cell and line entries,
   $\mu(D) = (4A + 192B)/(576 \cdot 2^{32})$.
4. **Coverage.** Every closed unit square strictly inside $D$ has $\mu \ge 1$. The
   checker decides this for every tilt in $(0°, 45°]$ and every position, after the
   symmetries of the measure put the centre in the lower-left quarter.
   A square of tilt 0 is a limit of tilted squares inside the open board, and the
   measure of a closed set is upper semicontinuous along such a limit, so the inequality
   passes to it (`CHECK24.md:34`).
5. **Counting.** The 720 squares of step 2 would have total measure at least 720, and
   $\mu(D) < 720$.

Steps 2, 4 (the passage to tilt 0) and 5 were read and hold.
Step 3 is arithmetic on the file, redone here (F3). Everything else is the checker.

## The Checker

### Where It Comes From

`verify.c` is one file.
By the folder’s `Changes.md` its “geometric core” is the checker of #1496 unchanged, and
that is so: the text from `#include <stdint.h>` to `#ifndef NO_MAIN` has one SHA-256 in
`s720_proof/verify.c`, `s891_s1671_proof/verify.c` (#1496), `s775_s832_proof/verify.c`
(#1498) and `s1590_proof/verify.c`. Against the checker of #1496 the whole file differs
in seven lines, all in the usage comment and in two guards of `main`:

```text
<   if (strcmp(tag, "FINITE") || (a != 30 && a != 41)) die("only FINITE with K=30 or K=41, grid 24");
>   if (strcmp(tag, "FINITE") || a != 27) die("only FINITE with K=27, grid 24");
<   if(c < (N==30 ? 9 : 10)) die("insufficient deficit");
>   if(c != 9) die("insufficient deficit");
```

None of those three checkers has been reviewed on `main`, so that identity moves no
audit onto this file.
The nearest audited program is asa.jp’s `verify_exact.c`, which the review of #1405 read
line by line: 547 lines of `diff` separate the two.
`programs/r1512_functions.py` compares them definition by definition
(`out/identity/functions.json`):

| Against asa.jp’s audited checker | Definitions of `verify.c` |
| --- | --- |
| The same text | 43 of 79: the types and constants, the integer helpers (`to64`, `shup`, `fdiv`, `cdiv`, `clamp`, `sat`), `mulcot`, `multan`, the line primitives `philo` and `phihi`, `direction`, `cross`, `hterm`, `Lo`, `wlow`, `whigh`, `halve`, `mass_report`, `load_finite` |
| Changed, little | the mesh constant where it is written out (`angle`, `Hi`, `lines_small`, `first_order`, `COTREM`, `outside`); the scale of an entry (`rd`); the periodic format gone from the table accessors and the globals; one field more in `Edge`; `SLACK` ($4 \cdot 2^{12}$ to $2^{20}$ ticks) |
| Changed, much | `edge` (570 of 691 tokens), `prepare` (348 of 1,473), `tables` (289 of 398), `bound` (200 of 373), `TANREM` (169 of 1,731: a one-sided remainder), `search` (60 of 609), `pairmin` (26 of 145: one line more), `addend` (25 of 667) |
| In neither | 10: `jump_init` and its jump tables, `crossings` with its scalar and eight-lane paths, `sharp`, the thread-local `first_tilt`, an argument parser |

Against de Winter’s faster check of #1416, which that review read and reported apart and
whose generalization the review of #1424 audited, the same comparison
(`out/identity/functions-fast476.json`) finds `crossings`, `sharp`, `jump_init`, `bound`
and `search` absent, `edge` different in 665 of 691 tokens and `prepare` in 1,149 of
1,473. The area estimate here is a different one, with its own derivation in four notes
of the folder.

The two middle rows are the 26 definitions the program reports as changed.
So the audit below read every line, and it leans on the review of #1405 only for the
first row and, after a comparison by eye of each definition, the second.

### What It Decides, and in What Arithmetic

**Domain.** A position is $(x, y, u)$: the lower-left corner of the square’s bounding
box in cells, and $u = \tan(\theta/2)$. The start boxes are one cell by one cell by
$1/64$ in $u$: $336 \times 336$ cells and 27 intervals of $u$, the last cut at the least
integer $U$ with $(U/2^{50} + 1)^2 \ge 2$ (`verify.c:596–597`, `:623–625`). A centre in
the lower-left quarter needs corner coordinates below 324 cells, so 336 overcovers.

**Search.** A box is dropped if its squares’ centres all lie beyond the quarter
(`outside`, `:549`), accepted if `bound` returns a positive number, and otherwise halved
with both halves kept (`:554–568`). A box narrower than $2^{14}$ length integers in all
three directions is counted open, and one open box ends the program with `REJECTED`
(`:560`, `:638`). A run over fewer than all 14 start columns prints
`PARTIAL RUN … no claim` (`:640`).

**Bound.** For a box with centre $p$ and half-widths $h$, `prepare` computes the area
part of $\mu(Q_p) - 1$ exactly up to rounding ($F_0$), its gradient $G$ in the three
directions by the area-gradient identity, and a variation $V$ such that the area part at
any point of the box is at least $F_0 + G \cdot \Delta - \sum_j h_j V_j - \text{SLACK}$.
The line part is bounded below by one of two routines of asa.jp’s checker: a first-order
bound of each chord end with a remainder, or for small tilt a bound that pairs the two
ends of neighbouring lines.
`bound` returns the first-order total if it is positive; otherwise, where the lower tilt
of the box has $u < 3/64$ or the first-order bound has no value, the paired total
(`:523–546`).

**Arithmetic.** Integers only: `int64_t` and `__int128`, no floating point anywhere in
the file. Lengths are in $2^{-48}$ of a cell, $u$ in $2^{-50}$, mass in ticks of
$1/(576 \cdot 2^{44})$. Each bound is rounded toward the safe side where a direction
exists; the roundings without one are covered by subtracting `SLACK`, $2^{20}$ ticks,
about $1.0 \cdot 10^{-10}$ of mass, from every bound (`:57`, `:530`). The driver builds
with `-fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`, and
`to64` traps a 128-bit value that does not fit 64 bits (`:69`). Two kinds of arithmetic
are outside those traps: the `unsigned` width computations of the scalar path of
`crossings`, and all lane arithmetic of the eight-lane path, which is AVX-512 intrinsics
(F17).

**Input validation.** The loader requires the tag `FINITE`, mesh 24, side 27, a scale
that is a power of two from $2^{16}$ to $2^{32}$, every entry present and in
$[0, 2^{36}]$ at scale $2^{32}$ (density at most 16), the quarter symmetric in its
diagonal, the mass below $K^2$ with $\lceil K^2 - M \rceil - 1 = 9$, and nothing after
the last entry (`:573–583`, `:611–616`). It does not hash the file; `replay.py` does,
and also recomputes the mass in Python and requires the complete transcript and the
final line.

### What It Assumes

What the program does not check and a reader takes from the notes:

- the reduction, the symmetry reduction and the passage to tilt 0, above;
- asa.jp’s proof of the area-gradient identity and of the two line bounds
  (`rigorous/CORE-PROOF.md` §4 and §5), audited as code in the review of #1405;
- the four notes of the folder for what is new: the crossing estimates and their signed
  refinement (`AllTilts.md`), the routine for the first interval of tilts
  (`SmallTilt.md`), the one-sided line remainders (`AllTilts.md:126–163`), and the
  fixed-point ranges (`Arithmetic.md`);
- that the roundings without a direction sum to less than `SLACK` (`CHECK24.md:38–46`:
  281,088 ticks against 1,048,576);
- a compiler with arithmetic right shifts, 128-bit integers and the two traps, and for
  the eight-lane path AVX-512 with its intrinsics as documented.

### The Audit, by Reading

Read against the notes, with these results.

- **Domain and symmetry.** The start boxes cover the reduced domain; `outside` drops
  only boxes none of whose squares has its centre in the quarter, using the least width
  of the box, which is at its lower tilt since $S + C$ increases up to 45°.
- **Loader.** The mass formula is the README’s; `c == 9` holds exactly when
  $9 < 729 - M \le 10$.
- **Area value and gradient.** The value is Green’s theorem along the four edges with
  the density primitive in $x$; the identities for $G_x$, $G_y$, $G_\theta$ with
  $(A_0, A_1, A_2, A_3) = (S^2, SC, C^2, q^2 - SC)$ were derived again and agree with
  the code.
- **`crossings`, scalar path.** The width of a crossing interval (`AllTilts.md` (2) to
  (4)), the lookup radius and the choice of the padded jump table, the angular
  coefficient, and the units of $J$ and $W$ agree with the note.
  The `unsigned` ranges were checked by hand: every product is formed in 64 bits or
  stays below $2^{32}$.
- **`crossings`, eight-lane path.** The same quantities lane by lane, plus the signed
  reduction. The inequality behind the reduction was derived again here from
  `AllTilts.md:96–126`: for a jump whose sign matches the edge’s outward normal, the
  adverse part of the directional derivative is at most $[U - d(a - m)s/\lambda]_+$ at
  distance $s$ into the changing interval, which integrates to $U^2/(4d(a - m))$; the
  code’s `cap` is that bound over $D_0$, rounded up, with its `+256` covering the
  discarded strip, and the sign taken from `dg` selects the right one of the two stored
  jump maxima.
- **`sharp`.** The slow and fast coordinate estimates and the angular charge are those
  of `SmallTilt.md`; the guard that sends a box to `sharp` (`:331`) is the note’s
  condition.
- **Variation.** The three $V$ terms are (1) of `AllTilts.md` plus the smooth motion
  term and the coefficient roundings ($3 \epsilon$ and $101 \epsilon$ per unit of
  $\sum_i \lvert I_i \rvert$).
- **Line remainders.** The one-sided `COTREM` and `TANREM` were derived again for all
  eight endpoint branches, second derivatives included.
- **`pairmin`.** The added line (`:415`) can only add candidates to a minimum, so it
  cannot raise a bound.
- **`bound` and `search`.** Only a positive returned bound accepts; a failed `prepare`
  leads to a split; the forced angular split of the later tilt intervals (`:562`)
  changes the order of subdivision and not the region covered.

**What this reading did not do.** It recomputed the sum of the rounding allowances and
did not derive each of the six again.
It did not prove the lane ranges of the eight-lane path beyond reading
`Arithmetic.md:57–62`. It took asa.jp’s §4 and §5 as the review of #1405 left them.

## The Table Without the Checker

Run before the notes were read, with the 1424 packet’s `r1424_spot.py` and
`r1424_limit.py` unchanged (`out/table/`):

- **Shape.** 324 by 324 cell densities and 13 line rows of 324; entries from 0 to
  36,875,402,784, so densities up to 8.59 in cells and 2.55 on lines; the quarter
  symmetric; 19,227 of 104,976 cells and 79 of 4,212 line pieces zero.
  The area part of the mass is 481.195 and the line part 238.804.
- **Every upright square.** 1,557,504 one-sided limits on the mesh, none below 1; the
  least exceeds 1 by $5785291/2473901162496 = 2.34 \cdot 10^{-6}$.
- **The limit of small tilt** at each of 97,969 starts of the mesh: least
  $1 + 1864951/2473901162496 = 1 + 7.54 \cdot 10^{-7}$, at the cell indices (144, 144),
  the point (6, 6). The folder’s `upright.py` prints the same fraction at the same
  place.
- **10,896 exact squares at points,** adversarial, nearly upright and random: none below
  1; least excess $2.05 \cdot 10^{-6}$.

These exclude gross errors and say where the certificate is tight.
They are no substitute for the search: the least value sits $7.5 \cdot 10^{-7}$ above 1.

## The Complete Runs

`replay.py`, unmodified, under the system’s Python 3.13 with `-IB`, an empty
environment, no network interface, one thread, gcc 13.3.0, on a machine with AVX-512
(`out/run/E-vector.log`, `E-scalar.log`):

| Path | Bounds | Accepted boxes | Skipped | Least accepted bound | Open | CPU |
| --- | --- | --- | --- | --- | --- | --- |
| eight-lane | 274,908,440 | 138,705,365 | 545,902 | 4,332 ticks | 0 | 650 s |
| scalar (`--scalar`) | 293,439,574 | 147,968,795 | 550,176 | 1,787 ticks | 0 | 780 s |

Both end in `PROVED: s(27^2-9) = s(720) = 27` and the driver’s
`PASS. All 14 columns, 3,048,192 starting boxes, no unresolved boxes.` The cumulative
counts after each of the 14 start columns equal `replay.log` and `scalar.log`.

The two paths share the tables, the loader, the search, the line bounds, `sharp` and the
variation terms. They differ in how `crossings` computes widths and in the signed
reduction, which only the eight-lane path has.
The claim needs one sound run, and the scalar run never executes the reduction.

## Damaged Tables

Copies of `side27.txt` with one change each, through the unmodified checker built as the
driver builds it (`out/controls/`, `out/planted.txt`). For each table that reaches the
search, the 1424 packet’s exact scans say whether it is still a cover at tilt 0 and in
the limit of small tilt.

| Damage | Least exact value found, less 1 | Checker, and the start columns given to it |
| --- | --- | --- |
| The unit block (6, 6) lowered by 3 parts in a million | $-1.45 \cdot 10^{-6}$ in the limit of small tilt; no upright square below 1 | columns 5 and 6, both paths: one start box open, at the cell (23, 23) of the block (5, 5) in the first tilt interval; `REJECTED: open boxes`; 95 and 120 CPU-s |
| The same block by 30 parts in a million | $-2.13 \cdot 10^{-5}$ | column 6: 43 start boxes open; refused; 162 CPU-s |
| The block (3, 9) by 30 parts in a million | $-1.84 \cdot 10^{-5}$ | column 3: 23 start boxes open when the run reached its cap of 300 CPU-s |
| The block (12, 12), beside the midlines, by 30 parts in a million | $-2.14 \cdot 10^{-5}$ | column 12: 17 start boxes open at the cap of 900 CPU-s |
| The corner block (0, 0) by 30 parts in a million | $+7.54 \cdot 10^{-7}$, the certificate’s own least: still a cover wherever the scans look | column 0: **accepted**, least bound 53,443 ticks, `PARTIAL RUN … no claim`; 57 CPU-s |
| The corner block emptied | $-2.66 \cdot 10^{-3}$ | column 0: 24 start boxes open; refused; 204 CPU-s |
| The line $x = 1$ lowered by 1 in 1,000 | $-9.95 \cdot 10^{-4}$ | column 0: 14 start boxes open at the cap of 300 CPU-s |
| The line $x = 13$ lowered by 1 in 1,000 | $-3.66 \cdot 10^{-4}$ | column 12: 92 start boxes open at the cap of 300 CPU-s |
| Every cell density times 999/1000 | $-8.19 \cdot 10^{-4}$ | column 13: 29 start boxes open; refused; under 1 CPU-s |
| The line $x = 1$ emptied (deficit 29.58) | not scanned | refused on reading: `insufficient deficit` (F17) |
| The certificate, with the search’s budget set to one bound a start box | not applicable | column 13: 298 start boxes open; refused |

**Every damaged table that the exact scans show is not a cover has open boxes in the
checker, and the one whose scans still show a cover is accepted.** The first row is the
sharpest: the certificate is tightest at the point (6, 6), where it exceeds 1 by
$7.5 \cdot 10^{-7}$; a change of 3 parts in a million of one block puts that limit
$1.45 \cdot 10^{-6}$ below 1, no upright square notices, and the checker finds the start
box that holds it, in both paths.
The acceptance of the lowered corner block is consistent with the scans and is not
confirmed apart from the checker.
Four runs ended at their cap with open boxes reported and no final line: the program
prints `REJECTED` only after the whole range of columns (F17).

Files the loader refuses before any search (`out/controls/E6-*.log`): the quarter made
asymmetric (`diagonal symmetry`); an entry of $-1$, an entry of $2^{36} + 1$, a missing
last entry, and the header’s scale halved with the data left (`entry missing, negative
or too large`); another mesh in the header (`cannot read the certificate`); a scale of
$2^{15}$, below the range (`scale`); one number more (`extra data or input error`); side
26 in the header (`only FINITE with K=27, grid 24`); cells scaled up by 1/1000, so that
the deficit is 8.52 (`insufficient deficit`). The same numbers with one more newline are
accepted by the checker, which reads numbers and not bytes; the driver refuses that file
by its digest, and the folder’s `tests.py` tests that it does.

## The Checker’s Bounds Against Exact Values

`programs/r1512_shim.c` includes the unmodified `verify.c` with `NO_MAIN` and exports
`bound`, the context of `prepare`, the two line bounds and a walk of the search’s own
tree. `programs/r1512_diff.py` builds a corpus of boxes with exact values of $\mu - 1$
and of its area part at points of each box, by the 1424 packet’s rational evaluator, and
then asks of any build of the checker:

- is the returned bound, the paired bound or the first-order bound above the least exact
  value in the box;
- does the exact area part at a point fall below
  $F_0 + G \cdot \Delta - \sum_j h_j V_j - \text{SLACK}$ by more than 16 ticks.

Six corpora (`out/diff/corpora.txt`): the certificate itself, with boxes at random, of
one point, of one point and an interval of tilts, from the search’s own tree, in the
first interval of tilts, at tilts above 14° and around a chord end; and five synthetic
tables of side 8 at the same mesh, each built to make one kind of error term large.

| Corpus | Table | Boxes | Exact squares | Violations, eight-lane | Violations, scalar | Largest fall over its allowance |
| --- | --- | --- | --- | --- | --- | --- |
| `side27` | the certificate | 11,702 | 67,414 | 0 | 0 | 0.890 |
| `rough` | densities 0 or $2^{35}$ at random | 4,600 | 27,100 | 0 | 0 | 0.990 |
| `stripe` | constant cells, striped lines | 3,000 | 15,000 | 0 | 0 | no jump in cells |
| `level` | constant cells and lines | 2,100 | 10,200 | 0 | 0 | no jump in cells |
| `lattice` | density 2 in every other cell of every other row | 3,900 | 24,000 | 0 | 0 | 0.981 |
| `holes` | density 1 but for single empty cells; boxes beside one of them | 3,000 | 33,000 | 0 | 0 | 0.9999 |

**No bound of the unchanged checker is above an exact value, in either path.** The
closest a returned bound came to the exact value in its box is 1,048,563 ticks, which is
`SLACK` less 13: the measured rounding is 13 ticks where the notes allow 281,088. At
2,600 boxes of one point the area value was within 14 ticks above and 17 below the exact
area part.
The last column says the variation bound is not slack by much: beside a single
empty cell, a square of the box loses 99.99% of what $V$ allows.

`pairmin` was also compared with the least of its integrand at every knot and at random
arguments, on 180,000 argument sets with lower tilts down to $u = 0$: never above
(`out/diff/pairmin/`).

## Mutated Checkers

`programs/r1512_mutate.py` writes 29 copies of `verify.c` with one planted error each
(`programs/mutation-01.diff` to `-29.diff`): 22 in the code that is new against the
audited checker and 7 in code it shares with it.
Each copy was built in both paths and run on the six corpora
(`out/diff/mutations.json`).

| Copy | Planted error | Detected on |
| --- | --- | --- |
| M01 | `crossings`: the global width cut to a quarter | certificate, `rough`, `lattice`, `holes` |
| M02 | `crossings`: the local width without the box’s half-width | the same four |
| M03 | `crossings`: the local width without the angular motion | the same four |
| M04 | the jump looked up in the cell of the reference crossing only | certificate, `rough`, `holes` |
| M05 | the jump looked up one grid line too low | certificate, `rough`, `lattice`, `holes` |
| M06 | eight lanes: the signed reduction four times too strong | `holes` only, 8 boxes of 3,000 |
| M07 | eight lanes: the reduction applied to the opposite sign | certificate, `rough`, `lattice`, `holes` |
| M08, M09, M10 | `sharp`: the slow terms, the fast terms, the angular charge dropped | certificate, `rough`, `lattice`, `holes` |
| M11 | `prepare`: the angular charge left out of the variation in tilt | the same four |
| M12 | `prepare`: the smooth motion term dropped | `rough` (5 boxes), `holes` (1) |
| M13 | `SLACK` set to 0 | certificate, `rough`, `stripe`, `lattice` |
| M14 | `crossings`: the charge $J$ halved | certificate, `rough`, `lattice`, `holes` |
| M15 | the second coordinate’s lookup without the position radius | `holes` only, 15 and 10 boxes |
| M16, M17 | the cotangent and the tangent remainder without their curvature terms | `stripe`; M16 also on the certificate and `rough` |
| M18 | `pairmin`: the new line `:415` removed | **not detected** |
| M19 | a line end’s remainder dropped | certificate, `stripe`, `level` |
| M20 | a line end’s density-change term dropped | certificate, `rough`, `stripe` |
| M21 | grid lines beyond the rounded ends of an edge left out | `rough`, `lattice`, `holes` |
| M22 | the angle radius of a box halved | all six |
| M23 | the row primitive taken at the start of a piece of an edge | all six |
| M24 | paired bound: the lines of half the square’s width only | **not detected, and not an error** |
| M25 | paired bound: one branch of the upper end raised | certificate, `rough`, `stripe`, `level` |
| M26 | eight lanes: the eighth lane never read | `rough`, `holes` |
| M27 | the padded jump tables left unpadded | certificate, `rough`, `holes` |
| M28 | the gradient in tilt without its moment term | all six |
| M29 | `edge`: `crossings` used in the first tilt interval outside its stated range | certificate, `rough`, `lattice` |

**Twenty-seven of 29 are detected.** The two that are not:

- **M18.** No test here tells the copy from the unchanged checker: no bound differs on
  any of 22,302 boxes of four corpora, and `pairmin` agrees on 180,000 argument sets.
  By reading, the line only widens the range of candidates, and it can widen it only
  when the lower tilt of the box is 0 and its upper tilt is below about $2^{-25}$, by a
  few length integers, which moves a line primitive by a few ticks.
  So this review cannot show the line is needed, and can say it is harmless.
- **M24.** The copy sums the chords of fewer lines, and every chord left out is
  nonnegative, so its bound is still a lower bound.
  Its returned bound was never higher than the unchanged checker’s on the 13,528 boxes
  where the two differ.
  Its paired bound alone was higher in three of them, which is consistent: a term of
  that bound pairs the ends of two neighbouring lines and can be negative.
  This was a slip in the design of the mutation, not a gap in the test.

**Which detections carry over.** M19, M20, M22, M23, M24, M25 and M28 plant in the line
and gradient code the errors the reviews of #1405 and #1424 planted in its ancestors.
They are repeated here because the constants of that code changed with the mesh, and all
but M24 are detected again.
M19 is the error the review of #1405 planted as its M2 and could not detect; the striped
and constant tables detect it here, as they did in the review of #1424. The other 22
detections are of code no earlier review had.

The copies M06, M07 and M26 change only the eight-lane path; their scalar builds are the
unchanged checker.

## Sanitizers

The unchanged checker, built two more ways and run on the start columns 0, 12 and 13 in
both paths (`out/sanitize/`):

- **gcc with the address and undefined-behaviour sanitizers:** no out-of-bounds access
  and no undefined behaviour, and the counts of each column equal the complete runs’.
  The one report is of memory not freed at exit: in the scalar build the table of signed
  jump maxima, 23.5 MB allocated at `verify.c:114`, is filled and never read.
- **clang 18 with traps on unsigned overflow, unsigned shifts and implicit conversions
  as well as the signed ones:** no trap, in either path.
  This covers the `unsigned` arithmetic of the scalar path, which the driver’s flags do
  not; it does not cover the lanes of the eight-lane path, which no sanitizer sees.

## The Chain Statement

**Statement.** In every packing of 720 unit squares in the closed square of side 27
there are 27 unturned squares $T_0, \dots, T_{26}$, with $T_i$ in the strip
$[i, i + 1] \times [0, 27]$ or in the corresponding strip of the other direction, such
that $T_i$ and $T_{i+1}$ share a segment of positive length of an edge.
With 725 squares or more there is such a chain in each direction.

**The proof** is `CHAINS.md` §1 and §2. For a measure $\mu$ of total mass $M$ on the
open board, with area density and length densities on the internal integer lines, such
that every closed unit square in the open board has $\mu \ge 1$:

1. **Graphs** (`:17`). The horizontal graph has the unturned tiles with integer left
   edge as vertices and an arc from a tile of strip $i - 1$ to a tile of strip $i$ when
   they share a segment of positive length of the line $x = i$; the arc’s weight is the
   line mass of that segment.
   The vertical graph is the same with the coordinates exchanged.
2. **Lemma** (`:21–33`): $n \le M + F_x + F_y$, where $F_x$ and $F_y$ are the least
   weights of cuts between the first and the last strip.
   Given a cut in each graph, move each tile of the horizontal graph by $+\varepsilon$
   in $x$ on the source side and $-\varepsilon$ on the other, likewise in $y$ for the
   vertical graph, and any other tile that touches a wall inward by $\varepsilon$. Each
   moved tile is a closed unit square in the open board, so the measures of the moved
   tiles sum to at least $n$. As $\varepsilon \to 0$ the area parts sum to at most the
   area mass, and a point of a line is counted twice only on a shared segment whose left
   tile moved right and whose right tile moved left, which is an arc across the cut.
3. **Chain** (`:37`). If a graph has no path from its first strip to its last, the tiles
   reachable from the first strip give a cut of weight 0. With no path in either graph,
   $n \le M$. Since $719 < M < 720$, a packing of 720 has a path, and a path has one
   tile in each of the 27 strips.
4. **Both directions** (`:77–81`, `:91`). The cut between strips $i - 1$ and $i$ weighs
   at most the whole mass of the line $x = i$, since its arcs are disjoint segments of
   that line. So $F_x$ and $F_y$ are each at most the least line mass, $H/D = 4.5122$. If
   one graph had no path, $n \le M + H/D = 724.512$.

**The note’s proof is complete as written.** Four points it makes in a clause were
written out here, and none changes the statement.

1. The shifts at the walls are consistent: a tile of the first strip is on the source
   side of every cut, so its shift $+\varepsilon$ is inward, and likewise at the last
   strip; no tile touches two opposite walls, since its width is at most $\sqrt 2$; and
   the two graphs shift different coordinates, so a tile in both gets both.
2. A point of a line that is interior to one tile lies in no other closed tile, so it is
   counted once in the limit; and a tile with a segment of its boundary along $x = i$ is
   unturned with integer left edge, so it is a vertex of the graph.
3. The hypothesis of the lemma is for closed squares in the open board at every tilt,
   tilt 0 included, and the moved tiles of the graph have tilt 0. The checker decides
   positive tilt; step 4 of the argument for $s(720) = 27$ above gives tilt 0.
4. For “both directions”: the tiles left of the line $x = i$ and those right of it are a
   cut, its arcs are disjoint segments of that line, and so it weighs at most the line’s
   whole mass. The note states this through its $B_i(27)$, which is the line’s total.

**Depends on:** the coverage of the side-27 certificate (replayed here, given the
checker), its mass (verified here), and $H$ (verified here: the least line total is that
of the lines 13 and 14, 465109856748 in units of $1/(24 \cdot 2^{32})$).

**Not part of the issue’s statement, and read:** the count of pairwise disjoint chains
by Menger’s theorem and the crossing observation (`:39–57`), which give at least 53
unturned squares at 721 and 79 at 722; and the table of §3, whose 60 entries this lane’s
program and the folder’s two programs all give.
The “extension using earlier measures” to every $K \ge 27$ (`:61`) needs the covering
inequalities of #1490, #1496, #1498 and #1450 in their open-board form and is as
unreviewed as they are.

## The No-Turned-Square Statement

**Statement.** If $n$ unit squares are packed in $[0, a] \times [0, b]$ with $a$ and $b$
positive integers and $ab - n \le 2$, every square has its sides parallel to the
rectangle’s. At $ab - n = 3$ with $a, b \ge 2$ a turned square is possible.

**The proof** is `ALIGNMENT.md` §1 to §3, by induction on $a + b$.

1. **A side of 1** admits no turned square: its width in each coordinate exceeds 1.
2. **Chain** (`:21–23`). If a measure on the open rectangle with the same two kinds of
   density has mass $M < n$ and gives every closed unit square in the open rectangle at
   least 1, the lemma of `CHAINS.md` gives a chain across the rectangle.
3. **Deletion** (`:25–29`). A chain of $a$ unturned tiles
   $[i, i + 1] \times [h_i, h_i + 1]$ with $\lvert h_i - h_{i+1} \rvert < 1$ separates
   the other tiles into those above and those below; removing it and moving the upper
   ones down by 1 leaves a packing in $[0, a] \times [0, b - 1]$ with the same empty
   area and the same turned tiles.
4. **Measures.** Restricting a cover of a larger open board to the open rectangle in its
   corner is a cover of the rectangle, of mass the sum over its cells and internal lines
   (`:35`).
   - **Both sides at most 27** (`:37–43`): the side-27 certificate.
     Over the 351 sizes $2 \le a \le b \le 27$ the deficit $ab - M$ exceeds 2 except at
     $2 \times 2$, $2 \times 3$, $2 \times 4$ and $3 \times 3$; the least outside those
     is $5230119435265/2473901162496 = 2.114$, at $2 \times 5$.
   - **Any size** (`:45–67`): asa.jp’s periodic measure C9 on a square of side at least
     $\max(38, 2b + 2)$, whose restricted deficit has a closed form; outside the same
     four sizes it exceeds 2.
5. **The four small sizes** (`:71–101`). In $2 \times 2$ every tile contains the centre,
   a turned one in its interior, so two tiles cannot include a turned one.
   For the other three, a measure of constant density $29/24$ on the internal lines of
   one direction, trimmed by $1/16$ at both ends, covers and has mass below $ab - 2$.

**Verified here** (`out/facts/facts.json`, by `programs/r1512_facts.py`, and the
folder’s `rectangles.py` and `rectangle/corners.py` run here): all 351 deficits; the
closed form of the C9 deficit against the sum over cells for 435 sizes up to 30; the row
identity that makes it telescope, in every row; the three constants 314244676, 502602727
and 689174352 against $2C$, $3C$ and $4C$ with $C = 150994944$; the masses $667/192$,
$899/192$ and $667/96$ of the line cover.

**Points written out here.** The note leaves these to the reader; none changes the
statement.

1. In step 3, a tile moved down stays in the shortened rectangle: in each column it
   meets it lies above the chain tile, so above height $h_i + 1 \ge 1$.
2. In step 5, the integer lines that a square strictly inside the rectangle meets are
   internal ones, which are the lines the cover puts its mass on.
3. In step 5, the half-turn that brings a shortened chord end to the bottom keeps the
   normal form of the vertices, because a square is centrally symmetric.
4. The three sizes of step 5 are not base cases of the induction: the line cover gives a
   chain there too, and deletion leads to $2 \times 2$, to $2 \times 3$ or to a side of
   1\.

The tightest number of the proof is the line cover’s $2/(1 + \sqrt 2) > 24/29$, which
holds by $0.82843 > 0.82759$.

**Depends on.**

- **For $a, b \le 27$:** the coverage of the side-27 certificate (replayed here, given
  the checker), the 351 deficits (verified here), and the hand arguments above.
  Deletion never raises a side, so the induction stays in this range.
- **For a side of 28 or more:** asa.jp’s theorem that the C9 measure covers every closed
  unit square in the open square of every integer side from 38 up
  (`rigorous/CORE-PROOF.md` §3.2, §4, §5). That is the lower-bound half of #1450,
  registered as `T-548` at `V0/C0`; no review on `main` has read or replayed it.
  The folder says what it did itself: “the first column was rerun with integer traps and
  its 109,871,809 bound evaluations and 42,871,325 accepted boxes matched … We do not
  claim a new full replay of C9” (`rectangle/README.md:28`). This lane ran none of it.
  The rule that the measure in a corner of a large square depends only on the distance
  to the two near walls, capped at 18 (`ALIGNMENT.md:45`), was read in `CORE-PROOF.md`
  §3.2 and is what that section says.

**So the statement of the issue is in two parts of different strength**, and the issue
says where the line is (“For rectangles with a side above 27, the proof uses asa.jp’s
covering theorem”).

## The Family Statement

“$s(k^2 - 9) = k$ for every $k \ge 27$” is a conjunction, and this review examined one
term of it.

| $k$ | From | On `main` | Status there |
| --- | --- | --- | --- |
| 27 | this issue | no entry yet | reviewed here |
| 28, 29 | #1498 (de Winter) | `T-588`, `T-589` | `V0/C0` |
| 30 | #1496 (de Winter) | `T-586` | `V0/C0` |
| 31 | #1490 (de Winter) | `T-579` | `V0/C0` |
| 32 and up | #1450 (asa.jp, with a Lean 4 development) | `T-548` | `V0/C0` |

None of the five has a review on `main`, and none was reviewed here, as the brief asks.
One fact bears on two of them: the checkers of #1496 and #1498 have the core this review
read (F4), and differ from this file in seven and 36 lines of `diff`, all outside that
core. So does the checker behind `T-587`, $s(1671) = 41$. Whether the reading and the
tests here are used for them is an owner question.

## Findings

Nothing found blocks the claim.
The status of each finding is in its heading; file and line are at the pin.

**F1. The complete runs reproduce (replayed here).** Two runs of the unmodified driver,
one per arithmetic path, 274,908,440 and 293,439,574 bounds, no open box, every count
equal to the reporter’s logs.

**F2. The files are the stated ones (verified here).** 46 digests; `SHA256SUMS` 45 of
45; the pin is the head of the repository.

**F3. The mass is below 720 and gives nine deletions (verified here).**
$M = 445301986169899/618475290624$,
$720 - M = 223079381/618475290624 = 3.607 \cdot 10^{-4}$, by the 1424 packet’s program,
the C loader and `replay.py --mass-only`.

**F4. The checker is not an audited checker (verified by `diff` and by definition; the
main limit).** 547 lines of `diff` separate it from asa.jp’s audited `verify_exact.c`;
`crossings`, `sharp` and the jump tables are in no checker this project has read; the
core is shared byte for byte with the unreviewed checkers of #1496 and #1498.

**F5. No defect found in the checker (verified by reading).** The list is under
[The Audit, by Reading](#the-audit-by-reading).

**F6. The rounding allowance (verified by reading; the sum recomputed; measured here).**
`CHECK24.md:40–44` allows 2,048 ticks, 262,144 and 4,096 more, 4,096, 8,192 and 512,
which is 281,088 in all, against a subtraction of 1,048,576. The derivations were read
and not made again.
Measured: 13 ticks at worst between a returned bound plus `SLACK` and
an exact value, and 17 ticks between the area value and the exact area part at a point.

**F7. The checker’s bounds are below exact values (verified here).** 28,302 boxes,
176,714 exact squares, six tables, both paths, no violation.

**F8. Planted errors are detected, 27 of 29 (verified here).** M18 changes nothing
measurable and is harmless by reading; M24 is not an error.
Two of the 27, M06 and M15, were found only by a corpus added after the first tally
(boxes beside a single empty cell), and by 8 and 15 boxes of 3,000.

**F9. Damaged tables are refused (verified here).** Nine damaged tables reach the
search: the eight that exact scans show are not covers all have open boxes, down to a
defect of $1.45 \cdot 10^{-6}$ that no upright square shows, and the one that still
scans as a cover is accepted.
Eleven damaged files are refused on reading.

**F10. No sanitizer finding that bears on a bound (verified here).** Three start columns
in both paths under the address and undefined-behaviour sanitizers, and under traps on
unsigned overflow: no invalid access, no trap, the complete runs’ counts.
One table is not freed in the scalar build (`verify.c:114`), which matters to nothing.

**F11. Outside the checker nothing contradicts coverage (verified here).** Every upright
square, the small-tilt limit at every start of the mesh and 10,896 exact squares are at
least 1; the least limit is $1 + 7.54 \cdot 10^{-7}$ at (6, 6). The folder’s exact
clipper, read and run here, compares the checker’s bound with the exact mass at 777
poses and passes with the folder’s own numbers.

**F12. The chain statement (proved by reading, given coverage).** The note’s proof is
complete; four points were written out here.
It depends on the side-27 certificate alone.

**F13. The no-turned-square statement (proved by reading, given coverage; in two
parts).** Four points were written out here.
For both sides at most 27 it depends on the side-27 certificate alone; for a longer side
on the unreviewed covering theorem of #1450.

**F14. The computed facts of the two notes hold (verified here).** `r1512_facts.py`
recomputes them from the two tables with no code of the source: the cut ceiling $H$, the
60 entries of the chain table, the 351 restricted deficits and the four exceptions, the
table of largest remaining rectangles for one to nine empty units, the C9 constants and
the line-cover masses.
The folder’s `contacts.py`, `strip_check.py`, `rectangles.py` and `rectangle/corners.py`
give their logged output here.

**F15. The family statement is established here at $k = 27$ only (verified against the
record).** The five other pieces are at `V0/C0`.

**F16. The folder proves more than the issue claims (read; not claims of the issue).**
`ALIGNMENT.md` Theorem 2 (at most 33 turned squares at three empty units and 106 at
four, in any rectangle) uses both measures and so depends on #1450. Theorem 3 (at one
empty unit the packing is a grid but for one row of sliding squares) and the grid counts
of `:129` use Theorem 1 only; both were read and no error was found.
`LONG.md` (at most 443,963 turned squares at up to nine empty units in any rectangle)
was read once and not verified step by step.

**F17. Small things in the source (verified by reading or here; notes, none affects the
claim).**

- `verify.c:615` refuses every table whose deficit is not in $(9, 10]$ with the message
  `insufficient deficit`, a lighter table included: a copy of the certificate with one
  line emptied, deficit 29.58, gets that message (`out/controls/`). A stronger
  certificate would be refused by this checker.
- `verify.c:362` refuses a box only when its position radius reaches one cell.
  The premises $h_x, h_y \le 1/2$ and $h_\theta \le 1/64$ of `AllTilts.md:7` and
  `CHECK24.md:38` hold for every box of the search because the start boxes are that size
  (`:625`), and are asserted nowhere near their use.
- `verify.c:154–162` and `:236–252`: `unsigned` arithmetic, which wraps without a trap
  under the driver’s flags.
  The ranges were checked by hand here, and no wrap occurred on the start columns 0, 12
  and 13 under a build that traps them (F10).
- `verify.c:164–232`: the lanes of the eight-lane path are 64-bit integers in AVX-512
  registers, outside every trap.
  `Arithmetic.md:57–62` argues their ranges; this review read that and did not prove it.
  The scalar run does not use this code.
- `verify.c:630–638`: the program reports each failing start box and stops only after
  the whole range of columns, and a failing start box is searched until one of its boxes
  is narrower than $2^{14}$. So a damaged table can take much longer to refuse than the
  certificate takes to pass: one of the damaged tables here was still in its column
  after 900 CPU-seconds, with 17 start boxes reported.
- The certificate’s cell densities are zero on the corner cells $[0, 1/2)^2$: two of the
  damaged tables this lane first built, which empty part of that corner, were the
  certificate byte for byte.

**F18. This lane’s own slips, none of which changes a result.** M24 (above).
The `lattice` table was built to expose M15 and did not; the boxes beside an empty cell
did. A first `level` table had mass above 64 and the loader stopped the test process; it
was rebuilt lighter.
A damaged table with a block across the midline cannot be written by the 1424 planter
and was replaced by one beside it.
The corpus’s boxes around a chord end were at first wider in tilt than any box of the
search, where the notes’ premises fail; they were capped at the search’s width before
any result was read.

**F19. Disclosure.** Reviewer: Claude.
The reporter’s work: GPT-6.3 Astra, by the issue.
The reporter’s second check: Claude Opus 5.6, by the issue and `README.md:46–50`, and
the commit at the pin names it as co-author; this review used none of its output and
compared with `replay.log` and `scalar.log`, not `repeat.log`. asa.jp’s method and
checker: made with Claude Opus 5.6, by the review of #1399. The audit of asa.jp’s
checker that this review builds on: Claude.
So the new area estimate was written by one family and has now been read once by
another, and the line bounds were written and audited within one family.

## What Second-Method Evidence Would Look Like

Both complete runs are one program’s bound functions.
In order of what each would add:

1. **A complete run by a checker with another area estimate.** asa.jp’s audited
   `verify_exact.c` at mesh 24 is the nearest; the review of #1424 priced the same idea
   for its sides and found the audited estimate about five times looser in the median,
   so the search would be deeper.
   One start column would price it here.
2. **A second derivation of the crossing estimates and the signed refinement** by a
   reviewer of another system or a human.
   It costs no computing and addresses F4 directly.
3. **Coverage inside Lean,** as asa.jp did for the periodic measures; the folder says it
   has none (`README.md:44`).
4. **A checker written from the mathematics alone.** The least excess is
   $7.5 \cdot 10^{-7}$ and the line part is discontinuous at tilt 0, so its boxes near
   the integer lines must be very small.

A third run of the same program would add little: the reporter’s two, the reporter’s
second check and the two here agree to the last count.

## Questions for the Reporter

1. `verify.c:615`: would `c < 9` serve, as the checker of #1496 has it, so that a
   lighter table is not refused as too heavy?
2. Would a static or run-time assertion of $h_x, h_y \le 1/2$ cell and of the tilt
   radius in `prepare` keep a later change of the start boxes from outrunning the notes?
3. The eight-lane path has no overflow trap.
   Would a debug build that repeats each lane’s arithmetic in 128 bits on one start
   column belong in `tests.py`?
4. `README.md:48` describes a floating-point search of 33 million positions by a
   separately written program.
   Is that program published?
5. `CHAINS.md:61` extends the chain statement to every $K \ge 27$ “if the stated
   open-board covering inequalities in the earlier work hold”.
   Do the measures of #1490, #1496 and #1498 all have zero mass on the walls, as the
   lemma needs?

## Open Questions for the Owner

This review decides none of these.

1. **The evidence class and the rung for $s(720) = 27$.** As facts: a complete replay of
   the reporter’s program in two arithmetic paths with every count equal; an audit by
   reading with no defect; 27 of 29 planted errors detected; no second implementation
   and no formal proof (F4, F5, F8). Against #1416 and #1405, which rest on the audited
   checker, this claim rests on a checker whose area estimate has had one reading.
   Against #1424 the position is the same in kind: a new area estimate, read once, with
   tests. Whether that is `C2` or `C3`, and at what `V`, is the owner’s.
2. **Credit and order.** The issue credits asa.jp for the method and the original
   checker, and says GPT-6.3 Astra did the work under de Winter’s direction; the checker
   carries asa.jp’s MIT notice; `Changes.md:11` adds that the work builds on the mesh-24
   adaptation of #1496 and #1498, which are de Winter’s. The family $k^2 - 9$ was filled
   in the order #1450 ($k \ge 32$), #1490 (31), #1496 (30), #1498 (28 and 29), #1512
   (27). How the entry reads is the owner’s.
3. **Registration of the two structural statements.** They are theorems about every
   packing, not values of $s(n)$. As facts: the chain statement at side 27 depends only
   on the certificate reviewed here; the no-turned-square statement splits at side 27,
   and its unbounded part depends on `T-548` at `V0/C0`. Whether either is registered,
   as what kind of entry, whether the second is registered in two parts, and whether the
   stronger statements of the folder (F16) are registered at all, since the issue does
   not claim them, are the owner’s.
4. **Whether a review of #1450 is wanted next.** It would settle the second part of the
   rectangle statement and the largest piece of the family statement at once.
   Its checker is asa.jp’s, nearer the audited one than this one is: the copy in this
   folder differs from the audited file in 43 lines of `diff`, against 547 here.
   The folder calls a fresh run of it “computationally expensive” and reran one start
   column of nineteen.
5. **Whether this audit serves #1496 and #1498.** Their checkers have this review’s core
   byte for byte and differ outside it by seven and 36 lines of `diff`. A review of
   either would need its table, its complete run and those lines, and could cite the
   reading and the tests here.
6. **Whether a second-method run or a second reader is wanted** (the section above).
7. **Whether the reporter is sent this review and the five questions.**

## What Was Not Checked

- The soundness of the checker beyond reading and the tests described.
  The tests sample: at most eleven points of a box.
- The rounding allowances of `CHECK24.md` one by one, and the lane ranges of
  `Arithmetic.md`.
- asa.jp’s `CORE-PROOF.md` §4 and §5 as mathematics, beyond what the code needs.
- Everything about C9 except the arithmetic on its table: its coverage, its checker, its
  log and its Lean development.
- The measures and checkers of #1490, #1496, #1498 and #1450.
- `LONG.md` step by step; `Side-27.pdf` beyond a reading; `Replay-Windows.cmd`.
- `repeat.log` and `clean.log`, the reporter’s timings, and how the table was found.
- No other compiler than gcc 13.3.0 for the runs, and no other machine.

## What I Ran

Linux x86-64 with AVX-512, 4 cores shared with three other lanes, one core used for
every long run; gcc 13.3.0, and clang 18.1.3 for one sanitizer build; the lane’s Python
3.14.7 with `-I`; the source’s programs under the system’s Python 3.13 with `-IB`, an
empty environment and no network interface.

| What | CPU |
| --- | --- |
| The two complete runs of the unmodified driver | 650 s and 780 s |
| The table without the checker: shape, every upright square, the limits, 10,896 exact squares | 110 s |
| The folder’s short programs, this lane’s recomputation of the notes’ numbers, the builds | 120 s |
| Six corpora of exact values, 176,714 squares in rational arithmetic | 1,895 s |
| The unchanged checker and 29 copies in two paths on six corpora; the comparisons between copies; `pairmin` | 400 s |
| Damaged tables: twelve runs of the search, eleven refusals on reading, the exact scans | 2,470 s |
| Sanitizer builds on three start columns | 635 s |
| **In all** | **about 7,100 s, which is 2.0 CPU-hours** |

The lane’s limit was 15 CPU-hours.
Commands are in the packet’s README under “To Repeat”.

## Comparison With Earlier Reviews

No earlier review of this issue exists.
The reviews of #1405 and its addendum, #1416 and #1424 were read before the plan was
frozen.

- **Against the review of #1405,** which audited asa.jp’s checker: 43 definitions of
  that audit are here unchanged and about a dozen changed in a constant only, and this
  review relies on it for them.
  Its planted error that its own test could not detect, a line end’s remainder dropped,
  is M19 here and is detected on three corpora.
- **Against the review of #1416,** which read de Winter’s first crossing estimate and
  reported it apart: the estimate here is a later and different one (F4), and that
  reading does not cover it.
- **Against the review of #1424,** which audited a generalization of that first
  estimate: this review reuses its exact evaluator, its table program, its planter and
  the design of its differential test, and adds what this checker needed: a shim for a
  one-file checker with two arithmetic paths, boxes of the first tilt interval, boxes
  whose edges cross six grid lines or more, a corpus of boxes beside a single empty
  cell, and 22 mutations of code that review did not have.
  That review’s one undetected error was a padding of crossing times worth 5 ticks; the
  undetected M18 here is of the same kind.
- **New in kind:** two statements about every packing, proved by hand from a covering
  measure, which no earlier review of this method had to read.

## Relation to the Import

After the findings were frozen the lane read what `main` had recorded in the meantime:
the intake’s triage of this issue (`result-requests.yaml`, bead `think-scef`). It holds
the issue as four results, all with triage pending and none registered: the exact value,
the family, the chain statement and the no-turned-square statement.
It says of itself that nothing was built or run and no file of the proof was read
against its claim, and it names this lane for the review.
Nothing in it conflicts with what is found here.
It records two facts this review had not used: the largest lower bound `main` holds at
720 is $s(720) \ge 26.96$ (`T-550`, at `V0/C0`), so the claim closes a gap of 0.04; and
the commit at the pin carries a co-author trailer naming Claude Opus 5.6, which this
lane then confirmed in its clone (F19). Its questions for the owner are the second and
third of the owner questions above, and one more that is the import’s: whether
$s(720) = 27$ is registered at `V0/C0` before a review returns.

This lane wrote no evidence entry, registered no program in `verifiers.yaml` and edited
no record: under the intake’s rule for review lanes, those are the import’s. What the
import can take from here: the two replay commands and their receipts (`out/run/`); the
digest of the one file that decides, `verify.c`, whose relation to the producer’s code
is `same-implementation`; the dependency of each structural statement (F12, F13); and
the programs of this packet, none of which decides the bound.
[The packet’s README](../../../packing/resources/web/de-winter-1512-review-2026-12-30/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-jxhi`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
