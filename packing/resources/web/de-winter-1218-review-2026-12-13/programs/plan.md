# Lane r1218: Plan and Controls, Written Before the Source Was Fetched

Blind stage 4 review of jlevy/squares issue 1218 (“registration requests(199) ≤
14.613209875632 — smaller certified upper bound than T-285”, filed
2026-12-12T07:14:07Z by the account `JoostdeWinter`). The issue claims a packing of 199
unit squares in a square whose exact rational side, rounded up, is
14.613209875631443615196639 at 24 places and 14.613209875632 at 12 places, with the
certificate in `attachments/upper-199.zip` of
`https://github.com/JoostdeWinter/square-packing`.

Written at 2026-12-13 about 04:35 UTC, on `main` at `0c7c343063`.

## What Was Read Before This Plan

- The lane’s brief; `AGENTS.md`; `packing/campaign/result-import.md`, stage 4;
  `epistemics.md`, “Review Records”, “Every Run’s Code Is Kept” and “Significance and
  Novelty”.
- Issue 1218’s body (no comments), retained beside this plan as `issue-1218.json`.
- The triage of #1218, which is not on `main`: its entry in
  `packing/campaign/result-requests.yaml` of the triage worktree, and the notes of
  import bead `think-8u9i`. They state the pin `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`,
  the zip’s Git blob and SHA-256, the size and SHA-256 of its main members, and these
  facts, which reached this lane second-hand and are re-derived or replayed below where
  they matter:
  - `verify_cert.py`, `verify_cert2.py`, `check.py`, `freecheck.py` and `system261.py`
    are byte-identical to #1214’s copies; `compare.py` is not;
  - a tally of the two witness files’ bases: the house with 143 axis-parallel squares and
    56 turned (classes of 32 and 8, and 16 single squares), the subject with 144 and 55
    (a class of 39, one of 2, and 14 single squares);
  - T-285’s contraction margins from its packet’s receipts, 0 at 199 and
    $1.361469 \times 10^{-99}$ through its L step;
  - the README’s statements that the side is `1.479977652137E-3` below T-285 and below
    T-285 contracted to first contact, and that the algebraic side is the unique root in
    $(14.61320987563144361, 14.61320987563144362)$ of a primitive irreducible integer
    polynomial of degree 88; that the interval “as the source’s replay text prints it”
    ends $1.5613 \times 10^{-73}$ below the rational side;
  - the 50-place Kaggle figure of `inputs/kaggle199.json` and the donors of
    `inputs/donors.json` at 199 (the record’s T-285 witness and five public packings);
  - that issue #1223’s input at 199 is this issue’s `algebraic/n199.json` byte for byte.
- The file list of the triage’s unpacked copy of the attachment, names only.
- On `main`: the review of issue 1214
  (`docs/project/reviews/review-2026-12-12-de-winter-1214-n210-upper.md`) and its packet
  `packing/resources/web/de-winter-1214-review-2026-12-12/` in full, programs, plan,
  controls plan and frozen findings included; the README of T-285’s packet
  `packing/resources/web/de-winter-s199-upper-bound-2026-11-09/` and the two contraction
  receipts `measure/contraction-n199-own.json` and `measure/contraction-n172-base-own.json`;
  the frontmatter of `packing/frontier/n-199.md`; the first lines of
  `packing/witnesses/known-best/n-199.yaml`; the claims and significance of T-284, T-285,
  T-317 and T-390; the help of `devtools.measure_identity`, `devtools.contraction_margin`
  and `devtools.check_exact_side_minpoly`.

Not read, and not yet fetched by this lane: any program, README, note, replay log or data
file of the attachment.

## Programs Reused From the Reviews of Issues 1198 and 1214

Nine programs are copied byte for byte from
`packing/resources/web/de-winter-1214-review-2026-12-12/programs/`, and their digests are
those of that packet’s `frozen/plan-frozen-digests.txt` and
`frozen/checker-frozen-digests.txt`:

