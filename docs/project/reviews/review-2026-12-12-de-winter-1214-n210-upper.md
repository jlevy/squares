# Joost de Winter’s Refinement of the 210-Square Packing T-370 (#1214): Stage 4 Mathematical Review

**Date:** 2026-12-12 UTC. **Subject:** the claims of issue
[#1214](https://github.com/jlevy/squares/issues/1214) (“s(210) ≤ 14.971210632446:
smaller certified upper bound than T-370”, filed 2026-12-12T03:04:10Z by the account
`JoostdeWinter641`), with the certificate in the folder `n210` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/4336db053ee766f2c1e9a74cd157ffd6086234d4)
at commit `4336db053ee766f2c1e9a74cd157ffd6086234d4`:

- 210 unit squares fit in a square whose exact rational side, rounded up, is
  `14.971210632445025053223527` at 24 places and `14.971210632446` at 12 places;
- that side is `2.977066564445E-8` below the registered side of T-370, and below T-370
  contracted to first contact by the same amount;
- the packing is given twice, as centres with half-angle tangents and as a centre-basis
  witness, and the folder’s programs accept it;
- the packing refines the layout of T-370, and the issue claims neither a new
  arrangement nor optimality.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `n210/rational/n210.cert` | 98,786 | `36f5531767fd32936843854e651a72c6ecc9cf4ea8d78e0d0193c614f87db39e` |
| `n210/witnesses/n-210.yaml` | 151,779 | `5840aec195fa8fe04e7c669d168a337722f687bfc44624e65e43d60d23896a55` |
| `n210/inputs/previous.cert` | 83,163 | `5ae71272c0bfe0d75a23b262ee037fa3df6a7a58b4c324006502a75588c6b423` |
| `n210/compare.py` | 3,531 | `408c495fb92809d625acfed250f70cdc27821cb66b2fa2df1820b33870e03fad` |
| `n210/verify_cert.py` | 3,401 | `3299ca0c0f02f7c221deeea69a9a85b5a90db6bc410b20727fdff211c92bed52` |
| `n210/verify_cert2.py` | 3,101 | `55140a35d95d9eaa64a14c3b044641efbcda94ebfc3b12b7dec9fa52692e31d3` |
| `LICENSE` | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |

**Reviewed at:** `main` at `336d831e91`, and the pin above.

