# Lane r1198: Plan and Controls, Written Before the Source Was Fetched

Blind stage 4 review of jlevy/squares issue 1198 ("Lowered upper bounds for n = 298 and
n = 264", filed 2026-12-11T06:22:44Z by the account `JoostdeWinter641`). The issue
claims packings of 298 unit squares in a square of side 17.776880389306 and of 264 unit
squares in a square of side 16.770288527716, both decimals rounded up at 12 places, with
exact rational certificates in the folders `n298` and `n264` of
`https://github.com/JoostdeWinter/square-packing`.

Written at 2026-12-11 about 07:00 UTC, on `main` at `c5a746ac0d`.

## What Was Read Before This Plan

- The lane's brief and `lane-env.md`; `AGENTS.md`.
- Issue 1198's body (no comments), retained beside this plan as `issue-1198.json`, and
  the login and numeric id of the accounts that filed issues 1042, 1060, 1127, 1177,
  1185 and 1198.
- On `main`: the review of issue 1127 Part 2 at 264 squares
  (`review-2026-12-06-de-winter-1127-n264.md`) in full, and the packet README, the plan
  and the controls plan of the review of issue 1194, for shape; stage 4 of
  `packing/campaign/result-import.md`; the frontmatter of `packing/frontier/n-298.md`
  and `n-264.md`; the first lines of the three witnesses
  `packing/witnesses/known-best/n-264.yaml`, `n-298.yaml` and `n-299.yaml` (the format).

Not read, and not yet fetched: anything in the source repository.
No file name there is known to this lane beyond the four patterns the issue gives:
`nXXX_exact.json`, `nXXX_witness.yaml`, `verify_exact.py`, `check_area.py`.

## The Claim and What It Needs

For each count $n \in \{298, 264\}$ the claim is $s(n) \le S_n$ with $S_n$ the exact
rational side of the certificate, and the issue's decimal $D_n$ is stated to be $S_n$
rounded up at 12 places.
The bound follows from six hypotheses, each decided in exact rational arithmetic:

- **H1.** The file read is the file at the pinned commit (SHA-256 and size recorded).
- **H2.** It parses strictly, with exactly $n$ squares and a positive rational side.
- **H3.** Every square is a unit square: in centre-direction form the direction $u$ has
  $u \cdot u = 1$ exactly, and the square is $\{c + a u + b u^\perp : \lvert a \rvert,
  \lvert b \rvert \le 1/2\}$; in corner form the four corners $p_0, \ldots, p_3$ satisfy
  $p_0 + p_2 = p_1 + p_3$, $(p_1 - p_0) \cdot (p_3 - p_0) = 0$ and
  $\lvert p_1 - p_0 \rvert^2 = \lvert p_3 - p_0 \rvert^2 = 1$ exactly.
- **H4.** Every corner lies in the closed box $[0, S]^2$ ($4n$ inequalities per axis
  direction, reported as $4n$ wall slacks per square extreme).
- **H5.** Every one of the $n(n-1)/2$ unordered pairs has disjoint interiors.
- **H6.** $S_n \le D_n$, and $D_n$ is the ceiling of $S_n$ at 12 places.

**If H3 fails as an identity.** The checker's verdict is then `NOT_UNIT`, never `VALID`.
It reports for each such square the sign and size of $u \cdot u - 1$ (or of the edge
defects) and re-decides H4 and H5 on the squares as given.
If every square given is a square of side at least 1 and H4, H5 hold, the bound still
follows, since each contains the concentric unit square with the same edge directions;
the review would say that this, and not the exact unit condition, is what was decided.
If some square is smaller than a unit square, the file as given does not certify the
bound, and nothing further is attempted on it in this lane.

## How Each Hypothesis Is Decided

Python 3.14 standard library only; `fractions.Fraction` and integers; no float enters a
verdict; no distance filter decides a pair.
Every number in a data file is read as the exact rational its text denotes (integer,
`p/q`, or a decimal string); a JSON number is read from its text, never through a float;
a non-finite or unparsable scalar refuses the file.

- **Method A, separating axes.** For a pair and each of the (at most four) edge normals
  $a$ of the two squares, the gap is
  $g_a = \max(\min_B - \max_A,\ \min_A - \max_B)$ of the projections of the corners on
  $a$. The interiors are disjoint exactly when some $g_a \ge 0$ (two convex polygons with
  non-empty interiors and no separating edge normal overlap in an open set).
  The pair is `strict` when some $g_a > 0$, `touching` when $\max_a g_a = 0$, `overlap`
  when every $g_a < 0$. The pair margin is $\max_a g_a$ (edge normals of unit length, so
  it is a distance).
  All $n(n-1)/2$ pairs go through the four axes.
- **Method B, clipping.** Independently of A: a pair whose axis-parallel bounding boxes
  have disjoint interiors is disjoint (a coordinate axis separates it); every other pair
  is clipped, square against the four half-planes of the other (Sutherland–Hodgman), and
  twice the shoelace area of the result must be exactly 0. The count of clipped pairs is
  reported. A and B must agree on every pair; a disagreement is a finding about this
  lane's checker and stops the review of that file.
- **Walls.** The slacks $x_{\min}$, $S - x_{\max}$, $y_{\min}$, $S - y_{\max}$ of each
  square from its exact corners: negative refuses, zero is a wall contact.
- **Both data forms.** `nXXX_exact.json` and `nXXX_witness.yaml` are each decided on
  their own, by both methods, from their own numbers.
  Then they are compared: side equal as rationals; square $i$ of one against square $i$
  of the other as a set of four corners, exactly; if the orders differ, as a bijection
  on corner sets.
  "The same packing" is reported only for exact equality; otherwise the largest corner
  difference and the number of squares that differ are reported.
- **The reader of the YAML form** is this lane's own line reader for the one layout the
  file has, written after looking at the file as data; it takes no YAML library and
  refuses a line it does not expect.

Reported with the verdict, for each file: the exact side, its denominator, its decimal
expansion to 60 places, $D_n - S_n$; the number of axis-parallel and of turned squares
and the range of angles; the number of exactly touching pairs and wall contacts; the
least positive pair margin and wall slack; the count of pairs with margin below
$10^{-50}$, $10^{-30}$, $10^{-12}$, $10^{-9}$, $10^{-6}$ and $10^{-3}$; the largest
denominator; and the uniform contraction about the origin to first contact
($\lambda^*$, the binding pair, and the side $\lambda^* \cdot$ extent), computed by this
lane from the exact margins as a check on the maintained tool, not instead of it.

## Controls

In `controls-plan.json`, frozen with this plan.
Synthetic self-tests (K0) run before the checker is frozen; the controls on the subject
(K1 to K8) run after it, before any program of the source is read.

## Order of Work

1. This plan and the controls plan are committed and pushed (first freeze).
2. The source is cloned without a checkout into an empty directory; the head commit is
   pinned; the two data files of each folder are written out with `git cat-file` into a
   directory of their own, and the digest and size of every file used are recorded.
   Nothing is run from inside the clone.
   The layout of the two data forms is read as data, for the readers only.
   No program, README or note of the source is opened.
3. The checker, the controls program and the self-tests are written, the self-tests run
   on synthetic inputs, and all are committed and pushed with digests (second freeze).
   The checker has not run on the subject at that point.
4. The checker and the controls run on the four data files.
5. Register comparison (below), with the project's maintained tools and this lane's own
   comparison program.
6. The findings are written and frozen (third freeze).
7. Only then: the source's `verify_exact.py` and `check_area.py` are read, then run once
   each per count from outside the clone, with `env -i` and `-I`, on copies of the data.
   Their output is reported as *replayed only*. The source's other files (README, the
   250-digit solutions, figures, the commit log and its authors, the licence) are read
   for the facts the brief asks for.

