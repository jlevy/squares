# De Winter’s Claim That $s(476) = 22$ by a Finite Covering Certificate (#1416): Stage 4 Review With a Complete Run of the Checker

**Date:** 2026-12-24 UTC. **Subject:** issue
[#1416](https://github.com/jlevy/squares/issues/1416) (“Exact value s(476) = 22, the
case k = 22 of s(k² − 8) = k”), filed 2026-12-24T08:14:43Z by `JoostdeWinter`, with no
comment and no label when read.
Its credit line: the method, the checker and its proof are by asa.jp and build on the
area-and-line measures of Poojan Vachharajani; GPT-6.3 Astra made the new table, the
faster check and the Lean data; Claude Opus 5.6 repeated the complete runs on a second
machine.

**The material is public and was read.** Everything is in the folder `s476_proof` of
`JoostdeWinter/square-packing`.

| Pinned object | Identity |
| --- | --- |
| The source | [JoostdeWinter/square-packing@97b89e9a](https://github.com/JoostdeWinter/square-packing/tree/97b89e9a519832ac046898290b77a35e8565c92a/s476_proof), commit `97b89e9a519832ac046898290b77a35e8565c92a`, tree `4ec078cb73824be3ee0890d4bb112636e46cd68d`; folder `s476_proof`, tree `a56346d24ed97a4df2a94b2d212859521044d40b`, 329 files, MIT |
| The table | `original/certificates/cover_k22.txt`, SHA-256 `55854bd30375177610b2dcba338ffd6f64c43f125777fafbb15df06a0dc578ed`, 174,710 bytes; as the issue states |
| The checker | `original/certificates/verify_exact.c`, SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc`; as the issue states |
| The checker’s origin | [asa20261224/squares-k2-minus-8@c3938276](https://github.com/asa20261224/squares-k2-minus-8/tree/c393827610a703c1f017c534c4a9905e49971070), `exact/verify_exact.c`: the same bytes, one Git blob `a9735c7da69d` in both repositories |
| The faster check | `run.py` `d9f00051…604a`, `src/cover.h` `6dc131ce…9819`, `src/replay.c` `98d79ca5…a05f`, `src/search.c` `40fbdbb9…e4ae`, `PROOF.md` `e810f990…4288`, `guide.xz` `842af836…1b37` (unpacked `c00e3582…cc82`) |

**Reviewed at:** `main` at `9fc6518c30` (the merge of #1415). The branch was merged with
`main` at `6a8f656e9f` (the merge of #1417) before it was pushed; that brought the
intake row of this issue, which this review did not use, and it changed no entry of
`results.yaml`: the comparison with the register gives the same result after the merge.

**Reviewer:** Claude Fable 5.2, run as the blind Stage 4 review lane `lane-r1416` (bead
`think-6mvt`). The checker and its proof are by Claude Opus 5.6, the issue says Claude
Opus 5.6 repeated the runs, and the audit of the checker that this review leans on is by
Claude Fable 5.2: **the reviewer, the author of the checker and its auditor are of one
model family** (F12). The table is by a model of another family.
The lane froze its plan, its statement of what must hold and its controls (`8352d0756a`)
before the source was cloned, its own table program (`de19972786`) before any program,
proof text or log of the folder was opened, and its findings (`c7b3e35ed3`) before this
document was written.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1416-review-2026-12-24/`](../../../packing/resources/web/de-winter-1416-review-2026-12-24/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit,
novelty or retrieval.

## Verdict

**The computation the claim rests on reproduces here in full.
The unmodified checker, compiled here and run once over the whole table in one process,
tested 538,222,840 regions, left none open and ended in
`PROVED: s(22^2-8) = s(476) = 22`; every line of its output equals the author’s two logs
apart from the seconds.
The table is the stated one, the checker is byte for byte the program the review of
#1405 audited, the mass is below 476 by exact arithmetic of three programs, and nothing
found here contradicts the claim.**

**What the claim then rests on is the soundness of that C checker**, which the review of
#1405 read in full and tested and did not prove, with one stated gap in what its test
can see. This review did not read the checker again.
It adds the run, the table’s checks, controls on side 22, and one caution about its own
point checks (F5).

| Question | Answer | How |
| --- | --- | --- |
| Are the table and the checker the stated files? | **yes, verified here** | SHA-256 of both; the checker compared byte for byte with asa.jp’s pin |
| Is the mass below 476, and does the checker’s rule give $c = 8$? | **yes, verified here** | $36798468062413/77309411328 = 475.98950025\ldots$ by three programs; $484$ less the mass is $8.0105$ |
| Does a complete run of the unmodified checker print `PROVED` for 476? | **yes, verified here** | one process, 11 start columns, 1,163 CPU-seconds, no open box, no trap |
| Does the run equal the author’s? | **yes, verified here** | 538,222,840 bounds, 237,279,648 accepted boxes, 197,880 skips, smallest bound 482 ticks: equal to both logs |
| Is every closed unit square at least 1? | **verified by that run, given the checker; not verified apart from it** | outside the checker: every upright square exactly, and about 409,000 tilted squares at points, none below 1 |
| Is the checker sound? | **not examined again**; no defect found by the review of #1405, not formally verified | that review’s F4 to F8, with its limit on second-order remainders |
| Does the checker refuse this table when damaged? | **yes, verified here** | five planted files of side 22: three refused on reading, one `REJECTED: open boxes`, one with $c = 7$ |
| Does the claim contradict `main`? | **no, verified here** | standing side 22 at 476 to 484; registered lower bounds $21.957$ and $21.9568$ at 476 |
| Is the faster check sound? | **reported apart; no defect found, by reading and by test**; not needed for the claim | replayed here; its tree rebuilt byte for byte; two of three planted errors detected |
| Is the Lean theorem for 476 checked? | **not replayed** | the trusted files equal asa.jp’s pin; 148 evaluations by compiled code; no toolchain here |

## Claims by Status

*Verified here* means decided by this lane’s own program or by a run made here.
*Verified by reading* means read in the source at the pin and checked by no program.
*Not checked* means stated by the reporter and not examined beyond that.

| Claim of issue #1416 | Status | Result |
| --- | --- | --- |
| “The 22 × 22 grid without eight squares gives $s(476) \le 22$” | on `main` | the grid is the standing packing at 476 |
| “A finite table in asa.jp’s format puts weight on the open board of side 22” | verified here | `FINITE 22 12 4294967296`; $132 \times 132$ cell densities, 11 rows of 132 line densities; entries from 0 to $2^{35}$; symmetric in the diagonal |
| “The whole board weighs 475.98950” | verified here | $36798468062413/77309411328 = 475.9895002471\ldots$, below 476 by $811729715/77309411328 = 0.0105$ |
| “Every closed unit square inside it weighs at least 1, at every position and angle” | verified here by the complete run of the checker; given the checker | F1; at points outside the checker, F4 |
| “asa.jp’s checker confirms this in exact integer arithmetic” | verified here | the run |
| “The argument is in Sections 2, 3.1 and 5 of asa.jp’s PROOF.md” | verified by reading, in the reviews of #1399 and #1405 | the folder’s copy of that file equals the pin byte for byte |
| “The checker accepts any side from 6 to 30” | verified by reading, in the review of #1405 | its F4 |
| Table SHA-256 `55854bd3…78ed` | verified here |  |
| Checker “byte for byte `exact/verify_exact.c` of #1399 at commit c393827”, SHA-256 `b6b4fd2e…6efc` | verified here | `cmp` against a clone of that commit |
| “The unchanged checker went through the whole table in one run on each of two machines” | verified by reading the two logs; a third such run made here | each log has the eleven column lines and `PROVED` in one output |
| “Both runs tested 538,222,840 regions, left none open and ended in `PROVED: s(22^2-8) = s(476) = 22`” | verified here | the same here |
| “They took 20 and 41 CPU minutes” | verified by reading | 19 min 37 s and 2,440.5 s in the logs; 19 min 23 s here |
| “`python3 -B run.py` also covers every position and takes 1 to 2 CPU minutes” | the run verified here; “covers every position” verified by reading | `PASS: s(476) = 22` in 69.8 CPU-s with one worker |
| “It uses a sharper estimate, which is proved in the folder’s PROOF.md” | verified by reading as an argument; its rounding not derived again | F10 |
| “The result also follows without it” | verified here | the complete run uses none of it |
| “The folder contains asa.jp’s Lean project with the data for side 22” | verified here | 27 Lean files, the lakefile, manifest and toolchain equal the pin |
| “The theorem for 476 squares compiled on one machine, with `native_decide`” | not checked | the author’s log read; not built here |
| “The search for the table started from a corner of asa.jp’s table for side 24” | not checked | no non-zero cell is equal to that table’s (F9) |
| “Tessera’s table was not used” | not checked | that table has not been read by this project |
| “The best earlier lower bound for 476 is 21.957, from my #1330” | verified here | T-441 holds $21957/1000$; T-458 gives $21.9568$ at $k = 22$ |
| The models named | as stated |  |

## Scope and Order of Work

1. **Before the source was cloned** the lane read the issue, the reviews of #1405 and
   #1399 with their packets, and the register; wrote what must hold (B1 to B8 of
   `programs/plan.md`) and eight controls; ran the comparison with the register; and
   pushed all of it (`8352d0756a`).
