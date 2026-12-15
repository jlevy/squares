# Joost de Winter’s Candidate Proof That Twenty Unit Squares Need Side Five (#1227): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** issue
[#1227](https://github.com/jlevy/squares/issues/1227) (“s(20) = 5: candidate
computer-assisted proof (registration request)”, by Joost de Winter; import bead
`think-uu1r`), with the proof in the folder `s20_proof` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/97eaa74bf7f18730136682ca3f39b1ca7aecb27d/s20_proof)
at commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d` (Git tree of the folder
`0bc54a39f56fb08a91be34ed982533b8af37cec4`, 149 files):

- twenty unit squares, at any rotations, do not fit in a square of side below five, so
  with five rows of four, s(20) = 5;
- the proof is computer-assisted: exact point covers, an orbit census, native C++
  screens and enclosures, and four kinds of terminal closure.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `s20_proof/SquareMath-s20-proof.pdf` | 320,154 | `fd5b8101b7dcabbcf554bfebd3d3d244a83ab465f322b9c78ae6e553bbe7f24f` |
| `s20_proof/README.md` | 9,063 | `f7c946f67895123ca4081d5ad2f9a12a799308340150b0a08bd07e28e179e52e` |
| `s20_proof/SHA256SUMS` | 16,042 | `11903e8c9eaa7df99b0697b9eebc5383a9049c11e05243340d8db798a285e4f1` |
| `s20_proof/results/decisions.json` | 65,120 | `769bbb0080466e4bcb38eb4fb25a713c016e182ccf9d0d9cabd0f1b2a5c5351b` |
| `LICENSE` (repository root, MIT) | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning; the blind Stage 4 mathematical
and computational review lane `r1227`. The issue says the proof and its software were
produced with GPT-6.3 Astra (OpenAI) and that the producer’s replay and audit were done
with Claude (Anthropic), so this reviewer shares a system family with the producer’s
auditor though not with the producer (finding F8). The lane froze its plan and controls,
then its clean-room programs and their receipts, then its findings, before it opened any
program, audit note or log of the folder; the digests and the order are in
[`packing/resources/web/de-winter-1227-review-2026-12-13/`](../../../packing/resources/web/de-winter-1227-review-2026-12-13/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict on the bound: not decided by this review, and held.
No finding is blocking and none says the proof is wrong; the steps that carry most of
its weight rest on your C++ alone, which this review read and replayed but did not
re-implement (finding F7).**

What this review decided with its own exact-rational programs, written from your proof
text before any of your programs was read:

- **The base cover.** Every closed unit square in the closed board of side five, at
  every rotation, contains one of the 22 Bentz marks; blue follows by the exact quarter
  turn.
- **The orbit census.** 53,361 ordered mask pairs fall into 6,787 classes under the
  eight board symmetries, with class sizes 1: 3, 2: 11, 4: 212 and 8: 6,561, by explicit
  enumeration and by Burnside’s lemma; the 76 mask pairs your records name are each the
  least of its class.
- **The 41 path closures**, on the enclosures you supplied: every hypothesis of your
  five-tile path lemma (as corrected in version 2.1) holds in all 58 recorded path
  steps, including the 17 inside eight branches that end otherwise.
- **The corner argument’s numbers.** All 38 numeric inequalities of `corner/Proof.md`
  hold in rigorous rational bounds, and the untransposed table holds against its
  enclosure.

Your full replay passed here at two workers (see
[The Source’s Checkers](#the-sources-checkers-read-and-replayed)), and the native
arithmetic I read is integer throughout, with floating point used only to propose
lattice points that integer tests then accept or reject.
What no one outside your pipeline has checked is the reduction from 8,400 bijections to
62 branches, every enclosure, and the 16 geometric closures.
A second, independent implementation of the enclosure propagation is the piece that
would let this project register the result (validation block W1).

## Claims by Status

“Decided” is used only for this review’s own programs.
A result of the source’s programs run here is “replayed only”.

| Step | Claim | What this review did | Status |
| --- | --- | --- | --- |
| 1 | A packing below five gives 20 closed unit squares at positive distance in the closed board of side five | Re-derived by hand | decided by reading |
| 2 | The 22 red marks meet every closed unit square in the board, at every rotation; blue likewise | `r1227_cover.py` | decided, independently re-implemented |
| 2 | 141 auxiliary point sets (41 classes) also cover | Each set exactly at 257 angles and quarter-turned; source’s `cover_all.py` replayed | measured; replayed only |
| 3 | Nearest-mark labels lie in their tiles, are distinct, and ties are kept | Re-derived; `src/angle.hpp` read | decided by reading |
| 3 | 53,361 mask pairs form 6,787 classes | `r1227_orbits.py` | decided, independently re-implemented |
| 4 | 8,400 compatible bijections; 594 survive 32 bins; 88 survive 64 bins | Replay | replayed only |
| 4 | 47 assignments in 62 branches remain | Replay | replayed only |
| 4 | Each of the 65 supplied enclosures contains every feasible pose of its branch | Native code read in part; replay | replayed only |
| 5 | 41 branches close by the five-tile path lemma | `r1227_paths.py` on the supplied enclosures | decided, conditional on the enclosures |
| 5 | 4 branches close by coupled paths and 290 integer certificates | Replay (`quick.py --dense`) | replayed only |
| 5 | Assignment 26 closes by the corner argument | `r1227_corner.py` for the numbers and the untransposed table; argument read; `corner/check.py` replayed | partly decided; replayed only |
| 5 | 16 branches close by native geometry (8 purely, 8 with path steps) | Replay; the 17 path steps decided | replayed only |
| all | s(20) = 5 |  | not decided |

## Scope

The subject is the folder at the pin, as one argument.
The review did not examine the author’s earlier bounds below five (#1055), the
repository’s other folders, or the `lower_n20` program the issue says this extends.

The lane’s budget was one CPU-hour for its own checks and a replay the source prices in
minutes, on a shared machine with four cores, at most two of them for this lane.
Its own checks took about seven CPU-minutes; the replay is in [What I Ran](#what-i-ran).
The network reached github.com and PyPI only; nothing here needed Lean, Kingbird or
squaremath.org.

## Custody and Licences

The lane re-cloned the repository with `git clone --no-checkout`, wrote the folder out
with `git cat-file` into a scratch directory of its own, and checked
`sha256sum -c SHA256SUMS`: 148 of 148 pass, and the PDF, README and `SHA256SUMS` digests
equal the triage pins.
The replay ran on a second copy, checked again before it ran.

Seven files are byte-identical to members of #1055’s archive
`attachments/n20-proof-499755.zip` (SHA-256 `475d7ef5...c6c867`, refetched here): the
five mark files of `data/`, `src/depth.cpp` (= `advanced/cover_depth.cpp`) and
`src/endpoint_chords.inc` (= `advanced/endpoint_chords.inc`). None of the 149 files has
the Git blob identity of any of the 20 `Mira-Cult/math` files that the #1055 packet pins
as embedded there
([`upstream-blobs.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/acquisition/upstream-blobs.json)).
The README says the proof has no dependency on Mira-Cult code, executables, exclusions
or enclosures and that their sources were seen in the earlier audit.
Byte identity cannot rule out derivation short of a copy; the owner may want the
author’s statement of provenance for `src/` on the record (question O3). The repository
is MIT-licensed by the author.

