# Plan of the Stage 4 Review of Issue 1424, Frozen Before the Source Was Cloned

**Lane:** `lane-r1424`, bead `think-s34h`, 24 December 2026 UTC. **Subject:** issue 1424
of `jlevy/squares` by `Hakkush-07`, filed 2026-12-24T11:27:59Z, with no comment and the
label `intake` when read, as stored beside this file (`issue-1424.json`,
`issue-1424-comments.json`). **Claim:** $s(353) = 19$, $s(392) = 20$ and $s(433) = 21$,
the cases $k = 19, 20, 21$ of $s(k^2 - 8) = k$, each by a table of cell and line
densities on the board of side $k$ with total mass below $k^2 - 8$ and every tilted unit
square at least 1, checked by the reporter’s own C verifier, said to build on de
Winter’s faster one; at side 19 with a mesh of $1/48$.

## What Was Read Before This Plan

- The issue, as data.
- On `main` at `a55b72dd01`: the reviews of issues 1399, 1405 and 1416 and the packets of
  1405 and 1416, and the register entries T-441, T-450 and T-458.
- Not read: any file of `Hakkush-07/square-packing`. The repository has not been cloned
  by this lane.
- Known to this lane through the earlier reviews: asa.jp’s `PROOF.md` and
  `exact/verify_exact.c` at `c3938276` as the review of 1405 describes them, and de
  Winter’s faster check as the review of 1416 describes it (its “crossing lemma”).
  This lane is blind to the three tables, to the folder’s `PROOF.md`, to its C code, to
  `verify.py` and to the Lean file.

## What Must Hold (Written Blind)

For each side $k$ of 19, 20, 21, all of these must hold for the claim to be proved by
the route the issue describes.

- **B1, identity.** Commit `182e923753df4b49286f67a5726b23400e8812ce` resolves in the
  public repository and contains `verification/external/eight-deletions` with
  `PROOF.md`, three tables, `verify.py` and C code, and
  `SquarePacking/Finite/EightDeletions.lean`. The table digests the driver checks are
  those of the files.
- **B2, the table is a measure.** Every cell density and every line density is a
  non-negative integer in a stated range; the shape is the one the mesh and the side
  give; the symmetry the reduction uses (the eight symmetries of the square, or the ones
  the proof names) holds of the table as stored or by construction. No mass sits on the
  boundary lines $x = 0$, $x = k$, $y = 0$, $y = k$, or the proof says why that is
  harmless.
- **B3, the mass.** The exact mass, a rational with a power-of-two times mesh-squared
  denominator, is strictly below $k^2 - 8$, and rounds to the issue’s figure
  ($352.999350477$, $391.999435054$, $432.998700010$).
- **B4, coverage.** Every closed unit square inside the open board of side $k$, at every
  position and every angle, has measure at least 1, with a closed square charged for the
  closed chord it has on each integer line. If the program proves this only for squares
  that are not axis-aligned, then the lemma must not need the aligned ones (B5), or a
  limit argument must supply them.
- **B5, the lemma.** A packing of $k^2 - 8$ unit squares in a square of side $L < k$,
  dilated by $k/L$ about a corner, gives tiles of side $k/L > 1$ with disjoint
  interiors inside the closed board; the concentric unit squares are then disjoint as
  closed sets and lie in the open board. A unit square turned by a small angle about
  the same centre still lies in the open tile when the angle is small enough (it needs
  $\cos\phi + \sin\phi < k/L$), so every tile contains a non-aligned closed unit square,
  and these are still pairwise disjoint as closed sets. The measure being non-negative,
  their masses add to at most the mass of the board. Then $k^2 - 8 \le \text{mass} <
  k^2 - 8$, a contradiction. The points to check: that the rotation is done inside the
  enlarged tile and not by moving the tile; that finitely many tiles allow one common
  positive margin; that no line mass is counted for two squares (it cannot be, for
  disjoint closed sets and a non-negative measure).
- **B6, symmetry reduction.** The set of positions and angles the program covers,
  together with the symmetries of the measure, gives every square of B4 (or every
  non-aligned one). Centre in one quarter (or one eighth) and tilt from 0° to 45° is
  the reduction of asa.jp’s checker; whatever this one uses must be shown to cover.
