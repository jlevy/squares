# Lane r1214: Plan and Controls, Written Before the Source Was Fetched

Blind stage 4 review of jlevy/squares issue 1214 ("s(210) ≤ 14.971210632446: smaller
certified upper bound than T-370", filed 2026-12-12T03:04:10Z by the account
`JoostdeWinter641`). The issue claims a packing of 210 unit squares in a square whose
exact rational side, rounded up, is 14.971210632445025053223527 at 24 places and
14.971210632446 at 12 places, with the certificate in the folder `n210` of
`https://github.com/JoostdeWinter/square-packing`.

Written at 2026-12-12 about 04:05 UTC, on `main` at `336d831e91`.

## What Was Read Before This Plan

- The lane's brief and `lane-env.md`; `AGENTS.md`.
- Issue 1214's body (no comments), retained beside this plan as `issue-1214.json`, and
  the first 1,500 characters of each of the three comments on issue 1198, all by the
  maintainer.
- On `main`: the review of issue 1198
  (`docs/project/reviews/review-2026-12-11-de-winter-1198-n298-n264-upper.md`) and its
  packet `packing/resources/web/de-winter-1198-review-2026-12-11/` in full, programs
  included; the frontmatter of `packing/frontier/n-210.md`; the first lines of
  `packing/witnesses/known-best/n-210.yaml` and of T-370's retained certificate
  `packing/resources/web/geiserx-exact-1037-2026-11-22/source/rational/n210.cert.gz`
  (the two layouts the issue names); the receipt
  `receipts/n210-first-contact.json.xz` of that packet (its head); the definition of
  `center-basis` in `packing/witnesses/witness.schema.yaml` and the lines of
  `packing/src/sqpack/witness.py` that build a square from it; the help text of
  `devtools.measure_identity` and `devtools.contraction_margin`; which results the
  register holds at 210 (T-056, T-098, T-174, T-317, T-370).

Not read, and not yet fetched: anything in the source repository at or after the
commits reviewed for issue 1198. No file name of the folder `n210` is known to this lane
beyond those the issue gives: `rational/n210.cert`, `witnesses/n-210.yaml`,
`compare.py`, `freecheck.py`, `algebraic/n210.json` and the directory `replay/`.

## Programs Reused From the Review of Issue 1198

The clean-room checker of lane r1198 was frozen on 2026-12-11 before any program of this
author was read for that review. Five of its programs are copied here byte for byte, and
their digests are those of `frozen/checker-frozen-digests.txt` and
`frozen/findings-frozen-digests.txt` in that packet:

| Program | SHA-256 |
| --- | --- |
| `r1198_exact.py` | `975b0abccb5af4b960cfe2b97ef461303acf7cdac356b990e65eb3800ab956a3` |
| `r1198_check.py` | `9b3e7d4b346cfb59d951db84e0be785dbf0e5dba3efd33134261f45afedc5f5e` |
| `r1198_controls.py` | `2c1d8300768e7fd9083c4488727294bd125f9c1c86989c8d7f1dcd53201fa69d` |
| `r1198_selftest.py` | `078a2a3906b7b178c40cd1f432a6ff25cf198189a931ca5a28b526aae3605677` |
| `r1198_compare.py` | `caa3b5aa6aebe4a7c47e91a3e35eb482251c61d5bc83e720cc2ebe797e6c9401` |

Their self-tests were re-run from this packet's copies before this plan was frozen:
`SELFTEST 62/62`, and the receipt `out/selftest-r1198.json` is byte-identical to the
receipt of 11 December.

Since then this lane has read, for the review of issue 1198 and after its findings were
frozen, that author's `verify_exact.py` and `check_area.py`. The reused programs were not
changed afterwards. What is new in this lane is written with that knowledge: two readers
and the adapted drivers. The two deciders (methods A and B) are the frozen ones.

