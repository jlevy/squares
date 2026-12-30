# The Project’s Regularization of Ender Bailey’s Packing of 72 Squares: Stage 4 Review

**Date:** 2026-12-27 UTC. **Subject:** the regularized bound at 72 that
[pull request 1475](https://github.com/jlevy/squares/pull/1475) registers: the project’s
exact re-solve of `T-532`, Ender Bailey’s packing
([#1467](https://github.com/jlevy/squares/issues/1467)), whose rational view proves
$s(72) \le S = 1799912572716001991838837223701/(2 \cdot 10^{29})$, about
$3.684 \times 10^{-14}$ below `T-532`. This document calls it “this registration”; it
covers the one count 72.

**Source, read as data:** the batch packet
[`packing/cases/register_candidates/think-vaoh-2026-12-27/`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/README.md),
whose certificate `certificates/n-072.cert` has SHA-256
`7a26fd33d0892ef0024fcc32ac170d2403c974a8541537c8cf2e13748d609aaf`; the producing run’s
directory
[`packing/cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand/`](../../../packing/cases/regularized_drawings/think-307l-2026-12-27/README.md),
with its `receipt.json`, `n-072/report.json.gz` (`63e85851…`),
`n-072/view-solved.yaml.gz` (`d7380f1c…`) and the KKT point
`n-072/solve/witness.exact.txt` (`ad581bb5…`); `T-532`’s certificate
`packing/resources/web/bailey-1467-n72-upper-2026-12-26/source/n072/n072.cert.json`
(`367c670a…`); and the house witness `packing/witnesses/known-best/n-072.yaml`
(`e2c62424…`).

**Reviewed at:** the pull request’s head `0393a10929`, made from `main` at `0405d388ba`
(the merge of #1471); the comparison with the record is with both trees.
Line numbers below are at the head.

**Reviewer:** AI agent (Claude), a tbd-strong-max sub-agent at maximum reasoning,
separately prompted, source-only, not the import lane.

It ran for bead `think-vaoh` (epic `think-sy2r`) under its coordinator, in a worktree of
its own at the head, and ran only programs it wrote, then the project’s own checkers for
comparison, each named as the project’s where it appears.
It did not read the import lane’s confirming review until the findings below were
written; what it saw of that review before then is under
[Scope and Order of Work](#scope-and-order-of-work).
The producing run, the import lane and this reviewer all ran on Claude, and Bailey’s
issue says Claude did `T-532`’s search, so this reviewer shares a system family with the
producer (F11). The programs, their README and their receipts are kept with this review,
in
[`stage4-review/`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/stage4-review/programs/README.md)
of the batch packet.
The shape of this report is that of
[`T-532`’s stage 4 review](review-2026-12-27-bailey-1467-n72-upper.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: accept with minor changes.** The certificate is a packing of 72 unit squares
at exactly the side stated, by two exact methods of this review that share no code with
the producer or with any checker of this repository, and by both maintained exact routes
and the batch’s replay.
Its side is below `T-532` shrunk to first contact, so under option D it is a new result;
it is `T-532`’s packing re-solved; and no earlier certificate in the record states its
side or implies it.

| $n$ | Exact certified side $S$ | Ceiling at 16 / 12 places | This review (Methods A and B) | Maintained routes and replay | `T-532`’s margin to first contact | Gain over `T-532` | Option D: `within_margin` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 72 | `8.999562863580009959194186118505` | `8.9995628635800100` / `8.999562863581` | pass | pass | $6.281246 \times 10^{-40}$ | `0.0000000000000368373008132315466855554773` | `false` |

The side and the gain are exact terminating decimals; as fractions,
$S = 1799912572716001991838837223701/(2 \cdot 10^{29})$ and
$S_{532} - S = 368373008132315466855554773/10^{40}$, which is $5.8646 \times 10^{25}$
times `T-532`’s margin.
“Option D” is the owner’s rule `think-b0w5`: `false` means the side is below the
predecessor shrunk until its squares first touch.

Things for the authors to know:

- **The certificate proves the bound with room to spare.** No pair touches, no corner
  lies on a wall, the least wall clearance is exactly $1/(2 \cdot 10^{20})$ and the
  least pair gap is about $1.0 \times 10^{-20}$, so it holds whether or not the
  definition lets squares touch.
- **Option D is met by 26 orders of magnitude.** `T-532` shrunk to first contact gains
  $6.281246 \times 10^{-40}$, its squares 2 and 14 counted from 0 (house ids 3 and 15)
  being the pair that touches first; the gain is $3.684 \times 10^{-14}$. This review’s
  own program and `devtools.contraction_margin` give the same rational.
- **It is `T-532`’s packing.** The identity pairs the squares one to one.
  The re-solve moves no square of `T-532` by more than $10^{-13}$ and turns none by more
  than $2 \times 10^{-12}$ degrees, which brings the 32 tilted squares’ 16 distinct
  angles to 6; the certificate is that point dilated by $1 + 10^{-20}$, with five
  squares moved by the regularizer (two beyond $10^{-3}$) and the near-upright square
  turned upright.
- **One record change is needed (F1, minor):** the register entry calls the import
  lane’s own confirming review the stage 4 review, and lists no other.
  On acceptance this review should be cited there and in the case record as the stage 4
  review, beside the confirming one.
- **Seven wording notes** (F2 to F7 and F12): the tilt bound is $2 \times 10^{-12}$
  degrees, not $10^{-4}$; a pair named without its numbering; “until this result” where
  the house moves on 28 December; a novelty sentence that names one count; a retry-rung
  sentence the run’s receipt could answer; a verifier listed that the replay did not
  run; and the KKT minimum stated without saying it is the run’s statement.
- **For Ender Bailey:** the packing is yours, re-solved; the record keeps your credit,
  after Joost de Winter and jazivxt, as `T-532` gives it.
- **For Evan Daniel:** your solver and regularizer made this view; neither was read or
  run here. The first-order KKT condition holds at the run’s retained point (F9).

One minor finding and eleven notes; none is blocking.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by this review’s two methods,
which share no code with each other’s predicates, the producer or any checker of this
repository. *Reproduced here with the producer’s code* means the maintained routes and
the replay, rerun. *Measured* means computed by a program of this review or a maintained
tool, which decides resemblance or padding and nothing about validity.
*Stated, not checked* means read in the record and not checked.

| Claim (`packing/frontier/results.yaml`) | Status | Result |
| --- | --- | --- |
| The certificate “proves $s(72) \le 1799912572716001991838837223701/200000000000000000000000000000$” (lines 71252–71253) | verified here; reproduced here with the producer’s code | true on Methods A and B, with 0 disagreements over 2,556 pairs; true on both maintained routes, on two encodings, and in the replay |
| The side “rounds up to 8.9995628635800100 at 16 places and to 8.999562863581 at 12, the 12-place print of `T-532`’s side too” (71254–71255) | verified here | true: exact ceilings of $S$ and of $S_{532}$ |
| “3.684e-14 below `T-532`” (71255–71256) | verified here | exact gain $368373008132315466855554773/10^{40}$ |
| “Shrunk until its squares first touch, `T-532` gains only 6.281246e-40 … about 5.86e25 times that margin”; new under option D (71259–71262) | verified here | margin $6.281245921993632 \times 10^{-40}$, exact; `within_margin: false` |
| “The next count’s verified upper bound … 9 at 73 … and no earlier certificate states this side” (71262–71264) | verified here | true; also checked at every larger and every smaller count (F5) |
| Solved “to a certified KKT local minimum, strict modulo 15 exact flat motions, at 8.99956286358000995910…” (71266–71269) | measured in part | the side is as stated; the first-order condition holds numerically; the second-order statement and the gate were not checked (F9) |
| The certificate is the regularizer’s view “about 9.0e-20 above” the minimum, held at row 3 (71269–71271) | verified here | certificate side less KKT side $8.9996 \times 10^{-20}$; the certificate equals the run’s `view-solved` exactly; row 3, `held`, in the selection record |
| One to one under the identity, “2 moves beyond 0.001 and a largest move of 0.2656313”; the square turned by under $10^{-3}$ degrees is axis-aligned (71271–71273) | measured | true |
| “The 32 tilted squares keep their angles within 1e-4 degrees” (71273–71274) | measured | true, within $1.98 \times 10^{-12}$ degrees (F2) |
| “Both maintained exact routes accept it over all 2,556 pairs and refuse its two full-certificate mutants … the six sharp controls come out as expected on both routes” (71276–71278) | reproduced here with the producer’s code in part | both routes accept and the replay passes on rerun; the mutant and control receipts were read, and this review ran eight controls of its own |
| The credit (71278–71281, 71302–71306) | stated, not checked | consistent with `T-532`’s entry and with the precedent `T-341` |
| Significance S1 (71286–71295) | confirmed | under [Significance](#significance) |

## Scope and Order of Work

- **Read before any program was written:** stage 4 and option D of
  [result-import.md](../../../packing/campaign/result-import.md); “What May Be Merged”,
  “Select” and “Register Candidates” of the
  [regularization guide](../guides/regularization-process.md#register-candidates); the
  sections of [epistemics.md](../../../epistemics.md) on confirmation, the independence
  record and kept code; `T-532` and this registration in the register, their evidence
  entries, and `n-072.md`; the batch packet’s README and receipts; the producing run’s
  receipt, report and selection record; and `T-532`’s stage 4 review, for its form.
- **Code read:** the module docstring and import lines of
  `packing/devtools/contraction_margin.py`, as the specification of the margin, and not
  its implementation; the docstring of `packing/devtools/regularized_drawings.py`, lines
  66–92; the pull request’s diff of `register_candidates.py`, `select_houses.py` and
  `upper_bound_reports.py`, which declares the batch, stages 72 and names a key; and the
  `--help` of each CLI run.
  A traceback printed four lines of
  `packing/devtools/check_rational_witness_independent.py` (46, 231, 300 and 313), its
  refusal of a centre-basis input, after this review’s verifier had written its
  receipts.
- **Then** the lane wrote its geometry module and verifier, their self-tests, its
  margin, identity, novelty and first-order programs, and ran them; then it ran the
  project’s checkers; then it wrote the findings and this document; and only then did it
  read the import lane’s review
  ([Comparison](#comparison-with-the-import-lanes-confirming-review)). Every Python
  process that read a retained file ran under CPython 3.14.7 with `-I`.
- **Seen of the earlier review before the findings:** from the register entry, its path,
  its kind (`confirming`), its verdict (`accepted`), its reviewer line and its scope
  (results.yaml lines 71343–71359); from `n-072.md` lines 217–218, that “the confirming
  review of 27 December, the import lane’s own, accepts it”; and from the feasibility
  evidence entry, that it is the `independence_record` (evidence.yaml line 82184). Not
  its text. No review on the pull request on GitHub was read.
- **Not done:** no repository file was changed (the worktree’s status was empty after
  every run), nothing was pushed or posted, and no bead was changed.

## The Claim and the Argument

### The Certificate

`certificates/n-072.cert` is Evan Daniel’s text format: one comment line, then `72` and
the side, then one row `x y t` per square, every number an exact rational.
Its comment states the reading: square $i$ is the closed unit square with centre
$p_i = (x_i, y_i)$ and edge directions $e_i = (c_i, s_i)$ and $f_i = (-s_i, c_i)$, where
$c_i = (1 - t_i^2)/(1 + t_i^2)$ and $s_i = 2t_i/(1 + t_i^2)$. Since $c_i^2 + s_i^2 = 1$
for every rational $t_i$, each square is exactly a unit square,
$Q_i = \{p_i + a e_i + b f_i : \lvert a \rvert, \lvert b \rvert \le 1/2\}$, with corners
$p_i \pm e_i/2 \pm f_i/2$. 40 squares have $t = 0$; the other 32 take six values of $t$
(F10). This review’s parser refuses a file whose row count differs from its header or
whose row has other than three fields; it read 72 rows and the side stated in the claim.

### From the Certificate to the Bound

$s(n)$ is the least side of a square that holds $n$ closed unit squares with pairwise
disjoint interiors. The certificate proves $s(72) \le S$ when:

1. it holds 72 squares, each a unit square, which the reading above makes exact;
2. each lies in $[0, S]^2$, which for a convex polygon in a convex set holds when its
   four corners do; and
3. each of the $72 \cdot 71/2 = 2556$ pairs has disjoint interiors.

For the third, write $d = p_j - p_i$ and let
$r_k(u) = (\lvert u \cdot e_k \rvert + \lvert u \cdot f_k \rvert)/2$ be the half-width
of $Q_k$ along a unit vector $u$. Two convex polygons have disjoint interiors exactly
when a line separates them weakly, and the line can be taken parallel to an edge of one
of them: their interiors meet exactly when $0$ lies in the interior of $Q_i - Q_j$, a
convex polygon whose edge normals are those of $Q_i$ and $Q_j$. So the pair is
interior-disjoint exactly when, for some $u \in \{e_i, f_i, e_j, f_j\}$,
$\lvert u \cdot d \rvert \ge r_i(u) + r_j(u)$; equality is touching, which the
definition allows. Every quantity there is a rational function of the certificate’s
numbers, so the test is exact.
A duplicated square fails it, so the count of 72 is the count of distinct squares.

The hypotheses every route here assumes are the same: that the file’s numbers mean what
its format says (centre and half-angle tangent, centre and basis, or corners), that the
squares are closed and may touch, that arithmetic is exact, and that the side tested is
the side claimed. The certificate meets the last two with margin to spare: every
inequality it needs is strict.

### This Review’s Two Methods

- **Method A** is the separating-axis test above, over all 2,556 pairs.
- **Method B** clips $Q_j$ by the four closed half-planes of $Q_i$ (Sutherland–Hodgman,
  exactly) and takes the area of what remains by the shoelace formula.
  Two convex sets with interior points have intersecting interiors exactly when their
  intersection has positive area, so the pair passes when the area is 0. It shares the
  parser and the corner formula with Method A and no predicate.
- **A disc filter**, $\lvert d \rvert^2 \ge 2$, decides a pair apart without either
  method and is checked against both.

Both run in CPython’s `int` and `fractions.Fraction` and nothing else.
A self-test of 13 constructed cases came out correct, and on 3,000 random pairs of each
of four kinds (random, at exact contact, $10^{-30}$ past contact, and clear) Methods A
and B agreed on all 12,000.

### Results

Squares are numbered from 0 in file order, as `T-532`’s certificate and its review
number them; the house ids of the witness files are one more.

| File | Side | Least wall clearance | Corner coordinates on a wall | Least pair gap (pair) | Touching pairs | Methods A and B |
| --- | --- | --- | --- | --- | --- | --- |
| `n-072.cert` (`7a26fd33…`) | $S$ | $1/(2 \cdot 10^{20})$ (square 6, left) | 0 | $9.99999999999999 \times 10^{-21}$ (1, 20) | 0 | accepted, 0 disagreements |
| the run’s `view-solved.yaml.gz` (`d7380f1c…`) | the same numbers: every centre, basis and the side equal the certificate’s exactly |  |  |  |  | accepted |
| `T-532`’s `n072.cert.json` (`367c670a…`) | $S_{532}$ | 0 (square 6, left) | 20 | $6.762 \times 10^{-41}$ (2, 14) | 0 | accepted, 0 disagreements |
| the house witness `n-072.yaml` (`e2c62424…`) | the same numbers as `T-532`’s certificate exactly |  |  |  |  | accepted |

On the certificate, Method A and Method B each decided 2,556 pairs and the disc filter
2,402 of them, with no overlap and no disagreement among the three.
The squares span
$[1/(2 \cdot 10^{20}),\ 224989071589500248979729652962618059/(25 \cdot 10^{33})]$ on
both axes, leaving about $1.0 \times 10^{-20}$ of slack on each.
The least pair gap is an exact rational (in the receipt), attained by squares 1 and 20
along $e_1$, and equal to their Euclidean distance.

### The Maintained Routes and the Replay

These are the project’s checkers, rerun after this review’s receipts were written:

- **`packing-witness verify`** (`sqpack.witness.exact_verify`), with the `gmp` and the
  `fraction` backends, on the run’s `view-solved` view and on this review’s corners copy
  of the certificate (`15af0e63…`, written by `s4n72_corners.py` and read back exactly):
  `verification_passed` on all four, with containment clearance $1/(2 \cdot 10^{20})$,
  2,556 pairs and the same least gap, as the same rational, as Method A’s.
- **`devtools.check_rational_witness_independent`** on the corners copy: `VERIFIED: 72
  squares, 2556 pairs`, with the same gap.
  It refuses the centre-basis view as an input form (“accepts rational corner witnesses
  only”), which says nothing of the packing.
- **The replay**, `devtools.register_candidates think-vaoh-2026-12-27 check --replay`:
  `{"72": true}` in 12 to 13 s.

## Controls

Eight documents, each built from the certificate by this review’s controls program and
decided by Methods A and B; all eight behaved as planned.

| Control | Expected | Result |
| --- | --- | --- |
| unchanged | accept | accepted |
| the tightest pair (1, 20) closed to exact contact | accept | accepted, gap 0 |
| the tightest pair $10^{-60}$ past contact | refuse | refused, overlap |
| the box at the packing’s extent | accept | accepted, wall clearance 0 |
| the box $10^{-60}$ inside the extent | refuse | refused, outside |
| the last square replaced by the first | refuse | refused, overlap |
| square 6 pushed $10^{-60}$ through the left wall | refuse | refused, outside |
| square 1’s basis $10^{-60}$ off unit length | refuse | refused, not a unit square |

The batch’s own receipts were read: `receipts/sharp-controls-n072.json`, eleven rows of
six controls at contact and $10^{-30}$ past it on both maintained routes, all as
expected; and `receipts/exact-certification-n072.json.xz`, whose two full-certificate
mutants, a duplicated square and a square moved outside the box, both routes refuse.

## Option D: `T-532` Shrunk to First Contact

The measure is `devtools.contraction_margin`’s, which this review took from its
docstring and computed with its own program.
The predecessor’s squares keep their rotations while their centres scale by
$\lambda \le 1$ about the origin.
For a pair, $T = r_i(u) + r_j(u)$ is the same on all four edge normals:
$T = (1 + \lvert \cos\Delta \rvert + \lvert \sin\Delta \rvert)/2$, where $\Delta$ is the
angle between the squares, and the program asserts this pair by pair.
With $M = \max_u \lvert u \cdot d \rvert$ over the four normals, the scaled pair is
interior-disjoint exactly when $\lambda M \ge T$, so the packing first touches at
$\lambda^* = \max T/M$ over the pairs.
The contracted squares’ bounding box, moved to the corner, has side
$L' = \max(L_x, L_y)$, and the margin is $S_{532} - L'$.

- **`T-532`:** $\lambda^*$ is set by squares 2 and 14, with
  $1 - \lambda^* = 6.7624 \times 10^{-41}$; the next pairs are far behind, at
  $1.8 \times 10^{-16}$ (13 and 39) and $2.3 \times 10^{-15}$ (16 and 39). The
  contracted packing is accepted with squares 2 and 14 touching and refused at
  $\lambda^* - 10^{-60}$. The margin is an exact rational,
  $6.281245921993632 \times 10^{-40}$: the box’s own slack of $8.716 \times 10^{-41}$
  per axis and what the contraction takes off.
- **The gain:** $S_{532} - S = 368373008132315466855554773/10^{40}$, about
  $3.6837 \times 10^{-14}$, which is $5.8646 \times 10^{25}$ times the margin.
  $S$ is below $L'$, so `within_margin` is `false`, and under option D the side is a new
  result, not a restatement of `T-532`.
- **The certificate’s own margin** is $8.9996 \times 10^{-20}$, the regularizer’s
  dilation: a later re-certification of this packing would have to beat $S$ less that.
- **The project’s tool agrees:** `devtools.contraction_margin` gives the same
  $\lambda^*$, contracted side, margin and gain as exact rationals, and names the pair
  `[3, 15]` in house ids.
  Its rerun equals the retained `measure/contraction-n072.json` less `cpu_seconds` and
  the certificate’s label.

The 23 October ruling on sub-print re-certifications (think-fwa9) would read this side
as a restatement, since it lies less than one unit below `T-532` in the 12th place and
both round up to `8.999562863581`. Option D extends that ruling to every count and
compares sides, not prints, and `T-341`, $7.06 \times 10^{-19}$ below `T-330`, was
registered the same way (F8).

## The Packing Is `T-532`’s, Re-solved

- **Identity.** Over the box’s eight symmetries, nearest-centre matching by optimal
  assignment is best under the identity, with the index-identity assignment: total
  displacement 0.278, against 17.7 for the transpose, the next; 70 squares within 0.01
  and 71 within 0.1.
- **Moves:** 71 squares beyond $10^{-15}$, 5 beyond $10^{-12}$ to $10^{-6}$, 2 beyond
  $10^{-3}$ and $10^{-2}$, and 1 beyond $10^{-1}$. The largest is 0.2656313 (square 4,
  upright), then 0.01272 (square 38, upright), then $2.48 \times 10^{-5}$ (squares 1 and
  16, tilted $27.66°$) and $2.1 \times 10^{-5}$ (square 35).
- **Turns:** square 35, turned by $-0.000484°$ in `T-532`, has $t = 0$ here; 40 squares
  are upright and 32 tilted beyond a degree, against 39, the near-upright one and 32 in
  `T-532`. The 32 tilted squares turn by at most $1.98 \times 10^{-12}$ degrees.
- **Angles made to coincide.** `T-532`’s 32 tilted squares take 16 distinct angles; here
  they take 6, with $t$ exactly equal across each class: 17 squares at $27.66°$, 5 at
  $26.37°$, 3 each at $23.50°$ and $24.07°$, and 2 each at $29.19°$ and $29.59°$. Each
  class gathers angles that differed in `T-532` by at most $2.8 \times 10^{-13}$
  degrees.
- **The KKT point and the view.** The run’s KKT point has side
  $8.999562863580009959104190489868922256077$. It moves no square of `T-532` by more
  than $8.1 \times 10^{-14}$ (62 beyond $10^{-14}$) and turns none by more than
  $1.98 \times 10^{-12}$ degrees, and it already holds the six classes of angle.
  The certificate equals that point dilated by $1 + 10^{-20}$ about the origin, to
  $6.2 \times 10^{-36}$ in every centre and $4.4 \times 10^{-34}$ degrees in every
  angle, except at five squares the regularizer moved: 1 and 16 by
  $2.48 \times 10^{-5}$, 4 by 0.2656, 35 by $2.11 \times 10^{-5}$ and turned upright,
  and 38 by 0.01272. Its side is the dilated KKT side rounded up, by
  $2.8 \times 10^{-31}$.
- **The project’s tool agrees:** `devtools.measure_identity` reports one to one,
  symmetry 0, the same counts of moves, the largest turn $0.0004841°$ and 32 tilt angles
  shared within $10^{-4}$ degrees.
  Its rerun equals the retained `measure/identity-n072.json` less `cpu_seconds` and the
  certificate’s label.

**The first-order condition (decides nothing).** At a tolerance of $10^{-40}$ the
retained KKT point has 60 corner-on-wall contacts and 150 touching pairs, which give 263
corner-on-edge contacts: 323 active constraints in 217 variables (each square’s centre
and angle, and $S$). Square 35 has none, as the solve’s `free [35]` says.
Non-negative least squares picks 171 of the constraints, and a least-squares solve on
them at 80 digits leaves a stationarity residual of $4.6 \times 10^{-77}$ with every
multiplier positive, from $7.8 \times 10^{-4}$ to $0.289$. So the gradient of $S$ is a
positive combination of the active constraints’ gradients, the first-order condition the
run’s “KKT” names, for the problem in which each touching pair keeps the edge it touches
along. The retained point is a decimal approximation, not a packing: its least pair
separation is $-8.0 \times 10^{-70}$. The second-order statement, “strict modulo 15
exact flat motions”, was not checked.

## Novelty Against the Record

- **No earlier certificate states the side.** Every blob of both trees (42,132 distinct
  blobs, 2.1 GB, with `.gz` and `.xz` files decompressed) was searched for the side’s
  numerator, its decimal to 21 places and its 16- and 14-place ceilings.
  On `main` they occur only in the producing run’s own files (its README, report, view
  and selection record) and in the `result-requests.yaml` entry that queues the result
  for registration. Every other occurrence is new in the head, in the files this
  registration adds or edits.
- **No larger count implies it.** Every case record above 72, to 324 (253 records), was
  read: the least verified upper bound above 72 is 9, at 73, and none is at or below
  $S$. 73 and 74 hold 9, the grid, in both lanes; $s(m) = 9$ is in the register for 75
  to 80 (`T-424`; `T-184` and `T-298`; `T-067` and `T-081`; `T-064`; `T-086`; `T-084`);
  and for $m \ge 81$, $s(m) \ge \sqrt{m} \ge 9 > S$ by area.
  The register holds no upper-bound entry at 73 or 74, on either tree.
- **No smaller count moves.** Since $s(n) \le s(72)$, the side would lower any count
  below 72 whose verified upper bound lies above it.
  Every one of the 71 lies below $S$, 71’s at $8.944\ldots$; at 11, a named root, by its
  stated decimal.
- **At 72**, on `main`, `T-532` is the only upper-bound entry and both upper lanes hold
  its side; the head adds this registration and leaves both lanes at `T-532`’s side
  until the adoption of 28 December (F4).

## Trust Boundaries

- **This review’s Methods A and B** trust CPython 3.14.7’s `int` and `Fraction`, and
  this reviewer’s parsers: about 20 lines for this format, and a line parser of its own
  for the centre-basis YAML, with no YAML library.
  They are held by 13 self-tests, 12,000 random pair agreements and eight controls.
  They share no code with the producer, the maintained routes or the replay.
- **`packing-witness verify`** trusts CPython, `gmpy2` (the `gmp` backend) or
  `Fraction`, PyYAML, the JSON schema validator, `sqpack.verify`’s separating-axis test
  and `sqpack.witness`’s readers of corners and of centre and basis, as `T-532`’s review
  records its boundary; this review did not read that code.
- **`devtools.check_rational_witness_independent`** trusts CPython, `Fraction`, its own
  reading of a corners witness and its own pair and wall tests; its module statement
  says it shares no geometry or verification code with `sqpack.witness` or
  `sqpack.verify`.
- **The replay** trusts the batch declaration, the adapter that reads this format, and
  the two maintained routes; it is the code the producing run used to accept its view,
  so it reproduces the result with the producer’s code.
- **This review’s margin program** trusts CPython, `Fraction` and the specification it
  read in `devtools.contraction_margin`’s docstring; that tool trusts its own code and
  the same specification.
- **What any two share.** Every route shares CPython 3.14.7 and the certificate’s bytes.
  Methods A and B share this review’s parser and corner formula.
  The maintained routes on the corners copy depend on this review’s parser and corner
  formula, which the copy was written by; on the run’s view they do not, and that view
  equals the certificate exactly by this review’s comparison.
  `packing-witness verify` and the independent checker share their input file; whether
  the independent checker also reads it with PyYAML this review did not read its code to
  say, and this review’s read-back of the corners copy used PyYAML. The replay and
  `packing-witness verify` share `sqpack.witness`. This review’s margin program and
  `devtools.contraction_margin` share the specification, not code.
  This reviewer, the import lane and the producing run share a system family.
- **Confirmation wording:** the bound is independently re-implemented here, clean-room,
  by a Claude agent, a system family the producer also used; and it is reproduced with
  the producer’s code by the replay and the maintained routes.

## Findings

One minor finding and eleven notes; none is blocking.
F1 to F11 were written before the import lane’s review was read, and F12 comes from the
comparison with it. Paths are repository-relative, at the head.

- **F1 (minor, which review is the stage 4 review):** `significance.by` calls the import
  lane’s own review “the stage 4 review of 27 December 2026”
  (`packing/frontier/results.yaml` lines 71297–71300); `reviews` lists that review only
  (71343–71359); and `packing/frontier/n-072.md` lines 217–218 cite it, accurately as
  the import lane’s own, and no other.
  By its own reviewer line that review is the import lane itself, “not a separate blind
  lane” (71346–71349), while stage 4 asks for a blind `tbd-strong-max` review at maximum
  reasoning (`packing/campaign/result-import.md` lines 955–966). Nothing derived depends
  on it: the verified-lane check accepts a confirming review, and no rung or number
  moves. On acceptance, list this review in `reviews` beside the confirming one, as
  `T-341`’s is (`kind: adversarial`), have `significance.by` cite it, since it confirms
  S1, and say in `n-072.md` that the stage 4 review accepts the result.
- **F2 (note, the tilt bound):** “the 32 tilted squares keep their angles within 1e-4
  degrees” (`results.yaml` lines 71273–71274; the packet README, lines 47–48) is true,
  but the measured bound is $1.98 \times 10^{-12}$ degrees; $10^{-4}$ is the identity
  tool’s threshold. Stating the measured bound, or that the angles were made to coincide
  in six classes (F10), says more.
- **F3 (note, numbering):** “pair 3 and 15 binds” (packet README, line 41) uses house
  ids, counted from 1; `T-532`’s certificate and its review count from 0 and call them
  squares 2 and 14. Saying which avoids a reader’s off-by-one.
- **F4 (note, “until this result”):** the claim calls `T-532` “the case’s house best
  packing from 27 December 2026 until this result” (`results.yaml` lines 71256–71257),
  while `next_rung` (71337–71342) and `n-072.md` lines 223–224 say the case keeps
  `T-532` until the adoption of 28 December 2026. “Until the adoption of 28 December”
  would agree with both.
- **F5 (note, the novelty sentence):** the claim and the packet README name only the
  next count (`results.yaml` lines 71262–71264; README lines 49–51). The sentence holds
  because the record’s upper lanes are monotone; the check above covers every larger
  count and every smaller one directly, and a fuller sentence could say so.
- **F6 (note, retry rungs):** the case record says “whether its solve climbed a retry
  rung is not recorded” (`n-072.md` lines 173–174), while line 39 of the run’s
  `receipt.json` records `solve_rungs: []`, and its report records `rungs: []` and one
  attempt at rung `null`. The sentence is the generator’s by design for an item that
  records no solve (`packing/devtools/regularized_drawings.py` lines 79–84), as at
  `T-341`’s 127; the retained run could answer it (Q3).
- **F7 (note, a verifier the replay did not run):** the feasibility entry lists
  `V-check-half-angle-area` (`packing/frontier/evidence.yaml` lines 82174–82177), while
  the replay’s receipt records the routes `exact_verify` and `independent` only and the
  entry says the half-angle decision is the generator run’s (lines 82171–82172). The
  entry for `T-341` does the same (lines 68448–68479). Stage 4 lists the programs the
  replay runs (`result-import.md` lines 904–907); whether a generator-side decision
  belongs there is Q4.
- **F8 (note, option D and the print):** under think-fwa9 alone this side would be a
  sub-print restatement (`result-import.md` lines 551–556), and the intake ledger’s
  refinement rule keeps a refinement out when “it restates the report below the print”
  (lines 493–496). Option D governs and compares sides (lines 498–507), and `T-341` is
  the precedent; the case record’s interval at 12 places (`n-072.md` line 312) is the
  same before and after the adoption.
- **F9 (note, stated and checked in part):** the KKT local minimum and “strict modulo 15
  exact flat motions” (`results.yaml` lines 71267–71269) are the run’s statements.
  The first-order condition holds numerically at the retained point; the second-order
  statement and the solver’s `certified` gate were not checked.
  Neither the bound nor its novelty rests on them.
- **F10 (note, what the regularizer changed):** the certificate is not the KKT point but
  the regularizer’s view of it: dilated by $1 + 10^{-20}$, with five squares moved (two
  beyond $10^{-3}$, both upright) and square 35 turned upright.
  The register’s `identity` (`results.yaml` lines 71314–71320) records the moves and the
  turn. That the re-solve brings the tilted squares’ 16 angles to 6, exactly equal in the
  view, is not stated anywhere in the record, and is the plainest sign that it is
  `T-532`’s packing made regular.
- **F11 (note, authoring diversity):** this review, the import lane and the producing
  run ran on Claude, and Bailey’s issue says Claude did `T-532`’s search.
  The clean room rules out the producer’s implementation and its reading of the
  specification, not a misreading the system family shares; under the ladder that is
  stated after the level
  ([epistemics.md](../../../epistemics.md#the-independence-ladder)).
- **F12 (note, from the comparison: whose statement the KKT minimum is):** the claim
  says the run solved `T-532`’s witness “to a certified KKT local minimum, strict modulo
  15 exact flat motions” (`results.yaml` lines 71267–71268), with nothing to say that it
  is the run’s report speaking.
  The feasibility entry “leaves contact-system minimality and optimality open”
  (`evidence.yaml` lines 82185–82187), and the import lane’s review says the result
  “claims no local minimality”.
  A clause such as “as the run’s report records it, not replayed” would agree with both,
  and with F9.

## Significance

The draft scores S1 (`results.yaml` lines 71286–71295), and this review confirms it.
The result is `T-532`’s arrangement re-solved to its local optimum, inside its 12-place
print, like `T-341`, $7.06 \times 10^{-19}$ below `T-330`, which is S1. The ratio of
$5.86 \times 10^{25}$ to `T-532`’s margin measures how little padding `T-532` carries,
not how much this improves on it, so it is not the measure that took #1020 to S2. No new
arrangement, technique, lower bound or optimum.

## Open Questions for the Owner

This review decides none of these.

1. **This review in the record.** Whether it is listed in `reviews` as `adversarial`, as
   `T-341`’s source-only review is, and cited by `significance.by` and `n-072.md` (F1).
2. **An independent evidence entry.** Whether this review’s verifier is registered, with
   an evidence entry of `independent-implementation` and full coverage, so that the
   bound reads independently re-implemented, clean-room, by a Claude agent, beside the
   replay’s reproduction with the producer’s code.
3. **Retry rungs.** Whether the generator should read a retained run’s receipt where the
   register item records no solve, here and at `T-341`’s 127 (F6).
4. **Verifiers the replay did not run.** Whether a feasibility entry lists a decision
   the generator made and the replay did not, here and at `T-341` (F7).
5. **A method entry’s name.** This registration cites
   `E-squares-project-axis-regularizer-method` (`evidence.yaml` line 68528) for Evan
   Daniel’s regularizer at pin `675a5ea`; the entry predates it and `T-341` and `T-342`
   cite it too. Whether “axis” is meant.

## What Was Not Checked

- Evan Daniel’s solver and regularizer (`evand/square-packing` at `675a5ea`) were not
  read or run; the solve’s `certified` gate and its second-order statement are as the
  run’s report states them.
  The checker the certificate’s comment names, `search/exact/verify_cert.py`, was not
  run.
- The drawings at 72 that are not results, the grid-slack view and the same-side view,
  were not reviewed.
- `T-532` was taken as registered and reviewed; only its certificate was decided again
  here, for the margin.
- The adoption of 28 December (`select_houses.PENDING_ADOPTION`) was not exercised.
- The lower lanes at 72 were not compared with $S$ beyond noting that $S$ lies above
  `8.83300629`.
- The comparison is with `main` at `0405d388ba` and the head at `0393a10929`; later
  commits are not covered.

## What I Ran

Everything ran under CPython 3.14.7 (`packing/.venv/bin/python -I`); the project’s
modules ran through `s4n72_runmod.py`, which puts the packing root on the path under
`-I`. `s4n72_run_all.sh` runs every step from scratch, in 2 min 14 s of wall time and 2
min 10 s of CPU on its last run.
The lane used about 10 CPU-minutes in all, with development runs.

| Program or step | Output | Time |
| --- | --- | ---: |
| `s4n72_verify.py selftest` | 13 of 13 cases; 12,000 of 12,000 pair agreements | 4 s |
| `s4n72_verify.py verify`, on the certificate, the view, `T-532`’s certificate and the house witness | all four accepted, as in the table above | 6 s |
| `s4n72_verify.py controls` | 8 of 8 as planned | 11 s |
| `s4n72_margin.py` | margin $6.281245921993632 \times 10^{-40}$; `within_margin: false` | 12 s |
| `s4n72_identity.py` | identity best, one to one; certificate equals the view, `T-532` equals the house witness | 1 s |
| `s4n72_kkt.py` | first-order condition at the KKT point: residual $4.6 \times 10^{-77}$, multipliers positive | 38 s |
| `s4n72_novelty.py` | the side on `main` only in the producing run’s files; no count implies it or is moved | 43 s |
| `s4n72_project.sh`: `packing-witness verify` (both backends, two encodings), `check_rational_witness_independent`, the replay, `contraction_margin`, `measure_identity` | all accept; the measurements agree with this review’s | 21 s |
| `s4n72_receipts.py` | the reruns equal the retained receipts less `cpu_seconds` and the label | under 1 s |

## Comparison With the Import Lane’s Confirming Review

Read after this document, F1 to F11 included, was written and frozen by digest (SHA-256
`7630f5253333457febebd5a7d7af55fe5df58f9582de2f15f8e0c9851e90cdeb` at
2026-12-27T18:19:04Z): the import lane’s
[confirming review](review-2026-12-27-squares-project-regularized-n72.md), 111 lines,
and nothing else of it.
Written after it: this section, F12 and the counts of findings, with the summary’s
bullets that name them; and, from a last read of this document, the summary’s wording on
option D and on F1, one sentence of F1 (that `n-072.md` names the confirming review
accurately), two of the trust boundaries (what this review did not read of the
maintained routes), the wording of F6 and the timings of the last run.
None changes a number or a verdict; `frozen/review-before-comparison.md` beside the
programs is the frozen text.
It ran the maintained tools and wrote no program; this review wrote its own and ran the
maintained tools after them.

**Where they agree, which is every number:** the side, as the same rational; 2,556
pairs; the least wall clearance $1/(2 \cdot 10^{20})$ and a least pair gap of about
$1.0 \times 10^{-20}$; the two full-certificate mutants and the eleven sharp-control
rows as the receipts record them; `T-532`’s margin $6.281246 \times 10^{-40}$ and its
binding pair; the gain $368373008132315466855554773/10^{40}$, about
$5.86 \times 10^{25}$ times the margin, with `within_margin` false; the identity, one to
one, with 5 squares beyond $10^{-9}$, 2 beyond $10^{-3}$, 1 beyond $10^{-1}$ and a
largest move of 0.2656; the near-upright square made axis-aligned; that the bound is new
against 73 and that no earlier certificate states the side; the credit; and S1. Both
reviews read the replay as reproduced with the producer’s code, and the half-angle
decision as the generator run’s, not the replay’s; this review’s F7 asks only whether
the entry should list it.
Its N1, that the run’s report measures identity for the same-side view and the
registration measured the solved view itself, holds here too: this review’s identity
program measured the registered certificate directly.

**What this review adds:** a clean-room exact decision of the bound by two methods and
eight controls at $10^{-60}$; the margin and the identity computed again by programs of
its own, which agree exactly with the maintained tools; the certificate held to the KKT
point and the tilt angles shown to coincide in six classes; a first-order check of the
KKT point; and the novelty check at every count above and below 72 and over every blob
of both trees, where the confirming review checks 73 and the files that state the
rational.

**Points of wording, none a disagreement about the packing:**

1. **Which review is the stage 4 review.** The confirming review’s N3 says it is not
   blind and that a separate lane “would replace or confirm this record”; the register’s
   `significance.by` and `n-072.md` cite it as the stage 4 review all the same.
   That is F1 here, and N3 is its own account of the same point.
2. **“Within $10^{-4}$ degrees”** (its Identity and Credit section) repeats the claim’s
   bound; the measured bound is $1.98 \times 10^{-12}$ degrees (F2).
3. **“Pair 3 and 15 binding”** (its Option D section) uses house ids where `T-532`’s
   review, which it cites, counts from 0 (F3).
4. **“It claims no local minimality”** (its Claim section) is right of the bound, and
   sits beside a register claim that states the KKT minimum unattributed (F12).
5. **“Both in Python’s `Fraction`”** (its From the Certificate section) is right of
   `packing-witness verify`’s default backend; it also has a `gmp` one, and this review
   ran both, with the same result.

Its N2, that a later certificate of the same minimum with less padding would lie within
this certificate’s own margin, is this review’s remark on the certificate’s own margin
of $8.9996 \times 10^{-20}$. Neither review found anything blocking.

## Relation to the Import

The review keeps its programs, README and receipts in the batch packet’s
`stage4-review/` and none of the source’s files, which the packets already retain.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the copies its programs write (the corners copy and the decompressed view) are not kept;
`s4n72_corners.py` and `s4n72_project.sh` rebuild them, and the receipts give their
SHA-256. On acceptance this review is cited by this registration’s `reviews` and
`significance.by` and by `n-072.md` (F1), and the case record keeps `T-532` in its upper
lanes until the adoption of 28 December 2026.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
