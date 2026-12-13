# Joost de Winter’s 199-Square Packing Below T-285 (#1218): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the claims of issue
[#1218](https://github.com/jlevy/squares/issues/1218) (“registration requests(199) ≤
14.613209875632 — smaller certified upper bound than T-285”, filed 2026-12-12T07:14:07Z
by the account `JoostdeWinter`), with the certificate in `attachments/upper-199.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/97eaa74bf7f18730136682ca3f39b1ca7aecb27d)
at commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`:

- 199 unit squares fit in a square whose exact rational side, rounded up, is
  `14.613209875631443615196639` at 24 places and `14.613209875632` at 12 places;
- the 12-place bound changes from T-285’s `14.614689853284`, a decrease of `0.00147998`;
  the folder’s README gives `1.479977652137E-3` below T-285 as adopted and below T-285
  contracted to first contact;
- the packing is given twice, as centres with half-angle tangents and as a centre-basis
  witness, and the folder’s programs accept it;
- an algebraic packing lies slightly below, with 17 equations of degree at most five and
  a side of degree 88;
- the search changed the staircase boundaries and the placement of rows of tilted
  squares, and no claim of global optimality is made; the README adds that none of
  priority for the arrangement is made either;
- the archived Kaggle per-puzzle figure for 199, `14.613209875634229…` for team
  OigaZhDn, is `2.79E-12` above the new side;