2. **Before any program, proof text or log of the folder was opened** it cloned both
   repositories without checkout, took the two digests, compared the checker with the
   pin, and wrote `r1416_table.py`, which reads the table as data.
   That program was run once before its freeze, on asa.jp’s table for side 24, where it
   returned the mass the two earlier lanes hold.
   It was pushed (`de19972786`) before the table of side 22 was parsed.
3. **Then** the checker was compiled and the complete run started; the table was checked
   with `r1416_table.py` and with the earlier lanes’ clean-room programs, unchanged from
   `main`; the controls were run.
4. **Only then** the folder’s `README.md`, its logs, `PROOF.md`, `DETAILS.md`, `run.py`
   and `src/` were read, and the faster check was built and run.
   The shim `r1416_fast_shim.c`, three mutated copies of `src/cover.h`, the wrapper
   `r1416_wrap1399.py` and the probe `r1416_probe.py` were written after reading and are
   labelled so.
5. **Findings were frozen** (`c7b3e35ed3`) before this document was written.

**The lane was blind to the table, the logs, the faster check and the Lean data.
It was not blind to the checker**: the earlier reviews describe it, and this reviewer
model audited it the day before.

The source was handled as untrusted: clones without checkout, files written out of Git
objects into a directory of their own, Python with `-I`, each program read before it was
compiled or run, and every run of compiled source code with an empty environment, in a
network namespace with no interface, under a limit of CPU time.

## The Claim Against the Record on `main`

**The claim contradicts nothing on `main`.**

