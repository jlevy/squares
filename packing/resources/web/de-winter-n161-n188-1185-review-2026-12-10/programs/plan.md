# Lane r1185: Plan and Controls, Written Before the Source's Programs Were Read

Blind stage 4 review of jlevy/squares issue 1185 (Joost de Winter, 10 December 2026):

- 161 unit squares with disjoint interiors, each free to rotate, do not fit in the closed
  square of side `128646284261/10000000000`, so `s(161) > 12.8646284261`;
- 188 such squares do not fit in side `346612557/25000000`, so `s(188) > 13.86450228`.

The register holds `s(161) >= 64319/5000` and `s(188) >= 138637/10000`, both in T-375
(`V3/C3`, weak relation). Subject: `JoostdeWinter/square-packing` at
`90dbab52f0b01a1b2755e321c5c380f7a94368ec`, `attachments/lower-161-188.zip`, 1,119,235
bytes, SHA-256 `3e1b9791b54ad713376b4528c0a48df89796b302b0d9f2f5ff63fb0e7cd0308e`.

## What Was Read Before This Plan

- The lane's brief and `lane-env.md`; `AGENTS.md`.
- On `main` at `2ac7b1de0c`: the review of issue 1177 and its packet (README, `plan.md`,
  `controls-plan.json`, `r1177_common.py`, `r1177_bnb.c`, `r1177_decide.py`,
  `r1177_cover.py`: this repository's own clean-room programs, which this lane adapts);
  the review of issue 1060 and its packet README; the head of T-375's register claim;
  the frontmatter and the T-375 paragraph of `packing/frontier/n-161.md` and the
  lower-bound block of `n-188.md`.
- Issue 1185's body (it had no comments), retained as `issue-1185.json`.
- From the package, as data and prose: the file list, `README.md`, `SHA256SUMS`,
  `public-comparison.json`, the notes `lower/inset-lift.md`, `lower/inset-perimeter.md`,
  `lower/stabbing-cap.md`, `lower/inset-periodic-donors.md`, `lower/corner-cap.md`,
  `lower/wall-lower-bounds/README.md` and `INTEGER_CHECKER.md`; the two slit
  certificates under `state/lower-lift-slit-proofs/`, the two `.proof.json` receipts and
  the key names, row counts and coordinate statistics of the two field files under
  `state/inset-lift-fields/`, the key names of the two files under
  `state/inset-fit-proofs/`, `state/replay-records.json` and the nine logs under
  `state/final-replay/`; the head of the repository's `LICENSE`.

Not read: `verify.py`, every `.py` and `.cpp` file under `lower/`, the JSON under
`lower/wall-lower-bounds/` and `lower/opening-lower-endpoints.json`,
`lower/dec09-comparisons.csv`.

Facts already visible as data: `SHA256SUMS` lists all 88 other members and all 88 match;
the archive holds no compiled executable; the field files are 8,006 rows (161) and 9,770
rows (188) with no point masses.

## The Statement To Be Tested

For each count the package's README states the final object explicitly enough to
rebuild it without the source's programs. Write `n` for the count, `T1` for the side of
the lifted field (`128641284261/10000000000`; `346605057/25000000`), `T2` for the claimed
side, `w = (T2 - T1)/2` (`1/4000`; `3/20000`) and `sigma = 17/4`.

**The lifted field `F1`.** The field file's rows are `(x0, y0, x1, y1, mass)` with
`0 <= x0 < x1 <= T1`, `0 <= y0 < y1 <= T1`, and each row's mass is spread evenly, as a
uniform density, over the row's eight images under the symmetry group of `[0, T1]^2`
(the convention the package's `INTEGER_CHECKER.md` states and T-366's format shares).
Its total is `m1`.

**The slit field `mu`.** Let `phi(x) = x` for `x <= sigma`, `x + w` for
`sigma <= x <= T1 - sigma`, and `x + 2w` for `x >= T1 - sigma`. Cut every expanded
rectangle of `F1` at `x, y in {sigma, T1 - sigma}`, move each piece by `phi` in each
coordinate with its density unchanged, and multiply every density by
`kappa = (n - 10^-9)/m1`. The result `mu` lives on `[0, T2]^2`, is zero on the four open
strips `sigma < x < sigma + w`, `T2 - sigma - w < x < T2 - sigma` and the same in `y`,
and has total `n - 10^-9`.

**The claim.** Every closed unit square inside `[0, T2]^2`, at every position and every
orientation, has `mu`-measure at least 1.

**From the claim to the bound.** `mu` is a finite sum of bounded densities, so segments
have measure zero. If `n` unit squares with disjoint interiors lay in the closed board
`[0, T2]^2`, each would have measure at least 1 and they would overlap in a null set, so
the board would have measure at least `n > n - 10^-9`. Hence no packing exists in the
closed board of side `T2`; a packing in a smaller board is one in this board; and the
least side is attained, so `s(n) > T2` strictly. The review states after the run whether
each ingredient holds as written: nonnegativity, the exact total, the support, the
absence of atoms and of line masses, and which board (closed) and squares (closed, with
disjoint interiors) the capture statement quantifies over.

**The pose space and its reduction.** A unit square has an orientation modulo a quarter
turn, so its angle may be taken in `(-pi/4, pi/4]`. `mu` and the board are invariant
under the eight symmetries of the board (to be checked exactly on the rebuilt list, not
assumed): a reflection in the vertical mid-line sends the angle to its negative, so the
angle may be taken in `[0, pi/4]`, with half-angle tangent `t` in `[0, sqrt 2 - 1]`; a
quarter turn of the board keeps the angle modulo a quarter turn and moves the centre, so
the centre may be taken in the quadrant `[T2/2, T2]^2`. The square lies in the board
exactly when its centre is in `[rho(t), T2 - rho(t)]^2`, `rho(t) = (cos + sin)/2 =
(1 + 2t - t^2)/(2(1 + t^2))`, increasing on `[0, sqrt 2 - 1]`. So the claim is: for
every `t` in `[0, sqrt 2 - 1]` and every centre in `[T2/2, T2 - rho(t)]^2`, capture at
least 1. No other pose class exists: squares touching a wall, squares in a corner,
squares across one strip, across two parallel strips (the middle block is wider than
`sqrt 2`, so none exists; to be checked), across a crossing of two strips, and squares
at exactly `pi/4` are all inside this set.

## What Decides It

This lane decides the claim directly on `mu`, over the whole pose space, and does not
use the source's chain (the registered 161 density, its corner repair, the period
extension, the fitted shell, the markers, the strip step) at all. If that completes for
a count, the count's bound is decided here independently of T-375 and of every
intermediate statement in the package. The chain is then reviewed by reading, and the
source's replay, if run, is reported as replayed only.

