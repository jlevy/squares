# Hakan Karakuş’s Lower Bounds at Half-Integer Sides (#1228): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the claims of issue
[#1228](https://github.com/jlevy/squares/issues/1228) (“improved lower bound s(37) > 6.5
and a general result”, filed 2026-12-12T21:58:30Z by the account `Hakkush-07`), with the
paper and the certificates of
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/f87a04859c27c63857464c8253254f3d59316ed0)
at commit `f87a04859c27c63857464c8253254f3d59316ed0`:

- $s(37) > 13/2$: a square of side $6.5$ holds at most 36 unit squares;
- $s(k^2 + k - 5) > k + 1/2$ for every integer $k \ge 6$; equivalently every packing at
  side $k + 1/2$ leaves at least $25/4$ of its area uncovered, with equality at $k = 6$
  by the $6 \times 6$ grid;
- for $k \ge 16$, $s(k^2 + k - 5) > L + 1/(84L)$ with $L = k + 1/2$;
- thirteen individual improvements by finite measures, at 37, 42, 50, 65, 66, 67, 74,
  83, 84, 85, 93, 104 and 127, and two more measures, at 51 and 105, below bounds
  already known there;
- 26 further entries from 128 to 304, by the theorem, deletion and integer borders;
- Lean proves the deductions, assuming geometric estimates that the folder’s programs
  check.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `papers/how-little-can-half-a-unit-cost.tex` | 29,674 | `7f73f9a8ace32913addae5c5c0b33b0da25caa08bda5c84361be85fc64605cee` |
| `papers/how-little-can-half-a-unit-cost.pdf` | 285,522 | `00d209b4bbd05809812bcdaf362befb2eda7cc17901cf77f783561d36a573a00` |
| `verification/external/square-packing/data/field8.txt` | 13,477 | `94e261d43be41abe0e0b2a4c9ee910a6a0574380460f940d651fb60de27248f9` |
| `verification/external/square-packing/data/field16.txt` | 160,490 | `0d51d5ce17a7559b904197557af0a518a72f648fd5c7bb664f47959f46229ed7` |
| `verification/external/square-packing/inputs.txt` | 712 | `c04426812458474294a264650db247b5a305903f630f6aef51a193df0ee5f111` |
| `verification/external/square-packing/data/survey.csv` | 1,905 | `8f3427d44e65e020bbd33aee2140875f4876df439933e31f5814e0945ab4ba89` |
| `verification/external/square-packing/coverage.cpp` | 14,361 | `d85431b61ec571cdd184acb0949b6fde2c1b874dbfb60a8984d44e20b5b138aa` |
| `verification/external/square-packing/wall.cpp` | 4,347 | `9c503803063067c622c56dca2f4df4c4fadfb150e791957a738c4f40f0e514a5` |
| `verification/external/square-packing/periodic.py` | 4,815 | `d227eb0ad5d01ebdc97e34a1cc83d818d219784733ae6f3e6f54e890bbdcadf3` |

