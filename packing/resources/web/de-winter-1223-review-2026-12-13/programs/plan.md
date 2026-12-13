# Lane r1223: Plan and Controls, Written Before Any Program of the Archive Was Read

Blind stage 4 review of jlevy/squares issue 1223 (“Local minimality certificates for 22
algebraic square packings below 325”, filed 2026-12-12T09:53:36Z by `JoostdeWinter`),
import bead `think-1jzh`, with beads `think-guq9` (the configuration at 261) and
`think-lgv0` (the configuration at 303). Source: JoostdeWinter/square-packing at
`97eaa74bf7f18730136682ca3f39b1ca7aecb27d`, `attachments/local-minima-22.zip`
(Git blob `bd6483e49b84b8f1348ae7bcb7f5de605566b60e`, SHA-256
`f27e99f8bcb9a23663fbc1c10ce1cd89a052edeb238549129e9973a60af23860`).

Written 2026-12-13 about 05:00 UTC, on `main` at `0c7c343063`.

## What Was Read Before This Plan

- The lane brief; `AGENTS.md`; `result-import.md` stage 4; `epistemics.md`, Review
  Records, Every Run’s Code Is Kept and Significance; the review of issue 1214
  (`docs/project/reviews/review-2026-12-12-de-winter-1214-n210-upper.md`) as the
  precedent, with its packet README, plan head and findings head. That review replayed
  the folder `n210/algebraic` of #1214 and did not examine it (its F10).
- The triage entry of #1223 in `result-requests.yaml` on the triage commit `e7d74dc3e6`,
  the notes of `think-1jzh`, the descriptions of `think-guq9` and `think-lgv0`, and the
  draft acknowledgement of lane t1213d.
- Issue 1223’s body, retained here as `issue-1223.json` (no comments).
- Of the archive, as mathematics and data: `README.md`, `PROOF.md`, `PROOF175.md`,
  `n206/UNRESTRICTED206.md`, `results.csv`, `records/local.txt`; the JSON inputs
  `main/algebraic/nN.json` (all 22, their keys and sizes), `n206/model206.json`, and the
  first fields of `main/seeds/n175.json` and `main/normal/n175.json`.
- On `main`: the frontmatter of `packing/frontier/n-261.md` and `n-303.md`, the head of
  `packing/witnesses/known-best/n-261.yaml`, the help and docstring of
  `devtools.measure_identity` and `devtools.contraction_margin`, and the `evand-cert`
  adapter of `devtools.upper_bound_reports`.

**Not read:** every program of the archive (`verify.py`, `root_check.js`, everything in
`main/*.py`, `n206/*.py`, `n55`, `n71`, `n304`, `n175-262`, `n199-206`, `n267`), every
other file of `records/`, `ISSUE-local.md`, `ISSUE-polynomials.md`, and the proof notes
of the polynomial claims. No earlier review of this result exists; T-364’s review (a
different configuration at 261) has not been read.

**Exploration before this plan.** Eight throwaway programs, kept in `explore/` and
deciding nothing, established how the JSON inputs encode a configuration (my reading of
`PROOF.md` section 1, confirmed at 175, 206, 261 and 303: every listed contact vanishes
to the precision of the stored root, no pair overlaps), that the 14 rows at 175 are
seven exact duplicates and the 15 rows at 206 satisfy two exact linear relations, that
the 175 side is (numerically) a root of
$L^9 - 78L^8 + 2642L^7 - 50884L^6 + 612504L^5 - 4765520L^4 + 23897398L^3 - 74268444L^2 + 129448767L - 96246690$
with every reduced coordinate a polynomial of degree at most 8 in $L$, and that a
full-coordinate first-order model of my own has a positive stress at 175 and 206 once
section offsets lie within 1/1000 of the ends of each face overlap (not at 1/32). At 206
that model is first-order rigid; at 175 its only first-order motions are the turns of
squares 97 and 142, which is the reduced model’s one-dimensional kernel split in two.

## The Claims and What They Rest On

For each listed count $N$, with the configuration $P_*$ of `main/algebraic/nN.json` and
its side $L_*$: there is a neighbourhood of $P_*$ (every square’s centre and angle, and
$L$) in which every packing of $N$ unit squares with disjoint interiors in $[0, L]^2$
has $L \ge L_*$. At 206 the neighbourhood is explicit: centres within $10^{-9}$ per
coordinate and half-angle tangents within $10^{-11}$.

A sound proof of such a claim needs:

- **H1. The configuration.** $P_*$ exists exactly: the stored root encloses an exact
  solution of the contact system (with stationarity where the input says so), and the
  stated side is its first coordinate.
- **H2. Feasibility.** $P_*$ is a packing: every square in $[0, L_*]^2$, every pair with
  disjoint interiors.
- **H3. The contact model.** Each inequality the proof uses is necessary for
  feasibility in a neighbourhood and smooth there: a unique separating axis for each
  non-parallel contact, sections that cross the faces they claim, exact wall
  constraints.
- **H4. First order.** Positive weights on those inequalities balance the side
  (force and torque on every square, and the side equation), in coordinates where every
  square moves and turns independently.
- **H5. Degenerate directions.** Directions the first-order system leaves free are
  handled: either they are exactly free (no used inequality depends on them while the
  stressed coordinates are at the reference), or a second-order or special argument
  covers them (the reduced kernel; squares 97 and 142 at 175).
- **H6. The passage to the local claim.** The argument from H1 to H5 to “$L \ge L_*$ in a
  neighbourhood” is correct, with contacts allowed to open and same-side motions
  allowed.