## The Claim, Re-Derived

Every hypothesis a checker here assumes is listed with the step that uses it.

1. **Strictness.** If 20 unit squares fit in side S < 5, dilate by 5/S and shrink each
   square back to unit side about its centre: 20 closed unit squares in the closed board
   [0, 5]², at positive distance from each other and from the walls.
   *Used by:* every closure (a contradiction needs only non-strict separation to fail).
2. **Cover.** Red marks: rows y = 0.9, 1.7, 2.5, 3.3, 4.1, with x = 1..4 on the first,
   third and fifth rows and x = 0.5..4.5 on the others; blue marks: their images under
   (x, y) ↦ (5 − y, x). *Hypothesis:* every closed unit square in [0, 5]² contains a red
   and a blue mark. Decided here (D2).
3. **Labels.** Label each tile with a nearest mark of each colour in the tile’s own sup
   norm. By the cover it lies in the tile; by strictness no mark lies in two tiles; so
   each colour uses 20 of its 22 marks, and there are C(22, 2)² = 53,361 ordered mask
   pairs. Ties are allowed: `nearest_region` keeps a centre where a competitor is exactly
   as near (`src/angle.hpp:50`; every comparison in lines 66–96 is non-strict).
   An isometry of the board maps a packing and its labels to a packing and its labels,
   exchanging the colours when it exchanges the mark sets, so one pair per class
   suffices. Decided here (D1).
4. **Screens and enclosures (C++).** Per class, the native code matches red labels to
   blue labels (8,400 bijections) and propagates outer centre polygons per angle bin;
   594 matchings survive 32 bins and 88 survive 64; endpoint reductions leave 47
   assignments in 62 branches, each with an enclosure.
   *Hypothesis for step 5:* each enclosure contains every pose of its branch.
   Not decided here.
5. **Closures.** 41 by the five-tile path lemma (`Paths.md`, PDF pages 7–8), 4 by
   coupled paths with 290 integer certificates (`grid/Proof.md`), 1 by the corner
   argument (`corner/Proof.md`), 16 by native geometry: tighten 5, cap 2 and squeeze 1
   purely; and fine-path 4, coordinate 2 and partition 2 after path steps.

The path lemma, as this review re-derived it: if every step of a five-tile path is
separated by a forward longitudinal edge normal, each arm has a slope bound e over its
tiles and the switch partner with G(e) = (1 − 3e/2 − e²/2)/(1 + e²)² > 0, the arm’s
range of offsets Y is at most G(e), and each tile has F(z)/2 ≤ Y ≤ 1 − F(z)/2 with F(z)
= √(1 + z²) − 1, then the wall and step inequalities summed along the path contradict
strictness.
The bound on the switch partner’s slope is the correction of version 2.1, and
this review’s checker applies it.
The three lower offset tests of `Paths.md` (Y ≥ z²/4 from the polygon; the line through
the centre, with 0.208 above 1/√2 − 1/2; and the perpendicular arm, sound when e ≤ 0.44
and the transverse spread U ≤ 1/2 − a²/4) were each re-derived before use.

## What This Review Decided With Its Own Programs

Five programs, CPython 3.14.7 standard library only, exact `fractions.Fraction` and
integers, run with `-I` from outside the source’s directory, importing nothing from the
source or from this repository’s packages.
They and their receipts are in the packet.

**D1, `r1227_orbits.py`.** The 44 marks from the statement; the 8 isometries of the
board, each checked to map the 44 marks onto themselves (four keep the colours, four
exchange them); orbits of ordered pairs of 20-subsets by explicit enumeration and by
Burnside’s lemma: 53,361 pairs, 6,787 orbits, sizes 1: 3, 2: 11, 4: 212, 8: 6,561, the
two counts equal. Probe: each of the 76 mask pairs named in `results/decisions.json` and
`results/case-index.csv` is the least pair of its orbit, red mask first, bit i for mark
i in (x, y) order (0.5 s).

**D2, `r1227_cover.py`.** Two certified methods written from the mathematics.
*Row chords* near the axes: a horizontal line within r = (c + s)/2 − cs of the centre
meets the closed tile in a chord of length at least one, and a chord of length one in
[0, 5] contains a mark of every row here, so the five rows cover the band of centre
ordinates [(c + s)/2, 5 − (c + s)/2] when 2r exceeds the row spacing 0.8. On t =
tan(θ/2) in [0, 97/1024] the least radius is 0.400566 and on [847/1024, 1] it is
0.400693. *Midpoint frame* between: on an interval of t of width δ, every tile contains
the concentric square of half-side 1/(2(1 + δ)) in the frame of the midpoint direction,
and the board of feasible centres in that frame lies in the union of the shrunken boxes
about the marks, checked on closed strips; 64 intervals, none needing bisection.
The blue claim follows from the exact quarter turn, and the middle range was also run on
blue directly (0.4 s).