| Count | $22^2 - n$ | Standing side | Tier | Register entries that name the count |
| ---: | ---: | ---: | --- | --- |
| 476 | 8 | 22 | grid | T-441, a lower bound: $s(476) \ge 21957/1000 = 21.957$ |
| 477 | 7 | 22 | grid | T-442 and T-443: $s(477) = 22$; T-467, a reported formalization |
| 478 to 484 | 6 to 0 | 22 | grid | none; $s = 22$ follows from $s(477) = 22$ and the grid |

- **Lower bounds at 476.** T-441 gives $21.957$, from issue #1330. T-458, the family
  bound $s(k^2 - 8) > k - 0.95/k$ for $k \ge 10$, gives $9661/440 = 21.9568\ldots$ at
  $k = 22$, a little below T-441. Both are below 22, so each is implied by the claim.
- **Upper bounds.** Only the grid.
  The largest count with a standing side below 22 is 465, which is $22^2 - 19$.
- **T-442 and T-443.** $s(477) = 22$ is registered.
  The claim is the count below it: $s(476) \le s(477) = 22$ is known, and the claim says
  the two are equal.
- **What would be new.** One count, 476. The gap `main` holds there is
  $21.957 \le s(476) \le 22$.
- **Beside issues #1399 and #1405.** #1399 is $s(k^2 - 8) = k$ for $k \ge 24$, replayed
  in full by this project’s lane and not registered.
  #1405 is $k = 23$; its witness has not been read, so it is not checked.
  If all three held, $s(k^2 - 8) = k$ would hold for every $k \ge 22$.
- **Which $k$ would stay open.** The grid of side $k$ is the standing packing of
  $k^2 - 8$ squares for every $k$ from 8 to 21, with a registered lower bound below $k$
  at each, so the equality is open for those fourteen sides.
  For $k \le 7$ a packing below $k$ stands (at 41 squares the standing side is $6.9267$)
  and the equality is false.

`r1416_register.py` makes the comparison and refuses if a standing side is below 22;
`out/register.json` has the rows and `out/family-below-22.json` the sides below 22.

## Material and Identity

- **The commit.** `97b89e9a5198` was the head of the default branch when cloned at
  09:02Z, committed at 08:06:48Z, eight minutes before the issue.
- **The two digests** of the issue are those of the files at that commit.
- **The checker is asa.jp’s file.** `cmp` finds no difference from
  `exact/verify_exact.c` at `c393827610a7`, and Git stores one blob for both.
  Its SHA-256 is the one the reviews of #1399 and #1405 record for the file they read.
  So the reading of the review of #1405 is a reading of this file.
- **The folder’s own lists.** `SHA256SUMS` has 328 lines and `original/SHA256SUMS` 298;
  every line agrees with the file it names.
- **`original/` is asa.jp’s tree cut down and extended.** 33 files are at the same path
  with the same bytes, `PROOF.md` among them; the two C programs are moved; `README.md`,
  `SHA256SUMS` and one import line of `lean/SqCover.lean` are changed; 261 files are
  new; 118 files of the pin are absent, which are the data and searches for 24, 25 and
  the pattern.

`out/identity.txt` has every digest and comparison.

## The Table Without the Checker

Three programs read the table, none of them the checker’s: `r1416_table.py` of this
lane, `r1405_spot.py` of the 1405 lane, and `r1399_measure.py` of the 1399 lane.
The third was written for sides 24 and 25 and asks for 12 line rows; side 22 has 11. The
wrapper `r1416_wrap1399.py` replaces its loader and nothing else, and returns the 1399
lane’s own figures on the table for side 24.

| Check | Result |
| --- | --- |
| Header and shape | `FINITE 22 12 4294967296`; 143 rows of 132 integers; digits, spaces and newlines only |
| Range | every entry from 0 to $2^{35}$; largest cell density $6.1317$, largest line density $1.9051$; 2,188 of 17,424 cells and 30 of 1,452 line entries are zero |
| Symmetry | the quarter table equals its transpose; the full measure has the mirror symmetries by construction |
| Mass | $294387744499304$ units of $1/(144 \cdot 2^{32})$, that is $36798468062413/77309411328 = 475.989500247110\ldots$; area part $302.03$, line part $173.96$ |
| $476 - \text{mass}$ | $811729715/77309411328 = 0.01049975\ldots$ |
| $484 - \text{mass}$ | $619287020339/77309411328 = 8.01049975\ldots$, so the largest $c$ with mass below $484 - c$ is 8, and $n = 476$ |
| The three programs | the same mass; the checker’s own first line prints the same fraction, $4954296162712/618475290624$ |

The folder’s `PROOF.md` states the mass as $294387744499304/618475290624$, which is the
same number.

### Squares at Points

| Squares | Number | Below 1 | Least $\mu(Q) - 1$ |
| --- | ---: | ---: | --- |
| **every upright square**: all one-sided limits on the lattice of spacing $1/12$ | 254,016 | 0 | $6.095 \cdot 10^{-5}$, the square in the corner |
| tucked into the corner, 15 tilts | 45 | 0 | $6.095 \cdot 10^{-5}$ |
| along the bottom wall | 192 | 0 | $2.737 \cdot 10^{-5}$ |
| upright, an edge on an integer line, just short of it, just past it | 627 | 0 | $6.100 \cdot 10^{-5}$ |
| slightly tilted, the lowest vertex on a crossing of two lines | 132 | 0 | $7.842 \cdot 10^{-5}$ |
| tilted by 45° to within $10^{-5}$ | 276 | 0 | $2.638 \cdot 10^{-5}$ |
| random, all tilts | 6,000 | 0 | $1.391 \cdot 10^{-4}$ |
| random, within one unit of the bottom wall | 2,000 | 0 | $1.367 \cdot 10^{-3}$ |
| 400,000 in floating point, descent from the 100 lowest, 40 exact rechecks | 400,000 | 0 | $2.594 \cdot 10^{-5}$ |