## Register Comparison (Facts Only, Nothing Decided About the Record)

- What `main` records at 298 and 264: reported and verified upper bounds, the house
  result and its `T-NNN`, the retained witness.
- $R_n - S_n$ exactly, for the registered verified side $R_n$ and its exact form.
- The owner's option D measurement, on exact sides: the registered certificate shrunk to
  first contact by `devtools.contraction_margin`, and whether $S_n$ is below it and by
  how many margins.
  The tool is the project's and shares no code with this lane's checker.
- Arrangement: `devtools.measure_identity` against every packing the record holds at
  the count, and this lane's own comparison (best of the box's eight symmetries, nearest
  centres, whether the matching is a bijection, displacements, turned squares, shared,
  gained and lost near contacts).
  A new arrangement or a refinement is reported as these numbers.
- Lineage, as far as it can be measured: the 298 packing against the registered witness
  at 299 (T-333): under each symmetry of the box and each alignment of a box corner, how
  many of the 298 squares have a square of the 299 within $10^{-9}$, $10^{-6}$,
  $10^{-3}$, $10^{-2}$ and $0.1$, and what is left over.
  The same for the 264 packing against the 298 packing ("the same design one size
  smaller").
  That the 299 packing was built from named public Kaggle packings, and that the
  register's packings at 298 and 264 "were not used", are statements of the author:
  *read only*. What a measurement can say is whether the new packings resemble the
  registered ones.
- `packing-witness verify --rational-backend gmp` on the two witness files, as a second
  check that is the project's own program and the same one the issue reports: *not
  independent* of the author's third check, and labelled so.

## What Is Not Attempted

Local or global optimality; rigidity; the 250-digit or 340-digit contact solutions and
the claim that the rational sides are within $2 \times 10^{-59}$ of them; the linear
programs; the Kaggle leaderboard values, which have no coordinates.

## Facts Gathered for the Owner, Without Deciding Them

Which account filed the issue and which accounts committed the two folders; the
AI-assistance disclosure; the Kaggle values cited; the licence of the source and of the
data files, and so what a packet may retain.
This packet retains digests, this lane's programs and their outputs, and no file of the
source.

## Budget

8 CPU-hours for the lane, hard; any single computation stopped at 30 minutes and
recorded undecided. Expected use: minutes.