| Program | SHA-256 | Frozen |
| --- | --- | --- |
| `r1198_exact.py` | `975b0abccb5af4b960cfe2b97ef461303acf7cdac356b990e65eb3800ab956a3` | 11 December, before any program of this author was read |
| `r1198_check.py` | `9b3e7d4b346cfb59d951db84e0be785dbf0e5dba3efd33134261f45afedc5f5e` | 11 December |
| `r1198_controls.py` | `2c1d8300768e7fd9083c4488727294bd125f9c1c86989c8d7f1dcd53201fa69d` | 11 December |
| `r1198_selftest.py` | `078a2a3906b7b178c40cd1f432a6ff25cf198189a931ca5a28b526aae3605677` | 11 December |
| `r1198_compare.py` | `caa3b5aa6aebe4a7c47e91a3e35eb482251c61d5bc83e720cc2ebe797e6c9401` | 11 December |
| `r1214_forms.py` | `b5a4d652601f215ee309aed52def7823e9866379fb8725e26f6fd839fa7b109b` | 12 December, before any program of the folder `n210` was read |
| `r1214_check.py` | `b9580e5d1c8898be03940e0789b4f87abc9328fe9536bdd1e9d78240cf73fca7` | 12 December |
| `r1214_controls.py` | `9245a6992d1b26f0af77c507353524cad8f3cd167102c20fe5fe4450273a46c7` | 12 December |
| `r1214_selftest.py` | `7e4df5581af74eb446e50e63a8756e65c2fddd6148ad2854959015a372f5ff3a` | 12 December |

Their self-tests were re-run from this packet’s copies before this plan was frozen:
`SELFTEST 62/62` and `SELFTEST 74/74`, and the receipts `out/selftest-r1198.json` and
`out/selftest-r1214.json` are byte-identical to that packet’s.

**What this lane knows of the author’s programs.** The review of issue 1214 describes
`verify_cert.py` and `verify_cert2.py` (Evan Daniel’s, MIT), `compare.py`, `check.py`,
`system261.py` and `freecheck.py` of the folder `n210`, and this lane read it in full.
The two deciders (methods A and B) were frozen on 11 December before any program of this
author was read; the two readers on 12 December before any program of `n210` was read.
Nothing new in this lane decides a pair, a wall or a shape.

**The data forms are expected to be #1214’s.** The issue says `rational/n199.cert` gives
the side, centres and half-angle tangents and `witnesses/n-199.yaml` is the centre-basis
witness. If `r1214_forms.py` reads both files unchanged, the checker is `r1214_check.py`
as frozen and no reader is written. If a layout differs (for instance lists over several
lines, as `main`’s own witness at 199 writes them), an adapted reader `r1218_forms.py`
that builds the same `r1198_exact` objects is written, self-tested and frozen before the
checker runs on the subject, and the change is recorded.

**The controls.** `r1214_controls.py` holds issue 1214’s figures in its K10 and reads
T-370. This lane writes `r1218_controls.py`, which runs K1 to K9, K7 and K8 through the
reused `Run`, `k7` and `k8` unchanged, and replaces K10 with this issue’s figures against
T-285 (below). It is self-tested on synthetic inputs and frozen before it runs on the
subject.

## The Claim and What It Needs

The claim is $s(199) \le S$ with $S$ the exact rational side of the certificate; the
issue’s decimals $D_{24}$ and $D_{12}$ are stated to be $S$ rounded up at 24 and at 12
places. The bound follows from six hypotheses, each decided in exact rational
arithmetic:

- **H1.** The file read is the file at the pin (SHA-256 and size recorded, against the
  triage’s pins).
- **H2.** It parses strictly, with exactly 199 squares and a positive rational side.
- **H3.** Every square is a unit square.
  In the tangent form a square is its centre $c$ and a rational $t$, with edge direction
  $u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$, so $u \cdot u = 1$ identically; in the
  centre-basis form $u$ is given and $u \cdot u = 1$ must hold exactly.
  Either way the checker tests the four corners it built.
- **H4.** Every corner lies in the closed box $[0, S]^2$. Whether every wall slack is
  strictly positive is reported and not needed.
- **H5.** Every one of the $199 \cdot 198 / 2 = 19{,}701$ unordered pairs has disjoint
  interiors.
- **H6.** $S \le D_{12}$; $D_{24}$ and $D_{12}$ are the ceilings of $S$ at 24 and 12
  places.

## How Each Hypothesis Is Decided

As in the plan of lane r1214, unchanged: Python 3.14 standard library only;
`fractions.Fraction` and integers; no float enters a verdict; no distance filter decides
a pair. Method A (separating edge normals) and method B (bounding boxes, then
Sutherland–Hodgman clipping and the shoelace area) decide all 19,701 pairs of each form;
a disagreement stops the review of that file. The four wall slacks of each square come
from its exact corners. Each data file is decided on its own from its own numbers; then
the two are compared exactly, square for square, and each basis against the direction
its tangent gives.

Reported for each file: the exact side, its denominator, its expansion to 60 places,
$D - S$ at both precisions, axis-parallel and turned squares, the distinct tangents,
touching pairs and wall contacts, the least positive pair margin and wall slack, the
pairs below $10^{-50}$, $10^{-30}$, $10^{-12}$, $10^{-9}$, $10^{-6}$ and $10^{-3}$, and
the largest denominator.

