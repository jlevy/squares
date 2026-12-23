# Frozen plan: blind stage 4 review of issues 1368, 1360 and 1364 (n = 30)

Lane `lane-r30`, bead `think-m0fe`. Written 2026-12-23 UTC and frozen (digest in
`frozen/plan-frozen-digests.txt`) before any file of the source was opened.

## What had been read when this plan was frozen

- Issues 1368, 1360 and 1364 of jlevy/squares and their comments (1368 had two: a replay
  report by `Hakkush-07` and the author's thanks; 1360 and 1364 had none), through
  `gh api`, as data.
- On `main` at `08087d5372`: the Bentz 2016 transcription
  (`packing/resources/papers/bentz-2016-optimal-packings-22-and-33.md`, section 2), the
  re-derived argument of `docs/project/reviews/review-2026-12-06-wlo2-1132-n31.md`, the
  README of its packet, the head of `review-2026-12-19-park-1328-s30-13-centers.md`, the
  SYNOPSIS rows of T-382, T-424 to T-429, T-441 and T-459, and stage 4 of
  `packing/campaign/result-import.md`.
- Of the source (`JoostdeWinter/square-packing`, cloned with `--no-checkout`): commit
  metadata and the `git ls-tree` listing (paths, sizes, blob ids) of the three folders.
  **No file content**: no paper, no proof note, no program, no log.
  `programs/source-pin.json` was written by `programs/r1368_pin.py`, which hashes blobs
  without showing them.

## Pins

| Issue | Folder | Commit |
| --- | --- | --- |
| 1368 | `s30_proof/` (the issue names this path and this commit; the brief's `s30_pr` is a truncation) | `1f416463539f3f92fbbd0c2ed602846517ac54ee` |
| 1360 | `s30_598_dec21/` (the issue links `main`; the only commit touching the folder) | `578a2f9dd8a916eb665f76000ffb85c0df509f33` |
| 1364 | `s30_small_rotations_dec21/` (the issue links `main`; the only commit touching the folder) | `a6fbedaa3dac1f0984576c662d3cb3785e82108d` |

## Claims under review

- **A (1368).** No 30 unit squares, freely rotated, fit in a square of side below 6; with
  the 6 x 6 grid, s(30) = 6. n = 30 is an open case on the register (current lower bound
  21011063/3564000, T-441), so this is an extraordinary claim and the review looks for
  the weakest step.
- **B (1360).** s(30) >= 299/50.
- **C (1364).** Two restricted statements for squares near the axes; neither is a bound
  on s(30).

## Predictions fixed before reading (so that the source cannot steer them)

- P1. Bentz 2016 prints a 33-point set with lowest row (i, sqrt(2) - 1/2), i = 1..5, and
  equilateral unit triangles above it. The review of 1132 found that `wlo2` uses a
  *rational variant* (rows 7/8 + (17/20)(i - 1), odd rows x = 1..5, even rows
  x = 1/2..11/2). Either set has one mirror, x -> 6 - x, with 3 fixed marks and 15
  swapped pairs. If the source's marks are one of these, the number of unordered triples
  of marks up to that mirror is (C(33,3) + C(3,3) + 3 * 15) / 2 = (5456 + 46) / 2 = 2751,
  the issue's figure. The y-mirror is not a symmetry of either set (the rows are not
  centred), which is why the count is not 5456/4. Checked by enumeration in stage 2.
- P2. "Three marks stay free" must mean three marks are *not chosen as an owner*, not
  that three marks lie outside every square: a square may contain two marks. The review
  checks that no rule of the search uses "a free mark is uncovered" unless the ownership
  rule (for example, nearest mark in the square's frame) makes it true.
- P3. At side exactly 6 the statement is false for closed boards (the grid less six
  tiles), and there the grouping statement of the issue is false too: with one hole in
  each row and column every one of the twelve groups has width 0. So both the search and
  the grouping lemma must use strictness (closed tiles strictly inside the open 6 x 6
  square, pairwise disjoint) at some step, and that step cannot be decided by a
  floating-point margin. Finding where strictness enters, and whether every such step is
  exact, is the main line of the review.

## Stages

1. **Pin (item 1).** Commit, trees, per-file digests, licences, AI statements in the
   issue, the folder READMEs and commit trailers. `programs/source-pin.json`.
2. **Reduction (item 2), by hand and by clean-room programs written before the source's
   programs are opened.** (a) scaling to closed, pairwise disjoint unit tiles strictly
   inside the open board; (b) the mark set, compared with Bentz 2016 as printed (PDF
   figure on `main`) and with the rational set the 1132 review verified; (c) the cover
   statement, re-checked with a clean-room exact program (new, `r1368_cover.py`; the
   first-party `r1132_cover.py` on `main` is a second route, disclosed as shared with an
   earlier review, not with the source); (d) the class count by direct enumeration of
   orbits; (e) closed/open, contact and "no minimum distance to the walls": every rule
   that produces a contradiction is classified as *margin* (a strict inequality with
   room) or *exact* (it holds only because the tiles are strictly inside or strictly
   disjoint), and each exact rule is traced to its implementation.
3. **Grouping lemma (item 3).** Read the proof line by line. Each intermediate claim is
   written as a standalone statement with its hypotheses and tested by a clean-room
   adversarial search in exact rational arithmetic (rational rotations
   (1 - t^2, 2t)/(1 + t^2), exact separating-axis disjointness), plus a direct search on
   the whole lemma at board sides 6 + d for small d > 0 and at side 6 with contact, where
   it must fail (control K3).
4. **Search (item 4).** (a) By reading: arithmetic (exact, interval, floating), rounding
   direction, whether outputs are certificates checkable without the search, the driver's
   case split, and how the grouping lemma is used. (b) Replay of the author's programs,
   unmodified, under `env -i` with no credentials and no network, on the class sample
   below. (c) Clean-room re-check on the same sample with a checker of this lane, written
   from the mathematics only and frozen before the source's programs are opened; it may
   use only rules proved in the review. A class the clean-room checker does not close
   within its cap is recorded *undecided*; that is not evidence against the claim.
5. **1360 and 1364 (item 5)** at lower depth: statement, method, a replay of what fits,
   and whether 1368 depends on either.
6. **Controls (item 6)**, below.
7. Findings frozen (`frozen/findings.txt`), then the review document.

## The class sample (fixed now, before any timing or node count has been seen)

Marks are indexed 0..32 by row from the bottom, left to right within a row. A class is an
unordered triple of non-owner marks up to the mirror; its key is the lexicographically
smaller of the sorted triple and the sorted mirrored triple, written `a-b-c`.

- **S1 (hash sample).** Every class with
  `int(sha256(("lane-r30:1368:" + key).encode()).hexdigest(), 16) % 25 == 0`
  (about 110 of 2751).
- **S2 (hard classes).** The classes the source closes by the four-view comparison (164
  by the issue), identified from the source's own list once it is opened.
- **Order.** Within each set, ascending by the same hash. Work proceeds S2 and S1
  alternately in that order, so that a stop for budget leaves an unbiased prefix of each.
  Nothing is reordered after timings are seen.

## Budget

At most 6 CPU-hours for the lane, no single computation past 30 minutes of wall time; a
computation stopped at its cap is recorded undecided. Intended split: author replay 2.5
CPU-h, clean-room class checker 2.0, lemma and rule searches 1.0, controls 0.5. A CPU
ledger is kept in `out/cpu-ledger.json`. The cost of a full replay is stated from the
measured per-class cost; a full replay (reported by the author as 36 minutes on 16
workers and by `Hakkush-07` as about 34 minutes on eight) is above this lane's budget and
is not attempted unless the measured cost shows otherwise.

## Controls (planted defects; frozen in `programs/controls-plan.json`)

- K1 cover: the clean-room cover program must report an uncovered pose when any one mark
  is removed (all 33 single deletions), when the tile side is shrunk to 99/100, and when
  the board is enlarged to side 61/10.
- K2 classes: the orbit enumeration is cross-checked against Burnside; a mutated mark set
  with one mark moved off the mirror axis must change the count.
- K3 grouping lemma: the adversarial search must find a configuration with all twelve
  group widths at most sqrt(2) - 1 on a board of side 6 + 1/100 and on the closed board
  of side 6 with contact (the grid with one hole per row and column), and must reject a
  planted overlapping configuration.
- K4 clean-room class checker: (a) on a board of side 6 + d (d = 1/50) it must *not*
  close the class of a planted strict packing; (b) every rule, applied at the exact pose
  of a known feasible configuration (a planted 30-tile packing at side 6 + d and a
  29-tile packing below 6 taken from the register), must not exclude it; (c) a planted
  unsound rule (pair exclusion with the tile side taken as 101/100) must be caught by
  (b).
- K5 author's programs (designed after they are opened, recorded as such): the same two
  planted defects where the program admits them — a widened board or negative wall margin
  must not close a class holding a real packing, and a mutated input row must be refused.

## Verdict vocabulary

Each numbered item of the brief is marked *verified here* (decided by a program or
derivation of this lane), *verified by reading* (argument followed, nothing re-run), or
*not checked*. Evidence class, credit and priority (Park's 1328, the k^2 - 6 authors) are
not decided; they are listed as owner questions.