**Reviewer:** Claude (Anthropic), an AI reviewer run as the blind Stage 4 mathematical
and computational review lane `r1214`, model Fable 5.2; the reasoning setting was not
reported to the lane.
The import bead is `think-ujbp`. The issue says the optimization and the verification
were carried out by Joost de Winter with GPT-6.3 Astra, so the producer’s tools and this
reviewer are not of one system family (finding F9). The lane froze its plan and controls
before it fetched the source, then its clean-room programs, then its findings, before it
opened any program, note or replay log of the folder; the digests and the order are in
[`packing/resources/web/de-winter-1214-review-2026-12-12/`](../../../packing/resources/web/de-winter-1214-review-2026-12-12/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict on the bound: accepted.
The certificate proves what the issue says, in both of its forms, and no finding is
blocking, major or minor.**

| Squares | Exact side, first 30 decimals | Pairs, all apart | Touching pairs | Wall contacts | Least pair margin | Verdict |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 210: 136 axis-parallel, 74 turned | `14.971210632445025053223526638432` | 21,945 | 0 | 0 | $10^{-74} + 1.8 \times 10^{-98}$ (160, 170) | accept |

Squares are numbered from 1 in the order of your files; your issue numbers them from 0.

- **Clean-room exact decision.** The checker of this project’s review of your issue
  #1198, frozen on 11 December before any program of yours was read, decided both files
  in `fractions.Fraction`, each on its own: every square exactly unit, every corner in
  the box, and each of the 21,945 pairs by two methods that share only the corners,
  separating edge normals and exact clipping.
  Two readers for your two layouts were written and frozen before your programs for 210
  were opened.
- **Both forms are one packing.** `rational/n210.cert` and `witnesses/n-210.yaml` state
  the same side and the same squares in the same order, and every basis equals the
  direction its tangent gives.
- **The decimals.** `14.971210632445025053223527` and `14.971210632446` are the ceilings
  of your exact side at 24 and at 12 places, $3.616 \times 10^{-25}$ and
  $9.749 \times 10^{-13}$ above it.
- **Your table.** All three rows are reproduced, the third from `inputs/previous.cert`,
  which the same checker also accepts.
- **Controls.** 102 control records: 78 that had to be accepted or refused were, as
  stated beforehand, and 24 were probes.
  A square moved $10^{-30}$ past contact, a side $10^{-30}$ below the extent, a
  duplicated or removed square and a square $10^{-30}$ too large or too small are all
  refused.
- **Your programs reproduce.** `compare.py`, `verify_cert.py`, `verify_cert2.py`,
  `freecheck.py`, `verify_export.py` and `export.py` print what `replay/` holds, and the
  project’s `packing-witness verify` passes the witness file with a least gap equal, as
  a rational, to this review’s.
- **Against the register.** The packing is T-370’s arrangement refined: it pairs with
  T-370 square for square, keeps 482 of its 483 near contacts, drops one and gains 26.
  The side is $2.977 \times 10^{-8}$ below T-370’s, which is $1.99 \times 10^{59}$ times
  T-370’s contraction margin.

Ten findings, all notes.
Two of them are for you: what “close pairs” counts (F3), and the sentence of the
folder’s README that no issue has been filed (F8). There are three
[questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own clean-room programs in exact arithmetic.
*Replayed only* means the source’s program, or the project’s own program, was run here
and printed what the source says.
*Measured* means a measurement that decides nothing about the bound.
*Read only* means the statement was read and nothing was run.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| 210 unit squares in a square of the exact side of `rational/n210.cert` | decided | true |
| `14.971210632445025053223527` is that side rounded up at 24 places | decided | true |
| The 12-place bound changes from `14.971210662216` to `14.971210632446` | decided | true: each is the ceiling of an exact side |
| The witness file is the same packing | decided | true, exactly |
| The closed squares lie in the open container | decided | true: the least wall slack is $10^{-74}$ (F1) |
| T-370 at 24 places, and a decrease of `2.977066564445E-8` | decided | reproduced |
| T-370 at first contact has the same 24 places and the same decrease | measured, with the maintained tool; replayed only, with the source’s | reproduced; T-370’s margin is $1.497 \times 10^{-67}$ (F5) |
| The earlier private certificate, `14.971210662215689510765049`, and `2.977066445754E-8` | decided, after the source was read | reproduced from `inputs/previous.cert` (F6) |
| `compare.py` passes, with the output of `replay/` | replayed only | reproduced |
| The polygon verifier and the clearance check pass | replayed only | reproduced, 491 close pairs each (F3) |
| A contact change in a tilted band of the existing layout | measured | T-370’s arrangement, 26 near contacts gained, 1 lost (F4) |
| Squares 186, 199 and 201 changed orientation | measured | here 187, 200 and 202: turned by $0.081^\circ$, $0.344^\circ$ and $0.113^\circ$ from T-370 |
| Squares 141, 142 and 176 moved until 142 reached 173 | measured | here the pair (143, 174): at $1.008 \times 10^{-74}$, and $5.5 \times 10^{-5}$ apart in T-370 |
| Three loose squares repositioned, a small clearance added | measured in part | the clearance is $10^{-74}$; four pairs around squares 111, 147 and 184 are held open by $1.9 \times 10^{-13}$ and $2.7 \times 10^{-16}$ |
| Forces, refinements and high-precision residuals | read only | not measurable |
| An algebraic packing slightly below, 201 equations of degree at most five | replayed only | `check.py` and `freecheck.py` pass; not examined (F10) |
| No claim of a new arrangement or of optimality | read | consistent with F4 |
| The comparison is T-370, credited to Sergio Fernández Rubio and Joost de Winter | read on `main` | as `packing/frontier/n-210.md` states |
| The search started from Alex Chilton’s public Kaggle packing | read only | no file of it at 210 is retained here |
| Carried out by Joost de Winter with GPT-6.3 Astra | read only |  |

## Scope

**Read before the plan was frozen.** The lane’s brief; issue #1214; the three comments
on issue #1198, in part; on `main`, the
[review of #1198](review-2026-12-11-de-winter-1198-n298-n264-upper.md) and its packet in
full, programs included; the frontmatter of `packing/frontier/n-210.md`; the first lines
of the registered witness and of T-370’s retained certificate, for the two layouts; the
definition of `center-basis` in the witness schema; the help of the two maintained
tools. Nothing of the source repository at or after the commits reviewed for #1198 had
been fetched.

**Read between the plan and the checker freeze.** The two data files, as data, and the
file list of the folder.
The description of import bead `think-ujbp`, read 25 seconds after the first freeze: the
pin, three digests, the commit time, that the source is MIT with Evan Daniel’s notice
for two verifiers, and the issue’s claim restated.

**Read after the findings freeze.** Every program of the folder, `README.md`,
`ISSUE.md`, `PROOF.md`, `SHA256SUMS`, `replay.sh`, the four logs of `replay/`,
`inputs/comparison.json`, the first lines of `inputs/previous.cert`, `inputs/n210.yaml`
and `algebraic/n210.json`, both licence files, the licence and 210 lines of the root
README, and the commit `4993a091` that followed the review of #1198.

**Never run.** `replay.sh`. No program that produced the packing is in the folder.

## Custody and Licences

- The source was read from a `git clone --no-checkout`; files were written out with
  `git cat-file` into directories of their own, and nothing ran from inside the clone.
- The folder’s `SHA256SUMS` lists 24 files, and all 24 digests match the bytes at the
  pin.
- The root `LICENSE` is MIT, copyright 2026 Joost de Winter, byte-identical to the copy
  this repository retains, and the root README says all files are released under it.
- `verify_cert.py` and `verify_cert2.py` are Evan Daniel’s two verifiers, byte-identical
  to the copies this repository retains in `evand-square-packing-2026-10-05`, with his
  MIT notice in `LICENSE-Evan-Daniel.txt`.
- `inputs/n210.yaml` is this repository’s `packing/witnesses/known-best/n-210.yaml` and
  `inputs/witness.schema.yaml` its witness schema, both byte for byte.
- The folder’s README says the GeiserX archive, from which T-370’s packing came, is
  under CC BY 4.0.
- The review packet retains no file of the source: digests, this review’s programs and
  their receipts only.

## The Claim, Re-Derived

Each row of `rational/n210.cert` is `x y t`: with
$u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$, the closed square
$\{(x, y) + a\,u + b\,u^\perp : \lvert a \rvert, \lvert b \rvert \le 1/2\}$. Each entry
of `witnesses/n-210.yaml` gives the centre and $u$ itself.
The container is $[0, S]^2$ with $S$ the file’s side.
The bound $s(210) \le S$ follows from six hypotheses:

- **H1.** The file read is the file at the pin.
- **H2.** It parses strictly, with exactly 210 squares and $S > 0$.
- **H3.** Every square is a unit square.
  In the tangent form $u \cdot u = 1$ is an identity in $t$; in the centre-basis form it
  must hold for the numbers given.
  Either way the checker tests the corners it built: a parallelogram with perpendicular
  edges of squared length 1.
- **H4.** Every corner lies in $[0, S]^2$.
- **H5.** Every pair of squares has disjoint interiors.
- **H6.** $S \le D$ for each decimal $D$ of the issue.

For H5, two convex polygons with interiors have disjoint interiors exactly when some
edge normal of one of them separates them weakly; independently, exactly when the area
of the intersection of the two closed squares is 0.

Optimality is not claimed.

## What This Review Decided With Its Own Programs

**Method A.** For every pair, the gap on each of the four edge normals from the exact
corners; the pair margin is the largest gap.

**Method B.** A pair whose axis-parallel bounding boxes have disjoint interiors is
disjoint; every other pair is clipped by Sutherland–Hodgman and twice its shoelace area
must be exactly 0.

| Check | Result, the same for both forms |
| --- | --- |
| H1: digests | as in the table above |
| H2: squares declared, listed, expected | 210, 210, 210 |
| H3: exact unit squares | 210 of 210 |
| H4: wall slacks negative, zero, positive | 0, 0, 840 |
| H5, method A: strict, touching, overlapping | 21,945, 0, 0 |
| H5, method B: separated by boxes, clipped to area 0, positive area | 21,743, 202, 0 |
| Disagreements between A and B | 0 |
| H6: $D - S$ at 24 and at 12 places | $3.616 \times 10^{-25}$ and $9.749 \times 10^{-13}$ |
| Tangent form against centre-basis form | same side, same squares, same order |

The verdict of the frozen checker is `VALID` for both files.

**The side** is a rational whose decimal expansion terminates at 100 places:

$$S = \frac{9357006645278140658264704149020039524512279125526253246472620226915451424735649418484317568745267471}{625 \times 10^{96}} = 14.971210632445025053223526638432063239219646600842005194356192\ldots$$

**The shape of the certificate.**

- **Walls.** No corner is on a wall.
  46 wall slacks equal $10^{-74}$ exactly and 49 are below $10^{-9}$: 12, 13, 11 and 13
  on the left, right, bottom and top.
  The side is $10^{-74}$ above the largest corner coordinate, and the least corner
  coordinate is $10^{-74}$.
- **Pairs.** No pair touches.
  503 pairs have a margin within a factor 2 of the least, $10^{-74}$; one more is at
  $4.1 \times 10^{-57}$; three are at $1.869 \times 10^{-13}$ and one at
  $2.715 \times 10^{-16}$; 21 lie between $10^{-9}$ and $10^{-3}$.
- **Angles.** The 74 turned squares all have negative tangents, 26 distinct ones, with
  edge directions between $56.4^\circ$ and $69.2^\circ$ modulo a quarter turn.
- **Largest denominator** of a corner coordinate: 301 digits.

## Controls

The plan stated each control and its expected outcome before the source was fetched
(`programs/controls-plan.json`). The self-tests ran before the checker freeze: the 62 of
lane r1198, re-run from byte-identical copies with a receipt identical to that of 11
December, and 74 new ones for the two readers and the adapted programs, on hand-built
packings, the four tangents of one square, 43 malformed inputs and bases that are not
unit by $10^{-40}$.

On the subject each control ran on both forms, with the same outcome on both.

| Control | What was changed | Outcome |
| --- | --- | --- |
| K1 | One square of the pair of least margin, and of a pair from the middle of the near contacts, moved $10^{-30}$ past contact | Refused by both methods, naming the pair |
| K1 | The same squares moved exactly to contact | Accepted, the pair now touching |
| K1b (probe) | The first, middle and last square moved $10^{-6}$ in each of four directions | Squares 1 and 106 can each move both ways along one axis; the other eight moves are refused |
| K2 | Side lowered to the extent less $10^{-30}$, and by $10^{-9}$ | Refused by the walls, 26 conditions in the first case |
| K2 | Side lowered to the extent, $10^{-74}$ less | Accepted |
| K2 (probe) | Side lowered by one unit of its denominator, $1.6 \times 10^{-99}$ | Accepted, since the clearance is $10^{-74}$ |
| K2 | Side raised to the issue’s 12-place decimal | Accepted |
| K2 | Centres and side contracted about the origin by $\lambda^* = 1 - 10^{-74}$ | Accepted, one pair now touching |
| K2 | The same by $\lambda^* - 10^{-30}$ | Refused by 49 wall conditions and 504 pairs |
| K3 | Last square replaced by a copy of the first | Refused by overlap |
| K3 | Last square removed, with the declared count kept or lowered; first square appended | Refused by the count; the appended copy also by overlap |
| K4 | First, first turned and last square enlarged or reduced by a factor $1 \pm 10^{-30}$: the basis in the centre-basis form, the built corners in the tangent form | Refused as not unit each time; the reduced squares are feasible as given, so the shape check alone catches them |
| K4 | One corner of each moved by $10^{-30}$ (tangent form) | Refused as not a parallelogram |
| K5 | Three turned squares mirrored in place, $t \to -t$ or $(c, s) \to (c, -s)$ | Refused, each with named pairs |
| K5 | A turned square given by its quarter-turned basis or corner listing | Accepted, identical counts |
| K6 | The packing reflected, half-turned, transposed, and listed in reverse | Accepted, identical counts and least margin |
| K7 | One centre of the tangent form moved $10^{-30}$; first and last square exchanged; the side lowered by one unit of its denominator | Reported as one differing square; the same squares in another order; differing sides |
| K8 | Each decimal lowered by one unit of its last place | Below the side |
| K9 | Three turned squares restated with the tangents $(1 + t)/(1 - t)$ and $-1/t$ | The same squares; accepted, identical counts |
| K10 | The figures of the issue’s table recomputed | All reproduced |

No control came out other than as stated.

## The Source’s Checkers, Read and Replayed

Read after the findings were frozen.

**`verify_cert.py`** (Evan Daniel’s) reads the rows as `Fraction`, takes the count from
the header and reads that many rows, builds $(c, s)$ from $t$, and requires every square
strictly inside the box by its half-extent $(\lvert c \rvert + \lvert s \rvert)/2$. It
skips a pair whose centres are more than $\sqrt 2$ apart, compared as $d^2 > 2$ in
rationals, and requires every other pair to be strictly separated on one of the four
edge directions. The skip is sound: a closed unit square lies in the closed disc of
radius $\sqrt 2 / 2$ about its centre.
The strict tests are stronger than the bound needs, and the certificate’s clearance of
$10^{-74}$ is what lets it pass them.

**`verify_cert2.py`** (Evan Daniel’s) builds the corners, requires each strictly inside
the box, and for the same unskipped pairs requires that no corner of one square lies in
the other and no two edges meet.
It is a second method for the pair test.

**`compare.py`** reads T-370’s witness by its digest, recomputes its contraction to
first contact, requires the result to equal the two rationals stored in
`inputs/comparison.json`, runs `verify_cert.py` on the certificate, requires its side to
lie below the earlier private certificate’s, below T-370 at first contact and below
`14.971210632446`, runs `check.py` on the algebraic packing, and starts
`verify_cert2.py`. It holds the count to 210.

**`check.py`, `system261.py` and `freecheck.py`** concern the algebraic packing and were
read but not examined (F10).

**Replayed only.** Each program ran from a copy of the folder written out of the pinned
commit, with `env -i`, `-I` and `-B`, on CPython 3.14.7. The copy was the working
directory and was appended to the module path, since the programs import each other and
open their inputs by relative path.

```text
T-370 side 14.971210662215690697676428404983383369893977942817536021190216261561265748360293
New upper bound rounded upward to 28 places 14.9712106324450250532235266385
12-place ceilings 14.971210662216 to 14.971210632446
Decrease over T-370 2.97706656444529E-8
Decrease after first contact 2.97706656444529E-8
Decrease over private 2.97706644575415E-8
  201 equations, degree <= 5, residual after preconditioning 3.52e-96, Lipschitz bound 2.96e-11
VALID: 210 closed unit squares pairwise disjoint inside the open box of side 14.971210632445025368 (491 close pairs checked)
PASS strictly smaller after first contact and both exact geometry tests
```

Those are nine of the 17 lines of `compare.py`; all 17 are the lines of
`replay/comparison.txt`. `verify_cert.py`, `freecheck.py` and `verify_export.py` print
`replay/clearance.txt`, `replay/algebraic.txt` and `replay/schema.txt` byte for byte,
and `export.py` rebuilds the witness file byte for byte.
The six runs took about 8 seconds together.

**The project’s verifier**, `packing-witness verify --rational-backend gmp`, is this
repository’s own program, so running it here is a second check and not an independent
one. At `336d831e91` it reports `verification_passed: true` for the witness file, 21,945
pairs tested, a containment clearance of $10^{-74}$, and a `minimum_best_pair_gap` that
equals this review’s least margin as a rational.

## Against the Register

Facts for the import; this review changes no record and decides nothing about one.

|  | 210 |
| --- | --- |
| Reported upper bound on `main` | `14.9712106622156907`, T-370 |
| Verified upper bound on `main` | the same, exactly $14971210662215690697676428404983383369893977942817536021190216261561265748360293 / 10^{78}$ |
| House packing | Sergio Fernández Rubio’s, improved by Joost de Winter (T-370), witness `W-known-best-n210` |
| Verified side less the claimed side, exact rationals | $2.977066564445 \times 10^{-8}$ |
| T-370’s contraction margin | $1.497 \times 10^{-67}$, binding pair (169, 182) |
| Gain over that margin; `within_margin` | $1.99 \times 10^{59}$; false |
| The new certificate’s own contraction margin | $1.597 \times 10^{-73}$, binding pair (66, 187) |

The margins are `devtools.contraction_margin`’s, with both maintained exact routes
accepting each certificate as given and at first contact; the tool is this repository’s
and shares no code with this review’s checker.
The first-contact factor and side of T-370 that the source stores in
`inputs/comparison.json` equal the tool’s `lambda_star` and `contracted_side` as
rationals.

**Arrangement, by the maintained tool.** `devtools.measure_identity` pairs the packing
with T-370 square for square under the identity.

| Against | Side of it less $S$ | One to one | Squares moved beyond $10^{-3}$, $10^{-2}$, $10^{-1}$ | Largest move | Largest turn |
| --- | ---: | --- | --- | ---: | ---: |
| T-370 (the house) | $2.977 \times 10^{-8}$ | yes | 44, 30, 1 | 0.326 | $2.87^\circ$ |
| T-317 (Polkovskyi) | $3.969 \times 10^{-6}$ | yes | 79, 33, 7 | 0.413 | $21.76^\circ$ |
| T-174 (PingYou) | $1.790 \times 10^{-3}$ | no | 190, 102, 56 | 0.973 | $42.71^\circ$ |
| T-098 (Daniel) | $1.790 \times 10^{-3}$ | no | 191, 119, 56 | 0.973 | $42.71^\circ$ |
| T-056 (Couzo) | $1.790 \times 10^{-3}$ | no | 191, 119, 56 | 0.973 | $42.71^\circ$ |

**Arrangement, by this review’s own measurement,** in file order and in binary64 except
where a margin is named:

- every square’s nearest centre in T-370 has the same index;
- square 162 moved by 0.326 and no other square by more than 0.08;
- squares 6 and 159 turned by $2.87^\circ$ and $2.84^\circ$ and no other square by more
  than $1^\circ$;
- square 111 is exactly axis-parallel here and turned by $0.2476^\circ$ in T-370, so the
  packing has 74 turned squares where T-370 has 75;
- 15 squares keep their centre within $10^{-12}$ with the lower-left corners aligned,
  and 79 keep it within $10^{-9}$ with the upper-right corners aligned;
- of the pairs with a margin below $10^{-9}$, 508 here and 483 in T-370, 482 are common,
  26 are only here and one, (162, 170), is only in T-370.

So the packing is T-370’s arrangement refined, with its contacts changed, and it is not
T-370’s packing certified again: the side lies far below T-370 at first contact.
The issue says the same in its own words.

**Lineage, measured and read.** T-370 pairs one to one with T-317 as well, so the three
packings share one layout; the older houses T-174, T-098 and T-056 do not pair with it.
That the search started from Alex Chilton’s public Kaggle packing is the author’s
statement; this repository retains no file of that packing at 210, and the record at 210
does not name it.

## Trust Boundaries

- **This review’s checker** trusts CPython’s integer and `Fraction` arithmetic and its
  own two line readers.
  Methods A and B share the corners and nothing else.
- **With the source.** No code.
  The deciders were frozen on 11 December before any program of this author was read.
  The two readers and the adapted drivers were written after `verify_exact.py` and
  `check_area.py` of issue #1198 had been read for that review, and before any program
  of the folder `n210` was opened.
- **With this repository.** No code.
  `packing-witness`, `devtools.contraction_margin` and `devtools.measure_identity` ran
  afterwards as cross-checks and for the register’s measurements.
- **The source’s two rational verifiers** have one author, Evan Daniel, and the same
  lines for reading the file and for the $\sqrt 2$ skip; they differ in the pair test.
- **System family.** The producer’s tools are GPT-6.3 Astra by the issue and the root
  README; this reviewer is Claude (F9).

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): exact unit squares in an open container.** Every tangent gives a unit
direction as an identity, every basis satisfies $c^2 + s^2 = 1$ exactly, and every
corner quadruple is an exact unit square.
No corner is on a wall: the certificate keeps $10^{-74}$ from all four walls, and its
side is $10^{-74}$ above the extent of the squares.

**F2 (note): no pair touches; the near contacts are held open by $10^{-74}$.** The least
margin is $10^{-74} + 1.8 \times 10^{-98}$ and 503 pairs lie within a factor 2 of it.
The certificate’s own contraction margin is $1.597121 \times 10^{-73}$, and the interval
the source prints for the side of its algebraic packing lies between
$1.59711 \times 10^{-73}$ and $1.59713 \times 10^{-73}$ below $S$. So the rational
certificate is, to that precision, the algebraic packing with the clearance added, as
the issue says.

**F3 (note): “close pairs” means centres at most $\sqrt 2$ apart.** The 491 of
`replay/clearance.txt` and `replay/comparison.txt` are the pairs the two verifiers do
not skip, and this review counts the same 491 from its own reading (`verify_cert.py`,
line 51; `verify_cert2.py`, line 58). They are not the near contacts: 122 of the 508
pairs with a margin below $10^{-9}$, neighbours corner to corner in the axis-parallel
blocks, have centres more than $\sqrt 2$ apart and are skipped, correctly.

**F4 (note): T-370’s arrangement, refined, with a changed contact graph.** See
[Against the Register](#against-the-register).
The gain of $2.977 \times 10^{-8}$ is $1.99 \times 10^{59}$ contraction margins of
T-370, so `within_margin` is false.

**F5 (note): the table’s second row equals its first to 24 places.** T-370’s contraction
margin is $1.497 \times 10^{-67}$, so its side at first contact and its side as
registered agree to 66 places, and both decreases print as `2.977066564445E-8`.

**F6 (note): the earlier private certificate is in the folder and is valid.**
`inputs/previous.cert` was not known to this lane when the plan was written.
The frozen checker accepts it: 210 exact unit squares, all 21,945 pairs strict, a
clearance of $10^{-74}$. Its side is
$7485605331107844755382524169632690298990283517872219923148395101312583654707072845557 / (5 \times 10^{83})$,
whose 24-place ceiling is the issue’s `14.971210662215689510765049`. It lies
$1.187 \times 10^{-15}$ below T-370 and $2.977066445754 \times 10^{-8}$ above $S$, and
it is T-370 with no square moved by more than $2.4 \times 10^{-4}$. The issue does not
ask for it to be registered.

**F7 (note): what the source’s verifiers do not hold fixed.** `verify_cert.py` and
`verify_cert2.py` take the count from the file and read that many rows, so rows beyond
the count would be ignored; `compare.py` holds the count to 210. The file at the pin has
exactly 210 rows, and this review’s reader refuses any other line.

**F8 (note, for the owner): the filing account, again, and the README’s sentence.**
#1214 was filed by `JoostdeWinter641` (id 142662415), as #1198 was.
The pinned commit names
`Joost de Winter <31475448+JoostdeWinter@users.noreply.github.com>` as author and
committer, a field that whoever pushes sets freely, and is dated 2 minutes 3 seconds
before the issue. The issue’s body is `ISSUE.md` of that commit after its title line,
character for character, and the folder’s README says of it: “ISSUE.md is draft
registration text. No issue has been filed through this search.”
On #1198 the maintainer asked on 11 December at 07:41 UTC for a short confirmation from
the account `JoostdeWinter`; the issue was closed with no comment from either account.
At 08:24 UTC that day the source repository received commit `4993a091`, which rewrites
the sentence about shared code that the same comment had questioned.

**F9 (note): two system families.** The issue names GPT-6.3 Astra for the optimization
and the verification, and the root README names GPT-6.3 Astra (OpenAI) for the search,
the optimization and the certificates.
This reviewer is a Claude agent.
Commit `4993a091`, which concerns the folders of #1198 only, carries a Claude Code
trailer.

**F10 (note): the algebraic packing was replayed, not examined.** `check.py` reports 201
equations of degree at most 5, a contraction test at radius $10^{-78}$ and a side in an
interval of width $2.1 \times 10^{-78}$; `freecheck.py` passes its 435 interval
inequalities. This review did not check the argument of `PROOF.md` or either program
against it. The bound does not rest on it.

## Things That Did Not Go to Plan

- **The tangent file opens with a comment line.** The plan said the file holds nothing
  but the header and the rows.
  The reader accepts lines starting with `#` before the header and refuses them after
  it; the change was recorded at the second freeze.
- **`r1198_compare.py` does not read the subject’s witness file**, whose lists are
  written on one line.
  The comparison used the tangent file; the two forms had been compared exactly by the
  frozen checker.
- **T-056 was measured after the findings freeze.** The maintained tool does not read
  its packet by name, so Couzo’s rational witness was given by path, in a receipt of its
  own.
- **The earlier private certificate turned out to be available** and was decided after
  the source was read (F6); the plan had its row as arithmetic only.
- **The frozen checker’s own contraction was a real control this time.** No square
  touches a wall, so $\lambda^*$ is below 1 and equals the maintained tool’s
  $1 - 10^{-74}$ to the digits printed.
- **The plan’s clock time is approximate.** It says about 04:05 UTC; the commit that
  froze it is dated 04:02.
- **The title carries no formula.** With the bound set as mathematics in the title, the
  generated SYNOPSIS row put the site page `synopsis/the-program-at-a-glance.html` at
  750,022 bytes against its ceiling of 750,000, and the hosted `overview` job failed on
  the first head of this review’s pull request.
  `main` measures 748,651 bytes.
  The title was shortened; the ceiling was not touched.
- **One text edit used the wrong interpreter.** Before the checker freeze, one
  substitution in `r1214_controls.py` was made with the `python3` on `PATH`, which this
  repository forbids. It computed nothing; every program ran under CPython 3.14.7.

## Questions for the Owner

This review decides none of these.

1. **The account.** Is `JoostdeWinter641` to be treated as Joost de Winter for credit
   and for the reply, given that the confirmation asked for on #1198 has no answer (F8)?
2. **Credit and lineage.** The issue asks to keep the construction credits of T-370,
   Sergio Fernández Rubio and Joost de Winter, and adds Alex Chilton’s Kaggle packing as
   the start of the search.
   The record at 210 does not name Alex Chilton.
   How is the finder recorded for a refinement of T-370?
3. **Option D.** The measurement says T-370’s arrangement refined, a gain of
   $1.99 \times 10^{59}$ margins and `within_margin: false`. Whether that makes the
   result new under the rule is the record’s to say.
4. **The earlier private certificate.** `inputs/previous.cert` is a valid certificate
   $1.187 \times 10^{-15}$ below T-370 and above the claimed side (F6). Whether it is
   recorded at all is the import’s decision.
5. **Rungs.** The feasibility was decided here by a clean-room program, the source’s
   checkers were replayed, and reviewer and producer are of two system families (F9).
   Which `V` and `C` rungs that supports is not decided here.
6. **Significance.** No score is proposed.
7. **Retention.** The root licence is MIT, two of the folder’s programs are Evan
   Daniel’s under MIT, and two input files are this repository’s own; what the import
   retains is its decision.

## Questions for the Author

1. Is the account `JoostdeWinter641`, which filed this issue and #1198, yours?
2. The folder’s README says “No issue has been filed through this search.”
   Is #1214 the filing of this result?
3. Does Alex Chilton’s Kaggle packing include a packing of 210 squares from which
   T-370’s layout descends, and if so in which version of the notebook?

## Verdict

**The bound is accepted.** $s(210) \le S$, with the exact rational side of the
certificate, is established in exact rational arithmetic by two methods of a clean-room
checker on each of the two data forms, and the ceilings `14.971210632445025053223527`
and `14.971210632446` follow.
The confirmation is independently re-implemented, by a Claude agent, on a certificate
the issue says was produced with GPT-6.3 Astra.
The source’s programs and the project’s witness verifier agree, replayed only.
The packing refines T-370’s arrangement and is $2.977066564445 \times 10^{-8}$ below it.
Nothing here bears on optimality, rigidity or a local minimum, or on the algebraic
packing.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`); this review’s own
with `-I` on the standard library alone.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1198_selftest.py` | `SELFTEST 62/62` | 1 s |
| `r1214_selftest.py` | `SELFTEST 74/74` | under 1 s |
| `r1214_check.py` | `CHECK n=210 verdict=VALID same_packing=True ceilings_ok=True` | 18 s |
| `r1214_controls.py` | `CONTROLS n=210 records=102 as_expected=78 probes=24 unexpected=0` | 184 s |
| `r1198_compare.py` | six placements | 3 s |
| `r1214_measure.py` | the margins, the walls and T-370 square by square | 2 s |
| `r1214_post.py` | 491 close pairs; `inputs/previous.cert` `VALID`; the source’s first contact equals the tool’s | 10 s |
| `packing-witness verify` (GMP) | `verification_passed: true` | 3 s |
| `devtools.contraction_margin`, twice, both routes | margins as in the table; `routes_accept: true` | 59 s |
| `devtools.measure_identity`, twice | pairings as in the table | 4 s |
| The source’s six programs | as in `replay/` | 8 s |

About 5 CPU-minutes in all, against a cap of 8 CPU-hours.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the two data files at the pin, with the
  digests above; the two forms are one packing, so either can be the retained
  certificate. The receipt of the owner’s measurement is
  `out/contraction-n210-T370-vs-issue1214.json` in the packet, and the identity receipts
  are `out/identity-n210.json` and `out/identity-n210-T056.json`.
- **The certificate is padded, not solved to contact.** A regularization pass would find
  no exact wall contact and no touching pair (F1, F2).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