**D3, `r1227_paths.py`.** On the 65 supplied enclosures, every one of the 58 path steps
of `results/decisions.json` (27 with two paths sharing a switch pair, 31 with one): the
tiles distinct and ordered; every non-switch step forced over every pair of live bins
(forward, and transverse separation impossible, max over u in [0, a] of (y + u x)² − (1
\+ u²) ≤ 0, exactly); for one path the switch step forced too, for two paths one per
axis with the same unordered switch pair; per arm the slope bound with the switch
partner, G(e) > 0 (largest e 0.3203) and the range of Y at most G(e); and per tile and
live bin the upper test and a lower test.
Of 3,247 tile-bin lower tests, 2,453 pass the first test, 736 the line through the
centre, 58 the perpendicular arm.
All 41 path branches and the 17 path steps inside the 8 mixed branches are decided,
conditional on the enclosures (3.2 s).

**D4, `r1227_corner.py`.** The 38 numeric inequalities of `corner/Proof.md` in exact
rationals, with square roots bounded by integer square roots and sine, cosine and
arctangent by alternating Taylor sums.
The tightest margins are √2 − 3/2 − 0.016 = −0.10179 > −0.102 and the secant slope of
sin u + cos u − 1 on [0.063, 0.454], 0.70662 > 0.705. Against enclosure `90f1e394...` in
untransposed coordinates the measured maxima of Y are 0.414, 0.087, 0.433, 0.088 and
0.421 for tiles 2, 7, 9, 14 and 19, and of the absolute slope 0.75, 0.094, 0.125, 0.125
and 0.189, all within the table; Y₂ ≥ −0.000063 > −0.016; tile 2’s slope is at most
0.459 where Y₂ can be below 0.15; and x₆ ≥ 2.087, so the exception at x₆ < 2.070 does
not arise in these coordinates.
The transposed table and the remaining enclosure-derived bounds were not checked by this
program (W4); the source’s `corner/check.py` checks both and passed in the replay (under
0.1 s).

**M1, measured only.** The 141 point sets of `data/moves.txt` (the base and 68
single-mark moves) and `data/racks{6,14,50,500}.txt` (72 sets of 22 or 23 points), each
exactly at the 257 angles t = k/256 and quarter-turned at the same angles: no uncovered
square. A sample, which decides nothing between the angles (164 s).

## Controls

Stated in `controls-plan.json` and frozen with the plan, before any run.
`r1227_selftest.py` runs them all.

| Id | Control | Expected | Result |
| --- | --- | --- | --- |
| K-O0, K-O1 | The census; Burnside against enumeration | 6,787 and the sizes; equal | as planned |
| K-O2 | Only the four colour-keeping isometries | count differs | 13,453 orbits |
| K-O3 | Fifth row at 4.2, no reflection symmetry | not every isometry acts; only those are used | 2 act (identity, anti-diagonal); 26,796 orbits |
| K-C0, K-C0b | Base set; blue is the quarter turn | covered; true | as planned |
| K-C1 | Each of the 22 red marks removed | refused, with an exact uncovered square | 22 of 22 |
| K-C2 | Tile side 999/1000 | refused with a witness at θ = 0 | centre (1/2, 999/2000) |
| K-C3 | Board side 5001/1000 | refused with a witness | centre (9001/2000, 1/2) |
| K-C4 | Mark (2, 0.9) moved to (2.2, 0.9) | refused with a witness | centre (8/5, 1/2) |
| K-P0 | The path closures as recorded | 41 decided | 41 of 41; 58 of 58 steps |
| K-P1 | One tile shifted 0.3 across the path | refused | **not as planned:** 47 of 58 still decided |
| K-P1s | One tile stretched 1/2 each way across the path | refused | 0 of 58 |
| K-P2 to K-P5 | A tile dropped; M raised by one; a live bin straddling π/4; the arms exchanged | refused | 0 of 58 each |
| U-chord, U-midpoint, U-strips, U-intervals, U-G | The lemmas the checkers rest on, at exact sample points | hold | as planned |

Every witness square was checked exactly to lie in the board and contain no mark.
K-P1 was not a sharp control: a tile pushed 0.3 into its neighbour’s row can still
satisfy every hypothesis of the lemma, so the contradiction stands; the plan’s
expectation was wrong, not the checker.
K-P1s is its replacement, added before any program of the source was read.

## The Source’s Checkers, Read and Replayed

Read after the findings freeze: `audit-notes.md`, `reproduce.py`, `run.py` (build
flags), `cover_all.py`, `angle.py`, `marks_cover.py`, `marks_endpoint.py`, `paths.py`,
`corner/check.py`, `quick.py`, `controls.py`, and of the C++ `src/angle.hpp`,
`src/convex.hpp`, `src/propagate.hpp`, and the call sites of the lattice intersection in
`src/joint_routines.hpp`, `src/combine.cpp`, `src/turns.cpp`, `src/matching.inc` and
`src/refinement.inc`. Not read: the rest of `matching.inc` and `refinement.inc`,
`slices.inc`, `endpoint_chords.inc`, the closure programs (`tighten`, `cap`, `squeeze`,
`trim`, `stripe`, `combine` and `turns` beyond `unite`), `grid/*.py`, `finish.py`,
`refine.py`, `shortcut.py`.

No source program fetches over the network; the subprocesses are `g++` and the folder’s
own tools and scripts.
Native builds are `g++ -O3 -std=c++17 -ffp-contract=off`, without fast-math;
`EXPANDED_HALF` is never defined, so tiles keep half-side 500,000 micro-units
(`src/propagate.hpp:6`, and `src/joint_routines.hpp:6` asserts it).