The first row is a proof for upright squares, by the argument of the review of #1399:
the measure is bilinear between lattice points, so its infimum is one of the limits.
Every other row is evidence at points.
The two evaluators agree on the 40 rechecked squares to the last bit of the recorded
number.

**The margins are about a fifth of those of the table for side 24**, where the least
upright excess is $3.32 \cdot 10^{-4}$ and the least sampled value
$1 + 2.69 \cdot 10^{-4}$.

### How Little the Point Checks Show

**They would not have caught a violation of depth $10^{-9}$, and this was measured.**
The folder keeps an earlier table, `original/trials/side22-before.txt` (SHA-256
`9feda9d5…a754`, mass $475.9946$), which its README calls invalid.

| Check on the earlier table | Result |
| --- | --- |
| Every upright square, 254,016 limits | none below 1; least excess $6.59 \cdot 10^{-5}$ |
| 9,272 exact squares, the same kinds as above | none below 1 |
| 400,000 sampled squares with descent and exact rechecks | none below 1; least $1 + 2.65 \cdot 10^{-5}$ |
| The folder’s search, `src/search.c` | `unresolved root 66072 …, lower estimate -7`, `REJECTED: unresolved box`, after 21.9 CPU-s |
| This lane’s exact evaluator at the reported box, with a descent of 169 evaluations | **a square of measure $1 - 1.368 \cdot 10^{-9}$**: bounding box corner at $(1.99178, 6 - 2.4 \cdot 10^{-12})$, $u = 0.0526785$, a tilt of about 6° |

So the earlier table is invalid, as the folder says, and every point check of this
review passes on it.
At the same place the final table has $\mu(Q) - 1 = 3.59 \cdot 10^{-5}$. **The point
checks rule out a gross error in the table or in the reading of its format.
They are no evidence for the covering inequality to the depth that matters; that
evidence is the exhaustive run alone.**

## The Complete Run

The checker was compiled here with gcc 13.3.0 and the issue’s flags less two:

```sh
gcc -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  original/certificates/verify_exact.c -o verify_exact
./verify_exact original/certificates/cover_k22.txt
```

`-march=native` and `-fopenmp` were left out, so the binary is generic and has one
thread.
It ran once, in one process on one core, with no column arguments, so the program
itself printed the claim; no partial runs were put together.

| Line | Here | First machine (`original/evidence/exact22.out`) | Second machine (`evidence/second_machine/verify_exact.log`) |
| --- | --- | --- | --- |
| mass | `K^2 - total mass = 4954296162712 / 618475290624 = 8.010499752889801..., so c = 8` | equal | equal |
| start column 0 | bounds 31,570,071; accepted boxes 13,590,413; special 6,255; open 0 | equal | equal |
| start columns 1 to 9 | nine lines | equal, each | equal, each |
| start column 10, the running totals | bounds 538,222,840; accepted boxes 237,279,648; special 197,880; open 0 | equal | equal |
| smallest accepted bound | 482 ticks of $1/(144 \cdot 2^{44})$ | equal | equal |
| last line | `PROVED: s(22^2-8) = s(476) = 22` | equal | equal |
| CPU | 1,162.9 s, one thread, gcc 13.3.0 | 2,440.5 s, gcc 14.2.0, OpenMP | 1,177.2 s, gcc 13.3.0, OpenMP |
| exit, traps | 0, none |  |  |

The comparison is by `diff` of the three outputs with the seconds removed: no
difference. The run took 19.4 CPU-minutes, inside the coordinator’s exception of 75 for
this one computation.

- **The smallest accepted bound, 482 ticks, is $1.9 \cdot 10^{-13}$.** For side 24 it is
  29,456 ticks. The program subtracts 16,384 ticks from every bound for its undirected
  roundings, and the differential test below finds that none of that allowance was used
  in the tightest box tried, so a positive bound of any size is a bound.
  It does say that the search works closer to its limit here than on the earlier tables.
- **Three builds agree.** gcc 13.3.0 without OpenMP here, gcc 13.3.0 and gcc 14.2.0 with
  OpenMP and `-march=native` in the logs.
  The review of #1405 had not run the checker under OpenMP; as for side 24 in the review
  of #1399, a single thread here gives the counts of the author’s threaded runs.
- **The folder also holds eleven runs of single columns** (`original/evidence/b22/`),
  each ending in `PARTIAL RUN`. The claim does not need them: both complete logs are
  single runs.

## Controls

Every planted file is made from the table by `r1405_plant.py` of the 1405 lane, whose
designs were fixed in that review before the checker was read.

| Control | File | Outcome, exactly |
| --- | --- | --- |
| D0 | the table, all columns | `PROVED`, as above |
| D1 | the 144 cells of the corner block set to 0, start column 0 | 90 lines `open: …`; `start column 0 done: bounds 55772639, accepted boxes 20513204, special 6255, open 4371, 102 s`; `REJECTED: open boxes`; exit 1 after 102.0 CPU-s |
| D2 | the exact evaluator on the file of D1 | 62 of 9,272 squares below 1, the least at $1 - 2.1 \cdot 10^{-2}$: the planted error is a violation |
| D3 | one cell raised by 1000 and its diagonal image left; one cell at $2^{35} + 1$; one cell at $-1$ | `REJECTED: diagonal symmetry`; `REJECTED: entry missing, negative or too large`, twice; all at once |
| D4 | cell densities times $1001/1000$: mass $476.2915$, start column 0 | `K^2 - total mass = 4767498578144 / 618475290624 = 7.708470573390109..., so c = 7`; column accepted; `PARTIAL RUN: columns 0 to 0 accepted, no claim`; 56.4 CPU-s. With $c = 7$ no run of this file could print a claim about 476 |
| D5 | the point checks on the table | none below 1; the section above |
| D6 | the differential test on the table | no bound above an exact value; the section below |
| D7 | the table against asa.jp’s table for side 24 | F9 |

