# Lane r1227: Frozen Plan (Stage 4 Blind Review of Issue #1227, s(20) = 5)

Written 2026-12-13 about 04:40 UTC, before any program of the source folder was read.

## Subject

Issue #1227 (Joost de Winter, import bead `think-uu1r`): a candidate computer-assisted
proof that s(20) = 5. Source `JoostdeWinter/square-packing` at
`97eaa74bf7f18730136682ca3f39b1ca7aecb27d`, folder `s20_proof` (Git tree
`0bc54a39f56fb08a91be34ed982533b8af37cec4`, 149 files). Re-cloned by this lane with
`git clone --no-checkout`; files written out with `git cat-file` into a scratch directory
of their own; `sha256sum -c SHA256SUMS` passes 148 of 148, and the PDF, README and
`SHA256SUMS` digests equal the triage pins.

## What Was Read Before This Plan

- The lane brief; `AGENTS.md`; runbook stage 4; `epistemics.md` (Which Code Confirmed It,
  the Independence Record and Ladder, Every Run's Code Is Kept, Review Records).
- The review of #1214 and its packet README (a different result, for shape only).
- Issue #1227 (JSON); the triage entry for #1227 in the triage worktree's
  `result-requests.yaml`; the description and notes of bead `think-uu1r`; the triage
  acknowledgement draft.
- Of the source folder, as proof text: `README.md`, `SquareMath-s20-proof.pdf` (all 14
  pages), `Overview.md`, `Geometry.md`, `Paths.md`, `grid/Proof.md`, `corner/Proof.md`.
- Of the source folder, as data: the layout of `data/moves.txt` and `data/racks*.txt`
  (point coordinates in millionths); the header and shape of one enclosure file
  (`enclosures/94e545e3...`: `64 22 5000000`, then per tile one inner-polygon line and 64
  outer center-polygon lines, millionths); the key structure of `results/decisions.json`
  (62 branches, their step records and conclusions: 41 path, 5 tighten, 4 grid, 4
  fine-path, 2 coordinate, 2 partition, 2 cap, 1 squeeze, 1 corner) and the shape of
  its path records `[axis, M, sign, arm1, arm2]`; the first entries of `certs/*.json`
  (multipliers keyed by row index) and `certs/routes.json`; the file list of `results/`,
  `src/`, `tests/`, `grid/`, `corner/`.

## Not Read Before the Findings Freeze

Every program of the folder (`*.py`, `src/*`, `tests/*`, `grid/*.py`,
`corner/check.py`), `audit-notes.md` (the producer side's audit), the text logs of
`results/` (`*.txt`), the review of #1055's restricted results
(`review-2026-12-07-de-winter-1055-restricted.md`) and the #1055 preparation packet. No
program of the source is run before the checker freeze.

## The Argument as Stated (Reviewer's Map)

1. **Strictness.** A packing below side 5, dilated by 5/S and each tile shrunk back to
   unit side about its centre, gives 20 closed unit squares at positive distance from
   each other and from the walls of [0, 5]^2.
2. **Covers.** Red marks: rows y = 0.9, 1.7, 2.5, 3.3, 4.1; x = 1..4 on the first,
   third, fifth, x = 0.5..4.5 on the other two (22 points). Blue: image under
   (x, y) -> (5 - y, x). Claim: every closed unit square inside [0, 5]^2, any rotation,
   contains a mark of each colour.
3. **Labelling.** Each tile is labelled with its nearest mark of each colour in its own
   rotated sup norm; the cover puts the label inside the tile, positive clearance makes
   labels distinct, so 20 of 22 marks per colour are used: C(22, 2)^2 = 53,361 ordered
   mask pairs, 6,787 classes under the 8 board symmetries (sizes 1:3, 2:11, 4:212,
   8:6,561).
4. **Screens (C++).** Per mask, outer centre polygons per angle bin and inner polygons;
   8,400 compatible bijections; 594 survive 32 bins; 88 survive 64 bins; endpoint
   reductions leave 47 assignments in 62 branches.
5. **Closures.** 41 by the five-tile path lemma (`Paths.md`), 4 by coupled paths with
   290 integer certificates (`grid/Proof.md`), 1 by the corner argument
   (`corner/Proof.md`), 16 by geometric contradiction in the C++ (tighten 5, fine-path 4,
   coordinate 2, partition 2, cap 2, squeeze 1).

## What This Lane Will Decide With Its Own Code

All programs: Python 3.14 standard library, `fractions.Fraction` and integers only,
run with `-I`, importing nothing from the source or from this repository's packages.

**A. `r1227_orbits.py`: the orbit census (step 3).** Build the 44 marks from the
statement above; the 8 isometries of [0, 5]^2; check each maps the 44 marks onto
themselves, preserving or exchanging colours; act on ordered pairs (red mask, blue mask)
of 20-subsets, exchanging the pair when the colours are exchanged; count orbits by
explicit enumeration and, separately, by Burnside's lemma. Expected: 53,361 pairs,
6,787 orbits, sizes {1: 3, 2: 11, 4: 212, 8: 6,561}. Probe: whether each mask pair named
in `results/decisions.json` and `results/case-index.csv` is the least pair of its orbit
under a natural 22-bit encoding (a probe; it decides nothing).

**B. `r1227_cover.py`: the base cover (step 2), in exact rationals.** Claim decided:
every closed unit square contained in [0, 5]^2, at every orientation, contains a red
mark; the blue claim follows by the exact quarter-turn symmetry, which the program
checks, and is also run directly on the middle range.
Method, written from the mathematics:

- *Row chords near the axes.* For orientation theta with c = |cos|, s = |sin|, a
  horizontal line at distance d <= r = (c + s)/2 - cs from the centre meets the closed
  tile in a chord of length >= 1 (clipping against the four faces). A chord of length
  >= 1 inside [0, 5] contains a point of {1, 2, 3, 4} and a point of
  {0.5, ..., 4.5}. So a square is covered if some row ordinate lies within r of its
  centre's ordinate. With centre ordinates in [h, 5 - h], h = (c + s)/2, the rows cover
  when r >= 0.4 and h + r >= 0.9; both are certified on an angle interval by exact
  rational bounds at its endpoints (monotonicity of c + s on [0, pi/4]).
- *Midpoint frame elsewhere.* On an interval of t = tan(theta/2), [l, u], every tile
  contains the concentric square, in the frame of the midpoint direction (rational
  cosine and sine), of half-side 1/(2(1 + (u - l))); the feasible centres lie in
  [hmin, 5 - hmin]^2 with hmin the smaller endpoint value of (c + s)/2. Cover that
  board, in the midpoint frame, by the union of the shrunken mark squares: strips at all
  vertex and box abscissae, and on each strip the board's ordinate range against the
  union of box ordinate ranges valid on the whole strip. Bisect on failure, to a depth
  limit; a leaf that fails is reported undecided, never as covered.
- The angle range is t in [0, 1] (theta in [0, pi/2]), the whole orientation circle
  modulo a quarter turn, with no appeal to the marks' reflection symmetry.

**C. `r1227_paths.py`: the 41 path closures (step 5), in exact rationals,** on the
supplied enclosures named by the path records of `results/decisions.json`. From
`Paths.md` and the PDF pages 7 and 8, for each recorded path (one, or two sharing a
switch pair):

- the five tiles are distinct and lie on the stated rows (y near M -/+ 1/2 after the
  record's reflection) and in increasing order along the axis;
- every non-switch step is forced: forward orientation (x_- > a y_+) and transverse
  separation impossible (max over u in [0, a] of (y_+ + u x_+)^2 - (1 + u^2) <= 0,
  exactly), over all pairs of live bins; with one path the switch step too; with two
  paths, one per axis, the same unordered switch pair and forward orientation at the
  switch in each;
- per arm, e = the largest absolute slope over the arm's live bins and the switch
  partner's, G(e) = (1 - 3e/2 - e^2/2)/(1 + e^2)^2 > 0, and the range of Y at most G(e);
- per tile and live bin, the upper test Y <= 1 - z^2/4 and a lower test: Y >= z^2/4
  from the centre polygon, or the line-through-centre test (d predecessors whose
  guaranteed chord interval, radius (c + s)/2 - cs at the bin's worst point, contains
  every possible abscissa of the tile, with centres at least 0.208 farther toward the
  wall), with d = M - 1 or 4 - M.

The bin geometry: bin k of g has t in [k/g, (k + 1)/g]; the signed slope from the
nearest axis is tan(theta) below pi/4 and -cot(theta) above. Where a branch needs a test
this program does not implement (the perpendicular-arm offset test), it is reported
undecided with the reason.

**D. Corner premises (step 5, assignment 26), if time allows:** the numerical
inequalities of `corner/Proof.md` checked in exact or rigorously bounded arithmetic, and
the table of Y and slope bounds against the supplied enclosure.

## What This Lane Will Not Decide

The enumeration of 8,400 bijections, the two screens (594, 88), the endpoint reductions
(47 assignments, 62 branches), the 16 geometric closures, the auxiliary covers beyond a
partial check, the soundness of each enclosure, the grid rows and their 290 integer
certificates. For these the review reads the C++ and Python after the findings freeze,
adversarially (angle binning, rounding direction, wall treatment, strictness), and
replays the producer's pipeline with `reproduce.py` at two workers (priced by the issue
at 13.5 minutes on two cores), then `quick.py --dense` and `controls.py`.

## Controls (Stated Before Any Run)

See `controls-plan.json`. Summary:

- Orbits: K-O1 Burnside and explicit enumeration agree; K-O2 dropping one symmetry
  changes the count; K-O3 a mark set without the reflection symmetry gives a different
  census.
- Cover: K-C1 each of the 22 marks removed in turn: refused, with an exact uncovered
  axis-parallel witness square; K-C2 tile side 999/1000 (a smaller tile than the claim
  concerns): refused with a witness at theta = 0; K-C3 board side 5001/1000: refused with
  a witness; K-C4 one mark moved by 0.2 in x on a four-mark row: refused with a witness.
- Paths: K-P1 one arm tile's polygons shifted 0.3 across the path: refused; K-P2 one
  tile removed from a path: refused; K-P3 M changed by one: refused; K-P4 one tile given
  a live bin straddling theta = pi/4: refused (G(e) <= 0); K-P5 the two arms exchanged:
  refused.

## Freezes

1. This plan, `controls-plan.json` and `issue-1227.json`: `frozen/plan-frozen-digests.txt`.
2. The programs and their self-test receipt, before any source program is read:
   `frozen/checker-frozen-digests.txt`.
3. The findings from the receipts, before any source program is read:
   `frozen/findings.txt` and `frozen/findings-frozen-digests.txt`.

Then: the source's programs and `audit-notes.md` are read; the replay runs; the review is
written with a comparison section.
