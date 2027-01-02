# De Winter’s Fifteen Lower Bounds Between 37 and 86 by Selector Tables on Boards of Side $N/1024$ (#1550): Stage 4 Review With a Replay, a Program Audit, a Second Coverage Check and 66 Altered Tables

**Date:** 2027-01-01 to 2027-01-02 UTC. **Subject:** issue
[#1550](https://github.com/jlevy/squares/issues/1550) (“Raised lower bounds for 15
counts between 37 and 86”), filed 2027-01-01T22:24:58Z by `JoostdeWinter`, open with the
label `intake` and no comment when read again on 2027-01-02. Its credit name is Joost de
Winter.
The issue says “The work was done by Claude Opus 5.6”, and that “There is no Lean
proof, and no person has reviewed the argument or the changed program yet.”

**The material is public and was read before anything was built.**

| Pinned object | Identity |
| --- | --- |
| The source | [JoostdeWinter/square-packing@1b8f6002](https://github.com/JoostdeWinter/square-packing/tree/1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa/lower_bounds_jan01), commit `1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa` (2027-01-01T23:23:55+01:00, the 157th commit, “Add a proof that s(188) = 14 and raised lower bounds for 15 counts”), tree `3ff79d1d0042db267cbff388c4a1dc8c5178ea5a`, 9,661 files; the head of the repository when cloned and when fetched again on 2027-01-02 |
| The folder | `lower_bounds_jan01/`, tree `ca54ad142b1ab607fc5a2b8624ade043e7fb8da2`, 37 files: a README, `verify.cpp`, `SHA256SUMS`, `LICENSE`, `.gitattributes`, two tests, and a `.dat` and a `.tree` for each of the 15 counts |
| The licence | MIT, “Copyright (c) 2026 Joost de Winter”: `lower_bounds_jan01/LICENSE`, 1,072 bytes, SHA-256 `324f918c…9c7a`, the same blob as the repository’s `LICENSE` |
| The checking program | `lower_bounds_jan01/verify.cpp`, 25,137 bytes, 371 lines, SHA-256 `1ade434ee7094eeb356c2d1767275f51382337f1a29ed5cd6c1c4eacb8851b03`, Git blob `60456dc6010b81f10add935cd9bccf1d768dc531` |
| The program it was made from | `s58_proof/verify.cpp` at the same pin, 360 lines, SHA-256 `e35ae52f2bd22bb95aab02b8be57f9b313d037b364e8d4fe10a65e81399eba18`: byte for byte the copy `main` retains for [#1485](https://github.com/jlevy/squares/issues/1485) in `packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/` |
| The proof text | `s58_proof/PROOF.md`, 16,370 bytes, identical to the copy in that packet; the folder of this issue has no proof text of its own |
| The 15 tables and trees | 30 files, 1,367,275 and 12,869,955 bytes; the SHA-256 of each is in the packet’s `acquisition/claim-files.sha256` and equals the folder’s `SHA256SUMS`, of which `sha256sum -c` passes 36 of 36 |

**Reviewed at:** `main` at `f2d21db0b5`, merged with `main` at `97e21b52f3` before the
last push.
That merge brings the issue’s row in `result-requests.yaml`, at triage pending
under bead `think-ac54` with nothing retained or registered, and no review of it.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 review lane `lane-r1550` (bead `think-0b7m`). The issue says a model of the
same family did the reported work, so this reviewer’s family overlaps the whole of it
(F12). The programs this review adds were written or adapted by the same reviewer in the
same session, after reading the author’s proof text and program.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1550-review-2027-01-01/`](../../../packing/resources/web/de-winter-1550-review-2027-01-01/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit, order
or novelty.

## Verdict

**All 15 checks reproduce here.** The author’s program, built from the pinned source as
its README says and run with no network, an empty environment and two threads, printed
`PROVED` for each of the 15 tables with no box failed, under `g++` 13.3.0 and again
under `clang++` 18.1.3 with the same counts in every line.
The 15 runs took 228 s of wall time and 440 CPU-seconds; the README says about 3 minutes
on two cores.

**The mass inequality holds in every table, exactly, by a program of this lane that
reads only the table.** In each, eight times the sum of weight times length is below
$n\theta$, strictly.
For 14 tables the margin $n\theta - M$ is between $1.1 \times
10^{-5}$ and $2.6 \times 10^{-5}$; for 51 it is $9.4 \times 10^{-3}$.

**Each claim is the side its table certifies, and “$\ge$” is what follows.** The program
prints “$n$ unit squares do not fit in a square of side below $N/1024$”, which is $s(n)
\ge N/1024$ and not a strict bound.
Every claim is above what both lower lanes of `main` hold, by 0.0158 at 39 to 0.0390 at
50, and below the verified upper bound by at least 0.067.

**The program is a changed copy of the one `main` retains, and the second of its three
changes has no proof text.** `verify.cpp` differs from `s58_proof/verify.cpp` in 37
lines added and 26 removed, in 10 places, and the README’s three changes account for all
of them. The side is the exact integer $N \cdot 2^{30}$ in units of $2^{-40}$, no
rounding enters through it, and every inequality is still decided in integers.
No change was found that weakens a check (F3). Step 6 of `PROOF.md`, as written, is
false for these tables: it rests on “Two critical numbers differ by at least 1/32” and
“all positions are multiples of 1/20”, and here critical numbers lie as close as
$2/1024$. The program replaces those constants with numbers it computes from the table,
and no text says why that is enough (F4).

**The two facts the changed step needs were checked here exactly, on all 15 tables, by
programs that share no code with the author’s.** The starting boxes his program builds
cover every position and every slope (`r1550_startcover.py`), and every line his bound
treats as meeting the tile at all slopes of a range does meet it (`r1550_step6.py`),
with a least margin of $1/1024$ at 51. Both are checks of these 15 tables, not a proof
for every table the program accepts.

**Coverage was decided a second time, on all 15 tables, by a program that shares no code
with the author’s.** `r1550_cover` is `r1537_cover` of
[the review of #1537](review-2026-12-31-goregaokar-1537-s55-selector.md) with one rule
of its search changed, because the unchanged program does not terminate on the table for
37 (F8). It bounds the claim on boxes that tile the whole domain $[R(t), S/2]^2 \times
(0, 1]$ in binary64 rounded outward.
It holds on all 15: every box it made was certified or lies outside the wall and none
was left uncovered, in 9,494,359 certified boxes and 4.1 CPU-hours.

**That second decision has one author family and no reader.** `r1537_cover` was written
by the lane that reviewed #1537, of this reviewer’s family, and has had no second
reader; the change made here is in its search and not in its bound.
Both coverage programs follow one method, the bound of a concave function at the corners
of a box, and the author of the work reviewed, its reviewer and the second checker’s
author are all of one model family.

**Of 66 altered tables, each one that had to be refused was refused by every checker
that should refuse it, with one exception that is a defect of the author’s program and
not of the 15 tables.** For the tables for 37, 50 and 51, 22 copies of each were made:
59 that must be refused (a table that is not a certificate, a malformed file, or a sound
table with a tree that cannot serve), 3 that are the same table with its rows in reverse
order, and 4 probes of which nothing is required.
The 3 were accepted.
Every copy that damages coverage was refused by the author’s program, by his bound run
without a tree or by his program declining to build boxes, and by `r1550_cover`; every
copy that damages the mass by the three programs that check it; every malformed copy
when read. The exception: a table edited to say $n = 1$ with threshold $2^{38}$ is
accepted, and the program prints
`PROVED: 1 unit squares do not fit in a square of side below
6688/1024` (F5). The threshold overflows a 64-bit integer.
The 15 tables state thresholds below 1 and are not affected, and the same expression is
in the program `main` retains for #1485.

**On the author’s grid of sides no table gives more than is claimed, and off it one
does.** With the side raised by $4/1024$ a tile below the threshold was found for every
one of the 15 tables.
With the side raised by $1/1024$ one was found for 10; and `r1550_cover`, run whole,
holds on the table for 50 at side $7657/1024$, a side the author’s program cannot decide
(F13).

**What this review does not give:** a proof that the changed Step 6 is sound for every
table the program accepts; a reading of the unchanged 300 lines of the program beyond
what the changes touch, which no review on `main` has yet given either (`think-x5cg` is
open); a second decision of coverage by a different method or a different family; a Lean
proof; any human reader.

## Claims by Status

*Verified here* means decided by this lane’s own program or by a run made here.
*Replayed here* means the author’s program, read first, was run here and gave the stated
result. *Verified by reading* means read in the source at the pin and checked by no
program. *Not checked* means stated by the author and not examined beyond that.

| Claim of issue #1550 or of the folder’s README | Status | Result |
| --- | --- | --- |
| The 15 bounds $s(n) \ge N/1024$ | the mass verified here for all 15; coverage replayed here for all 15 and verified here for all 15 by a second program; the deduction from mass and coverage verified by reading | F1 to F4, F8; the tables of the four sections that follow |
| “each an exact fraction with denominator 1024” | verified here | every table states `U = 1024`; every $N$ is a multiple of 4, so every side is a multiple of $1/256$ |
| “65 unit squares do not fit in a square with a side below 8.4453125. The lower bound listed on 1 January 2027 was 8.4235007” | verified here | `main` holds $842350067/100000000$ at 65 |
| The README’s columns “Lower bound so far”, “Gain” and “Best known packing” | verified here | equal to `main`’s lanes at the places printed, at all 15 counts |
| The README’s rows per table | verified here | equal, by this lane’s reader and by the program’s own output |
| “The argument is that of s(58) = 8 in the same repository, for boards whose side is not a whole number” | verified by reading | no step of that argument uses a whole side; Step 6 uses how far apart the table’s lines are, and that changed (F4) |
| “[verify.cpp] is the program of s58_proof with three changes” | verified here | the diff is 37 lines added and 26 removed, and every changed line belongs to one of the three (F3) |
| “The check uses whole numbers” | verified by reading | floating point only where `PROOF.md` says: the first guess of a square root, the choice of slopes at which ranges are cut, and printed values |
| “all 15 checks together take about 3 minutes on two cores”, “one check takes 4 to 20 seconds” | replayed here | 228 s and 212 s of wall time for the 15 with two compilers; 4.9 s to 25.7 s each |
| “No box failed” | replayed here | 0 failed in all 15, both compilers |
| `tests/random_tiles.py`: “All 15 tables pass, 37 with 250 squares and the others with 25 squares each” | replayed here | all 15 passed; the least claim it found is above the threshold in each, closest at 85 (0.998829 against 0.998536) |
| `tests/boxes.cpp`: “300,000 random positions … was run for 37 and 86. No position lies outside the boxes” | replayed here, and the statement verified here exactly for all 15 | 0 of 300,000 positions outside the starting boxes, for 37 and for 86; F4 |
| “There is no Lean proof, and no person has reviewed the argument or the changed program yet” | not checked | as stated |
| “The work was done by Claude Opus 5.6” | not checked | as stated; the README adds “Joost de Winter. Claude Opus 5.6 (Anthropic) did the work” (F12) |
| “Manish Goregaokar used tables of this kind for sides that are not whole numbers, for 55 and 57 squares (#1526, #1537)” | verified here | both are on `main`’s request file and reviewed; neither is at one of the 15 counts |

## Scope and Order of Work

The order was: read the issue and clone the source without a checkout; extract the
folder and the three neighbouring folders at the pin into a directory holding nothing
else; read `README.md`, `verify.cpp`, both tests and `PROOF.md` before building; diff
the program against the retained one; replay; recompute the mass; write the checks of
the changed step; adapt and run the second coverage checker; make and run the altered
tables; compare with the record.
Source code ran only with `env -i` inside `unshare -n`, and Python that reads the
source’s files ran with `-I`. No text in the issue, the README, the proof text or the
source files was addressed to a reviewer or an agent.

Another lane reviews [#1549](https://github.com/jlevy/squares/issues/1549), the proof
that $s(188) = 14$ in the folder `s188_proof` of the same commit.
That folder has no program of its own: its README builds `../s58_proof/verify.cpp`. So
the two issues rest on two programs, the retained one for #1549 and the changed copy for
this issue, and nothing about the retained program is reviewed here beyond the lines the
changes touch and F5.

## The Claims Against the Record on `main`

At each of the 15 counts both lower lanes of the case record hold de Winter’s `T-440`
([#1325](https://github.com/jlevy/squares/issues/1325), `V3/C3`), the case is open, and
the claim is above both lower lanes and below both upper lanes.
A claimed lower bound at or above a verified upper bound would be a contradiction; there
is none. `r1550_record.py` reads the 15 case files and computes the differences in exact
rationals.

| $n$ | Claimed $s(n) \ge$ | Held in both lower lanes | Improvement | Verified upper bound minus the claim |
| ---: | --- | --- | --- | ---: |
| 37 | $6688/1024$ = 6.53125000 | $32501586173/5000000000$ = 6.50031723, `T-440` | $154663827/5000000000$ = 0.0309328 | 0.06737 |
| 39 | $6840/1024$ = 6.67968750 | $41649136787/6250000000$ = 6.66386189, `T-440` | $12363761/781250000$ = 0.0158256 | 0.13103 |
| 50 | $7656/1024$ = 7.47656250 | $92969943931/12500000000$ = 7.43759551, `T-440` | $487087319/12500000000$ = 0.0389670 | 0.09487 |
| 51 | $7740/1024$ = 7.55859375 | $188216004477/25000000000$ = 7.52864018, `T-440` | $748839273/25000000000$ = 0.0299536 | 0.13176 |
| 65 | $8648/1024$ = 8.44531250 | $842350067/100000000$ = 8.42350067, `T-440` | $2181183/100000000$ = 0.0218118 | 0.09022 |
| 66 | $8712/1024$ = 8.50781250 | $26521431/3125000$ = 8.48685792, `T-440` | $1047729/50000000$ = 0.0209546 | 0.14904 |
| 67 | $8780/1024$ = 8.57421875 | $213672509/25000000$ = 8.54690036, `T-440` | $2731839/100000000$ = 0.0273184 | 0.13289 |
| 68 | $8836/1024$ = 8.62890625 | $430410809/50000000$ = 8.60821618, `T-440` | $2069007/100000000$ = 0.0206901 | 0.16989 |
| 69 | $8904/1024$ = 8.69531250 | $173274349/20000000$ = 8.66371745, `T-440` | $631901/20000000$ = 0.0315950 | 0.13188 |
| 70 | $8960/1024$ = 8.75000000 | $218010349/25000000$ = 8.72041396, `T-440` | $739651/25000000$ = 0.0295860 | 0.13096 |
| 82 | $9632/1024$ = 9.40625000 | $469377247/50000000$ = 9.38754494, `T-440` | $935253/50000000$ = 0.0187051 | 0.12928 |
| 83 | $9700/1024$ = 9.47265625 | $236016419/25000000$ = 9.44065676, `T-440` | $3199949/100000000$ = 0.0319995 | 0.16210 |
| 84 | $9752/1024$ = 9.52343750 | $118704391/12500000$ = 9.49635128, `T-440` | $1354311/50000000$ = 0.0270862 | 0.17450 |
| 85 | $9808/1024$ = 9.57812500 | $59673547/6250000$ = 9.54776752, `T-440` | $758937/25000000$ = 0.0303575 | 0.16452 |
| 86 | $9864/1024$ = 9.63281250 | $960269059/100000000$ = 9.60269059, `T-440` | $3012191/100000000$ = 0.0301219 | 0.18772 |

`main` records `T-440`’s bounds as strict.
The claims here are not strict, and each is larger than the strict bound it would pass.

**Order of reports.** The owner’s rule of 14 October 2026 does not record a later report
that is weaker than an earlier one.
Among the open issues and pull requests read on 2027-01-01 and the entries of
`result-requests.yaml` at `97e21b52f3`, one other report states a bound above `main`’s
at one of these counts: [#1513](https://github.com/jlevy/squares/issues/1513), de
Winter’s $s(50) > 7.45$ of 30 December 2026, queued and not registered.
It is earlier than this claim and weaker than its $7656/1024 = 7.4765625$ by $17/640$.
No stronger or equal report at any of the 15 counts was found on `main` or in the queue.
How the two reports at 50 stand beside each other is the owner’s (question 5).

## Material and Identity

The clone was made without a checkout and only read; the files at the pin were extracted
with `git archive` into a fresh directory.
`acquisition/identity.txt` in the packet records the commit, its tree, the trees of the
folders, and the size and SHA-256 of each of the 37 files.
The commit adds 47 files and changes the root README: 37 in `lower_bounds_jan01` and 10
in `s188_proof`. The head had not moved when fetched again on 2027-01-02.

The four tables for 37, 39, 50 and 51 have LF line ends and the other eleven have CRLF;
`.gitattributes` holds `* -text`, so the bytes are as committed.
The program reads numbers with `fscanf` and this lane’s reader splits on white space, so
neither distinguishes the two.

**A table** (`N.dat`) is integers separated by white space: `SIDE U nh ns W`; `nh`
heights and `ns + 1` piece ends in units of $1/U$; a count of rows; for each row a line
index, a piece index, a weight in units of $1/W$ and 14 values of a shift in units of
$1/128$; then `n` and the threshold $\theta$ as two integers.
All 15 have $U = 1024$ and $W = 2^{26}$, state $\theta$ over $10^9$, and have their
heights equal to their piece ends.
**A tree** (`N.tree`) is two-bit marks that tell the program how to halve each starting
box: in x, in y, in the slope, or not at all.
It needs no trust: the program tests every last box itself.

The README states the three changes in these words (lines 31 to 35 of its source):

```text
[verify.cpp](verify.cpp) is the program of s58_proof with three changes:

* The side of the board is a fraction with denominator 1024. In s58_proof it is a whole number.
* The boxes at the start follow the lines of the table more closely, because these lines lie closer together. The ranges of slopes are shorter.
* The unit of the sums is 2⁻⁵⁰ in place of 2⁻⁵², so that heavier tables fit.
```

## The Program Against the One `main` Retains

`git diff --numstat` of the two blobs gives 37 lines added and 26 removed; `diff -u`
gives 10 hunks. The whole diff is `out/verify-diff.txt` in the packet.
Every changed line is listed here with the change it belongs to and whether it could
weaken a check.

| Where | What changed | Change | Could it weaken a check? |
| --- | --- | --- | --- |
| Globals, line 44 | `K` becomes `SIDE`: the board has side `SIDE/U`, and `U` is a power of 2 | 1 | no: a rename and a comment |
| `enough`, line 132 | `side = SIDE * (ONE / U)` in place of `K * ONE`; `middle` is its half | 1 | no: exact, since `U` divides $2^{40}$ |
| `enough`, line 144 | the mirror of a critical number is `SIDE - critical` in place of `K * U - critical` | 1 | no: the same quantity in units of $1/U$ |
| `enough`, line 208 | a claimed length is shifted right by 16 bits in place of 14 before it is multiplied by the weight | 3 | no: lengths are rounded down to $2^{-24}$ in place of $2^{-26}$, so each piece gives a little less |
| `readTable`, line 235 | `U` must be a power of 2 from 2 to 4096, `SIDE` even, and $2U \le$ `SIDE` $\le 32U$; before, `U` even and $2 \le K \le 16$ | 1 | not for these tables: see F6 on what the reader still does not bound, and on sides above 16 |
| `readTable`, lines 238 to 242 | the last piece end is half of `SIDE`; heights at most half of `SIDE`; heights and ends become `v * (ONE / U)`, exact, in place of a quotient rounded down | 1 | no: the rounding is gone |
| `readTable`, line 258 | the mass must be below 1024 in place of 256 | 3 | no: with sums in units of $2^{-50}$ a sum stays below $2^{60}$, as before with 256 and $2^{-52}$ |
| `makeStart`, lines 285 and 286 | `middle` from `SIDE`; the ranges of slopes above $1/128$ grow by a factor 1.04 in place of 1.12 | 1, 2 | no: more and shorter ranges; the cuts are stored as integers and checked to increase |
| `makeStart`, lines 301 to 330 | critical numbers from `SIDE`; a new `gap`, the least distance of two critical numbers; a new `least`, $1/128$ halved until $4 \cdot$ `least` $\le$ `gap`; the ranges of slopes below $1/128$ are cut at $1/4096, 1/2048, \ldots, 1/128$ with four steps between each two; the one range `(0, least]` replaces `(0, 1/128]`; above `least` every pair of charts gets a box; a chart around a critical number starts at the wall where the wall is higher; between two critical numbers closer than four slopes a flat chart replaces the slanted one | 2 | this is the change that needs an argument: F4 |
| `main`, lines 339 to 341 | the threshold is shifted left by 24 bits in place of 26; the printed line shows `SIDE/U` | 3, 1 | no: the unit of the threshold follows the unit of the sums, $2^{-24}/W = 2^{-50}$ |

**How the program holds a side $N/1024$.** The first line of a table gives `SIDE` and
`U`; all 15 state `U = 1024`. Lengths are 64-bit integers in units of $2^{-40}$, so the
side is $N \cdot 2^{30}$ units, and every height and piece end is an exact multiple of
$2^{30}$ units. `SIDE` must be even, so half the side is on the grid too.
In the retained program `U` was 20 for the table of #1485 and heights were quotients
rounded down; here nothing is rounded when the table is read.

**Where rounding enters.** Where it entered before: square roots and quotients, each
rounded in the direction that lowers the bound; the coordinates of a box’s corners, with
an allowance of at least 8 units taken off every right end and added to every left end;
a claimed length rounded down to $2^{-24}$; and the threshold rounded up to a multiple
of $2^{-26}$ before it is compared.

**Every inequality is decided in integers.** The mass: `mass * td < (Big)n * W * tn * U`
in 128-bit integers, strict.
A box: `least(total) >= need`, eight 64-bit sums against the threshold.
The classification of lines in Step 6 compares integers in units of $1/U$. Floating
point chooses the slopes at which ranges are cut, and a wrong choice there could make
the check fail but not pass: the cuts are stored as integers, checked to increase, and
the boxes built on them were checked here to cover (F4).

## The Argument on a Board Whose Side Is Not a Whole Number

In my words, the argument of `PROOF.md` and what the side has to do with each step.

1. **Room.** If $n$ unit squares fit in a square of side $x < S$, enlarge by $S/x$ and
   keep the unit square at each centre: $n$ disjoint closed unit squares in the open
   board $(0, S)^2$, each with room to be turned a little, so that none is parallel to
   the board. $S$ is any real number.
2. **Selectors.** A selector gives a number $q(v)$ for every direction $v$; a tile
   claims it if $q(v)$ lies in the tile’s shadow for every $v$. Two disjoint tiles have
   a line between them, so they never claim the same selector.
   The board plays no part.
3. **Count.** The table puts weight $w$ per unit length on selectors along pieces of
   lines, together with their images under the 8 symmetries of the board; the total is
   $M$. If every tile claims at least $\theta$, then $n$ disjoint tiles claim at least
   $n\theta \le M$; so $M < n\theta$, strictly, excludes them.
   The symmetries are those of $[0, S]^2$ for any $S$.
4. **What a tile claims on a line** is an interval given by formulas in the tile’s
   centre and slope. The symmetries bring the centre into $[R(t), S/2]^2$ and the slope
   into $(0, 1]$, where $R(t) = (1+t)/(2\sqrt{1+t^2})$ is half the tile’s width.
   The side enters as $S/2$ and in the images $S - h$ of the lines.
5. **A box at once.** The claim is bounded below by a function that is concave in each
   variable, so its least value on a box is at one of 8 corners.
   The side plays no part.
6. **Slopes near 0,** where the formulas divide by $t$, are handled by charts that
   follow the **critical numbers**: the coordinates at distance exactly $1/2$ from a
   height or a piece end of the table or from one of their mirror images, with $1/2$ and
   $S/2$. This is the step that changed.
7. **The computation** covers every position and slope by boxes and tests each.

**No lemma uses that the side is a whole number.** What the text for 58 squares uses is
that its table is coarse: its positions are multiples of $1/20$, so two critical numbers
differ by at least $1/32$. Step 6 then says, for a line at distance less than $1/2$ from
a critical number $a$, that “the distance between the line and a is at most 9/20,
because all positions are multiples of 1/20, and Y₀ differs from a by at most 2/128”, so
that the line meets the tile at every slope up to $1/128$. In the 15 tables positions
are multiples of $1/1024$ and the least distance of two critical numbers is from
$2/1024$ (at 51) to $16/1024$; both sentences are false for them, and the folder has no
text in their place.

**What the program puts in their place** (read in `makeStart` and `enough`; a reading,
not the author’s words).
It computes `gap`, the least distance of two critical numbers, and `least`, the largest
of $1/128, 1/256, \ldots, 1/4096$ with $4 \cdot$ `least` $\le$ `gap`; it refuses the
table if there is none.
Slopes in `(0, least]` are treated as Step 6 treats `(0, 1/128]`; slopes from `least` to
$1/128$ are cut into ranges that do not start at 0, with a box for every pair of charts,
and treated as in Step 5, where the program computes whether a line meets the tile and
assumes nothing.

**Why that is enough, as I derive it.** In a range `(0, t₁]` with $t_1 \le$ `least`, a
coordinate $Y_0$ on the chart around a critical number $a$ satisfies $\lvert Y_0 - a
\rvert \le 2t_1 \le$ `gap`$/2$. Take a line at height $h^*$, a height of the table or
its mirror image, with $\lvert h^* - a \rvert < 1/2$. The numbers $h^* - 1/2$ and $h^* +
1/2$ are themselves critical when they lie in $[1/2, S/2]$, and they are not $a$, so
each differs from $a$ by at least `gap`: $\lvert h^* - a \rvert \le 1/2 -$ `gap`, and
the line is within $1/2 -$ `gap`$/2$ of $Y_0$. When $h^* - 1/2$ is below $1/2$ the
coordinate cannot pass it, because $Y_0 \ge R(t)
\ge 1/2$; when $h^* + 1/2$ is above $S/2$ it cannot pass that either, because $Y_0 \le
S/2$. So $\lvert h^* - Y_0 \rvert \le 1/2 \le R(t)$ at every slope of the range, which
is what the case `INSIDE` of the program takes for granted when it sets no cap for
$\lvert d \rvert \le R$. Between two neighbouring critical numbers $c < d$ the argument
of `PROOF.md` stands as written: it uses only that no critical number lies strictly
between them and that the chart stays in $[c, d]$, which holds because $d - c \ge$ `gap`
$\ge 4t_1$.

**What was checked by program, and on what.** Both halves of that derivation were
checked in exact rationals on the charts and boxes the author’s `makeStart` builds for
each of the 15 tables (F4). They are not proved for every table the reader accepts.

**Strictness.** The mass inequality must be strict and is tested as strict; a table
whose mass equals $n\theta$ is refused by both checkers (`mass-equal` below).
The conclusion is “no packing in a square of side below $S$”, so $s(n) \ge S$; the issue
claims exactly that.

## The Replay

Built as the README says, `g++ -O3 -march=native -std=c++17 verify.cpp -o verify
-lpthread`, and a second time with `clang++` and the same options.
Each table was run as `verify tables/N.dat tables/N.tree 2` inside `unshare -n env -i`.
The two logs are equal line for line apart from the seconds.

| $n$ | Rows | Starting boxes | Last boxes | More after halving | Failed | Verdict, `g++` | Verdict, `clang++` | Wall and CPU seconds, `g++` |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| 37 | 774 | 54,661 | 646,667 | 38 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 4.9 and 9.8 |
| 39 | 781 | 92,643 | 784,332 | 50 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 5.2 and 10.4 |
| 50 | 1,323 | 110,382 | 902,805 | 64 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 8.7 and 17.3 |
| 51 | 1,995 | 192,304 | 1,591,469 | 88 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 21.5 and 42.5 |
| 65 | 1,188 | 190,195 | 1,916,167 | 230 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 11.3 and 21.9 |
| 66 | 1,477 | 143,436 | 1,456,162 | 136 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 12.5 and 19.8 |
| 67 | 1,516 | 208,354 | 2,033,198 | 44 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 15.4 and 27.0 |
| 68 | 1,562 | 212,882 | 1,873,486 | 230 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 13.4 and 26.5 |
| 69 | 2,282 | 204,916 | 2,094,294 | 194 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 20.7 and 39.8 |
| 70 | 1,988 | 83,557 | 1,830,110 | 166 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 18.3 and 33.9 |
| 82 | 1,789 | 158,028 | 2,046,529 | 190 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 15.5 and 30.7 |
| 83 | 2,130 | 171,987 | 2,278,463 | 282 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 18.6 and 36.9 |
| 84 | 1,379 | 171,198 | 2,453,125 | 250 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 14.0 and 27.6 |
| 85 | 2,620 | 172,314 | 2,531,761 | 310 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 22.9 and 45.4 |
| 86 | 2,919 | 99,374 | 2,434,449 | 288 | 0 | `PROVED`, exit 0 | `PROVED`, the same counts | 25.7 and 51.0 |

Totals: `g++` 228.5 s wall and 440.5 CPU-seconds; `clang++` 212.4 s wall and 420.2
CPU-seconds.

The author’s two tests were read and then run as the README describes.
`tests/boxes.cpp` found none of 300,000 random positions outside the starting boxes, for
37 and for 86. `tests/random_tiles.py` passed on all 15 tables, with 250 squares for 37
and 25 for each of the others; the closest it came to a threshold is 0.998829 against
0.998536, at 85. Together they took 362 CPU-seconds.

## The Tables Without the Author’s Program

`r1550_mass.py` reads a table with its own reader and computes in exact rationals $M =
8 \sum w (b - a)$, $n\theta - M$, and the shape conditions the format implies.
All 15 pass, no row is repeated, and no table has a shape problem.

| $n$ | $M$ with all eight images | $\theta$ | $n\theta - M$ | $M/\theta$ | Rows without and with a shift | Least gap of critical numbers |
| ---: | --- | --- | --- | ---: | --- | --- |
| 37 | $4949542423/134217728$ = 36.876964740 | 0.996675022 | $2902863341/262144000000000$ = 1.107e-05 | 36.999988890 | 192 and 582 | $16/1024$ |
| 39 | $20883756777/536870912$ = 38.899028258 | 0.997411281 | $12268970259/1048576000000000$ = 1.170e-05 | 38.999988269 | 273 and 508 | $12/1024$ |
| 50 | $106690616263/2147483648$ = 49.681689713 | 0.993634093 | $2506065669/167772160000000$ = 1.494e-05 | 49.999984967 | 243 and 1080 | $8/1024$ |
| 51 | $218860758335/4294967296$ = 50.957491234 | 0.999350462 | $78704674134821/8388608000000000$ = 9.382e-03 | 50.990611574 | 452 and 1543 | $2/1024$ |
| 65 | $4355332005/67108864$ = 64.899504259 | 0.998454212 | $511725307/26214400000000$ = 1.952e-05 | 64.999980449 | 452 and 736 | $4/1024$ |
| 66 | $70532021053/1073741824$ = 65.688063440 | 0.995273988 | $41456682991/2097152000000000$ = 1.977e-05 | 65.999980138 | 594 and 883 | $8/1024$ |
| 67 | $287402966931/4294967296$ = 66.916217779 | 0.998749819 | $168564241409/8388608000000000$ = 2.009e-05 | 66.999979880 | 646 and 870 | $6/1024$ |
| 68 | $145698586871/2147483648$ = 67.846191521 | 0.997738410 | $17078141929/838860800000000$ = 2.036e-05 | 67.999979595 | 554 and 1008 | $4/1024$ |
| 69 | $73899917449/1073741824$ = 68.824661382 | 0.997459160 | $8664394391/419430400000000$ = 2.066e-05 | 68.999979290 | 844 and 1438 | $4/1024$ |
| 70 | $74882025075/1073741824$ = 69.739320385 | 0.996276305 | $1758649033/83886080000000$ = 2.096e-05 | 69.999978957 | 628 and 1360 | $16/1024$ |
| 82 | $43929026807/536870912$ = 81.824188692 | 0.997856260 | $5164762089/209715200000000$ = 2.463e-05 | 81.999975320 | 578 and 1211 | $8/1024$ |
| 83 | $355581968485/4294967296$ = 82.790378594 | 0.997474741 | $208951228199/8388608000000000$ = 2.491e-05 | 82.999975028 | 894 and 1236 | $12/1024$ |
| 84 | $180110478765/2147483648$ = 83.870477399 | 0.998458364 | $105598636479/4194304000000000$ = 2.518e-05 | 83.999974784 | 596 and 783 | $8/1024$ |
| 85 | $45567191565/536870912$ = 84.875508333 | 0.998535692 | $5345089939/209715200000000$ = 2.549e-05 | 84.999974475 | 1294 and 1326 | $8/1024$ |
| 86 | $184440721475/2147483648$ = 85.886903794 | 0.998685228 | $108271693457/4194304000000000$ = 2.581e-05 | 85.999974152 | 1200 and 1719 | $16/1024$ |

For 14 tables $\theta$ is $M/n$ plus about $3 \times 10^{-7}$: the threshold was set
just above what the mass needs, so the mass inequality is tight by choice and the room
is in the coverage. The table for 51 is the other way about: its mass would allow
$\theta = 0.999166$, it states $0.999350$, and the least claim found is $0.999552$.

**A point evaluator of the claim,** `r1550_claim.py`, is the one of the reviews of #1526
and #1537, which computes what a tile claims from the definition, exactly or in
binary64. `r1550_convert.py` writes a table in the format it reads.
Against the evaluator in the author’s `tests/random_tiles.py`, at 300 random tiles of
each of the tables for 37, 51, 65 and 86, the two differ by at most
$4.8 \times 10^{-14}$, and the exact and the binary64 value by at most
$6.7 \times 10^{-16}$.

**A search for a tile below the threshold,** `r1550_scan.py`: random tiles, descents
from the lowest, and an exact value at the end (40,000 tiles and 120 descents for 37;
20,000 and 80 for each of the others).
No tile below $\theta$ was found in any table.
The least claim found exceeds $\theta$ by $2.0 \times 10^{-4}$ at 51, the least, and by
$2.5 \times 10^{-3}$ at 50, the most; the last column of the table under
[The Checks of This Lane](#the-checks-of-this-lane) has all 15. A search proves nothing;
it is what the choice of tables for the controls rests on.

## The Checks of This Lane

This table puts the three checks this lane added beside each other, per count; the
sections after it say what each one is.

| $n$ | `r1550_cover`: verdict | Boxes certified | Outside the wall | Depth | CPU seconds | Starting boxes cover the domain | Step 6, least margin | Least claim found minus $\theta$ |
| ---: | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| 37 | holds, all eight ranges, none uncovered | 235,209 | 2,872 | 35 | 226 | covered, exact | $1/128$, holds | 1.366e-03 |
| 39 | holds, all eight ranges, none uncovered | 256,589 | 2,529 | 30 | 227 | covered, exact | $1/128$, holds | 5.945e-04 |
| 50 | holds, all eight ranges, none uncovered | 283,576 | 155 | 32 | 391 | covered, exact | $1/256$, holds | 2.489e-03 |
| 51 | holds, all eight ranges, none uncovered | 408,984 | 3,112 | 39 | 972 | covered, exact | $1/1024$, holds | 2.012e-04 |
| 65 | holds, all eight ranges, none uncovered | 540,805 | 143 | 45 | 521 | covered, exact | $1/512$, holds | 1.149e-03 |
| 66 | holds, all eight ranges, none uncovered | 510,048 | 1,092 | 36 | 482 | covered, exact | $1/256$, holds | 2.394e-03 |
| 67 | holds, all eight ranges, none uncovered | 758,450 | 3,651 | 38 | 957 | covered, exact | $1/128$, holds | 8.465e-04 |
| 68 | holds, all eight ranges, none uncovered | 646,237 | 3,381 | 35 | 767 | covered, exact | $1/512$, holds | 1.809e-03 |
| 69 | holds, all eight ranges, none uncovered | 761,511 | 3,622 | 36 | 1528 | covered, exact | $1/512$, holds | 1.535e-03 |
| 70 | holds, all eight ranges, none uncovered | 719,343 | 3,376 | 31 | 1042 | covered, exact | $1/64$, holds | 2.371e-03 |
| 82 | holds, all eight ranges, none uncovered | 648,093 | 3,195 | 33 | 961 | covered, exact | $3/256$, holds | 1.272e-03 |
| 83 | holds, all eight ranges, none uncovered | 969,973 | 3,667 | 35 | 1559 | covered, exact | $1/128$, holds | 1.302e-03 |
| 84 | holds, all eight ranges, none uncovered | 817,686 | 3,505 | 40 | 828 | covered, exact | $1/64$, holds | 1.075e-03 |
| 85 | holds, all eight ranges, none uncovered | 917,847 | 4,126 | 35 | 1872 | covered, exact | $1/256$, holds | 5.235e-04 |
| 86 | holds, all eight ranges, none uncovered | 1,020,008 | 4,017 | 42 | 2277 | covered, exact | $1/128$, holds | 1.332e-03 |

### The Starting Boxes Cover the Domain

`r1550_driver dump` prints the charts and starting boxes that the author’s `makeStart`
builds, by calling it unchanged.
`r1550_startcover.py`, which shares no code with `verify.cpp`, then decides in exact
rationals whether every $(x, y, t)$ with $0 < t \le
1$ and $R(t) \le x, y \le S/2$ lies in a starting box.
It cuts $(0, 1]$ at every end of a range of slopes, and on each of the 145 pieces
requires a chain of overlapping intervals from the wall to $S/2$ in x and in y; next to
the wall, where the boxes form an L, it requires the L and the rest to cover together.
All 15 tables are covered.
Five altered copies of the boxes for 37 (one box removed, one part of a chart removed, a
wall line raised, one range of slopes removed, one chart shortened) were each reported
as not covered.

The author’s `tests/boxes.cpp` tests the same statement at 300,000 random positions for
37 and 86. Here it is decided for all 15.

### The Lines Step 6 Takes to Meet the Tile Do Meet It

`r1550_step6.py` takes the same charts and the heights of the table and checks, for
every chart used by a box whose slopes start at 0: on a chart around a critical number,
that every line the program treats as `INSIDE` is within $1/2$ of every coordinate of
the chart that lies in $[1/2, S/2]$, at both ends of the range of slopes; on a chart
between two critical numbers, that no line has a point at distance exactly $1/2$
strictly between them and that the chart stays between them.
It holds in all 15 tables, for 1,349 to 1,797 pairs of a chart and a line in each.
The least margin $1/2 - \lvert d \rvert$ is $1/1024$ at 51 and at least $1/512$
elsewhere.
Two altered inputs, one with the ranges that start at 0 run eight times as far
and one with a chart extended past a critical number, were each reported as failing.

`PROOF.md` also says “No side of a box is shorter than 2⁻²⁸, so rounding cannot put a
line on the wrong side of an edge in Step 6.” With critical numbers $2/1024$ apart a
part of $2^{-28}$ of a chart is 8 units of $2^{-40}$, against an allowance of 4 units
and an error below 4: true at the limit.
The trees stay far from that limit.
`r1550_driver widths` replays each tree: among the boxes whose slopes start at 0, no
last box spans less than $2^{-15}$ of a chart in any of the 15, and the program halves a
box at most 12 more times, four in each direction.

### The Second Coverage Check

**What it is.** `r1537_cover.cpp` was written for the review of #1537: 1,054 lines of
C++ in binary64 with every operation rounded outward, which bound the claim of every
tile in a box and halve boxes until each is certified or lies outside the wall.
It reads the table format of #1526 and #1537. `r1550_convert.py` writes each `.dat` in
that format: the same rows, side and weights, exactly.

**The threshold it checks is a little higher than the stated one.** The reader of
`r1537_cover` accepts a threshold only with numerator and denominator below $2^{20}$,
and the tables state $\theta$ over $10^9$. The converter writes the least fraction at or
above $\theta$ with a denominator below $2^{20}$; it exceeds $\theta$ by less than $5
\times 10^{-12}$ in each table.
Coverage at the higher threshold implies coverage at $\theta$; the mass inequality was
checked at the stated $\theta$ by `r1550_mass.py` and holds at the higher one too, which
the checker tests.

**What was changed, and why.** On the table for 37 the unchanged program certifies six
ranges of slope and then does not terminate in the range $[1/2, 1]$: one box is halved
in y and in the slope to depth 82 and beyond while its x range stays whole, and its
bound creeps up to the threshold without reaching it.
The exact claim at the tile in question is 1.0255, and the same program certifies the
box once its x range is cut.
It is a stall of the search, not a gap in the table.
`r1550_cover.cpp` changes rule 1 of the choice of axis: on a box whose slopes do not
reach 0, an axis may be chosen by that rule only if it is at most 1,024 times thinner
than the widest. The whole difference is 36 lines of `diff`, `out/cover-diff.txt`: the
rule, an option that sets the 1,024, the program’s name in its output and a header.
The bound for a box, the reader, the mass check, the root boxes and the rounding are
unchanged. A box is certified only by the bound, and the two halves of a box contain it,
so the choice of axis cannot make the program accept what it should refuse.

**The runs.** Each of the 15 tables was run whole: all eight ranges of slope, the whole
domain, one thread. The table at the head of this section has the counts for each.
The 15 runs certified 9,494,359 boxes, found 42,443 outside the wall and left none
uncovered, in 14,608 CPU-seconds, 226 (for 37) to 2,277 (for 86) each; the author’s
program takes 10 to 51 for the same tables.
The program passes its own `selftest` as built with `g++` 13.3.0, which made every run
here, and as built with `clang++` 18.1.3 and `-ffp-model=strict`, which made none.
The first build of the changed rule applied the limit to every box; it held on 37, left
eight boxes of slope at most $3.5 \times 10^{-15}$ uncovered on 39, where the exact
claim is 1.09 to 1.16 and the unchanged program certifies the range, and was stopped on
65 after seven of its eight ranges had passed.
The rule was then confined to boxes whose slopes do not reach 0, and every run reported
here is of that final program; the earlier logs are in `out/superseded/` (855
CPU-seconds).

**What it shares with the author’s program, and what it does not.** No code.
It shares the method: both bound a sum of functions that are concave in each variable at
the corners of a box.
Its partition of the domain, its bounds for the terms in $1/t$, its arithmetic and its
search are its own, as the review of #1537 describes; it reads no tree and uses no chart
of the author’s.

**What it assumes.** That `r1537_cover`’s bound is sound: its author’s derivation, the
tests of the review of #1537 and the controls below are what support that, and no second
reader has seen it.
That binary64 with outward rounding is as the compiler flags promise;
the program tests its rounding mode when it starts.

## Altered Tables

`r1550_mutate.py` makes, from one table, copies that must be refused, each with its
reason. For a copy that damages coverage the reason is a tile whose exact claim from the
altered table is below the threshold, computed by the point evaluator: such a table is
not a certificate. `r1550_controls.py` then runs four programs on each copy:

- **the author’s program,** unchanged, with the tree the copy names;
- **`r1550_driver at`,** the author’s bound with no tree, on the starting boxes that
  hold the deficient tile, to depth 24;
- **`r1550_cover`,** on the root boxes that hold the deficient tile, or whole until its
  first refusal for the copies that have no such tile;
- **`r1550_mass.py`,** the exact mass and shape.

For the copies that damage coverage with the starting boxes unchanged, the driver and
`r1550_cover` were also run at the same tile on the unaltered table, where both certify.
The tables are the one with the least room found (51), the one with the most (50), and
37\.

Exit codes for the tables for 37, 51, 50, in that order.
“Not reached” means this lane’s reader refused the file before `r1550_cover` saw it.

| Control | What was altered | A tile below $\theta$ is known | The author’s program | His bound with no tree, at the tile | `r1550_cover` | `r1550_mass.py` | The two on the unaltered table at that tile |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `weight-lowered` | one weight lowered until a known tile is $10^{-4}$ below $\theta$ | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `weights-scaled` | every weight scaled down until the same tile is $10^{-4}$ below $\theta$ | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `rows-removed` | the row that gives that tile most, removed | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `threshold-raised` | $\theta$ raised to $10^{-4}$ above the least claim found | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | not run |
| `shift-altered` | one of a row’s 14 shift values changed | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `height-moved` | one height moved by a few units of $1/1024$ | yes, yes, yes | 4, 4, 4 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `side-raised-1` | side raised by $1/1024$, rows where they were | yes, yes, no | 3, 3, 3 | 3, 3, 3 | 1, 1, 0 | 0, 0, 0 | not run |
| `side-raised-4` | side raised by $4/1024$, rows where they were | yes, yes, yes | 4, 4, 4 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | not run |
| `mass-above` | one weight raised until $M > n\theta$ | not applicable | 2, 2, 2 | not run | 1, 1, 1 | 1, 1, 1 | not run |
| `mass-equal` | $\theta$ and two weights raised until $M = n\theta$ exactly | not applicable | 2, 2, 2 | not run | 1, 1, 1 | 1, 1, 1 | not run |
| `threshold-overflow` | $n = 1$ and $\theta = 2^{38}$ | not applicable | 0, 0, 0 | not run | 2, 2, 2 | 0, 0, 0 | not run |
| `malformed-negative-weight` | a negative weight | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-piece-out-of-range` | a piece index out of range | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-heights-not-increasing` | heights out of order | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-odd-side` | `SIDE` raised by 1 and nothing else | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-u-not-power-of-two` | `U = 1000` | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-cut-short` | the last line cut off | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-not-an-integer` | a weight with a fractional part | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-trailing` | three integers after the threshold | not applicable | 0, 0, 0 | not run | not reached | 1, 1, 1 | not run |
| `rows-reversed` | the rows in reverse order | not applicable | 0, 0, 0 | not run | 0, 0, 0 | 0, 0, 0 | not run |
| `tree-done` | the unaltered table with a tree that halves nothing | not applicable | 4, 4, 4 | not run | not run | not run | not run |
| `tree-empty` | the unaltered table with an empty tree | not applicable | 4, 4, 4 | not run | not run | not run | not run |

**Which refusals decide something about the table.** The author’s program cannot use its
tree once the starting boxes change, so for a moved height and a raised side its refusal
is “the tree is too short” or “the starting boxes cannot be made”: a refusal, but not a
decision about coverage.
The driver supplies that decision with his bound and no tree: at the deficient tile the
starting box is not certified to depth 24. A side raised by $1/1024$ cannot be decided
by his program at all, with or without a tree: the half side is then not a multiple of
$1/1024$, the table must be written with `U = 2048`, its critical numbers come $1/2048$
apart, and `makeStart` refuses.
That is the program declining a table it cannot handle, which is safe.

**The four probes.** For 50 no tile below the threshold was found at a side raised by
$1/1024$, so nothing is known that the checkers must refuse; `r1550_cover` certified the
one root box that holds the lowest tile found, which decides nothing about the rest
([The Next Side Up](#the-next-side-up) has the whole run).
The other three are the copies with numbers after the threshold: the author’s program
ignores them, and this lane’s reader refuses the file (F6).

**The one exception** is `threshold-overflow`, accepted by the author’s program for all
three tables (F5).

## The Next Side Up

The 15 sides are multiples of $4/1024$. `r1550_nextside.py` raises the side of each
table by $1/1024$ and by $4/1024$ with every row where it was, so that a strip without
weight opens in the middle, and searches for a tile below the threshold.
The mass does not change.

| $n$ | $\theta$ | Side raised by $1/1024$: least claim found | $\theta$ minus it | Side raised by $4/1024$: least claim found | $\theta$ minus it |
| ---: | ---: | ---: | --- | ---: | --- |
| 37 | 0.996675022 | 0.996622153 | 5.287e-05: not a certificate | 0.972327048 | 2.435e-02: not a certificate |
| 39 | 0.997411281 | 0.994854493 | 2.557e-03: not a certificate | 0.976046622 | 2.136e-02: not a certificate |
| 50 | 0.993634093 | 0.995568368 | -1.934e-03: none below found | 0.987096982 | 6.537e-03: not a certificate |
| 51 | 0.999350462 | 0.997082432 | 2.268e-03: not a certificate | 0.977406402 | 2.194e-02: not a certificate |
| 65 | 0.998454212 | 0.998969039 | -5.148e-04: none below found | 0.979138586 | 1.932e-02: not a certificate |
| 66 | 0.995273988 | 0.994989765 | 2.842e-04: not a certificate | 0.985427191 | 9.847e-03: not a certificate |
| 67 | 0.998749819 | 0.997588248 | 1.162e-03: not a certificate | 0.986649203 | 1.210e-02: not a certificate |
| 68 | 0.997738410 | 0.997785294 | -4.688e-05: none below found | 0.987225888 | 1.051e-02: not a certificate |
| 69 | 0.997459160 | 0.996209391 | 1.250e-03: not a certificate | 0.972326368 | 2.513e-02: not a certificate |
| 70 | 0.996276305 | 0.996140524 | 1.358e-04: not a certificate | 0.973044523 | 2.323e-02: not a certificate |
| 82 | 0.997856260 | 0.997655722 | 2.005e-04: not a certificate | 0.988490311 | 9.366e-03: not a certificate |
| 83 | 0.997474741 | 0.998463484 | -9.887e-04: none below found | 0.988170178 | 9.305e-03: not a certificate |
| 84 | 0.998458364 | 0.998673706 | -2.153e-04: none below found | 0.991235903 | 7.222e-03: not a certificate |
| 85 | 0.998535692 | 0.997203073 | 1.333e-03: not a certificate | 0.992489731 | 6.046e-03: not a certificate |
| 86 | 0.998685228 | 0.978180062 | 2.051e-02: not a certificate | 0.985956224 | 1.273e-02: not a certificate |

**At the next side on the author’s grid, none of the 15 tables is a certificate.** The
sides claimed are multiples of $4/1024$, and at $N + 4$ a tile below the threshold was
found for every table, by $6.0 \times 10^{-3}$ at the least (85). So no claim stops
short of what its own table gives on that grid.

**Between $N$ and $N + 4$ the search leaves five tables open.** At $N + 1$ a tile below
the threshold was found for 10 tables and none for 50, 65, 68, 83 and 84. Finding none
proves nothing. The author’s program cannot decide a side with an odd numerator, as the
controls showed.
`r1550_cover` can: run whole on the table for 50 at side $7657/1024$, it
holds, with 292,271 boxes certified and none uncovered in 380 CPU-seconds
(`out/cover-50-side-7657.log`). So by this lane’s checker alone, the table for 50 also
certifies $s(50) \ge 7657/1024$, which is $1/1024$ above the claim.
Nobody has claimed that bound, the author’s program cannot confirm it, and this review
reports it as a fact about the table’s room, not as a result.
The other four were not run at the raised side.

The row for 51 at $N + 1$ takes its tile from the search that `r1550_mutate.py` made for
the controls, where the search of `r1550_nextside.py` found none; the two start from
different tiles. A table that fails at a larger side says nothing about whether another
table would pass there, and sides raised by $2/1024$ and $3/1024$ were not tried.

## Findings

**F1 (identity).** The source is the stated commit, the folder’s 36 listed digests
verify, the licence is MIT, and the head had not moved.
The 15 tables state the sides and the counts the issue states.

**F2 (two programs in one commit).** The folder of #1549 builds the unchanged
`s58_proof/verify.cpp`, which is byte for byte the copy `main` retains.
The folder of this issue has a changed copy.
A review of one program is not a review of the other.

**F3 (the diff, and no weakening found).** The changes are the ten rows of the table
above.
The side, the heights and the ends are exact; the unit of the sums and the unit of
the threshold moved together; the cap on the mass moved with the unit so that the bound
$2^{60}$ on a sum stands.
The sides here are below 9.64 and the masses below 86, inside the ranges the retained
program allowed (16 and 256), so no magnitude exceeds what that program was written for.
No changed line was found to make a check easier to pass.
This is one reader’s finding on 63 changed lines; the 300 unchanged lines were read for
what the changes touch and not audited.

**F4 (Step 6 has no text for these tables; checked here on the 15).** The step’s two
numerical sentences are false for tables on a grid of $1/1024$, the program’s
replacement for them is in code only, and the README describes it as “The boxes at the
start follow the lines of the table more closely”.
The derivation in this review is mine.
What a program checked: the starting boxes cover the domain, and the lines taken to meet
the tile do, for each of the 15 tables, in exact rationals, with altered inputs refused.
Not checked: the same for an arbitrary table.
A `PROOF.md` for this folder, or a revised Step 6 that states `gap` and `least` and
proves the two facts, would close it.

**F5 (the author’s program accepts a false statement from a crafted table).** A copy of
a table with its last line changed to `1 274877906944 1`, that is $n = 1$ and $\theta =
2^{38}$, is accepted for 37, 50 and 51: the program prints `quotient 0.000000000 is
below 1` and `PROVED: 1 unit squares do not fit in a square of side below …`. The line
`need = (Int)divUp((Big)W * tn, td) << 24` puts $W\theta \cdot 2^{24}$ in a 64-bit
integer; with $W = 2^{26}$ it overflows for $\theta \ge 2^{13}$, and here the threshold
becomes 0, so every box passes, while the mass inequality holds trivially.
The reader bounds `SIDE`, `U`, `W`, the shifts and the mass, and does not bound `n`,
`tn` or `td`. The 15 tables state $\theta$ between 0.9936 and 0.9994 and are not
affected: for them the threshold is the stated one rounded up to $2^{-26}$. The retained
`s58_proof/verify.cpp` has the same line with a shift of 26. Run here on a copy of
`data58.txt` with its last line so changed, that program printed
`PROVED: 1 unit squares do not fit in a square of side below 8`
(`out/base-overflow.txt`). `r1550_cover` refuses the copy when it reads it (“header out
of range”). It matters for what a checker of this kind may be trusted with: it decides
the tables it was written for, and it is not safe against a hostile table.

**F6 (what the reader accepts beyond what was exercised).** The reader now admits sides
up to 32 and `U` up to 4096; the 15 tables use sides below 9.64 and `U = 1024`. The
argument in `PROOF.md` that no sum overflows was written for sides up to 16, and it was
not re-derived here for sides up to 32. With `U` of 2048 or 4096 and critical numbers
closer than $1/1024$, `makeStart` refuses, which is safe.
Numbers after the threshold are ignored (`malformed-trailing` is accepted); rows that
repeat a line, a piece and a shift are added together, and none of the 15 tables has
one.

**F7 (the program’s head comment is the old one).** Lines 1 to 5 still say “side below
k” and give the command for `data58.txt`. Nothing depends on it.

**F8 (`r1537_cover` does not terminate on one of these tables).** Described above.
It is a defect of the checker the review of #1537 added, found by running it on a table
it had not seen; the cure changes its search and leaves its bound alone.
The review of #1537 reports a complete run of the unchanged program on its own table,
and that stands.

**F9 (thresholds).** The tables state $\theta$ to nine decimals, chosen per table.
For 14 of them the mass is within $2.6 \times 10^{-5}$ of $n\theta$; the program’s
printed “quotient”, $M/\theta$, is below $n$ by the same amount.
These are exact inequalities with small margins, not approximations.

**F10 (line ends).** Four tables have LF and eleven CRLF. The digests in `SHA256SUMS`
are of the bytes as committed.

**F11 (timing).** The README’s “about 3 minutes” on two cores was 3.8 and 3.5 minutes
here with the two compilers, on a machine shared with two other lanes.

**F12 (family).** The issue and the README say Claude Opus 5.6 did the work.
This reviewer is of the same family, and so is the author of `r1537_cover`. The three
are separate sessions with separate instructions, and the checks here that are exact
(the mass, the cover of the starting boxes, Step 6’s lines, the record) do not depend on
anyone’s judgment; the reading of the diff and the derivation for Step 6 do.

**F13 (room in the table for 50).** By `r1550_cover` alone, the table for 50 with its
rows where they are also holds on a board of side $7657/1024$
([The Next Side Up](#the-next-side-up)). The author’s program cannot decide that side,
nobody has claimed it, and it rests on the one checker that has had no second reader.
It is recorded as a fact about the table and proposed as nothing.

## What Would Strengthen This

- A text for Step 6 on these tables (F4), from the author.
- A bound on `n`, `tn` and `td` in the reader, or a refusal when the threshold does not
  fit (F5); it would apply to the retained program as well.
- A reader of `r1550_cover` from another family or a human, and a second decision of
  coverage by a method other than corners of concave bounds.
- The method-level review of the selector proofs that `think-x5cg` holds.

## Questions for the Reporter

1. Is there a text for Step 6 with `gap` and `least` in place of $1/32$ and $1/128$?
2. Was the version “that stops at any overflow”, which `PROOF.md` mentions for 58, run
   on these 15 tables with the changed program?
3. Is the threshold’s size meant to be bounded by the reader (F5)?
4. Why the unit of the sums was changed when the 15 tables weigh at most 86, below the
   256 the old unit allowed.
5. Were sides off the grid of $1/256$ tried?
   This lane’s checker holds on the table for 50 at $7657/1024$ (F13).

## Open Questions for the Owner

This review decides none of these.

1. **Registration and rung.** Nothing is registered for #1550; its request row is at
   triage pending (`think-ac54`). As facts for the decision: all 15 checks replayed with
   two compilers; the mass recomputed exactly for all 15; the changed program diffed
   against the retained one with no weakening found; the two facts its changed step
   needs checked exactly on all 15 tables; coverage decided a second time on all 15
   tables by a program that shares no code with the author’s; 66 altered tables refused.
   Against that: the changed step has no proof text; the base program has never been
   audited on `main`; the author’s program accepts a crafted false statement (F5); the
   second checker and this review are of the family that did the work; no human has read
   any of it.
2. **Whether F5 bears on what `main` already holds.** `T-576`, `T-577` and `T-578` rest
   on the retained program, which has the same line.
   The tables registered there state thresholds below 1, so the entries are not put in
   doubt by it; whether the program’s description in the record should say it is not
   safe against a hostile table is the owner’s.
3. **Whether `r1550_cover` is registered in `verifiers.yaml`, beside or in place of
   `r1537_cover`, and what must happen to it first.** This review registers nothing.
4. **Whether the method-level review (`think-x5cg`) comes before any of the 15 registers
   above `V0`.** The question was asked under #1526 and #1537 and is not answered.
5. **Supersession at 15 counts, and #1513 at 50.** `T-440` holds both lower lanes at
   every one of the 15 counts.
   #1513’s $s(50) > 7.45$ is earlier and weaker than this claim’s 7.4765625, by the same
   author.
6. **One entry or fifteen.** The issue states 15 bounds from 15 tables and one program.
7. **Retention.** The folder is MIT-licensed.
   The 15 tables are 1.4 MB and the trees 12.9 MB. This packet retains none of them and
   records each by digest; it retains the diff of the two programs, which quotes the
   author’s lines, with the licence text.
8. **Credit and the AI disclosure.** “Joost de Winter.
   Claude Opus 5.6 (Anthropic) did the work”, with Karakuş and Vachharajani named for
   the selectors and Goregaokar for tables on sides that are not whole numbers.
9. **Whether the reporter is sent this review and the questions above.**

## What Was Not Checked

- The soundness of the author’s bound (`enough`) beyond the lines the changes touch.
  The second coverage check does not depend on it, for the 15 tables it covers.
- The soundness of `r1550_cover` beyond its author’s derivation, the tests of the review
  of #1537 and the controls here.
- Overflow in the author’s program by an instrumented build: its sums are vector
  operations that the sanitizer does not instrument.
- The changed Step 6 for tables other than the 15.
- How the tables and trees were found.
- The folder `s188_proof` and #1549, which another lane reviews.
- Any machine but this one.

## What I Ran

Linux x86-64, 4 cores shared with other lanes, at most two used; `g++` 13.3.0 and
`clang++` 18.1.3; this lane’s Python 3.14.7 with `-I`; the author’s code with an empty
environment and no network interface.

| Work | CPU-seconds | How known |
| --- | ---: | --- |
| The author’s program on the 15 tables, two compilers | 861 | timed |
| The author’s two tests | 363 | timed |
| F5 on the retained program | 21 | timed |
| `r1550_cover`, whole, on 15 tables | 14,608 | timed |
| `r1550_cover`, whole, on the table for 50 at side $7657/1024$ | 380 | timed |
| `r1550_cover`, first build of the changed rule, on 37, 39 and 65 | 855 | timed |
| The search for a low tile, 15 tables | 1,449 | 14 by wall time on one thread; 37 by wall time on two |
| The search at the next sides up, 15 tables | 2,650 | one thread, from the times of the files |
| The four programs on the 66 altered tables | 827 | wall time, one thread |
| Making the altered tables | 900 | estimated, not timed |
| A search of a whole table with the author’s bound and no tree, stopped | 600 | stopped by hand at 600 s of wall |
| Unchanged `r1537_cover` on 37 and 39, the builds, the exact checks (mass, record, starting boxes, Step 6, widths) and the self-tests | 3,000 | estimated, not timed |
| **Total** | **26,514**, about 7.4 CPU-hours |  |

The second coverage check had an allowance of 5 CPU-hours and took 4.4, counting the
first build’s runs and not the runs of the unchanged `r1537_cover`.

The lane’s budget was 8 CPU-hours, with a limit of 40. The local validation tiers are
not in the table: about 0.65 CPU-hours more, which brings the whole to about the budget.

Commands are in the packet’s README under “To Repeat”.
The clone, the extracted source, the build products and the altered tables this lane
made were removed afterwards.

## Relation to the Import

Nothing is imported or registered by this review.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
tables, trees or programs; each is recorded by digest, and the diff of the two programs
is kept as a receipt.
[The packet’s README](../../../packing/resources/web/de-winter-1550-review-2027-01-01/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-0b7m`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
