# Blind Stage 4 Review Plan: Issue 1314 (Gold14526, n = 28: Lower Bound, Centre-Only Stability, Near-Axis Restriction)

**Lane:** `lane-r1314` (bead `think-p926`). **Frozen:** 2026-12-17 UTC, with no file of
`squares28-574670.zip` obtained. This lane does not try the attachment link: the session's
proxy has refused that host before, and another lane tries it once. This is therefore a
first pass from the issue text and from what `main` holds, in the form of the first pass
on issue 1287.

## 1. What Was Read Before This Freeze

- Issue 1314's title, body and comment list (zero comments), kept as
  `programs/issue-1314.json` and `programs/issue-1314-comments.json`.
- This repository on `main` at `b723d2d193`: `AGENTS.md`; the reviews of issues 1260 and
  1287 (`docs/project/reviews/review-2026-12-15-gold14526-1260-n28-lower-and-isolation.md`,
  `review-2026-12-16-gold14526-1287-n18-n19-lower.md`); the packet of the 1260 review
  (`out/premises-and-probe.json`, the head of `programs/r1260_cover.py`,
  `programs/source-files.json`); the packet README and plan of the 1287 review; the
  frontmatter of `packing/frontier/n-028.md`; the register entries `T-422` and `T-423`;
  the angles of `packing/witnesses/known-best/n-028.yaml`.

Not read, because not obtained: every file of the attachment, including `parallel.md`,
`lower/PROOF-EN.md`, `lower/refine.py`, `lower/rectangles.txt`, both checkers and the
stability programs.

**One thing done before this freeze, said plainly.** Claim C is a self-contained
statement, and this lane worked out its own proof of it from the statement alone before
writing this plan. That proof is section 4 below in outline and the review in full. It
owes nothing to `parallel.md`, which this lane has not seen.

## 2. Claims Under Review

Model: 28 closed unit squares (tiles), each independently rotated and translated, with
pairwise disjoint interiors, inside a closed axis-parallel square of side `L`; `s(28)`
is the least such `L`.

- **Claim A.** `s(28) > 57467/10000`. Route as stated: a measure of 7,068 rectangles
  (the completion under the eight board symmetries of 3,074 input rows), total mass
  27.9999756056808, obtained from the issue-1260 table by changing 2,938 supports and
  keeping every mass; two integer C++ checkers show every unit square inside
  `[-0.00085, 5.74585]^2` captures at least one unit of mass.
- **Claim B.** Around Ellsworth's 2025 packing of side `L*`: with boards centred and
  tile centres matched to the reference within 7/16 per coordinate, no restriction on
  angles, at side `L* + 2h` with `0 <= h <= 1e-4` every centre coordinate error is at
  most `17h` and every relative-angle tangent (modulo a quarter turn) is at most `22h`;
  16 and 21 for `h <= 5e-5`. Hence a continuous motion from the reference to a different
  configuration of side at most `L*` passes a side strictly above `L* + 0.0002`.
- **Claim C.** With at least 25 tiles parallel to the board, the side is at least
  `5 + 2/sqrt(5)`. Consequently at side at most 5.82445 at least four tiles have
  unsigned tilt from the nearest axis greater than `arctan(73/5000)`.

## 3. Hypotheses

- **H1 (custody).** Not decidable here: nothing is downloaded.
- **H2 (A, arithmetic of the statement).** The side is the width of the stated board;
  the increase over `T-422` is 0.00062; the pad 0.00085 is the 1260 pad 0.00054 moved on
  the same base board of side 5.745; the total mass equals the 1260 table's exact total
  as recorded on `main`; the checker table's node and leaf counts are consistent with
  binary trees over the stated initial intervals.
- **H3 (A, counting argument).** Given a non-negative measure that charges no line, with
  total mass below 28 on the board, and capture at least 1 by every unit square in the
  board, there is no packing at that side, nor at any smaller side, and the inequality
  is strict. To state every condition the argument needs that the issue leaves unsaid.
- **H4 (A, capture).** Every unit square in the board captures at least 1. Needs the
  table and a checker; not decidable here. To state exactly what a second pass runs.
- **H5 (B, internal consistency).** The barrier follows from the stability statement;
  the statement at `h = 0` contains every neighbourhood of `T-423`; the constants agree
  with each other as far as the text allows.
