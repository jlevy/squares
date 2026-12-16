# Blind Stage 4 Review Plan: Issue 1286 (Gold14526, s(38) > 6.580002039)

**Lane:** `lane-r1286` (bead `think-8ew7`). **Frozen:** 2026-12-16 UTC, before
downloading either attachment of the issue or the upstream archive it names, and before
opening any file of them.

## 1. What Was Read Before This Freeze

- Issue 1286's title and body, and its comment list (empty), kept as
  `programs/issue-1286.json` and `programs/issue-1286-comments.json`.
- This repository on `main` at `2dd2058b57`: `AGENTS.md`; stage 4 of
  `packing/campaign/result-import.md`; the front matter of `packing/frontier/n-038.md`;
  the register entries `T-392` and `T-403` (claim text); the review of 15 December 2026
  of issue 1260 (same author); of the review of 14 December 2026 of issue 1246, the
  sections "The Argument, Re-Derived", "Clean-Room Independent Whole-Board Decisions",
  "Source Code Audit" and "Things That Did Not Go to Plan", which describe Joost de
  Winter's `quick.cpp` at second hand (octagon on an angular bin with error quantized to
  `ceil(10^7/b)/10^7`, trisection, Brunn-Minkowski affine minorant); the 1246 packet's
  README and its first-party clean-room programs `r1246_exact.py` (premise part),
  `r1246_decide_core.py` (encoding and octagon builder), `r1246_decide_core_v2.py`, the
  first 80 lines of `r1246_decide_core_v2.c`, and the JSON-field loader of
  `r1246_run_cleanroom.py`; the plans of the 1260 and 1278 packets.

Not read: `squares38-verification.zip`, the PDF, `SquarePacking-LowerBounds.zip` or any
file inside them; any other review of issue 1286 (none exists on `main` or on a pushed
branch: `tbd search 1286`, `git ls-remote --heads`, and the open pull requests were
checked).

## 2. Claims Under Review

Model throughout: 38 closed unit squares, each freely rotated, pairwise disjoint
interiors (boundary contact allowed), inside a closed axis-parallel square board;
`s(38)` is the least board side.

- **C1 (direct).** `s(38) > L1 = 6.58000202 = 329000101/50000000`. Stated route: the
  field of `T-392`/`T-403` (664 orbit rows, 5,288 distinct rectangles, total mass
  `38 - 10^-9`, frame `329/50`) placed concentrically in the board of side `L1`; every
  unit square in the board captures mass at least one. Decided by a branch-and-bound
  over 84 root bins in `t = tan(theta/2)`, with a new near-axis refinement: the depth-8
  bin touching zero is replaced by 14 nodes from three bisections of `[0, 8/(2A)]`,
  `A = 10^7`, each `[p/(2A), k/(2A)]` using direction zero, angular error `k/A` and the
  centre restriction of its left endpoint.
- **C2 (shrunk).** `s(38) > 6.580002039`. Stated route: with `G = 2^30`, every unit
  square in the board of side `L1` contains a concentric, equally oriented square of
  side `r = 1 - 4/G` capturing mass at least one (the `--tight-reference` run, a
  one-line change of the half-plane cap in `upstream/coverage.cpp`); scaling a packing
  by `r` about the board centre then excludes side `L1 + (L1 - sqrt 2)/(2^28 - 1)`.
- **C3 (restricted staircase).** For `6 <= L < 6 + 1/sqrt 2`: with the ten rim cells of
  the two corner staircases fixed, at most 36 squares fit; with nine of them and the one
  or two inward edge-neighbours of the freed rim cell fixed, at most 37. Stated state
  counts `1, 56, 53, 434, 2298, 4042, 540, 0`; endpoint construction with 703 exact pair
  checks.
- **C4 (the PDF note).** `6.58000000025` from `T-392` by a two-core argument; below
  `T-403` already, so it moves nothing. Read for errors, second in priority.
- **C5 (replay statements).** The `T-392` r1185 replay and the 1,538 marking states are
  statements about work already on `main`; they are recorded as stated and not re-run.

## 3. Hypotheses for C1 and C2

- **H1 (custody).** `squares38-verification.zip` has SHA-256 `10a643d3...6cec74` as the
  issue states; `SquarePacking-LowerBounds.zip` has the SHA-256
  `33bee8cb8d91aa5c032b39d0514a01fc3aa553f99817270ab8afe078d9291b00` that the 1246
  packet pinned at the same upstream commit (the issue states no digest for it).
- **H2 (field).** The field file is the one `T-403` used; exact `Fraction` reading gives
  664 rows, 5,288 distinct rectangles under the eight symmetries of the frame, total
  mass exactly `38 - 10^-9`, every rectangle of positive area inside the frame, no
  atoms; the frame is concentric in the board of side `L1` and smaller than it.
- **H3 (mass obstruction).** A nonnegative density with total mass below 38 in which
  every admissible square captures at least one admits no packing of 38 such squares;
  with compactness, the bound is strict.
