# De Winter’s Claim That More Than 5½ Units Stay Empty for $k = 7$ to $31$, With 26 Lower Bounds (#1513): Stage 4 Review With a Reading of the Area Checker and a Replay of Every Table

**Date:** 2026-12-30 UTC. **Subject:** issue
[#1513](https://github.com/jlevy/squares/issues/1513) (“A square of side up to √(k² +
6.5) holds at most k² unit squares, for k = 7 to 31”), filed 2026-12-30T08:33:39Z by
Joost de Winter (`JoostdeWinter`), open, with no comment and no label when read.
Its credit line says the proof builds on his earlier tables and on Hakan Karakuş’s work
in #1494, that a GPT system of OpenAI did the work under his direction, and that a
Claude system of Anthropic repeated the check of the 21 new tables, rebuilt the
deductions with separate code and tested the tables with another program.
The issue names both models; its text as read is in the packet.

**The material is public and was read.** Everything the claim uses is in one folder of
`JoostdeWinter/square-packing`.

| Pinned object | Identity |
| --- | --- |
| The source | [JoostdeWinter/square-packing@7577cdc9](https://github.com/JoostdeWinter/square-packing/tree/7577cdc91669bc8c8fbb7403019f7b5c915b40e2/five_and_a_half_dec30), commit `7577cdc91669bc8c8fbb7403019f7b5c915b40e2` of 30 December 2026, tree `6cf4b53e8fea5d8644fbd894a07c9e71f230916b`; folder `five_and_a_half_dec30`, tree `be715ce5113b6b00400a86c8376f0f52841c2c94`, 288 files, 4,781,096 bytes |
| Its manifest | `SHA256SUMS` SHA-256 `d598cb93d3a68bab2a862438675036b7b09f5fe1c86e612f66e73513a07eb834`, 287 lines, every one of which holds |
| The proof text and drivers | `PROOF.md` `47cfef5c…1837`, `check.py` `74d7f84e…9c66`, `proofcheck.py` `dd213118…e292`, `capacity.py` `17a84787…fdbe`, `ledger.py` `29b069c4…88bb`, `tests.py` `4e31c5ce…63d2` |
| The area checker | `engine/accelerated/check.cpp` `9add48aa…8ef3` (130 lines), `engine/smallhigh/speedup/split.cpp` `d07aa146…f7c7` (569), `engine/accelerated/spatial.h` `77a1acc8…5fde` (196), `engine/accelerated/group.h` `c00934c1…ddd1` (305), `engine/ref/upstream/geometry.py` `2614cee4…6f7c` (86) |
| The periodic checker | `engine/periodic/src/check.cpp` `d1b8e41f…0302` (485 lines), `engine/periodic/verify.py` `08ad278a…0358` (133) |
| The 21 new tables | 11 area tables and 10 periodic tables, named in `update-files.csv`; their SHA-256 are in the packet’s `out/identity.txt` |
| The checkers’ ancestors | The same repository at `9547af042c557afe7f5e7bd24967bef62097a892` (`lower_bounds_dec16`, #1290), `d195a28736859a7d4ecf3ee71029f51f2d2808e1` (`lower_bounds_dec26_walls`, #1461) and `c94cd7679ba1e71d93152e3f64fc8ed097516d4b` (`five_units_dec29`, #1501) |

**Reviewed at:** `main` at `dd9a1b1275` (the merge of #1514). The plan and the controls
were frozen against `main` at `57f524a7e9`; the comparison with the record was run there
and again after the merge, with the same output.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1513` (bead `think-o5i2`). The issue says a GPT
system did the reporter’s work, which is another system family, and that a Claude system
repeated his check, which is this reviewer’s family: the reporter’s second check and
this review are not independent in that respect.
The lane froze its plan and controls (`aff079c0cc`) after reading the source and before
running any program of it or of its own, and froze its findings before this document was
finished. Programs, digests and receipts are in
[`packing/resources/web/de-winter-1513-review-2026-12-30/`](../../../packing/resources/web/de-winter-1513-review-2026-12-30/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit, order
or novelty.

## Verdict

**Every table the folder’s proof uses was replayed here with the reporter’s program, and
all of them pass with his counts.** That is the 21 new tables by the command the issue
gives, the 11 area tables of #1501 that the folder carries, and the 60 periodic tables
of #1461 that the proof uses: 92 tables, each in a fresh copy of the folder with an
empty environment, no network and GCC’s integer traps.
Every count the runs print equals the count in the folder’s logs.
The totals of all 94 tables in the folder, the 1,080 rows of `prices.csv`, the 950 rows
of `family.csv`, the 26 rows of `improvements.csv` and the twelve rows of Theorem 1 were
recomputed here in exact arithmetic by a program that imports nothing of the source, and
all agree.

**The capacity statement, $P(L) = k^2$ for $k \le L \le \sqrt{k^2 + 13/2}$, needs
nothing that is unverified on `main` except the area checker.** For $8 \le k \le 20$ it
follows from lower bounds `main` already holds at `V3`, as the issue says.
For $k = 7$ and $21 \le k \le 31$ it rests on one area table each, four of them new and
eight from #1501, and on no earlier numerical result.

**The empty-area statement for rows 21 to 31 is conditional.** For $7 \le k \le 20$ it
holds on verified results alone, apart from the one new table at 50. In each of rows 21
to 31 most counts rest on de Winter’s periodic tables of #1461 (`T-550`, `V0`/`C0`), and
16 counts in seven rows rest on Karakuş’s tapered interpolation of #1494 (`T-585`,
`V0`/`C0`), whose theorem the proof takes as a premise and this review did not read.
`PROOF.md` says as much in its last paragraph.
Replaying the tables here moves what the #1461 counts rest on from a report to the
periodic checker; it does not touch the #1494 premise.

**All 26 lower bounds follow from their tables and all 26 are above what `main`
registers at their counts**, by 0.0014 to 0.0124, the gains the reporter states.
Eleven are strict and come from area tables; fifteen are weak and come from ten periodic
tables extended by 1 to 10 whole periods.

**What every one of these rests on is the soundness of two checkers that no review on
`main` has audited.** The area checker is the one #1290 and #1501 used, with one
constant changed. This review read it in full, found no defect, tested its clipping and
enclosure functions against exact geometry on 4,000 random cases with no violation, and
planted seven errors in it, of which four were detected, one was stopped by the
checker’s own test and two are invisible to every test built here.
The periodic checker is new in this folder: its curvature bound was rewritten in integer
arithmetic on 29 December.
This review read it once and did not re-derive its estimates.
No second method decided the coverage of any table.
A search for a unit square of mass below one, in exact arithmetic on 576 squares after
738,047 trial positions, found none; the lowest mass was $1 + 2.6 \cdot 10^{-5}$.

No blocking or major finding is raised.
The findings are three minor ones and five notes, in [Findings](#findings).

## Claims by Status

Four classes are used: **proved** (a hand argument, read here and found complete),
**verified here** (computed by this lane’s own programs in exact arithmetic),
**replayed** (decided by the reporter’s program, run here unmodified), and **stated, not
checked**.

| Claim | Status |
| --- | --- |
| The folder is the pinned one and its manifest holds | Verified here |
| Each of the 22 area tables is a non-negative density on its board with total below $n$, by $1.0 \cdot 10^{-6}$ to $1.05 \cdot 10^{-6}$ | Verified here |
| Each of the 10 new and 62 earlier periodic tables is a non-negative measure that repeats with period one inside depth $c$; its masses $C$, $S$, $P$ are those of `prices.csv` | Verified here |
| A board with $j$ inserted periods has total $C + 2jS + j^2 P$ | Proved, and verified here by building the 15 extended boards that the 26 bounds use |
| Every unit square in an area table’s board holds mass at least one | Replayed, for all 22 tables; the checker read in full; not decided by a second method |
| Every unit square in a periodic table’s base board holds weight at least $T$ | Replayed, for the 10 new tables and 60 of the 62 earlier ones; the checker read once |
| A table with total below $n$ gives $s(n) > L$ (area) or $s(n) \ge L$ (periodic), and the border step moves a bound one row down | Proved |
| The 26 bounds of `improvements.csv`, from their tables | Verified here given coverage; coverage replayed |
| Each of the 26 exceeds the largest lower bound `main` registers at its count | Verified here |
| Theorem 1 for $8 \le k \le 20$ | Verified here from entries at `V3` on `main` |
| Theorem 1 for $k = 7$, 21, 26, 31 | Verified here given coverage of four new area tables; coverage replayed |
| Theorem 1 for $k = 22$ to 25 and 27 to 30 | Verified here given coverage of eight area tables of #1501 (`T-592`, `V0`/`C0`); coverage replayed |
| Theorem 2 for $8 \le k \le 20$ | Verified here from entries at `V3` on `main` |
| Theorem 2 for $k = 7$ | Verified here from entries at `V3` and, at 50, the new table; its coverage replayed |
| Theorem 2 for $21 \le k \le 31$ | Arithmetic verified here; conditional on `T-550`’s tables (replayed), `T-592`’s tables (replayed) and `T-585`’s theorem (stated, not checked) |
| The tapered interpolation theorem of #1494 | Stated, not checked |
| The proof of $s(731) > 27.145$ of #1344 | On `main` as `T-454`, `V3`/`C3`; its geometry not replayed here |

## Cost

The lane used 1.2 CPU-hours of its 15, on one machine shared with three other lanes.
The reporter’s update mode, the check the issue names, took 23 minutes of wall time on
two threads and 29 CPU-minutes.
The table of every run is in [What I Ran](#what-i-ran).
The review adds 12 programs and 29 receipts under `packing/resources/web/` and this
document, and no test, check or record to any validation tier.

## Scope and Order of Work

The lane read the issue and the folder first, as data, and ran nothing.
It read `PROOF.md`, the drivers `check.py`, `proofcheck.py`, `capacity.py`, `ledger.py`
and `tests.py`, every line of the area checker as compiled and the periodic checker
once, then froze a plan that says what must hold (B1 to B9) and which controls would run
(E0 to E3). The plan states that it is not blind to the source.
Only after that commit did it write and run its programs, in this order: the table
arithmetic, the comparison with the record, the reporter’s check, the search for a light
square, the clip test, the damaged tables and the mutated checkers.

Three things departed from the frozen plan, and the packet’s README lists them.
The control on the pass threshold (E2e) was redesigned, because the checker holds its
threshold in three places with two units; the mutation now inflates the credited mass at
its two sources. Two mutations were added to the clip test after the first run showed
that one planned mutation could not be seen.
The lane also replayed the tables of #1501 and #1461 that the folder carries, which the
plan did not promise.

On `main` it read the request records of #1434 and #1501, the entries `T-591` and
`T-592`, the triage packet of #1501 and the form of the review of #1424. It did not read
draft pull request 1509, another lane’s review of #1434’s 457 lower bounds, and it did
not replay `lower_bounds_dec16`. The triage record of this issue reached `main` with
#1514 while the lane was running; the lane read it after its own comparison had run, and
the two agree (see
[The Claim Against the Record](#the-claim-against-the-record-on-main)).

## What the Issue Claims

Write $P(L)$ for the most unit squares that fit in a square of side $L$, and $s(n)$ for
the least side that holds $n$.

- **A, capacity** (`PROOF.md`, Theorem 1). For every integer $7 \le k \le 31$,
  $P(L) = k^2$ for $k \le L \le \sqrt{k^2 + 13/2}$. This is $s(k^2 + 1)^2 > k^2 + 13/2$.
- **B, empty area** (Theorem 2). For $7 \le k \le 31$ and $k \le L < k + 1$, if
  $n > k^2$ unit squares fit at side $L$ then $L^2 - n > 11/2$. This is: for each of the
  950 nonsquares $n$ from 50 to 1,023, $s(n) = \lceil \sqrt n \rceil$ or
  $s(n)^2 > n + 11/2$. A is the case $n = k^2 + 1$ of B.
- **C, bounds.** 21 new weight tables raise the reported lower bound on $s(n)$ at 26
  counts.

The issue says B was already known for $8 \le k \le 20$ and is new for $k = 7$ and
$21 \le k \le 31$.

## The Claim Against the Record on `main`

`r1513_register.py` reads the record as the triage of #1501 read it, with `T-591` and
`T-592` now counted in, and closes it under monotonicity (`G-006`) and the border step
(`G-007`) in two lanes: the **verified lane**, which keeps only bounds whose entries all
stand at `V3`, and the **registered lane**, which keeps every entry.

**“For $k$ from 8 to 20 this already followed” is right, and on verified results.** In
the verified lane every one of the 364 nonsquares of rows 8 to 20 already has
$s(n) = k + 1$ or $s(n)^2 > n + 11/2$, and so does every count of row 7 except 50. The
entries are the case records’ verified bounds for $n < 325$, which the replay of #1325
(`T-440`) raised; `T-454` (#1344) from 325 up; and exact values such as `T-426` and
`T-439`. `out/register.json` names the entry at every count.

**Rows 21 to 31 are another matter.** In the verified lane only 96 of their 572 counts
are settled: the last eight of each row, where $s(n) = k + 1$, by `T-442`, `T-540`,
`T-541`, `T-542` and the floor `T-180`; 832, 891, 952 and 1,015 by `T-543`; and 455,
628, 678 and 731 by `T-454`. In the registered lane all but 27 are settled, and the 27
are the 24 counts of `update-counts.csv`, which the new tables supply, and 1002, 1008
and 1013.

| What the proof cites | Counts | Where it stands on `main` |
| --- | ---: | --- |
| #1325 and #1344, the bound $s(n)^2 > n + 49/8$ and individual bounds | 296 | `T-440` and `T-454`, both `V3`/`C3`; reviewed |
| Six deletions (#1290) and $s(190) = 14$; $s(59) = 8$; $s(75) = 9$ | 83 | `T-425`, `T-426`, `T-427`; the case record of 59; `T-424`; all `V3`/`C3` |
| #1399, #1405, #1416, the last eight counts of rows 21 to 31 | 88 | `T-540`, `T-542`, `T-541`, all `V3`/`C2` |
| Periodic tables of #1461, extended by whole periods | 417 up to 1,000 | `T-550`, `V0`/`C0`, no review; its 673 values are registered, its tables are not replayed on `main` |
| The same tables extended by 15 periods | 15 from 1,001 to 1,015 | Beyond `T-550`’s scope; no entry. Twelve of the 15 counts are settled by other registered entries (`T-585` at eleven, and 1,015 by `T-543` at `V3`), and 1002, 1008 and 1013 by none |
| #1494, tapered interpolation on six of those tables | 16 | `T-585`, `V0`/`C0`, no review |
| Area tables of #1501 | 11 | `T-592`, `V0`/`C0`, no review; its validation is bead `think-cq12`, another session’s |
| New tables of this issue | 24 | Not registered |

The 16 counts that rest on #1494 are 443, 445, 580, 680, 682, 686, 791, 792, 846, 847,
908, 909, 968, 971, 973 and 974, in rows 21, 24, 26, 28, 29, 30 and 31.

The triage record of this issue (`think-ss8o`, merged with #1514) reports the same 27
open counts and the same 26 comparisons from a separate program.
`family.csv` also cites six sides above 1,000 that exceed the record, at 1001, 1002,
1007, 1008, 1012 and 1013. The issue does not claim them as bounds, and the triage
record carries them as a question on the import of #1501.

## Material and Identity

The clone resolves the commit; the working tree equals it; all 287 lines of `SHA256SUMS`
hold and the only file they omit is `SHA256SUMS` itself.

**The area checker is #1290’s with one constant changed.** Against #1501’s folder, which
the triage of #1501 found byte-identical to #1290’s, four files differ by one line each:
the bound on the direction denominator $E$ goes from $10^{13}$ to $2 \cdot 10^{14}$ in
`engine/accelerated/check.cpp` line 82, `engine/smallhigh/speedup/split.cpp` line 541,
`engine/ref/quick.cpp` line 490 and `engine/ref/upstream/geometry.py` line 53.
`spatial.h` and `group.h` are identical.
The wider bound is what lets the table at side 7.45 use ten levels of angular
refinement. It is safe: $C$, $H$ and $E$ enter `split.cpp` at lines 96 to 99, 323 to 336
and 548, and `check.cpp` at line 16, and every product there is formed in 128 bits, the
largest about $2 \cdot 10^{30}$.

**The periodic checker is not #1461’s.** `engine/periodic/src/check.cpp` differs from
#1461’s by 129 lines added and 45 removed, and from #1501’s by the same change: the
curvature allowance, which was a floating-point estimate, is now directed integer
arithmetic (`engine/periodic/INTEGER.md`). `verify.py` is unchanged.

The 62 files under `historical/` are byte-identical to files of #1461’s folder, and the
11 area tables of #1501 to that issue’s. The drivers differ from #1501’s by a few lines
each; `proofcheck.py` gains the header case $n = 50$, $L = 149/20$ and the depth
schedule for that table.

## What a Table Proves

### An Area Table

A file gives a side $L = V/10^9$, knots $0 = z_0 < \dots < z_N = V$ mirrored about the
middle with every width at most one, and non-negative integer densities in units of
$10^{-10}$, stored once for each orbit of a cell under the eight symmetries of the
square. It defines a piecewise constant density $\rho \ge 0$ on $[0, L]^2$ with exact
total $M$.

The checker’s claim is: **every unit square contained in the board, at every centre and
angle, has $\int \rho \ge 1$.** With $M < n$ this gives $s(n) > L$.

How it decides, as read:

- **Reductions.** The table is symmetric, so the centre is taken in the lower left
  quadrant and the angle in $[0, \pi/4]$. A square centred there lies within
  $\sqrt 2 / 2 < 3/4$ of its centre, so below side 22 one window of cells is enough, and
  from side 22 four windows $[0, 9]$ or $[7, 17]$ in each coordinate cover centres up to
  8 and from 8 to $L/2 < 16$ (`proofcheck.py` lines 53 to 72, 93 to 107).
- **Angles.** $t = \tan(\theta/2)$ is cut into 84 bins of width $1/200$ that cover
  $[0, \sqrt 2 - 1]$, and each bin into thirds, repeatedly (`geometry.py` lines 37 to
  59). A bin $(a, b)$ has the exact direction $(b^2 - a^2, 2ab)/(b^2 + a^2)$.
- **One shape for a whole bin.** Every unit square of a bin, centred at a point,
  contains the octagon $\lvert u \rvert + \varepsilon \lvert v \rvert \le 1/2$,
  $\lvert v \rvert + \varepsilon \lvert u \rvert \le 1/2$ in the bin’s central
  coordinates, where $\varepsilon$ is at least the bin’s half-width in $\theta$.
- **Mass of a cell.** The mass a cell contributes is bounded below by its density times
  the area of the cell inside the octagon (`green_clip`, `short_clip`), and a cell is
  credited whole only when `enclosed` certifies it lies in the octagon for every centre
  of a box.
- **A box of centres.** The square root of the area of a convex body inside a translated
  convex body is concave in the translation, so the mass over a triangle of centres is
  bounded below from its values at the corners (`bound`, called in `spatial.h` lines 136
  to 140). A box passes when both triangles of one of its two diagonals reach the
  threshold. Otherwise it is split, in centre or in angle.
- **Pass.** Every leaf must reach $2^{48}$, the unit of mass.
  A root the checker cannot decide ends with exit code 1; the driver then tries the next
  angular depth of its schedule and at the end of it stops with “unresolved root”
  (`proofcheck.py` lines 131 to 143). It requires `PASS`, a least bound of at least
  $2^{48}$ and all 84 or 336 roots (lines 109 to 116, 151).

**Arithmetic.** Everything that decides is integer.
Lengths are in $2^{-30}$, masses in $2^{-48}$, densities in $2^{-32}$, the octagon’s
$\varepsilon$ in $10^{-7}$. The rounding always loses mass: the driver rounds each
cell’s rectangle inward for clipping and outward for enclosure, and rounds its density
and mass down (`geometry.py` lines 22 to 34); the octagon’s vertices are moved inward by
two lattice units and each is tested against the exact half-planes (`split.cpp` lines 89
to 109); Green’s integral rounds positive terms down and negative terms away from zero
(lines 141 to 159); `short_clip` gives up $4G$ on each supporting plane for the rounding
of its coefficients (lines 193 to 195); `area_mass` rounds down.
Floating point appears only in heuristics that choose where to split.

**Input validation.** `proofcheck.area_table` (lines 25 to 73) checks the scales, the
ranges of $n$ and $L$, the knot count, order, widths and reflection, the density count
and sign, the total twice, by two different sums, and $0 < M < n$. The C++ reader checks
coordinate ranges, that inner rectangles lie in outer ones, positive densities, bounds
that keep every product below $2^{126}$, the exact norm $C^2 + H^2 = E^2$ of each
direction and index ranges of the angle tree.

**What the C++ takes on trust from the Python driver:** that the grid is the table’s,
that cells are at most one unit wide, that the windows are the right ones, and that the
children of an angle bin cover it.
The last is shown by control E2f: the checker accepted a tree with 63 of 364 bins.
The cover of the angles therefore rests on 23 lines of `geometry.py`, which were read
and are right: the three children $(3a - 1, 3a, 3a + 1)$ over $3b$ tile their parent
exactly, and a child is dropped only when it lies wholly outside $[0, \sqrt 2 - 1]$.

### A Periodic Table

A file gives a side, a threshold $T$, knots, cell densities in units of $2^{-24}$ and
densities along horizontal lines at listed heights; the same lines are used vertically.
The checker’s claim is: **every closed unit square in the board holds weight at least
$T$.** With total $C < nT$ this gives the weak bound $s(n) \ge L$, because line weight
on a shared edge would be counted twice in a packing that only just fits; the proof
dilates a packing of a smaller square so that the closed tiles are disjoint.

If the board has side at least $2c + 1 + \sqrt 2$ and its knots, densities and lines
repeat with period one between depth $c$ and $L - c$ in both coordinates, then $j$
periods can be inserted in each coordinate.
The longer board has total $C + 2jS + j^2 P$, and every unit square in it sees what some
unit square of the base board sees.
`verify.py` checks the repetition exactly (`repeats`, from line 43) and computes $C$,
$S$, $P$ (`totals`, from line 75).

The checker works in integers: lengths in $10^{-9}$, slopes in $2^{-24}$, weights in
$10^{-18}$. It covers centres and slopes by boxes, bounds the weight at box corners by
walking the square’s edges through the cells, and interpolates with a debit for
curvature. It refuses a region it cannot decide.
This review read the 485 lines once, checked the structure, the input reader, the pass
logic and the integer rewrite against `INTEGER.md`, and did not re-derive the chord and
second-derivative estimates of `engine/periodic/PROOF.md`, Section 4.

## The Hand Argument

The steps from tables to the claim are in `PROOF.md`, lines 62 to 128, and are sound.
Five places needed a line that the text leaves out, none of them a gap in substance.

1. **Strictness.** “Compactness … gives attainment of the infimum.
   Hence $s(n) > L$”: the side $s(n)$ is attained, a packing at side $s(n) \le L$ sits
   in the board, and its tiles would carry mass at least $n > M$.
2. **The border step.** The $2k + 1$ added tiles lie in the square of side $\ell + 1$
   and off the old ones because $k \le \ell$. This is `G-007` on `main`.
3. **Dilation.** After scaling centres by $\lambda > 1$ from a corner, a tile with
   centre coordinate $c$ and half-extent $e$ has $\lambda c \ge e$ and
   $\lambda c + e \le \lambda (c + e) \le L$, so it stays in the board; tiles with
   disjoint interiors become strictly separated along their separating direction.
4. **The octagon.** A point with
   $\lvert u \rvert + \varepsilon \lvert v \rvert \le 1/2$, turned by
   $\lvert \delta \rvert \le \varepsilon$, has
   $\lvert u' \rvert \le \lvert u \rvert + \lvert \sin \delta \rvert \lvert v \rvert \le 1/2$;
   a bin of half-width $1/(2b)$ in $t$ has half-width at most $1/b \le \varepsilon$ in
   $\theta$. The clip test below checks this on 300 bins exactly.
5. **Weak bounds and a strict conclusion.** If $s(n) \ge B$ and $B^2 > n + 11/2$ then
   every $L$ that holds $n$ has $L^2 - n > 11/2$; if $s(n) = k + 1$ no $L < k + 1$ holds
   $n$.

`PROOF.md` also states $P(k + 0.1048) = k^2$ for $1 \le k \le 31$ from the table at 962
alone. The arithmetic is right: $k^2 + 1$ tiles at side $k + 0.1048$ and $31 - k$ border
steps give $k^2 + 1 + (31^2 - k^2) = 962$ tiles at side 31.1048. The issue does not
claim it.

## Verdict for Each $k$

Claim A, by row. “Settles” means the lane’s best lower bound $B$ at $k^2 + 1$ has
$B^2 > k^2 + 13/2$.

| $k$ | $k^2 + 1$ | Table of the folder | Its origin | Side $B$ | $B^2 - k^2 - 13/2$ | Best at `V3` on `main` | Settles at `V3` | Best registered | Settles as registered |
| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| 7 | 50 | `A-50-7.45` | this issue | 7.45 | 0.0025 | 7.437596 | no | 7.437596 (case record) | no |
| 8 | 65 | none | not needed |  |  | 8.423501 | yes | 8.423501 (case record) | yes |
| 9 | 82 | none | not needed |  |  | 9.387545 | yes | 9.387545 (case record) | yes |
| 10 | 101 | none | not needed |  |  | 10.355609 | yes | 10.355609 (case record) | yes |
| 11 | 122 | none | not needed |  |  | 11.319509 | yes | 11.328410 (`T-550`) | yes |
| 12 | 145 | none | not needed |  |  | 12.296459 | yes | 12.304090 (`T-550`) | yes |
| 13 | 170 | none | not needed |  |  | 13.275630 | yes | 13.277490 (`T-550`) | yes |
| 14 | 197 | none | not needed |  |  | 14.255937 | yes | 14.259620 (`T-550`) | yes |
| 15 | 226 | none | not needed |  |  | 15.243929 | yes | 15.243929 (case record) | yes |
| 16 | 257 | none | not needed |  |  | 16.221991 | yes | 16.221991 (case record) | yes |
| 17 | 290 | none | not needed |  |  | 17.212936 | yes | 17.212936 (case record) | yes |
| 18 | 325 | none | not needed |  |  | 18.196860 | yes | 18.196860 (`T-454`) | yes |
| 19 | 362 | none | not needed |  |  | 19.186700 | yes | 19.186700 (`T-454`) | yes |
| 20 | 401 | none | not needed |  |  | 20.177400 | yes | 20.177400 (`T-454`) | yes |
| 21 | 442 | `A-442-21.1544` | this issue | 21.1544 | 0.00863936 | 21.028279 | no | 21.149000 (`T-592`) | no |
| 22 | 485 | `A-485-22.1474` | #1501 | 22.1474 | 0.00732676 | 22.026753 | no | 22.147400 (`T-592`) | yes |
| 23 | 530 | `A-530-23.141` | #1501 | 23.141 | 0.005881 | 23.025383 | no | 23.141000 (`T-592`) | yes |
| 24 | 577 | `A-577-24.1352` | #1501 | 24.1352 | 0.00787904 | 24.024146 | no | 24.135200 (`T-592`) | yes |
| 25 | 626 | `A-626-25.1298` | #1501 | 25.1298 | 0.00684804 | 25.023024 | no | 25.129800 (`T-592`) | yes |
| 26 | 677 | `A-677-26.1248` | this issue | 26.1248 | 0.00517504 | 26.022002 | no | 26.120200 (`T-592`) | no |
| 27 | 730 | `A-730-27.1202` | #1501 | 27.1202 | 0.00524804 | 27.021067 | no | 27.120200 (`T-592`) | yes |
| 28 | 785 | `A-785-28.116` | #1501 | 28.116 | 0.009456 | 28.020207 | no | 28.116000 (`T-592`) | yes |
| 29 | 842 | `A-842-29.112` | #1501 | 29.112 | 0.008544 | 29.019569 | no | 29.112000 (`T-592`) | yes |
| 30 | 901 | `A-901-30.1083` | #1501 | 30.1083 | 0.00972889 | 30.018832 | no | 30.108300 (`T-592`) | yes |
| 31 | 962 | `A-962-31.1048` | this issue | 31.1048 | 0.00858304 | 31.018149 | no | 31.100000 (`T-592`) | no |

So claim A stands on verified results only for $8 \le k \le 20$. For $k = 7$, 21, 26 and
31 it is new and rests on one new area table.
For the other eight rows it is already implied by `T-592` as registered, at `V0`. All
twelve tables were replayed here by `capacity.py`.

Claim B, by row.
The columns after the third say what the counts not settled at `V3` rest
on in `family.csv`.

| $k$ | Nonsquare counts | Settled at `V3` | New tables | Tables of #1501 | Tables of #1461 | #1494 | Open as registered |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 7 | 14 | 13 | 1 | 0 | 0 | 0 | 50 |
| 8 to 20 | 364 | 364 | 0 | 0 | 0 | 0 | none |
| 21 | 42 | 9 | 1 | 0 | 30 | 2 | 442 |
| 22 | 44 | 8 | 1 | 1 | 34 | 0 | 488 |
| 23 | 46 | 8 | 1 | 1 | 36 | 0 | 531 |
| 24 | 48 | 8 | 2 | 2 | 35 | 1 | 579, 581 |
| 25 | 50 | 9 | 1 | 1 | 39 | 0 | 627 |
| 26 | 52 | 9 | 2 | 0 | 38 | 3 | 677, 679 |
| 27 | 54 | 9 | 3 | 1 | 41 | 0 | 732, 733, 734 |
| 28 | 56 | 9 | 1 | 2 | 42 | 2 | 787 |
| 29 | 58 | 9 | 2 | 2 | 43 | 2 | 844, 845 |
| 30 | 60 | 9 | 4 | 1 | 44 | 2 | 902, 903, 904, 905 |
| 31 | 62 | 9 | 5 | 0 | 44 | 4 | 962, 963, 964, 965, 969, 1002, 1008, 1013 |

So claim B stands on verified results only for $8 \le k \le 20$; for $k = 7$ on verified
results and the new table at 50; and for every $k$ from 21 to 31 it is conditional on
results that are unverified on `main`: `T-550`’s periodic tables in every row, `T-592`’s
area tables in rows 22 to 25 and 27 to 30, and `T-585`’s theorem in rows 21, 24, 26, 28,
29, 30 and 31. Rows 22, 23, 25 and 27 need no premise that was not replayed here.

## The 26 Bounds

Each bound was recomputed from its table: the total is below $n$ exactly, the side is
the table’s side plus its inserted periods, and the relation is strict for an area table
and weak for a periodic one.
“Best registered” is the largest lower bound `main` holds at the count after `G-006` and
`G-007`, with the entry it comes from; “best at `V3`” keeps verified entries only.
The last two columns give the value of #1290’s `best.csv`, which is not registered, and
whether the count is one of the 457 of #1434.

| $n$ | New bound | Table | Periods | $n - M$ | Best registered | Entry, rung | Gain | Best at `V3` | Gain | In #1290’s file | In #1434 |
| ---: | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 50 | $>$ 7.45 | `A-50-7.45` | 0 | 1.00e-06 | 7.437595514 | case record (`T-440`), `V3`/`C3` | 0.0124 | 7.437596 | 0.0124 | 7.4375849860 | no |
| 442 | $>$ 21.1544 | `A-442-21.1544` | 0 | 1.02e-06 | 21.149 | `T-592`, `V0`/`C0` | 0.0054 | 21.028279 | 0.1261 | 21.1325298500 | yes |
| 487 | $\ge$ 22.1976 | `W-21.1976-4a5632` | 1 | 1.32e-01 | 22.1936 | `T-550`, `V0`/`C0` | 0.0040 | 22.174000 | 0.0236 | 22.1630220000 | yes |
| 488 | $\ge$ 22.219 | `W-21.219-4b4baa` | 1 | 1.92e-01 | 22.2148 | `T-550`, `V0`/`C0` | 0.0042 | 22.174000 | 0.0450 | 22.1892190820 | yes |
| 531 | $\ge$ 23.1638 | `W-21.1638-bef674` | 2 | 3.12e-02 | 23.1559 | `T-592`, `V0`/`C0` | 0.0079 | 23.145000 | 0.0188 | 23.1514240000 | yes |
| 579 | $\ge$ 24.1775 | `W-21.1775-47504e` | 3 | 1.86e-04 | 24.17495259 | `T-585`, `V0`/`C0` | 0.0025 | 24.174000 | 0.0035 | 24.1514240000 | yes |
| 581 | $\ge$ 24.219 | `W-21.219-4b4baa` | 3 | 2.84e-01 | 24.21759937 | `T-585`, `V0`/`C0` | 0.0014 | 24.174000 | 0.0450 | 24.1933193570 | yes |
| 627 | $>$ 25.1497 | `A-627-25.1497` | 0 | 1.03e-06 | 25.145 | `T-454` at 731, 2 border steps, `V3`/`C3` | 0.0047 | 25.145000 | 0.0047 | 25.1221680000 | yes |
| 677 | $>$ 26.1248 | `A-677-26.1248` | 0 | 1.03e-06 | 26.1202 | `T-592`, `V0`/`C0` | 0.0046 | 26.022002 | 0.1028 | 26.1042310000 | yes |
| 679 | $\ge$ 26.1638 | `W-21.1638-bef674` | 5 | 1.84e-04 | 26.15908181 | `T-585`, `V0`/`C0` | 0.0047 | 26.145000 | 0.0188 | 26.1221680000 | yes |
| 732 | $\ge$ 27.1572 | `W-21.1572-6187e4` | 6 | 1.81e-04 | 27.15 | `T-550`, `V0`/`C0` | 0.0072 | 27.145000 | 0.0122 | 27.1221680000 | no |
| 733 | $\ge$ 27.1763 | `W-21.1763-8ba504` | 6 | 1.80e-04 | 27.17242683 | `T-585`, `V0`/`C0` | 0.0039 | 27.145000 | 0.0313 | 27.1321103000 | no |
| 734 | $\ge$ 27.1976 | `W-21.1976-4a5632` | 6 | 1.77e-04 | 27.1936 | `T-550`, `V0`/`C0` | 0.0040 | 27.145000 | 0.0526 | 27.1530200630 | yes |
| 787 | $>$ 28.1515 | `A-787-28.1515` | 0 | 1.04e-06 | 28.1473 | `T-592`, `V0`/`C0` | 0.0042 | 28.060235 | 0.0913 | 28.1221680000 | yes |
| 844 | $>$ 29.1463 | `A-844-29.1463` | 0 | 1.04e-06 | 29.1424 | `T-592`, `V0`/`C0` | 0.0039 | 29.057904 | 0.0884 | 29.1221680000 | yes |
| 845 | $\ge$ 29.1636 | `W-21.1636-b2a9c0` | 8 | 1.81e-04 | 29.16057266 | `T-585`, `V0`/`C0` | 0.0030 | 29.077246 | 0.0864 | 29.1229069000 | yes |
| 848 | $\ge$ 29.219 | `W-21.219-4b4baa` | 8 | 1.78e-04 | 29.2148 | `T-550`, `V0`/`C0` | 0.0042 | 29.134812 | 0.0842 | 29.1898172150 | yes |
| 902 | $>$ 30.1249 | `A-902-30.1249` | 0 | 1.04e-06 | 30.117 | `T-592`, `V0`/`C0` | 0.0079 | 30.037531 | 0.0874 | 30.1096610000 | yes |
| 903 | $>$ 30.1415 | `A-903-30.1415` | 0 | 1.04e-06 | 30.1375 | `T-592`, `V0`/`C0` | 0.0040 | 30.055746 | 0.0858 | 30.1096610000 | yes |
| 904 | $\ge$ 30.158 | `W-21.158-f8df16` | 9 | 1.77e-04 | 30.15 | `T-550`, `V0`/`C0` | 0.0080 | 30.074370 | 0.0836 | 30.1187743000 | yes |
| 905 | $\ge$ 30.175 | `W-21.175-d89355` | 9 | 1.71e-04 | 30.17086957 | `T-585`, `V0`/`C0` | 0.0041 | 30.092980 | 0.0820 | 30.1343119000 | yes |
| 962 | $>$ 31.1048 | `A-962-31.1048` | 0 | 1.05e-06 | 31.1 | `T-592`, `V0`/`C0` | 0.0048 | 31.018149 | 0.0867 | 31.0868260000 | yes |
| 963 | $>$ 31.1209 | `A-963-31.1209` | 0 | 1.04e-06 | 31.117 | `T-592`, `V0`/`C0` | 0.0039 | 31.036168 | 0.0847 | 31.1096610000 | yes |
| 964 | $>$ 31.1369 | `A-964-31.1369` | 0 | 1.04e-06 | 31.13 | `T-592`, `V0`/`C0` | 0.0069 | 31.053744 | 0.0832 | 31.1096610000 | yes |
| 965 | $\ge$ 31.153 | `W-21.153-5829d1` | 10 | 1.72e-04 | 31.145 | `T-592`, `V0`/`C0` | 0.0080 | 31.071700 | 0.0813 | 31.1147819000 | yes |
| 969 | $\ge$ 31.219 | `W-21.219-4b4baa` | 10 | 8.01e-02 | 31.21577446 | `T-585`, `V0`/`C0` | 0.0032 | 31.143052 | 0.0759 | 31.1935858760 | yes |

**All 26 raise the registered record**, and the reporter’s “prior” column equals the
registered value at every count.
Two of them, at 50 and 627, are above a verified bound and nothing else.
Eleven are above a value of `T-592` that was registered the day before, seven above
`T-585` and six above `T-550`. Against verified entries alone the gains run from 0.0035
to 0.126.

**Overlap with #1434:** 23 of the 26 counts are among the 457 of #1434; 50, 732 and 733
are not. At each of the 23 the new bound is above the value of #1290’s file, by 0.011 to
0.045. This review did not check #1290’s values.

Entering the 21 tables and closing under `G-006` and `G-007` raises the registered
record at these 26 counts and at no other.

## The Replay

Each run copied the folder to a fresh directory and ran there with `env -i`, in a
network namespace with no interface, with `python -IB` (Python 3.14.7), GCC 13.3.0,
`-march=native` and, for the geometry, `--trap`. The folder’s manifest held after every
run.

| Run | Result | Tables | Counts against the folder’s logs |
| --- | --- | ---: | --- |
| `check.py` (audit) | exit 0, “PASS arithmetic and stated premises”, 287 hashes | none | The log of the reporter’s second check says 286 |
| `tests.py` | exit 0, 15 rejection tests | none | not logged |
| `check.py --mode update --threads 2 --trap` | exit 0, “PASS geometry update 21 tables” | 11 area, 10 periodic | all 21 equal |
| `capacity.py --threads 2 --trap` | exit 0, “PASS capacity. Twelve exclusion proofs” | 12 area, 8 of them #1501’s | all 12 equal |
| `r1513_rest.py` (the source’s `run_area`) | exit 0 | 3 area tables of #1501 | all 3 equal |
| `check.py --mode historical --threads 2 --trap` | exit 0, “PASS geometry historical 60 tables” | 60 periodic tables of #1461 | all 60 equal |

The 22 area tables took 6,888 roots and 565,107,400 nodes, the figures of the folder’s
README, and the least bound of any leaf was $2^{48} + 32$ (table `A-964-31.1369`); the
table at 7.45 gave $2^{48} + 91$, as `PROOF.md` says.
The 10 new periodic tables took 3,936,417 regions and 57,499,004 boxes, also the
README’s figures. The 60 earlier periodic tables took 23,031,036 regions and 257,586,111
boxes; the README’s figure, 23,787,216 and 266,634,914, is for all 62.

The update mode is the check the issue names.
It does not run the tables of #1501 or #1461 that claim B needs, and the issue does not
say it does.

## The Tables Without the Checker

`r1513_tables.py` reads the folder as data.
It finds that all 22 area tables and all 72 periodic tables have the stated format; that
every total equals the fraction in `prices.csv`; that all 1,080 rows of that file are
rebuilt exactly, 1,058 of them periodic rows with $C + 2jS + j^2 P$; that `family.csv`
has each nonsquare from 50 to 1,023 once, with a cited side whose square exceeds
$n + 11/2$ or the exact value $k + 1$; and that each row citing a table of the folder
gets its side and count from that table by the stated periods, border steps and added
tiles, strict from an area table and weak from a periodic one.
The 24 rows of `update-counts.csv`, the 26 of `improvements.csv`, the 15 of
`above1000.csv` and the twelve of Theorem 1 all hold.

`r1513_poses.py` looks for a unit square that breaks a table.
For each of the 21 new tables, and for each of the 15 boards with inserted periods that
the bounds use, it ran 60 descents from random and structured starts in floating point
(738,047 evaluations) and then evaluated the lowest squares and a sample of the starts
exactly: rational centre, rational point of the circle for the angle, exact clipping
against each cell and exact chords on the weighted lines.
All 576 exact masses are at least one.
The lowest is $1 + 2.59 \cdot 10^{-5}$, on `W-21.1763-8ba504` with six periods; the
reporter’s own floating search reports $1 + 2.4 \cdot 10^{-5}$ on the same table.
The lowest on an area table is $1 + 5.4 \cdot 10^{-5}$, at side 7.45. The 25 periodic
boards were built cell by cell and their totals integrated directly; each equals
$C + 2jS + j^2 P$.

A sample can refute a table and cannot prove one.

## Damaged Tables

`r1513_controls.py` runs chosen roots through the same steps as the reporter’s driver.

| Control | Damage | Expected | Seen |
| --- | --- | --- | --- |
| E0+ | none: five roots of `A-442-21.1544` and `A-627-25.1497`, and `W-21.1763` | accepted | accepted, six of six |
| E1a | area densities times 999/1000, two tables, four roots | refused | refused, four of four |
| E1b | one interior orbit of `A-442` set to zero; a square of exact mass 0.9613 exists | refused | refused, at both roots tried |
| E1b | one wall orbit of `A-442` set to zero | refused | **accepted**: the search found no square below one in the damaged table (lowest 1.0000852), so the damage may lie inside the table’s slack, and this control shows nothing |
| E1c | one density raised so the total passes 442 | refused on reading | refused, “The total is too large or zero” |
| E1d | the header’s side raised by $10^{-9}$ | refused on reading | refused, “Knot count or endpoints” |
| E1e | periodic: $T$ raised by 1/1000; cells times 999/1000; one weighted line and its mirror images set to zero | refused | refused, three of three, each at the first region |
| E1f | periodic: one density of the repeating part raised by $2^{-24}$ | refused on reading | refused by the period test |

## The Checker’s Bounds Against Exact Values

`r1513_shim.cpp` includes `split.cpp` unchanged and calls its `short_clip`, `green_clip`
and `enclosed`; `r1513_clip.py` compares the answers with exact rational geometry on
4,000 random bins, cells and centres, at refinement depths 0 to 10.

- **No clip is above the exact area** of the cell inside the octagon: 2,018 cells cut by
  the octagon, 1,312 outside it, 670 inside.
  The credited area falls short of the exact one by $6.7 \cdot 10^{-10}$ in the median
  and $3.8 \cdot 10^{-9}$ at most, so the test is tight enough to see an error of one
  part in $10^9$.
- **No enclosure is false:** `enclosed` said yes 618 times, each time rightly.
- **The octagon is inside the squares of its bin:** for 300 bins, no vertex lies outside
  the unit square at either end or the middle of the bin.

## Mutated Checkers

| Mutation | Where | Seen |
| --- | --- | --- |
| E2a: the allowance $4G$ reversed in `short_clip` | `split.cpp` line 195 | Caught: 488 clips above exact |
| E2b: negative Green terms rounded toward zero | `split.cpp` line 156 | **Blind.** The error is at most one unit of $2^{-60}$ of area for each term, far below the $10^{-9}$ that the inward shift of the octagon gives away, so no clip rises above the exact area |
| E2d: the enclosure threshold raised by $1/16$ | `split.cpp` line 61 | Caught: 263 false enclosures |
| E2g: the lattice octagon grown instead of shrunk | `split.cpp` line 94 | Stopped by the checker’s own feasibility test (abort) |
| E2h: one term of the cut formula dropped | `split.cpp` line 187 | Caught: 243 clips above exact |
| E2c: maximum in place of minimum of the two triangle bounds | `spatial.h` line 140 | **Blind.** In six runs the mutant accepted no damaged table that the original refuses |
| E2e: 1/500 more mass credited than there is | `split.cpp` line 71, `check.cpp` before line 54 | Caught: the mutant accepts the tables of E1a at both roots |
| E2f: a third of the children left out of the angle tree | `geometry.py` line 44 | Accepted by the checker, as expected: see [Findings](#findings), F2 |

E2g and E2h were added after the plan was frozen, and E2e was changed.
The two blind controls mean that the rounding of Green’s negative terms and the
two-triangle minimum are verified by reading only.

## Findings

No finding is blocking or major.
File and line are at the pin.

**F1, minor: the stored logs of ten new area tables are not logs of the code at the
pin.** `README.md` line 45 says the area logs “for the other boards precede the larger
direction-denominator guard used at side 7.45”. They were made with the bound $10^{13}$,
and the code at the pin has $2 \cdot 10^{14}$. The replay here, with the code at the
pin, gives the same counts for all ten, so nothing follows for the claim.

**F2, minor: the C++ checker does not test that an angle tree covers its root.**
`engine/accelerated/check.cpp` lines 92 to 96 accept any `start` and any `count` up to 3
for a bin’s children.
Control E2f passed a tree with 63 of 364 bins.
The cover of the angles therefore rests on `engine/ref/upstream/geometry.py` lines 37 to
59, which are right as read.
A check in the reader that the children’s intervals tile the parent’s part of
$[0, \sqrt 2 - 1]$ would move this from the driver into the checker.

**F3, minor: the periodic checker is a new program, and claim B’s largest premise was
registered under the old one.** `engine/periodic/src/check.cpp` line 1 dates the integer
curvature variant to 29 December.
`T-550`’s 673 values were reported with the floating-point variant of #1461. The folder
replays the earlier tables with the new variant (`README.md` line 43), and so did this
review, with the same counts as its logs.
Neither variant has been reviewed on `main`.

**F4, note: the issue’s command and its timing disagree.** The issue gives `--threads 4`
and “16 minutes on two cores”; `logs/repeat.log` line 1 says 286 hashed files where the
pin has 287, so that log seems to be of a folder one file short of the pin.
Neither bears on the claim.
Here two threads took 23 minutes on a shared machine.

**F5, note: `geometry.py` line 30 asserts `max(outer) < 12*G` and the C++ reader accepts
coordinates up to and including $12G$.** A cell that ended exactly at 12 would stop the
driver. None does, and the effect would be a refusal.

**F6, note: `PROOF.md` line 80 says “The code uses the geometric engine of #1290.”** It
does, with the bound on $E$ widened; lines 86 to 90 say so and give an overflow
argument, which this review checked against every use of $C$, $H$ and $E$.

**F7, note: claim B uses fifteen extensions past 1,000 that the named check does not
run.** `PROOF.md` line 106 takes the counts 1,001 to 1,015 from #1461’s tables with 15
periods. `check.py --mode above1000` runs their base tables; `--mode update` does not.
The arithmetic of the 15 rows was verified here and their base tables were replayed
within the historical mode.

**F8, note: the first wall-orbit control shows nothing** (see
[Damaged Tables](#damaged-tables)). It is this review’s shortfall, not the source’s.

## Questions for the Reporter

1. Would you add to the C++ reader a test that the children of each angle bin cover it
   (F2)?
2. Is there a test, at the level of one box, that tells the minimum of the two triangle
   bounds from their maximum?
   No table-level test here can.
3. The logs of the ten area tables predate the change of the bound on $E$ (F1). Would
   you regenerate them at the pin, so that every log is of the code beside it?
4. Does the issue claim $P(k + 0.1048) = k^2$ for $1 \le k \le 31$, which `PROOF.md`
   states and the issue does not?

## Open Questions for the Owner

None is decided here.
The triage record (`think-ss8o`) already asks whether the results are registered before
review, how `T-591` and `T-592` are marked where this supersedes them, and whether the
sides above 1,000 enter with this import or with #1501’s.

1. **Class and rung.** What evidence class the three results take, and at what rung.
   What exists: exact totals by a clean-room program; a complete replay by the
   reporter’s program with his counts; a full reading of the area checker with tests of
   its primitives; one reading of the periodic checker; no second method for coverage;
   and a reviewer of the same family as the system that repeated the reporter’s check.
   Whether that reading and those tests count toward the unfinished confirmations of
   `T-592`, which uses the same area checker apart from one constant, is a question for
   the owner of `think-cq12`.
2. **How a “more than 5½ empty” statement is registered.** Claim A is self-contained:
   twelve area tables and verified entries.
   Claim B is a statement about 950 counts, of which 476 in rows 21 to 31 rest on
   reported entries (`T-550`, `T-585`, `T-592`) or on tables of this issue.
   The owner may want A and B as separate entries, B with its dependencies named, or B
   held until `T-550` and `T-585` are validated; and may want the scope to be rows 7 to
   31 or only the rows where it is new.
3. **The 26 bounds.** Whether they enter as 26 lower bounds, 11 strict and 15 weak; the
   count 50, where the bound would replace a verified one in a case record; the eleven
   counts where a value of `T-592` is superseded a day after registration; and the 23
   counts shared with #1434, whose review is in progress on draft pull request 1509.
4. **Credit.** The issue credits de Winter, “building on” his earlier tables and
   Karakuş’s #1494; `PROOF.md` line 58 adds that the earlier five-unit theorem drew on
   Karakuş’s paper *Five units above the area bound*; the folder carries Karakuş’s two
   interpolation modules under `taper/`, and its README (line 53) says the 62 earlier
   periodic tables are the ones distributed with Karakuş’s calculator.
   Line 59 says de Winter, Karakuş and the project’s contributors retain credit for the
   prior results. The work is disclosed as done by a GPT system under de Winter’s
   direction and re-checked by a Claude system.
   How the entry words that, and whether Karakuş is named as a contributor to claim B,
   is the owner’s.
5. **Which periodic checker is the reference** for `T-550`’s tables, now that the
   reporter has replaced the floating-point curvature bound (F3).

## What Was Not Checked

- **Coverage by a second method.** The only procedure that decided “every unit square
  holds mass at least one” is the reporter’s. This lane’s search can refute and found
  nothing.
- **The periodic checker’s estimates.** The chord and second-derivative bounds of
  `engine/periodic/PROOF.md`, Section 4, and the integer curvature bound of `INTEGER.md`
  were read and not re-derived.
  No error was planted in the periodic checker.
- **The two-triangle bound and the rounding of Green’s negative terms**, by reading
  only.
- **The ungrouped area checker** `engine/ref/quick.cpp` was read as a difference from
  `split.cpp` and not run; the folder’s log reports 1,482 seconds for the table at 7.45.
  `check50.py` runs that one table through either checker and was not run separately.
- **#1494.** The tapered interpolation theorem was not read.
  The folder’s `taper_check.py` ran inside `check.py` and passed its 16 deductions;
  `taper/bound.py` and `taper/verify.py` were scanned for side effects and not audited.
- **#1344’s proof at 731.** The folder carries that proof under `prior731/`; `check.py`
  ran its audit, and its geometry was not repeated here.
  `T-454` is `V3`/`C3` on `main`.
- **The folder’s account of #1434.** `pending.csv` lists the 457 counts of #1434 with
  the reporter’s values before and after; it and `compare.py` were not checked.
  Only `baseline/1434-ranges.csv` was used, to mark which of the 26 counts overlap.
- **Two of the 62 earlier periodic tables**, which the proof does not use, were not
  replayed.
- **Other machines and compilers.** One machine, one compiler, one set of flags.
- **Lean.** None is claimed.

## What I Ran

| Program | What | Wall | CPU |
| --- | --- | ---: | ---: |
| `r1513_identity.sh` | identity and ancestry | seconds | seconds |
| `r1513_tables.py` | all tables and deductions, exact | 0.4 s | 0.4 s |
| `r1513_register.py` | the claims against `main`, twice | 1.8 s each | 1.7 s each |
| `r1513_run.sh` | the reporter’s audit, tests, update mode and `capacity.py` | 23.4 min and 8.3 min | 28.6 min and 11.7 min |
| `r1513_more.sh` | three area tables of #1501; the 60 tables of #1461 | 2.0 min and 17.8 min | 2.9 min and 20.9 min |
| `r1513_poses.py` | 36 boards, 576 exact squares | 2 min | 1.6 min, and 1 min of trials |
| `r1513_clip.py` | 4,000 cases, six builds | 1 min | 1 min |
| `r1513_controls.py` | 28 control rows, twice | 2.7 min in all | 2.7 min in all |

## Relation to the Import

The triage record of this issue is on `main` under bead `think-ss8o`; this review is the
stage 4 work of bead `think-o5i2` and changes none of it.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
files; the damaged tables and mutated checkers are rebuilt by the programs.
[The packet’s README](../../../packing/resources/web/de-winter-1513-review-2026-12-30/README.md)
gives the steps to repeat each check.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