- **H7. At 206, the box.** Every step of H3 to H6 holds uniformly in the stated box.

## Programs to Write, and What Each Decides

All in Python 3.14, standard library only except the proposer, run with `-I` from
outside the source directory, reading the archive’s JSON as data.

- `r1223_model.py`. My reader of `nN.json` (frames, terms, centred inputs, walls,
  pairs, reduced slots, stored root and fixed values), exact rational arithmetic, rational
  intervals, sparse polynomials over $\mathbb{Q}$, my own construction of each row as
  twice the clearance times the half-angle denominators of the distinct tilted frames,
  and exact arithmetic in $\mathbb{Q}(\alpha)$ for a given defining polynomial.
- `r1223_root.py`. **Decides H1** for a count: exact linear relations among the rows
  (as polynomial identities), then a Krawczyk test of my own on a square system of
  independent rows, with my own stationarity equations where the input is stationary,
  in rational interval arithmetic. Output: a rational box for every reduced coordinate
  and the side.
- `r1223_qalpha.py`. **Decides H1 exactly at 175**: the defining polynomial has a real
  root in the side’s box; each reduced coordinate, as a stored polynomial in that root,
  makes all 14 rows vanish as an identity modulo the defining polynomial; the
  stationarity equation holds exactly; $d_1 = d_2$ and $\lVert d_j \rVert = 1$ for the
  two middle squares, exactly.
- `r1223_geometry.py`. **Decides H2** for a count from the box (or the exact field):
  every corner in $[0, L_*]$, every pair separated, exact zeros only where they are
  identities of the parametrization or rows; the active contacts found from geometry,
  each classified and, for non-parallel ones, with the other three axes strictly
  negative.
- `r1223_propose.py` (uses NumPy and SciPy). Proposes, in floating point, a support and
  positive weights for the full-coordinate first-order system of my own model. It
  decides nothing.
- `r1223_foc.py`. **Decides H4 and the first-order part of H5** in my own model:
  every square has its own centre and angle; inequalities are wall-corner constraints,
  corner-to-edge clearances on the unique separating axis, and two sections per
  parallel face contact at rational offsets inside the overlap; at 175 the two middle
  squares are eliminated by the necessary inequality $\lVert d_j \rVert \ge 1$. It
  certifies in exact or rational interval arithmetic that (a) the proposed weights,
  completed by an interval solve on a nonsingular basis, are strictly positive and
  balance $e_L$ exactly; (b) the gradient matrix on the stressed coordinates has full
  column rank; (c) every coordinate outside the stressed set has an exactly zero column
  and enters each used inequality only through products with stressed angles (H5 by
  exact freeness). With H3, (a) to (c) prove local minimality by a first-order argument
  that the review states and proves; it does not bound the neighbourhood, so it decides
  nothing about H7.
- `r1223_inner.py`. **Decides feasibility of an upper bound at 261 and 303**: a rational
  packing built by dilating the configuration by $1 + \varepsilon$ about the box centre
  and rounding, checked exactly (every corner inside, every pair separated by an edge
  normal, all in `Fraction` with exact unit directions from rational half-angle
  tangents), written as an `evand-cert` file; its side against the house’s exact side.
- `r1223_selftest.py`. Synthetic tests of the reader, the arithmetic, Krawczyk, the
  geometry and the first-order checker on hand-built packings.

The project’s `devtools.measure_identity` and `devtools.contraction_margin` run after the
checker freeze, on my rational packings against the house certificates at 261 and 303
(and the house witnesses at 175 and 206 for identity).

## Controls, Stated Before Running

Each must come out as written; `controls-plan.json` lists them.

- **K1.** The stored root moved by $10^{-20}$ in one coordinate: Krawczyk refuses.
- **K2.** One pair row’s direction $w$ negated: the row does not vanish; refused.
- **K3.** A fixed coordinate of a square moved by $10^{-3}$ toward its neighbour until
  they overlap: the geometry check refuses that pair.
- **K4.** At 175, one coefficient of one stored polynomial changed by $10^{-12}$: the
  identity check refuses.
- **K5.** All high-wall constraints in $x$ removed: no positive stress (the proposer
  finds none, and the checker refuses a stress that does not balance).
- **K6.** Balance demanded against $-e_L$: refused.
- **K7.** At 175 without the elimination of the middle squares: the rank test fails with
  a two-dimensional kernel on squares 97 and 142 (refused as not first-order rigid).
- **K8 (probe).** Section offsets at 1/32 of the overlap from its ends: no positive
  stress at 206.
- **K9.** The rational packing at 261 and 303 with the side lowered below the algebraic
  side by $10^{-25}$ (dilation factor below 1): refused.
- **K10.** One square of the rational packing moved $10^{-30}$ past contact: refused.

## Order of Work

1. This plan, `controls-plan.json` and `issue-1223.json` frozen (digests in
   `frozen/plan-frozen-digests.txt`), committed.
2. The programs written and self-tested, then frozen with the self-test receipt.
3. Run on the subject: the receipts, then `frozen/findings.txt`, frozen.
4. Only then: the archive’s programs read; `verify.py 175 206 261`, `verify.py`,
   `n206/unrestricted206.py` and the four `main/` checkers replayed if they price at
   minutes (at most two workers); the polynomial claims priced from their notes and
   receipts, not run above minutes; the review written with a comparison section.

## Budget

My own checks within about one CPU-hour in total, at most two workers.
