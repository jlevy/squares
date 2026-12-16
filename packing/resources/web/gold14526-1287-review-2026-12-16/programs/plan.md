# Blind Stage 4 Review Plan: Issue 1287 (Gold14526, Lower Bounds at n = 18 and n = 19 by 21-Mark Exclusion)

**Lane:** `lane-r1287` (bead `think-7l26`). **Frozen:** 2026-12-16 UTC, before fetching
`squares18-19-verification.zip` and before opening any file of it.

## 1. What Was Read Before This Freeze

- Issue 1287's title, body and comment list (zero comments), kept as
  `programs/issue-1287.json` and `programs/issue-1287-comments.json`.
- This repository on `main` at `2dd2058b57`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, the frontmatter of `packing/frontier/n-018.md` and
  `packing/frontier/n-019.md` (which carries the notes of `T-383` and `T-403`), the
  register entry `T-194`, the opening of the review of 15 December 2026 of issue 1260,
  and the plan, controls plan, frozen findings and README shape of the packets of issues
  1278 and 1260.

Not read: any file of the attachment; Mira Cult's proof text or code; Bystrov's paper;
Fitzharding's `sq19`; the reviews on `main` of Mira Cult's report (issue 1050, `T-383`)
and of Fitzharding's (`T-194`), which are reviews of other results that use the same
family of method. They are read only after this lane's findings are frozen, and a
comparison section says what they add.

## 2. Claims Under Review

Model: `n` closed unit squares, each independently rotated and translated, with pairwise
disjoint interiors (boundary contact allowed), inside a closed axis-parallel square of
side `L`; `s(n)` is the least such `L`.

- **Claim 18.** `s(18) > 963/200 = 4.815`.
- **Claim 19.** `s(19) > 4883/1000 = 4.883`.

Stated route, from the issue alone: a `D4`-symmetric set of 21 marks hits every tile
after a small concentric contraction; each tile is assigned its nearest mark in the
maximum norm of its own frame; the 18 (19) assigned marks are distinct, so 3 (2) marks
are omitted, giving 1,330 triples (210 pairs) and, by symmetry, 187 (35) classes; each
class is excluded at a test side (4.820, 4.818 or 4.815 at 18; 4.885 or 4.883 at 19) by
a C++ branch-and-prune on centre polygons over closed angle intervals with moving
separating-axis half-planes, outward rounding, 425 (68) terminal branches; a scaling
argument carries the exclusions at the several test sides to the least of them.

## 3. The Argument as This Lane Will Hold It, With the Hypotheses to Decide

Write `M0` for the mark set in board-normalized coordinates, `M(L) = L * M0`,
`w = 1 - eps` for the contraction factor, and `Lcap` for the side at which the hitting
property is stated ("the coverage cap").

- **H1 (custody).** The attachment has the stated SHA-256 and byte length; its internal
  manifest matches its members.
- **H2 (hitting at the cap).** For every angle and every centre `c` such that the unit
  tile lies in `[0, Lcap]^2`, some mark of `M(Lcap)` lies in the closed tile contracted
  by `w` about `c`. Equivalently, for every `theta` the 21 squares of side `w` and
  direction `theta` centred at the marks cover `[h, Lcap - h]^2`,
  `h = (|cos theta| + |sin theta|)/2`.
- **H3 (assignment).** In a packing at side `Lcap`, a mark nearest to a tile's centre in
  the tile's own maximum norm is at distance at most `w/2 < 1/2`, so it is interior to
  that tile, and interiors are disjoint, so the 18 (19) chosen marks are distinct
  whatever the tie-break. Proof obligation of the text; checked by hand.
- **H4 (enumeration).** The omitted sets are all `C(21,3) = 1330` (`C(21,2) = 210`)
  subsets; the plan's classes are a transversal of the orbits of the symmetry group used,
  and that group really preserves `M0` and the board. Orbit counts 187 and 35.
- **H5 (scaling).** If a packing exists at side `L <= Lt <= Lcap`, then scaling centres
  about the board centre by `Lt/L` and by `Lcap/L`, tiles kept unit and orientations
  fixed, gives packings at `Lt` and `Lcap` with the same nearest-mark assignment, and at
  `Lt` each tile's assigned mark is at own-norm distance at most `(Lt/Lcap) * w/2`. So
  the configuration at `Lt` meets every constraint the exclusion of its class at `Lt`
  assumes, provided those constraints are exactly: containment, the assigned mark within
  the contracted tile (or weaker), the assigned mark nearest (non-strict), pairwise
  disjoint interiors. To check: every test side is at most `Lcap`; the solver's
  constraints are no stronger than these; ties and non-strict inequalities are handled
  as closed conditions.