The fifteen measures under `data/finite/` and the Lean files are among the 53 files the
triage pinned; `out/custody-pins-1228.json` in the packet gives the blob id, size and
digest of each, and every one matches.

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning: an AI reviewer run as the blind
Stage 4 mathematical and computational review lane `r1228`, which also reviewed issue
#1222 ([its review](review-2026-12-13-de-winter-1222-derived-lower.md)). The import bead
is `think-rm6v`. The issue says ChatGPT and Codex assisted with the mathematics, the
implementation, the verification and the writing, so the producer’s tools and this
reviewer are of two system families (F13). The lane froze its plan and controls, then
its programs, then its findings, before it opened any program of the source; the digests
and the order are in
[`packing/resources/web/karakus-1228-review-2026-12-13/`](../../../packing/resources/web/karakus-1228-review-2026-12-13/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: mathematically sound; no gap found.
$s(37) > 13/2$ and $s(67) > 17/2$ are decided here by a clean-room checker.
The other thirteen measures, the corner and wall tests for $k \ge 12$ and the small-tilt
check of Section 5 are replayed only, with your programs.
No finding is blocking, major or minor.**

- **37 and 67, decided independently.** The checker of this project’s review of issue
  #1185, frozen on 10 December before any program of Joost de Winter’s was read, ran
  unchanged on your measure at 37: 121 of 121 cells decided, least accepted capture
  $1.0000000000068$. At 67, whose frame is $8.50008201$, the measure was cropped to the
  board of side $8.5$ and 225 of 225 cells were decided, least $1.0000000008$.
- **Your data, exactly.** The fifteen measures have the orbit counts and totals of your
  table and lie in their frames.
  Both arrays are symmetric and reversal-invariant, one wall period has mass exactly
  $T$, and the savings are exactly $\sigma_8 = 52518716919/10^{10}$ and
  $\sigma_{16} = 3680214120139/640000000000$. The envelope computed from your definition
  is $B = 649050539567/32000000000$.
- **Your argument, re-derived by hand.** The density argument with attainment, the
  reduction to no band, one band or two adjacent bands, the corner and wall boxes, the
  Brunn–Minkowski bound of Section 4, the first-moment inequality of Section 5, the
  clamping, the shift count and the envelope of Theorem 6, and the integrality step.
- **Your programs reproduce.** `verify.sh` passes in full here.
  At 37 it visits 2,655,341 nodes and accepts 1,436,874 leaves, the numbers of your
  issue.
- **Probes found no tile below 1.** On the assembled periodic densities at five boards,
  sampling and local descent found least tile masses of 1.000301 in a wall band and
  1.000618 and 1.000698 at the fine and coarse corners.
  Probes decide nothing.
- **Your 39 entries.** Each is reproduced from its rule, and each lies above both lower
  bounds on `main` and below the verified upper bound.

Thirteen findings, all notes.
Two are for you: the one hypothesis of the Lean development that no program checks (F5),
and six further consequences your list leaves out (F8). There are three
[questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own programs, or by the clean-room programs it
reused, in exact arithmetic or outward-rounded binary64. *Replayed only* means the
source’s program was run here and printed what the source says.
*Re-derived* means the mathematics was worked through by hand.
*Measured* means a measurement that decides nothing about a bound.
*Read only* means the statement was read and nothing was run.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| $s(37) > 13/2$ | decided; also replayed | true: 121 of 121 cells, and your checker with your counts |
| A square of side 6.5 holds exactly 36 unit squares; equality by the grid | decided | $42.25 - 36 = 25/4$ |
| 613 orbits and total 36.99998999997 at 37 | decided | true |
| $s(67) > 17/2$, the case $k = 8$ | decided; also replayed | true: 225 of 225 cells on the cropped measure |
| $s(n) > L$ by measures at 42, 50, 65, 66, 74, 83, 84, 85, 93, 104 and 127 | premises decided; capture replayed only | true as replayed; F2 |
| The measures at 51 and 105 | premises decided; capture replayed only | below the standing bounds, as the issue says (F9) |
| One corner pattern for every $k \ge 12$; each wall period has mass equal to its area | decided | exact, for both arrays |
| The corners save 5.2518716919, which exceeds 21/4 | decided | exact |
| Integrality turns that saving into the theorem | decided | exact arithmetic, and re-derived |
| The corner and wall tests for $k \ge 12$ | replayed only; re-derived | your programs pass; no probe found a tile below 1 (F3, F4) |
| $s(k^2 + k - 5) > k + 1/2$, $6 \le k \le 11$ | 37 and 67 decided; 51, 85, 105 and 127 replayed only | true |
| $s(k^2 + k - 5) > L + 1/(84L)$, $k \ge 16$ | arithmetic and envelope decided; the shift bound re-derived; the tile tests of `field16.txt` replayed only | true as argued (F5) |
| 26 further entries by the theorem, deletion and borders | decided, given the theorem’s values | all reproduced (F7) |
| 39 entries improve the Frontier Survey | measured against `main` | all 39 above both lower bounds there (F8) |
| Lean proves the deductions | read only | not run here (F6) |
| Independent of the 32 survey inputs of Section 7 | read; the inputs measured | true; all 32 are at or below `main`’s verified bounds (F10) |
| 2,655,341 nodes and 1,436,874 leaves at 37 | replayed only | reproduced exactly |
| The checker adapts Joost de Winter’s `gram.cpp` | read | as `PROVENANCE.md` says (F1) |
| ChatGPT and Codex assisted | read only | (F13) |

## Scope

**Read before the plan was frozen.** The lane’s brief; issue #1228 (no comments at the
read) and issue #1222; the triage entries of both issues and the notes of beads
`think-rm6v` and `think-5rod`; on `main`, the review of issue #1214 and the packet of
the review of issue #1185 in full, programs included.
From the source, as data and prose only: the paper in full; `README.md`, `PROVENANCE.md`
and `inputs.txt` of the folder; the shapes, headers and first rows of the data files;
`verification/Signatures.lean` to line 80; and six Lean files under
`SquarePacking/Finite/`: `Measure.lean`, `Periodic.lean`, `Envelope.lean`,
`Clamping.lean`, `HalfIntegers.lean` and `Rectangles.lean`. The paper describes the
method of its two programs, so the lane knew their method before the freeze and not
their code.

**Read between the plan and the findings freeze.** The fifteen measures and both arrays,
in full, as data, by this lane’s programs.

**Read after the findings freeze.** Every program of the folder (`verify.sh`,
`verify.py`, `geometry.py`, `finite.py`, `periodic.py`, `coverage.cpp`, `wall.cpp`), the
workflow `.github/workflows/verify.yml`, the other Lean files under
`SquarePacking/Finite/`, `verification/Signatures.lean` in full, the axiom guards of
`verification/Axioms.lean`, and `verification/external/square-packing/Export.lean`. Then
the replay. Then, for the comparison, the reviews of issues #1116, #1144 and #1185.

**Never run.** The Lean build.
No program that produced the measures or the arrays is in the folder; `PROVENANCE.md`
says how they arose.

## Custody and Licences

- The source was read from a `git clone --no-checkout`. Files were written out with
  `git cat-file` into directories of their own, the replay ran from a `git archive`
  export of the pin, and nothing ran from inside the clone.
- The 53 files the triage pinned match its blob ids, sizes and SHA-256 digests.
- The root `LICENSE` is Apache 2.0 for the Lean source, the scripts and the build
  configuration, and `LICENSE-CC-BY-4.0` covers the paper and the prose.
  The folder carries the MIT notices of Hiroaki Hosono and Joost de Winter, whose
  measures and checker it adapts, and this project’s notice for the 32 survey rows,
  credited to the Squares Project under CC BY 4.0.
- The review packet retains no file of the source: digests, this review’s programs and
  their receipts only.

## The Claim, Re-Derived

### The density argument

A density here is a nonnegative function $\rho$ on the board.
If every closed unit square inside the board, at any angle, carries mass at least 1,
then $N$ unit squares with disjoint interiors carry mass at least $N$, which is at most
the total. So total $< n$ gives $P(L) < n$ at side $L$. Since the set of sides at which
$n$ squares fit is closed, $s(n)$ is attained, and $s(n) > L$ follows.
This is `BoardCertificate.strict` (`SquarePacking/Finite/Measure.lean`, line 78).

### A finite measure

Each row `x0 y0 x1 y1 m` of a measure places mass $m/8$ uniformly on each of the eight
images of the rectangle under the symmetries of the frame $[0, F]^2$; the board of side
$L$ is concentric with it.
The bound $s(n) > L$ follows from six hypotheses:

- **M1.** The file read is the file at the pin.
- **M2.** It parses strictly: header `n F total`, then rows of five rationals with
  $0 \le x_0 < x_1 \le F$, $0 \le y_0 < y_1 \le F$ and $m > 0$.
- **M3.** The density is the sum over rows and symmetries, zero outside the frame; its
  total is the sum of the row masses.
- **M4.** That total equals the header and is below $n$.
- **M5.** The board is concentric with the frame.
- **M6.** Every closed unit square inside the board, at any angle, has mass at least 1.

### The periodic construction, $k \ge 12$

For an $a \times b$ board with $a = k + 1/2$ and $b = l + 1/2$, each corner carries an
$m \times m$ array of cell densities, each wall carries copies of an $m \times K$ wall
array, the centre carries density 1, and each corner square of side $R = T + 3/2$
carries an extra $\beta$. The coarse array has $K = 8$, $m = 42$, $T = 21/4$ and
$\beta = 7/10^4$; the fine one has $K = 16$, $m = 116$, $T = 29/4$ and
$\beta = 56/10^5$. The theorem follows from seven hypotheses:

- **P1.** The arrays are nonnegative integers in units of $10^{-10}$; the corner array
  is symmetric; each wall row is invariant under reversal; one wall period has mass
  exactly $T$; and $\sigma = 4(T^2 - m_C - R^2 \beta)$ is the tabulated saving, with
  $\sigma_8 > 21/4$ and $\sigma_{16} > 23/4$.
- **P2.** The assembled density on an $a \times b$ board has total $ab - \sigma$.
- **P3.** Every legal tile meets no band, one band, or two adjacent bands.
  Opposite bands are at distance $a - 2T \ge 2 > \sqrt 2$, which holds exactly from
  $k = 12$ for the coarse array and from $k = 16$ for the fine one.
- **P4.** The corner test: every tile with centre in $[H(u), T + 3/4]^2$ has mass at
  least 1 under the corner, its two walls, unit density beyond and one supplement.
- **P5.** The wall test: by branch and bound for $q = \tan(\theta/2) \ge 0.0075$, and by
  the first-moment inequality of Section 5 for $0 < q \le 1/100$, which needs
  $E_i \ge 0$ at every row and the last row (coarse) or rows (fine) of the wall array at
  least 1. At $q = 0$ the statement is $E_i \ge 0$ itself.
- **P6.** Integrality: $N \le ab - \sigma < ab - 21/4$, and $N$ is an integer.
- **P7.** For Theorem 6: the clamping, the shift count, the bound
  $B = 649050539567/32000000000$ on the envelope, and the final inequality.

At $a = b = k + 1/2$, P6 gives $N < k^2 + k + 1/4 - 21/4 = k^2 + k - 5$, so
$P(k + 1/2) \le k^2 + k - 6$, and attainment gives $s(k^2 + k - 5) > k + 1/2$. For
rectangles it gives $kl + \lceil (k + l)/2 \rceil - 6$ from $\sigma > 21/4$, and
$kl + \lfloor (k + l)/2 \rfloor - 6$ from $\sigma > 23/4$.

### Theorem 6

Put $d = 1/(84L)$ and place the fine density on the concentric board of side $L$ inside
a board of side $L + d$. Each tile of a packing of the larger board is clamped to the
nearest legal centre of the smaller board, horizontally and then vertically, each shift
at most $d/2$.

- **The shift count.** A centre that needs a shift towards one wall has its normal
  coordinate in an interval of length at most $(\sqrt 2 - 1 + d)/2 < 0.21$. Disjoint
  inscribed discs keep centres at least 1 apart, so their tangential coordinates are
  more than $\sqrt{1 - 0.21^2} > 0.977$ apart and span at most $L + d - 1$. That allows
  at most $1 + (L + d - 1)/0.977$ shifts at each wall, which is below $1.025L$ for every
  $L > 0$ once $d < 0.023$.
- **The gain of one shift.** A shift by $t$ adds to each horizontal chord a piece of
  length at most $\lvert t \rvert$, within depth $\sqrt 2 < 23/16$ of the wall.
  So the mass gained is at most $\lvert t \rvert$ times the integral, over the tile’s
  vertical projection, of the envelope: at each height, the largest density over the
  first 23 cells of depth, plus $2\beta$. The projection has length at most
  $\sqrt 2 < 23/16$. The integral over a window of fixed length is affine between mesh
  crossings, so its maximum is at a window aligned to the mesh, and the strip of corner,
  two or three wall periods and mirrored corner realizes every aligned window.
  That maximum is $B$.
- **The sum.** $N \le L^2 - \sigma_{16} + 4(1.025L)(B d/2)$. With $B$ the gain is
  $4.1B/168 = 0.49500$; with the paper’s $20.3$ it is $1189/2400 = 0.49542$. Either way
  $N < L^2 - 21/4 = k^2 + k - 5$, with margins $0.00534$ and $0.00492$; the Lean route
  bounds the gain by $1/2$ and needs $\sigma_{16} > 23/4$, with margin $0.000335$.

The hypothesis `WallGains` (`SquarePacking/Finite/Clamping.lean`, line 29) is the second
step; F5 says what checks it.

### The 26 further entries

The theorem gives 151, 177, 205 and 235 at $k + 1/2$, and 267 and 301 at $L + 1/(84L)$:
$16.5 + 1/1386$ and $17.5 + 1/1470$. Deletion gives the rest of each group, since $s$ is
nondecreasing. The three border entries take a packing of $j^2 + 11$ squares at side
$j + 1/2 + 1/1386$, $j = 13, 14, 15$, and add a $t \times 16$ grid above it and a
$j \times t$ grid to its right, $t = 16 - j$: the grids fit because
$j < j + 1/2 + 1/1386$ and $16 < 16.5 + 1/1386$, are disjoint from each other and from
the board, and add $16^2 - j^2$ squares, giving 267 squares at side $16.5 + 1/1386$.
That is $t$ steps of the one-layer border the register already uses (T-365), each valid
because the side stays at least the current $k$. So $s(180)$, $s(207)$ and $s(236)$
exceed $j + 1/2 + 1/1386$, and deletion gives 208, 237 and 238.

### Section 7

Section 7, “When can a packing beat the grid?”, is not among the issue’s entries.
Its Lean statements take the 32 cited bounds of `survey.csv` as the hypothesis
`CitedBounds` (`SquarePacking/Finite/Endpoints.lean`, line 46), and no entry of the
issue uses it (F10).

## What This Review Decided

### The fifteen measures

`r1228_data.py` decided M2 to M5 for all fifteen exactly; the r1185 checker decided M6
at 37 and 67. The frame equals the board at ten counts; at 42, 65, 83 and 105 it is
smaller, leaving an empty margin, and at 67 it is larger by $8201/(2 \times 10^8)$ a
side, with no rectangle meeting the excess.

| $n$ | Side | Frame | Orbits | $n$ less total | Clean-room (r1185) | Your checker: nodes, leaves | Least capture less 1, yours |
| ---: | --- | --- | ---: | ---: | --- | --- | ---: |
| 37 | $6.5$ | $= L$ | 613 | $1.000003 \times 10^{-5}$ | decided, 121 cells | 2,655,341, 1,436,874 | $9.0 \times 10^{-10}$ |
| 42 | $6.8729$ | $< L$ | 977 | $1.0 \times 10^{-5}$ | 9 of 144 cells, stopped | 2,711,411, 1,495,092 | $7.2 \times 10^{-11}$ |
| 50 | $7.4375$ | $= L$ | 553 | $1.000011 \times 10^{-5}$ | not run | 2,058,845, 1,098,135 | $1.6 \times 10^{-9}$ |
| 51 | $7.5$ | $= L$ | 908 | $1.0 \times 10^{-5}$ | not run | 664,684, 336,517 | $2.1 \times 10^{-8}$ |
| 65 | $8.366602$ | $< L$ | 787 | $1.0 \times 10^{-7}$ | not run | 1,088,897, 563,468 | $5.6 \times 10^{-10}$ |
| 66 | $8.445$ | $= L$ | 715 | $9.99987 \times 10^{-6}$ | not run | 1,204,082, 623,799 | $9.4 \times 10^{-9}$ |
| 67 | $8.5$ | $> L$ | 536 | $1.0 \times 10^{-7}$ | decided, 225 cells | 1,130,075, 587,208 | $2.4 \times 10^{-9}$ |
| 74 | $8.8882$ | $= L$ | 505 | $1.0 \times 10^{-6}$ | not run | 907,863, 467,853 | $4.2 \times 10^{-9}$ |
| 83 | $9.383$ | $< L$ | 728 | $1.0 \times 10^{-7}$ | not run | 1,105,088, 563,325 | $4.4 \times 10^{-9}$ |
| 84 | $9.45$ | $= L$ | 817 | $1.000018 \times 10^{-5}$ | not run | 1,951,164, 1,030,765 | $4.7 \times 10^{-10}$ |
| 85 | $9.5$ | $= L$ | 840 | $1.0009 \times 10^{-6}$ | not run | 1,491,282, 775,254 | $7.1 \times 10^{-9}$ |
| 93 | $9.9$ | $= L$ | 501 | $1.0004 \times 10^{-6}$ | not run | 1,020,040, 525,070 | $4.1 \times 10^{-9}$ |
| 104 | $10.45$ | $= L$ | 737 | $1.000008 \times 10^{-5}$ | not run | 2,471,745, 1,350,558 | $1.4 \times 10^{-10}$ |
| 105 | $10.5$ | $< L$ | 735 | $1.0 \times 10^{-6}$ | not run | 1,263,491, 644,907 | $1.1 \times 10^{-9}$ |
| 127 | $11.5$ | $= L$ | 1,131 | $9.9994 \times 10^{-6}$ | not run | 1,865,874, 962,798 | $3.2 \times 10^{-10}$ |

Your checker’s last column is its least accepted lower bound, in its units of $2^{-48}$,
less 1; every leaf must reach 1 (`geometry.py`, line 77).

### The arrays and the arithmetic

`r1228_data.py` decided P1, P6 and the arithmetic of P7 exactly, and `r1228_assemble.py`
decided P2 on five concrete boards.

| Fact | Coarse array, $K = 8$ | Fine array, $K = 16$ |
| --- | --- | --- |
| Shapes | $42 \times 42$ and $42 \times 8$ | $116 \times 116$ and $116 \times 16$ |
| Corner symmetric; wall rows reversal-invariant | yes | yes |
| One wall period | mass exactly $21/4$ | mass exactly $29/4$ |
| Saving $\sigma$ | $52518716919/10^{10}$; $\sigma - 21/4 = 0.0018716919$ | $3680214120139/640000000000$; $\sigma - 23/4 = 0.0003345627$ |
| $E_i \ge 0$ at every row | yes; zero exactly at rows $0, 8, \ldots, 40$ | yes; zero exactly at rows $0, 16, \ldots, 112$ |
| Wall rows at least 1 | row 41 only | rows 15, 63 and 113 to 115 |
| Largest cell density | 55.75 | 77.85 |
| $a - 2T$ | exactly 2 at $k = 12$, 1 at $k = 11$ | exactly 2 at $k = 16$, 1 at $k = 15$ |
| Envelope $B$ from the definition |  | $649050539567/32000000000$, the same for two to six periods, below $20.3$ |
| Assembled boards: cells tile the board, total $ab - \sigma$, central density at least 1 | $12.5^2$, $13.5^2$, $12.5 \times 13.5$ | $16.5^2$, $16.5 \times 17.5$ |
| Integrality, exactly | $kl + \lceil (k+l)/2 \rceil - 6$ for $12 \le k, l \le 39$; $k^2 + k - 6$ for $12 \le k \le 399$ | $kl + \lfloor (k+l)/2 \rfloor - 6$ for $16 \le k, l \le 39$ |

With $\sigma_8$ or $\sigma_{16}$ replaced by $21/4$ or $23/4$ the integrality step
fails, as a control.

### Probes

Probes evaluate tile masses on the assembled densities; the lowest are re-evaluated
exactly by polygon clipping.
A tile below 1 would be a counterexample; tiles above 1 prove nothing.

| Probe | Board | Least exact mass found |
| --- | --- | ---: |
| Sampling (frozen probe) | coarse at $12.5^2$, $13.5^2$, $12.5 \times 13.5$ | 1.000724708 |
| Sampling (frozen probe) | fine at $16.5^2$, $16.5 \times 17.5$ | 1.001437, 1.001333 |
| Descent from samples | coarse at $12.5^2$ | 1.000697948, a tile meeting two bands inside one supplement square |
| Descent from samples | fine at $16.5^2$ | 1.000617632, likewise a tile in a corner |
| Descent in a wall band away from the corners, $q \ge 0.0075$ | coarse, fine | 1.000301, 1.000358, each at the tilt bound |
| Descent in the middle of a wall | coarse | exactly 1: tiles in the unit-density region |

### Controls

The plan stated each control and its expected outcome before the source’s programs were
read (`programs/controls-plan.json`).

| Control | What was changed | Outcome |
| --- | --- | --- |
| K0 | The measures at 37, 42 and 67 as r1185 fields | Premises true; symmetric; totals exact |
| K1 | The measure at 37 with every mass times $35/37$, on the cell of the lowest estimate | Refused: an exact unit square of capture 0.9462 |
| K2 (probe) | The board at 37 enlarged by $1/100$ | Refused: an exact unit square of capture 0.6650 at the padded wall |
| K3 | Padding and cropping of synthetic measures | As stated, in the 85-test self-test |
| K4 | One mutation each to symmetry, reversal, saving, the last wall row and $E_i$ | Each refused by its check |
| K5 | The coarse corner array set to zero at $12.5^2$ | A tile of exact mass 0.0007 found |
| K6 (probe) | The coarse density at $12.5^2$ without the supplement | Least found 1.0000243; the later descent found 0.999998 (F4) |
| K7 | The 39 entries recomputed; a wrong derivation of $s(181)$ from 267, with $j = 13$ and $t = 2$ | Reproduced; the wrong derivation refused, since that border from 181 reaches 237, not 267 (the bound at 181 holds by deletion from 180, F8) |

No control came out other than as stated.

## The Source’s Checkers, Read and Replayed

Read after the findings were frozen.

**`verify.sh` and `verify.py`** run `verify.py` with assertions on: it refuses `-O`
(`verify.py`, line 8). It recomputes `inputs.txt` from `finite.py` and requires it to
match, then compiles `coverage.cpp` into a temporary directory and runs the parts asked
for.

**`finite.py`** reads each measure in rationals, checks the count, the frame, every
row’s bounds and the total, spreads each row over its eight images, and runs
`coverage.cpp` on the centres of one quadrant of the board in 84 angular bins of
$q = \tan(\theta/2)$, centred at $j/200$ with radius $1/400$, which cover
$[-0.0025, 0.4175] \supseteq [0, \sqrt 2 - 1]$. It also rebuilds `inputs.txt`, the 47
endpoints that Lean reads, from the measures and the survey.

**`coverage.cpp`** (447 lines) adapts de Winter’s `gram.cpp`, as `PROVENANCE.md` says: a
branch and bound over centre boxes and nested angular bins.
Coordinates are integers at spacing $2^{-30}$, rounded inward for clipping and outward
for containment, and masses round down in units of $2^{-48}$. Read, it bounds each
capture from below soundly; this review did not re-implement its arithmetic.

**`periodic.py`** checks P1 for each array (`periodic.py`, lines 81 to 92), requires the
largest fine density plus four supplements below 78 (line 95), computes the envelope and
asserts that it equals $B < 20.3$ (lines 17 to 30), runs `wall.cpp` for every depth row
on $0 \le q \le 10000 \times 10^{-6} = 1/100$ and requires `Failed 0 rows` (lines 99 to
102), then replays the corner test with the supplement, for centres in $[H, T + 3/4]^2$
in every bin (lines 106 to 110 and 120), and the wall test without it, from bin 2 (lines
111 to 119 and 121).

**`wall.cpp`** (145 lines) refuses to compile with `NDEBUG`. For each depth row it
asserts $E_i \ge 0$ and runs a branch and bound in position, phase and tilt on Section
5’s first-moment bound, as the paper describes it.

**`geometry.py`** builds the grids and the angular trees from the rational data on each
run, and asserts that the wall’s first bin, $3/400 = 0.0075$, lies below Section 5’s
$1/100$ (line 66).

**Replayed only.** `verify.sh --workers 2` ran from a `git archive` export of the pin,
with an empty environment, the project’s CPython 3.14.7 as `python3` through a one-link
shim, and g++ 13.3.0. Nothing reached the network.
Every part passed. Its lines, less the fourteen other measures, whose numbers are in the
table of [the fifteen measures](#the-fifteen-measures):

```text
PASS input arithmetic (15 local targets, 32 cited lower bounds)
PASS n=37 L=6.5 roots 84 nodes 2655341 leaves 1436874 least 281474976964653 angular splits 223938
PASS 8 symmetry, strip mass and saving 52518716919/10000000000
PASS low wall 42 levels 92422 boxes
PASS corner roots 84 nodes 10493121 leaves 5979631 least 281474976719282 angular splits 1513640
PASS wall roots 82 nodes 2687703 leaves 1538642 least 281474976788604 angular splits 394193
PASS 16 symmetry, strip mass and saving 3680214120139/640000000000
PASS wall envelope 649050539567/32000000000
PASS low wall 116 levels 66234 boxes
PASS corner roots 84 nodes 34653309 leaves 19201958 least 281474976710664 angular splits 3903919
PASS wall roots 82 nodes 3218275 leaves 1793397 least 281474976778081 angular splits 373293
```

The measure at 37 ran first alone, in 3 minutes 16 seconds of wall time and 154
CPU-seconds. The full run was then stopped by the session’s 30-minute limit on a
background command, after the fifteen measures and the first two checks of the coarse
array had passed; it printed no timing, and its CPU, estimated from the node counts at
the rate of the run at 37, was about 0.45 CPU-hours.
`verify.sh half` then ran the coarse array’s checks in full, in 5 minutes 58 seconds and
514 CPU-seconds, and `verify.sh rectangles` the fine array’s, in 12 minutes 8 seconds
and 966 CPU-seconds.

## Against the Register

Facts for the import; this review changes no record and decides nothing about one.
`r1228_register.py` compared each entry with `main` at `0c7c343063` in rigorous
intervals.

| Counts | Claimed bound | Rule | Verified lower on `main` | Reported lower on `main` | Gain over reported |
| --- | --- | --- | --- | --- | ---: |
| 37 | $> 13/2$ | measure | $6.49786$ | the same | $+0.00214$ |
| 42 | $> 6.8729$ | measure | $6.8475$ | $6.872675$ | $+0.000225$ |
| 50 | $> 7.4375$ | measure | $7.41705$ | the same | $+0.02045$ |
| 65 | $> 8.366602$ | measure | $8.363601$ | the same | $+0.003001$ |
| 66 | $> 8.445$ | measure | $8.438467$ | the same | $+0.006533$ |
| 67 | $> 8.5$ | measure | $8.498402$ | the same | $+0.001598$ |
| 74 | $> 8.8882$ | measure | $8.8837$ | the same | $+0.0045$ |
| 83 | $> 9.383$ | measure | $9.378566$ | the same | $+0.004434$ |
| 84 | $> 9.45$ | measure | $9.4381$ | the same | $+0.0119$ |
| 85 | $> 9.5$ | measure | $9.493823$ | the same | $+0.006177$ |
| 93 | $> 9.9$ | measure | $9.8937008202$ | the same | $+0.0062991798$ |
| 104 | $> 10.45$ | measure | $10.43408$ | the same | $+0.01592$ |
| 127 | $> 11.5$ | measure | $11.281929$, the strip bound | $11.371667$ | $+0.128333$ |
| 128, 129 | $> 11.5$ | deletion from 127 | $11.477$, $11.49685$ | the same | $+0.023$, $+0.00315$ |
| 151 to 154 | $> 12.5$ | theorem; deletion | the strip bound | $12.3853$ to $12.4868$ | $+0.1147$ to $+0.0132$ |
| 177 to 179 | $> 13.5$ | theorem; deletion | the strip bound | $13.3968$ to $13.4509$ | $+0.1032$ to $+0.0491$ |
| 180 | $> 13.5 + 1/1386$ | border from 267, $t = 3$ | the strip bound | $13.4878$ | $+0.0130$ |
| 205, 206 | $> 14.5$ | theorem; deletion | the strip bound | $14.4$, $14.42$ | $+0.1$, $+0.08$ |
| 207, 208 | $> 14.5 + 1/1386$ | border from 267, $t = 2$; deletion | the strip bound | $14.4542$, $14.4886$ | $+0.0465$, $+0.0121$ |
| 235 | $> 15.5$ | theorem | the strip bound | $15.4030$ | $+0.0970$ |
| 236 to 238 | $> 15.5 + 1/1386$ | border from 267, $t = 1$; deletion | the strip bound | $15.4248$ to $15.4893$ | $+0.0759$ to $+0.0114$ |
| 267 to 270 | $> 16.5 + 1/1386$ | Theorem 6; deletion | the strip bound | $16.4078$ to $16.4900$ | $+0.0930$ to $+0.0107$ |
| 301 to 304 | $> 17.5 + 1/1470$ | Theorem 6; deletion | the strip bound | $17.4121$ to $17.4906$ | $+0.0886$ to $+0.0101$ |

The strip bound is T-083’s $1/2 + \sqrt{n - \lfloor \sqrt n \rfloor + 1/4}$, Hakan
Karakuş’s own. All 39 claimed bounds lie below the verified upper bound of their count.
The issue’s “previous endpoint” is the reported lane, so its gains are this table’s last
column; over the verified lane they are the same except at 42 ($+0.0254$), at 127
($+0.218071$) and from 151 on, where the verified lane is the strip bound.

**Six further consequences**, not among the 39, raise the verified lower bound and not
the reported one (F8):

| Count | Bound | From | Over verified lower | Below reported lower |
| ---: | --- | --- | ---: | ---: |
| 155 | $> 12.5 + 1/1386$ | border from 180, $k = 12$, $t = 1$ | $+0.03201$ | $0.04166$ |
| 181 | $> 13.5 + 1/1386$ | deletion from 180 | $+0.02960$ | $0.03778$ |
| 209 | $> 14.5 + 1/1386$ | deletion from 207 | $+0.02753$ | $0.03455$ |
| 239 | $> 15.5 + 1/1386$ | deletion from 236 | $+0.02574$ | $0.03182$ |
| 271 | $> 16.5 + 1/1386$ | deletion from 267 | $+0.02418$ | $0.02948$ |
| 305 | $> 17.5 + 1/1470$ | deletion from 301 | $+0.02275$ | $0.02749$ |

**Issue #1222.** Its row 127, $s(127) \ge 11.2847$ by deletion from 125, would be
superseded by $s(127) > 23/2$. A closure of `main` with the 39 values added changes no
other row of #1222 ([its review](review-2026-12-13-de-winter-1222-derived-lower.md)).

## Trust Boundaries

- **This review’s exact programs** (`r1228_data.py`, `r1228_assemble.py`,
  `r1228_register.py`) trust CPython’s integers and `Fraction`, and read the same data
  files as the source.
  They share no code with it.
- **The r1185 checker** trusts IEEE 754 binary64 with outward rounding as compiled with
  `gcc -O2 -ffp-contract=off -fno-fast-math`, and CPython for its exact steps.
  It was written for issue #1185 before any program of Joost de Winter’s was read, and
  shares no code with `coverage.cpp`. It shares the method family: a capture bound over
  centre boxes and angular bins, as `gram.cpp` and so `coverage.cpp` use.
  It also shares the convention that a row’s mass is spread $m/8$ over eight images,
  which the paper states.
- **The corner and wall tests and Section 5** are decided by `coverage.cpp` and
  `wall.cpp` alone, programs of one author adapted from one source.
  This review re-derived their mathematics, decided their inputs, and probed the
  densities they test; it decided none of the tests.
- **The shift bound of Theorem 6** rests on the paper’s argument, re-derived here; the
  only program that touches it computes $B$ (F5).
- **The Lean development** was read and not run (F6).
- **System family.** The producer’s tools are ChatGPT and Codex by the issue; this
  reviewer is Claude (F13).

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): 37 and 67 are decided independently of your code, not of your method.** The
r1185 programs decided M6 at 37 on the board itself and at 67 on the measure cropped to
the board, the one new code path (`r1228_r1185_adapt.py`); its self-tests check that a
crop keeps symmetry and removes exactly the mass outside the board, which here is none.
They share with `coverage.cpp` the method family and the eight-image convention, and no
code (see Trust Boundaries).

**F2 (note): your checker reproduces your numbers.** At 37 the replay visits 2,655,341
nodes and accepts 1,436,874 leaves, as the issue says, and every part of `verify.sh`
passes. The thirteen measures other than 37 and 67, and the tests on both arrays, are
therefore replayed only.
The least accepted bounds exceed 1 by $7.2 \times 10^{-11}$ (42) to $2.1 \times 10^{-8}$
(51), and the totals sit $10^{-7}$ to $10^{-5}$ below $n$. In the tests of the arrays
the least excesses are $3.1 \times 10^{-11}$ and $2.8 \times 10^{-10}$ (coarse corner
and wall) and $2.8 \times 10^{-14}$, eight of the checker’s units of $2^{-48}$, and
$2.4 \times 10^{-10}$ (fine corner and wall).
`coverage.cpp` accepts a leaf as soon as its bound reaches 1 and splits it otherwise
(lines 330 to 344), so a small excess says where the search stopped, not how close a
tile comes to 1; what makes each pass sound is the checker’s directed rounding, which
this review read and did not re-implement.

**F3 (note): the wall test has no slack at zero tilt.** $E_i = 0$ exactly at every row
$i \equiv 0 \pmod K$ of both arrays, so an upright tile at integer depth has mass
exactly 1 in the wall pattern.
Near $q = 0$ the argument therefore rests on Section 5’s first-moment inequality alone,
and so on `wall.cpp`; the branch and bound starts at $q = 0.0075$ (`geometry.py`, line
64), and the overlap with Section 5 is asserted (`geometry.py`, line 66). The
re-derivation of Section 5 from $E_i \ge 0$ found no gap.
In the wall band the least masses the descents found sat at the tilt bound,
$q = 0.0075$, and fell towards 1 as $q$ fell, as they should for a test that is tight at
$q = 0$.

**F4 (note): the corner supplement is load-bearing.** The descent probe found a tile at
the coarse corner whose mass without $\beta$ is 0.999998 and with it 1.000698. The
corner replay includes the supplement (`periodic.py`, line 120) and the saving charges
for it (line 92); the wall replay leaves it out (line 121), which only asks more.
The plan’s probe K6 had not found this; the descent, written after the checker freeze,
did.

**F5 (note, for you): one Lean hypothesis is not a coverage estimate, and no program
checks it.** The issue says Lean proves the deductions “assuming the geometric coverage
estimates, which are checked externally”.
That is true of `SmallBoards`, `HalfIntegerField`, `FineField`, `Certificates` and the
`LocalField` half of `WallEnvelope`. The other half, `WallGains`
(`SquarePacking/Finite/Clamping.lean`, line 29: “The single-shift estimates supplied by
the envelope and chord argument”), is the chord argument of Theorem 6’s proof;
`periodic.py` computes only the number $B$ (lines 17 to 30). This review re-derived the
argument: the chord piece of length at most $\lvert t \rvert$, its depth below $23/16$,
the window maximum at aligned windows, the strip of two or three periods, and $2\beta$
for two supplements.
It is sound. It bears on Theorem 6 only, so on 267 to 270 and 301 to 304, through the
border on 180, 207, 208 and 236 to 238, and on all six consequences of F8.

**F6 (note): Lean was read, not run.** `lean-toolchain` is `leanprover/lean4:v4.36.0`,
and the build needs `releases.lean-lang.org` and `cache.mathlib.org`, which this session
cannot reach. Read: no `sorry`, `admit`, `axiom` or `native_decide` in the fifteen files
under `SquarePacking/Finite/`; `verification/Axioms.lean` (lines 83 to 181) guards
`BoardCertificate.strict`, the half-integer theorems, the rectangle theorems,
`minimumSide_half_integer_gain` and the grid theorems to `propext`, `Classical.choice`
and `Quot.sound`; the workflow runs `verify.sh`, the build, the axiom guards and
`Signatures.lean`. The statements at `verification/Signatures.lean`, lines 21 to 57, say
what the issue says, under the hypotheses named in F5.

**F7 (note): the border entries are sound, with up to three layers.** $t = 16 - j$ is 3,
2 and 1 for $j = 13$, 14 and 15. Each is $t$ steps of the one-layer border, and the
count is exact; a row with the wrong $t$ was refused (K7). The issue counts six border
entries: 180, 207 and 236 by the border, and 208, 237 and 238 by deletion after it.

**F8 (note, for you and the import): six consequences are left out.** 155, 181, 209,
239, 271 and 305 follow from your bounds by deletion and one border, and lie above the
verified lower bound and below the reported one, so they do not improve the survey your
issue compares with.
The frozen findings gave 155 at $25/2$, by deletion from 151; the closure run after the
freeze found $25/2 + 1/1386$, by the border from 180 ($155 + 2 \times 12 + 1 = 180$),
and the table above uses it.

**F9 (note): the measures at 51 and 105 are below the standing bounds**, by 0.02779 and
0.00417, as the issue says.
For $k = 7$ and $k = 10$ the theorem is true and weaker than the register.

**F10 (note): Section 7’s inputs are on `main`.** All 32 cited bounds of `survey.csv`
are at or below the verified lower bound of their count on `main`, and the least margin
$L^2 - n$ over the inner rows is 5.000029026404, at 65, as the paper says.
No entry of the issue uses them.

**F11 (note): no program that produced the measures or the arrays is in the folder.**
`PROVENANCE.md` names each starting field and the changes made to it: periodic shifts of
the rectangle endpoints, weights from a linear program, extra orbits, scaling.
The starting fields are Hiroaki Hosono’s and Joost de Winter’s measures from de Winter’s
archives: at 37, Hosono’s measure in `lower-bounds-56.zip`, the archive of issue #1039
behind T-372; at most other counts, the archives `lower-bounds-A.zip` to
`lower-bounds-C.zip` of issue #1060, behind T-375. The bounds do not rest on any of it;
it bears on credit (question 5 for the owner).

**F12 (note, for the owner): 53 files, not 56.** The bead says the triage pinned 56
files; its enumeration in the requests record lists 53, the number checked here.

**F13 (note): two system families.** The issue names ChatGPT and Codex for the
mathematics, the implementation, the verification and the writing.
This reviewer is a Claude agent.

## Things That Did Not Go to Plan

- **The plan’s clock time is approximate.** It says about 04:45 UTC; the commit that
  froze it is dated 04:41:52.
- **The first descent probe had no budget.** Its pattern search ran ten minutes on two
  processes and was stopped, about 0.3 CPU-hours lost; it was rerun with 400 evaluations
  a descent.
- **Two programs came between the checker and findings freezes.**
  `r1228_probe_descent.py`, because the frozen probe’s quadrature reads 0.02 to 0.03 low
  near the heavy corner cells, and `r1228_survey.py`. Both decide nothing.
- **The run at 42 was stopped** after 9 of 144 cells, all decided, to stay within about
  one CPU-hour of the lane’s own checks; the other twelve measures were not run here.
- **One value in the frozen findings was low.** Finding 6 there gives 155 at $25/2$; the
  closure run after the freeze for issue #1222 found the border from 180 (F8).
- **The source’s replay ran on a loaded machine,** with a load average between 7 and 19
  from other lanes, so its wall times measure the machine as much as the programs.
- **The full replay was stopped by the session’s 30-minute limit** on a background
  command, after the fifteen measures and the first two checks of the coarse array had
  passed. The two periodic parts then ran again in full, as `verify.sh half` and
  `verify.sh rectangles`; the packet’s `out/source-replay.log` keeps all three runs.

## Comparison With Earlier Reviews

Read after the findings were frozen.
Before the freeze the lane had seen only the file names of the reviews of issues #1116,
#1117 and #1144, in a directory listing and in the triage text, which cites the review
of #1116; it had read the packet of the review of #1185, programs included, as the
precedent its brief named, and not that review’s text.

- **[The review of #1185](review-2026-12-10-de-winter-1185-n161-n188-lower.md)** built
  the r1185 checker for de Winter’s measures at 161 and 188 and decided both.
  It noted the same boundary as F1: independent of `gram.cpp` in code, of one method
  family with it. This review reused that checker unchanged and agrees with that review’s
  account of what it trusts.
- **[The review of #1144](review-2026-12-07-karakus-1144-strip-measure.md)** read the
  same author’s Lean formalization of T-083 and T-084 at an earlier commit, on the same
  toolchain, and could not run it either.
  `verification/Signatures.lean` at this pin still states $s(k^2 - 1) = k$, line 18; the
  half-integer family sits one rung above it, at $k^2 + k - 5$.
- **[The review of #1116](review-2026-12-07-grotex-1116-derived-lower.md)** proved
  deletion monotonicity and the one-layer border with $s(n) \ge k$, the rule behind
  T-365. The border entries here are that rule taken $t$ times (F7), and this review’s
  derivation agrees with that one.

Nothing in the three reviews changed a finding here.

## Questions for the Owner

This review decides none of these.

1. **Significance.** The draft is S4, and this review confirms it by the anchor “a
   reusable technique, bound family, or resolved disputed value”: a bound family for
   every $k \ge 6$, sharp at $k = 6$, by a reusable construction, a periodic corner and
   wall density whose saving survives integrality, that raises both lower bounds at 39
   counts. Of the nearest entries, T-180, a closed-form bound family, and T-375, 95
   verified lower bounds, are S4; T-083 and T-084, the same author’s earlier families,
   are S3, the first because it replaced a proof at a weaker value and the second
   because every value it gives was already held.
   No central open case moves, so S5 does not apply.
2. **Rungs.** 37 and 67 are decided by a clean-room checker; the other thirteen measures
   and the tile tests for $k \ge 12$ are replayed only; the shift bound of Theorem 6 is
   a hand argument re-derived here; Lean was not run.
   Which `V` and `C` rungs each entry supports is not decided here.
3. **The six consequences** (F8) raise the verified lane only.
   Whether the import records them with the 39 is its decision.
4. **Issue #1222’s row 127** would be superseded by $s(127) > 23/2$; no other row of
   #1222 changes ([Against the Register](#against-the-register)).
5. **Credit.** The issue asks for “Hakan Karakuş, building on work by Hiroaki Hosono and
   Joost de Winter”, and `PROVENANCE.md` adds Tokoharu and Joshua Levy as earlier work
   behind the measures.
6. **The validation backlog.** Three blocks follow under [Validation](#validation).

## Questions for the Author

1. Is there a run of the workflow `verify.yml` at `f87a048`, with the Lean build and the
   axiom guards? Its address would let the import cite the Lean check, which this session
   could not run.
2. Would you state the shift bound of Theorem 6, `WallGains`, as a coverage estimate
   checked by a program, or prove it in Lean?
   Today it is the one hypothesis that rests on the paper alone (F5).
3. Did you leave out 155, 181, 209, 239, 271 and 305 because they do not improve the
   survey, or by oversight (F8)?

## Verdict

**Mathematically sound; no gap found.**

- **Decided here:** $s(37) > 13/2$ and $s(67) > 17/2$, by a clean-room checker, in
  outward-rounded binary64 with exact premises; the data of all fifteen measures and
  both arrays, the savings, the envelope, the integrality step and the arithmetic of
  Theorem 6, in exact rationals; the 39 entries from their rules; the controls as
  tabulated.
- **Re-derived by hand:** the density argument, the band reduction, the corner and wall
  boxes, Section 4’s bound, Section 5’s inequality, Theorem 6 including the shift bound,
  and the border step.
- **Replayed only:** your `verify.sh` in full, which is the only check of the thirteen
  other measures and of the corner and wall tests for $k \ge 12$.
- **Measured:** the probes, which found no tile below 1; the register comparison; the
  survey inputs.
- **Read only:** the Lean development.

So $s(k^2 + k - 5) > k + 1/2$ for every $k \ge 6$, $s(37) > 13/2$, and the 39 entries
stand on the evidence above, with the corner and wall tests for $k \ge 12$ and thirteen
of the measures resting on the source’s checker alone.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`), this review’s own
with `-I`.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1228_selftest.py` | 85 of 85 | seconds |
| `r1228_data.py` | `ok: true` | seconds |
| `r1228_register.py`, `r1228_survey.py` | as in the tables | seconds |
| `r1185_decide.py` at 37 | 121 of 121 cells `DECIDED` | 276 s |
| `r1228_r1185_adapt.py crop-run` at 67 | 225 of 225 cells `DECIDED` | 96 s |
| `r1185_decide.py` at 42 | 9 of 144 cells, stopped | 63 s |
| Controls K1 and K2 | both refused | seconds |
| `r1228_assemble.py` on five boards, and the probes | as tabulated | about 0.25 h |
| `r1228_probe_descent.py`, the stopped first run | stopped | about 0.3 h |
| The source’s `verify.sh finite --n 37` | as in the issue | 154 s |
| The source’s `verify.sh`, stopped at 30 minutes | the fifteen measures and two coarse checks pass | about 0.45 h, estimated |
| The source’s `verify.sh half` and `verify.sh rectangles` | every check passes | 514 s and 966 s |

About 0.65 CPU-hours for this lane’s own checks, of which 0.3 was the stopped probe, and
about 0.9 for the source’s replay, of which 0.45 is the estimate for the stopped run.
The owner set no cap for this pass.

## Validation

Three checks were not run and are left for validation beads.

```text
## Validation
- Claim: s(n) > L at 42, 50, 51, 65, 66, 74, 83, 84, 85, 93, 104, 105 and 127 by the
  finite measures of issue #1228 (M6), decided by a clean-room checker
- Run: r1185_decide.py of packet karakus-1228-review-2026-12-13 on each measure, through
  r1228_r1185_adapt.py (--pad (L - F)/2 at 42, 65, 83 and 105), two workers
- Cost: measured 276 CPU-s at 37 (121 cells), 96 at 67 (225 cells), 63 for 9 of 144
  cells at 42; estimated 1 to 5 CPU-hours for the thirteen, about 3 central
- Budget status: above this lane's one CPU-hour; no cap set by the owner
- Possible subset under the cap: 42, then 127, which sits on the half-integer family
- Depends on: nothing; the programs and the adapter are frozen in the packet
- Done when: every cell of each of the thirteen is DECIDED, or a refusal is reported
- Machine note: 4 cores shared with other lanes; the run at 42 was stopped to stay
  within this lane's cap

## Validation
- Claim: the corner and wall tests (P4, P5) and Section 5's small-tilt check for
  field8.txt and field16.txt, decided by a program independent of coverage.cpp and wall.cpp
- Run: none exists; a clean-room branch and bound over the assembled density (about
  1,600 rectangles coarse, 21,000 fine, centre domains of 30 and 56 square units, 82 to
  84 angular bins) and a per-row first-moment check would have to be written and frozen
- Cost: unpriced; the source's own replay of these parts took 514 CPU-s (coarse) and
  966 CPU-s (fine) here, with 13.2 million and 37.9 million nodes
- Budget status: above this lane's cap; a programming task first
- Possible subset under the cap: the coarse corner test at k = 12 alone
- Depends on: r1228_assemble.py's exact assembly, which can supply the density
- Done when: both arrays pass on every bin and box, or a tile below 1 is found
- Machine note: the probes found no tile below 1 (least 1.000301 at a wall band)

## Validation
- Claim: the Lean statements of verification/Signatures.lean, lines 21 to 57, build at
  f87a048 with the axioms that verification/Axioms.lean states
- Run: lake build, then lean verification/Axioms.lean and verification/Signatures.lean,
  at the pin, on Lean 4.36.0 with the Mathlib cache
- Cost: unknown here; a Mathlib cache download and a build of the Finite modules
- Budget status: blocked: releases.lean-lang.org and cache.mathlib.org are unreachable
  from this session
- Possible subset under the cap: none without the network; a CI run of verify.yml at the
  pin would serve as evidence instead
- Depends on: network access to the two hosts
- Done when: the build and both files pass with the stated axioms
- Machine note: none
```

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the folder at the pin, with the digests above
  and in `out/custody-pins-1228.json`. The receipts are in the packet’s `out/`:
  `data-1228.json` for the data, `register-1228.json` for the comparison with `main`,
  `decide-37.json.gz` and `decide-67.json.gz` for the two clean-room decisions, and
  `source-replay.log` for the replay.
- **The entries’ rules.** Thirteen measures; the theorem at 151, 177, 205 and 235;
  Theorem 6 at 267 and 301; borders at 180, 207 and 236; deletion for the other 17.

## Validation Addendum (2026-12-13)

A follow-up validation pass (`think-tjm1`; also checking `think-iie2`) ran on the pinned
source `Hakkush-07/square-packing@f87a04859c27c63857464c8253254f3d59316ed0`, verified
against the fifteen measure SHA-256 digests in `out/data-1228.json`.

### Thirteen remaining finite measures (`think-tjm1`)

The frozen clean-room checker (`programs/r1185_decide.py`, `programs/r1185_bnb.c`,
`programs/r1228_r1185_adapt.py`) ran unchanged across all thirteen remaining finite
measures (`42, 50, 51, 65, 66, 74, 83, 84, 85, 93, 104, 105, 127`), with exact
`--pad (L - F)/2` at 42, 65, 83 and 105 (`--levels 6`, 4 workers on the pilot counts 42
and 51, 6 workers on the other eleven).
Every cell of every measure is `DECIDED`, with zero gaps and exact premises passing.
Combined with 37 and 67 from the review above, all fifteen finite measures of issue
#1228 are now decided independently of `coverage.cpp`.

| $n$ | Side $L$ | Pad $(L - F)/2$ | Cells | Leaves | Least accepted bound less 1 | BnB CPU (s) | Wall (s) |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 42 | $68729/10000$ | $1/5000$ | 144 / 144 | 114,297 | $1.18 \times 10^{-10}$ | 585.7 | 243.2 |
| 50 | $119/16$ | $0$ | 169 / 169 | 105,686 | $1.89 \times 10^{-11}$ | 392.4 | 138.0 |
| 51 | $15/2$ | $0$ | 169 / 169 | 50,024 | $6.07 \times 10^{-9}$ | 75.6 | 24.1 |
| 65 | $4183301/500000$ | $422263/500000000$ | 225 / 225 | 76,902 | $1.23 \times 10^{-9}$ | 104.4 | 35.9 |
| 66 | $1689/200$ | $0$ | 225 / 225 | 77,605 | $3.04 \times 10^{-10}$ | 133.6 | 38.6 |
| 74 | $44441/5000$ | $0$ | 256 / 256 | 84,286 | $4.57 \times 10^{-10}$ | 150.7 | 43.3 |
| 83 | $9383/1000$ | $19/16000$ | 289 / 289 | 87,928 | $3.61 \times 10^{-9}$ | 99.8 | 33.0 |
| 84 | $189/20$ | $0$ | 289 / 289 | 122,500 | $1.92 \times 10^{-10}$ | 222.0 | 69.9 |
| 85 | $19/2$ | $0$ | 289 / 289 | 103,205 | $5.04 \times 10^{-9}$ | 196.1 | 70.2 |
| 93 | $99/10$ | $0$ | 324 / 324 | 99,032 | $1.42 \times 10^{-9}$ | 111.5 | 37.1 |
| 104 | $209/20$ | $0$ | 361 / 361 | 192,909 | $5.46 \times 10^{-10}$ | 229.6 | 71.7 |
| 105 | $21/2$ | $3/20000$ | 361 / 361 | 109,500 | $5.14 \times 10^{-10}$ | 135.3 | 71.0 |
| 127 | $23/2$ | $0$ | 441 / 441 | 140,735 | $3.26 \times 10^{-10}$ | 327.1 | 178.0 |

Total compute across the thirteen measures: 2,763.8 s branch-and-bound CPU (2,996.8 s
total invocation CPU, 0.83 CPU-hours; 1,054.0 s wall).

**Negative controls.** Four controls ran on 42 and 127 and all returned `REFUTED` with
exact unit-square counterexamples below 1:

- `control-K1-42.json`: mass factor $40/42$ on cell `(0, 0)` $\to$ `REFUTED`, exact
  capture `0.955027`.
- `control-K2-42.json`: `--pad 1/200` (beyond $1/5000$) on cell `(11, 1)` $\to$
  `REFUTED`, exact capture `0.711698`.
- `control-K1-127.json`: mass factor $125/127$ on tightest cell `(9, 16)` $\to$
  `REFUTED`, exact capture `0.989093`.
- `control-K2-127.json`: `--pad 1/200` on boundary cell `(21, 1)` $\to$ `REFUTED`, exact
  capture `0.765298`.

All compressed receipts and the summary live under
[`packing/resources/web/karakus-1228-review-2026-12-13/out-validation-2026-12-13/`](../../../packing/resources/web/karakus-1228-review-2026-12-13/README.md).
The earlier `frozen/*-digests.txt` files are untouched and still pass `sha256sum -c`.

### Lean 4.36.0 build check (`think-iie2`)

`elan`, `lake` and `lean` are not installed on this workstation (neither on `PATH` nor
under `~/.elan/bin`). No Lean toolchain was installed; `think-iie2` remains open for a
host with `elan` and Mathlib cache access (or an upstream `verify.yml` CI run at
`f87a048`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