- T-285’s credits, Evan Daniel, Doğa Özden and Joost de Winter, are to be kept.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `attachments/upper-199.zip` (Git blob `1ef4daa975f0605018375393972e4ab94cae79a9`) | 103,028 | `0b33180f6f05cd8bd71261af43420074743bdf9199e91792da7957ee933f93e8` |
| `upper-199/rational/n199.cert` | 73,957 | `5907f8c6b2a086ddafe7961e67e834c9586885ecba37e26ce42e0ecf7bd63293` |
| `upper-199/witnesses/n-199.yaml` | 107,619 | `0addbdd5707545c6eb18b7692e43aa14cff2ac932329a1a85c9c58c861c864db` |
| `upper-199/algebraic/n199.json` | 18,547 | `78c5a6f029da8d1976fcfb716dc37388fa35227c94574eca8371ece7acf6cf45` |
| `upper-199/side-polynomial.json` | 7,475 | `e08d3a6431cc4401e56f07a9cc47a2e7b63d3294da03d3e29d2dac10fe3126f2` |
| `upper-199/compare.py` | 3,582 | `b8bba19dd02916dba495a2c4d559db6de881f16b2cd7e6081c86358be68e7e7c` |
| `upper-199/verify_cert.py` | 3,401 | `3299ca0c0f02f7c221deeea69a9a85b5a90db6bc410b20727fdff211c92bed52` |
| `upper-199/verify_cert2.py` | 3,101 | `55140a35d95d9eaa64a14c3b044641efbcda94ebfc3b12b7dec9fa52692e31d3` |
| `LICENSE` | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning: an AI reviewer run as the blind
Stage 4 mathematical and computational review lane `r1218`. The import bead is
`think-8u9i`. The issue names GPT-6.3 Astra (OpenAI) for the optimization and the
verification, and the commit that added the attachment carries a Claude co-author
trailer, so the producer’s tools and this reviewer share a system family at least in
that commit (finding F8). The lane froze its plan and controls before it fetched the
source, then its clean-room programs, then its findings, before it opened any program,
note or replay log of the folder; the digests and the order are in
[`packing/resources/web/de-winter-1218-review-2026-12-13/`](../../../packing/resources/web/de-winter-1218-review-2026-12-13/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict on the bound: accepted.
The certificate proves what the issue says, in both of its forms, and no finding is
blocking, major or minor.**

| Squares | Exact side, first 30 decimals | Pairs, all apart | Touching pairs | Wall contacts | Least pair margin | Verdict |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 199: 144 axis-parallel, 55 turned | `14.613209875631443615196638219007` | 19,701 | 0 | 0 | $10^{-74} - 1.6 \times 10^{-84}$ (14, 16) | accept |

Squares are numbered from 1 in the order of your files; your verifiers number them from
0\.

- **Clean-room exact decision.** The checker of this project’s review of issue #1198,
  frozen on 11 December, and the two readers written for #1214, frozen on 12 December,
  were reused byte for byte, with their digests checked.
  They decided both files in `fractions.Fraction`, each on its own: every square exactly
  unit, every corner in the box, and each of the 19,701 pairs by two methods that share
  only the corners, separating edge normals and exact clipping.
  No program of the folder `upper-199` had been opened.
- **Both forms are one packing.** `rational/n199.cert` and `witnesses/n-199.yaml` state
  the same side and the same squares in the same order, and every basis equals the
  direction its tangent gives.
- **The decimals.** `14.613209875631443615196639` and `14.613209875632` are the ceilings
  of your exact side at 24 and at 12 places, $7.810 \times 10^{-25}$ and
  $5.564 \times 10^{-13}$ above it.
- **Your figures.** T-285’s side as `main` holds it, less yours, is
  $1.47997765213696 \times 10^{-3}$, which rounds to your `0.00147998` and to the
  README’s `1.479977652137E-3`. T-285’s 12-place ceiling is `14.614689853284`, and the
  Kaggle figure of `inputs/kaggle199.json` is $2.785854 \times 10^{-12}$ above your
  side.
- **Controls.** 108 control records: 81 that had to be accepted, refused or reproduced
  came out as stated beforehand, and 26 were probes.
  One more came out otherwise, and it concerns this review’s own reading of a receipt of
  T-285, not your packing.
  A square moved $10^{-30}$ past contact, a side $10^{-30}$ below the extent, a
  duplicated or removed square and a square $10^{-30}$ too large or too small are all
  refused.
- **Your programs reproduce.** `compare.py`, `verify_cert.py`, `verify_cert2.py`,
  `freecheck.py`, `verify_export.py` and `minimal.py` print what `replay/` holds, and
  `export.py` rebuilds the witness file byte for byte.
  The project’s `packing-witness verify` passes the witness file with a least gap equal,
  as a rational, to this review’s.
- **Against the register.** The packing is a new arrangement: no symmetry of the square
  pairs it square for square with T-285, or with any other packing the record holds at
  199 that could be measured, and it lies nearer the SQUISH packing as Siddharth Gupta
  refined it than the house.
  Its side is $1.480 \times 10^{-3}$ below T-285’s.
- **The side polynomial.** `side-polynomial.json` is irreducible of degree 88 with one
  root in your interval.
  That root lies $1.5613 \times 10^{-73}$ below your rational side, inside the interval
  `check.py` prints for the algebraic packing.

Ten findings, all notes.
Two of them are for you: the source of the Kaggle figure (F7) and the commit trailers
(F8). There are three [questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own clean-room programs in exact arithmetic.
*Replayed only* means the source’s program, or the project’s own program, was run here
and printed what the source says.
*Measured* means a measurement that decides nothing about the bound.
*Read only* means the statement was read and nothing was run.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| 199 unit squares in a square of the exact side of `rational/n199.cert` | decided | true |
| `14.613209875631443615196639` is that side rounded up at 24 places | decided | true |
| The 12-place bound changes from `14.614689853284` to `14.613209875632` | decided | true: each is the ceiling of an exact side |
| A decrease of `0.00147998`, `1.479977652137E-3` in the README | decided | reproduced: $1.47997765213696 \times 10^{-3}$ |
| The witness file is the same packing | decided | true, exactly |
| The closed squares lie in the open container | decided | true: the least wall slack is $10^{-74}$ (F1) |
| T-285 contracted to first contact gives the same side and decrease | measured, from T-285’s own receipt; replayed only, with the source’s | reproduced: T-285 has touching pairs, so its first-contact factor is 1 (F5) |
| `compare.py` passes, with the output of `replay/` | replayed only | reproduced |
| The polygon verifier and the clearance check pass | replayed only | reproduced, 478 close pairs each (F3) |
| A group of 39 tilted squares shares one orientation | decided | true: 39 squares at $45.964^\circ$ modulo a quarter turn |
| Changed staircase boundaries and placement of rows of tilted squares | measured | a new arrangement relative to T-285 (F4) |
| Linearized separating-axis steps; angles and centres optimized | read only | not measurable |
| An algebraic packing slightly below, 17 equations of degree at most five | replayed only | `check.py` and `freecheck.py` pass; not examined (F9) |
| Its side is the one root in $(14.61320987563144361, 14.61320987563144362)$ of a primitive irreducible polynomial of degree 88 | measured, with the maintained tool; replayed only, with `minimal.py` | irreducible, one root there, below the rational side (F9) |
| The archived Kaggle figure is `2.79E-12` above, for team OigaZhDn | decided, as arithmetic | reproduced from `inputs/kaggle199.json`; a side with no packing (F7) |
| That difference is consistent with a refinement of the same arrangement | read only | not checkable: that entry publishes no packing |
| No claim of global optimality, or of priority for the arrangement | read | consistent with F4 and F6 |
| Keep T-285’s credits | read; for the owner | the packing is not T-285’s arrangement (F4, F6) |
| A donor bank of the SquareMath arrangement, public Kaggle outputs and GeiserX layouts | read; measured in part | six donors at 199, at T-285’s side or T-127’s, sides only (F6) |
| Joost de Winter used GPT-6.3 Astra (OpenAI) | read only | the commit that added the attachment carries a Claude co-author trailer (F8) |

## Scope

**Read before the plan was frozen.** The lane’s brief; issue #1218; the triage of #1218,
which is not on `main` (its entry in `packing/campaign/result-requests.yaml` of the
triage worktree, and the notes of import bead `think-8u9i`), which gives the pin and the
digests, quotes the folder’s README, tallies the orientations of the two witnesses and
says which programs are #1214’s; the file names of the triage’s unpacked copy; on
`main`, the [review of #1214](review-2026-12-12-de-winter-1214-n210-upper.md) and its
packet in full, programs included, the README of T-285’s packet and its two contraction
receipts, the frontmatter of `packing/frontier/n-199.md`, the first lines of the house
witness, and the claims and significance of T-284, T-285, T-317 and T-390. The plan
lists each.

**Read between the plan and the checker freeze.** The clone’s head against the pin, with
its author, committer and date; the history of the attachment, one commit, `6cf4004f`,
with its date and subject; the attachment’s Git blob at both commits and its line in
`attachments/SHA256SUMS`; the root `LICENSE`; the zip’s member list and the digests of
its files against the triage’s; and the two data files, as data.

**Read between the checker and the findings freeze.** The author line and trailers of
the commit that added the attachment; `side-polynomial.json`, as data; on `main`, the
register’s witnesses and receipts at 199, `packing/frontier/n-199.md`, the record’s copy
of the Kaggle per-puzzle table (the evidence of #984), and the record’s transcription of
the one comment #938 had on 9 November.

**Read after the findings freeze.** Every program of the folder, `README.md`,
`ISSUE.md`, `PROOF.md`, `SHA256SUMS`, `replay.sh`, the five logs of `replay/`,
`inputs/comparison.json`, `inputs/kaggle199.json`, `inputs/donors.json` and the keys of
`algebraic/n199.json`; and, in the source repository at the pin, the member list of
`attachments/local-minima-22.zip` with the digests of its three files at 199.
`LICENSE-Evan-Daniel.txt` and `inputs/witness.schema.yaml` were compared by digest only.

**Never run.** `replay.sh` and `diagram.py`. No program that produced the packing is in
the folder.

## Custody and Licences

- The source was read from a `git clone --no-checkout`; the attachment was written out
  with `git cat-file` and unpacked into a directory of its own, and nothing ran from
  inside the clone.
- The attachment has the same Git blob at the commit that added it, `6cf4004f`, and at
  the pin. It holds 37 members, 31 of them files.
- The folder’s `SHA256SUMS` lists 30 files, and all 30 digests match the bytes; the one
  file it does not list is itself.
- The root `LICENSE` is MIT, the same file as at the pin of #1214.
- `verify_cert.py` and `verify_cert2.py` are Evan Daniel’s two verifiers, byte-identical
  to #1214’s copies and so to those this repository retains in
  `evand-square-packing-2026-10-05`, with his MIT notice in `LICENSE-Evan-Daniel.txt`,
  also #1214’s byte for byte.
- `check.py`, `freecheck.py`, `system261.py` and `verify_export.py` are #1214’s byte for
  byte; `compare.py` and `export.py` differ from #1214’s; `diagram.py` and `minimal.py`
  are new.
- `inputs/n199.yaml` is this repository’s `packing/witnesses/known-best/n-199.yaml` and
  `inputs/witness.schema.yaml` its witness schema, both byte for byte;
  `inputs/comparison.json` names the first by its SHA-256 and its Git blob.
- `inputs/donors.json` gives the provenance and the binary64 sides of 171 donor packings
  at 29 counts, with links to Kaggle notebooks, GeiserX’s repository and this
  repository’s witnesses.
  It holds no poses.
- The review packet retains no file of the source: digests, this review’s programs and
  their receipts only.

## The Claim, Re-Derived

Each row of `rational/n199.cert` is `x y t`: with
$u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$, the closed square
$\{(x, y) + a\,u + b\,u^\perp : \lvert a \rvert, \lvert b \rvert \le 1/2\}$. Each entry
of `witnesses/n-199.yaml` gives the centre and $u$ itself.
The container is $[0, S]^2$ with $S$ the file’s side.
The bound $s(199) \le S$ follows from six hypotheses:

- **H1.** The file read is the file at the pin.
- **H2.** It parses strictly, with exactly 199 squares and $S > 0$.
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
| H2: squares declared, listed, expected | 199, 199, 199 |
| H3: exact unit squares | 199 of 199 |
| H4: wall slacks negative, zero, positive | 0, 0, 796 |
| H5, method A: strict, touching, overlapping | 19,701, 0, 0 |
| H5, method B: separated by boxes, clipped to area 0, positive area | 19,572, 129, 0 |
| Disagreements between A and B | 0 |
| H6: $D - S$ at 24 and at 12 places | $7.810 \times 10^{-25}$ and $5.564 \times 10^{-13}$ |
| Tangent form against centre-basis form | same side, same squares, same order |

The verdict of the frozen checker is `VALID` for both files.

**The side** is a rational whose decimal expansion terminates at 84 places:

$$S = \frac{14613209875631443615196638219007088000104479563566299897363871803273392007292884948507}{10^{84}} = 14.613209875631443615196638219007088000104479563566299897363871\ldots$$

**The shape of the certificate.**

- **Walls.** No corner is on a wall.
  46 wall slacks equal $10^{-74}$ exactly, and they are all the slacks below $10^{-9}$:
  13, 13, 12 and 8 on the left, right, bottom and top.
  The side is $10^{-74}$ above the largest corner coordinate, and the least corner
  coordinate is $10^{-74}$.
- **Pairs.** No pair touches.
  The least margin is $10^{-74} - 1.5745 \times 10^{-84}$, at squares 14 and 16 alone.
  401 pairs lie below $10^{-50}$, all within a factor 2 of the least, the largest at
  $1.207 \times 10^{-74}$; 24 lie between $1.6 \times 10^{-31}$ and
  $2.9 \times 10^{-10}$; 73 lie between $10^{-9}$ and $10^{-3}$.
- **Angles.** The 55 turned squares all have negative tangents, in 16 distinct
  directions: 39 squares at $45.964^\circ$ modulo a quarter turn, 2 at $43.060^\circ$,
  and 14 single squares between $40.944^\circ$ and $89.987^\circ$, 6 of them within
  $1^\circ$ of upright.
- **Largest denominator** of a corner coordinate: 253 digits.
- **Loose squares.** Squares 1 and 199 can each move $10^{-6}$ in all four axis
  directions, and square 199 still fits when mirrored in place.

## Controls

The plan stated each control and its expected outcome before the source was fetched
(`programs/controls-plan.json`). The self-tests ran before the checker freeze: the 62 of
lane r1198 and the 74 of lane r1214, re-run from byte-identical copies with receipts
identical to theirs, and 25 new ones for this lane’s readers of the register’s files and
its arithmetic against T-285, on synthetic inputs.

On the subject each control ran on both forms, with the same outcome on both.

| Control | What was changed | Outcome |
| --- | --- | --- |
| K1 | One square of the pair of least margin (14, 16), and of a pair from the middle of the near contacts (97, 98), moved $10^{-30}$ past contact | Refused by both methods, naming the pair |
| K1 | The same squares moved exactly to contact | Accepted: one pair touching after the first move, two after the second |
| K1b (probe) | The first, middle and last square moved $10^{-6}$ in each of four directions | Squares 1 and 199 move freely in all four; square 100 along $y$ only |
| K2 | Side lowered to the extent less $10^{-30}$, and by $10^{-9}$ | Refused by 21 wall conditions, on the right and top |
| K2 | Side lowered to the extent, $10^{-74}$ less | Accepted |
| K2 (probe) | Side lowered by one unit of its denominator, $10^{-84}$ | Accepted, since the clearance is $10^{-74}$ |
| K2 | Side raised to the issue’s 12-place decimal | Accepted |
| K2 | Centres and side contracted about the origin by $\lambda^* = 1 - 9.99999999 \times 10^{-75}$ | Accepted, one pair now touching |
| K2 | The same by $\lambda^* - 10^{-30}$ | Refused by 46 wall conditions and 405 pairs |
| K3 | Last square replaced by a copy of the first | Refused by overlap |
| K3 | Last square removed, with the declared count kept or lowered; first square appended | Refused by the count; the appended copy also by overlap |
| K4 | First, first turned and last square (squares 1, 1 and 199) enlarged or reduced by a factor $1 \pm 10^{-30}$: the basis in the centre-basis form, the built corners in the tangent form | Refused as not unit each time; the reduced squares are feasible as given, so the shape check alone catches them |
| K4 | One corner of each moved by $10^{-30}$ (tangent form) | Refused as not a parallelogram |
| K5 | Turned squares 1 and 28 mirrored in place, $t \to -t$ or $(c, s) \to (c, -s)$ | Refused, with one and five overlapping pairs |
| K5 (probe) | Turned square 199 mirrored in place | Accepted: the mirrored square fits |
| K5 | A turned square given by its quarter-turned basis or corner listing | Accepted, identical counts |
| K6 | The packing reflected, half-turned, transposed, and listed in reverse | Accepted, identical counts and least margin |
| K7 | One centre of the tangent form moved $10^{-30}$; first and last square exchanged; the side lowered by one unit of its denominator | Reported as one differing square; the same squares in another order; differing sides |
| K8 | Each decimal lowered by one unit of its last place | Below the side |
| K9 | Three turned squares restated with the tangents $(1 + t)/(1 - t)$ and $-1/t$ | The same squares; accepted, identical counts |
| K10 | The issue’s, the README’s and the triage’s figures; T-285’s exact side as the case record and the house witness hold it; T-285’s two contraction receipts; the Kaggle figure as the issue prints it | All reproduced; one expectation of this review about T-285’s base receipt was wrong ([Things That Did Not Go to Plan](#things-that-did-not-go-to-plan)) |

No control on the subject came out other than as stated.

## The Source’s Checkers, Read and Replayed

Read after the findings were frozen.

**`verify_cert.py` and `verify_cert2.py`** are Evan Daniel’s, the same files the
[review of #1214](review-2026-12-12-de-winter-1214-n210-upper.md#the-sources-checkers-read-and-replayed)
describes. The first requires every square strictly inside the box by its half-extent
$(\lvert c \rvert + \lvert s \rvert)/2$, skips a pair whose centres are more than
$\sqrt 2$ apart, compared as $d^2 > 2$ in rationals, and requires every other pair to be
strictly separated on one of the four edge directions; the second builds the corners,
requires each strictly inside the box, and for the same unskipped pairs requires that no
corner of one square lies in the other and no two edges meet.
The skip is sound, since a closed unit square lies in the closed disc of radius
$\sqrt 2 / 2$ about its centre.

**`compare.py`** reads T-285’s witness, `inputs/n199.yaml`, by its digest, recomputes
its first contact by the factor of `PROOF.md` (the greatest ratio of a pair’s half-width
sum to its largest centre projection), boxes the contracted squares at their extent, and
requires the factor and the side to equal the two rationals of `inputs/comparison.json`.
It then requires the certificate to pass `verify_cert.py`, its side to lie below T-285
at first contact and below `14.613209875632`, and the 50-place Kaggle fraction to lie
above it; runs `check.py` on the algebraic packing, requiring the side’s interval to end
below the rational side; and starts `verify_cert2.py`. It holds the count to 199. Its
first contact is the boxed one of `devtools.contraction_margin`.

**`minimal.py`** (new) works on the 17 contact equations of `algebraic/n199.json` in
SymPy.
It solves ten of them for ten variables, each linearly, checking every denominator
away from zero on the box `check.py` certifies; it takes resultants and at each step
keeps the one factor that can vanish in the box: for the first half-angle tangent a
factor of degree 88 beside one of degree 2 to the eighth power, then one of degree 88
for the side. It requires that factor to be irreducible, counts one sign variation after
mapping the interval onto the positive half-line, and compares the coefficients with
`side-polynomial.json`.

**`export.py`** rebuilds the witness file from the certificate, and **`diagram.py`**
draws `packing.svg`. Neither bears on the bound.

**`check.py`, `system261.py` and `freecheck.py`** concern the algebraic packing and were
read but not examined (F9).

**Replayed only.** Each program ran from a copy of the folder unpacked from the pinned
attachment, with `env -i`, `-I` and `-B`, on CPython 3.14.7. The copy was the working
directory and was appended to the module path, since the programs import each other and
open their inputs by relative path.

```text
T-285 side 14.61468985328358057514628890087947061618972730200175769881498026931092424681356737007190165664341823168492765447
First-contact side 14.61468985328358057514628890087947061618972730200175769881498026931092424681356737007190165664341823168492765447
New upper bound rounded upward to 28 places 14.6132098756314436151966382191
12-place ceilings 14.614689853284 to 14.613209875632
Decrease over T-285 1.47997765213696E-3
Decrease after first contact 1.47997765213696E-3
Archived Kaggle score minus new side 2.78585403468347E-12
  17 equations, degree <= 5, residual after preconditioning 1.53e-100, Lipschitz bound 4.60e-13
VALID: 199 closed unit squares pairwise disjoint inside the open box of side 14.613209875631444135 (478 close pairs checked)
PASS strictly smaller after first contact and both exact geometry tests
```

Those are ten of the 16 lines of `compare.py`; all 16 are the lines of
`replay/comparison.txt`, where the line of `verify_cert2.py` comes last rather than
first. `verify_cert.py`, `freecheck.py`, `verify_export.py` and `minimal.py` print
`replay/clearance.txt`, `replay/algebraic.txt`, `replay/schema.txt` and
`replay/verified-degree.txt` byte for byte; `export.py` rebuilds the witness file byte
for byte, and `minimal.py` found `side-polynomial.json` equal to its coefficients and
left it unchanged. The seven runs took about 6 seconds of CPU together.

**The project’s verifier**, `packing-witness verify --rational-backend gmp`, is this
repository’s own program, so running it here is a second check and not an independent
one. At `0c7c343063` it reports `verification_passed: true` for the witness file, 19,701
pairs tested, a containment clearance of $10^{-74}$, and a `minimum_best_pair_gap` that
equals this review’s least margin as a rational.

## Against the Register

Facts for the import; this review changes no record and decides nothing about one.

|  | 199 |
| --- | --- |
| Reported upper bound on `main` | `14.6146898532835806`, T-285 |
| Verified upper bound on `main` | the same, exactly $R = 1461468985328358057514628890087947061618972730200175769881498026931092424681356737007190165664341823168492765447 / 10^{110}$ |
| House packing | Evan Daniel’s, improved by Doğa Özden and Joost de Winter (T-285), witness `W-known-best-n199` |
| $R$ less the claimed side, exact rationals | $1.47997765213695995 \times 10^{-3}$ |
| T-285’s contraction margin, from its packet’s receipts | 0 at 199, binding pair (173, 174); $1.361469 \times 10^{-99}$ through its L step, on its base of 172 squares, binding pair (29, 30) |
| Gain over that margin | no ratio at 199; $1.087 \times 10^{96}$ through the L step |
| T-371, the exact side of T-285’s construction | $1.361468985 \times 10^{-99}$ below $R$; the claimed side lies the same $1.480 \times 10^{-3}$ below it |

The margins are those of `devtools.contraction_margin` in T-285’s packet, read by
control K10; this review ran no contraction, since its plan ran one only for a packing
that pairs with T-285’s square for square.
The first-contact factor and side of T-285 that the source stores in
`inputs/comparison.json` equal that receipt’s `lambda_star` and `contracted_side` as
rationals.

**Arrangement, by the maintained tool.** `devtools.measure_identity` pairs the packing
square for square with none of the packings the record holds at 199 that it reads.
Moves and turns are under the optimal assignment; the total squared displacement is with
the box centres aligned, under the best symmetry.

| Against | Side of it less $S$ | One to one | Squares moved beyond $10^{-3}$, $10^{-2}$, $10^{-1}$ | Largest move | Largest turn | Total squared displacement |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| T-285 (the house) | $1.480 \times 10^{-3}$ | no | 199, 106, 66 | 0.857 | $44.47^\circ$ | 19.61 |
| T-284 (Özden) | $1.480 \times 10^{-3}$ | no | 199, 106, 66 | 0.857 | $44.47^\circ$ | 19.61 |
| T-285, its regularized view | $1.480 \times 10^{-3}$ | no | 198, 90, 66 | 0.857 | $44.47^\circ$ | 19.71 |
| T-174 (PingYou) | $4.362 \times 10^{-3}$ | no | 196, 93, 48 | 0.675 | $44.58^\circ$ | 8.80 |
| T-127 (Gupta) | $4.362 \times 10^{-3}$ | no | 196, 91, 34 | 0.675 | $44.94^\circ$ | 5.21 |
| T-116 (SQUISH) | $4.362 \times 10^{-3}$ | no | 196, 91, 34 | 0.675 | $44.94^\circ$ | 5.21 |
| T-098 (Daniel) | $5.779 \times 10^{-3}$ | no | 197, 82, 36 | 0.677 | $44.74^\circ$ | 7.17 |
| T-056 (Couzo) | $5.779 \times 10^{-3}$ | no | 197, 82, 36 | 0.677 | $44.74^\circ$ | 7.17 |

Not measured: T-193, whose packet retains at 199 a minimal polynomial and no poses (an
exact side of the packing the record listed as best on 15 October 2026); and T-371, held
in a number field the tool does not read and, by its own description, T-285’s
construction.

**Arrangement, by this review’s own measurement**, exact except where degrees are named:

- 144 axis-parallel and 55 turned squares here; 143 and 56 in T-285’s house witness,
  whose turned squares lie in 18 directions: 32 at $44.218^\circ$, 8 at $45.782^\circ$
  and 16 single squares, 7 of them within $1^\circ$ of upright.
- Against T-285 under the optimal assignment, 27 tilted squares meet a square tilted the
  other way, 12 meet an upright square and 10 keep their sign, none of those 10 within
  $0.1^\circ$ of its partner; no tilt angle is shared within $10^{-4}$ degree with any
  packing of the table.
- Against T-285 the best symmetry, the identity, and the runner-up leave total squared
  displacements of 19.61 and 19.78, within 1 percent: no placement of one packing on the
  other is singled out.

So the packing is a new arrangement relative to the record at 199, and it is not T-285’s
packing certified again: its side lies $1.480 \times 10^{-3}$ below T-285 at first
contact, which is T-285 itself.

**Lineage, read.** The donor bank holds six entries at 199: the record’s T-285 witness,
two public Kaggle outputs and the GeiserX layout at T-285’s side to within
$7 \times 10^{-10}$, and two packings within $1.4 \times 10^{-8}$ of T-127’s side.
None is near the claimed side, and none carries poses, so none could be measured.
The Kaggle entry of team OigaZhDn is a side without a packing; the record’s packet for
#938 says such an entry states no packing and is no report.

## Trust Boundaries

- **This review’s checker** trusts CPython’s integer and `Fraction` arithmetic and its
  own two line readers.
  Methods A and B share the corners and nothing else.
- **With the source.** No code.
  The deciders were frozen on 11 December and the readers on 12 December, before any
  program of the folder `upper-199` was opened.
  They were written after the lanes of #1198 and #1214 had read that author’s programs
  for those issues, and six programs of this folder are byte-identical to #1214’s.
- **With this repository.** No code.
  `packing-witness`, `devtools.measure_identity` and `devtools.check_exact_side_minpoly`
  ran afterwards as cross-checks and for the register’s measurements.
- **The source’s two rational verifiers** have one author, Evan Daniel, and the same
  lines for reading the file and for the $\sqrt 2$ skip; they differ in the pair test.
- **System family.** The issue names GPT-6.3 Astra; the commit that added the attachment
  carries a Claude co-author trailer; this reviewer is Claude (F8).

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): exact unit squares in an open container.** Every tangent gives a unit
direction as an identity, every basis satisfies $c^2 + s^2 = 1$ exactly, and every
corner quadruple is an exact unit square.
No corner is on a wall: the certificate keeps $10^{-74}$ from all four walls at 46
squares’ sides, and its side is $10^{-74}$ above the extent of the squares.

**F2 (note): no pair touches; the near contacts are held open by $10^{-74}$.** Each of
the 401 pairs of margin below $10^{-50}$ has a margin within $10^{-80}$ of $10^{-74} h$,
where $h = (1 + \lvert u_i \cdot u_j \rvert + \lvert u_i \cdot v_j \rvert)/2$ is its
half-width sum in `PROOF.md`: 380 of them are pairs of parallel squares, with $h = 1$,
and the farthest from $10^{-74} h$ is the least margin, $1.6 \times 10^{-84}$ off.
The side behaves the same way.
Bisecting `side-polynomial.json` exactly puts $S - r$, for its root $r$, between
$1.561320987312 \times 10^{-73}$ and $1.561320987805 \times 10^{-73}$, which holds
$10^{-74}(r + 1)$; the interval `check.py` prints for the algebraic packing’s side,
$2.1 \times 10^{-78}$ wide, contains the root and ends $1.56131 \times 10^{-73}$ below
$S$. So the rational certificate is, to that precision, the algebraic packing with each
contact opened by $10^{-74}$, as `PROOF.md` and the README say.

**F3 (note): “close pairs” means centres at most $\sqrt 2$ apart.** The 478 of
`replay/clearance.txt` and `replay/comparison.txt` are the pairs the two verifiers do
not skip, and this review counts the same 478 from its own reading (`verify_cert.py`,
line 51; `verify_cert2.py`, line 58). They are not the near contacts: 71 of the 425
pairs with a margin below $10^{-9}$, neighbours corner to corner, have centres more than
$\sqrt 2$ apart and are skipped, correctly.

**F4 (note): a new arrangement, not T-285 refined.** See
[Against the Register](#against-the-register).
No symmetry pairs the packing with T-285 or with T-284, T-174, T-127, T-116, T-098 or
T-056; the optimal assignment against T-285 moves 66 squares by more than a tenth and
turns squares by up to $44.47^\circ$. The packing lies nearest the SQUISH packing as
Siddharth Gupta refined it (T-116 and T-127), and not one to one with that either.
Since it is not a re-certification of T-285, the contraction the plan held for that case
was not run; T-285’s own margins are 0 and $1.361469 \times 10^{-99}$, and the gain of
$1.480 \times 10^{-3}$ is above both by any measure.

**F5 (note): the README table’s second row equals its first exactly.** T-285 has
touching pairs, so its first-contact factor is 1 and its side at first contact is its
side: its packet’s receipt says so, and `compare.py` recomputes the same from the house
witness.
Both rows of the table therefore print the same 24 places and the same decrease.

**F6 (note, for the owner): credit and lineage.** The issue asks that T-285’s credits be
kept, while the measurement says the packing is not T-285’s arrangement (F4), and the
README claims no priority for it.
The README names a donor bank of the SquareMath arrangement, public Kaggle outputs and
GeiserX layouts; at 199 its six entries have T-285’s side or T-127’s, and it holds no
poses.
The README also calls the $2.785854 \times 10^{-12}$ difference to team OigaZhDn’s
side-only Kaggle entry of 31 October consistent with a refinement of a shared
arrangement. Nothing here can check that, since the entry publishes no packing.
Who is recorded as the packing’s finder is the owner’s question 1.

**F7 (note, for the author): the source of the Kaggle figure.** The issue gives
`14.613209875634229…` as reported for team OigaZhDn in a comment on #938. The one
comment #938 had on 9 November, as the record transcribed it then, holds
`14.6132098756`, ten places, which lies $3.1 \times 10^{-11}$ below the claimed side and
cannot order the two.
The longer figure is the 50-place `inputs/kaggle199.json` (“dec10-baselines.json … from
an earlier search”). Its first 20 places are the row for 199 in the copy of Kaggle’s
per-puzzle table that the record retains with #984, and the issue’s figure is its
15-place truncation.
The README says the comment shows a rounded number; the issue’s sentence compresses
that.

**F8 (note, for the owner): the filing account and the system families.** #1218 was
filed by `JoostdeWinter` (id 31475448), the account that owns the source repository;
#1198 and #1214 were filed by `JoostdeWinter641`. Commit `6cf4004f`, “Add certificates
for s(199), s(53), s(217), s(161) and s(188)”, added the attachment 3 minutes 15 seconds
before the issue. It names
`Joost de Winter <31475448+JoostdeWinter@users.noreply.github.com>` as author and
committer, a field that whoever pushes sets freely, and carries the trailers
`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session` with a
claude.ai link. Its SSH signature was not verified here.
The issue names GPT-6.3 Astra for the optimization and the verification, and this
reviewer is Claude, so this confirmation is not one of two system families.

**F9 (note): the algebraic packing was replayed, not examined; its side polynomial was
measured.** `check.py` reports 17 equations of degree at most 5, a contraction test at
radius $10^{-78}$, and a side in an interval of width $2.1 \times 10^{-78}$;
`freecheck.py` passes its 316 interval inequalities; `minimal.py` reproduces the
elimination. With `devtools.check_exact_side_minpoly` the polynomial is primitive,
irreducible over $\mathbb{Q}$ by a degree-pattern certificate empty after four primes,
and has exactly one root in $(14.61320987563144361, 14.61320987563144362)$. That
interval holds $S$ as well, so the tool’s `root_below_rational` reads false: its
isolating points lie on both sides of $S$. The polynomial’s sign at $S$ is its sign at
the upper isolating point, and the exact bisection of F2 puts the root below $S$, inside
`check.py`’s interval.
That this root is the side of a packing rests on `check.py`’s argument, which this
review did not check.
The bound does not rest on it.
`attachments/local-minima-22.zip` at the pin holds the same `algebraic/n199.json`, byte
for byte; issue #1223 claims a local minimum for that configuration.

**F10 (note): what the source’s verifiers do not hold fixed.** `verify_cert.py` and
`verify_cert2.py` take the count from the file and read that many rows (lines 25 and 27,
43 and 45), so rows beyond the count would be ignored; `compare.py` holds the count to
199\. The file at the pin has exactly 199 rows, and this review’s reader refuses any
other line.
Both verifiers print the side as a binary64 decimal, `14.613209875631444135`,
$5.2 \times 10^{-16}$ above $S$, and the second calls it the side of the open box; the
README says the fraction is authoritative.

## Significance

The triage drafted `S3`. This review confirms it.
The claim is a new upper bound at 199, $1.480 \times 10^{-3}$ below the house, from an
arrangement new to the record: the kind and size of T-317 at 210 (a new arrangement,
$1.79 \times 10^{-3}$ below its house, `S3`) and of T-390 (new arrangements more than
$10^{-3}$ below the houses at 298 and 264, `S3`), and about half the size of T-284’s
$2.88 \times 10^{-3}$ at this count (`S3`). It is not T-285’s kind, a re-solve of one
packing scored `S1`. Nothing about it reaches `S4`: the method is the established one of
rational certificates padded from an algebraic packing, and no bound family or disputed
value moves.

## Things That Did Not Go to Plan

- **One expectation of control K10 was wrong.** It expected the contracted side in
  T-285’s receipt for its base of 172 squares to be $\lambda^*$ times that side.
  `devtools.contraction_margin` moves the contracted squares into the corner and boxes
  them at their extent, so its contracted side is not $\lambda^*$ times the side.
  The record came out unexpected, the frozen program was not changed, and the receipt is
  consistent with the tool’s definition: its side is $R - 1$, both routes accept it, and
  its base with the L written on it lies at $R$ less its margin.
- **The plan names controls K1 to K11** in one sentence.
  The controls plan frozen with it has K1 to K10 and no K11, and every control it lists
  ran.
- **The plan’s clock time is approximate.** It says about 04:35 UTC; the commit that
  froze it is dated 04:32:49.
- **Two packets are not read by name.** `devtools.measure_identity` refused
  `packet:gupta-square-packing-refinements-2026-10-08` and
  `packet:squish-422-second-update-2026-10-07` for missing acquisition files, so T-127
  and T-116 were given by file path, before the findings freeze.
  T-193 and T-371, which the plan named or covered, could not be measured.
- **A reader needed a fix before its first receipt.** `r1218_measure.py`, written after
  the checker freeze, first read the house witness as seven lines a square to the end of
  the file and stopped at its claim block; it now stops at the end of the squares.
- **The commit that added the attachment was read before the findings freeze.** The plan
  put the commit and its authors after it.
  Its subject and date were listed with the clone, before the checker freeze; its author
  line and trailers were read between the checker and the findings freeze, and the
  frozen findings state them.
  No program was among them.
- **`minimal.py` ran beyond the plan,** which knew of `check.py` and `freecheck.py`
  only. The README calls it optional and gives no time; it ran under a cap of 900 seconds
  and took 3.

## Questions for the Owner

This review decides none of these.

1. **Credit.** The issue asks to keep T-285’s credits, Evan Daniel, Doğa Özden and Joost
   de Winter; the packing is not T-285’s arrangement (F4); the README claims no priority
   for it; and a side-only Kaggle entry of team OigaZhDn lies $2.79 \times 10^{-12}$
   above it (F6, F7). How is the finder recorded?
2. **Option D.** The measurement says a new arrangement, so no contraction was run, and
   the gain over T-285’s own margins is beyond question.
   Whether that settles the rule is the record’s to say.
3. **Rungs.** The feasibility was decided here by a clean-room program and the source’s
   checkers were replayed, but the producer’s commit carries a Claude co-author trailer
   and this reviewer is Claude (F8). Which `V` and `C` rungs that supports is not
   decided here.
4. **The account.** #1218 comes from `JoostdeWinter`, the account the review of #1214
   says the maintainer asked to hear from on #1198. Does this filing bear on that
   question?
5. **The exact side.** The issue registers the rational bound only.
   The degree-88 side of the algebraic packing (F9) is of the kind T-371 records for
   T-285’s construction; whether to record it, after an examination of `check.py`’s
   argument, is open.
6. **#1223.** Its claim of a local minimum concerns this algebraic configuration (F9),
   so its review depends on this import.
7. **Retention.** The root licence is MIT, two of the folder’s programs are Evan
   Daniel’s under MIT, and two input files are this repository’s own; what the import
   retains is its decision.

## Questions for the Author

1. From which packing did the search at 199 start?
   The donor bank’s six entries at 199 have T-285’s side or T-127’s, and the packing
   measures nearer T-127’s arrangement than T-285’s.
2. Where do the 50 places of `inputs/kaggle199.json` come from, and which copy of
   Kaggle’s per-puzzle table holds them?
   The comment on #938 that the issue cites, as this repository transcribed it, prints
   `14.6132098756`.
3. The commit that added the attachment carries a Claude co-author trailer, and the
   issue names GPT-6.3 Astra.
   Which tools produced the packing, the certificate and the folder’s programs?

## Verdict

**The bound is accepted.** $s(199) \le S$, with the exact rational side of the
certificate, is established in exact rational arithmetic by two methods of a clean-room
checker on each of the two data forms, and the ceilings `14.613209875631443615196639`
and `14.613209875632` follow.
The checker shares no code with the source or with this repository; it is run by a
Claude agent, on a certificate the issue says was produced with GPT-6.3 Astra and whose
adding commit carries a Claude co-author trailer.
The source’s programs and the project’s witness verifier agree, replayed only.
The packing is a new arrangement relative to every packing the record holds at 199 that
could be measured, and $1.47997765213696 \times 10^{-3}$ below T-285. Nothing here bears
on optimality, rigidity or the local minimum #1223 claims, and the algebraic packing was
replayed, with its side polynomial measured.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`); this review’s own
with `-I` on the standard library alone.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1198_selftest.py` | `SELFTEST 62/62` | 1 s |
| `r1214_selftest.py` | `SELFTEST 74/74` | under 1 s |
| `r1218_selftest.py` | `SELFTEST 25/25` | under 1 s |
| `r1214_check.py` | `CHECK n=199 verdict=VALID same_packing=True ceilings_ok=True` | 9 s |
| `r1218_controls.py` | `CONTROLS n=199 records=108 as_expected=81 probes=26 unexpected=1` | 98 s |
| `packing-witness verify` (GMP) | `verification_passed: true` | 2 s |
| `r1218_measure.py` | the margins, the walls, the orientation classes, the project verifier’s gap | under 1 s |
| `devtools.measure_identity` | the pairings of the table | 3 s |
| `devtools.check_exact_side_minpoly`, `irreducible` and `isolate`; `r1218_poly.py` | irreducible; one root, below $S$; $S - r$ to ten digits | 2 s |
| `r1218_post.py` | 478 close pairs; the 401 near contacts opened by $10^{-74} h$; the source’s inputs as stated | under 1 s |
| The source’s seven programs | as in `replay/` | 6 s |

About 2 CPU-minutes, and about 4 with every receipt reproduced once more from its
command line, against the brief’s one CPU-hour.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the two data files at the pin, with the
  digests above; the two forms are one packing, so either can be the retained
  certificate. The identity receipt is `out/identity-n199.json` in the packet; there is
  no contraction receipt, since the packing is not T-285’s arrangement.
- **The certificate is padded, not solved to contact.** A regularization pass would find
  no exact wall contact and no touching pair (F1, F2), and squares 1 and 199 are loose
  by at least $10^{-6}$ in every axis direction.
- **The algebraic configuration is #1223’s subject** (F9).

## Comparison With the Triage

No earlier review of this result exists.
The triage’s facts were read before the plan ([Scope](#scope)); this is how they compare
with what the review found.

| The triage | Found here |
| --- | --- |
| `verify_cert.py`, `verify_cert2.py`, `check.py`, `freecheck.py` and `system261.py` are #1214’s; `compare.py` is not | confirmed; `verify_export.py` is a sixth of #1214’s, and `export.py` also differs |
| The house has 143 axis-parallel and 56 turned squares (classes of 32 and 8, 16 single); the subject 144 and 55 (39, 2, 14 single) | confirmed by this review’s own tally; `devtools.measure_identity` settles it as a new arrangement |
| T-285’s margins are 0 at 199 and $1.361469 \times 10^{-99}$ through its L step | confirmed from the receipts (K10) |
| The README’s decrease of `1.479977652137E-3`, below T-285 and below it at first contact | reproduced |
| The algebraic side is the one root in the interval of a primitive irreducible polynomial of degree 88 | confirmed by the maintained tool, and replayed with `minimal.py` |
| The interval of the replay text ends $1.5613 \times 10^{-73}$ below the rational side | confirmed: $1.56131 \times 10^{-73}$ |
| The 50-place Kaggle figure; the donors at 199 are the record’s T-285 witness and five public packings | confirmed; the donors carry sides, not poses |
| #1223’s input at 199 is `algebraic/n199.json` byte for byte | confirmed in `attachments/local-minima-22.zip` at the pin |
| Draft significance `S3` | confirmed |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
