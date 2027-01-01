# Issue #1537, $s(55) \ge 997/128$ by a Measure of Shifted Directional Selectors (Stage 4 Review, 31 December 2026)

Programs, receipts, digests and the acquisition record of the stage 4 review
[`docs/project/reviews/review-2026-12-31-goregaokar-1537-s55-selector.md`](../../../../docs/project/reviews/review-2026-12-31-goregaokar-1537-s55-selector.md).

Subject: issue [#1537](https://github.com/jlevy/squares/issues/1537) by `Manishearth`
(credit name Manish Goregaokar), which reports $s(55) \ge 997/128$ with a witness of 828
rows, a Rust verifier and a Lean reduction, all in
[Manishearth/agentic-math](https://github.com/Manishearth/agentic-math) at commit
`67ac3f55697211c403ba742934e9b0cd943397a3`, Apache-2.0.

**The source was cloned, read and run, and none of it is retained here.** The licence at
the pin, stated by the repository’s `LICENSE` file and by `license = "Apache-2.0"` in
`squares/rust/selector-verify/Cargo.toml`, allows keeping the witness.
This packet records it by digest all the same, as the packet for #1526 does, and leaves
retention to the owner.
It holds this lane’s programs and their output, the issue as read, and the digests that
identify what was read.
[To Repeat](#to-repeat) gives the commands that fetch the source again.

**What is new here against the packet for #1526** is `programs/r1537_cover.cpp`, a
second program that decides coverage for a table of this kind.
[The Second Checker](#the-second-checker) gives its derivation, what it shares with the
reporter’s verifier, and what nobody has yet checked about it.

## The Material

| Object | Identity |
| --- | --- |
| Commit | `67ac3f55697211c403ba742934e9b0cd943397a3`, tree `80e69a5226f017b6aec39996910947b5ada0e2c9`, 2026-12-31T11:27:30Z, the 52nd commit; 112 files |
| Head when cloned | `ff019061527d0e906280e2ba0c9fc890790806a0` on 2026-12-31, 13 commits later, no file of the claim changed; `918627f148fcee87247c8dd9df1894ff61e7906b` on 2027-01-01, 23 commits later, with the verifier rewritten by commit `41e0d5ddaf7ff23db4e887b7a723a66569186b45` |
| Witness | `squares/lower/n55/witness.json`, 258,195 bytes, SHA-256 `54d2149e6f228fc4c19ad3e6766e5508f6c29499049e31e7d0f2ea97957fe0b8`, Git blob `2d5784ce9242c5082554627c8516bebb03578cde`, LF line ends |
| Verifier | `squares/rust/selector-verify/`, tree `77ecd7fc5c125e317952ce10832a0b6c01b1e2c0`, the tree at the pin of #1526; six source files of 2,741 lines |
| Proof text | `squares/lower/n57/PROOF.md`, SHA-256 `3649b5daa012c213509fa6019240687b588e9a619e93ca7366784332ea21c47d`, the file at the pin of #1526 |
| Lean | `squares/lean/Squares/Lower/Selector.lean` and `Squares/Geometry.lean`, the files at the pin of #1526; not built here |
| The reporter’s binary built here | SHA-256 `095c37b63fe8c123aa2a0971b3c66c8e3d7a043ce7ef3fea2d02c2ad74cff825`, `rustc 1.100.1`; not retained |
| This lane’s checker | `programs/r1537_cover.cpp`, SHA-256 `354e34dee084dd1f87b8357ad0d85a06e87122bae6d18bae276882da66d0c56a`; the binary built here with `g++ 13.3.0`, SHA-256 `c615046ea4c36dcee706fbe2303adb044d07020df6220f252c2de44c184ee7b5`, not retained |

`acquisition/identity.txt` is the output of `programs/r1537_fetch.sh` on 2027-01-01: the
pin, the trees at this pin and at the pin of #1526, the list of the 39 files that differ
between them, every file’s size and SHA-256, the result of the source’s own
`SHA256SUMS`, the licence lines, Git’s view of the working tree, the other material at
the pin, and the 23 commits after it.
`acquisition/claim-files.sha256` holds the digests of 19 files in the form
`sha256sum -c` reads, with paths from the repository’s root.

## Acquisition

- **The issue.** `acquisition/issue-1537.json` is the title, state, labels, author,
  times and body of the GitHub REST response read on 2027-01-01, and the list of
  comments, which was empty.
  The body’s SHA-256 as UTF-8 is
  `21bc5c6e6a4d914c5c320212def1d250d632d3c14d0711e994504ca47eb259c6`. It was read as
  data; nothing in it addresses a reviewer or an agent.
- **The source.** `git clone --no-checkout`, then the pin, into a directory made for it;
  `programs/r1537_fetch.sh` does this and prints `identity.txt`. Nothing of the clone
  was run before it was read.
- **The crates.** One `cargo fetch --locked` into a private `CARGO_HOME` fetched the 22
  crates of `Cargo.lock` from crates.io by checksum.
  The build and every run after it had no network interface.
- **De Winter’s `s58_proof`**, as `main` retains it under
  `packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/`: searched for a
  checker that could read this witness.
  `main` holds none.
  That packet retains de Winter’s `verify.cpp`, which reads an integer side and one
  partition shared by all heights, and one check written on `main`, `checks/rows93.py`,
  which counts rows of the table for 93 and decides no coverage.

## Programs

All are this lane’s.
The Python programs run under the project’s interpreter with `-I` and use the standard
library, except `r1537_scan.py` and `r1537_tight.py`, which use NumPy and SciPy.

| Program | What it does | What it reads | Where its output is |
| --- | --- | --- | --- |
| `r1537_fetch.sh` | clones the source into a fresh directory, checks out the pin, and prints what identifies the material and what changed since the pin of #1526; runs nothing from the clone | the repository | `acquisition/identity.txt` |
| `r1537_build.sh`, `r1537_test.sh`, `r1537_run.sh` | build the reporter’s verifier with `--locked --offline -j 1`; run its own tests; run it on one witness with one thread; all with no network and an empty environment | the crate; a witness | `out/build.log`, `out/cargo-test.log`, `out/replay-original.log` |
| `r1537_mass.py` | the shape of the table and its mass in exact rationals; the improvement; the side against the verified upper bound | the witness | `out/mass.txt` |
| `r1537_claim.py` | the evaluator of the review of #1526, unchanged but for its name: the claim of one tile from the definition, in exact rationals or in binary64 | the witness | used by the programs below |
| `r1537_selftest.py` | the evaluator’s four self-tests, on this table | the witness | `out/selftest.txt` |
| `r1537_scan.py` | random tiles and descents, in search of a tile that claims least | the witness | `out/scan.txt`, `out/scan.json` |
| `r1537_cover.cpp` | **the second checker**: mass in exact integers, and coverage of the whole domain by box bounds in binary64 rounded outward | a witness | `out/cover-original.log` |
| `r1537_cover_build.sh`, `r1537_cover_run.sh` | build it and run its rounding self-test; run it with no network and an empty environment | the source; a witness | `out/cover-build.log` |
| `r1537_boxtest.py` | random boxes of several sizes: the checker’s bound for each against the evaluator’s claim at tiles inside | the witness, the checker | `out/boxtest.txt` |
| `r1537_mutate.py` | writes 31 altered copies of the witness and, for those that damage coverage, a tile whose exact claim is below the threshold | the witness, `out/scan.json`, `out/tight.json` | `out/mutate.txt`, `out/controls.json` |
| `r1537_controls.sh` | runs both checkers on every altered copy | the copies | `out/controls/` |
| `r1537_attile.py` | runs the checker on the root boxes that hold each recorded deficient tile, with the altered copy and with the original | the copies, `controls.json` | `out/attile.txt` |
| `r1537_tight.py` | evaluates the claim at the boxes the checker could not certify at a raised threshold, and descends from them | the witness, a log of the checker | `out/tight.txt`, `out/tight.json` |

## The Second Checker

### What It Decides

For the table in a witness, with count $n$, side $L$ and threshold $\theta$:

- **mass:** $8 \sum w (b - a) < n\theta$, in integers of 128 bits;
- **coverage:** every unit square with centre $(x, y) \in [R(t), L/2]^2$ and slope
  $t = \tan(\text{angle}) \in (0, 1]$, where $R(t) = (1 + t)/(2\sqrt{1 + t^2})$, claims
  weight at least $\theta$ from the rows and their eight images.

It exits 0 only if both are proved, 1 if not, and 2 or 3 if it refuses the input or the
build. With `--slab`, `--root` or `--at` it makes a partial run and says so in place of
a verdict on the table.

### The Conditions

A tile has centre $c$ and slope $t$; write $r = \sqrt{1 + t^2}$. Its edge normals are
proportional to $(1, t)$ and $(-t, 1)$. An image of the tile under one of the eight
symmetries of the board has a centre $(c_x, c_y)$ whose coordinates are two of $x$, $y$,
$L - x$, $L - y$, and slope $\varepsilon t$ with $\varepsilon = \pm 1$. A row is a
height $h$, an interval $[a, b]$, a weight $w$ and a shift $f$, odd and homogeneous,
given on fourteen rays and linear between neighbours.
The image claims the selector $q_X(v) = X v_1 + h v_2 + f(v)$ when
$\lvert q_X(v) - c \cdot v \rvert$ is at most the tile’s half width along $v$, for the
two axes, the fourteen rays and the two edge normals (Step 4 of the argument).
Each condition but one is an interval of $X$:

| Direction | Interval of $X$ |
| --- | --- |
| the row itself | $[a, b]$ |
| flat normal $(1, \varepsilon t)$ | $c_x + \varepsilon t (c_y - h) - F_1(t) \pm r/2$, with $F_1(t) = f((1, \varepsilon t))$ |
| steep normal $(-\varepsilon t, 1)$ | $c_x + \varepsilon (h - c_y + F_2(t))/t \pm r/(2t)$, with $F_2(t) = f((-\varepsilon t, 1))$ |
| horizontal axis | $c_x \pm R(t)$ |
| ray $(p, q)$ | $c_x + (q/p)(c_y - h) - f((p, q))/p \pm H(t)/\lvert p \rvert$, with $H(t) = (\lvert p + \varepsilon t q \rvert + \lvert q - \varepsilon t p \rvert)/(2r)$ |
| vertical axis | no interval: the two margins $m_\pm = R(t) \pm (c_y - h)$ must both be nonnegative |

A row with no shift needs only the first three.
$F_1$ and $F_2$ are linear in $t$ on each of $[0, 1/8]$, $[1/8, 1/4]$, $[1/4, 1/2]$ and
$[1/2, 1]$, and so is the numerator of $H$; no box crosses one of those slopes.
The claim of the image on the row is $w$ times the length of the intersection of the
intervals if both margins are nonnegative, and zero otherwise.

### The Bound for a Box

A box is a range $[t_0, t_1]$ and four edges, each a line in $t$: at slope $t$ its
cross-section is a rectangle.
A *corner path* is one corner of that rectangle followed over the range of slope; along
it $c_x$ and $c_y$ are linear in $t$.

**One piece** is one row under one image.
Let $U$ be the least of the upper ends, $\Lambda$ the greatest of the lower ends, and
$m = \min(m_+, m_-)$. For any $k \ge 0$,

$$w \cdot \min(U - \Lambda,\; k\,m) \;\le\; \text{what the piece truly gives},$$

and what a piece gives is never negative.

Where $m < 0$ the piece gives nothing and the left side is negative; where $m \ge 0$ the
left side is at most $w (U - \Lambda)$, which is at most the length when that is
positive and is negative otherwise.
For a row with no shift the term in $m$ is absent.

**In position, at a fixed slope.** Every end is linear in $(c_x, c_y)$ and $m$ is the
least of two linear functions, so the left side is concave in the centre.
A sum of such terms with weights $\lambda \in [0, 1]$ is concave too, and is at most the
claim.
Several terms for one piece, with different $k$, may be used together if their weights
sum to at most 1, since each is at most what the piece gives and that is not negative.
So at each slope the sum is least at one of the four corners of the cross-section.

**In slope, along a corner path.** Each end is replaced by a function that is below it
and concave in $t$ (an upper end), or above it and convex (a lower end).
The sum along the path is then concave in $t$ and is least at $t_0$ or $t_1$. The
replacement may differ from path to path, since each path is treated alone.
The program computes the sum at the eight ends of the four paths; the least of the eight
is the bound.

What replaces each end along a path:

| Term | Its behaviour in $t$ | What the program uses at the two ends of the path |
| --- | --- | --- |
| $c_x \pm R(t)$ | $R$ is concave | the values themselves |
| $c_x + \varepsilon t (c_y - h) - F_1 \pm r/2$ | second derivative $2\varepsilon \Delta_y \pm 1/(2r^3)$, with $\Delta_y$ the drift of $c_y$ along the path | the values, moved inward by $C\,\Delta t^2/8$, where $C$ is an enclosure of the greatest second derivative on the wrong side over the range of slope and the four paths |
| $\pm H(t)/\lvert p \rvert$ | $H'' = (h_0 (2t^2 - 1) - 3 h_1 t)/(2 r^5)$ for $H = (h_0 + h_1 t)/(2r)$ | the values, moved inward by $\max(0, H'')\,\Delta t^2/(8 \lvert p \rvert)$, with $H''$ enclosed over the range by interval evaluation |
| steep normal | see below | see below |
| $m_\pm = R \pm (c_y - h)$ | concave | the values themselves |

A penalty $C\,\Delta t^2/8$ is sound because $\phi(t) - C (t - \mu)^2/2$, with $\mu$ the
middle of the range, is concave when $\phi'' \le C$, is at most $\phi$, and equals
$\phi - C\,\Delta t^2/8$ at both ends.

**The steep normal.** Write $r/(2t) = 1/(2t) + g(t)$ with
$g(t) = (r - 1)/(2t) = t/(2(1 + r))$, which is concave and zero at $t = 0$. Along a path
$D(t) = \varepsilon (h - c_y + F_2) + 1/2$ is linear, $D = D_0 + D_1 t$, and the upper
end is

$$c_x + D_1 + \frac{D_0}{t} + g(t), \qquad\text{the lower end}\qquad c_x + D_1 + \frac{D_0 - 1}{t} - g(t).$$

For the upper end, by the sign of that path’s own $D_0$ (an interval, since it is
computed with rounding):

- $D_0 \le 0$: $D_0/t$ is concave and the end is used as it is.
  At $t = 0$ its value is $c_x + D_1$ if $D_0$ is exactly zero and $-\infty$ otherwise.
- $D_0 \ge 0$: $D_0/t$ is convex, and $1/t \ge 2/\tau - t/\tau^2$ for every $\tau > 0$,
  a tangent line.
  The end is replaced by $c_x + D_1 + D_0 (2/\tau - t/\tau^2) + g$. Three tangent points
  are tried, $t_1$, $\sqrt{t_0 t_1}$ and $t_0$ (only $t_1$ on a box with $t_0 = 0$), and
  the one that serves the piece best on that path is kept; any choice is valid.
- the sign undecided: the end with a penalty $2 D_0^{\max}\,\Delta t^2/(8 t_0^3)$, and
  $-\infty$ on a box with $t_0 = 0$.

The lower end is treated the same way with $D_0 - 1$ and the signs reversed.

**The margin on a box that reaches $t = 0$.** There the program bounds $m/t$ in place of
$m$, which amounts to the factor $k(t) = K/t$:
$m_\pm/t = \rho(t) \pm \Delta_y + M_\pm/t$, with $\rho(t) = (R(t) - 1/2)/t$ and
$M_\pm = 1/2 \pm (c_y(0) - h)$. $\rho$ is concave on the range; the program does not
assume it, but encloses the numerator of $\rho''$ over the range and refuses the bound
unless it is nonpositive.
$M/t$ is used as it is where $M \le 0$ at all four corners, replaced by the tangent line
at $t_1$ where $M \ge 0$ at all four, and $-\infty$ otherwise.

**The factor $k$.** On a box with $t_0 > 0$ the factor is $K/t_1$, and on a box with
$t_0 = 0$ it is $K/t$, with four values of $K$ offered: $2^{20}$, 4096, 256 and 16. A
large factor keeps the whole length wherever the row’s height is met and is very
negative where it is not; a small one is the reverse.
Where a margin is negative at some corner the four are alternatives of one group, whose
weights must sum to at most 1.

**Which pieces.** A piece whose term is nonnegative at all eight ends is added whole.
The others are chosen in two ways, and the better result is taken: weights in $[0, 1]$
found by coordinate ascent on the least of the eight sums, in ordinary arithmetic, with
each group’s weights then summed with rounding upward and the group dropped if the sum
exceeds 1; or whole pieces taken greedily, one alternative for each group.
Any choice is valid.
Only the final sums need directed rounding.

**The wall.** The domain has $x \ge R(t)$ and $y \ge R(t)$. $R$ is concave, so the chord
through lower bounds of $R$ at $t_0$ and $t_1$ lies below it.
A box whose upper edge is below the chord at both ends has no point of the domain and is
discarded.
A box whose lower edge is below the chord at either end has that edge replaced by the
chord: the new box holds every point of the old one that lies in the domain.

### The Root Boxes and the Search

The ranges of slope are $(0, 1/128]$, then $[1/128, 1/64]$, $[1/64, 1/32]$,
$[1/32, 1/16]$, $[1/16, 1/8]$, $[1/8, 1/4]$, $[1/4, 1/2]$ and $[1/2, 1]$.

- **Fans, on the five ranges up to $1/8$.** A *critical coordinate* is a coordinate at
  which an upright tile has a side on a row or on an image of one: $1/2$, $h \pm 1/2$
  and $L - h \pm 1/2$ for every height $h$ of the table.
  This table has 103 in $[1/2, L/2]$, at least $5/256$ apart.
  Around each, on each axis, a cell $c - K t \le u \le c + K t$, and between neighbours
  two side cells that meet on the line halfway; $K t_1$ is the lesser of half the gap
  and $4 t_1$. Every edge is a line in $t$, and the fan’s edges pass through $c$ at
  $t = 0$. That gives 308 cells on each axis and $308^2 = 94{,}864$ root boxes on each
  range. The program checks, before it searches, that on each axis the first edge is at
  most $1/2$, the last at least $L/2$, and neighbouring cells share an edge as the same
  binary64 numbers.
- **A grid of $8 \times 8$ rectangles** over $[1/2, L/2]^2$ on the three ranges above
  $1/8$.

The partition bears only on the amount of work: inside one fan cell no corner path
crosses a critical coordinate when followed back to $t = 0$, so the sign of each $D_0$
is decided.

A box that is not certified is halved.
All three axes are tried and one is chosen by how much of the shortfall its worse half
makes up; the rule is in the source at “The choice of axis”.
None of that bears on soundness: each leaf is certified by the bound alone, and the two
halves of a box contain it, since low edges are rounded down and high edges up.
A range of slope is halved only if its midpoint is a binary64 number exactly; otherwise
the box fails.
The depth limit is 90, and a box left at that depth fails the run.

### Arithmetic

Binary64. The rounding mode is set upward once; an upper bound is an ordinary operation
and a lower bound is the negation of an upward operation on negated operands.
Intervals are pairs of such bounds.
The build uses `-frounding-math -ffp-contract=off`, so that the compiler neither assumes
round-to-nearest nor fuses a multiplication with an addition.
Before reading any table the program runs a self-test of directed addition, subtraction,
multiplication, division and square root and refuses to continue if one fails.
The reader accepts integers only and requires the side’s, the coordinates’, the weights’
and the shifts’ denominators to be powers of two, so every number of the table is a
binary64 number exactly; it refuses a negative weight, an empty interval, a missing or
repeated key, and values large enough to overflow the mass check.
The mass is compared in integers of 128 bits, with no rounding.

### What It Shares With the Reporter’s Verifier

No code.
Its author had read the reporter’s `PROOF.md` and `selector-verify` in full for the
review of #1526, so it is not clean-room.
Shared as mathematics: the reduction to 18 directions; the corner principle; the clamp
$\min(\text{length}, k\,m)$ and a factor proportional to $1/t_1$; and cells at small
slope bounded by lines through the critical coordinates.
Its own: binary64 with directed rounding where the reporter uses integers at scale
$2^{40}$; enclosures of the exact second derivatives where the reporter uses closed
constants; exact evaluation or tangent lines for the terms in $1/t$ where the reporter
uses a penalty or, near zero, two affine minorants; four margin factors mixed by weights
where the reporter fixes one; boxes with slanted edges and fans on every range up to
$1/8$ where the reporter has strips below $1/128$ and rectangles above; and the search.

It was tested against `r1537_claim.py`, which its author also wrote, for the review of
#1526. Those two programs share an understanding of the witness’s fields and of the
eight images.
A shared misreading of the format would not show between them; it would show against
the reporter’s verifier, which gives the same verdict on the original and on every
altered table.

### The Independence Record, as `epistemics.md` Defines Its Fields

Not registered anywhere; given for a recording lane to use or discard.

| Field | Value for `r1537_cover` |
| --- | --- |
| `read` | `mathematics`, `proof-text`, `certificate-format`, `producer-code`, `producer-output`, `earlier-review` |
| `clean_room` | `false` |
| `shares` | none |
| `written_by` | Claude, as the stage 4 review lane `lane-r1537`, at the tier and reasoning setting its coordinator assigned |
| `overlaps_producer` | `system-family`, in part, by the issue’s own statement (“mostly Gemini models + some Claude Opus”); a prompt of its own; files of its own that copy none of the producer’s code |
| relation | `independent-implementation` |
| coverage | `full`: every root box of all eight ranges of slope |

### How It Came to Its Present Form

The packet keeps the last of three designs.
The first used rectangles in position on every range with $t_0 > 0$ and one margin
factor of 64; its bounds stopped short of the threshold by $5 \times 10^{-11}$ beside
surfaces where a shifted row starts to be met, and the search did not end.
The second scaled the margin by $1/t$ near zero and raised the factor, and still spent
hundreds of thousands of boxes on single roots that straddle a critical coordinate,
where the penalty in $1/t_0^3$ dominates.
The third has fans on every range up to $1/8$, the treatment of each corner path by the
sign of its own $D_0$, tangent lines, four factors and the present choice of axis.
One line was rewritten after the controls had run: a term that is nonnegative at all
eight ends is added whole only as the first alternative of its group, so that a group’s
weights sum to at most 1 by construction.
Before that the same held because, with several alternatives, each is negative at some
end.
The complete run, the checker’s half of the controls and its tests were repeated with
the final build; every count is equal.

### What Nobody Has Checked

The derivation above and its transcription into 1,054 lines of C++ have one author and
no reader.
The tests below can find an error and cannot show there is none.
The decision also rests on the processor, the compiler and the C library honouring
directed rounding.
Two compilers on one processor, `g++ 13.3.0` with `-O2 -frounding-math -ffp-contract=off`
and `clang++ 18.1.3` with `-O2 -ffp-model=strict`, gave equal counts in every range.

## Receipts

Everything under `out/` is the unedited output of a program above.

| File | What it shows |
| --- | --- |
| `build.log`, `cargo-test.log` | the reporter’s verifier built in 25.9 s; its 12 tests pass |
| `replay-original.log` | the reporter’s verifier on the witness: 580,766 boxes certified, 0 uncovered, depth 40, `VERDICT: VERIFIED`, exit 0; 256.5 s, 249.9 CPU-seconds, one thread |
| `mass.txt` | 828 rows, 443 and 385; $M = 118104096225/2^{31}$; margin $7504415/2^{31}$; improvement $258013/50000000$ |
| `selftest.txt` | the evaluator’s four self-tests on this table |
| `scan.txt`, `scan.json` | 600,000 random tiles and 300 descents: no claim below 1; least $1.000232632$ |
| `cover-build.log` | the compiler, the rounding self-test, and the digests of the source and the binary |
| `cover-original.log` | `r1537_cover` on the witness: 880,907 boxes certified, 1,787 outside the wall, 0 uncovered, depth 56, `VERDICT: HOLDS`, exit 0; 396.4 s |
| `boxtest.txt` | 1,800 boxes: no bound above a claim sampled inside |
| `mutate.txt`, `controls.json` | the 31 altered copies: what was changed, the recorded tile and its exact claim, and the SHA-256 of each copy; the copies themselves are not kept, and `r1537_mutate.py` writes them again |
| `controls/` | both checkers on each copy: one log each, and `summary-verifier.txt` and `summary-cover.txt` |
| `attile.txt` | the checker at each of 19 recorded deficient tiles: the altered table refused, and the original certified where the rows differ |
| `probe-slab7.log`, `tight.txt`, `tight.json` | the eight boxes the checker cannot certify at threshold $10001/10000$, and the exact claim $1.000074663$ found from them; made with the build before the last change |
| `cover-clang.log` | the same checker built with `clang++ 18.1.3 -O2 -ffp-model=strict` (binary SHA-256 `040294500fc3bdb2279477ef2cb4092c64dd552c92a0df166b23756212a20a4d`, not retained): equal counts in every range, `VERDICT: HOLDS`, exit 0; 471.6 s |

## Results in Brief

- **Custody.** The witness has the stated SHA-256; the source’s `SHA256SUMS` verifies, 9
  of 9; the verifier, the proof text and the Lean files are the objects of the pin of
  #1526.
- **Replay.** Every count of the reporter’s run is reproduced.
- **Mass.** $M = 118104096225/2^{31} < 55$ by three programs.
- **Coverage, second decision.** `r1537_cover` proves it on the whole domain.
- **Controls.** Of 31 altered copies, 27 are not certificates and both checkers refuse
  all 27; both accept the reordered table and the two thresholds below the least claim;
  they differ on one copy with an extra field, by the strictness of their readers.
- **Room.** Both checkers accept the threshold $100007/100000$ and refuse $10001/10000$;
  a tile claiming $1.0000747$ was found.

## To Repeat

From `packing/`, with `S` a scratch directory outside the repository and `P` this
packet’s `programs/`:

```sh
bash $P/r1537_fetch.sh $S/src > identity.txt          # custody; needs github.com
CARGO_HOME=$S/cargo-home cargo fetch --locked --manifest-path $S/src/squares/rust/selector-verify/Cargo.toml
C=$S/src/squares/rust/selector-verify
bash $P/r1537_build.sh $C $S/cargo-home $S/target     # the reporter's verifier, offline
bash $P/r1537_test.sh $C $S/cargo-home $S/target      # its 12 tests
W=$S/src/squares/lower/n55/witness.json
bash $P/r1537_run.sh $S/target/release/selector-verify $W          # the replay, about 4 CPU-minutes
.venv/bin/python3 -I $P/r1537_mass.py $W
.venv/bin/python3 -I $P/r1537_selftest.py $W
bash $P/r1537_cover_build.sh $S/r1537_cover                        # this lane's checker
bash $P/r1537_cover_run.sh $S/r1537_cover $W                       # the second decision, about 7 CPU-minutes
.venv/bin/python3 -I $P/r1537_boxtest.py $W $S/r1537_cover 3 150
.venv/bin/python3 -I $P/r1537_scan.py $W 600000 300 1537 scan.json 1   # about 18 minutes
bash $P/r1537_cover_run.sh $S/r1537_cover threshold-probe.json --slab 7 --max-fail 8 > probe-slab7.log
.venv/bin/python3 -I $P/r1537_tight.py $W probe-slab7.log tight.json
.venv/bin/python3 -I $P/r1537_mutate.py $W scan.json $S/mut tight.json
bash $P/r1537_controls.sh $S/target/release/selector-verify $S/r1537_cover $S/mut $S/controls   # about 2.4 CPU-hours
.venv/bin/python3 -I $P/r1537_attile.py $S/r1537_cover $W $S/mut
```

`threshold-probe.json` is the witness with `threshold_num` 10001 and `threshold_den`
10000; `r1537_mutate.py` writes it, and on a first pass it can be run without
`tight.json`, which then leaves out the control `tightest`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