**What the native arithmetic does, as read.** Coordinates are integer micro-units in
`long long`, with `__int128` for products that can overflow.
Three conventions carry the soundness, and each call site read keeps to them (all of
`safe`’s, those in `refinement.inc` by their text matching `matching.inc`):

- *Outer sets* (the centre domains) are cut exactly, and each crossing point is replaced
  by every corner of its enclosing lattice cell (`enclose`, `src/convex.hpp:85`; `cut`,
  line 95; `noninterior_hull`, line 129, which removes only the open interior of an
  obstacle). The result can only grow.
- *Inner sets* (the seeds, the region a tile is certain to cover whatever its pose, and
  the obstacles) come from `safe` (`src/convex.hpp:176`, 241): a floating-point clip
  proposes points, and only lattice points that satisfy every half-plane in integers are
  kept. The result can only shrink, which is the sound direction for a set that is
  removed or relied on as covered (F6).
- *Angle bins* are uniform in t = tan(θ/2) with exact rational cosines; the wall offset
  is the floor of the smaller endpoint value of (c + s)/2, which is concave
  (`src/angle.hpp:10`); the outer and inner squares of a bin are its endpoint values in
  the midpoint frame, rounded outward and inward with two micro-units of slack (line
  25). Support functions of a tile on the grid rays are concave between rays, so their
  minimum over a bin is at its ends.

Two tiles’ seeds that merely touch already contradict strictness (`meets`,
`src/convex.hpp:108`), which is correct.
`contacts::forbid` (`src/propagate.hpp:70`), the obstacle that one tile’s possible poses
cast on another’s centre, was read but not proved (F7).

**Covers.** `cover_all.py` quotients the 141 sets to 41 classes and proves each and its
mirror over t in [0, 5/12]: a polynomial arrangement argument on [0, a]
(`marks_endpoint.py`) and integer fixed-frame slabs beyond (`angle.py`, which rounds the
strip ranges outward and the radius and centre margin inward).
It agrees with D2 on the base set by a different method, and with M1’s sample
everywhere.

**Paths.** `paths.py` tests the same hypotheses with per-tile outer boxes over all bins,
in integers with slopes in thousandths.
Its transverse test evaluates only at the largest slope, which is valid because it also
requires the longitudinal extent to reach that slope, making (y + u x)/√(1 + u²)
increasing on the range; this review checked that step by hand.
The two programs share only the enclosure files and the path records.

**Replay.** `reproduce.py ../audit --jobs 2`, from a fresh copy, under CPython 3.14.7
and g++ 13.3.0:

| Stage | Last line of its log | Wall |
| --- | --- | ---: |
| covers | `PASS all 41 representatives, 141 uses`; `PASS 53361 ordered mask pairs, 6787 orbits` | 3 s |
| stage1 | `completed 6787 enumerated 8400 pending 594` | 291 s |
| stage2 | `Open 88 of 594` | 136 s |
| endpoint | `PASS all requested outcomes match`, over 88 cases | 233 s |
| final | `PASS 62 branches for 47 assignments. No open assignments.` | 336 s |
| all | `PASS through final in 998.898 seconds`, 1,377 CPU-seconds | 999 s |

The regenerated `decisions.json` is byte-identical to the supplied one (`769bbb00...`),
and all 65 supplied enclosures were regenerated byte for byte, so D3 holds for the
replayed enclosures too.
Then `quick.py --dense --jobs 2` printed
`PASS 290 integer certificates, 58 paths and both corner orientations` in 2 s;
`controls.py` rejected its five corruptions and printed `PASS negative controls`; and
`grid_digest.py` printed `PASS 290 certificates, 76814 rows, 4410 used`. The copy’s
`SHA256SUMS` still passed after the replay.
The issue’s 13.5 minutes on two cores compares with 16.6 minutes here, on a machine
shared with other lanes.
The sanitizer build (`run.py --sanitize`) and `tests/changes.cpp` were not run.
During the replay the session’s proxy refused three connections to `cafe.github.com`; no
program of the source contains network code, so they are not attributed to it.
The logs are in the packet’s `replay/`.

## Trust Boundaries

| Component | Checked by | Shared with the source |
| --- | --- | --- |
| Base cover (D2) | this review’s program and the source’s `cover_all.py` | the marks only |
| Auxiliary covers | the source’s `cover_all.py`; this review’s sample | the point files |
| Orbit census (D1) | this review’s program and the source’s `orbits.py` | the marks only |
| Matchings, screens, reductions to 62 branches | the source’s C++ only | everything |
| Enclosures | the source’s C++ only | everything |
| Path closures (D3) | this review’s program and the source’s `paths.py` | the enclosures and the path records |
| Grid closures | the source’s `grid/` and `quick.py` only; rows from `grid/localLP.py` | everything |
| Corner closure | the source’s `corner/check.py`; this review’s program for the numbers and the untransposed table; the argument read here | the enclosure |
| 16 geometric closures | the source’s C++ only | everything |

## Findings

