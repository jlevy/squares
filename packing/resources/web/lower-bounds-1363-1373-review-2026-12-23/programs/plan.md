# Blind Stage 4 Review Plan: Issues 1363 and 1373 (Lower Bounds at 29, 41 and 42 Squares)

Date: 2026-12-23 UTC. Lane `lane-rlb`, bead `think-ofdu`. Baseline: `main` at
`08087d53720f8e91101497bdc3f36a83ca5ba06f`. Reviewer: Claude (Anthropic), a different
model family from both stated producers (GPT-6.3 Astra for 1363; Antigravity / Gemini for
1373).

## 1. What Has Been Read at This Freeze

- The two issue bodies and their (empty) comment lists, retained beside this file as
  `issue-1363.json`, `issue-1363-comments.json`, `issue-1373.json` and
  `issue-1373-comments.json`.
- The body of issue 1357, which both issues name as the origin of the method (its text
  only; none of its repository).
- On `main`: `packing/campaign/result-import.md` headings, the frontier headers of
  `n-029.md`, `n-041.md` and `n-042.md`, the review of issue 1351 as the document shape,
  and the packets of the reviews of issues 1132, 1260 and 1287 (their READMEs, the
  re-derivation in the 1287 review, and the program `r1287_hitting.py`).

Nothing of `JoostdeWinter/square-packing` or `ybkim95/squares-lower-bounds` has been
fetched, listed or read: no prose, no data, no program.

## 2. The Claims

| Id | Issue | Filed (UTC) | Author | Claim | Standing lower bound on `main` | Standing upper bound on `main` |
| --- | --- | --- | --- | --- | --- | --- |
| A | 1363 | 2026-12-21T15:13:25Z | JoostdeWinter | s(29) > 5849/1000 | 582124430693/100000000000 (T-440) | 5.9338334626769292 (T-195) |
| B29 | 1373 | 2026-12-23T00:52:00Z | ybkim95 | s(29) > 589/100 | same | same |
| B41 | 1373 | same | ybkim95 | s(41) > 137/20 | 21262232997/3125000000 (T-440) | 6.92669309446881 (T-155 exact form) |
| B42 | 1373 | same | ybkim95 | s(42) > 69/10 | 55/8 (T-438) | 7 (basic grid) |

A and B29 are two reports at the same count, from different authors, two days apart, with
different values. The review states the dates and values. Credit, priority and whether
the report-order rule (written for upper bounds) applies to lower bounds are the owner's.

## 3. The Reduction as the Issues State It, and What Must Be Re-Derived by Hand

Both issues use a mark argument. In the reviewer's words, to be proved or refuted on
paper before any source prose is trusted:

1. **Strictness.** A packing at side L0 gives, after enlarging the board to L1 > L0 and
   keeping tiles unit, tiles that are pairwise disjoint as closed sets and strictly inside
   the board. (1373 states L1 = L0 + 2e-4. 1363 states no dilation; how it gets a strict
   bound and an injective assignment is hypothesis H1.)
2. **Hitting.** Every closed unit tile inside the closed board of side L1 contains a mark.
   1363 states a weaker form: an arrangement of 32 marks can miss a tile, but only one
   with centre in 0.43 < |x| < 0.57, |y| < 0.10, and the transposed arrangement has the
   transposed pocket; two missed tiles, one per arrangement, would have centres less than
   1 apart. Hypothesis H2: check the pocket claim exactly and the step from it to "after
   a reflection every tile contains a mark of the first arrangement", including that the
   symmetry classes used afterwards use only symmetries of that one arrangement.
3. **Assignment.** Each tile takes a mark nearest its centre in its own maximum norm; the
   map is injective; M - n marks are left over.
4. **Symmetry.** One representative per orbit of left-over sets under the board symmetries
   that preserve the marks. Stated counts: 1,255 classes of 4,960 triples (A); 20,535 of
   40,920 quadruples (B29); 37,526 of 148,995 quadruples (B41); 3,611 of 14,190 triples
   (B42).
5. **Exclusion.** For each class no n tiles exist that are inside the board, pairwise
   disjoint, and each assigned its own mark. Hypothesis H3: every constraint the search
   uses follows from containment, disjointness, "the assigned mark is in the tile",
   "another assigned mark is not in the tile" and "no mark is nearer than the assigned
   one". In particular a left-over mark may lie inside a tile.

For each step the review will say: proved here by hand, verified here by computation,
verified by reading, or not checked.

## 4. Clean-Room Programs (Frozen Before Any Source Program Is Opened)

Written from this plan, the issues, the sources' prose and their mark data only. Standard
library Python 3.14 run with `-I`, plus one C++17 program compiled with the system `g++`.