- **H6 (exclusion of each class).** For each class and its test side, no configuration
  meets the constraints of H5. To check in the source: the soundness of each cut
  (polygon enclosure of centres over a closed angle interval; the separating-axis
  disjunction over all eight edge normals of a pair with the correct support term;
  moving-axis half-planes valid over the whole interval; rounding direction of every
  cut; angle intervals covering the full quarter turn including endpoints; children of
  a split covering the parent), and the completeness of the driver (no missing,
  duplicate or unresolved class or branch).
- **H7 (strictness).** No packing at side exactly the least test side, hence the strict
  inequality.
- **H8 (against the record).** What `main` registers at 18 and 19 in the verified and
  reported lower lanes, and how 963/200 and 4883/1000 compare. Facts only.

Evidential status is reported per step as one of: proved in the text and checked by
hand; recomputed by this lane's clean-room code; checked only by the author's program
(replayed here or not); asserted.

## 4. Clean-Room Recomputation (This Lane's Own Code)

Frozen before any program of the attachment is opened. The proof text, the mark
coordinates and the plan data files are read first, since the checkers need the
statement and the data; no source program is.

- **R1 hitting, exact, complete, no symmetry assumed.** Rational directions
  `u(t) = ((1-t^2)/(1+t^2), 2t/(1+t^2))`, `t` in `[0, 1]`, cover the quarter turn. On a
  `t`-interval with end directions at angle `alpha`, each mark's square is taken at the
  first direction with half-width reduced by `(w/sqrt 2) * tan(alpha)` (rational upper
  bound), the domain is `[hmin, Lcap - hmin]^2` with `hmin` the lesser end value of `h`
  (`h` is concave on the quarter turn), and coverage is decided by exact convex polygon
  subtraction in `Fraction`; an interval that fails is bisected. Acceptance is a proof
  of H2; a floor on the interval width turns non-termination into "undecided".
- **R2 orbits, exact.** The symmetry group acting on `M0` is found by exact comparison;
  orbits of 3-subsets and 2-subsets are enumerated by brute force and by Burnside; the
  plan's class list is compared with a transversal (every subset in exactly one listed
  class's orbit).
- **R3 scaling, numerical sanity.** Random valid configurations: scaling by factors
  above 1 keeps containment, pairwise separation and the nearest-mark index (exact
  rationals on Pythagorean angles).
- **R4 known packings.** The masks that `W-known-best-n018`, Mira Cult's retained
  six-tilt packing and `W-known-best-n019` realize under `M(L)` at their own sides and
  scaled to each test side and to `Lcap`, and whether their assigned marks are distinct.
  A class realized by a real packing at side `S` cannot be excluded at any test side
  `>= S`; and the classes the author closes at the lowest sides are expected to be
  these.
- **R5 exclusion, independent pruner, as far as the timebox allows.** A clean-room
  branch-and-prune written from the mathematics (angle pieces per tile, convex centre
  polygons from containment, mark-in-contracted-tile and nearest-mark constraints,
  pairwise separating-axis filtering), binary64 with every test relaxed outward by a
  fixed margin far above the rounding error, run on the classes at their stated test
  sides. Soundness self-test: it must not close any class realized by a known packing at
  a side at or above that packing's side. What it closes is "recomputed by this lane,
  outward-relaxed binary64"; what it leaves is "checked only by the author's program".
  It is not expected to close every class; the count is reported as measured.

## 5. Replay of the Author's Checker

Only after every program the replay executes has been read in full, and then under
`env -i`, no credentials, `unshare -n`, in a scratch directory outside this repository:
`python3 verify.py -j 4 --sanitize` and the two `upper/` commands, compared with the
bundled logs (class and terminal counts 187/425 and 35/68, the test side of each class).

## 6. Controls (`programs/controls-plan.json`)

Frozen here. Synthetic self-tests `K0*` run before the checker freeze; subject controls
`K1`-`K8` after.

## 7. Not Done by Design

- No registry, `result-requests.yaml` or `intake-watch.yaml` is edited; nothing is
  registered. Credit, evidence class, licence, kind, and whether a lower bound weaker
  than values already reported is recorded at all are owner questions and are listed.
- Bystrov's paper and Fitzharding's Lean proof are not reviewed here.
- The optional numerical search and the conditional results under `upper/` are read only
  as far as needed to confirm they play no part in the two claims.

## 8. Budget

Three hours wall for recomputation and replay; any single computation stopped at 30
minutes and recorded undecided. Expected well under 4 CPU-hours, far under the 40
CPU-hour cap.