**The data forms differ from those of issue 1198.** That issue gave centres with unit
directions (JSON) and corners (YAML). This one gives, by the issue's own words, "the
side, 210 centre pairs and 210 half-angle tangents" and "the project's centre-basis
representation". So `r1198_exact.py`'s two readers do not apply, and this lane writes
`r1214_forms.py` (two strict readers that build the same exact `Square` and `Packing`
objects), `r1214_check.py`, `r1214_controls.py` and `r1214_selftest.py`, frozen with
their synthetic self-tests before any program of the source's folder `n210` is opened
and before the checker has run on the subject.

## The Claim and What It Needs

The claim is $s(210) \le S$ with $S$ the exact rational side of the certificate; the
issue's decimals $D_{24}$ and $D_{12}$ are stated to be $S$ rounded up at 24 and at 12
places. The bound follows from six hypotheses, each decided in exact rational
arithmetic:

- **H1.** The file read is the file at the pinned commit (SHA-256 and size recorded).
- **H2.** It parses strictly, with exactly 210 squares and a positive rational side.
- **H3.** Every square is a unit square.
  In the tangent form a square is its centre $c$ and a rational $t$, with edge direction
  $u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$, which has $u \cdot u = 1$ identically; the
  square is $\{c + a u + b u^\perp : \lvert a \rvert, \lvert b \rvert \le 1/2\}$. In the
  centre-basis form $u$ is given, and $u \cdot u = 1$ must hold exactly.
  Either way the checker tests the four corners it built: a parallelogram with
  perpendicular edges of squared length 1.
- **H4.** Every corner lies in the closed box $[0, S]^2$. The issue says its verifier
  "checks the closed squares in the open container"; whether every wall slack is
  strictly positive is reported, and is not needed for the bound.
- **H5.** Every one of the $210 \cdot 209 / 2 = 21{,}945$ unordered pairs has disjoint
  interiors.
- **H6.** $S \le D_{12}$, $D_{24}$ is the ceiling of $S$ at 24 places and $D_{12}$ at
  12.

If H3 fails as an identity the verdict is `NOT_UNIT`, never `VALID`, and the review
proceeds as the plan of lane r1198 says for that case.

## How Each Hypothesis Is Decided

Python 3.14 standard library only; `fractions.Fraction` and integers; no float enters a
verdict; no distance filter decides a pair. Every number in a data file is read as the
exact rational its text denotes (integer, `p/q`, or a plain decimal); anything else
refuses the file.

- **Method A, separating edge normals**, and **method B, bounding boxes then
  Sutherland–Hodgman clipping and the shoelace area**: `sat_pair` and `clip_pair` of
  `r1198_exact.py`, unchanged, through `decide`. All 21,945 pairs go through A; B must
  agree on every pair, and a disagreement stops the review of that file.
- **Walls.** The four slacks of each square from its exact corners: negative refuses,
  zero is a wall contact.
- **Both data forms.** `rational/n210.cert` and `witnesses/n-210.yaml` are each decided
  on their own, by both methods, from their own numbers. Then they are compared with
  `compare_forms`: side equal as rationals; square $i$ against square $i$ as a set of
  four corners, exactly; if the orders differ, as a multiset. "The same packing" is
  reported only for exact equality.
- **The readers** are this lane's own. The tangent form is read line by line: one line
  `n S`, then one line `x y t` per square, nothing else. The YAML form is read line by
  line for the one layout the file has, with no YAML library; it requires
  `representation: center-basis`, `kind: rational`, `origin: lower-left`,
  `axes: x-right-y-up` and `square_size` 1, and refuses a line it does not expect.
  If either file's layout is not what these words describe, the reader is adapted to the
  layout seen as data before the checker freeze, and the change is recorded.

Reported with the verdict, for each file: the exact side, its denominator, its decimal
expansion to 60 places, $D - S$ at both precisions; the number of axis-parallel and of
turned squares and the range of angles; the number of exactly touching pairs and wall
contacts; the least positive pair margin and wall slack; the count of pairs with margin
below $10^{-50}$, $10^{-30}$, $10^{-12}$, $10^{-9}$, $10^{-6}$ and $10^{-3}$; the
largest denominator.
The frozen checker's own $\lambda^*$ (contraction about the origin together with the
box) is printed and not used: the review of issue 1198 found that it binds on the left
or bottom wall and says nothing. The contraction to first contact is the maintained
tool's.