| Id | Grade | Where | Finding |
| --- | --- | --- | --- |
| F1 | note | the whole argument | The steps this review decided (D1–D4) are sound as stated, and agree with the source. |
| F2 | note | `corner/Proof.md`, table; `corner/check.py:43` | The table’s bounds are looser than the enclosure in untransposed coordinates (Y₉ bound 0.701 against 0.433 measured). A bound above the maximum is valid; the slack may serve the transposed version. |
| F3 | note | `corner/Proof.md`, virtual wall term and secant slope | Two margins are small, 2.1 × 10⁻⁴ and 1.6 × 10⁻³, and both hold exactly. |
| F4 | note | `src/angle.hpp:50`–96 | The nearest-mark labelling keeps ties (non-strict comparisons), so every packing has a label pair whose region contains it. This answers the lane’s frozen question about ties. |
| F5 | note | `src/propagate.hpp:6`, `src/joint_routines.hpp:6` | The tile-expansion option is compiled out in every build the replay uses. |
| F6 | note | `src/convex.hpp:176`, 241 and its call sites | `safe` returns an inner lattice approximation. It is used only for seeds and obstacles, where inner is sound; nothing but reading enforces that, and a future call on a centre domain would be unsound (question A1). |
| F7 | **major** | `src/propagate.hpp:70` (`contacts::forbid`), `src/matching.inc`, `src/refinement.inc` | The reduction from 8,400 bijections to 62 branches, every enclosure, and the 16 geometric closures rest on about 3,000 lines of C++ with no independent check. Nothing wrong was found in what was read; the obstacle construction, the heart of every screen, was read without a proof. Until an independent implementation (W1) agrees, the bound cannot be registered as proved. |
| F8 | note | issue #1227 | The producer’s software is by GPT-6.3 Astra, its replay and audit by Claude; this reviewer is Claude. The checks here share no code with the producer, but this review is not of a different family from the producer’s auditor. |
| F9 | note | `README.md:52` | The README says the quick modes do not establish coverage, the enclosures or the eight purely geometric closures; that matches what they do. The issue’s “16” and the README’s “eight” are consistent: 8 purely geometric, 8 after path steps. |
| F10 | note | custody | 0 of 149 files match a pinned `Mira-Cult/math` blob; 7 match the author’s own #1055 members. |

Of the three questions frozen before the code was read, F4 answers the one about ties.
The enclosure’s inner polygon is not used by this review’s checkers and was not traced
in the code. In the 8 mixed branches, `results/decisions.json` interleaves the 17 path
steps with native splits and refinements (slices, sectors, tails, fine bins): each path
step closes a sub-case a native step made.
This review decided the path steps; the splits, the refinements and any sub-case closed
natively rest on the C++.

## Things That Did Not Go to Plan

- **K-P1 was not a sharp control** (above).
  K-P1s replaced it before the checker freeze.
- **The perpendicular-arm test was added after the first run.** The plan said a branch
  needing it would be reported undecided.
  The first run left 14 of 58 steps undecided, all in near-axis bins; the lane
  re-derived the test from `Paths.md` and implemented it before the checker freeze, and
  all 58 then passed.
- **The enclosure format was first misread**, taking a polygon line’s count as the
  number of integers rather than of vertices; the reader’s own check caught it before
  any result.
- **The key probe first counted 12 tile pairs** from `case-index.csv` as mask pairs; it
  now counts only values with 20 of 22 bits set, and reports the 12 it ignores.
- **The findings file says “about 05:03 UTC”**; its commit is at 05:01:36Z, which is the
  record.
- **The first replay attempt did not start**, because `/usr/bin/time` is not installed;
  no source program ran.
  The replay was rerun with the shell’s timer.

## Questions for the Owner

- **O1, registration.** Should s(20) = 5 wait for W1, an independent implementation of
  the enclosure propagation and screens?
  This review recommends it.
- **O2, independence.** The producer’s audit was done with Claude, as was this review.
  Should a lane of another family read the C++?
- **O3, provenance.** Is the README’s statement of no Mira-Cult dependency enough for
  the record, or should the author state the provenance of `src/`?

## Questions for the Author

- **A1.** Is there a test that would fail if `safe` were applied to a centre domain?
  Each call read here is correct, but the direction of rounding is a convention, not a
  type.
- **A2.** A written derivation of `contacts::forbid`, the three right-hand sides of each
  ray’s half-plane, would let a reviewer check the obstacle without reconstructing it
  from the code. Is there one?
- **A3.** Does the transposed corner case need the table’s 0.701 for tile 9?
- **A4.** Could the grid rows be described precisely enough to regenerate without
  `grid/localLP.py`, so the 290 certificates can be checked against independent rows?

## Significance

**S5 confirmed.** The score is of the claim: if correct, it settles s(20), which
[`packing/frontier/n-020.md`](../../../packing/frontier/n-020.md) records as open, with
a verified lower bound of 4.91274373 against the grid’s 5. An exact value for an open n
is a major resolution in the rubric’s sense, and S4 would understate it.
Whether the claim holds is what V and C record, and this review leaves it undecided.

## Verdict

**Not decided; held, with no blocking finding.** The cover, the orbit census, the 41
path closures on the supplied enclosures and the corner argument’s numbers are decided
here, independently re-implemented by a Claude agent from the proof text, on software
the issue says was produced with GPT-6.3 Astra.
The source’s full replay passes, replayed only.
The enclosures, the reductions to 62 branches, the grid certificates and the 16
geometric closures rest on the producer’s code alone.

### Held Work

**W1, enclosure propagation and screens.** *Claim:* the reductions to 47 assignments in
62 branches, and each branch’s enclosure.
*Run:* a second implementation of the nearest-mark regions, seeds, obstacles and
propagation, from a written specification, compared with the source’s 88 assignments, 62
branches and 65 enclosures.
*Cost:* days of work; the runs are minutes per pair.
*Budget status:* above this lane’s budget.
*Possible subset:* one mask pair end to end, such as `2097119_3145725` (20 s in the
source). *Depends on:* question A2. *Done when:* both implementations agree on every
branch, or a disagreement is explained.
*Machine note:* none.

**W2, grid certificates.** *Claim:* the 4 grid closures.
*Run:* rows regenerated from `grid/Proof.md` and the four enclosures without
`grid/localLP.py`, then the 290 multiplier vectors checked.
*Cost:* hours of work, seconds to run.
*Budget status:* above this lane’s time.
*Possible subset:* one certificate.
*Depends on:* question A4. *Done when:* every certificate checks against independent
rows. *Machine note:* none.

**W3, auxiliary covers.** *Claim:* the 41 classes of auxiliary sets cover.
*Run:* a near- axis argument for sets with broken rows (D2’s chords need full rows) and
the midpoint frame elsewhere.
*Cost:* hours of work, minutes to run.
*Budget status:* above this lane’s time.
*Possible subset:* the 68 single moves.
*Depends on:* nothing.
*Done when:* all 41 classes decided.
*Machine note:* none.