- **H6 (B, the estimate itself).** Not decidable here. To list what the archive must
  show.
- **H7 (C, the theorem).** Decide by this lane's own proof or a counterexample.
- **H8 (C, the consequence).** Reconstruct how 73/5000 follows from the theorem at side
  5.82445, and decide it exactly.
- **H9 (against the record).** What `main` holds at 28, and whether the standing packing
  is consistent with C.

## 4. This Lane's Own Work on Claim C (Outline, Frozen)

Write `L = 5 + d`, `0 <= d < 1`.

1. **Grid structure.** Every translate of the unit lattice with offsets in `(d, 1)` has
   exactly 25 points in the board, and each half-open parallel tile holds exactly one. So
   there are exactly 25 parallel tiles, and they can be indexed `T(i,j)` with lower-left
   corner `(i + u, j + v)`, `u, v` in `[0, d]`, `u` non-decreasing along each row and `v`
   along each column. Each `T(i,j)` contains the open block `(i+d, i+1) x (j+d, j+1)`.
2. **Where a tilted tile sits.** Its centre lies in a box `[I, I+d] x [J, J+d]`,
   `I, J` in `0..5`, because the horizontal and vertical chords through its centre have
   length at least 1 and may not meet a block.
3. **Strip lemma.** On a vertical line through a block column the five tiles of that
   column leave free length `d`, so the tilted tile's chord there is at most `d`. With
   `w = (c+s)/2 - d c s` this gives `w <= x0 - I <= d - w` at an interior box and excludes
   a box at a wall when `d < 2 sqrt(2)/3`.
4. **Corner inequalities.** For `d < 2/sqrt(5)` each of the four parallel tiles round the
   box is separated from the tilted tile by the tilted tile's edge that faces it; summing
   opposite corners gives `c g + s h >= 1` for the offset `(g, h)` between the two
   corners, with `g, h <= d`, hence `g, h > d/2`.
5. **Counting.** These jumps of more than `d/2` contradict monotonicity whenever two
   tilted tiles have row indices `J` within 1 of each other; two in one box are too
   close; with walls excluded, three values of `J` in `1..4` cannot be pairwise 2 apart.
6. **Consequence.** Scale centres about the board's centre by `k = cos e + sin e`, keep
   tiles unit, turn every tile of tilt at most `e` parallel: a packing in side
   `k (L - 1) + 1` with at least 25 parallel tiles.

## 5. Programs (Frozen in the Next Commit, Before the Review Is Written)

Standard library only unless stated.

- `r1314_text.py`: H2 and H8 in exact arithmetic, and the constants of H5.
- `r1314_parallel_probe.py`: supporting evidence for H7, labelled as such and no part of
  the proof. (a) Random search for a violation of the corner inequalities of step 4 in
  the local model (one tilted tile, four parallel tiles, the box and the monotonicity
  constraints). (b) A numerical search (numpy, scipy) for packings of 25 parallel and 3
  free unit squares, reporting the least side found; a side below `5 + 2/sqrt(5)` with
  overlap at rounding level would be a counterexample candidate to check exactly.
- Count of parallel tiles and of tilts in `W-known-best-n028`.

## 6. Controls

In `programs/controls-plan.json`. The ones that need the archive do not run in this
pass.

## 7. Order of Work

Plan frozen (this commit) -> programs and their receipts frozen -> findings frozen ->
review document and packet README. If the triage lane reports the archive retrieved with
the stated digest, a second pass starts from section 8 and is a separate freeze.

## 8. For a Second Pass With the Archive

1. Digest and size of the zip; `SHA256SUMS`; no absolute path, `..` or symlink.
2. Compare the digests of `cover.cpp`, `cross.cpp`, `verify.py`, `cross.py` with those
   of the 1260 archive in `gold14526-1260-review-2026-12-15/programs/source-files.json`;
   read every changed line.
3. Run the 1260 lane's clean-room `r1260_premises.py` and `r1260_cover.cpp` (on `main`,
   frozen before the 1260 archive was read) on the new `rectangles.txt` with board
   `[-17/20000, 114917/20000]`: premises, completion count, total mass, then the cover.
4. Read `PROOF-EN.md`, `parallel.md` and the stability proof before any program; then
   read every program before any replay; replay under `env -i`, Python `-I`.
5. Controls K1 to K9 of the controls plan.