## Controls

In `controls-plan.json`, frozen with this plan. Synthetic self-tests (K0) run before
the checker is frozen; the controls on the subject (K1 to K10) run after it, before any
program of the source is read.

## Order of Work

1. This plan, the controls plan, the issue text and the reused programs with their
   re-run self-test are committed and pushed (first freeze).
2. The source is cloned without a checkout into the empty directory `r1214-src`; the
   head commit is pinned; the two data files are written out with `git cat-file` into a
   directory of their own, and the digest and size of every file used are recorded.
   Nothing is run from inside the clone. The layout of the two data files is read as
   data, for the readers only; the file list of the folder is read. No program, README,
   note or replay log of the source is opened.
3. The readers, the check and controls programs and the self-tests are written, the
   self-tests run on synthetic inputs, and all are committed and pushed with digests
   (second freeze). The checker has not run on the subject at that point.
4. The checker and the controls run on the two data files.
5. Register comparison (below), with the project's maintained tools and
   `r1198_compare.py`.
6. The findings are written and frozen (third freeze).
7. Only then: the source's programs are read, then run from outside the clone, with
   `env -i` and `-I`, on copies written out with `git cat-file`. Their output is
   reported as *replayed only*. The other files of the folder (README, replay logs, the
   algebraic packing, the commit log and its authors, the licence) are read for the
   facts the brief asks for.

## Register Comparison (Facts Only, Nothing Decided About the Record)

- What `main` records at 210: reported and verified upper bounds, the house result
  (T-370) and the retained witness.
- $R - S$ exactly, for the registered verified side $R$, against the issue's
  "2.977066564445E-8"; the issue's 24-place ceiling of T-370's side.
- The owner's option D measurement, on exact sides: T-370's certificate shrunk to first
  contact by `devtools.contraction_margin`, whether $S$ is below it and by how many
  margins; the issue's row "T-370 after uniform contraction to first contact" against
  it. Run both ways: T-370 against the new certificate, and the new certificate's own
  margin.
- Arrangement: `devtools.measure_identity` against every packing the record holds at
  210 that the tool can read (T-370, T-317, T-174, T-098, T-056), and `r1198_compare.py`
  (32 placements, nearest centres, turned squares) against T-370 and T-317. A new
  arrangement or a refinement is reported as these numbers. The issue itself makes "no
  claim of a new arrangement".
- Lineage, as far as it can be measured: resemblance to T-370 (which the issue names as
  the starting layout through "the existing layout") and to the other registered
  packings at 210. That the search started from Alex Chilton's public Kaggle packing is
  the author's statement: *read only*, unless this repository retains that packing at
  210, in which case the resemblance is measured too.
- The "earlier private certificate" of the issue's table has no file known to this lane:
  *read only*, and the arithmetic of the row is checked against $S$.
- `packing-witness verify --rational-backend gmp` on the witness file, as a second check
  that is the project's own program: *not independent* of the project, and labelled so.

## What Is Not Attempted

Local or global optimality; rigidity; the search narrative (forces, refinements, which
squares moved); the algebraic packing "slightly below the rational side", its 201
polynomial equations and its isolating box, on which the claimed bound does not rest
("The claimed bound follows from the exact rational packing alone"). The source's
`freecheck.py` is replayed if NumPy and SymPy are available in the project's environment
and it finishes in 30 minutes; that is a replay and not a decision of this review.

## Facts Gathered for the Owner, Without Deciding Them

Which account filed the issue and which accounts committed the folder; whether the
question about the account raised on issue 1198 was answered; the AI-assistance
disclosure (the issue names GPT-6.3 Astra; this reviewer is Claude) and so whether the
producer's tools and the reviewer are of one system family; any side-only values the
issue cites; the licence of the source and of the data files, and so what a packet may
retain. This packet retains digests, this lane's programs and their outputs, and no file
of the source.

## Budget

8 CPU-hours for the lane, hard; any single computation stopped at 30 minutes and
recorded undecided. Expected use: minutes.
