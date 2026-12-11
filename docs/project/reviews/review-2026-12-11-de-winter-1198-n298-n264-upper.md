# Joost de Winter’s Packings of 298 and 264 Unit Squares, $s(298) \le 17.776880389306$ and $s(264) \le 16.770288527716$ (#1198): Stage 4 Mathematical Review

**Date:** 2026-12-11 UTC. **Subject:** the claims of issue
[#1198](https://github.com/jlevy/squares/issues/1198) (“Lowered upper bounds for n = 298
and n = 264”, filed 2026-12-11T06:22:44Z by the account `JoostdeWinter641`, credit name
Joost de Winter), with certificates in the folders `n298` and `n264` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7)
at commit `62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7`:

- 298 unit squares fit in a square of side `17.776880389306`, rounded up at 12 places
  from an exact rational side;
- 264 unit squares fit in a square of side `16.770288527716`, rounded up likewise;
- each packing is given twice, as centres with unit edge directions and as corners, and
  three checks accept it;
- neither arrangement is in the register, and both descend from the 299-square packing
  T-333.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `n298/n298_exact.json` | 188,388 | `f8702cee57fc9ada7a8d2e2fd0d711dd85ffe5c2896639de992ed7bd6370d39f` |
| `n298/n298_witness.yaml` | 737,399 | `7b17528e7659474d32466357091ea56bce87c943570c58884518e76893ef53d1` |
| `n264/n264_exact.json` | 190,248 | `aa5e53fd6aead7c101b395070dcd41c4683f13f2a82806290bb2a8189fb79db8` |
| `n264/n264_witness.yaml` | 746,249 | `cdd0f1b330fcc8ca8cf69f9de23849be0792e25bbe8ff3650b55f52fc085aa78` |
| `n298/verify_exact.py`, `n264/verify_exact.py` (identical) | 2,631 | `76119299b04f801fa39123a74d0e9c3e28d1f90fb0a55339abc6374c2514d189` |
| `n298/check_area.py`, `n264/check_area.py` (identical) | 3,541 | `fc123d58a710229eb6f0c57014e1140e6820eeb04316d8b62f56890e78c1d81f` |
| `LICENSE` | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |

**Reviewed at:** `main` at `c5a746ac0d`, and the pin above.