## Controls

In `controls-plan.json`, frozen with this plan. Synthetic self-tests (K0) run before the
checker is frozen; the controls on the subject (K1 to K11) after it, before any program
of the source is read.

## Order of Work

1. This plan, the controls plan, the issue text and the nine reused programs with their
   re-run self-tests are committed (first freeze). The brief forbids pushing; each
   freeze is a commit of this lane’s branch.
2. The source is cloned without a checkout into an empty scratch directory; the head is
   compared with the triage’s pin; `attachments/upper-199.zip` is written out with
   `git cat-file`, its digest checked against the pin, and unpacked into a directory of
   its own; the two data files’ digests are checked against the triage’s. Nothing runs
   from inside the clone or the unpacked folder. The layout of the two data files is read
   as data, for the readers only; the file list is read. No program, README, note or
   replay log is opened.
3. Any adapted reader, `r1218_controls.py` and their self-tests are written, run on
   synthetic inputs and committed (second freeze). The checker has not run on the subject
   then.
4. The checker and the controls run on the two data files.
5. Register comparison (below), with the project’s maintained tools.
6. The findings are written and frozen (third freeze).
7. Only then: the source’s programs, README, notes and replay logs are read, and the
   programs run from a copy outside the clone, with `env -i` and `-I`. Their output is
   *replayed only*. The rest of the folder (inputs, licences, the commit and its
   authors) is read for the facts the brief asks for.

## Register Comparison (Facts Only, Nothing Decided About the Record)

- What `main` records at 199: the reported and verified upper bounds (T-285 in both),
  the house and its witness.
- $R - S$ exactly, for T-285’s side $R$ as `main` holds it, against the issue’s
  `0.00147998` and the README’s `1.479977652137E-3` as the triage quotes it; T-285’s
  12-place ceiling against the issue’s `14.614689853284`.
- **Arrangement.** `devtools.measure_identity` against T-285 and against every other
  packing the record holds at 199 that it reads (T-284, T-127, T-174, T-193, T-116,
  T-098 and T-056, as far as their packets serve them), and this lane’s own tally of
  axis-parallel and turned squares and distinct directions on both certificates. A
  refinement or a new arrangement is reported as these numbers; the triage’s tally
  decides nothing until the measurement agrees with it.
- **Option D.** If the measurement pairs the packing one to one with T-285, it is a
  re-certification candidate, and `devtools.contraction_margin` runs T-285 against it,
  as given and through T-285’s L step. If it does not, no contraction runs: T-285’s own
  receipts give its margin as 0 at 199 and $1.361469 \times 10^{-99}$ through its base,
  K10 reads them, and a gain near $1.48 \times 10^{-3}$ exceeds both by more than
  $10^{96}$.
- **Lineage.** The Kaggle figure of team OigaZhDn is a side with no packing: arithmetic
  only. The donors are measured, if the source’s inputs hold their poses, after the
  source is read.
- `packing-witness verify --rational-backend gmp` on the witness file, as the project’s
  own second check, labelled not independent.
- **The algebraic side, a note.** `devtools.check_exact_side_minpoly irreducible` and
  `isolate --rational S` on `side-polynomial.json`, read as data: whether the polynomial
  is irreducible, whether exactly one root lies in the stated interval, and that root’s
  distance below $S$. The bound does not rest on it.

## What Is Not Attempted

Local or global optimality; rigidity; the search narrative (staircase boundaries,
linearized separating-axis steps); the algebraic packing’s 17 equations, which the
source’s `check.py` and `freecheck.py` decide and which are replayed only; issue #1223’s
claim of local minimality of this algebraic configuration, which is noted and not
reviewed.

## Facts Gathered for the Owner, Without Deciding Them

The filing account (`JoostdeWinter`, which owns the source repository, where #1198 and
#1214 came from `JoostdeWinter641`); the commit that added the attachment, its author,
committer and trailers; the AI-assistance disclosure (the issue names GPT-6.3 Astra; the
triage reports a commit trailer naming a Claude model, this reviewer’s family) and so
whether producer’s tools and reviewer share a system family; the credit the issue asks
for against what the measurement shows; the side-only Kaggle figure; the licence, and so
what the packet may retain. This packet retains digests, this lane’s programs and their
outputs, and no file of the source.

## Budget

The owner set no cap for this pass. This lane’s own checks stay within about one
CPU-hour, on at most two workers; any single computation is stopped at 30 minutes and
recorded undecided. Expected use: minutes.