- **H4 (shrinking lemma, derived here before reading the author's proof).** Let
  `0 < r < 1` and suppose every unit square `T` inside the board `B(L)` (centre `o`) has
  its concentric, equally oriented square `rT` of side `r` with mass at least one. Let
  38 unit squares `T_i` with centres `c_i` pack `B(L')`. Scale by `r` about `o`: the
  images have side `r`, centres `o + r(c_i - o)` and disjoint interiors, and each is the
  `r`-shrink of the unit square `U_i` with that centre and the orientation of `T_i`. For
  either axis, with `h_i in [1/2, sqrt 2/2]` the half-extent of `T_i`,
  `r|c_i - o| + h_i <= r(L'/2 - h_i) + h_i <= rL'/2 + (1 - r) sqrt 2/2`, so `U_i` lies in
  `B(L)` whenever `L' <= L + (1 - r)(L - sqrt 2)/r`. Then the 38 images capture at least
  38, above the total mass. With `r = 1 - 2^-28`, `(1 - r)/r = 1/(2^28 - 1)`. Hence
  `s(38) > L + (L - sqrt 2)/(2^28 - 1)`, strict because the excluded sides include the
  endpoint. Points to check against the author's text: that the shrunk query keeps the
  centre domain of the unit square (or a superset), the direction of every rounding of
  `sqrt 2` and `r`, and that the final decimal is below the proved side.
- **H5 (angular cover).** The bins cover `t in [0, sqrt 2 - 1]`, and the 14 new nodes
  cover the bin they replace.
- **H6 (near-axis node).** For `t in [t_a, t_b]`, `theta = 2 arctan t <= 2 t_b`, every
  admissible square of half-width `w` has its centre within `L/2 - h(t_a)` of the board
  centre in each axis (`h` increasing on `[0, sqrt 2 - 1]`) and contains the common
  inner shape the node uses.
- **H7 (kernel soundness).** Each accepted leaf bounds the captured mass from below with
  every rounding toward less mass, in integers, with no overflow; read after the
  clean-room work.
- **H8 (independence from earlier bounds).** Nothing in C1 or C2 uses `T-392`, `T-403`
  or any earlier numerical lower bound as a premise; only the field (as data) and the
  upstream kernel source are inherited.

## 4. Clean-Room Programs, Frozen at Commit 2 Before Any Download

1. `r1286_field.py`: exact loader and premise checker (H2), own code.
2. `r1286_axis.py`: an exact decision of the near-axis band by a method that is not
   branch-and-bound. For an axis-parallel square of side `s` the captured mass is a
   piecewise bilinear function of its centre, so its minimum over a centre box is
   attained on the finite arrangement of breakpoints; the program evaluates all of them
   in integers. For `t in [t_a, t_b]` it uses the axis-parallel square of half-width
   `w/(cos theta_b + sin theta_b)` (rounded down), which every square of half-width `w`
   at angle `theta in [0, theta_b]` contains, on the centre box of `t_a`. It decides
   `t in [0, 4*10^-7]` for C1 (`w = 1/2`) and C2 (`w = r/2`), reports the exact minimum
   at `t = 0`, and the largest side at which `t = 0` still passes.
3. `r1286_shrink.py`: H4 in exact arithmetic (rational brackets of `sqrt 2`), the final
   decimal comparison, and a randomized exact test of the containment step.
4. `r1286_probe.py`: exact `Fraction` capture of rotated squares at rational `t`
   (polygon clipping), on random and adversarial poses; a falsification test only.
5. `r1286_decide.py`: a driver over this repository's first-party clean-room decider of
   the 1246 packet (`r1246_decide_core_v2.c` and its Python modules, unchanged,
   digest-checked; written by another review lane blind to de Winter's programs) for
   `t in [4*10^-7, 83/200]`: C1 on the field as is, C2 on the field scaled by `1/r`
   about the board centre with board side `(L1 - 1 + r)/r`, which demands at least what
   C2 states. Each run stops at 30 minutes and is then recorded undecided; that decider
   rounds coordinates to `2^-30`, which may be too coarse for this field.
6. `r1286_selftest.py`: synthetic self-tests `K0a`-`K0f`.

C3 cannot have a checker frozen before its statement is read. Its checker will be
written after reading the prose and data of the archive and before opening any of its
programs, and the review will say so.

## 5. After Commit 2

1. Download each file from the link in the issue body, without credentials, into its own
   empty directory outside the repository; check H1; list members without extracting
   (reject absolute paths, `..`, links); extract.
2. Read prose and data only. Run the frozen programs and the controls of
   `controls-plan.json`.
3. Then read every program the author's driver executes, in full, including the upstream
   kernels, and only then replay the driver's six commands under `env -i`, without
   network (`unshare -n`) and without credentials, in a copy outside the unpacked tree.
4. Freeze `frozen/findings.txt` and the receipts before writing the review.

## 6. Budget

At most 3 hours of wall time for computation and well under the 40 CPU-hour cap; any
single computation stops at 30 minutes and is recorded undecided.

## 7. Out of Scope

No registry, `result-requests.yaml` or `intake-watch.yaml` edit; no decision on credit,
evidence class, licence, novelty or registration. Those are listed for the owner.