**The checker accepted none of the damaged copies.** D1 is the control the brief asked
for: a rejection after a search, on side 22, in under two CPU-minutes.

## The Checker’s Bounds Against Exact Values on This Table

`r1405_diff.py` of the 1405 lane, unchanged, with the source’s own harness
`exact/test_exact.c` from asa.jp’s pin: the compiled checker’s bound for a box against
the exact value of $\mu(Q) - 1$ at five points of the box.

| Boxes | Number | Bound above an exact value | Least exact value less bound, in ticks |
| --- | ---: | ---: | ---: |
| random, sizes from $2^{-30}$ to 1 cell, placed on walls, lines and cell boundaries | 1,000 | 0 | 16,423.80 |
| boxes the checker’s search accepts | 1,001 | 0 | $3.95 \cdot 10^{11}$ |

Of the random boxes 972 had a positive bound, 359 with the bound for small tilts as the
larger and 641 with the first-order bound.
The least difference, 16,424 ticks, is 40 above the 16,384 the program subtracts, as on
the tables of sides 24 and 23 in the review of #1405.

**The limit of this test is the one that review found**: of four planted errors in the
checker it did not detect the dropped second-order remainder (its M2), so the remainder
constants of the first-order line bound rest on that lane’s derivation alone.
This review did not repeat the four mutations and did not close that gap.

## The Faster Check, Reported Apart

**The claim does not depend on anything in this section.** The issue says so, and the
complete run above uses none of it.

### What It Is

`src/cover.h` is asa.jp’s checker with its area part rewritten: `edge`, `prepare` and
the jump tables are new, and the two line bounds, the loaders, `outside` and `halve` are
kept. `src/replay.c` walks a stored tree of bisections, `guide.xz`, and recomputes a
bound at every leaf; `src/search.c` builds that tree from the table alone.
`run.py` compiles `replay.c` in a temporary directory, unpacks the guide, checks both
digests and compares the last two lines with the expected ones.

### The Estimate, by Reading

The original bounds the change of the area’s three derivatives over a box by the time an
edge spends within reach of a cell side, times the largest jump of the density across
that side. The folder’s `PROOF.md` replaces this with a “crossing lemma” and three
changes:

1. **The error is integrated along the path from the centre of the box**, not taken at
   its far end.
   $F(p) - F(c) = G \cdot \Delta + \int_0^1 (\nabla F(c + \lambda\Delta) - G) \cdot
   \Delta\,d\lambda$, and at the interpolation parameter $\lambda$ an edge point is
   displaced by at most $\epsilon + \lambda H$, which averages to $\epsilon + H/2$. This
   is where the factor of two comes from.
2. **One side per grid line.** On a fixed edge the points on one side of a grid line
   form an initial interval of the parameter, for the reference edge and for the moved
   one, because the sign of each edge component does not change for tilts from 0° to
   45°. So the set of points whose side differs lies on one side of the reference
   crossing, and the larger of the two possible jumps is charged, not their sum.
3. **Diagonal neighbours at half price.** A point that changes cell diagonally has
   crossed two lines and is charged at both, so each side stores the larger of the
   direct jump and half of either diagonal jump.

This lane followed each step and the derivation of $V_x$, $V_y$ and $V_\theta$ from
them, and checked the four pairs of vertex speeds against the code (`aC`, `aS`, `aD` in
`prepare`): **the argument is sound as read.** The identity in step 1 needs only the
integral of the gradient error, which is what the lemma bounds.
What was **not** derived again: the rounding paragraphs (“Rounding and the edge
traversal”, “Integer checks and completeness”) and the saturation cases of `direction`.
The kept line bounds are kept to the letter: the 116 lines from the bound for small
tilts to the end of `first_order` are the same in `cover.h` and in asa.jp’s file.

### Runs

Built here with the same sanitizer flags, without `-march=native` and without OpenMP,
except where `run.py` builds for itself.

| Run | Result | CPU |
| --- | --- | ---: |
| `replay` with the guide | `roots 470448 splits 34759717 first 28010571 paired 7137901 outside 81693 open 0 minimum 7899`, then `PASS: s(476) = 22`; the eleven column lines equal the author’s two logs | 82.5 s |
| `search` without the guide | the same count line and `PASS`; `bounds 69908189`; **the tree it writes equals the unpacked guide byte for byte**, SHA-256 `c00e3582…cc82` | 159.8 s |
| `run.py --workers 1`, as shipped, under `python -I -B` | `PASS: s(476) = 22`, exit 0 | 69.8 s |
| `search` on the earlier trial table | `REJECTED: unresolved box` | 21.9 s |

The replay tests 35,148,472 regions against the checker’s 538,222,840, a factor of 15.3,
and here takes 82.5 CPU-seconds against 1,162.9, a factor of 14.1.

### The Estimate Against Exact Values (Designed After Reading)