**Bins.** A bin is `(a, b, node, core)` in exact rationals with `0 <= a < node < b`,
`z = max((node - a)/(1 + a node), (b - node)/(1 + b node))`, and
`core (1 + 2z - z^2)/(1 + z^2) < 1`; then every unit square with half-angle tangent in
`[a, b]` contains the concentric closed square of side `core` at tangent `node` (a
square turned by `delta` contains the concentric square of side `1/(cos delta + sin
|delta|)`, and `cos delta + sin delta = (1 + 2z - z^2)/(1 + z^2)` at `z = tan(delta/2)`,
increasing for `z <= sqrt 2 - 1`). Bins form a tree: level 0 cuts
`[0, 259/625]` (`259/625 = 0.4144 > sqrt 2 - 1`, checked exactly) into 296 equal bins of
width `7/5000`; a bin of level `l` is cut into four equal bins of level `l + 1`. The
node is the midpoint (never the axis direction) and the core is `1 - 2z`, which meets
the premise because `(1 - 2z)(1 + 2z - z^2) = 1 - 5z^2 + 2z^3 < 1 + z^2`.

**Cells.** The quadrant of centres `[T2/2, T2 - 1/2]^2` is cut into a grid of cells of
side about `1/4`. A job is a bin and a box of centres inside one cell, clipped to
`[T2/2, T2 - rho(a)]^2`. The branch and bound proves core capture at least 1 on boxes of
the job and reports the bounding box of what it could not prove; that remainder goes to
the bin's four children, down to a fixed last level. A cell is decided when the leaves
decided on each point of it cover `[0, 259/625]`.

**The branch and bound** is `r1177_bnb.c` (this repository's, written for T-366 and
reused in the review of issue 1177), changed in three places: the inward allowance `SL`
is raised for coordinates up to 14; a failing box is recorded in a bounding box and the
search goes on, where the earlier program stopped at the first candidate; and a box may
be given up early when the estimate at its midpoint exceeds the threshold by less than a
stated slack, so that a tight place is handed to finer bins. All three keep the rule
that only boxes with a rigorous bound at least the threshold count as proved. Arithmetic
is binary64 with every operation rounded outward, as documented in the program's header.

**Exact parts, in rationals:** the rebuild of `mu`; its total, support, symmetry and
strips; every bin premise; the cover of the tangents and of the centres by decided
jobs; every witness a control or a refusal reports (the capture of a rotated unit square
at a rational pose, by polygon clipping).

**Verdicts for a count:** `DECIDED` (every job of the cover proved); `REFUTED` (an exact
unit-square capture below 1 at a rational pose inside the board); `NOT_DECIDED` (some
region left at the last level, listed). Evidential status words used in the review:
*decided*, *sampled*, *replayed only*, *read only*.

## Order of Work

1. This plan, `controls-plan.json` and `issue-1185.json` frozen and pushed.
2. The programs written, tried on synthetic measures with known exact captures, frozen
   and pushed. They may be run on the subject's field files before the checker freeze
   only to measure cost, not to change what they decide.
3. The decision of 161, then of 188. Only then are the source's programs read, to map
   the source's chain onto the statement above and to say which of its steps rest on
   T-375. The source's replay is run only as far as the budget allows.
4. Controls. Findings frozen. Then the review, the packet README, the document-map and
   SYNOPSIS rows. No registry record is written.

## Budget

At most 12 CPU-hours: the decision of 161 up to 3.5, of 188 up to 4, controls up to 1.5,
the source's replay and the rest up to 3. A count whose decision does not fit is
reported by region: which cells and tangents are decided, which are not. Nothing
undecided is reported as a verdict on the whole.

## Controls

`controls-plan.json` lists each with its expected verdict, written before any run.
Must-refuse controls fail on an always-accepting checker, must-accept ones on an
always-refusing checker; probes have no expected verdict and are reported as facts. Each
control's input is itself a valid instance of the checker's input (a field, a side, a
bin tree), so a refusal is a refusal of the statement and not of malformed data.
