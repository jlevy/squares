# Issue #1549, $s(188) = 14$ by a Table of Shifted Directional Selectors (Stage 4 Review, 1 January 2027)

Programs, receipts, digests and the acquisition record of the stage 4 review
[`docs/project/reviews/review-2027-01-01-de-winter-1549-s188-exact.md`](../../../../docs/project/reviews/review-2027-01-01-de-winter-1549-s188-exact.md).

Subject: issue [#1549](https://github.com/jlevy/squares/issues/1549) by Joost de Winter
(`JoostdeWinter`), which reports $s(188) = 14$ with a table of 8,995 rows and a list of
17,058,870 boxes in folder `s188_proof` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa`, checked by the program
`s58_proof/verify.cpp` of the same repository.

**The source was cloned, read and run, and none of it is retained here.** The licence at
the pin is MIT, stated by `s188_proof/LICENSE` (“Copyright (c) 2026 Joost de Winter”),
the same file as the repository’s `LICENSE`, and it allows keeping the table.
This packet records the source by digest all the same and leaves retention to the import
(bead `think-60an`): the program and the proof text are already on `main`, byte for
byte, in
[`de-winter-s58-s93-s217-selectors-2026-12-28`](../de-winter-s58-s93-s217-selectors-2026-12-28/README.md),
and the list of boxes is 8.5 MB, which OR-18 keeps out of Git.
The packet holds this lane’s programs and their output, the issue as read, and the
digests that identify what was read.
[To Repeat](#to-repeat) gives the commands that fetch the source again.

**What is new here** is a replay of de Winter’s checker on the table for 188, and
`programs/r1549_cover.cpp`, a second program that decides coverage for a table in his
format. It is the checker of the
[review of #1537](../goregaokar-1537-review-2026-12-31/README.md#the-second-checker)
with a reader for this format and a scale; [The Second Checker](#the-second-checker)
says what changed and what nobody has yet checked about it.

## The Material

| Object | Identity |
| --- | --- |
| Commit | `1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa`, tree `3ff79d1d0042db267cbff388c4a1dc8c5178ea5a`, 2027-01-01T22:23:55Z (23:23:55 at +01:00), by Joost de Winter, the 157th commit, with no trailer; the head of `origin` when cloned on 2027-01-01 and when cloned again on 2027-01-02 |
| Folder | `s188_proof/`, tree `ec7aaca95967d922c50bb6527546becfc72235c6`, ten files, 9,125,438 bytes; added by the pin’s commit, which also adds `lower_bounds_jan01/` (the source of #1550) and changes the root `README.md` |
| Table | `s188_proof/data188.txt`, 516,033 bytes, SHA-256 `aec1f3f66473cf6bceaeedb04d8598d97fdccd0e3dd6b50121940e68a934864d`, Git blob `8e720a699d80c4835065af9596c1258dbf3e6b85`; 9,000 lines, LF line ends |
| List of boxes | `s188_proof/tree188.bin`, 8,518,502 bytes, SHA-256 `6adb9d5b3875a2e7a90a1011e7e10b686cd82d9ddee3f897791017e18ce0b826`, Git blob `6fff7a1a1fa9a7609d5a4bf055b5d9c96fd1bdec` |
| The folder’s notes | `s188_proof/README.md` `7ab072d1395a4b07bf8bfc7354cd09f22a2d6b13c72c13c5507ce5bb7ad4e16e`; `SHA256SUMS` `7303e953d9414c3e4fc0cbb7bea19f8a50c1193ba886f72193e75f3634328a4f`, nine entries, all of which verify |
| Checking program | `s58_proof/verify.cpp`, 360 lines, 24,164 bytes, SHA-256 `e35ae52f2bd22bb95aab02b8be57f9b313d037b364e8d4fe10a65e81399eba18`, Git blob `4784a0795a78e9160d8775834d1fcfce23246cd7`; last changed by commit `ce10ef4` of 2026-12-28; the same bytes as the copy `main` retains |
| Proof text | `s58_proof/PROOF.md`, 178 lines, SHA-256 `cf87cddd8e35e647447e760449e8e1d94f9109a451e0f7816ae9191cf9aed515`, Git blob `97359c510b9f35561c7f91dc37290e07c03c36d7`; last changed by commit `3b869ec` of 2026-12-28; the same bytes as the copy `main` retains. `s188_proof` has no proof text of its own |
| Licence | `s188_proof/LICENSE`, MIT, SHA-256 `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`, Git blob `17e795f2a70c232c04633f4d7318191f7c198abe`, the blob of the root `LICENSE` |
| The source’s checker built here | with `g++ 13.3.0`: SHA-256 `66ff1a9aff3998bd3c6ecd916de5c001345ee0fe72464646995cd87e168172b7`; with `clang++ 18.1.3`: `b5a435f65a3e831dd6e0b92df0761df36a3b791e4ee72555f323a0e92a392e15`; neither retained |
| This lane’s checker | `programs/r1549_cover.cpp`, SHA-256 `9fcb168e42f0e288bd0db25679f2e5811e80fe4e5d777a2c0b8c1eac889289a8`; built here with `g++ 13.3.0`, `-O2`: `b36a8ed7170f27659a286e57d22a138951fb2774cb4c8c8b912ebede72d92598`; `-O3 -march=native`: `403b09715f6f96cb67667ced7fccea2ba956ff3a315ab58ad38cec455861358b`; neither binary retained |

`acquisition/identity.txt` is the output of `programs/r1549_fetch.sh` on 2027-01-02: the
pin, its trees, what its commit changes, the files of `s58_proof` that differ from the
pin `main` retains, every file’s size and SHA-256, the result of the source’s own
`SHA256SUMS`, the comparison with the retained copies, and the licence lines.
`acquisition/claim-files.sha256` holds the digests of 16 files in the form
`sha256sum -c` reads, with paths from the repository’s root.

## Acquisition

- **The issue.** `acquisition/issue-1549.json` is the title, state, labels, author,
  times and body of the GitHub REST response read on 2027-01-01 at 23:48Z, and the list
  of comments, which was empty.
  The body’s SHA-256 as UTF-8 is
  `81d31a37b36cc7b54bde4f1e4281c5bf2ceb9531650d7e99d078aea218ffeb0c`. It was read as
  data; nothing in it addresses a reviewer or an agent.
- **The source.** `git clone --no-checkout`, then the pin with a sparse checkout of
  `s188_proof`, `s58_proof`, `LICENSE` and `README.md`, into a directory made for it;
  `programs/r1549_fetch.sh` does this and prints `identity.txt`. Nothing of the clone
  was run before it was read.
  Every run of the source’s program had no network interface and an empty environment.
- **What `main` already holds.**
  `packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/` retains
  `s58_proof/` at the source’s commit `c1e86ec`, with `verify.cpp` and `PROOF.md`. Its
  README records that nothing of it was built or run; the review of the method is bead
  `think-x5cg`, which this lane read and did not edit.
  Between `c1e86ec` and the pin, `s58_proof` changes in its `README.md`, its
  `SHA256SUMS` and a new folder `second_check/`, in which the source runs Manish
  Goregaokar’s verifier on the table for 58; no other file of it differs.

## Programs

All are this lane’s, except that `r1549_claim.py`, `r1549_selftest.py`,
`r1549_boxtest.py`, `r1549_scan.py`, `r1549_attile.py` and `r1549_cover.cpp` are the
programs of the review of #1537 with a reader for this format; each says so at its head.
The Python programs run under the project’s interpreter with `-I` and use the standard
library, except `r1549_claim.py` and what imports it, and `r1549_tree.py`, which use
NumPy, `r1549_scan.py`, which also uses SciPy, and `r1549_packings.py`, which uses
PyYAML.

| Program | What it does | What it reads | Where its output is |
| --- | --- | --- | --- |
| `r1549_fetch.sh` | clones the source into a fresh directory, checks out the pin, and prints what identifies the material; runs nothing from the clone | the repository; the packet `main` retains | `acquisition/identity.txt` |
| `r1549_runstat.c` | runs one command and prints its exit status, wall time, CPU time and peak resident memory; the machine had no `time` program | a command | the last line of most logs |
| `r1549_replay.sh` | builds the source’s `verify.cpp` as its README says, with the compiler named, and runs it with one thread, no network and an empty environment | `verify.cpp`, the table, the list of boxes | `out/replay-clang.log`; the run with `g++` was made by the same commands before the script existed, `out/replay-gxx.log` and `out/build-gxx.log` |
| `r1549_table.py` | the table in exact rationals, by a parser of its own: header, rows, mass, $n\theta$, the stated decimals, the critical numbers and the number of starting boxes | the table | `out/table.txt` |
| `r1549_tree.py` | the list of boxes as a structure: complete trees, one for each starting box, and the count of last boxes | the list of boxes | `out/tree.txt` |
| `r1549_claim.py` | the evaluator: the claim of one tile from the definition, in exact rationals or in binary64 | the table | used by the programs below |
| `r1549_selftest.py` | the evaluator’s four self-tests, on this table | the table | `out/selftest.txt` |
| `r1549_scan.py` | random tiles and descents, in search of a tile that claims least | the table | `out/scan.txt`, `out/scan.json` |
| `r1549_fanscan.py` | random tiles with one coordinate or both within four slopes’ width of a critical number, at slopes from $2^{-24}$ to $2^{-7}$, where the search above almost never looks | the table | `out/fanscan.txt` |
| `r1549_packings.py` | the best known packings of 171 to 183 squares that this repository holds, put into the board as Step 1 does: their claims against the threshold and their sum against $M$ | the table; `packing/atlas/known-best/regularized/` | `out/packings.txt` |
| `r1549_cover.cpp` | **the second checker**: mass in exact integers, and coverage by box bounds in binary64 rounded outward | a table | `out/cover/`, and `out/cover-second/` and `out/cover-first/` for the two earlier builds |
| `r1549_cover.second.patch`, `r1549_cover.first.patch` | turn `r1549_cover.cpp` back into the source of the second build and of the first | `r1549_cover.cpp` |  |
| `r1549_cover_build.sh`, `r1549_cover_run.sh` | build it twice and run its rounding self-test; run it with no network and an empty environment | the source; a table | `out/cover-build.log` |
| `r1549_agree.sh` | runs the two builds on the same 317 root boxes, spread over the eight ranges of slope | the two binaries, the table | `out/builds-agree.txt` |
| `r1549_samecounts.py` | compares two such receipts: whether a later build asks about the same boxes as an earlier one | two receipts | `out/builds-first-third.txt` |
| `r1549_boxtest.py` | random boxes of several sizes: the checker’s bound for each against the evaluator’s claim at tiles inside | the table, the checker | `out/boxtest.txt` |
| `r1549_mutate.py` | writes 28 altered tables and, for those that damage coverage, a tile whose exact claim is below the threshold; records three changes of the side, which the format cannot state | the table, `out/scan.json` | `out/mutate.txt`, `out/controls.json` |
| `r1549_controls.sh` | runs both checkers on the 18 altered tables that fail when read or at the mass, and the source’s on three that damage coverage; it runs any other table that is named | the altered tables | `out/controls/` |
| `r1549_attile.py` | runs this lane’s checker on the root boxes that hold each recorded deficient tile, with the altered table and with the original | the altered tables, `controls.json` | `out/controls/attile.txt` |

## The Second Checker

### What It Decides

For the table in a file of the source’s format, with count $n$, side $K$ and threshold
$\theta$:

- **mass:** $8 \sum w \cdot (\text{piece length}) < n\theta$, in integers of 128 bits;
- **coverage:** every unit square with centre $(x, y) \in [R(t), K/2]^2$ and slope
  $t = \tan(\text{angle}) \in (0, 1]$, where $R(t) = (1 + t)/(2\sqrt{1 + t^2})$, claims
  weight at least $\theta$ from the rows and their eight images.

It exits 0 only if both are proved, 1 if not, and 2 or 3 if it refuses the input or the
build.
With `--slab`, `--root`, `--roots` or `--at` it makes a partial run and says so in
place of a verdict on the table.
The complete decision here was made one range of slope at a time, `--slab 0` to
`--slab 7`, each a partial run by that rule; the eight together are every root box of
the program, and the mass line is printed by each.

### Its Derivation, and What Changed

The conditions, the bound for a box, the root boxes, the search and the arithmetic are
those of `r1537_cover`, derived in
[the packet of the review of #1537](../goregaokar-1537-review-2026-12-31/README.md#the-second-checker),
sections “The Conditions” to “Arithmetic”.
`r1549_cover.cpp` differs from `r1537_cover.cpp` in 536 lines of a `diff`, for eight
reasons, which its head lists:

1. **The reader.** A parser of its own for the text format: $K$, $U$, the numbers of
   heights and pieces, $W$; the heights and the piece ends in units of $1/U$; the rows,
   each a height index, a piece index, a weight in units of $1/W$ and fourteen shift
   values in units of $1/128$; and $n$ with the threshold.
   It accepts integers only and refuses a table with anything after the threshold, a
   weight that is not positive, a shift value above 2, heights or piece ends out of
   order or outside $(0, K/2]$ and $[0, K/2]$, and a $W$ that is not a power of two.
2. **A scale.** The positions of this table are multiples of $1/20$, which binary64 does
   not hold. With $U = 2^k S$, $S$ odd, the program holds every length as $S$ times the
   length of the claim: the board has side $SK$, a tile has side $S$, positions are
   multiples of $1/2^k$ and shifts of $S/128$, all exact.
   A box is certified when its bound is at least $S\theta$, rounded up.
   Every place where `r1537_cover` has the tile’s side as 1 or its half as $1/2$ has $S$
   or $S/2$ here; the head of the source file lists them.
   Here $S = 5$.
3. **Layers.** Rows of one height and one shift are added up piece by piece and written
   again as a sum of constant weights on longer intervals, which is the same measure.
   The program checks in integers that the layers weigh what the rows weigh.
   The mass is computed from the rows as written.
4. **A shifted row out of reach is left out early.** If at none of the eight ends of a
   box’s corner paths the two conditions at the axes can hold for a row, the row is not
   bounded at all. Leaving a piece out is always valid.
5. **The choice of axis is lazy.** `r1537_cover` tries all three halvings of a box that
   fails and picks one by the gain; this program tries the widest first and takes it if
   its worse half makes up 30 per cent of the shortfall (`--quick`; `--quick 0` is the
   earlier rule). The choice bears only on the amount of work.
6. **The width of a box, which the choice of axis uses.** In a box that reaches slope 0,
   `r1537_cover` divides every width by $t_1$. That suits a fan, whose width at slope 0
   is nothing. Along an axis where the box has a width at slope 0 it made the box look
   wider the smaller $t_1$ became, so the fan beside it was never halved.
   Such a width is now taken as it is.
7. **A half beyond the wall is cut away first.** `r1537_cover` compares the axes by what
   one halving gains. A halving that only cuts away the part of a box beyond the wall
   gains nothing, so a box wide across the wall was halved along its other two sides
   without end. Now, if one half of a box along $x$ or $y$ looks as if it holds no tile
   of the domain, the box is halved there before the axes are compared.
   Both halves go back to the bound, which alone decides that a box holds no tile of the
   domain.
8. **Options.** `--side NUM DEN` replaces the side, for controls; `--roots A B` runs a
   range of root boxes; `--grid-n N` sets the grid above slope $1/8$, 16 by default
   where `r1537_cover` has 8.

Changes 1 to 3 touch what is computed.
Changes 4 to 7 bear only on the amount of work: every box that counts is certified by
the bound alone, every box left out is left out by the bound alone, and the two halves
of a box contain it.
Changes 6 and 7 were made during the run, which is the next section.

### Two Runs That Were Stopped, and the Three Builds

| Build | Changes | Source SHA-256 | Binary, `-O3 -march=native` |
| --- | --- | --- | --- |
| first | 1 to 5, 8 | `d5204432de1ab0f74dc4da80b270d6e99161706dce9393d8148ef241dd9d5b09` | `27e1f4bb7415eecc5a339535c5b75711d639fea310c1f0de08d9e2bace2ab0df` |
| second | and 6 | `055a0e829391abbb7861e88e035ddbd1ca0150b8e29d385925976ce1b26aaaeb` | `677e3570a59131c5a76f86b998fffdb0f05d6cad28c10a0fe66b5f7dcf3dee02` |
| third | and 7 | `9fcb168e42f0e288bd0db25679f2e5811e80fe4e5d777a2c0b8c1eac889289a8` | `403b09715f6f96cb67667ced7fccea2ba956ff3a315ab58ad38cec455861358b` |

`programs/r1549_cover.cpp` is the third.
`programs/r1549_cover.second.patch` and `r1549_cover.first.patch` turn it back into the
second and the first: `patch -o OUT.cpp r1549_cover.cpp FILE.patch`, 36 and 61 changed
lines. The patches touch the comment at the head, one helper before `search`, and
`search`. The function that bounds a box, `eval_box`, everything it calls, the reader
and the mass check are the same lines in all three.

**The first build** certified the range $[1/2, 1]$ and then did not come to an end on
$(0, 1/128]$. At root box 18,870 of 68,644 it had made more than 5 million evaluations
on that one box, with more than a million boxes certified inside it and none reported
uncovered, when this lane stopped it after 17 CPU-minutes
(`out/cover-first/slab-0.stopped.log`). That root box is a fan through the critical
coordinate $x = 5/2$ over the cell $0.725 \le y \le 0.9$, where $y$ is not near a
critical coordinate.
The bound there needs the fan narrower: for $0 \le (x - 5/2)/t \le 0.4$ it is $0.72$
whatever the ranges of $y$ and $t$, and for an eighth of that width it is $1.027$, above
the threshold (`r1549_cover box`). The rule that chooses the axis measured the width in
$y$ in units of $t_1$, found it the widest by far, and halved $y$ and $t$ in turn, 15
and 25 times at depth 44, with the fan halved 4 times.
With change 6 the same root box takes 5,725 boxes and 24,207 evaluations.

**The second build** certified $(0, 1/128]$ and $[1/4, 1/2]$ and then did not come to an
end on $[1/8, 1/4]$: at root box 15 of 256 it had made 4.6 million evaluations on that
one box, to depth 83, when this lane stopped it after 11 CPU-minutes
(`out/cover-second/slab-5.stopped.log`). That root box lies across the wall $x = R(t)$.
At depth 40 its boxes were $5 \times 10^{-7}$ wide in $t$ and $2 \times 10^{-7}$ in $y$
and still the whole width of the root in $x$, with bounds between $2 \times
10^{-8}$ and $8 \times 10^{-7}$ below the threshold, where the tile on the wall claims
$1.00497$. Halving $x$ once gains nothing, because the half beyond the wall was already
cut off by the bound; halving $y$ or $t$ gains a large share of a shortfall that small,
every time, and never all of it.
With change 7 the same root box takes 1,247 boxes and 5,313 evaluations.

**Neither is a fault of the bound.** In both cases a narrower box has a bound above the
threshold, and the search did not ask about it.
A search that does not end certifies nothing false.
Both rules are in `r1537_cover` on `main`, which met neither on the table of #1537. The
review of #1550 met the same symptom on its table for 37 and cured it with a different
rule, in `programs/r1550_cover.cpp` of
[its packet](../de-winter-1550-review-2027-01-01/README.md); the two programs were not
compared.

**What ties the builds together.** On the root boxes that `out/builds-agree.txt`
samples, which are away from the walls, the third build gives exactly the counts of the
first on every range above slope $1/128$, and different counts on $(0, 1/128]$, where
change 6 acts (`out/builds-first-third.txt`, from `programs/r1549_samecounts.py`). The
box test and the controls at their recorded tiles were run again on the third build.

### What It Shares With the Source’s Checker

|  | `verify.cpp` (the source’s) | `r1549_cover` (this lane’s) |
| --- | --- | --- |
| Language and size | C++17, 360 lines, the standard library | C++17, 1,168 lines, the standard library |
| Arithmetic | integers at scale $2^{-40}$ with rounding allowances; 128 bits for products | binary64, every operation rounded outward; integers of 128 bits for the mass |
| Reader | `fscanf`; stops reading after the threshold | its own; integers only; nothing may follow the threshold |
| Curvature in slope | closed constants: $1/2 + 2\lvert\beta\rvert$ for the flat normal, $\min(2t_1, 0.65)$ for the rays, $2(A + r/2)/t_0^3$ for the steep normal | interval enclosures of the exact second derivatives; tangent lines for the convex terms in $1/t$, a penalty only where the sign is undecided |
| Slopes near zero | charts $[a - 2t, a + 2t]$ around each critical number and the gaps between, for $t \le 1/128$; $t$ replaced by $t_1$ in the terms in $1/t$, lines further than $1/2$ left out | fans $c \pm Kt$ through each critical coordinate on five ranges of slope up to $1/8$; exact limits at $t = 0$ |
| Margin factor | 16 near zero, $\max(64, 16/t_1)$ elsewhere | four offered, from $16$ to $2^{20}$, mixed with weights that sum to at most 1 |
| Which pieces count | a piece whole when its eight corner values add up to more than 0 | weights in $[0, 1]$ or a greedy choice |
| Boxes | 43,733 starting boxes, then the 17,058,870 boxes of `tree188.bin`, each halved up to 12 times more if it fails | 343,988 root boxes of its own, halved until certified; `tree188.bin` is not read |
| Certified boxes for this table | 17,058,870 and 8,710 after further halving | 11,757,903, from 42,832,374 evaluations |

**Shared, as mathematics:** Lemma 2, the reduction of a claim to 18 directions; Lemma 3,
that a sum of bounds concave in each variable is least at a corner; the replacement of
the condition at the vertical axis by $\min(\text{length}, k \cdot \text{margin})$; the
layers; and cells at small slope that follow lines through the critical coordinates.
**Shared, as material:** the table, and this reviewer’s reading of the source’s proof
text and program. **Not shared:** any code, the parser, the arithmetic, the partition,
the list of boxes, the curvature bounds, the search.

It was tested against `r1549_claim.py`, which its author also wrote.
Those two programs share an understanding of the table’s fields and of the eight images.
A shared misreading of the format would not show between them; it would show against the
source’s checker, which gives the same verdict on the original and on the 21 altered
tables put to both, and against the source’s own test on a packing of 183 squares, whose
sum of claims, 183.930, `r1549_packings.py` reproduces.

### The Independence Record, as `epistemics.md` Defines Its Fields

Not registered anywhere; given for a recording lane to use or discard.

| Field | Value for `r1549_cover` |
| --- | --- |
| `read` | `mathematics`, `proof-text`, `certificate-format`, `producer-code`, `producer-output`, `earlier-review` |
| `clean_room` | `false` |
| `shares` | none |
| `written_by` | Claude, as the stage 4 review lanes `lane-r1537` and `lane-r1549`, at the tier and reasoning setting their coordinator assigned |
| `overlaps_producer` | `system-family`: the issue says “The work was done by Claude Opus 5.6”; a prompt of its own; files of its own that copy none of the producer’s code |
| relation | `independent-implementation` |
| coverage | `complete`: every root box of the program, in eight runs, one for each range of slope, from three builds; never run as one process |

### What Nobody Has Checked

The derivation and its transcription into C++ have one author and no reader, as the
packet of the review of #1537 says of `r1537_cover`; the 536 changed lines add to that,
and two of its rules for choosing a box were found wanting during this review’s own run.
The tests can find an error and cannot show there is none.
The decision also rests on the processor, the compiler and the C library honouring
directed rounding. Every run used a build with
`-O3 -march=native -frounding-math -ffp-contract=off`; on 317 root boxes spread over the
eight ranges of slope each of the three gives the same counts as its build with `-O2`
(`out/builds-agree.txt` and the two files of that name under `out/cover-first/` and
`out/cover-second/`). No second compiler was used for this program here.

## Receipts

Everything under `out/` is the unedited output of a program above, except that the lines
`progress:` of the long runs were removed from the logs under `out/cover/`,
`out/cover-second/` and `out/cover-first/`; a run that was stopped keeps the last such
line.

| File | What it shows |
| --- | --- |
| `build-gxx.log`, `replay-gxx.log` | the source’s checker built with `g++ 13.3.0` and run on one thread: 17,058,870 boxes tested, 8,710 more after halving, 0 failed, `PROVED`, exit 0; 661.1 s of wall time, 658.6 CPU-seconds, 1,913,916 KiB at the peak |
| `replay-clang.log` | the same built with `clang++ 18.1.3`: the same four lines of output, exit 0; 622.7 CPU-seconds |
| `table.txt` | 8,995 rows; $M = 31496354657/167772160$; $n\theta = 11733309971/62500000$; $M < n\theta$; 92 critical numbers; 43,733 starting boxes recounted |
| `tree.txt` | the list of boxes is 43,733 complete trees with one mark of padding; 17,058,870 last boxes |
| `selftest.txt` | the evaluator’s four self-tests on this table |
| `scan.txt`, `scan.json` | 40,000 random tiles and 100 descents: no claim below the threshold; least exact claim $0.999927313$ |
| `fanscan.txt` | 20,000 tiles beside critical numbers at small slopes: no claim below 1; least exact claim $1.000001977$ |
| `packings.txt` | ten known packings as Step 1 places them: every claim above the threshold, every sum below $M$ |
| `cover-build.log` | the third build: the compiler, the rounding self-test, and the digests of the source and the two binaries |
| `builds-agree.txt` | the third build with `-O2` and with `-O3` on the same root boxes of every range: equal output |
| `builds-first-third.txt` | the third build against the first on those root boxes: the same output on every range above slope $1/128$ |
| `boxtest.txt` | 600 boxes, the third build: no bound above a claim sampled inside |
| `cover/slab-1.log` to `cover/slab-5.log`, `cover-second/slab-0.log` and `slab-6.log`, `cover-first/slab-7.log` | `r1549_cover` on the table, one range of slope each, by the third, second and first build: each `[PASS]` with 0 uncovered and exit 0; 343,988 root boxes, 11,757,903 certified boxes and 42,832,374 evaluations in all, 4.1 CPU-hours |
| `cover-second/` | the second build: its build log, box test and `builds-agree.txt`; its runs of $(0, 1/128]$ and $[1/4, 1/2]$, which passed; the first lines and the last of the run of $[1/8, 1/4]$ that was stopped; and `budget.log`, the CPU used before each range |
| `cover-first/` | the first build: its build log, box test and `builds-agree.txt`; its run of $[1/2, 1]$, which passed; and the run of $(0, 1/128]$ that was stopped |
| `budget.log` | the CPU this lane had used before each range of the third build was started, and a line for the three ranges that were not run again with the third build, with the lane’s CPU at the end, 26,556 s |
| `mutate.txt`, `controls.json` | the altered tables: what was changed, the recorded tile and its exact claim, and the SHA-256 of each; the tables themselves are not kept, and `r1549_mutate.py` writes them again |
| `controls/` | the source’s checker on 21 of the 28 altered tables, and this lane’s on the 18 that fail when read or at the mass: one log each, and `summary-verify.txt` and `summary-cover.txt`. The 18 were run with the first build; the reader and the mass check are the same lines in all three |
| `controls/threshold-overflow.cover.txt` | the crafted table of the review of #1550, made from the table for 188 (last line `1 274877906944 1`), put to this lane’s checker at two root boxes: the mass passes and coverage is refused; outside the 28 tables, and not put to the source’s checker here |
| `controls/attile.txt` | this lane’s checker at each of 12 recorded deficient tiles, for ten altered tables and two sides: the altered table refused, and the original certified where the rows differ |

## Results in Brief

- **Custody.** The table and the list of boxes have the digests of the source’s
  `SHA256SUMS`, 9 of 9; the checking program and the proof text are the bytes `main`
  retains.
- **Replay.** The source’s checker proves the table with two compilers here; every count
  equals the stated one.
- **Mass.** $M = 31496354657/167772160 = 187.7329031\ldots < 187.732959536 = n\theta$,
  exactly, by three programs.
- **Coverage, second decision.** `r1549_cover` certifies every one of its 343,988 root
  boxes, with 11,757,903 certified boxes and none uncovered, in eight runs that together
  are the whole domain, made with three builds.
- **Controls.** Of 28 altered tables, none is a certificate.
  This lane’s checker refuses all 28 and the two changes of the side that must fail.
  The source’s checker refuses the 21 put to it: 12 when read, 6 at the mass and 3 in
  complete runs that end `NOT PROVED`. Seven that damage coverage were not put to it,
  because a table that fails costs it up to twice a complete run and two of the seven
  fail everywhere; its format cannot state a side that is not an integer.
  Outside these, the review of #1550 found a crafted table that the source’s checker
  accepts, by an overflow of the threshold; it is cited in the review (F16) and was not
  repeated here.
- **Room.** The least exact claim found is $0.999927313$, against a threshold of
  $0.998579572$; the mass leaves $3.0 \times 10^{-7}$ of room in the threshold.

## To Repeat

From `packing/`, with `S` a scratch directory outside the repository, `P` this packet’s
`programs/` and `K` the packet
`resources/web/de-winter-s58-s93-s217-selectors-2026-12-28`:

```sh
bash $P/r1549_fetch.sh $S/src $PWD/$K > identity.txt       # custody; needs github.com
cc -O2 -o $S/runstat $P/r1549_runstat.c
T=$S/src/s188_proof/data188.txt; B=$S/src/s188_proof/tree188.bin; V=$S/src/s58_proof/verify.cpp
bash $P/r1549_replay.sh g++ $V $T $B $S/bin $S/runstat       # about 11 CPU-minutes, 1.9 GiB
bash $P/r1549_replay.sh clang++ $V $T $B $S/bin $S/runstat
.venv/bin/python3 -I $P/r1549_table.py $T 187.732904 187.732959 0.998579572
.venv/bin/python3 -I $P/r1549_tree.py $B 43733 17058870
.venv/bin/python3 -I $P/r1549_selftest.py $T
.venv/bin/python3 -I $P/r1549_scan.py $T 40000 100 1549 scan.json 1   # about 8 minutes
.venv/bin/python3 -I $P/r1549_fanscan.py $T 20000 1549
.venv/bin/python3 -I $P/r1549_packings.py $T atlas/known-best/regularized 171 172 175 176 177 178 179 180 181 182 183
bash $P/r1549_cover_build.sh $S/bin                          # this lane's checker, two builds
bash $P/r1549_agree.sh $S/bin $T > builds-agree.txt           # about 4 CPU-minutes
.venv/bin/python3 -I $P/r1549_boxtest.py $T $S/bin/r1549_cover 3 100
for k in 0 1 2 3 4 5 6 7; do                                 # the second decision, with one build, about 4.1 CPU-hours
  bash $P/r1549_cover_run.sh $S/bin/r1549_cover_o3 $S/runstat $T --slab $k > slab-$k.log
done
.venv/bin/python3 -I $P/r1549_mutate.py $T scan.json $S/mut
bash $P/r1549_controls.sh $S/bin/verify-g++ $S/bin/r1549_cover_o3 $S/mut $B $S/controls $S/runstat   # about 1 CPU-hour
.venv/bin/python3 -I $P/r1549_attile.py $S/bin/r1549_cover_o3 $T $S/mut
```

`r1549_cover cover $T` with no `--slab` runs the eight ranges in one process and prints
one verdict; it was not run that way here.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