`r1416_fast_shim.c` includes the folder’s `src/replay.c` unchanged and exports its
bounds under the names of asa.jp’s harness, so `r1405_diff.py` runs on it unchanged.
Its second part takes leaves of the guide in place of boxes of a search.

| Copy of `cover.h` | Random boxes with a bound above an exact value | Leaves with one | Least difference in ticks, random | Detected |
| --- | ---: | ---: | ---: | --- |
| unchanged; 1,000 boxes and 1,002 leaves | 0 | 0 | 16,423.80 | no violation |
| N1: the crossing charges $J$ and $A$ set to 0; 400 and 403 | 9 | 3 | $-2.5 \cdot 10^{11}$ | yes |
| N2: the charge per line cut to a quarter of the lemma’s; 400 and 403 | 2 | 0 | $-1.0 \cdot 10^{9}$ | yes |
| N3: the half-diagonal jump dropped; 400 and 403 | 0 | 0 | 16,441.28 | **no** |

**The sharper estimate was below every exact value tried, and the test can see an
estimate that is too small by a factor of four.** It did not see the diagonal rule: step
3 above rests on reading alone.
On leaves the least difference is $5.9 \cdot 10^{10}$ ticks, against $3.9 \cdot 10^{11}$
for the original on its accepted boxes, so the new bound is closer and still far from
the values at five points.
The folder reports a search of its own over 44 million positions, where “the drop
reached 99.8% of the bound and never exceeded it”; that was not repeated here.

## The Lean Folder

**Not replayed.** What was compared and read:

- **The trusted files are asa.jp’s.** `SqCover/Packing.lean` (SHA-256 `53fe7169…af0a`,
  the definition of `Packs`), `SqCover/Theorem.lean` (`isLeast_of_tests`),
  `SqCheck/Checker.lean`, `SqCheck/Tables.lean` and 23 more files under `SqCover/`, with
  `lakefile.toml`, `lake-manifest.json` and `lean-toolchain`, are byte for byte the
  files of the pin of issue #1399. The review of #1399 checked that soundness theorem
  for an arbitrary table on the three standard axioms and in a second kernel.
- **What is new.** `SqCheck/Data22.lean` reads the table with `include_str`;
  `SqCover/Basic22.lean` has the four tests `K22`, `tab22`, `lin22`, `mass22`; 72
  modules under `SqCover/Block22/` hold two cell tests each,
  `checkCell T22 noSkip 200 i j = true` for $0 \le i, j \le 11$; `Cells22.lean` puts the
  144 together by a case split and turns them into the twelve rows the theorem asks for;
  `Blocks22.lean` states `theorem verified : IsLeast {L : ℝ | Packs 476 L} 22`;
  `Motion22.lean` restates it for rigid motions of the standard square.
  `SqCover.lean` changes one import line.
- **Cells in place of rows.** asa.jp’s searches are one evaluation per row; `checkRow`
  is defined in the pinned checker as the conjunction of `checkCell` over a row, so the
  split is a regrouping of the same tests.
  `rows_of_cells` proves that by `simp` and was read, not built.
- **Word search** over the 105 Lean files (4,736 lines), with the planted control of the
  1399 lane: `native_decide` 148 times, all in the four tests and the 144 cell tests;
  `sorry`, `sorryAx`, `admit`, `axiom`, `unsafe`, `implemented_by`, `extern`, `opaque`,
  `macro`, `elab`, `#eval`: none; `set_option maxHeartbeats` 147 times; `include_str`
  once.
- **So the theorem is formal modulo 148 evaluations by compiled code**, as #1399’s is
  modulo 54. The author’s log `original/evidence/lean/assembled22.log` lists the three
  standard axioms and those 148 for `verified`; it was read, not reproduced.
- **Why no build.** By the author’s receipts the 72 search modules took 16,331
  CPU-seconds, about 4.5 hours, more than this lane’s whole budget.
  The toolchain of the 1399 replay (Lean 4.37.1) and its Mathlib were removed with that
  lane’s tree; only an older toolchain is kept here.

One observation: the unchanged `lakefile.toml` still declares the library `SqWall`,
whose files are not in the folder.
The default target is `SqCover`, which no longer imports it; whether the build is
affected was not tried.

## Findings

Ordered by weight for a decision on the claim.

**F1. The complete run reproduces (verified here).** One process, the unmodified checker
built here without `-march=native` and without OpenMP, the unmodified table: 11 start
columns, 538,222,840 bounds, 237,279,648 accepted boxes, 197,880 skips, no open box,
smallest accepted bound 482 ticks, `PROVED: s(22^2-8) = s(476) = 22`, exit 0, 1,162.9
CPU-seconds. Every line equals the author’s two logs apart from the seconds.

**F2. The files are the stated ones, and the checker is the audited one (verified
here).** Both digests agree; the checker equals asa.jp’s pinned file byte for byte,
which is the file the review of #1405 read in full; both checksum lists of the folder
agree with its files.

**F3. The mass is below 476 and gives $c = 8$ (verified here).**
$36798468062413/77309411328 = 475.9895002471\ldots$ by three programs that share no code
with the checker, and the checker prints the same fraction.

**F4. What the claim rests on (not a defect; the main limit).** The lower bound is one C
program in exact integers and a hand proof of its bounds, with no proof assistant behind
the run.
The review of #1405 read all of that program against its proof and tested it; it
found no defect and did not prove it, its test does not see a second-order remainder,
and its reader is of the model family of the program’s author.
This review adds a third machine’s run and nothing to that audit.
The Lean route for side 22 exists in the folder and was not replayed here (F11).