- **B7, a bound is a bound.** For every box of positions and angles the program
  accepts, the number it computes is at most the infimum of $\mu(Q) - 1$ over the box
  (over its squares with positive tilt, if that is the reduction). In particular:
  - **B7a, the area part.** Value at a reference point plus first-order terms less a
    remainder. The remainder charges every change of cell an edge point can make when
    the square moves within the box. Written blind, for a mesh of $1/m$: a unit edge
    with direction $(c, s)$ crosses at most $\lceil mc \rceil + \lceil ms \rceil \le
    m(c + s) + 2 \le m\sqrt2 + 2$ mesh lines, so the boundary of a unit square crosses
    at most $4m\sqrt2 + 8$: 143 at $m = 24$, 279 at $m = 48$ (and no more than $4m + 8$
    near 0°, where each edge is nearly parallel to one family of lines and may run
    along one of them for its whole length). A per-crossing allowance $\tau$ that is
    summed must be summed over a count at least this large at every angle of the box,
    or over the crossings the program actually enumerates, with a proof that it
    enumerates all of them. An edge that runs within the reach of a parallel mesh line
    is “crossing” for a time comparable to its whole length, not for a time $\tau$: the
    proof must say how that case is charged (in asa.jp’s checker it is the time within
    reach of a cell side, capped by the edge; in de Winter’s it is the crossing lemma
    with one side per grid line).
  - **B7b, the lines.** For each integer line the chord’s mass is bounded below over
    the box; near 0° the chord on a line parallel to an edge changes from the full
    edge to nothing as the square moves across the line, so the bound must handle the
    closed square’s chord and the limit of small tilts in the right direction.
  - **B7c, rounding.** Every rounding lowers the bound, or is covered by an allowance
    that is shown to be at least the sum of the undirected roundings. If the allowance
    was derived for a mesh of $1/12$ (asa.jp: 1,432 ticks counted, 16,384 subtracted),
    it must be derived again for $1/24$ and $1/48$, where an edge has two and four
    times the pieces.
  - **B7d, overflow.** asa.jp’s proof states at most 360 cells per side and entries at
    most $2^{35}$. Side 19 at mesh $1/48$ has 912 cells per side, side 21 at $1/24$ has
    504. Every 64-bit and 128-bit quantity must be shown to fit at these sizes, or the
    program must trap.
  - **B7e, mesh constants.** Every constant of the bound functions that encodes the
    mesh (12 cells per unit, 6 as its half, 144 as its square, the remainder constants
    “times 6”) must be the right one for the mesh of the table read. A mesh that is a
    parameter in the loader and a literal elsewhere would be a defect.
- **B8, the search covers.** The start boxes cover the reduced domain; a box is split
  into parts that cover it; a box that is not accepted is split or counted as
  unresolved; any unresolved box makes the run fail; boxes skipped as outside are
  outside for every position in them.
- **B9, the run.** `verify.py --all` at the pin, compiled and run here, ends in
  acceptance for each side with the issue’s counts: primary 198,747,289 /
  113,299,292 / 111,098,624 and alternate 194,730,052 / 110,498,548 / 108,293,164
  bounds evaluated, none unresolved.
- **B10, what the alternate run adds.** It shares tables, symmetry reduction, geometric
  estimates and C code. It can show that acceptance does not hang on one partition or on
  a rounding allowance used to its last tick. It cannot show the estimates are right.
- **B11, the upper side and the record.** The grid gives $s(k^2 - 8) \le k$. No standing
  side below $k$ at $k^2 - 8$ to $k^2$ and no registered lower bound at or above $k$.
  Run before this freeze (`r1424_register.py`): see `out/register.json`.
- **B12, Lean.** The Lean statement’s hypotheses are exactly a mass bound and the
  coverage statement the external check establishes (same set of squares: closed, in
  the open board, non-aligned or all), with no `sorry`, no new axiom; the combined
  statement for $k \ge 19$ takes the cited results for $k \ge 22$ as hypotheses.

## First Question, Before Anything Else

Whether each table can be read by the audited checker (asa.jp’s `verify_exact.c` at
`c3938276`, header `FINITE K 12 4294967296`). If the mesh number of the header is read
and used throughout, a table at another mesh may load; if it is a literal, a table at
$1/24$ or $1/48$ cannot be given to it without changing the program, and a changed
program is not the audited one. If a table loads unmodified, the audited checker is run
on it, complete, once per side.

## Order of Work

1. This plan, the controls and the register comparison are frozen by digest and pushed.
2. Both repositories are cloned without checkout into fresh directories; files are
   written out of Git objects into a directory that holds no program of this lane.
3. The tables are read as data (format from the header and the shape only) and this
   lane’s table program and exact evaluator (the 1405 packet’s, with the mesh as a
   parameter of the loader) are frozen before `PROOF.md`, any C file, `verify.py` or
   the Lean file is opened. If the format cannot be understood from the data and the
   earlier packets’ formats, the smallest part of the source that describes the format
   is read, and that is said.
4. The first question is answered; the audited checker is run where a table loads.
5. `PROOF.md` is read in full, then the C code and `verify.py` against it.
6. The source’s verifier is compiled and run; counts compared.
7. Controls E1 to E9; controls designed after reading are labelled.
8. The Lean file is read; a word search; a build only if a toolchain and Mathlib are
   kept here.
9. Findings are frozen before the review document is written.

## Handling

The source is untrusted: no checkout into this tree, files written out of Git objects,
Python with `-I`, compiled code run with an empty environment and in a network
namespace with no interface, each program read before it is compiled or run.

## Limits

5 CPU-hours for the lane. 20 CPU-minutes for one computation, with the coordinator’s
exception: a complete run of a checker on one side, up to 75 CPU-minutes. One core
while the load is above 3. The lane’s tree stays under 2 GB. No registry record;
`result-requests.yaml` is not touched. No rung is proposed and no owner question is
decided.

## Disclosure

The reviewer is Claude Fable 5.2. The issue says ChatGPT and Codex assisted with the
mathematics, the certificate search, the implementation, the verification, the Lean
formalization and the writing: another model family than the reviewer’s. The method’s
ancestry (asa.jp’s checker and proof, by Claude Opus 5.6 by the review of issue 1399;
de Winter’s faster check, by GPT-6.3 Astra by the review of issue 1416) and the audits
this lane knows them through (Claude Fable 5.2) are named in those reviews.