**W4, corner premises.** *Claim:* the transposed table and the enclosure-derived bounds
of `corner/Proof.md`. *Run:* D4 extended with the relabelling.
*Cost:* under an hour of work, seconds to run.
*Budget status:* within budget; not done for time.
*Possible subset:* none needed.
*Depends on:* nothing.
*Done when:* both coordinate choices decided.
*Machine note:* none.

## What I Ran

All programs under CPython 3.14.7 (`packing/.venv/bin/python3`); this review’s own with
`-I` on the standard library alone.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1227_orbits.py` with `--keys` | `ORBITS pairs=53361 isometries=8 orbits=6787 burnside=6787 ... keys=76/76` | 0.5 s |
| `r1227_cover.py base` | `COVER base red covered=True ... middle_leaves=64 failed=0` | 0.4 s |
| `r1227_cover.py sets` | `COVER-SAMPLE sets=141 angles=257 sets_with_failures=0` | 164 s |
| `r1227_paths.py` | `PATHS mutation=None steps=58/58 path_branches=41/41` | 3.2 s |
| `r1227_corner.py` | `CORNER numeric=38/38 table_untransposed_ok=True` | 0.1 s |
| `r1227_selftest.py` | `SELFTEST rows=23 not_as_planned=['K-P1']` | 45 s |
| Development runs before the freeze |  | about 3 min |
| The source’s `reproduce.py --jobs 2` | `PASS through final in 998.898 seconds` | 1,377 s |
| The source’s `quick.py --dense`, `controls.py`, `grid_digest.py` | as above | about 3 s |

About 30 CPU-minutes in all: about 7 for this review’s own checks, against a cap of one
CPU-hour, and 23 for the replay, which the source priced in minutes.

## Comparison With the Review of #1055

Disclosure: before the findings freeze this lane knew only the title of
[the review of #1055](review-2026-12-07-de-winter-1055-restricted.md) and that seven
files are shared with #1055’s archive.
That review, by another lane on 7 December, decided three restricted sub-claims at n =
20 in pure Python and blocked the unrestricted bounds 4.95 and 4.99755 because their
native code embedded Mira-Cult files of unknown licence; it built and ran no C++. This
review built and ran the s20 C++, which matches none of those files.
The two reviews do not overlap in what they decide: the restricted theorems there are
not used by the s20 argument, and nothing here conflicts with them.
The shared mark files `data/moves.txt` and `data/racks*.txt` are the auxiliary covers of
this proof (M1).

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness,
result or request record.
For the import lane: the subject is the folder at the pin; decided parts and the held
work are above, and the receipts are in the packet’s `out/`.

## Addendum (W1–W4 Independent Clean-Room Re-Implementation, 2026-12-15)

A follow-up clean-room validation pass executed held work **W1** (both assignment
coverage **W1a** and elimination certificates **W1b**), **W2** (grid enclosures,
tridiagonal matrices, regenerated inequalities, and 289 Farkas contradictions), **W3**
(base cover, all 28 displaced covers, and all 141 auxiliary covers), and **W4** (corner
row 6431 in both coordinate frames) against Joost de Winter’s follow-up specification
and certificate packages in `JoostdeWinter/square-packing` (MIT licence, `LICENSE`
SHA-256 `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`), pinned at
commit `b08122894e1d09341ef4ee4f6822236aba6105f9` (and verified identical on the
specification and certificate inputs at `2ee1f4d07709e93d91789fa3e2fbe31f39694b8d` and
`HEAD` `26cae5615049df8cbdac6ca3acbe733291d04355`). **Major Finding F7 and all four held
work items (`W1`, `W2`, `W3`, `W4`) are now CLOSED.**

**Reviewer independence (F8 / O2):** This addendum was executed by **Gemini** (Google
DeepMind), an AI system family distinct from both the proof producer (OpenAI GPT-6.3
Astra) and the producer’s auditor / 13 December reviewer (Anthropic Claude).
It remains an AI verification record, not a human oversight record.
Zero third-party source or data files are copied into Git; all inputs are referenced
strictly by commit SHA and SHA-256 digest:

| Pinned input (`JoostdeWinter/square-packing`) | SHA-256 |
| --- | --- |
| `s20_w1_review/v3/assignments.txt` (8,400 listed rows, $L$) | `8880b7655d9bcb84940789d47edba7ba2e21d61df5d4716810f390734fb117a2` |
| `s20_w1_review/v3/proofs.txt` (8,363 `v3` certificates) | `ba159d1fa966e41372c746667d30d97351dc9ac641b8a9f8ac46b817834fb63d` |
| `s20_w1_review/37-cases/assignments.txt` | `66f27473ca388e91b175437a1ab31151514f3b8173cc227c0727d28503aa15cd` |
| `s20_w1_review/37-cases/proofs.txt` (26 certificates) | `311bbfebe225049208986b6a2b3d2111776db73d3b06814decb8a03bfb19d91f` |
| `s20_w1_review/11-cases/assignments.txt` | `4001fbd9627c11fe5c0b2a6e5f3634a89484db7c1a9462a716c5a58e0eb591ce` |
| `s20_w1_review/11-cases/proofs.txt` (11 certificates) | `217e2ff003e65048c757a73cd70efcf74c2fb8cef753a361c3ed4fccbc227ddd` |
| `s20_w1_review/11-cases/grid/1608.json` | `74cb048b6dddbe72a25f26a9387c1cb337514c6a8b68f9264b4b9cc7c5b714e5` |
| `s20_w1_review/11-cases/grid/2079.json` | `56239f1776fc75d4d6257d4883231dbb84347608037874ae0d17043277a3ea75` |
| `s20_w1_review/11-cases/grid/3353.json` | `adc9ef70b7fbc22c7b127ea85febdfaf7793defdf78b61227ebeea4b122e0abd` |
| `s20_w1_review/11-cases/grid/6420.json` | `c9c3e7efbf57c4bb827c549d68e1cb5fd6786efca5a688fc0e4125e095fc1c57` |
| `s20_w1_independent/W1a/W1a_coverage_check.zip` | `0259f6429d0ccd7173de928045474cb3c62b51ec098ff44c2ad1b591e47b68e2` |
| `s20_w1_independent/W1b/w1b_verifier_frozen.zip` | `b31f616bb3a7c619ec7823ccda685307f519edf25208995a7f18612388d5c4cc` |
| `s20_w1_independent/W1a/priority403.csv` | `09e73a8e84202107d2755336d0915e90c5c249bb4564b60d769548927839ad01` |

### Independent Clean-Room Implementation

From the written mathematical specifications alone (`COVERS.md`, `v3/PROOF.md`,
`v3/Paths-v2.md`, `37-cases/PROOF.md`, `11-cases/PROOF.md`, `11-cases/PATHS.md`,
`rows/Grid-rows.md`, `11-cases/grid/Proof.md`, `11-cases/grid/Corner.md`, and the `W1a`
mathematical brief), without reading or copying any author `.cpp`, `.hpp`, or `.py`
verification code, we wrote five standalone first-party programs in
[`packing/resources/web/de-winter-1227-review-2026-12-13/programs/`](../../../packing/resources/web/de-winter-1227-review-2026-12-13/README.md):

1. **`w1_covers.cpp` (C++17, exact `__int128` polynomial arithmetic):** moving-frame
   polynomial rectangle-subtraction cover prover over $t = \tan(\theta/2) \in [0, 1]$
   for the base cover, all 28 single-mark displacements used by `W1a`/`W1b`, and all 141
   auxiliary point sets from `s20_proof/data/{moves,racks*}.txt`, in both red and
   quarter-turned blue orientations.
2. **`w1b_geom.hpp` and `w1b_verify.cpp` (C++17, exact `__int128`):** standalone
   outer-polygon kernel (outward floor/ceil unit-box crossing hulls, exact rational
   half-angle grids `32..512` including the piecewise-linear nonuniform map for
   `120/240/480`, exact $O(g)$-per-bin source-projection caching cross-checked against
   brute-force $O(g^2)$ contraction, unit and variable chord sweeps, displaced-mark
   disjunctions, five-tile path terminals with all three offset tests, coordinate/gap/
   angle splits, grid refinements, and `Q` extrema export) that verifies elimination
   certificates starting strictly from the raw assigned marks, with zero imported
   enclosures.
3. **`w1a_coverage.cpp` (C++17, exact `__int128`):** standalone $D_4$ orbit census
   (explicit enumeration cross-checked against Burnside’s lemma), single-color outer
   profiles on $g = 20$ for all 231 red masks (blue by exact quarter-turn), exhaustive
   MRV perfect-matching enumeration across all 6,787 canonical representatives with zero
   stabilizer pruning, and a five-stage sound outer-enclosure filter (`Stage A` through
   `Stage E`: `g = 10, 20, 32, 64` with chord sweeps, displaced-mark disjunctions, and
   depth-3 coordinate bisection) compared against $L$ only after enumeration completes.
4. **`w1_grid_corner.py` (CPython 3.14.7 `-I`, standard library `fractions.Fraction` and
   `math.isqrt` only):** standalone verifier for the four coupled grid rows (`1608`,
   `2079`, `3353`, `6420`) and corner row `6431`, consuming solely our own
   `w1b_verify.cpp`-regenerated `Q` enclosures.

All three C++17 binaries compiled cleanly with Apple Clang (`arm64`) under both
`-std=c++17 -O3 -Wall -Wextra` (zero warnings) and
`-std=c++17 -O2 -g -fsanitize=undefined,address` (`out/w1_ubsan_smoke.log`, exit 0, zero
sanitizer findings across covers, `W1a` census/positive control/30 reps, all 10 `W1b`
tamper controls, `v3` rows `464/5063/5326/5782`, and `37-cases` row `3102`).

### Clean-Room Verdicts Across Every Component

| Component | Clean-room verdict | Key metrics & receipts | Wall / User CPU (`-O3`) |
| --- | --- | --- | --- |
| **W3 Covers** (`w1_covers.cpp`) | **PASS (100%)** | Base red & blue pass (`16` & `9` intervals); **28/28** displaced red & blue pass; **141/141** auxiliary sets from `s20_proof/data/` red & blue pass (`max_depth = 9`); `out/w1_covers_receipt.json` | `0.49 s` / `0.49 s` |
| **W1a Assignment Coverage** (`w1a_coverage.cpp`) | **PASS ($A \subseteq U_{\text{ours}} \subseteq P_{403} \subseteq L$)** | 53,361 pairs $\to$ **6,787** $D_4$ reps (`1:3, 2:11, 4:212, 8:6561`, Burnside equal), zero stabilizer pruning; `Stage A` `44,108` $\to$ `B` `7,407` $\to$ `C` `1,681` $\to$ `D` `578` $\to$ `E` **`161` survivors across `134` reps** (`125` in `v3`, `25` in `37-cases`, `11` in `11-cases`); **161/161** in $L$ and in `priority403.csv` (`0` outside $L$); `out/w1a_coverage_receipt.json` | `79.3 s` / `9.45 min` |
| **W1b `v3` Priority & W1a Survivors** (`w1b_verify.cpp`) | **PASS (366/366 & 125/125)** | All **366/366** `v3` rows of `priority403.csv` eliminated (`349` strict exact-step, `9` early-empty via sound rounding, `8` closed within $\le 3$ sound sweeps; all 7 `v3` split rows `7/7` strict); all **125/125** `v3` rows of $U_{\text{ours}}$ eliminated (`120` strict, `3` early-empty, `2` extra-sweep); `out/w1b_v3_priority403_receipt.json`, `out/w1b_v3_ours161_receipt.json` | `73.9 s` / `3.11 min` |
| **W1b `37-cases`** (`w1b_verify.cpp`) | **PASS (26/26 strict)** | **26/26** eliminated strictly (zero failures, zero no-ops); `out/w1b_37cases_receipt.json` | `53.8 s` / `3.39 min` |
| **W1b `11-cases`** (`w1b_verify.cpp`) | **PASS (11/11 strict)** | **11/11** strict (zero failures, zero no-ops): 6 closed geometrically/by paths (`3385, 5046, 5619, 6543, 6723, 6741`) and 5 regenerated `Q` enclosures exported (`1608, 2079, 3353, 6420, 6431`); `out/w1b_11cases_receipt.json` | `132.2 s` / `8.68 min` |
| **W2 Grid Closures** (`w1_grid_corner.py`) | **PASS (4/4 cases, 289/289 Farkas)** | On our own `Q` exports: all B1 premises hold; **1,024/1,024** tridiagonal Schur-pivot matrices positive-definite; **76,606** inequalities regenerated with exact SHA-256 `0877c690033850e8f25dfd6d1f6015f777b64575cdfc368809ae84d59cc50037` matching `rows/Grid-rows.md`; **289/289** positive-integer Farkas contradictions pass (`64 + 96 + 48 + 81`, 4,233 entries); `out/w1_grid_corner_receipt.json` | `1.9 s` / `1.8 s` |
| **W4 Corner 6431** (`w1_grid_corner.py`) | **PASS (both frames)** | On our own `6431` `Q` export: derived transposition relabelling `per` swapping `7 <-> 9`; **25/25** analytic inequalities certified in exact rational/Taylor bounds; all table, pose, 5-strip, and horizontal-chain bounds pass in **both** frames (untransposed $Y_9 \le 0.350054$, $Y_2 \ge -0.000509$; transposed $Y_9 \le 0.349860$, $Y_2 \ge -0.001025$; $x_6 < 2.070$ exception does not arise in either frame); confirms A3 ($0.3501 < 0.433 \ll 0.701$); `out/w1_grid_corner_receipt.json` | (included above) |
| **Total clean-room `-O3` proof run** | **COMPLETE** | End-to-end independent clean-room proof of $s(20) = 5$ (plus `9.2` CPU-min UBSan/ASan smoke test, `33.9` CPU-min total) | **`~5.7 min` / `~24.7 min`** |

### Positive, Negative, and Tamper Controls (42/42 Refused, 1/1 Positive Survived)

Every control ran on the clean-room verifiers and matched its required outcome:

| Suite | Controls | Result |
| --- | --- | --- |
| Covers (`w1_covers.cpp`) | 22 single-mark deletions; shrunk tile (`999/1000`); enlarged board (`5001/1000`); mark `(2, 0.9)` moved to `(2.2, 0.9)` | **25/25 REFUSED** |
| Coverage (`w1a_coverage.cpp`) | Positive control: explicit 20-square $4 \times 5$ packing at side `5.0000001` (20 distinct nearest red & blue marks, zero other-mark violations); negative control: drop 1 survivor from $L$ | **1/1 SURVIVED**; **1/1 REFUSED** (`outside_L = 1`) |
| Certificates (`w1b_verify.cpp`, `C1`–`C10`) | Truncated `v3` row 1 (`C1`); wrong target tile (`C2`); trailing token (`C3`); missing split child on row 5063 (`C4`); corrupted path tile (`C5`); missing gap children on row 5782 (`C6`); premature `E` on row 3102 (`C7`); tampered path tile on row 3324 (`C8`); `Q` disallowed (`C9`); non-increasing `T` partition (`C10`) | **10/10 REFUSED** (`out/w1b_controls_receipt.json`) |
| Grid & Corner (`w1_grid_corner.py`) | Grid `6420`: drop strict row (`GC1`), zero weight (`GC2`), enlarge box (`GC3`); Corner `6431`: push $Y_9 > 0.701$ (`CC1`), push $Y_2 < -0.016$ (`CC2`), activate bin 110 on tile 7 with $a_{\max} = 1 > 0.16$ in transposed frame (`CC3`) | **6/6 REFUSED** (`out/w1_grid_corner_receipt.json`) |

### Resolution of Author Questions (`A1`–`A4`) and Updated Verdict

- **A1 & A2:** Answered by the author’s 13 December supplement (`c55e2ef7`, dedicated
  `safe` regression test and `Obstacles.md` derivation) and bypassed entirely by our
  clean-room `__int128` verifier, which uses neither `safe` nor `contacts::forbid`.
- **A3:** Independently confirmed on our regenerated `6431` enclosure: $\max Y_9$ is
  `0.350054` (untransposed) and `0.349860` (transposed), well below `0.433` and `0.701`.
- **A4:** Independently closed by `w1_grid_corner.py`, which regenerates all 76,606 rows
  solely from `rows/Grid-rows.md` and our own `Q` exports and reproduces the exact
  SHA-256 digest `0877c690...c50037`.
- **Updated verdict on $s(20) = 5$ (`T-397`, `S5`):** **Confirmed, independently
  re-implemented clean-room (`V3/C3`).** Together with the trivial $4 \times 5$ grid
  upper bound ($s(20) \le 5$), every logical and computational step — base and 28
  displaced covers (plus all 141 auxiliary covers), $D_4$ orbit census, exhaustive
  matching enumeration without stabilizer pruning
  ($A \subseteq U_{\text{ours}} \subseteq
  P_{403} \subseteq L$), elimination of all 161/161 clean-room W1a survivors and all
  403/403 priority assignments (including all 26 `37-cases` and all 11 `11-cases`),
  independent regeneration of all five `Q` enclosures, all 1,024 grid matrices and 289
  Farkas contradictions, and both coordinate frames of corner row 6431 — is now
  independently verified clean-room with zero remaining blockers.
  All 16 pre-existing frozen digests in `frozen/*-digests.txt` remain untouched and pass
  `16/16`. Registration and promotion of `T-397` from `V0/C1` to `V3/C3` (and moving
  `packing/frontier/n-020.md` from `open` to `proved`) belong to the separate import
  lane.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