**F5. The point checks are weak, and this was measured (verified here).** No square
below 1 among every upright square, 9,312 exact squares and 400,000 sampled ones.
The same three checks pass on the folder’s earlier table, which has a square of measure
$1 - 1.37 \cdot 10^{-9}$ that this lane’s evaluator confirms exactly.
So these checks exclude gross errors only.

**F6. The checker refuses damaged copies of this table (verified here).** Corner block
zeroed: `REJECTED: open boxes` with 4,371 open boxes after 102 CPU-seconds, and the
evaluator confirms the violation.
Asymmetric, too large, negative: refused on reading.
Mass raised above 476: $c = 7$.

**F7. The checker’s bounds are below exact values on this table (verified here).** 2,001
boxes, none with a bound above an exact value at five points; least difference 16,424
ticks against the 16,384 subtracted.
The limit of the test is that of the review of #1405.

**F8. The claim is consistent with `main` (verified here).** Standing side 22 at 476 to
484; registered lower bounds $21.957$ (T-441) and $21.9568$ (T-458) at 476. One count
would be new. With #1399 and #1405 the family would be left open for $8 \le k \le 21$.

**F9. The table is not a cut of asa.jp’s table for side 24 (verified here).** No
non-zero cell equals the cell of that table at the same place: 1,970 of 17,424 cells are
equal and all of those are zero in both.
The largest difference is $0.118$ as a density and the mean $0.0070$; the line rows
differ by up to $0.043$. The plain cut of that table to side 22 has mass $476.3126$,
which is not below 476, so it is no certificate for 476 whatever its squares weigh; no
sampled square of it is below 1. (The cut to side 23 in the review of #1405 failed the
other way: mass low enough, 104 sampled squares below 1.) Against the folder’s earlier
table the largest difference is $0.0020$. That the search “started from a corner” of the
side-24 table is the author’s account and was not checked.

**F10. The faster check: no defect found, by reading and by test (reported apart).** The
replay, the search and `run.py` all end in `PASS` here with the author’s counts, and the
search rebuilds the guide byte for byte.
The crossing lemma and its use are sound as read; the rounding was not derived again.
The estimate was below every exact value on 2,002 boxes; two of three planted errors
were detected and the dropped half-diagonal jump was not.
The folder itself says the estimate and its implementation “still require independent
review”; this is one reading by one reviewer.

**F11. Lean for side 22 (not replayed).** The trusted files equal the pin of issue
#1399; the new modules are data, four tests, 144 cell tests and their assembly; 148
`native_decide` and no `sorry` or `axiom`. A replay is about 4.5 CPU-hours by the
author’s receipts.

**F12. Disclosure.** Reviewer: Claude Fable 5.2. Author of the checker and of its proof:
Claude Opus 5.6. The second machine’s runs and the tests of the faster estimate, by the
issue and the README: Claude Opus 5.6. The audit of the checker: Claude Fable 5.2. One
family throughout. The table, the faster check and the Lean data: GPT-6.3 Astra, another
family. What stands against a shared blind spot: the plan and the controls were fixed
before the source was read; the mass and the point checks come from programs written
before any checker was opened; the run’s counts were compared with logs of two other
machines. The reading of the checker has no such protection.

**F13. Small things in the source (verified by reading).**

- The first machine’s receipt gives 4 threads, 2,440.5 CPU-seconds and 4,790 seconds of
  wall time, so that machine was shared; the issue’s “41 CPU minutes” is the CPU figure.
- The README says “about 10 minutes on two cores”; the single thread here took 19.4.
- The folder’s `PROOF.md` credits “OpenAI ChatGPT”, the issue and the README “GPT-6.3
  Astra”.
- `original/evidence/second22.out` is a run of the double-precision program
  `verify_finite_b.c`, which the review of #1405 describes (its F9): the same bounds in
  floating point, `ACCEPTED`. It was not run here.

**F14. This lane’s own slips, none of which changes a result.** The 1399 lane’s loader
refused side 22 and was wrapped.
A count of equal non-zero cells was added to `r1416_table.py` after its freeze, when the
first output showed that equal cells might all be zero; the digest in
`frozen/checker-frozen-digests.txt` is of the earlier version.
Three evaluator runs were started with an unset variable, failed at once and were run
again. The run of `r1405_spot.py` on the earlier trial table was not in the frozen
controls; it was added after the folder’s README named that table.

## Questions for the Reporter

Recorded for the coordinator; this lane posted nothing on the issue.

1. Which square of the earlier table `original/trials/side22-before.txt` weighs less
   than 1, by the author’s own account?
   This review found one of measure $1 - 1.37 \cdot 10^{-9}$ and would like to know
   whether it is the one meant.
2. Was the Lean theorem built more than once, and on which machine?
3. Is “a corner of asa.jp’s table for side 24” the first 132 rows and columns of its
   quarter table, as starting values?

## Open Questions for the Owner

This review decides none of these.

1. **The evidence class.** The lower bound rests on a C program in exact integers and a
   hand proof of its bounds.
   It has now been run to `PROVED` on three machines, one of them this project’s, with
   equal counts; the program was audited by reading and by test in the review of #1405
   and is not formally verified; the Lean theorem for this side was not replayed.
   What that earns, beside T-443 at `V3/C3` on a replay outside Lean, is the owner’s to
   say.
