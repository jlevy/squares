# Joost de Winter’s Eight Strict Lower Bounds at 53, 55 to 58, 161, 188 and 217 (#1224): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the eight claims of issue
[#1224](https://github.com/jlevy/squares/issues/1224) (“Raised lower bounds for 53,
55–58, 161, 188 and 217 unit squares”, filed 2026-12-12T15:53:39Z by the account
`JoostdeWinter`), with the certificate `attachments/eight-lower-bounds.zip` (2,874,872
bytes, SHA-256 `93120484bd110a91fc5e7d7829970f88caa0d0cac57e169b577da1730289cfdb`) of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/97eaa74bf7f18730136682ca3f39b1ca7aecb27d)
at commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`. For each count, $n$ unit squares
with disjoint interiors, each free to rotate, do not fit in the closed square of side
$T$:

| $n$ | $T$ | Decimal | Field file | Rows | SHA-256 of the file |
| ---: | --- | --- | --- | ---: | --- |
| 53 | $76414514997/10^{10}$ | 7.6414514997 | `fields/53.json.gz` | 648 | `9e513c07ce724e8b1b18de5dddc15faaf97a2bf4e806a5a1ea7aeee3e631282b` |
| 55 | $7746855803/10^{9}$ | 7.746855803 | `fields/55.json.gz` | 433 | `0553d35a6b60d6b8b848bec1acc0eeb5f13b69af1fc2b79727dc6720c796409d` |
| 56 | $78210940767/10^{10}$ | 7.8210940767 | `fields/56.json.gz` | 597 | `24024009382f85b9bb56e7db73bd2d4c31e427013a832cdded60a953e4031c7d` |
| 57 | $78878343113/10^{10}$ | 7.8878343113 | `fields/57.json.gz` | 621 | `ae864667efb398b3cbcb8baf5fa6061d90bf08d6803d052a47e34eede5bf2c99` |
| 58 | $7951799/10^{6}$ | 7.951799 | `fields/58.json.gz` | 1,006 | `f900b9a4f4fa81e536347fd5011eddcea47f35eb898398727ad85fd544c44ee0` |
| 161 | $128655784261/10^{10}$ | 12.8655784261 | `fields/161.json.gz` | 9,288 | `dc12a8fea3671c792555ad458a92f7216b6498b9e6d5c70ea590d7dff4780039` |
| 188 | $346640057/25000000$ | 13.86560228 | `fields/188.json.gz` | 11,060 | `84c8219ae6fcb2985db33abca8fc823d3954c429bbc92b0cb9ea8238862ecdd9` |
| 217 | $743259/50000$ | 14.86518 | `fields/217.json.gz` | 12,980 | `74664c46d94026ebbd348e00f06868f0e54debd06a513fd841d07abd1ae0d32e` |

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning, run as the blind Stage 4
mathematical and computational review lane `r1224`, which also reviewed #1225 in
[its own document](review-2026-12-13-de-winter-1225-n38-lower.md).
The import bead is `think-n0x7`. The issue names GPT-6.3 Astra for the search, the
proofs and the verification; the package names OpenAI Codex (GPT-6); the commit that
added the zip carries a Claude Opus 5.5 co-author trailer; the checker the package runs
was written by a Claude review lane of this project.
Reviewer, checker and possibly a producer tool are of one system family (F9). The lane
froze its plan and controls, then its programs, then its findings, before it opened any
program of the package other than the four r1185 files; the digests and the order are in
[`packing/resources/web/de-winter-1224-review-2026-12-13/`](../../../packing/resources/web/de-winter-1224-review-2026-12-13/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: no gap found.
At 53, 55, 56, 57 and 58 the bounds are established by the replay of this project’s
r1185 checker, whose receipts here equal yours leaf for leaf, with the premises, the bin
rule and the cover of the pose space re-decided by this review’s own exact programs.
At 161, 188 and 217 nothing was run that decides the bound; the runs are priced above
this pass’s rule and are written up as validation blocks.**

| $n$ | Cells | Leaves | Least accepted box bound | Least exact unit square found | Status here |
| ---: | ---: | ---: | --- | --- | --- |
| 53 | 196 | 72,306 | $1 + 2.44 \times 10^{-10}$ | $1 + 1.20 \times 10^{-5}$, corner | replayed; premises and cover decided |
| 55 | 196 | 69,560 | $1 + 6.16 \times 10^{-10}$ | $1 + 1.38 \times 10^{-5}$, corner | replayed; premises and cover decided |
| 56 | 196 | 82,121 | $1 + 2.31 \times 10^{-10}$ | $1 + 2.99 \times 10^{-5}$, corner | replayed; premises and cover decided |
| 57 | 196 | 65,699 | $1 + 9.66 \times 10^{-10}$ | $1 + 2.16 \times 10^{-5}$, corner | replayed; premises and cover decided |
| 58 | 196 | 102,014 | $1 + 1.80 \times 10^{-10}$ | $1 + 2.47 \times 10^{-5}$, tilted | replayed; premises and cover decided |
| 161 |  |  |  | $1 + 1.59 \times 10^{-3}$, top wall | held; premises and field identity decided |
| 188 |  |  |  | $1 + 1.12 \times 10^{-3}$, top wall | held; premises and field identity decided |
| 217 |  |  |  | $1 + 1.18 \times 10^{-4}$, turned $45^\circ$, top wall | held; premises decided |

- **The replays match yours exactly.** `r1185_decide.py FIELD --sigma none --levels 8
  --lowest 40 --workers 2` on each of the five fields gave `DECIDED` on all 196 cells,
  with every cell’s leaf digest, leaf count, box count, job counts, least accepted bound
  and lowest estimates equal to `checks/direct-N.json.gz`. Your binary64 run and this
  host’s are the same computation.
- **What this review decided without r1185.** Each field’s premises in exact rationals
  (inside the board, positive masses, the declared total equal to the sum and below $n$,
  the eight-fold expansion symmetric); the bin rule for every tangent bin the leaves
  use; every cell’s leaf digest from the leaf lists; and the cover of the whole reduced
  pose space by the decided leaves, by an exact tree walk written here.
  Six leaves dropped one at a time each left a gap.
- **Exact cross-checks.** At every one of r1185’s 120 exact unit squares a field, this
  review’s polygon clipping gives the same rational.
  At all 588 lowest-estimate poses, r1185’s float estimate of the core’s capture lies
  below the exact capture, by at least $0.9$ to $1.8 \times 10^{-12}$ at each count: the
  rounding allowance, measured.
- **How thin is thin.** The least accepted box bounds, $2 \times 10^{-10}$ to $10^{-9}$
  above 1, are where the branch and bound stopped splitting, not the densities’ margins.
  The least exact unit-square captures this review found are $1.2$ to
  $3.0 \times 10^{-5}$ above 1, at the corner square for 53, 55, 56 and 57 and at a
  square turned by $42^\circ$ for 58. The axis-parallel squares of your
  `checks/limiting-polynomials.json` would capture exactly 1 at central gaps 1.05 to 10
  times the widths you chose (read after the freeze).
- **Your rounding argument at 217 is right.** PROOF.md’s $4 \cdot 15 \cdot 2^{-53}$
  bound holds; at $2^{-53}$ a component the $10^{-14}$ allowance covers coordinates up
  to 22.5, and the cosine and sine are in fact correctly rounded, so the error is half
  that. Eight levels add no new condition (F2).
- **161 and 188.** This review rebuilt both final fields from the lifted fields of the
  #1185 review as PROOF.md and README.md describe and obtained your files row for row.
  Both routes, the integer kernel on the gaps and the whole-board `--direct` run, are
  held (F6).

Ten findings, all notes; one of them (F3) concerns this project’s checker, not your
work. There are three [questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own programs in exact arithmetic.
*Replayed* means this project’s r1185 checker, the program the author ran, was run here
and printed what the author’s receipt says.
*Measured* means an exact measurement that decides nothing about a bound.
*Read only* means the statement was read and nothing was run.
*Held* means the run that decides it is priced above this pass’s rule; a validation
block is written below.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| $s(53) > 76414514997/10^{10}$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| $s(55) > 7746855803/10^{9}$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| $s(56) > 78210940767/10^{10}$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| $s(57) > 78878343113/10^{10}$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| $s(58) > 7951799/10^{6}$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| $s(161) > 128655784261/10^{10}$ | held; premises and field identity decided; measured | no finding against it |
| $s(188) > 346640057/25000000$ | held; premises and field identity decided; measured | no finding against it |
| $s(217) > 743259/50000$ | held; premises decided; measured | no finding against it |
| The r1185 rounding allowance covers coordinates up to 15 | decided, by reading | true; up to 22.5 at the stated error (F2) |
| The fields at 161 and 188 are the lifted fields of the #1185 review scaled, cut at 3.95 and 4.25, and split at the centre | decided | identical row for row |
| `source/lift-161.json.gz` and `lift-188.json.gz` are the #1185 review’s receipts | decided | byte for byte |
| The central gaps are near the limits of the densities (section 4) | read only; recomputed by the package after the freeze | each limit is one axis-parallel square’s, at 1.05 to 10 times the chosen width; statements about the densities only, as PROOF.md says |
| How the fields were built (`construct.py`) | not needed | each field decides on its own |
| Gains over the register | arithmetic | $1727/500000$, $17/100000$, $9/200000$, $1/2000$, $1/25000$, $19/20000$, $11/10000$, $257/100000$ |
| Credit Joost de Winter after Hiroaki Hosono | read only |  |
| AI assistance | read only | named three ways (F9) |

## Scope

**Read before the plan was frozen.** The lane’s brief; issues #1224 and #1225 as cached
JSON; the import beads’ notes of the triage lanes; on `main`, the
[review of #1214](review-2026-12-12-de-winter-1214-n210-upper.md) and its packet, the
[review of #1185](review-2026-12-10-de-winter-1185-n161-n188-lower.md) and its packet’s
README and digests, and `r1185_bnb.c` of that packet; the register entries T-362, T-375
and T-380 and the frontier lower-bound lines at the ten counts; the package files
`README.md`, `PROOF.md`, `SOURCES.md`, `ISSUE.md`, `results.csv`, `SHA256SUMS`,
`integer/INTEGER_CHECKER.md`, `checks/integer-inputs.txt` and the structure of every
field, source and receipt file, as data.

**Read between the plan and the checker freeze.** Nothing further of the subjects.

**Read between the checker and the findings freeze.** `r1185_common.py`,
`r1185_decide.py` and `r1185_cover.py` of the #1185 packet, for the audit (A1); the
triage entry for #1224 in the requests record of the triage lane; the entry
`V-de-winter-1185-review-slit-bnb` in `verifiers.yaml`; the line of the
[review of #1134](review-2026-12-06-de-winter-1134-eight-lower.md) that records the
kernel’s digests, for F6; and `checks/limiting-polynomials.json` as data, for F5.

**Read after the findings freeze.** The package’s `verify.py`, `direct.py`, `limits.py`,
`controls.py`, `construct.py`, `slits.py` and `upstream.py`, as programs: none opens a
network connection, and their only subprocesses are `r1185_decide.py`, the C++ compiler
and the kernel’s batch program.
Then the triage entries for #1224 and #1225 in the requests record on `main` at
`f0526b8482`, and the reviews on `main`, which hold no earlier review of either issue.
What these changed is under [After the Freeze](#after-the-freeze).

**Run after the findings freeze.** The package’s `verify.py --quick`, once, offline, in
a copy. It imports the zip’s r1185 Python files and compiles the integer kernel and runs
its controls. No other program or mode of the package was run, nor the zip’s
`r1185_bnb.c`. `Summary.pdf` was not opened.

## Custody and Licences

- The source was read from a `git clone --no-checkout` at the pin; the zip was written
  out with `git cat-file` into a directory of its own, and its SHA-256 matches the pin
  and its line in `attachments/SHA256SUMS`. All 52 lines of the package’s `SHA256SUMS`
  match.
- `r1185/r1185_bnb.c`, `r1185_common.py`, `r1185_cover.py` and `r1185_decide.py` are
  this project’s
  [`de-winter-n161-n188-1185-review-2026-12-10/programs/`](../../../packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/README.md)
  files byte for byte, and `r1185/LICENSE` is this repository’s `LICENSE`.
- `source/lift-161.json.gz` and `lift-188.json.gz` are that packet’s
  `out/lift-161.json.gz` and `out/lift-188.json.gz` byte for byte, and
  `source/161.json.gz` and `188.json.gz` decompress to the two lifted fields that review
  decided (`a4cbe518…11e1`, `5277a278…4389`).
- `integer/LICENSE` is the author’s MIT licence; the root licence of the repository is
  MIT, copyright Joost de Winter.
- The packet retains none of the package’s files: digests, this review’s programs and
  their receipts only.

## The Argument, Re-Derived

**The contradiction.** Each row $([x_0, y_0, x_1, y_1], m)$ puts $m/8$ uniformly on each
of the eight images of its rectangle under the symmetries of $[0, T]^2$, keeping
multiplicity (PROOF.md, line 7). The result $\mu$ is absolutely continuous, so
boundaries of squares carry no mass, and if every closed unit square
$Q \subseteq [0, T]^2$ has $\mu(Q) \ge 1$, then $n$ packed squares would carry at least
$n > \mu([0, T]^2)$. The infimum $s(n)$ is attained, so $s(n) > T$ (line 17).

**The reduction.** $\mu$ is invariant under the eight symmetries, which move any centre
into $[T/2, T]^2$ and, with the transposition, any angle into $[0, \pi/4]$ (line 21).
With $t = \tan(\theta/2) \in [0, \sqrt 2 - 1]$ the half-width of the square along an
axis is $\rho(t) = (1 + 2t - t^2)/(2(1 + t^2))$, increasing in $t$ up to the fold, so
the centres to check at $t$ are $[T/2, T - \rho(t)]^2$.

**The core lemma.** For a tangent bin $[a, b]$ with midpoint $m$, the quantity
$z = \max((m - a)/(1 + am), (b - m)/(1 + bm))$ is the largest $\tan(\lvert \delta
\rvert/2)$ over the bin, $\delta$ the angle from the midpoint direction.
A square of side $B$ at the midpoint direction lies inside a unit square at relative
angle $\delta$ with the same centre exactly when
$B(\lvert\cos\delta\rvert + \lvert\sin\delta\rvert) \le 1$, and with
$\tau = \tan(\lvert\delta\rvert/2)$ that sum is
$f(\tau) = (1 + 2\tau - \tau^2)/(1 + \tau^2)$, whose derivative
$2(1 - 2\tau - \tau^2)/(1 + \tau^2)^2$ is nonnegative up to $\sqrt 2 - 1$. For
$B = 1 - 2z$,

$$
(1 - 2z)(1 + 2z - z^2) - (1 + z^2) = 2z^2(z - 3),
$$

so the bin rule of PROOF.md line 39, $B(1 + 2z - z^2)/(1 + z^2) < 1$, holds for every
$0 < z < 3$; with $0 < z < 1/2$ it also gives $0 < B < 1$. Every bin of the tree has
$z \le 7/10000$. The rule is checked exactly bin by bin all the same (below).

**The bound on a box.** For a convex core $K$ and a rectangle $R$, Brunn–Minkowski in
the plane makes $p \mapsto \sqrt{\lvert R \cap (p + K)\rvert}$ concave where it is
positive, so on a box whose four corners all meet $R$ in positive area,
$\lvert R \cap (p + K)\rvert \ge \sum_j \lambda_j (2g s_j - g^2)$ for any $g$ and lower
bounds $s_j$ of the corner square roots, an affine function of the barycentric weights
whose least value is at a corner (PROOF.md lines 65 to 71; `r1185_bnb.c` lines 19 to
35). Rectangles inside every core of the box count whole; any other rectangle may be
dropped.

**The cover.** A leaf $(\ell, i, \text{box})$ asserts the bound for every tangent in bin
$i$ of level $\ell$ and every centre in the closed box.
The leaves of a cell cover the cell when, walking down from the 296 level-0 bins, each
bin’s region of the cell, clipped to $[T/2, T - \rho(a)]^2$, minus its own leaves, is
covered by its four children, and nothing is left at the last level.
The cells tile $[T/2, T - 1/2]^2$, which contains every centre needed.

**161 and 188 by the gap route.** The review of #1185, behind T-380, decided the lifted
fields on their own boards (sides $12.8641284261$ and $13.86420228$). Scaling every mass
by a factor $\kappa \ge 1$ multiplies every capture by $\kappa$. Opening empty gaps by
translating blocks leaves the capture of any square that misses every gap equal to that
of its translate on the board before, which lies inside that board (PROOF.md line 51);
the squares that meet a gap are left to the integer kernel (lines 53 to 61). This review
checked the arithmetic of this route but ran neither of its parts.

## What This Review Decided With Its Own Programs

All of it in `fractions.Fraction` under CPython 3.14.7 with `-I`, from the field files
as data.

**Premises (D1).** All ten fields of the two issues: strict reading (exact keys, numbers
as `p` or `p/q` strings, no duplicate keys), every row inside the board with positive
area and mass, the sum of the masses equal to the declared total, the total below $n$,
the claimed $n$ and side, and the expansion with multiplicity symmetric under all eight
maps.

| $n$ | Rows | Distinct rectangles after expansion | $n$ minus the total | Premises |
| ---: | ---: | ---: | --- | --- |
| 53 | 648 | 5,024 | $10^{-10}$ | true |
| 55 | 433 | 3,288 | $10^{-10}$ | true |
| 56 | 597 | 4,560 | $10^{-10}$ | true |
| 57 | 621 | 4,888 | $10^{-7}$ | true |
| 58 | 1,006 | 7,632 | $10^{-8}$ | true |
| 161 | 9,288 | 64,944 | $10^{-9}$ | true |
| 188 | 11,060 | 77,248 | $10^{-9}$ | true |
| 217 | 12,980 | 90,164 | $10^{-9}$ | true |

**The bin rule and the leaf digests (D2).** For every cell of every replay, the SHA-256
of the leaf list written by the run equals the cell’s `leaves_sha256`, and every bin the
leaves use is a bin of the tree whose $z$ and $B = 1 - 2z$ satisfy the rule exactly:
4,217, 3,778, 8,125, 1,454 and 10,323 distinct bins at 53, 55, 56, 57 and 58, largest
$z = 7/10000$.

**The cover.** `r1224_cover.py`, written after the checker freeze (disclosed in the
packet), walks each cell’s leaves as above in exact rationals.
Every cell of the five replays is covered with no gap.
With one leaf removed (the first and last level-0 leaf of a cell, a level-3, a level-7
and the last leaf of the corner cell, and one interior leaf), each of the six runs
reports a gap.

**161 and 188 (S2).** From `source/161.json.gz` and `188.json.gz` alone: the total of
the lifted field scaled to $n - 10^{-9}$ by $\kappa = 1.000793604\ldots$ (161) and
$1.000231019\ldots$ (188), both above 1; every rectangle split at $79/20$, $17/4$,
$T_1 - 17/4$ and $T_1 - 79/20$ with $3/10000$ opened at each cut; then split at the new
centre with $1/4000$ (161) or $1/5000$ (188). The result equals `fields/161.json.gz` and
`fields/188.json.gz` row for row and in order, with the claimed sides.

**Exact samples (S1).** Unit squares and cores clipped against the expanded density in
rationals: the 120 squares of each replay’s `--lowest 40` list (control K5), the core at
each of the 588 lowest-estimate poses (K6), local minima of a float search started from
those squares and from grids over the reduced pose space, uniformly random squares, and
the corner square. None captures less than 1.

| $n$ | Exact squares | Least unit-square capture | Where | Least core capture (K6) | Exact minus r1185 estimate, least |
| ---: | ---: | --- | --- | --- | --- |
| 53 | 326 | $1.0000120154$ | $t = 0$, the corner | $1.00000067$ | $1.18 \times 10^{-12}$ |
| 55 | 326 | $1.0000137948$ | $t = 0$, the corner | $1.00000127$ | $8.93 \times 10^{-13}$ |
| 56 | 326 | $1.0000298571$ | $t = 0$, the corner | $1.00000068$ | $1.15 \times 10^{-12}$ |
| 57 | 326 | $1.0000215608$ | $t = 0$, the corner | $1.00000269$ | $1.21 \times 10^{-12}$ |
| 58 | 326 | $1.0000246887$ | turned $42.2^\circ$, centre $(5.4884, 6.7190)$ | $1.00000074$ | $1.84 \times 10^{-12}$ |
| 161 | 190 | $1.0015932155$ | $t = 0$, top wall, $x = 8.5131$ |  |  |
| 188 | 206 | $1.0011169586$ | $t = 0$, top wall, $x = 9.4964$ |  |  |
| 217 | 185 | $1.0001184463$ | turned $45.0^\circ$, top wall, $x = 9.4322$ |  |  |

The least values are upper bounds on each density’s true least capture, not lower
bounds; only the replays bound it below.

## The Replays

This project’s
[`r1185_decide.py`](../../../packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs/r1185_decide.py),
unchanged, compiled with `gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math`, two
workers, `--sigma none --levels 8 --lowest 40`, the other options at the defaults the
author’s receipts record.

| $n$ | Status | Boxes | Least accepted bound | Identical to `checks/direct-N.json.gz` | CPU here (s) | CPU, source (s) |
| ---: | --- | ---: | --- | --- | ---: | ---: |
| 53 | `DECIDED`, 196 of 196 | 9,459,500 | 1.000000000243779 | yes | 110.0 | 406.4 |
| 55 | `DECIDED`, 196 of 196 | 6,694,854 | 1.0000000006164473 | yes | 77.3 | 260.2 |
| 56 | `DECIDED`, 196 of 196 | 11,575,268 | 1.0000000002305989 | yes | 139.8 | 373.9 |
| 57 | `DECIDED`, 196 of 196 | 6,963,646 | 1.0000000009664378 | yes | 110.0 | 329.7 |
| 58 | `DECIDED`, 196 of 196 | 8,215,664 | 1.000000000179543 | yes | 251.1 | 711.0 |

“Identical” covers the parameters, the field digest and, for every cell, the verdict,
leaf count, leaves by level, leaf digest, box count, jobs, partial jobs, gaps, least
accepted bound and three lowest estimates; only the CPU fields differ.
CPU here is the branch and bound’s, summed over cells; the program’s own
`cpu_seconds_this_invocation` does not count pool workers started by Python 3.14’s
default `forkserver` method, so it reads 2 to 4 seconds here.

## The Rounding Allowance at 217 and at Eight Levels (A1)

`r1185_bnb.c` (lines 45 to 56) defines each core region by floats $c$, $s$ and offsets,
pulls the offsets inward by their own rounding and by a further
$\mathrm{SL} = 10^{-14}$, and argues that a float projection $c\,x + s\,y$ differs from
the exact one by at most $2 \cdot 14 \cdot 2^{-53}$ at a point and as much at a centre,
for coordinates in $[0, 14]$. Every other rounding in the bound is directed (`dn`, `up`)
or covered by the deflation factor $(N + n_{\text{act}} + 64)\, 2^{-52}$.

- The only quantity that grows with the coordinates is this direction error,
  $2^{-53}(\lvert x\rvert + \lvert y\rvert)$ at each of the point and the centre.
  At $L = 15$ it is $4 \cdot 15 \cdot 2^{-53} = 6.66 \times 10^{-15} < 10^{-14}$, as
  PROOF.md line 43 says.
  The allowance holds while $4L \cdot 2^{-53} < 10^{-14}$, that is for $L < 22.5$.
- The direction is computed as `float(Fraction)` of $(1 - m^2)/(1 + m^2)$ and
  $2m/(1 + m^2)$ (`r1185_common.py`), correctly rounded, so each component is within
  $2^{-54}$, half the stated error.
- The half-side `H` is the float below $B/2$; rectangle bounds, densities and masses are
  rounded toward less mass (`f_dn`, `f_up`); the threshold is `f_up(1)` $= 1$; cell and
  job boxes are rounded outward.
- Deeper levels change no condition: each bin’s $z$, $B$ and premise are exact, and $z$
  only shrinks with depth.

The size of the allowance can be read off directly: at every lowest-estimate pose of the
five replays, r1185’s estimate of the core capture is below this review’s exact value,
by at least $0.9$ to $1.8 \times 10^{-12}$ at each count and at most
$1.8 \times 10^{-11}$; the least gap is close to the deflation term
$(N + n_{\text{act}} + 64)\, 2^{-52}$ for $N$ between 3,288 and 7,632 rectangles.
The least accepted bounds here exceed 1 by $1.8 \times 10^{-10}$ or more, a hundred
times that.

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| K0a to K0h: this review’s programs on synthetic fields | as stated in `controls-plan.json` (K0a to K0g), and K0h for the rebuild | 9 of 9 self-tests, before the checker freeze |
| K1: every mass times $\varphi = 1 - 2(c_{\min} - 1)$, $c_{\min}$ the least capture found, on the cell of that square, eight levels | not decided; an exact square below 1 | not decided at any of the five: `REFUTED` at 53, 55, 56 and 57 (1,006 to 1,508 boxes), `NOT_DECIDED` at 58 (1,753,416 boxes); that square of the scaled field captures $0.999988$, $0.999986$, $0.999970$, $0.999978$ and $0.999975$ exactly |
| K2: an empty margin of $1/1000$ around the board, on the cell of the least wall square, two levels | reported; an exact square below 1 expected | `REFUTED` at all five; the square moved to the new corner captures $0.616$, $0.701$, $0.186$, $0.533$ and $0.866$ exactly |
| K3: every mass times $n$ over the total | refused by r1185’s premises and by this review’s | `PREMISES_FAIL` (exit 2) and refused, all five fields |
| K4: one row moved outside, one mass negated, the declared total raised by $10^{-30}$ | refused | refused, each by the named premise, all eight fields |
| K5: this review’s exact value at each square of r1185’s list | equal rationals | equal, 120 of 120 at each field |
| K6: exact core capture at r1185’s lowest-estimate poses | not below the estimate by more than $10^{-9}$ | never below it; exceeds it by $0.9$ to $1.8 \times 10^{-12}$ at least |
| Cover, one leaf removed (added after the checker freeze) | a gap | a gap, 6 of 6 |

## Trust Boundaries

| Component | Decided here independently | Rests on |
| --- | --- | --- |
| Premises of each field | yes, exact | this review’s reader and CPython’s `Fraction` |
| The reduction, the core lemma, the bin rule | yes: re-derived; every bin used checked exactly | the identity above |
| The cover of the pose space by the leaves | yes, exact, written after the checker freeze | the leaf lists the replay wrote |
| Each leaf’s box bound | no | `r1185_bnb.c` and the floats `r1185_decide.py` and `r1185_common.py` give it, read here (A1) and replayed with the author’s digests |
| The least captures | measured only | this review’s exact clipping |
| 161 and 188 by the gap route | the field identity only | the #1185 review’s r1185 decision of the lifted fields at six levels, and the author’s integer kernel, not run here |
| 217, 161 and 188 whole-board | no | held |

This review’s programs and the package share no code.
They share the field files, the theorem, and the description of r1185’s leaves and tree,
which this review read before writing its cover check.
The decision of each leaf is r1185’s alone.

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): the decision is a same-implementation replay, and the fields were tuned
against that implementation.** The four r1185 files of the zip are this project’s
checker byte for byte, and the receipts this review obtained equal the author’s cell for
cell, so the replay shows the same program on the same file gives the same tree on two
machines. It does not show that the box bounds are right: the gaps were widened, by the
package’s own account (README.md line 49, `checks/limiting-polynomials.json`), close to
what each density allows, and a program that accepted too much would have been exploited
by that search as readily as a correct one.
What this review adds independently is the premises, the bin rule, the leaf digests, the
cover and the exact samples; what it shares with the producer is r1185’s box bound.
Confirmation: reproduced with the producer’s code, with the premises, bins and cover
re-implemented.

**F2 (note): PROOF.md’s rounding argument at 217 is correct, with room.** Line 43 bounds
the direction error over a point and a centre by
$4 \cdot 15 \cdot 2^{-53} < 6.67 \times 10^{-15}$, below r1185’s $\mathrm{SL} =
10^{-14}$; that is the only term of `r1185_bnb.c`’s argument (lines 45 to 56) that grows
with the coordinates.
It holds up to $L = 22.5$ at the stated $2^{-53}$, and the components are correctly
rounded, within $2^{-54}$. Running eight levels where the #1185 review ran six adds no
condition: the bin rule is exact per bin and $z$ shrinks.

**F3 (note, for the owner): r1185 does not enforce the range its rounding argument
assumes.** The comment says coordinates are in $[0, 14]$ (`r1185_bnb.c` lines 8 and 49),
and neither `r1185_common.py` nor `r1185_decide.py` checks the board side or the
rectangle coordinates against any bound.
The 217 field, at 14.865, is outside the comment’s range and inside the range where the
argument holds (F2). A field on a board of side 22.5 or more would be accepted under an
allowance that no longer covers the direction error.
A one-line check of the side, or an allowance computed from it, would close this; the
program is this project’s registered verifier `V-de-winter-1185-review-slit-bnb`.

**F4 (note): the thin accepted bounds are the stopping rule, and the margins are
measured.** A box is accepted as soon as its bound reaches 1, so the least accepted
bound records how far the last split cleared 1. The measured margins are the least exact
captures: $1.2 \times 10^{-5}$ to $3.0 \times 10^{-5}$ at 53, 55, 56 and 57, all at the
axis-parallel corner square, and $2.5 \times 10^{-5}$ at 58 at a square turned by
$42^\circ$ away from the walls.
These are about $10^{7}$ times the rounding allowance (K6).

**F5 (note): the corner square is the least found at four counts.** At 53, 55, 56 and 57
the least capture found is the axis-parallel unit square in the corner of the board,
which no central gap reaches; r1185’s own `--lowest 40` list finds it, and neither float
search found lower. Read as the lower-left corners of axis-parallel unit squares in the
final fields, the five positions in `checks/limiting-polynomials.json` capture $1.0040$,
$1.0048$, $1.0017$, $1.0134$ and $1.0014$ exactly (53, 55, 56, 57, 58), far above those
corners, so this review could not tie that file to any square it measured.
What its entries describe is asked below; PROOF.md section 4 was read as statements
about the densities only.
*After the freeze:* the five squares are the file’s, at the chosen widths
([After the Freeze](#after-the-freeze)).

**F6 (note): 161 and 188 are not decided here, by either route.** The default route
rests on the #1185 review’s six-level r1185 decision of the lifted fields, a decision of
this project, and on the author’s integer kernel for the squares that meet the new gaps;
`integer/gram.cpp` and `integer/kernel.py` have the SHA-256 digests the
[review of #1134](review-2026-12-06-de-winter-1134-eight-lower.md) records for T-362’s
kernel (`97ba749f…`, `375c51df…`), which that review audited; it was not run here.
The `--direct` route needs no premise, and README.md line 26 says the original runs used
the gap proof instead.
Both are held, with validation blocks below.
This review decided that the final fields are the lifted fields transformed as stated.

**F7 (note): 217 is not decided here.** Its only decision is the author’s whole-board
r1185 run (4,712.6 CPU-seconds); its premises hold and no exact square found captures
less than $1.000118$.

**F8 (note, for the owner): the README says no issue was filed.** README.md line 3: “No
external issue was filed by this calculation.”
The issue was filed from the account that owns the source repository, 1 minute 18
seconds after the commit that added the zip.
Read as a statement about the calculation, not the person, it is consistent; it is the
sentence #1214’s review asked about.

**F9 (note): three AI disclosures, one system family with this review.** The issue says
the search, the proofs and the verification were done by GPT-6.3 Astra; `ISSUE.md` line
3 and `SOURCES.md` line 3 say OpenAI Codex (GPT-6) assisted; commit `290d24c`, which
added the zip, carries a `Co-Authored-By: Claude Opus 5.5` trailer.
The checker that decides six of the eight claims was written by a Claude review lane of
this project, and this reviewer is Claude.

**F10 (note): the record of which counts each issue supersedes.** At 53, 161, 188 and
217 the same author’s #1219, #1221 and #1220, filed earlier the same day, state lower
bounds that these replace.
This review read none of them.

## Things That Did Not Go to Plan

Each is kept as it happened.

- **Three programs were written after the checker freeze.** `r1224_receipts.py` compares
  the replays with the author’s receipts, recomputes the leaf digests and the bin rule
  from the leaf lists, builds and checks the poses of K5 and K6, and compacts receipts
  for the packet; `r1224_controls.py` writes the mutated fields of K1 to K4 and picks
  the squares of K1 and K2; `r1224_cover.py` is the cover check, which the plan did not
  have (it would have rested on r1185’s own).
  All three take their arithmetic from the frozen `r1224_exact.py` and `r1224_field.py`.
  The packet marks them.
- **The float search ran twice.** First at the frozen defaults (a grid of 60 centres by
  9 angles), then at 120 by 17 with 100 uniformly random squares, which the plan lists
  and the first run lacked.
  At 188 the second run found a lower square ($1.001117$ against $1.001285$); at the
  other counts the least values agree to $10^{-12}$.
- **K2 at eight levels stalled.** On 55 it ran 2 minutes 48 seconds without a verdict,
  as the #1185 review’s K3a had, and was stopped; its outputs and the first K1 outputs
  were deleted. K1 was then run at eight levels under a 300-second wall cap, tighter than
  the plan’s 10 CPU-minutes, and K2 at two levels under a 120-second cap.
  On the main field at 38, K1 reached its cap without a verdict and was rerun at two
  levels (see the
  [review of #1225](review-2026-12-13-de-winter-1225-n38-lower.md#controls)).
- **r1185’s CPU field undercounts.** `cpu_seconds_this_invocation` does not include the
  pool workers that Python 3.14’s default `forkserver` method starts, so the CPU quoted
  here is the branch and bound’s, summed over cells.
- **The machine was shared.** Other lanes ran on the same four cores, so wall times are
  longer than the CPU suggests, and the CPU of the first replay at 38 is inflated.
- **Five squares were added for F5.** The positions in
  `checks/limiting-polynomials.json` were evaluated after the checker freeze with the
  frozen exact program.

## Questions for the Owner

This review decides none of these.

1. **Confirmation.** At 53 and 55 to 58 the evidence is a replay of this project’s own
   checker, which the producer ran and tuned against, with the premises, bins and cover
   re-decided independently and the box bounds shared (F1). Which `C` rung that
   supports, and whether `same-implementation` is the relation to record, is the
   owner’s.
2. **Held runs.** Open validation beads for 217 and for 161 and 188 from the blocks
   below, and say whether the default route at 161 and 188, which rests on the author’s
   integer kernel, is acceptable or whether `--direct` is required.
3. **r1185’s range (F3).** Whether to add the check to the retained program, which is a
   registered verifier in a dated packet, or to record the limit beside it.
4. **Supersession.** How #1219 to #1221 are recorded once these stand (F10).
5. **Significance.** S3 is confirmed below.

## Questions for the Author

1. README.md line 3 says no external issue was filed by this calculation.
   Is #1224 the filing of these results?
2. Which AI assistance should the record carry: GPT-6.3 Astra, as the issue says; OpenAI
   Codex (GPT-6), as `ISSUE.md` and `SOURCES.md` say; and is the Claude Opus 5.5 trailer
   on commit `290d24c` an assistance to record?
3. README.md line 26 says the original runs at 161 and 188 used the gap proof.
   Have you run the `--direct` route since, and what did the four integer-kernel stages
   cost (line 24 says only “substantial CPU time”)?

A fourth question, on `checks/limiting-polynomials.json`, was withdrawn after the
freeze: PROOF.md section 4 answers it.

## Verdict

- **53, 55, 56, 57, 58: the bounds hold, given the box bounds of r1185.** Replayed with
  this project’s checker, the producer’s own, with receipts equal to the author’s leaf
  for leaf; premises, bin rule, leaf digests and the cover of the whole reduced pose
  space decided independently in exact arithmetic; the rounding argument re-derived; no
  exact square below 1. Confirmation: reproduced with the producer’s code, with named
  components re-implemented.
- **161, 188, 217: not decided here.** Premises decided; the 161 and 188 fields
  identified exactly with the stated transformations of the #1185 review’s lifted
  fields; exact samples measured, none below 1. Held for validation.
- **PROOF.md:** sound as far as it was checked: sections 1 to 3 re-derived, section 4
  read as statements about the densities only.

## After the Freeze

Written after the findings freeze (`dba06250e8`), from the reading listed under
[Scope](#scope) and one run of the package.
The last paragraph lists every change made above since that commit.

**No earlier review to compare.** `main` at `f0526b8482` holds no review of #1224 or
#1225. Its triage entry for #1224 opened `think-35wp` for the replay at 217 and
`think-u5ps` for `--direct` at 161 and 188, which the blocks below match, and raised the
two points F1 and A1 answer: the replay repeats the implementation the source ran, and
`r1185_bnb.c`’s rounding argument is written for $[0, 14]$.

**The package’s quick checks pass here.** `verify.py --quick`, run once in a copy with
the project’s interpreter, `-IBu` and an empty environment, offline, exited 0 after 51
CPU-seconds. It checked the 52 digests; ran its two controls, squares at 56 and 58 on
either side of 1 at two gap widths by exact clipping, and a missing level-0 bin that
`r1185_cover.py` reports; recomputed `checks/limiting-polynomials.json` exactly; rebuilt
all eight fields from `source/`; audited the summaries in `checks/direct-N.json.gz`,
which hold no leaves; matched 161 and 188 to the #1185 review’s fields and receipts; and
ran the integer kernel on its controls only, as its output says.
It decides none of the bounds.
It adds the author’s rebuild of the six fields this review did not rebuild, 53, 55 to 58
and 217, and it agrees with every number this review took from the receipts.

**F5’s question is answered by PROOF.md section 4 and `limits.py`.** Each entry is an
axis-parallel unit square with lower-left corner $(x, y)$ on the board before the
central gap, below and left of its centre, so the same square on the final board.
Its polynomial is that square’s capture minus 1 as a function of the gap’s width $w$, on
a bracket of $10^{-13}$ around the root, and the root is the width at which the capture
falls to 1. The final fields are those boards with the central gap inserted
(`construct.py`), so the captures F5 measured, $1.0040$ to $1.0134$, are these squares
at the chosen widths; the roots are 1.05 (53), 1.31 (55), 1.99 (56), 1.26 (57) and 10.0
(58) times the widths.
Section 4 also names tilted squares that fail sooner, at 1.33 times the width at 56 and
6.25 times at 58, and the package’s controls confirm both.
This review read section 4 before the freeze and did not connect it to the file.

**F3 stands for r1185 itself.** The author’s wrappers check the range: `direct.py` line
29 refuses a receipt unless the board’s side is below 15, and the #1225 package’s
`verify.py` line 52 refuses a leaf box with a coordinate of 15 or more.
This review’s replays ran r1185 without either.

**F6 is unchanged.** `upstream.py` matches `source/lift-161.json.gz` and
`lift-188.json.gz` to the #1185 review’s fields and receipts, and `slits.py` runs the
integer kernel over the tangent intervals of the squares that meet the new gaps: 261,
259, 252 and 240 at 161, and 280, 260, 288 and 300 at 188, as the quick run counted
them.

**Changed above after the freeze:** the Scope paragraphs on reading and running; the
last sentence of the summary’s fourth bullet and its count of questions; the
Claims-by-Status row on the limits; the K0 row of the controls; a pointer at the end of
F5; the third question for the author, reworded to cite README.md line 26; and the
fourth, withdrawn. No verdict or grade changed.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing; the choices are the owner’s.

**Kind:** `lower-bound`, eight counts.
As the source presents them, each field adds a central gap or further slits to an
earlier field (`construct.py`). As this review decided them, each is a statement about
one explicit density.
At 53, 55 to 58 and 217 it depends on no registered result; at 161 and 188 the default
route depends on the #1185 review’s decision behind T-380, and `--direct` would depend
on none.

- **Verification (`V`):** each bound has a machine certificate that replays, the
  predicate of `V3`; five of the eight were replayed here.
- **Confirmation (`C`):** at 53 and 55 to 58, one complete replay, reproduced with the
  producer’s code, which is also this project’s registered verifier
  `V-de-winter-1185-review-slit-bnb`, with the premises, bin rule, leaf digests and
  cover re-decided by this review’s own programs (F1).
  [result-import.md](../../../packing/campaign/result-import.md) asks for one complete
  replay for `C3`. Whether the relation is `same-implementation`, and what the shared
  box bound means for the rung, are the owner’s. At 161, 188 and 217 nothing was
  replayed; their rungs wait on the blocks below.

**Significance:** `S3`, confirmed for the issue.
The raises run from $0.00004$ (58) to $0.003454$ (53) over T-362 (`S4`, eight counts
with 53 and 55 to 58), T-380 (`S3`, 161 and 188) and T-375 (`S4`, a family with 217).
Each is a substantive case result by the method of T-362 and T-380, with gaps and slits
added and no new technique, and T-380 was scored `S3` for raises of this kind at two
counts.

**Novelty:** all eight values are new against the register.
At 53, 161, 188 and 217 they also pass the same author’s pending #1219 to #1221 (F10).

**Credit as the source states it:** Joost de Winter, after Hiroaki Hosono (the issue,
`ISSUE.md` line 3); `SOURCES.md` line 3 adds that the project credits Tokoharu and Levy
in the T-362 lineage.
AI assistance as stated: GPT-6.3 Astra (the issue), OpenAI Codex (GPT-6) (`ISSUE.md`,
`SOURCES.md`), and a co-author trailer on commit `290d24c` (F9).

## Validation Blocks

Three runs decide what this review left undecided.
None was run; the first two are the beads the triage opened.
`PKG` is the zip at the pin unpacked into a directory of its own, `W` a scratch
directory, and the commands run from `packing/` with `PY` set to `.venv/bin/python3 -I`.

### 217, Whole Board

- Claim: $s(217) > 743259/50000$, by `fields/217.json.gz` (SHA-256 `74664c46…d32e`), all
  784 cells decided by r1185 at eight levels.
- Run:
  `$PY resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs/r1185_decide.py PKG/fields/217.json.gz --sigma none --levels 8 --lowest 40 --workers 2 --workdir W/w217 --out W/decide-217.json`,
  then this review’s `r1224_receipts.py compare` against
  `PKG/checks/direct-217.json.gz`, `r1224_receipts.py leaves` and `r1224_cover.py`, as
  for 53 in the packet’s
  [README](../../../packing/resources/web/de-winter-1224-review-2026-12-13/README.md#how-to-run).
- Cost: 4,712.6 CPU-seconds at the source; about 0.35 to 0.5 CPU-hours here, since the
  replays at 53 and 55 to 58 took 0.27 to 0.37 of the source’s CPU on this host; the
  checks after it take about a minute.
- Budget status: held by this pass’s brief; bead `think-35wp`.
- Possible subset under the cap: any band of cells, such as the cell of the least square
  found, `--cells "8,27"`; none decides the bound.
- Depends on: nothing registered.
- Done when: 784 of 784 cells are `DECIDED`, the receipt equals the author’s in every
  field but CPU, every leaf digest and bin is recomputed, and the cover has no gap.
- Machine note: two workers on a shared four-core host; the leaf lists come to about 40
  MB.

### 161 and 188, `--direct`

- Claim: $s(161) > 128655784261/10^{10}$ and $s(188) > 346640057/25000000$, by
  `fields/161.json.gz` and `fields/188.json.gz` decided as whole boards, with no premise
  from T-380 and no integer kernel.
- Run: the command above on each field, then the same checks; the source made no such
  run and ships no receipt to compare.
- Cost: the triage’s estimate is about 0.75 CPU-hours for both, from the #1185 review’s
  1,128.5 and 1,477.4 CPU-seconds for boards of about this size at six levels.
  The five new gaps on each axis lower the margins of the squares that straddle them, so
  it may take longer, or leave cells `NOT_DECIDED`.
- Budget status: held by this pass’s brief and gated on the owner’s choice of route;
  bead `think-u5ps`.
- Possible subset under the cap: the cell at the board’s centre, `--cells "0,0"`, whose
  squares meet the central gap on both axes, shows in minutes whether r1185 decides
  there at eight levels.
- Depends on: nothing registered.
- Done when: 576 of 576 cells (161) and 676 of 676 (188) are `DECIDED`, with the leaf
  digests, bins and cover checked; a cell left `NOT_DECIDED` sends that count back to
  the default route.
- Machine note: as for 217.

### 161 and 188, the Default Route

- Claim: the same two bounds, by the #1185 review’s decision of the lifted fields and
  the author’s integer kernel on the 1,012 (161) and 1,128 (188) tangent intervals of
  the squares that meet the new gaps.
- Run: the package’s `verify.py 161 188`, in a copy of `PKG`, offline, with `-IBu`; it
  compiles `integer/gram.cpp` with `c++`.
- Cost: not stated; README.md line 24 says “substantial CPU time”, and the quick run’s
  kernel controls took seconds.
- Budget status: gated on the owner’s decision whether this route is acceptable
  ([question 2](#questions-for-the-owner)).
- Possible subset under the cap: none that the package offers.
- Depends on: T-380’s decision of the lifted fields, and the kernel whose sources have
  the digests the #1134 review audited for T-362.
- Done when: both counts print `PASS` with every interval counted.
- Machine note: needs a C++17 compiler with signed 128-bit integers.

## What I Ran

Linux x86-64, four cores shared with other lanes, CPython 3.14.7 with `-I`, `gcc` and
`c++` 13.3. The packet README gives the commands.
CPU is user plus system time from the shell, except for the replays, whose branch and
bound is summed from r1185’s per-cell fields because the shell does not count its pool
workers.

| Run | Result | CPU (s) |
| --- | --- | ---: |
| `r1224_selftest.py` | 9 of 9 | a few |
| `r1185_decide.py`, 53, 55, 56, 57, 58, all cells, eight levels, two workers | `DECIDED`, identical to the author’s receipts | 688, and 17 outside the branch and bound |
| `r1224_receipts.py`, `r1224_sample.py exact`, `r1224_cover.py`: digests, bins, K5, K6, cover | as above | 54 |
| `r1224_sample.py premises`, `r1224_controls.py k4`, `r1224_rebuild.py`: D1, K4, S2 | as above | 15 |
| `r1224_sample.py search`, twice, and the corner squares, eight fields | none below 1 | 170 |
| K1, K2 and K3, five fields | as in the controls | 68 |
| `r1224_cover.py --drop`, six runs | a gap each | 11 |
| The package’s `verify.py --quick`, after the freeze | exit 0 | 52 |

About 1,075 CPU-seconds, 0.30 CPU-hours.
With #1225’s 0.51
([its What I Ran](review-2026-12-13-de-winter-1225-n38-lower.md#what-i-ran)), the lane
spent about 0.8 CPU-hours: 0.46 on the replays, which the source priced in minutes, 0.32
on this review’s own checks and controls, and about a minute on the packages’ own quick
checks. The owner set no cap for this pass.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the zip at the pin, with the digests above.
  At 53 and 55 to 58 the deciding program is the retained `r1185_decide.py`
  (`V-de-winter-1185-review-slit-bnb`), unchanged, at eight levels where the #1185
  review ran six. The receipts are `out/decide-N.json.gz` in this review’s packet, with
  `compare-N.json`, `leaves-N.json`, `cover-N.json` and `check-N.json` beside them; the
  identity of the 161 and 188 fields is `out/rebuild-161.json` and
  `out/rebuild-188.json`.
- **Held.** 217, and 161 and 188 by either route, stay undecided here until the blocks
  above run.
- **r1185’s range (F3)** concerns this project’s verifier, not these bounds.

## Validation Addendum (2026-12-13)

**Beads:** `think-35wp` (217 whole-board replay) and `think-u5ps` (161 and 188
whole-board `--direct` runs).
**Host:** Apple Silicon (`arm64-apple-darwin25.5.0`), 10 physical cores (shared with
sibling intake lanes), CPython 3.14.7 with `-I`, Apple clang 21.0.0
(`/usr/bin/gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math`). **Source:**
`attachments/eight-lower-bounds.zip` (SHA-256 `93120484…9cfdb`) extracted fresh from
commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d` via `git clone --no-checkout` and
`git show`, with all 52 lines of `SHA256SUMS` verified.
All three frozen digest lists in
`packing/resources/web/de-winter-1224-review-2026-12-13/frozen/` remain untouched and
pass `shasum -a 256 -c`. Receipts live in
[`packing/resources/web/de-winter-1224-review-2026-12-13/out-validation-2026-12-13/`](../../../packing/resources/web/de-winter-1224-review-2026-12-13/README.md#validation-addendum-2026-12-13).

### Whole-Board Decisions

Each field ran with this project’s unchanged
[`r1185_decide.py`](../../../packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs/r1185_decide.py)
(`--sigma none --levels 8 --lowest 40 --workers 6`). All three board sides
($12.8655784261$ at 161, $13.86560228$ at 188, and $14.86518$ at 217) sit below 15 and
well below the $L < 22.5$ rounding-allowance limit of F2 and F3.

| $n$ | Side $T$ | Cells | Status | Leaves | Boxes | Least accepted bound | CPU, bnb (s) | Wall (s) |
| ---: | --- | ---: | --- | ---: | ---: | --- | ---: | ---: |
| 161 | $128655784261/10^{10}$ | 576 | `DECIDED` (576/576) | 174,852 | 11,331,818 | 1.0000000019422104 | 1,452.4 | 597.0 |
| 188 | $346640057/25000000$ | 676 | `DECIDED` (676/676) | 211,398 | 14,116,961 | 1.0000000035236642 | 1,870.0 | 796.5 |
| 217 | $743259/50000$ | 784 | `DECIDED` (784/784) | 255,192 | 16,931,800 | 1.0000000006371967 | 2,236.6 | 697.7 |

- **217 matches the author’s receipt leaf for leaf across architectures.**
  `r1224_receipts.py compare` against `checks/direct-217.json.gz` reports
  `identical_except_cpu=true` with zero differing parameters and zero differing cells
  across all 784 cells (every cell’s verdict, leaf count, `leaves_by_level`,
  `leaves_sha256`, box count, job counts, gaps, least accepted bound and lowest
  estimates match between the author’s x86-64 Linux run and this arm64 macOS run; the
  author ran `--lowest 0`, so `lowest_same` is `null`). The author’s run took 4,712.6
  CPU-seconds (4,612.0 branch-and-bound); this replay took 2,236.6 branch-and-bound
  CPU-seconds (0.62 CPU-hours).
- **161 and 188 decide cleanly by the whole-board `--direct` route.** Neither run needed
  any premise from T-380 or the author’s integer kernel, and neither left a single cell
  undecided. Both finished by tree level 3 (`leaves_by_level` `[171874, 2853, 121, 4,
  0, …]` at 161 and `[203764, 7412, 158, 64, 0, …]` at 188), spending 1,452.4 and
  1,870.0 branch-and-bound CPU-seconds (0.92 CPU-hours combined; 1.54 CPU-hours across
  all three counts). As noted on `think-u5ps`, the author had not completed the
  whole-board `--direct` run end to end; these are the first complete whole-board
  receipts for 161 and 188, so the default integer-kernel route is no longer needed to
  establish them.

### Independent Exact Checks and Negative Controls

Every count then passed the same clean-room exact checks (`r1224_receipts.py`,
`r1224_cover.py`, `r1224_sample.py`, `r1224_controls.py`) used on 53 and 55 to 58:

| $n$ | Distinct bins (`leaves`) | Exact cover (`cover`) | Drop control (`--drop`) | K5 (120 unit squares) | K6 (core poses) | Least exact minus estimate | Least core capture |
| ---: | ---: | --- | --- | --- | ---: | --- | --- |
| 161 | 864, all ok ($z \le 7/10000$) | 576 cells, 0 gaps (4.3 s) | `0,0,0` → 65,536 gaps | 120/120 equal | 1,728, holds | $+1.46 \times 10^{-11}$ | 1.00005248 |
| 188 | 1,128, all ok ($z \le 7/10000$) | 676 cells, 0 gaps (5.0 s) | `0,0,0` → 65,536 gaps | 120/120 equal | 2,028, holds | $+1.74 \times 10^{-11}$ | 1.00002074 |
| 217 | 1,901, all ok ($z \le 7/10000$) | 784 cells, 0 gaps (6.0 s) | `8,27,0` → 65,536 gaps | 120/120 equal | 2,352, holds | $+2.02 \times 10^{-11}$ | 1.00000950 |

At all 6,108 lowest-estimate core poses, r1185’s float estimate lies below the exact
core capture, by $+1.46 \times 10^{-11}$ to $+2.49 \times 10^{-11}$, tracking the
deflation term $(N + n_{\text{act}} + 64)\,2^{-52}$ for $N = 64{,}944$ to $90{,}164$
rectangles. At 188, r1185’s `--lowest 40` list also located a lower exact unit-square
capture than the earlier dense float search: $1.0008758991$ at $t = 91/80000$
($0.13^\circ$), centre $(9.3711, 9.3712)$, cell `9,9`, compared with $1.0011169586$ on
the top wall.

Negative controls K1, K2 and K3 ran on all three counts:

- **K1 (every mass times $\varphi = 1 - 2(c_{\min} - 1)$ on the cell of the least unit
  square found).** At 161 (cell `8,23`, 8 levels), r1185 returned `REFUTED` (105,028
  boxes, 1.9 CPU-s; scaled exact capture $0.998402$). At 188 (cell `9,9`) and 217 (cell
  `8,27`), 8 levels stalled past 180 s and 300 s respectively on the tilted interior/top
  minimum (the same behavior recorded on `38main` in #1225), and were rerun at 2 levels:
  188 returned `REFUTED` (200,570 boxes, 27.9 CPU-s; scaled exact capture $0.999123$),
  and 217 returned `NOT_DECIDED` (26,496 boxes, 1.3 CPU-s; scaled exact capture
  $0.999882$). None was accepted.
- **K2 (empty $1/1000$ border pad on the padded cell of the least wall square, 2
  levels).** All three returned `REFUTED`: 161 at cell `23,8` (11,834 boxes, 0.6 CPU-s;
  exact padded capture $0.981010$), 188 at cell `25,25` (2,936 boxes, 0.0 CPU-s; exact
  padded capture $0.919405$), and 217 at cell `4,27` (28,700 boxes, 1.3 CPU-s; exact
  padded capture $0.998509$).
- **K3 (total mass scaled to $n$).** All three returned `PREMISES_FAIL` (exit 2) from
  `r1185_decide.py` and `ok=false` (exit 1) from `r1224_sample.py premises`.

### Updated Verdict for 161, 188 and 217

All three previously held bounds ($s(161) > 128655784261/10^{10}$,
$s(188) > 346640057/25000000$, and $s(217) > 743259/50000$) now stand on the same
evidential footing as 53 and 55 to 58: whole-board `DECIDED` by this project’s
`r1185_decide.py` (`V-de-winter-1185-review-slit-bnb`) at eight levels, with premises,
leaf digests, exact bin rules, exact cover of the reduced pose space, K5/K6 exact
cross-checks and K1–K3 negative controls all verified, and with 217’s 784 cells matching
the author’s `checks/direct-217.json.gz` leaf for leaf.
All eight claims of #1224 are now decided on their own explicit fields without relying
on T-380 or the integer kernel.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
