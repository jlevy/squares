# Joost de Winter’s Slit Densities for 161 and 188 Squares, $s(161) > 12.8646284261$ and $s(188) > 13.86450228$ (#1185): Stage 4 Mathematical Review

**Date:** 2026-12-10 UTC. **Subject:** the two lower-bound claims of issue
[#1185](https://github.com/jlevy/squares/issues/1185), by Joost de Winter, source
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `90dbab52f0b01a1b2755e321c5c380f7a94368ec`, `attachments/lower-161-188.zip`
(1,119,235 bytes, SHA-256
`3e1b9791b54ad713376b4528c0a48df89796b302b0d9f2f5ff63fb0e7cd0308e`):

- 161 unit squares with disjoint interiors, each free to rotate, do not fit in the
  closed square of side $128646284261/10000000000$, so $s(161) > 12.8646284261$, which
  is $8284261/10000000000$ above T-375’s $64319/5000$;
- 188 such squares do not fit in side $346612557/25000000$, so $s(188) > 13.86450228$,
  which is $20057/25000000$ above T-375’s $138637/10000$.

**Reviewer:** Claude (Anthropic), an AI reviewer run as the blind Stage 4 mathematical
and computational review lane `r1185`, model tier “fable”, reasoning setting “high”.
The import bead is `think-kv87`. The source’s issue names OpenAI GPT 6.2 Sol as its AI
assistance, a different model family from this reviewer.
The lane froze its plan and controls, then its clean-room programs, before it opened
`verify.py` or any program under the package’s `lower/`; the digests and the order are
in
[`packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/`](../../../packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: mathematically sound, no gap found.
Both bounds are decided in full by a clean-room checker that uses no step of your chain,
so neither rests on T-375 or on any other registered result.**

- **The final statement is checked directly.** Each certificate fixes one density: the
  lifted field, cut $17/4$ from each wall, moved apart by the strip width, and scaled.
  This review rebuilt it from your README before reading your programs and proved a
  capture of at least 1 for every unit square in the closed board, at every half-angle
  tangent in $[0, \sqrt 2 - 1]$ and every centre of a quadrant: 576 cells and 174,004
  decided (tangent interval, centre box) leaves for 161, 676 cells and 210,303 leaves
  for 188, 24.2 million boxes, 0.72 CPU-hours.
- **The density decided is the density of your last step.** Built in your order (cut the
  listed rows, then take the eight images) and in this review’s (images first), the two
  lists have the same rectangles with the same densities, exactly; the scale equals your
  certificate’s; the total is exactly $n - 10^{-9}$.
- **Your intermediate statement holds too.** The lifted field on the $T_1$ board,
  unscaled and without strips, which your steps 1 to 5 exist to establish, was decided
  the same way on its whole pose space, for both counts.
- **Your replay reproduces.** `verify.py` ran here on a copy of the archive with an
  empty environment and nothing precompiled: all 88 checksums, then the nine steps,
  ending `PASS s(161) > 128646284261/10000000000` and `PASS s(188) > 346612557/25000000`
  after 66 minutes.
- **Neither bound is at the limit of its field.** The least exact unit-square capture
  this review found is $1.00180$ (161) and $1.00247$ (188), both at a wall.
  With the strips four times wider the cells whose squares meet the far strip are still
  decided (a sample of 8 and 9 cells, sides $12.8661284261$ and $13.86540228$). An empty
  margin of one strip width outside the board is refused by exact wall squares.

No finding is blocking, major or minor.
Six are notes: four about the package and its record (F1 to F4, of which F1 is that the
archive carries no licence file) and two about what the result leaves unused (F5, F6).

## Scope

**Read before the plan was frozen:** issue #1185 (it had no comments); from the package
as data and prose, its file list, `README.md`, `SHA256SUMS`, `public-comparison.json`,
the notes `lower/inset-lift.md`, `inset-perimeter.md`, `stabbing-cap.md`,
`inset-periodic-donors.md`, `corner-cap.md`, `lower/wall-lower-bounds/README.md` and
`INTEGER_CHECKER.md`, the two slit certificates, the two lift receipts, the key names
and coordinate statistics of the two field files, the key names of the two fit
certificates, `state/replay-records.json` and the nine logs under `state/final-replay/`;
from this repository, the
[review of issue 1177](review-2026-12-09-de-winter-1177-n31-lower.md) and its packet
(whose clean-room programs this lane adapted), the
[review of issue 1060](review-2026-12-07-de-winter-1060-lower.md) and its packet README,
the head of T-375’s register claim, and the lower-bound blocks of
[`n-161.md`](../../../packing/frontier/n-161.md) and
[`n-188.md`](../../../packing/frontier/n-188.md).

**Written and frozen before any source program was opened:** `r1185_common.py`,
`r1185_cover.py`, `r1185_bnb.c`, `r1185_decide.py`, `r1185_controls.py` and
`r1185_selftest.py`, tried on synthetic measures; the two field files were used before
the freeze only to measure cost on six cells.

**Run before any source program was opened:** the decision of both counts.

**Read after both decisions:** `verify.py`, `lower/dec09_lift_check.py`,
`dec09_worker.py`, `dec09_lift_slit.py`, `inset_lift.py`, `inset_fit.py`,
`inset_mix.py`, the head of `inset_budget.py`, `lower/n58/four_weighted_cuts.py`,
`kernel.py`, the head of `gram.cpp`, the fit certificates, the base density’s manifest
and `lower/opening-lower-endpoints.json`. Three programs were written after the freeze
and are marked so in the packet: the bounded controls, the field identity with control
K2b and an exact sample, and a receipt compactor.

**Not read:** `inset_local.py`, `stabbing_cap.py`, `corner_cap.py`, the rest of
`gram.cpp`, and the programs under `lower/wall-lower-bounds/geometry/` beyond a search
for network and file operations.
What they prove is covered here by the direct decision, not by reading them.

## Custody, Licences, and Archive Footprint

| Item | Value |
| --- | --- |
| Archive | 89 members, 1,119,235 bytes, SHA-256 `3e1b9791…308e`, added in commit `90dbab52`, dated 10 December 2026, 17:47 UTC; the issue opened at 17:48 |
| `SHA256SUMS` | 88 entries, every member but itself; all 88 match |
| Executables | None: no compiled file in the archive, so the replay compiles what it runs |
| Field files | `state/inset-lift-fields/a4cbe5181f0445b6c645.json` (161: 8,006 rows, SHA-256 `a4cbe518…11e1`) and `5277a2783e54aa9be088.json` (188: 9,770 rows, SHA-256 `5277a278…4389`); each file’s name is the head of its digest, and each slit certificate pins it through the lift receipt |
| Base density | `lower/wall-lower-bounds/geometry/source/`, the 161 density on side $643/50$ with measure digest `856446f7…c492`, the digest T-375’s 161 certificate names as its source |
| Licences | The repository’s `LICENSE` is MIT, copyright 2026 Joost de Winter; the archive carries no licence file (F1) |
| Register comparison | `public-comparison.json` names blobs `a55eb0fd…` and `b850ea65…` for `n-161.md` and `n-188.md`; both are the blobs on `main` today, and the endpoints it quotes are the register’s |

This review retains none of the source’s files.
The packet holds this lane’s programs and receipts only.

## The Argument, Re-Derived

Write $n$ for the count, $T_1$ for the side of the lifted field
($128641284261/10000000000$; $346605057/25000000$), $T_2$ for the claimed side,
$w = (T_2 - T_1)/2$ ($1/4000$; $3/20000$) and $\sigma = 17/4$.

**The density.** A field file lists rows $(x_0, y_0, x_1, y_1, m)$; each row’s mass is
spread evenly over its eight images under the symmetries of $[0, T_1]^2$. That is the
lifted field $F_1$, of total $m_1$ ($160.87233\ldots$; $187.95658\ldots$). Let
$\varphi(x) = x$ for $x \le \sigma$, $x + w$ for $\sigma \le x \le T_1 - \sigma$ and
$x + 2w$ beyond. Cut every rectangle of $F_1$ at $x, y \in \{\sigma, T_1 - \sigma\}$,
move each piece by $\varphi$ in each coordinate, and multiply every density by
$\kappa = (n - 10^{-9})/m_1$ ($1.00079360$; $1.00023102$). The result $\mu$ lives on
$[0, T_2]^2$, vanishes on four open strips of width $w$, and has total $n - 10^{-9}$.

**The claim.** Every closed unit square inside $[0, T_2]^2$, at every position and
orientation, has $\mu$-measure at least 1.

**From the claim to the bound.** $\mu$ is a finite sum of bounded densities on
rectangles, so it has no atoms and gives every segment measure zero.
If $n$ unit squares with disjoint interiors lay in the closed board, each would have
measure at least 1 and they would overlap in a null set, so the board would have measure
at least $n$, above $n - 10^{-9}$. The closed board of side $T_2$ therefore holds no
packing; a packing in a smaller board is one in this board; and the least side is
attained, so $s(n) > T_2$ strictly.
The board and the squares are closed and only interiors are disjoint, so packings with
squares in contact, with each other or with a wall, are excluded with the rest.

**The pose space.** A unit square has an orientation modulo a quarter turn.
$\mu$ is invariant under the eight symmetries of the board (checked on the rebuilt list,
not assumed). A reflection in a mid-line sends the angle to its negative, so the angle
may be taken in $[0, \pi/4]$, with half-angle tangent $t \in [0, \sqrt 2 - 1]$; a
quarter turn of the board keeps the angle modulo a quarter turn and moves the centre, so
the centre may be taken in $[T_2/2, T_2]^2$. The square lies in the board exactly when
its centre is in $[\rho(t), T_2 - \rho(t)]^2$, with
$\rho(t) = (1 + 2t - t^2)/(2(1 + t^2))$. So the claim is one statement over
$t \in [0, \sqrt 2 - 1]$ and centres in $[T_2/2, T_2 - \rho(t)]^2$. Squares against a
wall, in a corner, astride one strip, astride a crossing of two strips and at exactly
$\pi/4$ are all in that set; no square is astride two parallel strips, which are more
than 4 apart.

**The source’s route to the claim**, as its notes and programs state it:

1. *Base.* A 161-square covering density on side $643/50$ (45,504 rectangles, mass
   $160.8218$), with 315 orientation intervals rechecked by the integer kernel.
   This is the density of T-375’s 161 certificate.
2. *Corner repair.* A change inside the four corner squares of side $9/2$ that removes
   $11/50$ of mass, with 322 orientation intervals for every square that could meet a
   change. T-375’s 217 certificate uses the same repair.
3. *Period (188 only).* One central unit strip duplicated in each direction, giving a
   density on side $693/50$; exact event maps show that every unit square sees a
   background equal to a translate of the source’s.
4. *Fit.* Ten (161) or eleven (188) rectangles added near the walls of the inner board,
   and the kernel’s proof that every unit square of the $T_1$ board that crosses the
   inner board’s boundary captures at least $r$ ($0.9990$; $0.9994$).
5. *Lift.* A finite set of marker points (44; 48) such that every crossing square
   contains a whole patch of side $7/2500$ about one of them (`stabbing-cap.md`); each
   patch receives mass $1 - r$, so every unit square of the $T_1$ board captures at
   least 1 under $F_1$.
6. *Slit.* A unit square of the $T_2$ board that misses the open strips lies in one
   block and translates back to a square of the $T_1$ board, where it captures at least
   $\kappa \ge 1$. For a square that meets a strip, the kernel bounds the capture over
   the possible centres and all orientations, on 192 and 178 tangent intervals (161) and
   212 and 212 (188) for the far strip of each axis.

Steps 1 and 2 are T-375’s lineage, replayed in the review of issue 1060 with the
producer’s code.
Steps 3 to 6 are new, and the package also replays steps 1 and 2 itself.
In step 6 the near strip is not checked separately: the reflection $x \mapsto T_2 - x$
carries it to the far strip, and checking both axes with $t \ge 0$ and the other
coordinate in the upper half covers both signs of the angle, because the transposition
that exchanges the axes reverses the angle.
That reduction is sound.

The place an error could hide is anywhere along the six steps, since each feeds the
next. This review did not audit the steps one at a time.
It decided the conclusion of step 6, which is the claim, on the density itself.

## What This Review Decided With Its Own Programs

Tangents are covered by a tree of bins: level 0 cuts $[0, 259/625]$
($259/625 > \sqrt 2 - 1$) into 296 bins of width $7/5000$, and a bin splits into four.
A bin $[a, b]$ with midpoint $t^*$ and
$z = \max\big((t^* - a)/(1 + a t^*),\ (b - t^*)/(1 + b t^*)\big)$ has core $1 - 2z$:
every unit square with tangent in the bin contains the concentric square of side
$1 - 2z$ at tangent $t^*$, because $(1 - 2z)(1 + 2z - z^2) < 1 + z^2$. Centres
$[T_2/2, T_2 - 1/2]^2$ are cut into cells of side about $1/4$. For a bin and a box of
centres the branch and bound proves the core’s capture at least 1 on sub-boxes and hands
the bounding box of what it could not prove to the bin’s four children.
A cell is decided when, at every centre of it, the proved leaves cover $[0, 259/625]$;
that cover is checked in exact rationals.

| Check | Program | Result | Status |
| --- | --- | --- | --- |
| The density, 161 | `r1185_decide.py` | 8,006 rows, 61,048 rectangles after expansion and cutting; every density positive; total exactly $160999999999/1000000000$; support inside $[0, T_2]^2$; the four strips empty; invariant under the eight symmetries | decided |
| The density, 188 | same | 9,770 rows, 73,924 rectangles; total exactly $187999999999/1000000000$; the same premises | decided |
| Every bin of the tree | `r1185_common.py` | The premise $\mathrm{core} \cdot (1 + 2z - z^2)/(1 + z^2) < 1$ in exact rationals for every bin used; a core of $1 - z$ is refused (K6) | decided |
| Capture at least 1, 161, whole pose space | `r1185_decide.py`, `r1185_bnb.c`, `r1185_cover.py` | 576 of 576 cells decided; 174,004 leaves (171,591 at level 0, 2,309 at level 1, 104 at level 2); 10,729,804 boxes; least accepted bound $1.0000000032$; 1,129 CPU-seconds | decided |
| Capture at least 1, 188, whole pose space | same | 676 of 676 cells decided; 210,303 leaves (203,454; 6,700; 141; 8 at level 3); 13,433,085 boxes; least accepted bound $1.0000000005$; 1,477 CPU-seconds | decided |
| The density is the source’s | `r1185_post.py` | The source’s order of construction gives the same 60,196 (161) and 72,768 (188) distinct rectangles with the same densities; scale, side and total as certified | decided |
| Exact unit squares | `r1185_post.py`, `r1185_decide.py` | 3,000 random rational poses a count (a third astride a strip, a third against a wall): none below 1, least $1.00295$ and $1.00333$; least found by the search, $1.00180$ and $1.00247$ | sampled |
| The lifted field on the $T_1$ board (step 5’s conclusion) | `r1185_decide.py` | 161: 576 of 576 cells decided, 177,414 leaves, total $m_1$ exactly as declared, least exact unit square found $1.00113$; 188: 676 of 676 cells decided, 211,286 leaves, least found $1.00136$; 2,772 CPU-seconds | decided |
| Cover rule of the source’s tangent intervals | `r1185_post.py` | The four lists pass the rule as stated and fail it with the first, an interior or the last interval removed | decided |
| The source’s replay | the source’s `verify.py` | 88 of 88 checksums; nine steps pass; `PASS` for both counts; 66 minutes, 3,921 CPU-seconds; the copy unchanged afterwards | replayed only |
| The source’s kernel and steps 1 to 5 | reading | Read as listed under Scope; no defect seen; not audited line by line | read only |

The bound of the branch and bound is rigorous under IEEE-754 binary64 with correctly
rounded $+, -, \times, /$ and square root, each result moved one unit outward, and the
stated bound on the float cosine and sine; every refusal a control reports is an exact
rational capture. A box is accepted on a Brunn–Minkowski bound.
Take a rectangle $R$ of the density whose intersection with the core has positive area
at all four corners of the box.
The core at a point of the box contains the matching convex combination of the four
corner intersections, so the square root of the captured area is at least the same
combination of the corner roots $s_j$, and the area is at least that combination of
$2 g s_j - g^2$ for any $g$. Summed with the densities this is an average over the
corners, so it is at least its least corner value.
Rectangles every core of the box contains add their whole mass, and a rectangle that
some corner misses adds nothing.

## Trust Boundaries

| Component | Decided here independently | Rests on |
| --- | --- | --- |
| Both bounds | In full: the density’s premises exactly, the capture over the whole pose space by the clean-room branch and bound, the cover exactly | IEEE-754 arithmetic on this host; `gcc` with `-O2 -ffp-contract=off -fno-fast-math`; the correctness of this lane’s 1,400 lines, tried by 40 self-tests and 6,000 exact squares |
| T-375 | Not used | Nothing in this review |
| The source’s chain (steps 1 to 6) | Its conclusion, and the conclusion of step 5 | The source’s own run, reproduced here, for the steps themselves |
| The source’s integer kernel | Nothing | The source’s own run; not audited here |

The clean-room programs and the source share no code.
They share the two field files, the README’s description of the cut and the scale, and
the theorem.

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| K0a to K0d: synthetic uniform, holed and slit densities with captures known exactly | decided just above 1; not decided at exactly 1; refuted just below | As expected; 40 of 40 self-tests, before the checker freeze |
| K1: strips wider by $101/100$, $11/10$, $3/2$, $2$, $4$, on the cells that meet the far strip | reported | Decided at every rung, both counts (8 and 9 cells); no refusing rung found |
| K1: the board enlarged by an empty margin of $w/100$, $w/10$, $w$ on the wall cells | reported; the last rung of K1 or K4 must refuse | Decided at $w/100$ and $w/10$; at $w$ refuted by exact wall squares ($0.99868$ and $0.99157$ for 161; $0.99974$, $0.99943$, $0.99587$ for 188) |
| K2a: one leaf of the least cell removed (first tangent, last of level 0, deepest, middle), or all | gap | Gap each time; no gap unmodified |
| K2b: one of the source’s tangent intervals removed (first, interior, last), each of four lists | gap | Refused each time; the unmodified lists pass |
| K3a: every mass times $99/100$ | an exact unit square below 1 | Refuted at three of four cells (161) and two of four (188); the interior cell stays decided, see below |
| K3b: every mass times $1 - 0.00179$ (161), $1 - 0.00247$ (188), so that the least square found captures $1 - 10^{-7}$ | refuted | Refuted, exact $0.99998$ and $0.99912$ at another square of the cell |
| K3c: the row giving the least square the most halved (row 1733, $0.130$; row 164, $0.181$) | total wrong; refuted | The total no longer equals $n - 10^{-9}$; refuted ($0.9392$; $0.9146$) |
| K3d: one marker row removed (first, middle, last of 44 or 48) | total wrong; capture reported | Total wrong each time; every reachable cell still decided, so no single marker row is needed at the claimed side |
| K3d: one fitted patch removed (first, middle, last of 10 or 11) | total wrong; capture reported | Total wrong each time; refuted by exact unit squares for two of three patches (161, $0.9995$ and $0.9953$) and one of three (188, $0.9975$); the other tries leave every reachable cell decided |
| K4: the strips widened to side 13 or 14, where $n$ squares fit in a grid | at least 9 grid cells below 1; refuted | 48 of 169 cells below 1 (least $0.70002$) and 52 of 196 (least $0.69964$); the captures sum to the total exactly; refuted |
| K5: the lifted field without strips or scaling | reported | Run on the whole board, see the table above |
| K6: a bin with core $1 - z$ | premise refusal | Refused before any search |

Deviations from the frozen plan and controls, all recorded in the packet.

- **The box bound.** The plan said the branch and bound would be the 1177 kernel with
  three changes. Its box bound is first-order and needed boxes of the size of the margin
  on these fields, so before the checker freeze it was replaced by the Brunn–Minkowski
  corner bound above. The freeze commit says so.
- **K0c** uses a uniform density with a square hole, whose worst unit square is known
  exactly, where the plan named a periodic checker of two densities.
- **The frozen controls program did not finish.** A measure that fails everywhere sends
  every bin to its children at every level, and K3a was stopped after 14 minutes of that
  descent. `r1185_controls_bounded.py`, written after the freeze, runs K3a, K3c and K4
  with one level below level 0 and the K3d probes with three.
  The refusal in each is an exact unit square, which does not depend on the depth.
- **K3a’s frozen criterion was too strong.** It asked for a refutation at every sampled
  cell. The interior cell $(0, 0)$ is still decided at $99/100$ for both counts, since
  the interior has more than 1% to spare, and for 188 one cell was neither decided nor
  refuted at the bounded depth.
  The receipt records `pass: false`; the plan’s expectation, an exact unit square below
  1 inside the board, was met.
- **K3d’s first run tried no fitted patch.** The fit certificate lists its patches in
  the inner board’s coordinates and the field holds them moved by $(T_1 - L)/2$, so the
  comparison matched no row.
  It was corrected and rerun; both receipts are kept.
- **K1 found no refusing strip width** among its five rungs on the sampled cells.
  The rungs that refuse are the margin of $w$ and K4.

## Findings

**F1 (note, licence): the archive carries no licence file.** De Winter’s code and data
in it are covered by the repository’s MIT `LICENSE` and by nothing inside the archive.
The base density under `lower/wall-lower-bounds/geometry/source/` derives from Hiroaki
Hosono’s covering density, and the archive of issue 1177 carried a `HOSONO-LICENSE` for
such data; this one does not.
This review retains none of those files.

**F2 (note, packaging): the replay needs NumPy and SciPy for nothing it proves.**
`dec09_lift_check.py` imports `dec09_lift_slit.py`, which imports NumPy and, through
`dec09_cell_direct.py`, `dec09_cell_pilot.py` and `wall_dec09_crop.py`, SciPy.
Those are search helpers.
The verification path uses rationals and the integer kernel, and the README says so.

**F3 (note, packaging): twelve modules the programs name are not in the archive.**
`inset_lift_columns`, `inset_fit_numeric`, `inset_failures`, `inset_circle`,
`marker_budget`, `dec09_counterexample`, `dec09_mixture`, `wall_dec09`,
`seven_manycuts`, `study`, `continuation` and `boundary_frontier_seven` are imported
inside functions on the search paths only.
The archive verifies its certificates; it cannot regenerate them.
`lower/wall-lower-bounds/geometry/registered_transfer.py` can fetch inputs from GitHub;
the replay here ran with no proxy variables and did not need it.

**F4 (note, record): “opening” in the certificates is a private endpoint.** Each slit
certificate records `opening` ($12.8640084261$; $13.86370228$) and the replay asserts it
against `lower/opening-lower-endpoints.json`. These are the author’s earlier unpublished
endpoints, as the README says, and play no part in the proof.
The comparison with the register is in `public-comparison.json` and is exact.

**F5 (note, sharpness): both claims leave room.** The least unit-square capture found is
$1.0018$ and $1.0025$, of which the scale $\kappa$ contributes $0.0008$ and $0.0002$;
removing a marker row changes no verdict; and strips four times wider are still decided
where they were tried.
A larger side from the same lifted fields looks available.
This review did not search for it.

**F6 (note, method): the claim does not need the chain.** The certificate’s last object
is an explicit density whose covering property can be decided on its own in about 20
CPU-minutes a count, against 85 minutes for the chain’s replay, and without reference to
the base density’s earlier certificates.
The package does not ship that density as a file; it is determined by the pinned field,
the seam, the scale and the side, and this review’s rebuild agrees with the source’s
exactly.

## Questions for the Author

1. Would you add a licence file to the archive, and say under what terms the base
   density derived from Hiroaki Hosono’s work is redistributed?
2. The README credits “Joost de Winter, Delft University of Technology, after Hiroaki
   Hosono” and the issue “Joost de Winter, after Hiroaki Hosono”.
   Which line should the record carry?
3. The issue names OpenAI GPT 6.2 Sol and the archive names no AI assistance.
   Is the issue’s disclosure the one to record?

## Verdict

**Mathematically sound; no gap found.**

- **Decided independently here (clean-room, exact rationals and outward-rounded
  binary64):** the premises of both densities (nonnegative, exact total $n - 10^{-9}$,
  support in the board, empty strips, symmetric); the capture of every unit square in
  each closed board; the exact cover of the pose space by decided leaves; the identity
  of the decided density with the source’s; the covering property of both lifted fields
  on their $T_1$ boards; the controls as tabulated.
- **Sampled:** 6,000 exact unit squares; wider strips on the cells that meet the far
  strip.
- **Reproduced with the source’s code (replayed only):** the package’s complete replay,
  both counts, compiled from the archived sources.
- **Read only:** the source’s six steps and its kernel, as listed under Scope.
- **Not used:** T-375 and every other registered result.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing; the choices are the owner’s.

**Kind:** `lower-bound`, two counts.
As the source presents it the claim is derived from the base density of T-375’s lineage.
As this review decided it, it is a statement about one explicit density a count and
depends on no registered result.

- **Verification (`V`):** each bound has a machine certificate that replays, which is
  the predicate of `V3`.
- **Confirmation (`C`):** the certificate is reproduced with the producer’s code and the
  claim is also decided by an independent re-implementation with a different inner
  shape, a different bounding method and different arithmetic.
  That evidence supports `C3`. Whether the record cites the producer’s replay, this
  review’s decision or both as the confirming evidence is an owner question, and so is
  whether this lane’s programs should become a registered verifier.

**Significance:** the gains are $0.00083$ and $0.00080$, each about 0.6% of the gap to
the upper bounds 13 and 14. The slit and marker steps are new to the register as
techniques; the base density and its repair are not.
T-375 was scored `S4` as a family of 95 counts; an increment of this size at two of them
by a new last step could be read as `S2` or `S3`.

**Novelty:** both values are new against the register.
Whether a note in the record should say that neither is at the limit of its field (F5)
is an owner question.

**Credit as the source states it:** Joost de Winter, after Hiroaki Hosono (issue), with
“Delft University of Technology” added in the README. AI assistance as the issue states
it: OpenAI GPT 6.2 Sol.

## What I Ran

Linux x86-64, four cores, CPython 3.14.7 run with `-I`, `gcc` and `c++` 13.3. The packet
README gives the commands.

| Run | Result | CPU (s) |
| --- | --- | ---: |
| `r1185_selftest.py`, three times, and one run stopped on the first box bound | 40 of 40 tests pass | 3,900 |
| Cost trials on six cells of the 161 field, before the checker freeze | Decided | 30 |
| `r1185_decide.py`, 161, all 576 cells | Decided | 1,160 |
| `r1185_decide.py`, 188, all 676 cells | Decided | 1,514 |
| `r1185_controls.py`, stopped in K3a, and one restart | K1 and K2a finished; stopped in K3a | 800 |
| `r1185_controls_bounded.py`, both counts, and K3d again | As in the controls table | 1,350 |
| `r1185_post.py`, both counts | Identity exact; K2b refused; 6,000 squares, none below 1 | 1,708 |
| `r1185_decide.py` on the lifted fields, whole board | Decided, both counts | 2,800 |
| The source’s `verify.py`, both counts | `PASS` for both counts | 3,921 |

Total: about 4.8 CPU-hours, against a budget of 12 for this lane.

## After the Freeze

Written after the findings freeze, reading
[`n-161.md`](../../../packing/frontier/n-161.md),
[`n-188.md`](../../../packing/frontier/n-188.md) and the open issues.

Both cases are open.
For $n = 161$ the best known packing is the $13 \times 13$ grid, so the upper bound is
13, and the verified lower bound is $64319/5000 = 12.8638$ (T-375, `V3/C3`, `S4`). The
claim raises it by $0.0008284261$ and narrows the gap from $0.1362$ to $0.1353715739$.
For $n = 188$ the upper bound is 14, again the grid, and the verified lower bound is
$138637/10000 = 13.8637$ (T-375). The claim raises it by $0.00080228$ and narrows the
gap from $0.1363$ to $0.13549772$. The other lower bounds the register holds at these
counts are lower: Hosono’s closed form T-180 ($12.8$ at 161, reported and not verified
here) and Karakuş’s general bound.
No other open issue concerns either count.

One consequence for the register.
The page for $n = 161$ says of T-375’s value that it is “reproduced with the producer’s
code”. A bound above it has now been decided without the producer’s code, and that
implies T-375’s two values at these counts.
Whether the record should say so is an owner question.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