2. **Whether the audit’s open point is closed first.** The differential test of the
   review of #1405 did not detect a dropped second-order remainder in the first-order
   line bound (its M2), so those constants rest on one lane’s derivation.
   Whether that is to be closed, by a second derivation, a test built for it or the Lean
   route, before anything is registered on this checker: #1416, #1405, and the C route
   of #1399.
3. **Whether a Lean replay is wanted for side 22.** About 4.5 CPU-hours by the author’s
   receipts, plus a toolchain and a Mathlib cache.
   It would put 476 on the footing of #1399’s theorem: formal modulo evaluations by
   compiled code.
4. **Credit.** The issue is filed by de Winter.
   It gives the method, the checker and its proof to asa.jp, the underlying measures to
   Vachharajani, the table, the faster check and the Lean data to GPT-6.3 Astra, and the
   second machine’s runs to Claude Opus 5.6. How an entry would read, and whether asa.jp
   is asked.
5. **The relation to #1405 and #1399.** Three issues in twelve hours, by three
   reporters, on one checker: $k \ge 24$, $k = 23$, $k = 22$. #1405’s witness is unread
   and so unchecked; #1416 is checked as far as this review goes.
   Whether 476 is an entry of its own, and whether it waits for the other two.
6. **The faster check.** Whether it is recorded at all, since the claim does not use it
   and its estimate has had one reading.
7. **T-441 and T-458 at 476.** How the two lower bounds are marked if the exact value is
   registered.
8. **Whether a reviewer of another system is wanted** (F12).

## What Was Not Checked

- **The checker’s soundness**: not read again; see the review of #1405 and its limits.
- **The Lean theorem**: not built; F11.
- **The checker under OpenMP and with `-march=native`**: not built here that way, apart
  from `run.py`’s own build of the faster check.
  The author’s two logs are such builds and have this run’s counts.
- **The rounding of the faster check**, its saturation cases, and its diagonal rule
  beyond reading.
- **`run.py --tests`**, `src/tight.c`, `src/probe.c`, `diagnostics.py`,
  `original/check.py`, `original/limit.py`, `original/rational.py`: not run; the last
  four not read.
- **The two PDF files and the LaTeX source**: not read.
  The README says the note is the text of `PROOF.md`.
- **`verify_finite_b.c`** on this table: the author’s log read, the program not run.
- **How the table was found**, and that Tessera’s table was not used.
- **Priority**: whether $s(476) = 22$ was published elsewhere was not searched.
- gcc, the C library and the machine.

## What I Ran

| Check | Result | CPU |
| --- | --- | ---: |
| The claim against the standing witnesses and the register | 9 counts, no contradiction | under 1 s |
| Shape, range, symmetry and mass of the table, three programs | as stated | under 2 s |
| **The checker, complete, one process** | `PROVED: s(22^2-8) = s(476) = 22`; counts equal to both logs | 1,162.9 s |
| Checker, D1: corner block zero, column 0 | `REJECTED: open boxes` | 102.0 s |
| Checker, D4: mass 476.29, column 0 | $c = 7$; no claim | 56.4 s |
| Checker, D3: three malformed files | refused on reading | under 0.1 s |
| Every upright square, exactly | 254,016 limits, none below 1 | 0.3 s |
| 400,000 sampled squares with exact rechecks | none below 1 | 41.6 s |
| Exact measure of 9,312 squares | none below 1 | 137.8 s |
| The same on the planted file, the cut of side 24 and the earlier table | 62, 0 and 0 below 1 | 133.3 s, 153.3 s, 161.8 s |
| Sample and upright scan of the earlier table | none below 1 | 46.3 s |
| Exact probe of the earlier table at the search’s box | a square at $1 - 1.37 \cdot 10^{-9}$ | about 10 s |
| Differential test of the checker on the table | 2,001 boxes, no bound above an exact value | 157.8 s |
| Faster check: replay, search, `run.py`, search on the earlier table | `PASS`, `PASS` with the guide rebuilt, `PASS`, `REJECTED` | 82.5 s, 159.8 s, 69.8 s, 21.9 s |
| Differential test of the faster estimate, and on three mutated copies | 2,002 boxes, no violation; two of three mutations detected | 135.1 s, 141.2 s |

Python 3.14.7, standard library only for everything that reads source files, under
`python3 -I`. gcc 13.3.0. About 47 CPU-minutes of computation, on one to three cores,
with the load at about 3 or below; no run above 20 minutes.

## Comparison With Earlier Reviews

**Beside the review of #1405**, of the same day, on the same checker.
That review had the checker and no witness, and audited the checker.
This one has the witness and leans on that audit: it does what that review said a replay
would take once the file was there, and the cost it forecast for side 23, 14 to 17
CPU-minutes, is of the size found here for side 22, 19.4. The two are complementary, and
the limits of that audit are limits of this verdict.

**Beside the review of #1399**, on asa.jp’s theorem for $k \ge 24$. That claim has a
Lean proof whose 54 evaluations this project replayed; this one has a Lean proof with
148 evaluations that were not replayed, and is checked here through the C route only,
which for #1399 was the second route.

**Beside the review of #1330**, de Winter’s lower bounds of 19 December, which replayed
$s(476) \ge 21.957$ among 14 raised bounds above 324. The present claim would replace
that bound by the exact value, through asa.jp’s method.

## Relation to the Import

Nothing is registered and no record is edited.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
files, apart from three short diffs that say how the mutated copies differ from
`src/cover.h`; the table (175 KB), the guide (9 MB packed, 70 MB unpacked) and the
earlier table are recorded by digest.
[The packet’s README](../../../packing/resources/web/de-winter-1416-review-2026-12-24/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-6mvt`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
