# Joost de Winter’s Short Second Computation for `wlo2`’s $s(31) = 6$ (`T-382`, #1355): Stage 4 Mathematical Review

**Date:** 2026-12-20 UTC. **Subject:** issue
[#1355](https://github.com/jlevy/squares/issues/1355) (“Pointer: a short second
computation for wlo2’s s(31) = 6 (T-382)”, filed by Joost de Winter, pointing to
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing)
subfolder `s31_chords_dec20`). No priority for $s(31) = 6$ is claimed; the optimality
theorem belongs to `wlo2` (issue [#1132](https://github.com/jlevy/squares/issues/1132),
registered as `T-382`), using Wolfram Bentz’s 33 marks and the $6 \times 6$ grid upper
bound.

The custody-pinned submission and upstream inputs are:

- `JoostdeWinter/square-packing` at commit `a51d037df0225d20bf66aacc366a699c66cc72d4`
  (2026-12-20T22:19:04+01:00), folder `s31_chords_dec20/` (git tree SHA
  `9d0a5da69b43157c286af47e4e0f1c0c4335eac7`, 26 files including `SHA256SUMS` and
  `.gitignore`; 24/24 entries in `SHA256SUMS` verified; root MIT `LICENSE` SHA-256
  `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`). It supplies a
  fresh 619-line C++17 integer verifier (`check.cc`), 97-line unit-control suite
  (`controls.cc`), 145-line exact integer starting-table certificate verifier
  (`start.py`), 173-line driver (`verify.py`), comparison and audit tools (`compare.py`,
  `audit.py`), random-packing and planted-error tests (`tests/`), and
  reference/cross-compiler evidence logs (`evidence/`).
- Four MIT-licensed input files plus `LICENSE` downloaded at runtime by `get_data.py`
  from `wlo2/s31-exact-proof` at pinned commit
  `c9e65f422b1a5fa7a9d2adcb4fe675d34d3ca5d9` (tag `claim-2026-12-03`):
  `tools/cover6.py`, `lean_cover/part2/initial-64`, `lean_cover/part2/cert-64`, and
  `data/classes.csv`. All four match the digests audited in the 6 December 2026 Stage 4
  review of `#1132`. Zero code or data from unlicensed `Mira-Cult/math` is downloaded,
  copied, or executed.

**Reviewed at:** standing repository `main` commit
`fdcc7b045173dffbbe23d4d90b982fef694d23ca`, the submission pin
`a51d037df0225d20bf66aacc366a699c66cc72d4`, and `wlo2/s31-exact-proof` commit
`c9e65f422b1a5fa7a9d2adcb4fe675d34d3ca5d9`.

**Reviewer:** Gemini, blind Stage 4 mathematical review lane.
`wlo2`’s original `#1132` proof discloses Claude agents, and Joost de Winter’s `#1355`
submission credits GPT-6.3 Astra in `README.md` and `SOURCES.md` while carrying a
`Co-Authored-By: Claude Opus 5.5` commit trailer; this reviewer belongs to a distinct AI
system family from both.
This review was conducted read-only on the project repository and retains only compact
custody digests and independent replay receipts under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: accepted (`V3/C3` on `T-382`, `S5`, confirmed, re-implemented sharing
`cover6.py`, `initial-64`, `cert-64`, and `classes.csv`, closing open case `n = 31` at
$s(31) = 6$; plus companion `T-459`, `kind: audit`, `V3/C3`, `S3`, crediting Joost de
Winter).** No mathematical, geometric, branching, boundary, rounding, overflow, or
undefined-behavior defect was found anywhere in `PROOF.md`, `start.py`, `check.cc`,
`controls.cc`, `verify.py`, or `data/cover6.py`.

- **Eliminates both blockers that held `T-382` at `V0/C1`.** In the 6 December 2026
  Stage 4 review
  ([review-2026-12-06-wlo2-1132-n31.md](review-2026-12-06-wlo2-1132-n31.md)), `wlo2`’s
  proof had no mathematical gap, but two blockers prevented local confirmation: the ~230
  CPU-hour replay of 8,979,920 leaves exceeded the project’s 40 CPU-hour replay cap, and
  the C++ exclusion engine depended on 20 unlicensed files from `Mira-Cult/math`. Joost
  de Winter’s chord-branching + fresh arc-pair verifier (`check.cc`, 619 lines, MIT)
  closes all 273 mirror orbits in **127,123 end states** (17,067 line branchings, 694
  coordinate splits, max depth 18) in **72.6 s wall** (**394.2 s CPU**, 0.11 CPU-hours)
  with zero unlicensed upstream code.
- **Every mathematical and arithmetic step audited line by line from first principles.**
  - **Scaling and closed-square disjointness (`PROOF.md` §1):** Scaling a hypothetical
    packing at side $L < 6$ by $6/L > 1$ and taking concentric closed unit squares
    yields 31 pairwise disjoint closed unit squares strictly inside $(0, 6)^2$. Bentz’s
    33-mark cover premise is re-executed in exact rationals by `data/cover6.py` (and was
    already independently proved in clean-room Python by `r1132_cover.py` in `#1132`).
    Nearest max-norm mark assignment leaves 2 of 33 marks vacant ($\binom{33}{2} = 528$
    pairs), reducing under $x \mapsto 6 - x$ (18 fixed pairs, 255 mirror pairs) to 273
    classes, all 273 checked bijectively against `data/classes.csv`. All 18 mirror-fixed
    classes legitimately cut an occupied central mark $x \le 3$ (verified live across
    all 64 bins on marks 15, 16, 17).
  - **Starting table and Farkas certificates (`start.py`, 145 lines):** Independently
    re-checks all 2,112 outer polygons of `initial-64` against `cert-64` in exact
    arbitrary-precision Python integers (221,738 Farkas implications, 9,450 empty-region
    contradictions, 42,716 nearest-mark splits in 1.14 s CPU), closing the one `part2`
    premise (`cover64`) that had previously rested on `wlo2`’s Lean build log in
    `#1132`. Every quadratic positivity check, wall/mark half-plane bound, 6-child
    nearest-mark cone split, projective CCW edge orientation check, and Cramer-rule
    Farkas test is exact and sound.
  - **Arc-pair exclusion and redundant-plane filter (`check.cc` lines 159–255):** All
    three separation cases ($l \ne k$ source normal, $l \ne k$ target normal, $l = k$
    shared bin) are exact via nonnegative cone combinations and concavity of exact
    support functions on endpoint-bounded bins.
    `Ban::remove` conservatively encloses $P \setminus F$ by taking the convex hull of
    surviving vertices and coordinate-wise floor/ceiling boxes around exact first-exit
    crossings computed in `__int128`. The redundant-plane filter `Arcs::coarse()` uses
    an exact `__int128` determinant test with a $-1$ slack canceling the `< 1` floor
    loss of $\lambda(k, n_b)$ and restores directions across angular seams; moreover,
    `--plain` bypasses `coarse()` entirely and reproduces the identical 273-class case
    table.
  - **Five-chord sweep and first-exception line branching (`check.cc` lines 275–313,
    489–572):** Exact chord depth $H(\theta) = (1 + w - w^2)/2$ guarantees closed chord
    length $\ge 1$ whenever $\lvert p - v \rvert < h[k]$ (with peak bin 26 floored to
    $207{,}106 = \lfloor 10^6(\sqrt{2} - 1)/2 \rfloor$). Our clean-room probe confirmed
    $\min_k \text{radiusMin}[k] = 500{,}000 > 492{,}066 = \max_k h[k]$, proving
    $t.l[\text{axis}] \ge 7{,}934 > 0$ strictly everywhere (ruling out any negative odd
    division truncation in `cap5`). `cap5` breaks ties with end events before start
    events (`2*r < 2*l + 1`), closes on 6-fold open overlap, and trims non-participating
    tiles outside $(lo - h[k], hi + h[k])$ on 5-fold open overlap.
    `bandCut` partitions $\mathbb{R}$ into three overlapping closed intervals
    $(-\infty, v - h[k] + 1]$, $[v - h[k] + 1, v + h[k] - 1]$, and
    $[v + h[k] - 1, +\infty)$, branches on the first tile escaping central, explicitly
    checks occupancy, distinctness, and strict containment of all 6 tiles before
    crediting `full++`, and enforces exact tree-balance identities on every class.
- **Full local replays passed across all modes on macOS arm64 (Apple clang 21.0.0) with
  10/10 cross-platform canonical table parity.**
  - **Optimized default (`verify.py --jobs 6`):** **FULL PASS 273 classes** in **72.613
    s wall** (**394.172 s CPU**, 0.1095 CPU-h), 127,123 terminals, 0 stalled, 0 failed;
    `compare.py` confirms **273/273 exact parity** with Linux/GCC 13.3 reference.
  - **All planes (`verify.py --plain --jobs 6`):** **FULL PASS 273 classes** in **98.510
    s wall** (**558.837 s CPU**, 0.1552 CPU-h); `compare.py` confirms **273/273 exact
    parity** with both optimized and Linux/GCC 13.3 reference.
  - **Strict fatal UBSan (`-O2 -fsanitize=undefined -fno-sanitize-recover=undefined
    -fno-omit-frame-pointer -Wall -Wextra`):** **FULL PASS 273 classes** in **130.517 s
    wall** (**754.802 s CPU**, 0.2097 CPU-h), **0 UBSan trips**, **0 stderr**, and
    **273/273 exact parity** (canonical non-resource table SHA-256
    `c37ae67cb857692c084f13b7f3a360f28376d55e4708e061774e320cf52f7407` across all 10
    full 273-class runs on Linux GCC 13.3, GCC 14.2, Clang 18.1, and macOS Apple clang
    21.0.0).
  - **Built-in audit and tests (`audit.py` + `tests/run_tests.py`):** **PASS** (16,384
    directional supports, 128 midpoint constants, 64 chord depths rebuilt in exact
    `Fraction`s; 2,989 random near-contact packings with 786,618 tile checks and 0
    violations across default and `-DPLAIN`; 4/5 planted errors caught by random
    packings plus 64/64 exact chord tightness checks across 27,065 angles).
- **All 16/16 independent reviewer controls and negative mutants passed** (`R-C1` live
  UBSan trap, `R-C2` ASan+UBSan on 8 hardest/boundary classes including class 78 and
  class 228 `1fffffcff`, plus `R-M1a` through `R-M8c` attacking `start.py`, `cover6.py`,
  `check.cc`, `compare.py`, `verify.py`, `cap5`, `bandCut`, and tree accounting).

## Custody and Licence Audit

All clones, downloads, builds, logs, and mutant harnesses were staged outside the
project repository with zero writes to tracked files.
Complete 26-file submission and 5-file `wlo2` SHA-256 inventories live in
`custody.json`.

| Artifact | Source / Pin | Verified SHA-256 | Parity / Integrity | Licence |
| --- | --- | --- | --- | --- |
| `JoostdeWinter/square-packing` (`s31_chords_dec20/`) | Commit `a51d037df0225d20bf66aacc366a699c66cc72d4` (tree `9d0a5da69b43157c286af47e4e0f1c0c4335eac7`) | `check.cc`: `d13544ecfe5900533784a3a3a2e1cd680e9c5c1e854ad45c181afc120f5f524f` (all 26 files in `custody.json`) | **24/24** `SHA256SUMS` OK | MIT (root `LICENSE`, SHA-256 `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`) |
| `data/cover6.py` | `wlo2/s31-exact-proof@c9e65f42` (`tools/cover6.py`) | `ce83884ff3a49c97eaaa1a8cad69cddbe841898ceb2527a340e9f051a4dcdd8c` | **Exact match** with `wlo2` `data/SHA256SUMS` | MIT (`Copyright (c) 2026 wlo2`) |
| `data/initial-64` | `wlo2/s31-exact-proof@c9e65f42` (`lean_cover/part2/initial-64`) | `55f320de1f4df00e8f85deaaad067c9ef65cccc5b9d520ad743a3bac59a01526` | **Exact match** with `wlo2` `lean_cover/receipt.json` | MIT |
| `data/cert-64` | `wlo2/s31-exact-proof@c9e65f42` (`lean_cover/part2/cert-64`) | `7d0d3eed29947bcf3590333b8ecfffd2680e5455007fefa5556f3603c2d94176` | **Exact match** with `wlo2` `lean_cover/receipt.json` | MIT |
| `data/classes.csv` | `wlo2/s31-exact-proof@c9e65f42` (`data/classes.csv`) | `ad47ca604ff56c9da7d566150ea797940f7ed854e7c84bdc8362c59ecbc74028` | **Exact match** with `wlo2` `data/SHA256SUMS` | MIT |
| `data/LICENSE` | `wlo2/s31-exact-proof@c9e65f42` (`LICENSE`) | `de3c3fb98a8d2fe4fa97a7d8a65dbfe42bdb248454b72870707c1f213a2c204f` | Verified MIT licence text | MIT |

**Licence audit.** Both repositories are cleanly MIT-licensed
(`JoostdeWinter/square-packing` root `LICENSE` and `wlo2/s31-exact-proof` `LICENSE`),
and zero unlicensed code from `Mira-Cult/math` is downloaded, linked, or copied.
Under OR-18, zero third-party source or certificate bytes are committed to Git; only
custody digests, independent replay receipts, and this review are retained.

## Adversarial Mathematical and Source-Code Audit

Every proof section (`PROOF.md`, `README.md`, `SOURCES.md`), every Python script
(`get_data.py`, `start.py`, `verify.py`, `compare.py`, `audit.py`, `data/cover6.py`,
`tests/run_tests.py`), and every line of C++ (`check.cc`, 619 lines; `controls.cc`, 97
lines; `tests/random_packings.cc`, 146 lines) was audited line by line.

### 1. Reduction, Bentz’s Marks, and Symmetry Classes (`PROOF.md` §1, `data/cover6.py`, `check.cc` lines 574–600)

- **Strict disjointness from $L < 6$.** Scaling any packing of 31 interior-disjoint unit
  squares in $[0, L]^2$ ($L < 6$) by $6/L > 1$ yields 31 pairwise disjoint open squares
  of side $6/L > 1$ in $[0, 6]^2$. Taking concentric closed unit squares
  $Q_1, \dots, Q_{31}$ gives $Q_i \subset (0, 6)^2$ and $Q_i \cap Q_j = \emptyset$ for
  $i \ne j$ (even boundary touching is excluded).
  Quarter turns place each unit frame $(u_i, v_i)$ in $\theta_i \in [0, \pi/2)$, i.e.
  $t_i = \tan(\theta_i/2) \in [0, 1)$, covered by the 64 closed bins $[k/64, (k+1)/64]$.
- **33-mark cover premise.** `data/cover6.py` runs exact `Fraction` Bernstein positivity
  checks on $[0, 1/256]$ (4 sweeps, 4,380 Bernstein tests, 0 subdivisions) and 26 exact
  rational mid-frame strips on $[1/256, 5/12]$, covering $[0, \pi/4]$ since
  $(1 + 5/12)^2 = 289/144 > 2$; reflection $x \mapsto 6 - x$ preserves the 33 marks and
  maps $\theta$ to $\pi/2 - \theta$, and $t = 0$ follows by compactness of closed
  squares. We additionally verified exact coordinate identity between `cover6.py`’s
  `default_marks()`, `start.py`’s `MARKS`, and `check.cc` line 577. (In `#1132`,
  `r1132_cover.py` also proved the identical closed-board cover premise independently.)
- **Orbit enumeration and 18 mirror cuts.** Nearest-mark ownership in each square’s own
  max-norm assigns 31 distinct marks, leaving 2 of 33 vacant ($\binom{33}{2} = 528$).
  Under $x \mapsto 6 - x$, column $c = \lfloor a/3 \rfloor \in \{0, \dots, 10\}$ maps to
  $10 - c$ with $10 - c \equiv c \pmod 2$, preserving row height $y$. Exactly 15
  off-axis mirror pairs plus $\binom{3}{2} = 3$ on-axis pairs are fixed, yielding
  $(528 + 18)/2 = 273$ representatives, checked 1-to-1 against `data/classes.csv` by
  both `verify.py` and `check.cc`. Every fixed class leaves at least one axis mark
  $j \in \{15, 16, 17\}$ (at $x = 3$) occupied; reflecting across $x = 3$ enforces
  $c_{j,x} \le 3$ without loss of generality.
  `check.cc` applies this valid cut on all 18 fixed classes (including class 78,
  `1ffefbfff`, where `wlo2` omitted it), and our probe confirmed all 64 bins remain live
  after the root cut on marks 15, 16, 17.

### 2. Exact Verification of Starting Polygons (`start.py`, lines 1–145)

- **Wall-box and mark-square basic inequalities (`basic`, `nonnegative`).** Clearing the
  positive denominator $2(1 + t^2)$ turns both the wall-box maximum
  $\max_{p \in [h(t), U - h(t)]^2} (a x + b y) = U(\max(a, 0) + \max(b, 0)) - (\lvert a \rvert + \lvert b \rvert) h(t)$
  and the four rotated mark-square corners $m \pm \frac{D}{2} u(t) \pm \frac{D}{2} v(t)$
  into quadratic inequalities $A t^2 + B t + C \ge 0$ on $[k/64, (k+1)/64]$.
  `nonnegative` rescales to $u = 64 t \in [k, k+1]$ and checks both endpoints plus any
  strictly convex interior minimum ($A > 0$, $2 A k < -B' < 2 A(k+1)$, $B'^2 > 4 A C'$)
  in exact Python integers.
- **Nearest-mark 6-child split (`children`).** For competitor mark $z$ and signed frame
  axis $r \in \{0, 1, 2, 3\}$, checking $\text{ref}_j \cdot (z - m) > 0$ at both bin
  endpoints $j \in \{k, k+1\}$ ensures $e_r(t)\cdot(z - m) > 0$ throughout the bin.
  For any $t \in [k/64, (k+1)/64]$, the unit frame $e_s(t) = \alpha\, \text{axes}_k[s] +
  \beta\, \text{axes}_{k+1}[s]$ with the same $\alpha, \beta \ge 0$
  ($\alpha + \beta > 0$) for all four quarter turns $s$. If all six child inequalities
  $\text{ref}_j \cdot (p - m) \le \text{other}_{j, s} \cdot (p - z)$
  ($j \in \{k, k+1\}$, $s \ne r$) failed, then combining with $\alpha, \beta$ would
  force $e_s(t)\cdot(p - z) < e_r(t)\cdot(p - m)$ for all four $s$, making $z$ strictly
  nearer than $m$ in max-norm, contradiction.
- **Projective polygons and Farkas duals (`triple`, `inside`, `check`).** For projective
  points $(x, y, w)$ with $w > 0$, `triple(a, b)` encodes $\det(B - A, P - A) \ge 0$
  (left half-plane). `inside(poly, points)` checks strict CCW turns at every vertex and
  containment of every vertex in every edge half-plane, guaranteeing the half-plane
  intersection equals $\operatorname{conv}(\text{poly})$ and
  $\operatorname{conv}(\text{inner}) \subseteq \operatorname{conv}(\text{outer})$. Both
  Cramer-rule Farkas checks (`tag == 0` 2-row implication; `tag == 1` 3-row
  contradiction) use exact integer cross-products with zero division, and trailing-data
  exhaustion is enforced on both files.

### 3. Arc-Pair Exclusion, Convex Hull Removal, and `Arcs::coarse()` (`check.cc` lines 50–255)

- **Exact geometric constants (`geom`).** On $B = 64$ ($R = 256$ discrete rays),
  $\text{norm}[j]$ runs monotonically CCW around $[0, 2\pi)$ as quarter turns of
  $(64^2 - i^2, 128 i)$. For each bin $k$,
  $\lambda(k, d) = \lfloor \min(H(n_d; \theta_k),
  H(n_d; \theta_{k+1})) \rfloor$ is a valid lower bound on $H(n_d; \theta)$ across bin
  $k$ because $n_d$ is an endpoint direction modulo $\pi/2$, so neither
  $\lvert n_d \cdot u \rvert$ nor $\lvert n_d \cdot v \rvert$ switches sign on
  $(\theta_k, \theta_{k+1})$, making $H(n_d; \theta)$ concave on
  $[\theta_k, \theta_{k+1}]$. Likewise
  $\text{mid}[k][j] = \lfloor (D/2) (\mu_k \cdot \text{norm}[k+j]) \rfloor$ matches the
  exact scaling of $\text{norm}[k+j]$ (including at the seam $k = 63, j = 1$ where
  $\text{norm}[64] = (0, 4096)$ has half the norm of `frame(64, 64)`), with strictly
  positive dot product ($\cos > 0.998$) ensuring exact floor division.
  `radiusMin[k] = lam[k][0] / 4096` lower-bounds the wall half-width on bin $k$.
- **Separation proof across all three cases.** Strictly disjoint closed squares $Q_j$
  (source, bin $l$, center $y$) and $Q_i$ (target, bin $k$, center $x$) admit a unit
  separating side normal $e$ of $Q_j$ or $Q_i$ with $e \cdot (x - y) > H_j(e) + H_i(e)$.
  Writing $e = \alpha n_0 + \beta n_1$ ($\alpha, \beta \ge 0$) in the turned bin wedge
  owning $e$:
  - When $l \ne k$, the other square’s support $G$ is exact-linear on the closed wedge
    $\operatorname{cone}(n_0, n_1)$ (even when $k$ and $l$ share an endpoint), so the
    two strict endpoint constraints $n_r \cdot x < T[d_r] + \lambda(k, d_r)$ (or
    $A[d_r] + \text{mid}[k][r]$) combine to
    $e \cdot (x - y) < (D/2)(e \cdot \mu) + G(e) \le D/2 + G(e)$, contradiction.
  - When $l = k$, the shared-bin constraint $C[k]$ combines to
    $e \cdot (x - y) < D(e \cdot \mu_k) \le D \le H_j(e) + H_i(e)$ (since every unit
    square contains an inscribed disk of radius $D/2$), contradiction.
- **Outward crossing enclosure and `Ban::remove`.** For every edge between a strictly
  forbidden vertex $a$ (`bad[a]`) and a surviving vertex $b$ (`!bad[b]`), the loop finds
  the exact minimum exit parameter $\tau^* = u/v = \min_{w > 0} z/(w + z) \in (0, 1)$
  using `__int128` cross-multiplication (or omits the crossing when $b$ itself lies on
  $\partial F$, so $[a, b) \subset F$ and $b$ already survives).
  `crossing` uses C++17 truncating division plus remainder-sign adjustments
  `off - (rem < 0)` and `off + (rem > 0)` to enclose the exact rational crossing in its
  integer floor/ceiling box inside $[0, U]^2$. Because
  $P \setminus F = \bigcup_e (P \cap H_e^+)$ has every vertex either in
  $\{v_i : \neg\text{bad}[i]\}$ or on $[E, b]$ for some crossing edge,
  $\operatorname{conv}(\text{tmp})$ is a valid convex outer enclosure (including 1-point
  and 2-point degenerate polygons, and `hull` cleanly collapses collinear point sets).
- **Redundant-plane filter `Arcs::coarse()`.** For $0 \le a < b < c < 256$ with
  $c - a < 64$, $\Delta = \det(n_a, n_c) > 0$ gives $n_b = \alpha n_a + \beta n_c$ with
  $\alpha = \det(n_b, n_c)/\Delta > 0$ and $\beta = \det(n_a, n_b)/\Delta > 0$. For any
  target bin $k$ outside $\{z \bmod 64 : a \le z < c\}$ (where $b$ is restored into
  `active[k]`), both endpoint supports of bin $k$ are linear on
  $\operatorname{cone}(n_a, n_c)$, so their minimum $f$ is concave and positively
  homogeneous:
  $\lambda(k, n_b) + 1 > f(n_b) \ge \alpha f(n_a) + \beta f(n_c) \ge \alpha \lambda(k, n_a) + \beta \lambda(k, n_c)$.
  Adding the tested condition $T_b - 1 \ge \alpha T_a + \beta T_c$ cancels the $\pm 1$
  exactly, proving
  $T_b + \lambda(k, n_b) > \alpha(T_a + \lambda(k, n_a)) + \beta(T_c + \lambda(k, n_c))$.
  Reverse deletion induction handles chained omissions, all eight target directions
  $E(k)$ are always retained, and `--plain` bypasses `coarse()` altogether with
  identical 273-class results.

### 4. Five-Chord Sweep, Line Branching, Memory Safety, and Integer Ranges (`check.cc` lines 275–619)

- **Chord depth and `cap5` sweep.** On a closed unit square of side $D$ and orientation
  $\theta$ ($w = c + s$), any horizontal or vertical line at distance
  $d < D(1 + w - w^2)/2$ cuts a closed chord of length $\ge D$. Six pairwise disjoint
  closed chords of length $\ge D$ cannot fit inside $(0, 6D)$ (positive gaps force total
  span $> 6D$). In `cap5`, our clean-room probe confirmed
  $\min_k \text{radiusMin}[k] = 500{,}000 > 492{,}066 = \max_k h[k]$, so every live tile
  satisfies $t.l[\text{axis}] \ge 7{,}934 > 0$ and $t.r[\text{axis}] \le 6{,}000{,}000$;
  thus `ev[z] = 2*l + 1` and `2*r` are always positive integers with no negative odd
  division truncation in `hi = ev[z+1]/2`, and end events strictly precede start events
  at ties (`2*r < 2*l + 1`). Any tile skipped by `t.l <= lo && t.r >= hi` includes all
  five active tiles, so every shaved tile is guaranteed distinct from the five.
- **First-exception line branching (`bandCut`, `search`).** For each live bin $k$,
  `bandCut` covers $\mathbb{R}$ by three overlapping closed intervals:
  $(-\infty, v - h[k] + 1]$ (`side = -1`), $[v - h[k] + 1, v + h[k] - 1]$ (`side = 0`),
  and $[v + h[k] - 1, +\infty)$ (`side = +1`). Any axis-aligned `crop` hits integer
  $a, b$ with zero remainder on the cut coordinate, so `side = 0` strictly enforces
  $t.l[\text{axis}] < v < t.r[\text{axis}]$. If a feasible packing existed at a line
  node, not all six tiles could satisfy $\lvert p - v \rvert < h[k]$, so some first tile
  in loop order must escape to `side = -1` or `+1` while all earlier tiles satisfy
  central. Before incrementing `full++`, lines 564–570 explicitly verify occupancy,
  pairwise distinctness, liveness, and strict containment $t.l < v < t.r$ for all six
  tiles. Every non-closing exit (`d >= 48`, `nodes >= stop`, `tar.axis < 0`, no-progress
  side) increments `failed` or `stalled` and forces exit code 1.
- **Integer overflow and reference safety.** Components satisfy
  $\lvert p_x \rvert, \lvert p_y \rvert \le 6 \times 10^6$,
  $\lvert n_x \rvert, \lvert n_y \rvert \le 8{,}064 < 8{,}192$,
  $\lvert \det \rvert \le 7.2 \times 10^{13}$,
  $\lvert n \cdot p \rvert \le 9.83 \times 10^{10}$, finite offsets
  $\lvert c \rvert \le 1.3 \times 10^{11}$, `INF` $= 2^{56} \approx 7.2 \times 10^{16}$
  (with `INF + lam < 7.3e16`), and all 128-bit products stay below
  $10^{24} \ll 2^{127}$. In `normal`, `reduce`, and `cap5`, `s.edit(i)` copy-on-writes
  into `s.storage[i]` without mutating parent-layer tiles, `nearBy[j]` excludes `j`, and
  `refresh()` runs after each bin loop completes.
  Zero UB or memory errors occurred across all 273 classes under strict fatal UBSan and
  8 key classes under ASan+UBSan.

## Full Local Replay Results

All runs executed offline on macOS Darwin 25.5.0 `arm64` (Apple clang 21.0.0, CPython
3.14.7). Complete per-mode receipts and 10-run parity hashes live in
`replay_receipts.json`.

| Mode | Command / Build | Wall (s) | CPU (s) | Classes | Terminals | Outcome and Cross-Platform Parity |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Optimized default | `verify.py --jobs 6` (`-O3 -ffp-contract=off -march=native`) | 72.613 | 394.172 (0.1095 CPU-h) | 273 | 127,123 | **FULL PASS**; 0 stalled, 0 failed; 2,112 initial polygons + `cover6.py` + 4 controls PASS; `compare.py` **273/273 exact match** vs Linux/GCC 13.3 |
| All planes (`--plain`) | `verify.py --plain --jobs 6` (`-DPLAIN`, bypasses `coarse()`) | 98.510 | 558.837 (0.1552 CPU-h) | 273 | 127,123 | **FULL PASS**; 0 stalled, 0 failed; `compare.py` **273/273 exact match** vs optimized and Linux/GCC 13.3 |
| Strict fatal UBSan | `clang++ -O2 -ffp-contract=off -fsanitize=undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer -Wall -Wextra` (6 workers) | 130.517 | 754.802 (0.2097 CPU-h) | 273 | 127,123 | **FULL PASS**; **0 UBSan trips**, **0 stderr**, 1 benign `-Wunknown-pragmas`; **273/273 exact match** vs Linux/GCC 13.3 |
| Built-in audit & tests | `audit.py` + `tests/run_tests.py` | 432.0 | — | — | — | **PASS**: 16,384 supports, 128 midpoints, 64 chord depths; 8/8 stored CSVs match; 2,989 random packings (786,618 tile checks, 0 violations); 4/5 planted errors + 64/64 exact chord tightness checks (27,065 angles) |

**Cross-platform canonical parity (10/10 full 273-class runs).** Stripping the three
resource-dependent columns (`search_seconds`, `root_seconds`, `peak_kib`) yields the
identical canonical JSON SHA-256 digest
`c37ae67cb857692c084f13b7f3a360f28376d55e4708e061774e320cf52f7407` across all 10 full
273-class runs: all 7 upstream full runs (`evidence/reference/classes.csv` on Linux GCC
13.3 plus 6 full tables in `evidence/other-runs/` spanning Clang 18.1, GCC 13.3
`--plain`, GCC 13.3 UBSan, and GCC 14.2 with 4 and 6 workers) and all 3 local macOS
`arm64` Apple clang 21.0.0 runs (optimized, `--plain`, and strict fatal UBSan).
Across every run, aggregate totals match identically: **19,820 nodes**, **17,067 line
branchings**, **694 coordinate splits**, **90,342 nonempty side branches**, **127,123
end states** (17,067 central 6-chord closures + 62,718 empty tiles + 11,524 `cap5`
sweeps + 35,814 immediately empty side cuts + 0 empty central + 0 empty bisections),
**max depth 18**, **1,506,230 source propagations**, **0 stalled**, **0 failed**.

## Independent Controls and Negative Mutants

Alongside the package’s built-in `controls.cc` (4/4 pass), `audit.py`, and
`tests/run_tests.py`, we ran **16 independent reviewer controls and negative mutants**
(complete machine receipts in `mutants_receipt.json`). Every control and mutant passed:

| Control | Target | Mutation / Test | Expected | Observed outcome |
| --- | --- | --- | --- | --- |
| `R-C1` | Host clang 21 + UBSan | Live signed-overflow probe compiled with exact UBSan flags | Nonzero exit + sanitizer diagnostic | `rc = -6`, `runtime error: signed integer overflow` |
| `R-C2` | `check.cc` (ASan + UBSan) | Run 8 key classes (`7, 10, 14, 51, 68, 78, 93, 228`) with `-fsanitize=address,undefined` | 0 trips + exact node/terminal parity | 8/8 PASS in 81.653 s, 0 ASan/UBSan trips, exact parity |
| `R-M1a` | `start.py` | Perturb bin-0 tile-0 outer polygon vertex in `initial-64` by `+50000` (digest re-signed) | Rejected | `rc = 1`, `ValueError: polygon containment` |
| `R-M1b` | `start.py` | Corrupt `cert-64` tag-0 Farkas constraint index (digest re-signed) | Rejected | `rc = 1`, `ValueError: invalid implication` |
| `R-M2a` | `cover6.py` | Drop central mark 16 at $(3, 103/40)$ | Rejected (`NOT PROVED`) | `rc = 1`, `CLOSED COVER AT SIDE 6 NOT PROVED` |
| `R-M2b` | `cover6.py` | Enlarge container side to $601/100$ | Rejected (`NOT PROVED`) | `rc = 1`, `CLOSED COVER AT SIDE 601/100 NOT PROVED` |
| `R-M2c` | `check.cc` | Perturb mark 0 $x$-coordinate by $+1$ in `initial-64` | Throws `runtime_error("mark")` | `rc = -6`, `std::runtime_error: mark` |
| `R-M3` | `check.cc` (full search) | Run full `search(0)` on a feasible 25-square mask ($5 \times 5$ packing in $(0, 6)^2$) | Must not close (`INCOMPLETE`, `rc = 1`) | `rc = 1`, `INCOMPLETE popcount=25 nodes=500 failed=228 stalled=45` |
| `R-M4` | `check.cc` | Relax 6-chord contradiction to 7-chord (as on side $> 6$) on class 68 | Fails to close (`INCOMPLETE`, `rc = 1`) | `rc = 1`, `INCOMPLETE` |
| `R-M5a` | `controls.cc` + `check.cc` | Inflate arc-pair midpoint support `mid[k][j]` by $+2.5 \times 10^9$ | Rejected by 25-square feasible control | `rc = -6`, `std::runtime_error: feasible packing rejected` |
| `R-M5b` | `random_packings.cc` + `check.cc` | Inflate cross-bin arc-pair support `lam[k][d]` by $+5 \times 10^8$ | Rejected on rotated feasible packings | `rc = 1`, `FAIL 5189 violations` |
| `R-M6` | `compare.py` | Increment class 228 `terminals` by $+1$ in `classes.csv` | Rejected (`rc = 1`, names `[228]`) | `rc = 1`, `Cases with different non-resource fields [228]` |
| `R-M7` | `verify.py` | Flip 1 bit in `data/initial-64` | Rejected (`input digest mismatch`) | `rc = 1`, `RuntimeError: input digest mismatch initial-64` |
| `R-M8a` | `check.cc` (`cap5`) | Reverse start/end tie order in `cap5` sweep | Rejected by `controls.cc` | `rc = -6`, `std::runtime_error: positive chord control` |
| `R-M8b` | `check.cc` (`bandCut`) | Remove 1-unit strict inset in `bandCut` (`a = v - h[k], b = v + h[k]`) | Throws `runtime_error("invalid band")` | `rc = -6`, `std::runtime_error: invalid band` |
| `R-M8c` | `check.cc` (accounting) | Omit `full++` after central band closure | Throws `runtime_error("unbalanced proof tree")` | `rc = -6`, `std::runtime_error: unbalanced proof tree` |

## Findings

No blocking or major defects were found.
Three non-blocking notes are recorded:

- **F1 (note, provenance / AI disclosure):** `README.md` (line 83) and `SOURCES.md`
  (line 3) state *“GPT-6.3 Astra did the work”*, whereas git commit
  `a51d037df0225d20bf66aacc366a699c66cc72d4` carries the trailers
  `Co-Authored-By: Claude Opus 5.5` and a `Claude-Session` URL. Both AI systems are
  distinct from this reviewer (Gemini); the discrepancy is purely administrative.
- **F2 (note, compiler warning):** Compiling `check.cc` under Apple clang 21.0.0 with
  `-Wall -Wextra` emits one benign `-Wunknown-pragmas` warning on line 227
  (`#pragma GCC ivdep`) and zero other warnings.
  Zero soundness or runtime impact; 0 UBSan trips, 0 ASan trips.
- **F3 (note, macOS memory reporting):** `check.cc` line 612 guards
  `getrusage(RUSAGE_SELF)` under `#if defined(__linux__)`, so `peak_kib` prints `0` on
  macOS `arm64`. `compare.py` intentionally ignores `search_seconds`, `root_seconds`,
  and `peak_kib`.

## Rubric and Policy Assessment

Applying `epistemics.md` and `packing/devtools/check_results.py` literally:

1. **Rung earned by `T-382` ($s(31) = 6$, optimality, `S5`, crediting `wlo2`): `V3/C3`
   (`shared-components`, `third_party_replayed: true`), closing open case `n = 31`.**
   - Under `epistemics.md`, `V3/C3` requires full-coverage, exact-algebraic
     confirming-origin evidence with a retained receipt, replay command, passing replay
     status, and retained control path.
   - Joost de Winter’s `s31_chords_dec20` removes both blockers recorded in `#1132`
     (bringing complete UBSan verification from ~230 CPU-hours to 0.21 CPU-hours and
     fast verification to 0.11 CPU-hours, while removing all dependency on unlicensed
     `Mira-Cult/math` under a clean MIT licence).
     Every step from $L < 6$ to the exhaustion of all 273 mirror orbits — including
     `cover6.py`, exact Farkas verification of all 2,112 starting polygons in
     `start.py`, and all 273 classes in `check.cc` across optimized, `--plain`, and
     strict fatal UBSan modes — has now been audited line by line and replayed locally
     with 10/10 cross-platform canonical table parity and 16/16 passing controls.
   - Because `s31_chords_dec20` executes `wlo2`’s `cover6.py` and reads `initial-64`,
     `cert-64`, and `classes.csv` (and `SOURCES.md` discloses that the code was written
     after reading `wlo2`’s repository), its `relationship_to_generator` on `T-382` is
     **`shared-components`** (`re-implemented, sharing named components`: `cover6.py`,
     `initial-64`, `cert-64`, `classes.csv`).
   - **Frontier impact (`n = 31`):** Promoting `T-382` to `V3/C3` raises the verified
     lower bound at $n = 31$ from `11956481/2000000 = 5.9782405` (`T-379`, gap
     $43519/2000000 = 0.0217595$) to $6$, meeting the trivial $6 \times 6$ grid upper
     bound (`E-basic-grid-upper`), closing open case $n = 31$ as proved optimal at
     $s(31) = 6$, and settling the $k = 6$ case of $s(k^2 - 5) = k$.
   - **Path to `V4/C4`:** Both blind Stage 4 adversarial AI reviews on `T-382`
     (2026-12-06 on `#1132` and this 2026-12-20 review on `#1355`) were performed by the
     same AI family (Gemini).
     Reaching `V4/C4` requires one additional adversarial AI review by a distinct
     reviewer family plus a retained human oversight record checking `trust-boundary`,
     `certificate-meaning`, and `ai-findings`.

2. **Recommended registration structure (matching the `T-180` + `T-456` pattern):**
   - **Promote `T-382` from `V0/C1` to `V3/C3` (`S5`, keeping `wlo2`’s theorem
     priority)** by attaching:
     - `E-de-winter-1355-s31-replay` (`origin: replayed-here`,
       `performed_by: repository`, `claim: exact-value`, `method: exact-algebraic`,
       `relationship_to_generator: shared-components`,
       `shared_components: ["cover6.py", "initial-64", "cert-64", "classes.csv"]`,
       `coverage: full`, pointing to the OR-18 receipt packet with `SUMMARY.json`,
       `custody.json`, `replay_receipts.json`, and `mutants_receipt.json`).
     - `E-de-winter-1355-s31-third-party-replay` (`origin: independently-external`,
       `performed_by: independent-external`, `claim: exact-value`,
       `method: exact-algebraic`, `relationship_to_generator: shared-components`,
       `shared_components: ["cover6.py", "initial-64", "cert-64", "classes.csv"]`,
       `coverage: full`), setting `third_party_replayed: true` and crediting Joost de
       Winter’s Linux GCC 13.3 / Clang 18.1 / GCC 14.2 replays alongside `wlo2`’s
       theorem.
     - Retain both the 2026-12-06 review and this 2026-12-20 review in `T-382`’s
       `reviews:` list, and update `packing/frontier/n-031.md` to `status: proved` with
       verified lower bound `6`.
   - **Register companion `T-459` (`kind: audit`, `V3/C3`, `S3`, crediting Joost de
     Winter, MIT licence)** paralleling `T-455` and `T-456`: records Joost de Winter’s
     short chord-branching + fresh arc-pair alternative verification package
     (`s31_chords_dec20`: 619-line C++17 `check.cc` + 145-line `start.py`, closing all
     273 classes in 127,123 end states, 0.11 CPU-h optimized / 0.16 CPU-h `--plain` /
     0.21 CPU-h strict fatal UBSan, zero unlicensed dependencies, 10/10 cross-platform
     canonical parity) without disturbing `wlo2`’s priority on `T-382`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