**Reviewer:** Claude (Anthropic), an AI reviewer run as the blind Stage 4 mathematical
and computational review lane `r1198`, model tier “fable”; the reasoning setting was not
reported to the lane.
The import bead is `think-79k7`. The issue says the search, the optimization, the
high-precision solution and the certificates were produced with Claude Opus 5.5
(Anthropic) under Joost de Winter’s direction, so the producer’s tools and this reviewer
are of one system family (finding F8). The lane froze its plan and controls before it
fetched the source, then its clean-room programs, then its findings, before it opened
`verify_exact.py`, `check_area.py` or any README of the source; the digests and the
order are in
[`packing/resources/web/de-winter-1198-review-2026-12-11/`](../../../packing/resources/web/de-winter-1198-review-2026-12-11/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict on the two bounds: accepted.
Both certificates prove what the issue says, in both of their forms, and no finding is
blocking, major or minor.**

| Squares | Exact side, first 30 decimals | Pairs, all apart | Touching pairs | Wall contacts | Least pair margin | Verdict |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 298: 194 axis-parallel, 104 turned | `17.776880389305221167171862238295` | 44,253 | 0 | 58 | $10^{-60} - 1.3 \times 10^{-70}$ (112, 168) | accept |
| 264: 164 axis-parallel, 100 turned | `16.770288527715173136239141558891` | 34,716 | 0 | 52 | $10^{-60} - 9.8 \times 10^{-71}$ (12, 44) | accept |

Squares are numbered from 1 in the order of your files.

- **Clean-room exact decision.** A standard-library program of this review, written and
  frozen before any of your programs was read, decided each of your four files on its
  own in `fractions.Fraction`: every square exactly unit, every corner in the box, and
  every one of the $n(n-1)/2$ pairs by two methods that share only the corners,
  separating edge normals and exact clipping.
  No distance filter decided a pair.
- **Both forms are one packing.** `nXXX_exact.json` and `nXXX_witness.yaml` state the
  same side and the same squares in the same order, as exact sets of four corners.
- **The decimals.** `17.776880389306` and `16.770288527716` are the ceilings of your
  exact sides at 12 places, $7.788 \times 10^{-13}$ and $8.269 \times 10^{-13}$ above
  them.
- **Controls.** 90 control records for each count: 66 that had to be accepted or refused
  were, as stated beforehand, and 24 were probes.
  A square moved $10^{-30}$ past contact, a side one denominator unit lower, a
  duplicated or removed square and a square $10^{-30}$ too large or too small are all
  refused.
- **Your checkers reproduce.** `verify_exact.py` and `check_area.py` print `OK` with 726
  and 653 close pairs here, and the project’s `packing-witness verify` passes both
  witness files with a least gap equal, as a rational, to this review’s.
- **Against the register.** Both are new arrangements: no symmetry of the box pairs
  either with a packing the register holds at its count.
  The sides are $1.294204 \times 10^{-3}$ and $1.879775 \times 10^{-3}$ below the
  verified sides.
- **Lineage.** The resemblance to the 299-square packing T-333 is visible in the
  coordinates of both.

Eight findings, all notes.
Two of them are for you: what “close pairs” counts (F3), and the sentence that your two
scripts share no code (F4). There are three [questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own clean-room programs in exact arithmetic.
*Replayed only* means the source’s program, or the project’s own program that the source
also ran, was run here and printed what the issue says.
*Read only* means the statement was read and nothing was run.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| 298 unit squares in a square of the exact side of `n298_exact.json` | decided | true |
| 264 unit squares in a square of the exact side of `n264_exact.json` | decided | true |
| The two decimals are the sides rounded up at 12 places | decided | true |
| The witness files are the same packings | decided | true, exactly |
| `verify_exact.py`: OK, 726 and 653 close pairs | replayed only | reproduced; the two counts also re-derived here (F3) |
| `check_area.py`: OK, the same pairs | replayed only | reproduced |
| `packing-witness verify --rational-backend gmp`: VERIFIED, 44,253 and 34,716 pairs | replayed only, with the project’s program | reproduced at `c5a746ac0d` on Python 3.14.7 |
| “The two scripts share no code” | read, with both programs | not literally: see F4 |
| The gains over the record, 0.001294 and 0.00188 | decided | $1.294204 \times 10^{-3}$ and $1.879775 \times 10^{-3}$ |
| The record values at `3fb65d1` | read on `main` | as stated |
| The arrangements are not in the register | measured | no registered packing pairs with either (F5) |
| 298 descends from T-333; 264 is the same design one size smaller | measured in part | resemblance measured (F6); how they were built is read only |
| The register’s packings at 298 and 264 were not used | read only | not measurable |
| T-333 was built from public Kaggle packings in Asterios Panoras’s compilation | read only | as the record already states for T-333 |
| The Kaggle values of Cats and boxes and bbarclay6 | read only | no coordinates; the differences quoted hold for the sides decided here |
| Linear programs, random restarts, no first-order improvement | not attempted |  |
| 3,171 and 2,419 contact equations solved at 340 digits; sides less than $2 \times 10^{-59}$ above | not attempted | the certificates’ own contraction margins are $1.678 \times 10^{-59}$ and $1.577 \times 10^{-59}$ (F2) |
| Local or global optimality | not claimed, not attempted |  |

## Scope

**Read before the plan was frozen.** The lane’s brief; issue #1198; on `main`, the
[review of #1127 Part 2](review-2026-12-06-de-winter-1127-n264.md) in full and the
packet of the [review of #1194](review-2026-12-11-evand-1194-n209-exact.md) for shape;
stage 4 of `result-import.md`; the frontmatter of `packing/frontier/n-298.md` and
`n-264.md`; the first lines of three registered witnesses, for their format.
The review of #1127 concerns T-355, another packing at 264; nothing of the source
repository had been fetched.

**Read between the plan and the checker freeze.** The four data files, as data, and the
file list of the two folders.
One line of each witness file, `limitations`, says what `verify_exact.py` checks.
The description of import bead `think-79k7`, which gives the pin, the four digests,
“MIT” and the two commit times.

**Read after the findings freeze.** `verify_exact.py`, `check_area.py`, both
`README.md`, both `REGISTRATION.md`, both `SHA256SUMS`, the root `LICENSE` and the
licence line of the root README.

**Never read or run.** The two `*_solution_250_digits.txt` and the four figures.
No program that produced the packings is in the folders.

## Custody and Licences

- The source was read from a `git clone --no-checkout`; files were written out with
  `git cat-file` into directories of their own, and nothing ran from inside the clone.
- Each folder’s `SHA256SUMS` lists nine files, and all nine digests match the bytes at
  the pin.
- The root `LICENSE` is MIT, copyright 2026 Joost de Winter, byte-identical to the copy
  this repository retains in `de-winter-upper-bounds-227-229-260-2026-10-17`, and the
  root README says all files are released under it.
  Neither folder states another licence for its data.
  The earlier 264 certificate of #1127 carried CC BY-SA 4.0 for its data; this one does
  not say so, and it is a different packing.
- The source says the packings descend from T-333, whose own source says it took slices
  of public Kaggle packings in Asterios Panoras’s compilation; no file of those is in
  the repository.
- The review packet retains no file of the source: digests, this review’s programs and
  their receipts only.

## The Claim, Re-Derived

Each row of `nXXX_exact.json` is `[x, y, c, s]`: the closed square
$\{(x, y) + a\,(c, s) + b\,(-s, c) : \lvert a \rvert, \lvert b \rvert \le 1/2\}$. Each
entry of `nXXX_witness.yaml` is four corners.
The container is $[0, S]^2$ with $S$ the file’s `side`. The bound $s(n) \le S$ follows
from six hypotheses:

- **H1.** The file read is the file at the pin.
- **H2.** It parses strictly, with exactly $n$ squares, $n$ the count claimed, and
  $S > 0$.
- **H3.** Every square is a unit square: $c^2 + s^2 = 1$ exactly; in corner form,
  $p_0 + p_2 = p_1 + p_3$, $(p_1 - p_0) \cdot (p_3 - p_0) = 0$ and both edges of squared
  length 1.
- **H4.** Every corner lies in $[0, S]^2$.
- **H5.** Every pair of squares has disjoint interiors.
- **H6.** $S \le D$ for the decimal $D$ of the issue.

For H5, two convex polygons with interiors have disjoint interiors exactly when some
edge normal of one of them separates them weakly: with $g_a$ the gap between their
projections on the normal $a$, the pair is disjoint when some $g_a \ge 0$ and overlaps
when every $g_a < 0$. Independently, the intersection of the two closed squares is a
convex polygon, and the interiors are disjoint exactly when its area is 0.

Optimality is not claimed.

## What This Review Decided With Its Own Programs

**Method A.** For every pair, the gap on each of the four edge normals from the exact
corners; the pair margin is the largest gap, a distance since the normals are unit.

**Method B.** A pair whose axis-parallel bounding boxes have disjoint interiors is
disjoint; every other pair is clipped by Sutherland–Hodgman and twice its shoelace area
must be exactly 0.

| Check | 298 | 264 |
| --- | --- | --- |
| H1: digests | as in the table above | as in the table above |
| H2: squares declared, listed, expected | 298, 298, 298 | 264, 264, 264 |
| H3: exact unit squares | 298 of 298, in both forms | 264 of 264, in both forms |
| H4: wall slacks negative, zero, positive | 0, 58, 1,134 | 0, 52, 1,004 |
| H5, method A: strict, touching, overlapping | 44,253, 0, 0 | 34,716, 0, 0 |
| H5, method B: separated by boxes, clipped to area 0, positive area | 43,965, 288, 0 | 34,436, 280, 0 |
| Disagreements between A and B | 0 | 0 |
| H6: $D - S$ | $7.788 \times 10^{-13}$ | $8.269 \times 10^{-13}$ |
| JSON form against YAML form | same side, same squares, same order | same side, same squares, same order |

Every number in the table is the same for the JSON form and the YAML form.
The verdict of the frozen checker is `VALID` for all four files.

**The sides** are rationals whose decimal expansions terminate at 130 places:

- $S_{298} = 17.776880389305221167171862238295291506906866526133633455014358\ldots$;
- $S_{264} = 16.770288527715173136239141558891769240251732113693842252434791\ldots$.

**The shape of the certificates.**

- **Walls.** 58 and 52 wall slacks are exactly zero, on all four walls (16, 14, 15 and
  13 on the left, right, bottom and top at 298; 12, 15, 13 and 12 at 264). The largest
  corner coordinate equals $S$. The least positive wall slack is $1.727 \times 10^{-61}$
  and $1.471 \times 10^{-61}$.
- **Pairs.** No pair touches.
  731 and 614 pairs have a margin below $10^{-9}$, and each of those is below
  $10^{-50}$; 793 and 645 are below $10^{-3}$.
- **Angles.** The turned squares fall into 25 and 22 distinct directions modulo a
  quarter turn, most of them near $26.6^\circ$ and $63.4^\circ$; three squares at 298
  are turned by $0.75^\circ$.
- **Largest denominator** of a corner coordinate: 271 digits.

## Controls

The plan stated each control and its expected outcome before the source was fetched
(`programs/controls-plan.json`). The self-tests ran before the checker freeze: 62 of 62,
on hand-built packings with known counts, 2,000 random pairs on which the two methods
must agree, 200 pairs built to touch exactly and then moved $10^{-40}$ in and out,
shapes that are not unit squares, and malformed inputs for both readers.

On the subject, each control ran on both forms of both counts, with the same outcome on
both forms.

| Control | What was changed | Outcome at 298 and at 264 |
| --- | --- | --- |
| K1 | One square of the pair of least margin, and of a pair from the middle of the near contacts, moved $10^{-30}$ past contact | Refused by both methods, naming the pair, margin $-10^{-30}$ |
| K1 | The same squares moved exactly to contact | Accepted, the pair now touching |
| K1b (probe) | The first, middle and last square moved $10^{-6}$ in each of four directions | At 298, square 150 can move both ways along $x$ and the other ten moves are refused; at 264 all twelve are refused |
| K2 | Side lowered to the extent less $10^{-30}$, and by $10^{-9}$ | Refused by 31 and 27 wall conditions |
| K2 | Side lowered to the extent | Accepted: it is the side |
| K2 (probe) | Side lowered by one unit of its denominator, $2 \times 10^{-130}$ and $4 \times 10^{-130}$ | Refused by 27 wall conditions |
| K2 | Side raised to the issue’s decimal | Accepted |
| K2 | Centres and side contracted by this lane’s $\lambda^* - 10^{-30}$ | Refused by walls and pairs |
| K3 | Last square replaced by a copy of the first | Refused, margin $-1$ |
| K3 | Last square removed, with the declared count kept or lowered; first square appended | Refused by the count; the appended copy also by overlap |
| K4 | First, first turned and last square enlarged by a factor $1 + 10^{-30}$ | Refused as not unit, and by overlap |
| K4 | The same squares reduced by a factor $1 - 10^{-30}$ | Refused as not unit; the geometry as given is feasible, so the shape check alone catches it |
| K4 | One corner of each moved by $10^{-30}$ (corner form) | Refused as not a parallelogram |
| K5 | Three turned squares mirrored in place | Refused, each with named pairs |
| K5 | A turned square given by its quarter-turned direction or corner listing | Accepted, identical counts |
| K6 | The packing reflected, half-turned, transposed, and listed in reverse | Accepted, identical counts and least margin |
| K7 | One centre of the JSON form moved $10^{-30}$; two squares exchanged; the side changed by one unit | Reported as one differing square; the same squares in another order; differing sides |
| K8 | The decimal lowered by $10^{-12}$ | Below the side |

No control came out other than as stated.

## The Source’s Checkers, Read and Replayed

Read after the findings were frozen.
Both folders hold the same two programs, byte for byte.

**`verify_exact.py`** reads `[x, y, c, s]` rows as `Fraction`, requires $c^2 + s^2 = 1$
and every corner in $[0, S]^2$, skips a pair whose centres are at least $\sqrt 2$ apart
(compared as $d^2 \ge 2$ in rationals), and requires every other pair to be separated on
one of the four edge directions.
The skip is sound: an open unit square lies in the open disc of radius $\sqrt 2 / 2$
about its centre, and two such discs with centres at least $\sqrt 2$ apart are disjoint.
The separation test is the weak one, so touching is allowed, as it should be.

**`check_area.py`** builds the same corners, requires area 1 and containment, sweeps the
squares in order of $x$ with the same skip, clips one square of each remaining pair
against the other and requires an area of exactly 0. It is a second method for the pair
test.

Neither program reads the witness file, and neither holds the count to an expected
value: each requires the number of rows to equal the file’s own `n` and prints it.

**Replayed only.** With `env -i`, `-I` and `-B`, from an empty directory, on CPython
3.14.7, each program written out of the pinned commit:

```text
OK: 298 unit squares, pairwise interior-disjoint (726 close pairs tested), inside a square of side
    17.7768803893052211671718622382952915069068... (exact rational in the file)
OK: 298 unit squares inside a square of side 17.776880389305219; 726 close pairs, every intersection has area exactly 0
OK: 264 unit squares, pairwise interior-disjoint (653 close pairs tested), inside a square of side
    16.7702885277151731362391415588917692402517... (exact rational in the file)
OK: 264 unit squares inside a square of side 16.770288527715174; 653 close pairs, every intersection has area exactly 0
```

Each run took about a second.

**The project’s verifier**, `packing-witness verify --rational-backend gmp`, is the
third check of the issue and this repository’s own program, so running it here is a
replay and not an independent check.
At `c5a746ac0d` it reports `verification_passed: true` for both witness files, 44,253
and 34,716 pairs tested, a containment clearance of 0, and a `minimum_best_pair_gap`
that equals this review’s least margin as a rational, at both counts.

## Against the Register

Facts for the import; this review changes no record and decides nothing about one.

|  | 298 | 264 |
| --- | --- | --- |
| Reported upper bound on `main` | `17.77817459305202`, Kingbird’s catalogue, $10 + \tfrac{11}{2}\sqrt 2$ | `16.7721683022601861`, T-355 |
| Verified upper bound on `main` | `17.77817459305203`, exactly $4444543648263005692146767432271 / (25 \times 10^{28})$, T-101 and T-155 | `16.7721683022601861`, exactly T-355’s side |
| House packing | Kingbird’s, certified by Evan Daniel | Tomáš Kodaj’s, refined by JoeGun, Doğa Özden and Joost de Winter |
| Verified side less the claimed side, exact rationals | $1.29420374680 \times 10^{-3}$ | $1.87977454501 \times 10^{-3}$ |
| Registered certificate’s contraction margin | $1.778 \times 10^{-19}$ (T-101) | $1.677 \times 10^{-57}$ (T-355) |
| Gain over that margin; `within_margin` | $7.3 \times 10^{15}$; false | $1.1 \times 10^{54}$; false |
| The new certificate’s own contraction margin | $1.678 \times 10^{-59}$, binding pair (112, 168) | $1.577 \times 10^{-59}$, binding pair (12, 44) |

The values the issue quotes from `main` at `3fb65d1` are the ones that commit holds.
The margins are `devtools.contraction_margin`’s, with both maintained exact routes
accepting each certificate as given and at first contact; the tool is this repository’s
and shares no code with this review’s checker.

**Arrangement, by the maintained tool.** `devtools.measure_identity` finds no symmetry
of the box that pairs nearest centres one to one between the 298 packing and T-101, or
between the 264 packing and any of T-355, T-346, T-343, T-308 and T-370. The optimal
assignment moves 202 of 298 squares beyond a tenth against T-101, and 95, 100, 95, 93
and 109 of 264 against those five; the largest moves are between 1.04 and 1.20.

**Arrangement, by this review’s own measurement.** In binary64, each packing was placed
against another under the eight symmetries of the box and four corner alignments, and
every square given its nearest centre.

| Packing | Against | Squares with a square within 0.1 | Turned squares with one within 0.1 and within $1^\circ$ in angle | One to one |
| --- | --- | ---: | ---: | --- |
| 298 | T-101 (298) | 94 of 298 | 1 of 104 | no |
| 264 | T-355 (264) | 170 of 264 | 19 of 100 | no |
| 264 | T-370 (264) | 156 of 264 | 2 of 100 | no |
| 298 | T-333 (299) | 260 of 298 | 75 of 104 | no |
| 264 | T-333 (299) | 237 of 264 | 65 of 100 | yes |
| 264 | the 298 of this issue | 161 of 264 | 11 of 100 | no |

The squares that agree with T-101, T-355 and T-370 are axis-parallel blocks, which any
two packings at a count share; the turned squares do not agree.
So both are new arrangements against the register, and neither is a refinement of the
registered packing at its count.

**Lineage, measured and read.** The 298 packing resembles T-333 under a three-quarter
turn: 260 squares within a tenth, 83 within $10^{-9}$, and 75 of its 104 turned squares
within a tenth and a degree.
The 264 packing resembles T-333 under a reflection, anchored in one corner, to much the
same degree. It resembles the final 298 packing less under the 32 placements tried; the
source’s README says it started from an earlier stage of the 298 packing, one half
placed in a smaller container and mirrored in the diagonal.
Both packings are close to their own mirror image in one diagonal and not equal to it:
286 of 298 and 256 of 264 squares have a mirror partner within a tenth, 127 and 91
within $10^{-9}$. That T-333 came from named Kaggle packings, and that the register’s
packings at 298 and 264 were not used, is the author’s statement; a measurement can show
resemblance and cannot show what was used.

## Trust Boundaries

- **This review’s checker** trusts CPython’s integer and `Fraction` arithmetic, its JSON
  reader for the JSON form, and its own line reader for the YAML form.
  Methods A and B share the corners and nothing else.
- **With the source.** No code.
  The checker was frozen before the source’s programs were read; it shares with them the
  language, `fractions.Fraction`, and the two textbook methods.
- **With this repository.** No code.
  `packing-witness`, `devtools.contraction_margin` and `devtools.measure_identity` ran
  afterwards as cross-checks and for the register’s measurements.
- **The source’s two scripts** share their reader, their corner construction and the
  $\sqrt 2$ skip, as duplicated lines; they differ in the pair test (F4).
- **System family.** The producer’s tools and this reviewer are both Claude (F8).

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): exact unit squares, exact wall contacts, and a side equal to the extent.**
Every direction satisfies $c^2 + s^2 = 1$ as an identity and every corner quadruple is
an exact unit square, so no rounding of a direction enters the bound.
58 and 52 wall slacks are exactly zero and the side is the largest corner coordinate:
one unit of its denominator less is refused.

**F2 (note): no pair touches; the near contacts are held open by about $10^{-60}$.** The
least margin is just under $10^{-60}$ and 731 and 614 pairs lie below $10^{-50}$. The
certificates’ own contraction margins, $1.678 \times 10^{-59}$ and
$1.577 \times 10^{-59}$, are the figures the source’s READMEs give for the distance of
the rational side above the 340-digit solution (`1.68e-59`, `1.58e-59`). That the
high-precision solution exists and is a local optimum was not examined.

**F3 (note): “close pairs” means centres closer than $\sqrt 2$.** The issue’s 726 and
653 are the pairs the two scripts do not skip, and this review counts the same 726 and
653 from its own reading (`verify_exact.py`, lines 56 to 60; `check_area.py`, lines 77
to 83). They are not the near contacts: 175 and 100 pairs with a margin below $10^{-3}$,
neighbours corner to corner in the axis-parallel blocks, have centres at least $\sqrt 2$
apart and are skipped, correctly.

**F4 (note): the two scripts are two pair tests, not two programs with no code in
common.** The issue says “The two scripts share no code.”
Neither imports the other, but `require`, the corner construction (`corners` in
`verify_exact.py`, line 25; `polygon` in `check_area.py`, line 23), the reading of the
file and the $\sqrt 2$ skip are the same lines in both.
An error in any of those would be common to both.
This review found none: its own corners, built otherwise, give the same decision on
every pair.

**F5 (note): both packings are new arrangements against the register.** No registered
packing at 298 or 264 pairs with them, and the sides lie $1.29 \times 10^{-3}$ and
$1.88 \times 10^{-3}$ below the verified ones, far beyond any contraction margin.

**F6 (note): the descent from T-333 is visible; the construction is read.** See
[Against the Register](#against-the-register).

**F7 (note, for the owner): the filing account is not the account of the earlier
issues.** #1198 was filed by `JoostdeWinter641` (id 142662415). Issues #1042, #1060,
#1127, #1177 and #1185 were filed by `JoostdeWinter` (id 31475448), which owns the
source repository. The two commits that add the folders, `76994f4b` and `62fed1f2`, name
`Joost de Winter <31475448+JoostdeWinter@users.noreply.github.com>` as author and
committer, a field that whoever pushes sets freely, and are dated 3 minutes 31 seconds
and 2 minutes 18 seconds before the issue.
A push to that repository needs its owner’s rights; this review could not read who
pushed.

**F8 (note): one system family on both sides.** The issue and both READMEs say the
search, the certificates, the repository files and the checks were produced with Claude
Opus 5.5 (Anthropic).
This reviewer is a Claude agent.
What separates the two is the order of work, kept in the packet, and code that shares
nothing with the source’s.

## Things That Did Not Go to Plan

- **K1 ran on two pairs for each form, not three.** The plan names the first exactly
  touching pair, and no pair touches exactly.
- **This lane’s own $\lambda^*$ is 1 and says nothing.** The frozen checker contracts
  the centres about the origin together with the box, so a square on the left or bottom
  wall binds at once. The maintained tool contracts the pairs and boxes the result, which
  is the measurement the owner’s rule names, and its figures are reported.
  The plan called this lane’s figure a check on the tool; it is not one.
- **Two K4 targets coincide at 298**, where the first square is also the first turned
  square.
- **T-370’s certificate was read from an unpacked copy** outside the repository, since
  its packet is not one that `packet:NAME` reads; the receipt records the digest.
- **The findings were frozen as a commit message.** This session’s file-writing tool
  refused a separate findings file, so the text is in the message of commit `033d45c8e0`
  and the receipts’ digests are in the packet.
- **A count of this lane’s did not match the issue’s until the source was read** (F3):
  731 and 614 near contacts against 726 and 653 close pairs.

## Questions for the Owner

This review decides none of these.

1. **The account.** Is `JoostdeWinter641` to be treated as Joost de Winter for credit
   and for the reply (F7)?
2. **Credit and lineage.** The source asks for credit to Joost de Winter and names the
   chain T-333, Asterios Panoras’s compilation and the notebooks of prvsiyan, areebbb,
   jazivxt and alexchilton.
   How is the finder recorded for two new arrangements that descend from T-333?
3. **The Kaggle values.** Cats and boxes’s `17.776880389376` (28 October 2026) and
   `16.770288527750` lie $7.08 \times 10^{-11}$ and $3.48 \times 10^{-11}$ above these
   sides, with no coordinates; the second is already recorded as context under #1099.
   bbarclay6’s `16.768613161386` lies $1.675 \times 10^{-3}$ below the 264 side, with no
   coordinates. Do they bear on credit, on report order, or on what
   `reported_upper_bound` says at 264?
4. **Option D.** The measurements say new arrangements and `within_margin: false`.
   Whether the rule applies at all to a packing that is not a re-certification is the
   record’s to say.
5. **Rungs.** The feasibility was decided here by a clean-room program, the source’s
   checkers were replayed, and reviewer and producer are of one system family (F8).
   Which `V` and `C` rungs that supports is not decided here.
6. **Significance.** No score is proposed.
7. **Retention.** The root licence is MIT and the root README extends it to all files;
   what the import retains, given the Kaggle lineage, is the import’s decision.

## Questions for the Author

1. Is the account `JoostdeWinter641`, which filed this issue, yours?
2. On what date did the leaderboard show Cats and boxes’s `16.770288527750` at 264? The
   issue dates only the 298 value.
3. In “The two scripts share no code”, do you mean that neither imports the other?
   The corner construction, the reader and the $\sqrt 2$ skip are the same lines in both
   (F4).

## Verdict

**Both bounds are accepted.** $s(298) \le S_{298}$ and $s(264) \le S_{264}$, with the
exact rational sides of the certificates, are established in exact rational arithmetic
by two methods of a clean-room checker on each of the two data forms, and the 12-place
ceilings `17.776880389306` and `16.770288527716` follow.
The confirmation is independently re-implemented, by a Claude agent, the system family
that also produced the source’s files and checks.
The source’s two checkers and the project’s witness verifier agree, replayed only.
Nothing here bears on optimality, rigidity or a local minimum.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`); this review’s own
with `-I` on the standard library alone.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1198_selftest.py` | `SELFTEST 62/62` | 3 s |
| `r1198_check.py`, 298 | `CHECK n=298 verdict=VALID same_packing=True ceiling_ok=True` | 27 s |
| `r1198_check.py`, 264 | `CHECK n=264 verdict=VALID same_packing=True ceiling_ok=True` | 24 s |
| `r1198_controls.py`, 298 | `CONTROLS n=298 records=90 as_expected=66 probes=24 unexpected=0` | 199 s |
| `r1198_controls.py`, 264 | `CONTROLS n=264 records=90 as_expected=66 probes=24 unexpected=0` | 169 s |
| `r1198_compare.py` | eight placements | 3 s |
| `r1198_post.py`, twice | 726 and 653 close pairs; the verifier’s gap equals this review’s margin | 40 s |
| `packing-witness verify` (GMP), twice | `verification_passed: true` | 12 s |
| `devtools.contraction_margin`, four runs, both routes | margins as in the table; `routes_accept: true` | about 220 s, one run timed at 52 s |
| `devtools.measure_identity`, twice | no one-to-one pairing | 3 s |
| The source’s `verify_exact.py` and `check_area.py`, twice each | `OK` four times | 3 s |

About 12 CPU-minutes in all, against a cap of 8 CPU-hours.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the four data files at the pin, with the
  digests above; the two forms are one packing, so either can be the retained
  certificate. The receipts of the owner’s measurement are
  `out/contraction-n298-T101-vs-issue1198.json` and
  `out/contraction-n264-T355-vs-issue1198.json` in the packet, and the identity receipts
  are `out/identity-n298.json` and `out/identity-n264.json`.
- **The certificates are padded, not solved to contact.** A regularization pass would
  find 58 and 52 exact wall contacts and no touching pair (F1, F2).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