- **Reuse.** `r1287_hitting.py` and `r1287_orbits.py` from
  `packing/resources/web/gold14526-1287-review-2026-12-16/programs/` on `main`
  (SHA-256 `f668ce4c…` and `e4dcbf27…`) decide exactly the hitting statement and the orbit
  counts of this method and were written clean-room for the same method. They are reused
  unmodified where they apply: hitting at contraction `w = 1` for B29, B41 and B42, and
  orbit counts. Where they do not apply (the pocket form of claim A, mark files in another
  format, centred coordinates) a new program is written and the reason recorded.
- **`rlb_cover.py`** (new if needed): exact rational hitting check with an exempt centre
  region, for claim A's pocket statement.
- **`rlb_classes.py`**: marks re-indexed by ascending (y, x); the subgroup of the eight
  board symmetries that preserves the marks, computed not assumed; orbits of left-over
  sets with the canonical representative the least sorted index tuple; class list sorted
  ascending; count by enumeration and by Burnside.
- **`rlb_exclude.cpp`**: an exact-integer exclusion engine of the reviewer's own design.
  Tiles' centres are kept as convex polygons per angle interval, with every half-plane
  rounded outward. Only relaxations of the constraints in H3 are used. A class is
  `excluded` when the engine proves no configuration exists, `open` when it stops at its
  node cap. `open` proves nothing and is not evidence against a claim.

## 5. Declared Samples and Budget (Chosen Before Any Timing Is Seen)

Budget: 4 CPU-hours across the lane, development runs included; no single computation
past 30 minutes of wall time on this 4-core host; a stopped run is recorded undecided.

The clean-room engine runs on the classes of rank r (0-based, in `rlb_classes.py` order)
with `r mod stride == offset`, where
`offset = int.from_bytes(sha256(f"think-ofdu:{issue}:{n}").digest(), "big") % stride`:

| Claim | Stride | Offset | Classes expected |
| --- | ---: | ---: | ---: |
| A (1363, n = 29) | 4 | 0 | about 314 |
| B29 (1373, n = 29) | 64 | 11 | about 321 |
| B41 (1373, n = 41) | 128 | 70 | about 293 |
| B42 (1373, n = 42) | 12 | 5 | about 301 |

Per class the engine has a cap of 2,000 search nodes; per run 25 minutes of wall time.
If the measured cost of the claim A sample, times four, fits the remaining budget, claim A
is extended to stride 1. No other extension.

Author-program replays, read first and then run with `env -i`, no credentials, from a
fresh checkout:

- 1363: the stated `verify.py --compare` in full (stated cost about a minute).
- 1373: the exact geometry auditor in full; the main prover on the same strides and
  offsets if it selects classes without modification, else its `--quick` mode if the
  remaining budget allows. Never `--full`: its stated cost, 35 to 40 minutes on 8 threads
  of Apple Silicon, is 4.7 to 5.3 CPU-hours and exceeds the lane's cap. The review states
  that cost as the price of a full replay.

## 6. Controls

In `controls-plan.json`, frozen with this file. In short: K0 synthetic self-tests of each
program; K1 a bound just above the standing upper bound must not be certified; K2 a
perturbed certificate must be rejected; K3 a real packing must stay open in the engine;
K4 the engine must exclude a trivially impossible instance; K5 the orbit counts must agree
by two methods.

## 7. Hypotheses to Test Against the Sources

- H1 strictness and injectivity as in section 3 step 1.
- H2 the pocket argument of claim A.
- H3 soundness of the search constraints.
- H4 the certificate is the mark set only: the search is recomputed, not replayed from a
  recorded tree. If so the outputs are not certificates checkable without the search, and
  the review says so.
- H5 arithmetic kind: exact rational or integer with outward rounding throughout; any
  floating-point step is found and named.
- H6 the half-planes hold over a whole angle interval, not only at its ends; the angle
  intervals cover the quarter turn; children cover their parent.
- H7 the symmetry group used is a group of symmetries of the marks and the board.
- H8 each claimed bound is below the standing upper bound, and the stated gains are right.
- H9 pins: commit, licence, AI-assistance statement; any attachment under
  `github.com/user-attachments` is recorded as not fetched and not routed around.

## 8. Order of Work

1. Freeze this plan, the controls and the issue snapshots; push.
2. Clone each source with `--no-checkout`, check out into a fresh directory, record pins
   and digests. Read prose and mark data only.
3. Write, self-test and freeze the clean-room programs; push.
4. Open the sources' programs; read; replay within the budget; map results to the
   clean-room receipts; run the controls.
5. Freeze findings; then write the review, the packet README, and the document-map and
   SYNOPSIS rows. No registry records.
