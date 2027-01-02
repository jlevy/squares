# De Winter’s Claim That $s(188) = 14$ by a Table of Shifted Directional Selectors (#1549): Stage 4 Review With a Replay, an Audit of the Argument, a Second Coverage Checker and 30 Controls

**Date:** 2027-01-01 to 2027-01-02 UTC. **Subject:** issue
[#1549](https://github.com/jlevy/squares/issues/1549) (“s(188) = 14, so s(k² − 8) = k
for every k ≥ 14”), filed 2027-01-01T22:24:40Z by Joost de Winter (`JoostdeWinter`),
open with the label `intake` and no comment when read at 23:48Z. It is the case $k = 14$
of $s(k^2 - 8) = k$, by the method of his
[#1485](https://github.com/jlevy/squares/issues/1485) ($s(58) = 8$) and
[#1486](https://github.com/jlevy/squares/issues/1486) ($s(93) = 10$, $s(217) = 15$). The
issue credits Hakan Karakuş ([#1333](https://github.com/jlevy/squares/issues/1333)) and
Poojan Vachharajani ([#1444](https://github.com/jlevy/squares/issues/1444)) for
developing directional selectors further, says “The work was done by Claude Opus 5.6”,
and says “There is no Lean proof, and no person has reviewed the argument yet.”

**The material is public and was read.** The folder the issue pins holds a table and a
list of boxes. It has no checking program and no proof text of its own: both are the
files of the folder for 58, which `main` already retains byte for byte and had not run
or audited.

| Pinned object | Identity |
| --- | --- |
| The source | [JoostdeWinter/square-packing@1b8f6002](https://github.com/JoostdeWinter/square-packing/tree/1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa/s188_proof), commit `1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa` (2027-01-01T22:23:55Z, the 157th commit, one author, no trailer), tree `3ff79d1d0042db267cbff388c4a1dc8c5178ea5a`; MIT, stated by `s188_proof/LICENSE` (SHA-256 `324f918c…9c7a`), which is the root `LICENSE` |
| The folder | `s188_proof/`, tree `ec7aaca95967d922c50bb6527546becfc72235c6`, ten files, 9,125,438 bytes |
| The table | `s188_proof/data188.txt`, 516,033 bytes, SHA-256 `aec1f3f66473cf6bceaeedb04d8598d97fdccd0e3dd6b50121940e68a934864d` |
| The list of boxes | `s188_proof/tree188.bin`, 8,518,502 bytes, SHA-256 `6adb9d5b3875a2e7a90a1011e7e10b686cd82d9ddee3f897791017e18ce0b826` |
| The folder’s notes | `s188_proof/README.md` `7ab072d1…e16e`; `SHA256SUMS` `7303e953…8a4f`, nine entries |
| The checking program | `s58_proof/verify.cpp`, 360 lines, SHA-256 `e35ae52f2bd22bb95aab02b8be57f9b313d037b364e8d4fe10a65e81399eba18`, unchanged since the source’s commit `ce10ef4` of 2026-12-28 |
| The proof text | `s58_proof/PROOF.md`, 178 lines, SHA-256 `cf87cddd8e35e647447e760449e8e1d94f9109a451e0f7816ae9191cf9aed515`, unchanged since commit `3b869ec` of 2026-12-28; written for 58 squares and side 8 |
| The head when read | the pin itself, on 2027-01-01 and again on 2027-01-02 |

**Reviewed at:** `main` at `f2d21db0b5`, merged with `main` at `8b3b4e5eb2` before the
last push.
That merge brings the issue’s row in `result-requests.yaml`, at triage pending
under bead `think-60an` with nothing retained or registered, and no review of it.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 review lane `lane-r1549` (bead `think-fsvg`). The issue says a Claude model
did the reporter’s work, so this reviewer is of the same system family as the producer’s
assistant (F12). The coverage checker this review runs is the one this reviewer wrote
for the review of #1537, adapted in this session to de Winter’s format after reading his
proof text and program.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1549-review-2027-01-01/`](../../../packing/resources/web/de-winter-1549-review-2027-01-01/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit, order
or novelty.

## Verdict

**The computation the claim rests on reproduces here in full, with two compilers.** De
Winter’s `verify.cpp`, unmodified, built as the folder’s README says and run on one
thread with no network and an empty environment, tested 17,058,870 boxes, halved 8,710
more, found none that fails, and printed
`PROVED: 188 unit squares do not fit in a square of side below 14`, with `g++ 13.3.0`
and with `clang++ 18.1.3`. The box count equals the issue’s. The table and the list of
boxes are the stated files.

**The arithmetic of the count is exact and strict in the right direction.** The table
weighs $M = 31496354657/167772160 = 187.7329031050\ldots$ with all eight images.
The threshold is $\theta = 998579572/10^9$, and $188\,\theta = 11733309971/62500000 =
187.732959536$ exactly.
So $M < 187.732904 < 187.732959 \le 188\,\theta$, each comparison as the issue states
it, and $188\,\theta - M = 5.64 \times 10^{-5}$. The same table proves nothing for 187
squares.

**The program is the one `main` retains for 58, 93 and 217, and no check in it was
weakened, because no byte of it differs.** The folder for 188 adds a table and a list of
boxes and nothing else that is checked.
Before this review and the review of #1550, written beside it, nothing on `main` had
read or run that program.
I read its 360 lines against the proof text and found no step that fails for side 14 and
no defect that affects the verdict on this table (F6, F7). The other review found one
that a crafted table can use (F16).

**What the program enforces is two inequalities; everything that turns them into
$s(188) \ge 14$ is proved in text only.** It enforces $M < n\theta$ in exact integers,
and that a number it computes at the eight corners of every box is at least $\theta$.
That a packing in a smaller square gives 188 disjoint tilted tiles, that two disjoint
tiles share no selector, that 18 directions decide a claim, that the corner numbers
bound the claim of every tile in a box, and that the boxes cover every tile: these are
Steps 1 to 6 of `PROOF.md` and the reading of the program against them.
There is no formal proof, as the issue says.
I checked each step by hand and give the result step by step under
[The Argument](#the-argument).

**Coverage was also decided here, over the whole domain, by a second program that shares
no code with de Winter’s.** `r1549_cover`, this lane’s adaptation of the checker it
wrote for #1537, reads the table and nothing else of the source.
It certified every one of its own 343,988 root boxes, with 11,757,903 certified boxes
and none uncovered, in eight runs, one for each range of slope, that together are the
whole domain.
So the statement that every tilted unit square in the board claims at least
$\theta$ rests on two programs that agree.
The eight runs were made with three builds of the program, because its search twice
failed to end and was changed; what certifies a box is the same in all three (F15).

**That second decision has one author and no reader, and its author is of the producer’s
system family.** `r1549_cover` is 1,168 lines by this reviewer, who had read de Winter’s
proof text and program first.
It shares the mathematics of Lemmas 2 and 3. An error there would be common to both
programs. What tests it: on 600 boxes its bound never exceeds the claim an exact
evaluator finds inside, and it refuses every one of 30 controls that are not
certificates, 12 of them at the very tile the evaluator names (F5, F9).

**No control was accepted by a checker it was put to.** There are 28 altered tables and
two changes of the side: weights lowered, a row removed, the directions of a row
mirrored, shift values altered, a piece and a height moved, the mass pushed over the
threshold, the threshold and the count changed, and twelve malformed tables.
`r1549_cover` refuses all 30. De Winter’s checker refuses the 21 tables put to it: 12
when read, 6 at the mass, and 3 in complete runs, for a row removed, a weight lowered
and a row’s directions mirrored.
Seven further tables that damage coverage were not put to his checker, because a table
that fails costs it up to twice a complete run, and his format cannot state the two
sides (F9).

**One table that this review did not make is accepted by de Winter’s program though it
is not a certificate.** The review of #1550 found that `s58_proof/verify.cpp`, the
program used here, prints `PROVED` for a table whose last line is changed to $n = 1$
with threshold $2^{38}$: the threshold overflows a 64-bit integer and becomes 0. The
table for 188 states a threshold below 1 and is not affected.
That finding is cited here and was not repeated on this table.
`r1549_cover`, given the same change made to the table for 188, reads the threshold as
$2^{38}$ and certifies nothing at the two root boxes tried (F16).

Nothing found blocks the claim.
What remains is that it has no formal proof and no human reader, that both coverage
programs follow one method, and that the producer’s assistant and this reviewer are of
one system family.

## Claims by Status

*Verified here* means decided by this lane’s own program or by exact arithmetic done
here.
*Replayed here* means the reporter’s program, read first, was run here and gave the
stated result. *Verified by reading* means read in the source at the pin, or proved by
hand here, and checked by no program.
*Not checked* means stated by the reporter and not examined beyond that.

| Claim of issue #1549 or of the folder’s README | Status | Result |
| --- | --- | --- |
| “188 unit squares do not fit in a square with a side below 14” | mass verified here; coverage replayed here with the reporter’s program under two compilers, and verified here by this lane’s second program, `r1549_cover`; the deduction from the two verified by reading, with no formal proof | F1, F3, F4, F6 |
| “The 14 × 14 grid with eight cells left empty holds 188 unit squares, so s(188) = 14” | verified here | $196 - 8 = 188$; `main` holds 14 as the verified upper bound (`E-basic-grid-upper`) |
| “The earlier lower bound was 13.96228 (#1461)” | not the record’s | both lower lanes of `packing/frontier/n-188.md` hold $139523/10000 = 13.9523$ (`T-457`, `V3/C3`); $13.96228$ is the figure of `T-550` (#1461), which stands at `V0/C0` and is in neither lane |
| The repository, the pin and the folder | verified here | the pin is the head; `sha256sum -c SHA256SUMS`, 9 of 9 |
| “The argument and the program are the same as for s(58) = 8, s(93) = 10 and s(217) = 15 in the same repository” | verified here | `s188_proof` has neither; `s58_proof/verify.cpp` and `PROOF.md` are the bytes `main` retains (F2) |
| “Two unit squares that are apart never claim the same selector” | verified by reading | Lemma 1, a separating line; tested here on ten known packings (F10) |
| “Every tilted unit square in the 14 × 14 board claims at least 0.998579572” | replayed here; verified here by `r1549_cover` | the least exact claim found by search is $0.999927313$ (F8) |
| “so 188 squares would claim at least 187.732959” | verified here | $188\,\theta = 187.732959536$ exactly |
| “The whole table weighs less than 187.732904” | verified here | $M = 187.732903105020523\ldots$ |
| “8,995” rows | verified here | 233 with no shift, 8,762 with one |
| “The check uses whole numbers” | verified by reading | floating point in three places, none in a comparison: the first guess of a square root, the choice of the slopes where ranges are cut, the printed values |
| “tests 17,058,870 boxes” | replayed here, and the list verified here as a structure | 43,733 complete trees, 17,058,870 last boxes (F3) |
| “takes about 10 minutes on one processor core” | replayed here | 659 CPU-seconds with `g++`, 623 with `clang++` |
| “It passed with g++ and with clang” | replayed here | both exit 0 |
| “317 s” and “302 s” with 2 threads | not checked | one thread here |
| “There is no Lean proof, and no person has reviewed the argument yet” | as stated | nothing in the folder says otherwise |
| “With this case, s(k² − 8) = k holds for every k ≥ 14” | not checked | the ten other cases as `main` holds them are under [The Family](#the-family-on-main); seven of the nine counts below $k = 24$ rest on reports at `V0/C0` |
| “For 183 squares the sum is 183.930” (README, the source’s `packings.py`) | verified here with this lane’s evaluator | $183.930053$ (F10); the source’s test was not run |
| “The least claim found is 1.000176” (README, `random_tiles.py`) | not run; a lower claim was found here | $0.999927313$, still above the threshold (F8) |
| “The check fails for each of 40 tables with one row left out, and for a threshold that is 0.0005 larger” (README, `boxes.cpp`) | not run | this review’s own controls are under [Controls](#controls) |
| “The work was done by Claude Opus 5.6” | not checked | as the issue states it (F12) |
| “Directional selectors were developed further by Hakan Karakuş (#1333) and Poojan Vachharajani (#1444), and the README credits them” | verified by reading | the README’s credit line and the last section of `PROOF.md` |

## Scope and Order of Work

1. **Before the source was cloned** the lane read the issue as data, the Stage 4 section
   of `result-import.md`, the case file for 188, the register entries of the family, the
   packet `main` retains for 58, 93 and 217, what bead `think-x5cg` records, and the
   review of #1537 with its packet.
2. **Custody, with nothing run.** The repository was cloned without checkout and the pin
   checked out into a fresh directory; file list, sizes, digests, licence, `SHA256SUMS`,
   the history of the two shared files and the comparison with `main`’s copies were
   read.
3. **The program and the proof text were read in full** before anything was built.
4. **The replay**, with `g++` and later with `clang++`.
5. **The table without the program**: exact arithmetic, the evaluator’s self-tests, a
   search for a tile of least claim, and the known packings.
6. **The second checker.** `r1537_cover.cpp` was adapted to this format, tested against
   the evaluator on boxes, and then run.
7. **Controls.** 28 altered tables and two changes of the side through this lane’s
   checker; 21 of the tables through de Winter’s.
8. **The audit of the argument**, step by step against the program, written down last.

Every run of de Winter’s program used his unmodified source, his table and his list of
boxes. No copy of `verify.cpp` was changed.

## The Claim Against the Record on `main`

At `main` the case file `packing/frontier/n-188.md` has status open.

| Lane | Value | Entry |
| --- | --- | --- |
| Reported upper bound | $14$ | the trivial grid, `[Kingbird]`, witness `W-known-best-n188` |
| Verified upper bound | $14$ | `E-basic-grid-upper` |
| Reported lower bound | $139523/10000 = 13.9523$, strict | `T-457` (`V3/C3`), de Winter’s #1351, an area-density certificate |
| Verified lower bound | $13.9523$ | `E-de-winter-1351-lower-replay` |

The claim equals the upper bound and exceeds both lower lanes by $477/10000$, so it
would settle the case.
It contradicts nothing recorded.

**Other entries at 188.** `T-550` (de Winter’s #1461, 673 lower bounds, `V0/C0`) lists
188 in its scope; its source states $13.96228$ there, which is the “earlier lower bound”
of the issue. That figure is in no lane of the case file.
Earlier entries are below both: `T-380` and `T-393` (`V3/C3`). No open issue other than
#1549 states a bound at 188, and no register entry or review names #1549. Its row in
`result-requests.yaml`, entered while this review ran, holds the claim as stated and not
checked, at triage pending (`think-60an`), and names this review’s bead.

**Order of reports.** No stronger or earlier report of $s(188) = 14$, or of any lower
bound at 188 above $13.96228$, is on `main`.

**The upper bound.** A $14 \times 14$ grid of unit cells with eight left empty is 188
disjoint unit squares in a square of side 14. That needs no witness file; `main` has
one, and its verified lane already holds 14.

### The Family on `main`

The issue concludes $s(k^2 - 8) = k$ for every $k \ge 14$ from this case and ten others.
This review checked none of the others.
As `main` holds them:

| $k$ | $n$ | Entry | Class | Source | Review on `main` |
| ---: | ---: | --- | --- | --- | --- |
| 14 | 188 | none | not registered | this issue | this document |
| 15 | 217 | `T-578` | `V0/C0` | de Winter, #1486; the same `verify.cpp` | none; bead `think-x5cg` |
| 16 | 248 | `T-531` | `V0/C0` | Vachharajani, #1444, Lean | none |
| 17, 18 | 281, 316 | `T-547` | `V0/C0` | Karakuş, #1447 | none |
| 19, 20, 21 | 353, 392, 433 | `T-546` | `V0/C0` | Karakuş, #1424 | [the review of #1424](review-2026-12-30-karakus-1424-s353-s392-s433-exact.md) is on `main`; the entry names no review and is unchanged |
| 22 | 476 | `T-541` | `V3/C2` | de Winter, #1416 | [the review of #1416](review-2026-12-24-de-winter-1416-s476-exact.md) |
| 23 | 521 | `T-542` | `V3/C2` | Tessera, #1405 | [the review of #1405](review-2026-12-24-tessera-1405-s521-exact.md) and its addendum; `T-545`, a formalization from #1444, is at `V0/C0` |
| 24 and above | 568, 617, … | `T-540` | `V3/C2` | asa.jp, #1399, Lean 4 | [the review of #1399](review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md); the entry’s scope lists 568 to 1016 and its claim is for every $k \ge 24$ |

The case files for 217, 248, 281 and 316 have `reported_status` proved and status open,
with verified lower lanes $14.96$, $15.9645$, $16.97821044921875$ and
$17.9945068359375$. Counts above 324 have no case file.
So of the cases the statement names beside $k = 14$, those at $k = 15$ to 21 are reports
at `V0/C0` and those at $k = 22$, 23 and $k \ge 24$ are at `V3/C2`; none is at `C3`.
Whether the family statement is an entry is the owner’s (question 4).

## Material and Identity

- **The clone.** One directory, made for it; `git clone --no-checkout`, then the pin
  with a sparse checkout.
  Nothing in the clone was run before it was read, and what was run ran with an empty
  environment, no credentials and no network interface.
- **What the folder holds.** `README.md`, `data188.txt`, `tree188.bin`, `SHA256SUMS`,
  `LICENSE`, `.gitattributes`, `tests/packings_from_squaremath.py`, and under `search/`
  a `README.md`, `find_weights.cpp` and `find_tree.cpp`. The search programs are not
  needed for the check and were not read beyond their README. The test program reads
  this repository’s regularized packings and was not run.
- **What it does not hold (F2).** A checking program and a proof text.
  The README: “The argument and the program are those of s58_proof. Start with PROOF.md
  in that folder, and read 14 and 188 where it says 8 and 58. Only the table of weights
  and the list of boxes are new.”
  The issue writes “Proof, table and checking program” above the link to the folder.
- **The program against `main`’s copy.** `s58_proof/verify.cpp` at the pin and the copy
  under `packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/` are the
  same 24,164 bytes, and so are the two copies of `PROOF.md`. The program’s Git blob is
  `4784a079…` at the pin and at `c1e86ec`, the commit that packet pins; one commit of
  the source has ever touched the file.
  There is therefore no difference to read, and no check that could have been weakened.
- **`s58_proof` since `main`’s pin.** Its `README.md` and `SHA256SUMS` changed, and a
  folder `second_check/` was added, in which the source runs Manish Goregaokar’s Rust
  verifier, with two changes, on the table for 58. That second check is not applied to
  188 and is no part of this claim (question 3 for the reporter).
- **`SHA256SUMS`** lists the nine other files of the folder; all nine verify.
  It does not cover `verify.cpp` or `PROOF.md`, which the folder for 58 lists.
- **The pin’s commit** also adds `lower_bounds_jan01/`, the source of #1550, and edits
  the root `README.md`, which calls this folder “a candidate computer-assisted proof
  that s(188) = 14”.
- **The table.** Text, 9,000 lines with LF ends: $K = 14$, $U = 20$, 98 heights and 98
  pieces, $W = 2^{26}$; the heights and the 99 piece ends in units of $1/20$; 8,995
  rows, each a height index, a piece index, a weight in units of $2^{-26}$ and fourteen
  shift values in units of $1/128$; and last `188 998579572 1000000000`.

## The Argument

**The theorem.** For every $x < 14$, 188 unit squares with disjoint interiors do not fit
in a square of side $x$. With the grid, $s(188) = 14$.

The proof text is `s58_proof/PROOF.md`, read with 14 for 8 and 188 for 58. In my words:

A *selector* is an odd, positively homogeneous function $q$ on the plane.
A closed square *claims* $q$ when $q(v)$ lies in the square’s shadow along $v$, the
interval of $p \cdot v$ over its points $p$, for every direction $v$. A *row* of the
table is a height $h$, a piece $[a, b]$ of the line at that height, a weight $w$ and a
*shift* $f$: fourteen numbers, the values of $f$ at $(\pm 8, 1)$, $(\pm 4, 1)$,
$(\pm 2, 1)$, $(\pm 1, 1)$, $(\pm 1, 2)$, $(\pm 1, 4)$ and $(\pm 1, 8)$, with $f$ zero
on both axes, linear between neighbouring directions and odd.
The row stands for the selectors $q_X(v) = X v_1 + h v_2 + f(v)$, $a \le X \le b$, with
weight $w$ per unit of $X$. With $f = 0$ a selector is a point of the board.
The *claim* of a tile is the weight of the selectors it claims, over the rows and their
images under the eight symmetries of the board.

| Step | In my words | What enforces it | Result of this review |
| --- | --- | --- | --- |
| 1. Room | 188 unit squares in a square of side $x < 14$, enlarged by $14/x$ and then shrunk back to side 1 about their centres, are pairwise at a positive distance and inside the open board; each square parallel to the board is then turned by a small angle. That gives 188 disjoint closed *tiles*, none parallel to the board | text only | verified by reading: two enlarged squares have disjoint interiors, so the unit squares inside them are at distance at least $14/x - 1 > 0$ along a separating direction |
| 2. Exclusivity (Lemma 1) | Two disjoint tiles never claim the same selector: take $v$ normal to a line between them; their shadows along $v$ are disjoint | text only | verified by reading; two disjoint compact convex sets have a strictly separating line |
| 3. The count | The claims of 188 disjoint tiles are weights of disjoint sets of selectors, so they add up to at most $M$. If every tile claims at least $\theta$, then $188\,\theta \le M$ | the program, for $M < 188\,\theta$ only: exact integers, strict (`verify.cpp:329`) | verified here in exact rationals: $M < 188\,\theta$ |
| 4a. Symmetry | The eight symmetries bring the centre into $[0, 7]^2$ and the slope of a side into $(0, 1]$; it is the same to keep the rows and take the eight images of the tile | text; the program loops over eight images (`:133–139`) | verified by reading; the evaluator’s fourth self-test compares the claims of the eight images of a tile |
| 4b. Eighteen directions (Lemma 2) | A tile claims $q_X$ if $q_X(v)$ is in its shadow for the two axes, the fourteen vectors and the two normals of its sides: between neighbours in that list both $q_X$ and the ends of the shadow are linear in $v$ | text only | verified by reading; tested here on 300 intervals of this table against 520 further directions |
| 4c. The interval | Each of those conditions but the one at the vertical axis bounds $X$ on one side by the table of Step 4; the vertical axis gives $\lvert h - y \rvert \le R$ | text; the program computes these ends | each of the seven rows of the text’s table derived by hand and found in the program (`:159–202`) |
| 5a. Corners (Lemma 3) | A function concave in each of three variables separately is least on a box at one of its eight corners | text only | verified by reading |
| 5b. Concave bounds | Every right end is made concave and every left end convex in the slope by taking off $c\,\delta^2/8$, with $c$ a bound on the second derivative; in position they are linear | text for the constants; the program applies them | each constant derived by hand: $1/2 + 2\lvert\beta\rvert$, $\sqrt{(a^2 + b^2)/2}\,\min(2t_1, 0.65)/a$, and $2(A + r/2)/t_0^3$ |
| 5c. The vertical axis | A row with a shift counts only where the line meets the tile; the length is replaced by $\min(\ell, C(R - \lvert d \rvert))$ unless the line meets every tile of the box | text; the program (`:184–185`, `:206`) | verified by reading |
| 5d. All or nothing | For each piece and image the program uses $\ell$ or 0 for the whole box; both are at most what the tile claims | text; the program (`:207`) | verified by reading |
| 6. Slopes up to $1/128$ | Coordinates are cut into ranges $[a - 2t, a + 2t]$ around each critical number and the gaps between; three kinds of lines get three linear bounds | text; the program (`:151–179`, `:284–322`) | each bound derived by hand; the property of the table it needs holds here (below) |
| 7a. The boxes cover | 43,733 starting boxes cover every centre and slope; the list of boxes only halves them | the program makes the starting boxes and reads the list as halvings, so the last boxes fill them by construction; that the starting boxes cover is by reading | the count recomputed from the table, 43,733; the list verified as 43,733 complete trees |
| 7b. Every box | The sum at the eight corners of each last box is at least $\theta$ | the program, in integers, each box halved up to 12 times more if it fails | replayed here with two compilers: 0 failed |
| 7c. Rounding and overflow | Allowances of 8 units of $2^{-40}$ and more; sums below $2^{63}$ | text; the program | the direction of every rounding read; overflow argued by reading, not run with a trapping build (F7) |

**What is enforced by the program, plainly.** Two things: $M < n\theta$, and the corner
sums of the boxes. **What is proved in text only:** Steps 1, 2, 4 and 5a, the constants
of 5b, the inequalities of Step 6, and the link between the numbers the program computes
and the claim of a tile.
The text is 178 lines and has no formal counterpart.
Manish Goregaokar’s repository has a Lean proof of Steps 1 to 3 for tables in his own
format, which the reviews of #1526 and #1537 built; it is not instantiated with this
table, and this review did not try to.

**Side 14 exactly, and sides below 14.** The computation is about the board of side 14
and nothing else: it shows that every closed unit square that is not parallel to the
board, with centre at distance at least $R(t)$ from each wall, claims at least $\theta$.
A side $x < 14$ enters only in Step 1, which turns a packing in the smaller square into
tiles in the board of side 14 with room around each.
That is why the result is “no packing below 14” and not “no packing in 14”: the grid
packs 188 squares in side 14, and its squares, being parallel to the board and touching,
are not tiles.

**Squares parallel to the board** are never evaluated.
Step 1 turns each by a small angle, which the room allows, and the computation covers
every slope in $(0, 1]$ down to the limit: the boxes of Step 6 reach $t = 0$ and the
bounds there hold on the whole range $(0, t_1]$.

**What the text assumes of the table, and whether this table has it.**

- *Critical numbers at least $1/32$ apart* (Step 6). The program checks it
  (`verify.cpp:316`) and fails otherwise.
  Here there are 92 in $[1/2, 7]$, at least $1/20$ apart.
- *“all positions are multiples of 1/20”* (Step 6, for the distance $9/20$). $U = 20$ in
  this table, as in the table for 58.
- *“The table weighs less than 256”* (Step 7, for overflow).
  The program checks it (`:258`); here $M = 187.73$.
- *The side is an integer from 2 to 16* (`:235`). Here 14.
- *Shift values at most 2 in absolute value* (`:248`), used where Step 6 says the far
  end “is larger than 100”. Here at most $196/128$.

## The Checking Program

`verify.cpp` reads a table and a list of boxes and exits 0 only if the mass is below
$n\theta$, the starting boxes can be made, the list is a complete set of trees over
them, and no last box fails.
Nothing about 188 or 14 is built in.
It has no early exit: it tests every box before it reports.

**Read against the proof text, line by line.** What I checked, beyond the steps above:

- **The mass** (`:250`, `:329`): $8 w \cdot (\text{piece length})$ summed in 128-bit
  integers in units of $1/(UW)$, compared as `mass * td < n * W * tn * U`, strict.
  Equality is refused, and the control `threshold-equal` shows it.
- **The threshold for a box** (`:328`): $\lceil W\,tn/td \rceil$, rounded up, then
  shifted left by 26 bits into a 64-bit integer.
  For this table that is below $2^{52}$. The reader (`:258`) does not bound $n$, $tn$ or
  $td$; what follows from that was found by the review of #1550 and not by this reading
  (F16).
- **The eight images** (`:133–140`): each uses its own two side normals, $(1, t)$ and
  $(-t, 1)$ after an even number of mirrors and $(-1, t)$ and $(t, 1)$ after an odd
  number, and the half widths of the fourteen vectors are exchanged accordingly.
- **Interpolation of the shift** (`:109–112`, `:192–193`): $f(1, t)$ and $f(t, 1)/t$ are
  computed from the two neighbouring vectors with the right determinants, and the
  program refuses a box whose range of slope leaves the cone it chose (`:88–91`).
- **Curvature** (`:116–121`, `:143`): as Step 5 states it, with the largest $1/t^3$ of
  the range. For the steep normal I checked
  $\bigl(r/t\bigr)'' = (t^2 + 2r^2)/(r^3 t^3) \le
  2r/t^3$, which is what the text’s bound needs, and that no correction is needed where
  $A + r/2 \le 0$.
- **Step 6** (`:151–179`): for a line at distance exactly $1/2$ from a critical number
  the far end is dropped, which is sound because it is beyond $1/t - 4 \ge 124$ while
  the axis already bounds the interval by $R < 1$; the near end uses $(r - 1)/(2t) \ge
  (1 - 2^{-16})\,t/4$ and the margin uses $(R - 1/2)/t \ge 1/2 - 65t/256$, both of which
  I derived for $t \le 1/128$. For a line within $1/2$ of every centre at $t = 0$, $t$
  is replaced by $t_1$ in $(1/2 \mp d_0)/t$, which shortens the interval because $1/2
  \mp d_0 \ge 0$.
- **That such a line meets the tile.** Between two neighbouring critical numbers the
  program keeps a line only if it is within $1/2$ of the centre’s position at $t = 0$
  for the whole box, with 4 units of slack.
  A height minus $1/2$ is itself a critical number, and the program computes both by one
  rounding, so the two differ by exactly $2^{39}$ units; and a box spans at least
  $2^{-28}$ of a gap that is at least $1/32$ wide, which is 128 units.
  So a slack of 4 units cannot admit a line on the wrong side, as the text says.
- **The starting boxes** (`:276–322`): ranges of slope that share their ends from 0 to
  1, a wall line below $R$ checked at both ends of each range (`wall`, `:279–283`, sound
  because $R$ is concave), and charts whose neighbouring edges are the same lines.
- **The list of boxes** (`:336–347`): marks of two bits read as a walk; too few or more
  than three too many is refused.
- **Overflow** (`:203–208`, Step 7 of the text): the sums are in units of $2^{-52}$; the
  table weighs less than 256, so no sum exceeds $2^{60}$; a piece enters only if its
  eight corner values add up to more than 0, so no single sum is below
  $-7 \cdot 2^{60}$. I followed that argument, and also the products at `:185` and
  `:192`, which the limits the program enforces keep below $2^{63}$: a box that reaches
  slope 0 must end at $2^{-16}$ or above (`:92`), and every other box starts at $1/4096$
  or above.

**What the program assumes** is the proof text, the compiler and the machine.
It uses signed 64-bit and 128-bit integers and the vector types of GCC and Clang.

## The Table Without the Program

`programs/r1549_table.py`, standard library only, exact rationals, its own parser
(`out/table.txt`):

| Quantity | Value |
| --- | --- |
| Rows | 8,995: 233 with no shift, 8,762 with one; 8,758 distinct shifts |
| Heights | 98 listed, from $1/20$ to $7$; 85 used by a row |
| Pieces | 98, of length $1/20$ next to the walls’ fifths and $1/10$ elsewhere; ends from 0 to 7 |
| Weights | all positive, at most $176099907/2^{26} = 2.624$ |
| Shifts | at most $196/128$ in absolute value |
| Repeated rows | 2 pairs with the same height, piece and shift; the program adds them |
| $\sum w \cdot \text{length}$ | $31496354657$ in units of $1/(20 \cdot 2^{26})$ |
| With eight images | $M = 31496354657/167772160 = 187.732903105020523\ldots$ |
| Of which rows with no shift | $24.073$ |
| $188\,\theta$ | $11733309971/62500000 = 187.732959536$, exactly |
| $188\,\theta - M$ | $3698260671/65536000000000 = 5.643 \times 10^{-5}$ |
| $M/\theta$ | $187.999943489$, the program’s “quotient”, below 188 |
| $\theta - M/188$ | $3.0 \times 10^{-7}$: how far the threshold could drop |
| $187\,\theta < M$ | true: the table proves nothing for 187 squares |
| Critical numbers in $[1/2, 7]$ | 92, at least $1/20$ apart |
| Starting boxes, recounted | $46 \cdot 64 + 21 \cdot 365 + 182^2 = 43{,}733$, as the program prints |

**The stated decimals.** “less than 187.732904” is $M$ rounded up to six places, and “at
least 187.732959” is $188\,\theta$ rounded down to six places.
The chain $M < 187.732904 < 187.732959 \le 188\,\theta$ holds, and the program’s
comparison is the exact one, not the rounded one.

**The list of boxes** (`programs/r1549_tree.py`, `out/tree.txt`): 34,074,008 marks, of
which 34,074,007 form exactly 43,733 complete trees and one is padding; 17,058,870 last
boxes; 17,015,137 halvings, 6,956,187 along $x$, 6,957,388 along $y$ and 3,101,562 along
the slope. No geometry is used for this: it shows the list is what the program takes it
to be.

**The evaluator.** `programs/r1549_claim.py` is the evaluator of the reviews of #1526
and #1537 with a reader for this format: the claim of a tile from the definition, in
exact rationals, sharing no code with either checker.
Its four self-tests pass on this table (`out/selftest.txt`): the chord of a row with no
shift on 400 tiles; the 18 directions against 520 further ones on 300 intervals, with
600 points just outside failing; exact against binary64 on 60 tiles, to $1.3 \times
10^{-15}$; and the eight images of a tile.

**The search** (`programs/r1549_scan.py`, `out/scan.txt`). 40,000 random tiles, mixed
toward walls, corners and small slopes: the least claim is $0.99996$, ten are below 1,
the median is $1.0146$, and none is below the threshold.
Descents from the 100 lowest, with the 40 lowest ends evaluated exactly:

| Least exact claim | At $(x, y)$ | Slope $t$ |
| --- | --- | --- |
| $0.999927313$ | $(3.054687, 0.500000)$, against a wall | $10^{-9}$ |
| $0.999949324$ | $(6.937500, 0.500000)$, against a wall | $5 \times 10^{-9}$ |
| $0.999963316$ | $(0.500062, 6.937562)$ | $1.2 \times 10^{-4}$ |
| $0.999978315$ | $(4.495313, 0.500000)$ | $6 \times 10^{-7}$ |

No exact claim is below $\theta = 0.998579572$. The table is tightest for squares that
lie almost flat against a wall, where they claim about $0.99993$; that is $0.00135$
above the threshold.
The search is a sample and proves nothing.

**Beside the critical numbers** (`programs/r1549_fanscan.py`, `out/fanscan.txt`). That
search draws positions at random, so it almost never puts a coordinate within a slope’s
width of a critical number, which is where Step 6 and the fans of `r1549_cover` do their
work. A second sample does: 20,000 tiles at slopes from $2^{-24}$ to $2^{-7}$ with one
coordinate, or both, within four slopes’ width of a critical number.
None claims less than 1. The least exact claim is $1.000001977$, in a corner of the
board. So the least claim found anywhere stays $0.999927313$.

**Known packings** (`programs/r1549_packings.py`, `out/packings.txt`). The best known
packings of 171, 172, 175 to 178 and 180 to 183 squares that this repository holds,
whose sides are below 14, were put into the board as Step 1 does, with squares parallel
to the board turned to slope $10^{-5}$. In each the tiles are disjoint and inside the
board, every tile claims more than the threshold (least $1.0000022$), and the claims add
up to less than $M$: for 183 squares, $183.930053$, which is the figure the folder’s
README gives for the source’s own test.
The packing of 179 is recorded in a number field and was skipped.
This tests Lemma 1 and the evaluator’s reading of the table against a second
implementation of the claim; it cannot test the count at 188.

## The Complete Run

Built as the README says, `g++ -O3 -march=native -std=c++17 ../s58_proof/verify.cpp -o
verify -lpthread`, and the same with `clang++`; run as

```sh
unshare -n env -i PATH=/usr/bin:/bin verify data188.txt tree188.bin 1
```

with one thread where the README shows two.

|  | Stated | `g++ 13.3.0` here | `clang++ 18.1.3` here |
| --- | ---: | ---: | ---: |
| Rows | 8,995 | 8,995 | 8,995 |
| Total weight printed | 187.732904, rounded up | 187.732903105 | 187.732903105 |
| Quotient printed | not stated | 187.999943489 | 187.999943489 |
| Starting boxes | not stated | 43,733 | 43,733 |
| Last boxes | 17,058,870 | 17,058,870 | 17,058,870 |
| More after halving | not stated | 8,710 | 8,710 |
| Failed | 0 | 0 | 0 |
| Last line | `PROVED: 188 unit squares do not fit in a square of side below 14` | the same | the same |
| Exit | not stated | 0 | 0 |
| CPU time | “about 10 minutes” on one core | 658.6 s | 622.7 s |
| Peak resident memory | not stated | 1,913,916 KiB | 1,913,928 KiB |

The 8,710 boxes are the descendants the program makes when a last box fails by a little:
it halves such a box up to 12 times, and all the halves must pass.
The two binaries have SHA-256 `66ff1a9a…72b7` and `b5a435f6…2e15`.

## The Second Coverage Check

### What It Decides

`r1549_cover cover data188.txt` exits 0 only if both hold for the table it reads:

- **mass**, in exact integers of 128 bits: $8 \sum w \cdot \text{length} < n\theta$;
- **coverage**: every unit square with centre in $[R(t), 7]^2$ and slope $t \in (0, 1]$,
  $R(t) = (1 + t)/(2\sqrt{1 + t^2})$, claims at least $\theta$ from the rows and their
  eight images.

That is the whole of what de Winter’s program decides.
It does not read `tree188.bin`: it makes its own root boxes and halves them until each
is certified.

### How

It is `r1537_cover`, the checker of
[the review of #1537](review-2026-12-31-goregaokar-1537-s55-selector.md#the-second-coverage-check),
whose derivation is in
[that packet’s README](../../../packing/resources/web/goregaokar-1537-review-2026-12-31/README.md#the-second-checker):
a bound for each box from eight values, one at each end of the four corner paths, with
every end of an interval replaced along a path by a function on the safe side that is
concave or convex in the slope; binary64 with every operation rounded outward.
`r1537_cover` reads Goregaokar’s JSON with a rational side.
For this format it needed a reader and one change of substance: the table’s positions
are multiples of $1/20$, which binary64 does not hold, so the program holds every length
as 5 times the length of the claim, which makes every number of the table exact, and
certifies a box when its bound is at least $5\theta$ rounded up.
It also merges rows of one height and shift into layers, as de Winter’s program does,
and checks in integers that the layers weigh what the rows weigh.
Four further changes bear only on the amount of work.
[This packet’s README](../../../packing/resources/web/de-winter-1549-review-2027-01-01/README.md#the-second-checker)
lists all eight and gives the comparison with `verify.cpp` as a table.

### What It Shares With de Winter’s Program, and What It Does Not

**Shared, as mathematics:** Lemma 2; Lemma 3; the replacement of the condition at the
vertical axis by $\min(\text{length}, k \cdot \text{margin})$; the layers; cells at
small slope that follow lines through the critical coordinates.
**Shared, as material:** the table, and this reviewer’s reading of de Winter’s text and
program. **Not shared:** any code, the parser, the arithmetic (binary64 rounded outward
against integers at $2^{-40}$ with allowances), the curvature bounds (enclosures of the
exact second derivatives against closed constants), the treatment of the terms in $1/t$
(exact or tangent lines against a penalty, and exact limits at $t = 0$ against $t$
replaced by $t_1$), the partition (fans on five ranges of slope up to $1/8$ and a grid
above, against charts below $1/128$ and rectangles above), the list of boxes, and the
search.

### The Run

The run was made one range of slope at a time, each
`r1549_cover cover data188.txt --slab K` on one thread, with no network interface and an
empty environment, from builds made with
`-O3 -march=native -frounding-math -ffp-contract=off` (`out/cover/`,
`out/cover-second/`, `out/cover-first/`).

| Range of slope | Root boxes | Roots | Certified boxes | Outside the wall | Evaluations | Greatest depth | Uncovered | CPU-minutes | Build |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| $(0, 1/128]$ | fans | 68,644 | 3,824,143 | 0 | 15,545,220 | 49 | 0 | 80.4 | second |
| $[1/128, 1/64]$ | fans | 68,644 | 572,024 | 32 | 2,199,026 | 35 | 0 | 9.8 | third |
| $[1/64, 1/32]$ | fans | 68,644 | 444,427 | 157 | 1,609,422 | 28 | 0 | 7.3 | third |
| $[1/32, 1/16]$ | fans | 68,644 | 1,093,636 | 9,637 | 4,408,848 | 31 | 0 | 22.1 | third |
| $[1/16, 1/8]$ | fans | 68,644 | 2,176,026 | 5,097 | 7,527,666 | 30 | 0 | 38.1 | third |
| $[1/8, 1/4]$ | grid | 256 | 1,426,221 | 1,132 | 4,539,674 | 83 | 0 | 27.1 | third |
| $[1/4, 1/2]$ | grid | 256 | 1,151,019 | 268 | 3,588,692 | 51 | 0 | 25.3 | second |
| $[1/2, 1]$ | grid | 256 | 1,070,407 | 451 | 3,413,826 | 64 | 0 | 34.3 | first |
| **All** |  | **343,988** | **11,757,903** | **16,774** | **42,832,374** | **83** | **0** | **244.3** |  |

Each run checks the mass, prints `[PASS]` with no box uncovered, and exits 0. The eight
ranges are every root box of the program, $5 \cdot 68{,}644$ fans and $3 \cdot 256$ grid
boxes, and their ranges of slope join at their ends from 0 to 1. So the domain is
covered.

**Scope, exactly.** This is a decision for the whole domain, made as eight partial runs.
Each run says of itself that it “does not decide coverage of the whole domain”; the
decision is the eight together.
`r1549_cover cover data188.txt` with no `--slab` makes the same eight searches in one
process and prints one verdict, and was not run that way.
One compiler and one machine.

**Three builds.** The run was not made in one piece.
Twice a range did not come to an end, each time because the search kept halving a box
along sides that could not help, and each time the rule that chooses the side was
changed and the program built again (F15). The rule that certifies a box, and the rule
that leaves a box out as holding no tile of the domain, are the same lines in all three
sources; the builds differ only in which boxes they ask about.
As it stands, the first build ran $[1/2, 1]$; the second build ran $(0, 1/128]$ and
$[1/4, 1/2]$; the third build ran $[1/128, 1/64]$, $[1/64, 1/32]$, $[1/32, 1/16]$,
$[1/16, 1/8]$ and $[1/8, 1/4]$. On sampled root boxes away from the walls and above
slope $1/128$ the third build asks about exactly the boxes the first did
(`out/builds-first-third.txt`).

A box *outside the wall* holds no tile of the domain: its centres are nearer a wall than
$R(t)$ for every slope in it.
The depth is the number of halvings from a root box; the program stops at 90 and would
report the box uncovered.

### What Tests It

- **Against the evaluator, on boxes** (`programs/r1549_boxtest.py`, `out/boxtest.txt`),
  with each of the three builds.
  600 boxes in six groups: rectangles of width $10^{-2}$, $10^{-3}$, $10^{-5}$ and
  $10^{-8}$ in every range of slope, slanted boxes through a critical coordinate that
  reach $t = 0$, and slanted boxes beside one with $t_0 > 0$. The evaluator’s claim at
  the corners and at random tiles of each, 400 of them near $t = 0$ in exact arithmetic,
  is never below the program’s bound.
  For the boxes of width $10^{-5}$ the bound is within $10^{-6}$ of the least claim
  sampled in all 100.
- **Against tables that are not certificates** (next section): 30 of 30 refused, and for
  each of the 12 with a recorded deficient tile, the run restricted to the root boxes
  that hold that tile refuses the altered table and, where the rows differ, certifies
  the original.
- **Against de Winter’s program:** the same verdict on the original and on the 21
  altered tables that were put to both.
- **Two sets of compiler options:** `-O2` and `-O3 -march=native`, both with
  `-frounding-math -ffp-contract=off`, give the same counts on 317 root boxes spread
  over the eight ranges, for each of the three builds (`out/builds-agree.txt`).

### What It Assumes

That the processor and `g++` honour the rounding mode, with a self-test of directed
addition, multiplication, division and square root that must pass before any table is
read; that `sqrt` is correctly rounded; and that this reviewer’s derivation and its
transcription into code are right.
Nobody else has read either.
The program was built with one compiler here; `r1537_cover`, before these changes, gave
equal counts under `g++` and `clang++` on the table of #1537.

## Controls

`programs/r1549_mutate.py` writes each altered table and, for those that damage
coverage, records a tile in the domain whose exact claim on the altered table is below
the threshold, found with the evaluator.
Such a table is not a certificate, so a sound checker must refuse it.
A table whose mass is not below $n\theta$ is not one either, whatever its coverage.

Three tiles are used: A, the tile of least claim the search found, flat against a wall
at slope $10^{-9}$; B, at slope $0.072$; and C, at slope $0.899$.

**How each checker was run.** `r1549_cover` was run directly on the tables that fail
when read or at the mass, where it stops; on each of the others it was run on the root
boxes that hold the recorded tile, with the altered table and with the original
(`out/controls/attile.txt`). De Winter’s unmodified checker was run with his own list of
boxes (`out/controls/`). It has no early exit, and it halves a box that fails up to 12
times more, so a table that damages coverage costs it more than the original does: 750
to 1,521 CPU-seconds for the three put to it, against 659. Those three are a row
removed, with tile C; a weight lowered so that tile B claims $10^{-6}$ less than the
threshold; and one row’s directions mirrored, with tile A. They fall in three ranges of
slope, the last in the charts of Step 6. The other seven tables that damage coverage
were not put to his checker: five would cost about as much each, and the two that damage
every part of the domain, `chirality-all` and `threshold-raised`, many times more.

| Control | What is changed | Exact claim of the recorded tile | De Winter’s `verify.cpp` | `r1549_cover` |
| --- | --- | --- | --- | --- |
| `mass-above` | the weight of row 1 raised by $4734/2^{26}$, the least that brings $M$ above $n\theta$ | none: $M \ge n\theta$ | refused at the mass, exit 2 | refused at the mass, exit 1 |
| `threshold-equal` | the threshold set to $M/n$ exactly, so that $M = n\theta$ | none: $M \ge n\theta$ | refused at the mass, exit 2 | refused at the mass, exit 1 |
| `n-187` | $n$ lowered to 187 | none: $M \ge n\theta$ | refused at the mass, exit 2 | refused at the mass, exit 1 |
| `threshold-lowered` | the threshold lowered to $0.9985$ | none: $M \ge n\theta$ | refused at the mass, exit 2 | refused at the mass, exit 1 |
| `mass-row-added` | row 1 written twice | none: $M \ge n\theta$ | refused at the mass, exit 2 | refused at the mass, exit 1 |
| `mass-weights-raised` | every weight raised by one part in 10,000 | none: $M \ge n\theta$ | refused at the mass, exit 2 | refused at the mass, exit 1 |
| `row-removed` | row 72 removed | $0.975613558$, tile C | `NOT PROVED`, exit 5; 780,373 boxes failed | refused at the tile’s root boxes; the original certified there |
| `weight-lowered-sharp` | the weight of row 96 lowered by $0.051$ | $0.998578571$, tile B | `NOT PROVED`, exit 5; 298,750 boxes failed | refused at the tile’s root boxes; the original certified there |
| `chirality` | row 1947: its two lists of seven shift values exchanged, which mirrors its directions | $0.992434445$, tile A | `NOT PROVED`, exit 5; 4,078 boxes failed | refused at the tile’s root boxes; the original certified there |
| `weight-lowered` | the weight of row 58 lowered by $0.029$ | $0.998479572$, tile A | not run | refused at the tile’s root boxes; the original certified there |
| `weight-lowered-steep` | the weight of row 72 lowered by $0.027$ | $0.998569571$, tile C | not run | refused at the tile’s root boxes; the original certified there |
| `shift-altered` | row 1817: one of the fourteen shift values changed by $32/128$ | $0.992271854$, tile B | not run | refused at the tile’s root boxes; the original certified there |
| `piece-moved` | row 72 moved to the neighbouring piece of the same length | $0.997261854$, tile C | not run | refused at the tile’s root boxes; the original certified there |
| `height-moved` | row 16 moved to the next height | $0.969591039$, tile A | not run | refused at the tile’s root boxes; the original certified there |
| `chirality-all` | every row: the two lists of seven shift values exchanged | $0.827191459$ | not run | refused at the tile’s root boxes; the original certified there |
| `threshold-raised` | the threshold raised to $1.001$ | $0.999927313$, tile A | not run | refused at the tile’s root boxes |
| `malformed-negative-weight` | a weight negated | none: not a table | refused when read, exit 1 | refused when read, exit 2: a weight is not positive, or too large |
| `malformed-zero-weight` | a weight set to 0 | none: not a table | refused when read, exit 1 | refused when read, exit 2: a weight is not positive, or too large |
| `malformed-piece-index` | a row names piece 98, one past the last | none: not a table | refused when read, exit 1 | refused when read, exit 2: a row names a height or a piece that is not there |
| `malformed-shift-large` | a shift value of $257/128$ | none: not a table | refused when read, exit 1 | refused when read, exit 2: a shift value is above 2 in absolute value |
| `malformed-zero-denominator` | the threshold’s denominator 0 | none: not a table | refused when read, exit 1 | refused when read, exit 2: n or the threshold out of range |
| `malformed-side-13` | $K = 13$ in the header, the pieces still ending at 7 | none: not a table | refused when read, exit 1 | refused when read, exit 2: the heights are not increasing in (0, K/2] |
| `malformed-side-15` | $K = 15$ in the header, the pieces still ending at 7 | none: not a table | refused when read, exit 1 | refused when read, exit 2: the pieces do not run from 0 to K/2 |
| `malformed-truncated` | the file cut in the middle of row 4,000 | none: not a table | refused when read, exit 1 | refused when read, exit 2: the table cannot be read (weight) |
| `malformed-fraction` | a weight written with a decimal point | none: not a table | refused when read, exit 1 | refused when read, exit 2: the table cannot be read (weight) |
| `malformed-heights-unordered` | two neighbouring heights exchanged | none: not a table | refused when read, exit 1 | refused when read, exit 2: the heights are not increasing in (0, K/2] |
| `malformed-row-count` | the number of rows given as one more than there are | none: not a table | refused when read, exit 1 | refused when read, exit 2: the table cannot be read (shift value) |
| `malformed-odd-unit` | $U = 21$ in the header | none: not a table | refused when read, exit 1 | refused when read, exit 2: the pieces do not run from 0 to K/2 |
| `side-1401` | the side $14.01$, the table unchanged | $0.976380602$ | cannot be stated | refused at the tile’s root boxes |
| `side-15` | the side 15, the table unchanged | $0.000000000$ | cannot be stated | refused at the tile’s root boxes |

That is 28 altered tables and two changes of the side, none of them a certificate.
`r1549_cover` refuses all 30. De Winter’s checker refuses 21 of the 28 tables; the other
seven were not put to it, and the two sides cannot be.
Both accept the original.

**The side.** The brief asked for the side changed to $13.99$ and $14.01$. De Winter’s
format holds the side as an integer $K$, and his list of boxes belongs to the starting
boxes of that $K$, so neither can be put to his checker; a table with $K = 13$ or
$K = 15$ and the pieces of 14 is refused when read.
`r1549_cover` takes a side on its command line.
At $14.01$ and at 15 the evaluator finds a tile on the middle line that claims less than
the threshold, and the checker refuses.
At $13.99$ the rows keep their distances from the walls and their images overlap more at
the middle; the least claim among 2,000 sampled tiles is $1.00105$, so that table may
well be a certificate of the weaker statement, and it is not a control.
It was not run.

**What the controls do not show.** They show that each checker refuses these.
They are not a proof that either refuses every table that is not a certificate.

## Findings

No finding is blocking.

**F1. The complete run reproduces with two compilers (replayed here; note).** 17,058,870
boxes tested, 8,710 more after halving, 0 failed, exit 0, with `g++ 13.3.0` and
`clang++ 18.1.3` on one thread.

**F2. The folder for 188 has no checking program and no proof text, and the ones it
names are byte for byte those `main` retains (verified here; note).** The issue’s
“Proof, table and checking program” points at a folder that holds the table and the list
of boxes; the README says so accurately.
`s58_proof/verify.cpp` has had one commit, on 2026-12-28. No check was weakened, because
nothing was changed.
The proof text is written for 58 squares and side 8, with that case’s numbers in its
Steps 3 and 7; for 188 the reader substitutes, and I found no step where the
substitution fails.

**F3. The table, its mass and the list of boxes are as stated (verified here; note).**
8,995 rows; $M = 31496354657/167772160$; $188\,\theta = 11733309971/62500000$;
$M < 188\,\theta$ strictly, by this lane’s rationals, this lane’s 128-bit integers and
de Winter’s program.
The list of boxes is 43,733 complete trees with 17,058,870 last boxes.

**F4. A second program decides coverage of the whole domain and agrees (verified here;
note, with the limits of F5 and F15).** `r1549_cover` certified 11,757,903 boxes over
343,988 root boxes of its own, with 42,832,374 evaluations and none uncovered, in 4.1
CPU-hours. It reads the table only, in binary64 rounded outward, where de Winter’s
program follows his list of boxes in integers.

**F5. The second program is by this reviewer and unread (a limit on F4; major for how
much weight F4 can bear, and not a defect of the claim).** `r1537_cover` was written in
one session for the review of #1537 and has been read by no second person or system; 536
lines of it were changed here.
It uses binary64 with directed rounding, which rests on the compiler honouring the
rounding mode, where de Winter’s integers do not.
Its tests are those under [What Tests It](#what-tests-it); none is a proof that its
bounds are sound.

**F6. What turns the computation into the theorem is proved in text only (verified by
reading; the main limit of the claim, as the issue itself says).** The program enforces
the mass inequality and the corner sums.
Steps 1 and 2, Lemmas 2 and 3, the constants of Step 5, the inequalities of Step 6 and
the correspondence between the program’s numbers and a tile’s claim are in 178 lines of
text and in no proof assistant.
I derived each by hand and found no error.
That is one reading, by a reviewer of the producer’s system family.

**F7. Observations on `verify.cpp`, none of which affects the verdict (verified by
reading; minor).**

- *A rounding in the unsafe direction, inside the allowance.* At `:197` the left end at
  the horizontal axis is `-ends(Ru)`, with $R$ rounded up, where the safe value is $R$
  rounded down. The two differ by less than 2 units of $2^{-40}$, and `:202` adds an
  allowance of 8 units to every left end against a coordinate error below 4, so the sum
  stays inside the allowance.
  The text’s paragraph on rounding does not mention it.
- *Trailing content is not read.* `readTable` stops after the threshold (`:258`) and
  does not require the end of the file.
  A table followed by other text is read as the table.
  `r1549_cover` refuses such a file.
  Neither behaviour admits a table that is not a certificate.
- *No run with overflow traps was made for this table.* The folder for 58 reports a run
  of the program that “stops at any overflow”; the folder for 188 reports none, and this
  review ran none, which by the source’s figures for 58 would cost about twelve times
  the plain run. Signed overflow is undefined in C++, so the absence of overflow rests on
  the text’s argument, which I followed.
- *No early exit, and 1.9 GiB.* A table that fails still costs the full run, and the
  program holds all 17 million boxes in memory.

**F8. The table has room of about $0.0013$ in the claim and $3 \times 10^{-7}$ in the
mass (verified here; note).** The least exact claim found is $0.999927313$, for a square
almost flat against a wall, against $\theta = 0.998579572$. The folder’s README reports
$1.000176$ as the least its random test found; the search here went lower, and the tiles
below 1 are all above $\theta$. The README also says the source’s checker fails “for a
threshold that is 0.0005 larger”, which is $0.99908$ and still below every claim found
here: that failure shows the slack of the program’s bound on its list of boxes, not a
tile that claims too little.
On the other side, the mass check would fail for any threshold below $M/188 =
0.998579272$.

**F9. No control was accepted, and seven were not put to de Winter’s checker (replayed
here for his checker, verified here for this lane’s; note).** `r1549_cover` refuses 28
of 28 altered tables and two of two changed sides.
`verify.cpp` refuses the 21 tables put to it, three of them in complete runs that end
`NOT PROVED` with 4,078, 298,750 and 780,373 boxes failed.
The sharpest of those lowers one weight so that a tile at slope $0.072$ claims $10^{-6}$
less than the threshold.
The seven not run are further tables of the same kinds, and two that fail everywhere.

**F10. The evaluator agrees with the source’s own test on a real packing (verified here;
note).** The best known packing of 183 squares, placed as Step 1 does, claims
$183.930053$ in total by this lane’s evaluator; the README gives $183.930$ from
`packings.py`. The two programs share no code.
That the sum is below $M$ for ten known packings, with every tile above the threshold,
is what Lemma 1 and the claim under review together predict.

**F11. The issue’s “earlier lower bound” is not a lane of the record (verified here;
minor, for whoever records the improvement).** $13.96228$ is the figure of `T-550`,
which is at `V0/C0`. Both lower lanes of the case file hold $13.9523$. Against the
record the claim raises the bound by $0.0477$.

**F12. The producer’s assistant and this reviewer are of one system family (for
information; major for independence).** The issue: “The work was done by Claude Opus
5.6.” The README: “Claude Opus 5.6 (Anthropic) did the work.”
This reviewer is Claude.
So the argument, the table, the checking program, this audit and the second checker all
come from one family of model, under two people’s direction.
The folder for 58 records one check by another route: GPT-6.3 Astra converted the table
for 58 to Goregaokar’s format, and his Rust verifier, with two changes, accepted it.
That is the source’s statement, about 58, and was not examined here.

**F13. The family statement rests mostly on reports that nothing on `main` has confirmed
(verified here against the register; note).** Of the nine counts from $k = 15$ to
$k = 23$, seven are at `V0/C0` and two at `V3/C2`; $k \ge 24$ is at `V3/C2`.

**F14. The pin’s commit carries a second report (verified by reading; note).**
`lower_bounds_jan01/` is the source of #1550 and was not read.

**F15. The second program’s search twice failed to end, and was changed twice during the
run (verified here; minor for the claim, and a fact about `r1537_cover` on `main`).**
The first build certified the range $[1/2, 1]$ and then spent more than 5 million
evaluations on one root box of $(0, 1/128]$ without reporting a box uncovered.
The second build got past it, certified two ranges, and then spent 4.6 million
evaluations on one root box of $[1/8, 1/4]$ that lies across a wall.
This lane stopped both.
In each case the rule that chooses which side of a box to halve kept choosing sides that
could not help: the first time it measured a width in units that grow as the slope
falls, the second time it saw no gain in a halving that only cuts away the part of a box
beyond the wall.
The bound was not at fault either time: a narrower box has a bound above
the threshold. With the rule changed, the two root boxes take 5,725 and 1,247 boxes.
The changes touch the choice of boxes only.
What certifies a box, and what leaves a box out as holding no tile of the domain, are
the same lines in all three builds, and a search that does not end certifies nothing
false.
`r1537_cover` on `main` has both earlier rules; it ended on the table of #1537 and
may not end on another.
[The packet’s README](../../../packing/resources/web/de-winter-1549-review-2027-01-01/README.md#two-runs-that-were-stopped-and-the-three-builds)
has the boxes, the digests of the three builds and the patches between them.

The review of #1550 met the same symptom on its table for 37, in the range $[1/2, 1]$: a
box halved in $y$ and in the slope while its $x$ range stays whole
([its F8](review-2027-01-01-de-winter-1550-fifteen-lower-bounds.md#the-second-coverage-check)).
It cured it with a different rule, in `r1550_cover.cpp` of its packet: an axis may be
chosen by the first rule only if it is at most 1,024 times thinner than the widest.
The two changes here were made before that review was read.
`r1549_cover` and `r1550_cover` were not compared, and neither was run on the other’s
tables. There are now three variants of one checker (owner question 3).

**F16. De Winter’s program accepts a crafted table that states a false bound (found by
the review of #1550; cited, not repeated here; it does not touch this table).**
[That review’s F5](review-2027-01-01-de-winter-1550-fifteen-lower-bounds.md#findings)
ran the unchanged `s58_proof/verify.cpp`, the same bytes as here, on a copy of
`data58.txt` with its last line changed to `1 274877906944 1`, that is $n = 1$ and
$\theta = 2^{38}$. It printed `PROVED: 1 unit squares do not fit in a square of side
below 8`. Line `:328` computes `need = (Int)divUp((Big)W * tn, td) << 26` in a 64-bit
integer. With $W = 2^{26}$ the value is $2^{52}\theta$, which overflows for $\theta \ge
2^{11}$; at $2^{38}$ it becomes 0, every box passes, and the mass inequality holds
trivially. The reader bounds the side, the unit, $W$, the shifts and the mass, and not
$n$, $tn$ or $td$. My reading of `:328` did not find this; the other review’s control
did. *It does not affect the table for 188:* there $\theta = 998579572/10^9$, and the
value is $67{,}013{,}541 \cdot 2^{26} < 2^{52}$. That control was not put to de Winter’s
program on the table for 188, where the same line applies.
`r1549_cover` was given the table for 188 with that last line: it read the threshold as
$2^{38}$, found the mass below it, and refused coverage on the two root boxes tried
(`out/controls/threshold-overflow.cover.txt`). This control is outside the 30 counted
above. *What it bears on:* the program decides the tables it was written for and is not
safe against a hostile table, so a verdict of `PROVED` needs the threshold of the table
checked beside it, as `out/table.txt` does here.

## What Would Strengthen the Claim

- **A formal proof of Steps 1 to 4**, or an instantiation of the Lean reduction in
  Goregaokar’s repository with this table’s rows, which would leave only the coverage
  computation outside a proof assistant.
- **A human reading** of `PROOF.md` and of the 360 lines of `verify.cpp`.
- **A reviewer of another system family**, for the argument and for `r1549_cover`.
- **A run of `verify.cpp` with overflow traps** on this table.
- **The source’s second check applied to 188**: the conversion of
  `s58_proof/second_check/` and Goregaokar’s verifier, which is a third program by a
  different author.
- **A clean-room checker**, by someone who has read neither program.

## Questions for the Reporter

1. Would you add to `s188_proof` a statement of the theorem and the numbers of Steps 3
   and 7 for 188, so that the claim does not depend on reading another case’s text with
   two numbers replaced?
2. Has a build that stops at any overflow been run on `data188.txt`, as the folder for
   58 reports for 58? And would you bound $n$ and the threshold in `readTable`, given
   the crafted table of F16?
3. Was the second check of `s58_proof/second_check/` tried on the table for 188?
4. At `verify.cpp:197` the left end uses $R$ rounded up.
   Is that intended, with the allowance of `:202` covering it?
5. The README gives $1.000176$ as the least claim found.
   A square flat against a wall near $x = 3.0547$ claims $0.999927$. Would you state the
   least claim you know of, and that it is below 1?

## Open Questions for the Owner

This review decides none of these.

1. **Registration and rung.** Nothing is registered for #1549; its request row is at
   triage pending (`think-60an`). As facts for the decision: the complete run was
   replayed with the stated counts under two compilers; the mass was recomputed exactly
   by two programs of this lane; the program and the proof text were read in full with
   no defect found that affects the verdict; coverage was decided a second time, over
   the whole domain, by a program of this lane that shares no code with his; no control
   was accepted by a checker it was put to; an evaluator found no tile below the
   threshold and no box whose bound exceeds a claim inside it.
   Against that: the deduction has no formal proof and no human reader; both coverage
   programs follow one method; the second was written by this reviewer and has had no
   reader; and the producer’s assistant and this reviewer are of one system family.
2. **Whether this review’s reading of `verify.cpp` and `PROOF.md` counts toward `T-576`,
   `T-577` and `T-578`,** which use the same two files and wait on `think-x5cg`. The
   reading here was made for side 14 and the table for 188; the tables for 58, 93 and
   217 were not run or examined.
3. **Whether `r1549_cover` is registered in `verifiers.yaml`, and what must happen to it
   first.** This review registers nothing.
   There are three variants of this checker: `r1537_cover` on `main`, whose search can
   fail to end (F15, and F8 of the review of #1550); `r1550_cover`, with one changed
   rule; and `r1549_cover`, with two other changed rules, a scale and a reader for de
   Winter’s format. Which one is kept, and whether they are made one program, is the
   owner’s. The packet’s README gives the fields of an independence record, with
   `overlaps_producer` as `system-family`.
4. **The family statement.** Whether “$s(k^2 - 8) = k$ for every $k \ge 14$” is an entry
   of its own, a change of scope or a sentence on existing entries, given that seven of
   its counts are at `V0/C0`.
5. **Supersession at 188.** `T-457` holds $s(188) > 13.9523$ at `V3/C3` in both lower
   lanes. If this claim registers, the case would close, and de Winter’s own earlier
   entries at 188 would be superseded by his later one.
6. **Retention.** The licence is MIT, stated by `s188_proof/LICENSE`. The program and
   the proof text are on `main` already.
   The table is 516,033 bytes and the list of boxes 8,518,502. This packet retains
   neither.
7. **Credit and the AI disclosure.** The issue gives Joost de Winter, with Claude Opus
   5.6 as doing the work, and credits Karakuş and Vachharajani for the selectors.
8. **Whether the reporter is sent this review and the questions above.**

## What Was Not Checked

- The soundness of `r1549_cover` beyond its author’s derivation and the tests described.
- The argument by anyone but this reviewer, and by no proof assistant.
- `verify.cpp` under a build with overflow traps or a sanitizer, and under any thread
  count but one.
- De Winter’s program on the table for 188 with the last line of F16; that finding is
  cited from the review of #1550.
- `r1549_cover` against `r1550_cover`.
- The source’s own tests (`packings.py`, `random_tiles.py`, `boxes.cpp`) and its search
  programs, none of which was run; the search programs were not read.
- The tables for 58, 93 and 217, and the second check in `s58_proof/second_check/`.
- The ten other cases of the family.
- How the table was found, and the stated times with two threads.
- No other machine than this one.
- `r1549_cover` as one process over all eight ranges, with one build for every range,
  under a second compiler, or on a second machine.
- De Winter’s checker on seven of the ten altered tables that damage coverage.
- The side $13.99$, which is not a control.

## What I Ran

Linux x86-64, 4 cores shared with two other lanes, one used; `g++` 13.3.0 and `clang++`
18.1.3; this lane’s Python 3.14.7 with `-I`; the source’s program with an empty
environment and no network interface.

| What | CPU |
| --- | --- |
| De Winter’s checker on the original, `g++` | 11 min |
| The same, `clang++` | 10 min |
| De Winter’s checker on three altered tables that damage coverage | 61 min |
| `r1549_cover`, the runs of the table above | 244 min |
| `r1549_cover`, two runs that were stopped | 29 min |
| `r1549_cover` on test: the box test on each build, the builds compared, cost samples, the recorded tiles of the controls, and the boxes examined when a run stuck | 54 min |
| The evaluator: self-tests, two searches, the known packings, and the altered tables with their tiles | 30 min |
| The table, the list of boxes, custody and builds | 3 min |
| **Total** | **7.4 h** |

The lane’s budget was 8 CPU-hours, with a limit of 40. The runs of the two checkers were
timed; the rows for the stopped runs, the tests, the evaluator and custody are partly
estimates; the total is the sum this lane’s queue kept (`out/budget.log`). The local
validation tiers are not in the table.
Three ranges were not run again with the third build, because the budget was nearly
spent. De Winter’s program peaked at 1.9 GiB of resident memory, above the 1.5 GiB this
lane was asked to keep to; it has to run unmodified, so it was run one process at a
time.

Commands are in the packet’s README under “To Repeat”.
The clone, build directories and altered tables this lane made were removed afterwards.

## Relation to the Import

Nothing is imported or registered by this review.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
files or build products; the table, the list of boxes and the program are recorded by
digest.
[The packet’s README](../../../packing/resources/web/de-winter-1549-review-2027-01-01/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-fsvg`; the import is bead `think-60an`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
