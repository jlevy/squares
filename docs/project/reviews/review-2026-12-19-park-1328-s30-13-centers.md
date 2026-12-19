# David Park’s Necessary Boundary Condition for $s(30) < 6$ (#1328): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1328](https://github.com/jlevy/squares/issues/1328) (“s(30) below six would require at
least 13 centers near a wall — request for independent review”, filed
2026-12-18T23:35:09Z by David William Park, `@davidpark7500-code`; 0 comments when read;
structural necessary-condition review request claiming no new numerical bound on
$s(30)$).

| Pinned object | Identity |
| --- | --- |
| Repository | [davidpark7500-code/frontier-square-packing@2dea559cbaa7](https://github.com/davidpark7500-code/frontier-square-packing/blob/2dea559cbaa76d16ba3336eeaac6ba12b91429b7/s30/13-centers/Boundary-check.zip), commit `2dea559cbaa76d16ba3336eeaac6ba12b91429b7`, root tree `778507ffbeb491960460a81db68d2843e881e2e2`, authored 2026-12-18T23:33:52Z |
| Licence | MIT (`LICENSE` SHA-256 `c66076021da9de5a77c8281521394b3c9f2ccbee644da7c711b012ff2dc6a842`, `Copyright (c) 2026 David Park`; see F2 on internal private-review labels and co-author attribution) |
| Archive `Boundary-check.zip` | Git blob `e960a9c2565e0483ce333bb16d86a3246a7f2bfc` (414,868 bytes), SHA-256 `e0fa272d83d1dd25c5c4410e825ca2b09dad152afe97a9f8fbc91f5e0c5f0b67` (exact match with issue #1328); internal `SHA256SUMS` covers all 10 other files (10/10 OK) |
| Key file digests | `boxes.cpp` (`77652f15c93ca3133e8612bdc6087128ada6827e7f32babda827b2d1b05a53aa`), `enumerate.cpp` (`eaf5ad913abd3bc5aebf36a2bec6a08e97d4144a890b83bf668461d8127ab9ad`), `verify.py` (`5be97d89355933d0cab124182e8c794154a59164411936e5bdf7f779dfd4af9a`), `cases.csv` (`f55678f21427aeb7bddcb7a20f384896171cdcba81a6fe4bfecb4d9ed4d37acb`), `controls.cpp` (`65103fe65aab2698d65f31734ff4c9833e73bcb00f88ee7eaa4010f2bd9732a9`), `Boundary-check.pdf` (`223b866850373dae901913afa7a08526773ae638397ee0ddd0fec90235001eaf`) |

**Reviewed at:** `main` commit `b9c1073717ae2587b02acd450272ea1a2fff9ba9`.

**Reviewer:** Gemini / Antigravity, run as blind Stage 4 review Lane J. The issue states
that David William Park proposed the condition, Joost de Winter independently checked
the exclusions and supplied the reconstructed archive, and both efforts used AI
assistance (ChatGPT/Codex).
This reviewer belongs to a distinct model family.
No file in `squares` was modified; custody digests, receipts, and clean-room scripts
were written outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: `V3/C3` for the proposed structural necessary condition (no new numerical
bound on $s(30)$ is claimed or recorded).
No mathematical, interval-rounding, or soundness defect was found in the reduction, the
wall bound, the continuous-angle separation test, or the verifier.**

- **Mathematical reduction and wall inequality verified line by line.** Every step of
  `Boundary-check.pdf` (Sections 1–9) holds: concentric placement in $[0, 6]^2$ plus
  outward center dilation and generic perturbation (Section 1), the 18-deep-center /
  19-subset elimination argument (Section 2), the $\ell_1$ column-sum norm wall
  inequality $(U - \frac{1}{2})^2 + (V - \frac{1}{2})^2 \ge \frac{1}{4}$ (Section 3),
  its peripheral-corner, 6-strip, and four-corner applications (Sections 4–5), and the
  continuous-angle separating-axis lower bounds (Sections 6–7). Exact `Fraction` checks
  confirmed every geometric constant and Burnside orbit count ($60{,}645$ $D_4$ orbits
  summing to $\binom{25}{18} = 480{,}700$).
- **All 5,137,712 lookup-table entries and 100,000 continuous contacts passed clean-room
  outward-rounding checks.** Dumping `ff[i][j][h]` from `boxes.cpp` across all 7 unique
  ray grids (`40, 80, 120, 160, 161, 202, 243`) and comparing against independent
  50-digit `Decimal` evaluations of the exact continuous infima (4,911,385 tight Decimal
  checks) yielded **0 inward-rounding violations** (every table entry $\le$ the true
  continuous lower bound, minimum margin `0.000000` ticks).
  All 100,000 random and arc-boundary continuous Minkowski contacts across profiles
  `40, 80, 161, 243` passed `cons()` without losing a point.
- **Full 26,680/26,680 local replay closed on unmodified `boxes.cpp`.** Under Apple
  Clang 21.0.0 (`-std=c++17 -O3 -UNDEBUG -march=native`), all **831/831** non-`K=4`
  cases (profiles `80, 85, 120, 161, 202`, including all 40 cases of Exclusion B, all 7
  cases of Exclusion C, and 784 cases of Exclusion A) closed with `flag = 0` and **100%
  exact node-for-node match** (`4,741,433 / 4,741,433` nodes; `428.14 s` wall on 3
  cores, `1214.84 s` user CPU). Unmodified `verify.py --section B --native` (`40 cases`,
  `468,200 nodes`, `179.6 s`) and `verify.py --section C --native` (`7 cases`,
  `255,591 nodes`, `140.2 s`) both exited `COMPLETE` verbatim.
  All **25,849/25,849** `K=4` (`profile = 40`) cases closed on unmodified `boxes.cpp`:
  25,848 closed at `-DK=4 -DGRID=0` (`6,600,918` nodes, `334.37 s` on 1 core), and the
  single case (`24862271`) that hit the `K = 4` 80-tick leaf cutoff under `libc++`
  closed cleanly at `-DK=8 -DGRID=0` in `223` nodes.
- **Zero warnings, clean UBSan replays, clean-room spot-checks, and 8/8 negative/mutant
  controls passed.** Compiling with `-Wall -Wextra -O2 -fsanitize=undefined` produced 0
  warnings on all source files.
  `controls.sh` passed all 8 profiles (`188,180` rational contacts each, tangent
  $4 \times 4$ array, strict overlap) under UBSan.
  Replaying `enumerate.cpp` (all $2^{25}$ masks) and 39 cases across all 6 active
  profiles (including all 7 of Section C) under UBSan produced 0 sanitizer diagnostics.
  A clean-room pure-Python reimplementation agreed on 2,025/2,025 disk-exclusion orbits
  and independently closed 15 Exclusion A masks while leaving Pattern P open.
  All 8 negative/mutant controls (`M1`–`M5d`) behaved as required.
- **Non-blocking portability finding (F1).** Unmodified `verify.py --native` aborts on
  macOS (`libc++`) during `profile = 40` (`K = 4`). Beyond the node-count drift noted in
  `README.md`, missing a tie-breaker in `std::sort` in `makeedges()` (`boxes.cpp:265`)
  triggers both bucket-cap overflows (`flag = 2`, e.g., `24983415`: `11,373` vs Linux
  `10,947`) and **one `flag = 1` unresolved 80-tick leaf** (`24862271`: `1,938` nodes on
  `libc++` vs `3,571` closed on `libstdc++`). A 1-line deterministic tie-breaker fixes
  cross-library reproducibility completely.

## Claim and Verification Summary

| Component | Scope | Status | Verification result |
| --- | --- | --- | --- |
| **Proposition (necessary condition)** | 30 unit squares in side $L < 6 \implies \ge 13$ centers within distance $< 497/400$ of a wall | **`V3/C3`** (structural condition; no numerical bound on $s(30)$) | Reduction, wall bound (1), symmetry, and all 3 computational exclusions audited and replayed locally with 0 soundness gaps |
| **Enumeration & disk filter (`enumerate.cpp`)** | $\binom{25}{18} = 480{,}700$ subsets, $60{,}645$ $D_4$ orbits, $34{,}011$ disk-excluded, $26{,}634$ surviving (incl. Pattern P `29028027`) | Verified locally (UBSan + clean-room) | Exact Burnside formula confirms $60{,}645$ orbits; `enumerate.cpp` passes UBSan (`1.79 s`); clean-room Python agrees on `2,025/2,025` sampled orbits (`0` disagreements) |
| **Exclusion A (deep occupancy)** | 26,633 non-P canonical 18-cell masks (`25,849` at `K=4`, `784` at `K != 4`) | **`V3/C3`** (unmodified `boxes.cpp`) | `784/784` non-`K=4` match `cases.csv` node-for-node; `25,848/25,849` `K=4` close at `K=4` (`flag = 0`), remaining 1 (`24862271`) closes at `K=8` in `223` nodes (`flag = 0`); 15 masks independently closed in pure Python |
| **Exclusion B (side strips)** | 40 triples of 6 strip intervals $\times \{P, P^T\}$ (`24` at `85`, `16` at `120`) | **`V3/C3`** (verbatim `verify.py`) | `verify.py --section B --native` passes verbatim (`40/40` closed, exact `468,200` nodes, `179.6 s` wall on 1 core) |
| **Exclusion C (four corners)** | 7 intervals partitioning $u_0 \in [0, 7030]$ (`1` at `80`, `6` at `161`) | **`V3/C3`** (verbatim `verify.py` + full UBSan) | `verify.py --section C --native` passes verbatim (`7/7` closed, exact `255,591` nodes, `140.2 s` wall on 1 core); all 7 also closed cleanly under UBSan |

## Mathematical Audit

Every step of the argument in `Boundary-check.pdf` was checked from first principles:

1. **Concentric placement, dilation, and generic perturbation (Section 1).** Placing a
   hypothetical packing in $[0, L]^2$ ($L < 6$) concentrically inside $[0, 6]^2$ adds
   $(6 - L)/2 > 0$ to every wall distance.
   Dilating all 30 centers outward from $(3, 3)$ by $\lambda = 1 + \varepsilon > 1$
   while keeping tile orientations fixed scales every pairwise separating projection
   $\lvert (c_i - c_j) \cdot n \rvert \ge 1$ by $\lambda > 1$, making all pairwise
   separations strictly positive.
   For sufficiently small $\varepsilon > 0$, all 30 squares stay strictly inside
   $(0, 6)^2$ and the assumed $\ge 18$ deep centers stay strictly inside
   $(497/400, 6 - 497/400)^2$ (side
   $6 - 2 \cdot \frac{497}{400} = \frac{703}{200} = 3.515$). A sufficiently small
   generic perturbation then moves all 30 centers off the finite union of grid and strip
   subdivision lines while preserving strict separation, wall containment, and deep
   membership. Each of the 25 deep cells has side $703/1000 = 0.703$ and diagonal squared
   $2 \cdot (703/1000)^2 = 494{,}209/500{,}000 < 1$, so each cell contains at most one
   center. *Remark on $L = 6$:* Because every computational exclusion in `enumerate.cpp`
   and `boxes.cpp` uses closed intervals permitting contact (`>=`, `<=`), assigning
   boundary centers to a containing closed cell/interval shows the same 13-center
   condition holds even at $L = 6$ without dilation.
   The author’s $L < 6$ dilation step is sound and avoids boundary-assignment
   bookkeeping.

2. **Elimination of $\ge 19$ deep centers (Section 2).** Pattern P (`29028027`, bits
   `11011 10101 11011 10101 11011`) is invariant under horizontal and vertical
   reflection, so its $D_4$ orbit has size 2 ($\{P, P^T\}$), and all four corner cells
   $(0, 0), (4, 0), (0, 4), (4, 4)$ are occupied in both.
   If $\ge 19$ deep centers existed, deleting each of 19 occupied cells in turn would
   yield 19 distinct feasible 18-cell patterns, contradicting Exclusion A (which permits
   only 2). Thus exactly 18 centers are deep and exactly 12 lie outside
   $(1.2425, 4.7575)^2$.

3. **Wall bound for one rotated square (Section 3, Equation (1)).** For a unit square
   with rotation matrix $R$ and column-sum norm
   $a = \lVert R \rVert_1 = \lvert\cos\theta\rvert + \lvert\sin\theta\rvert = 1 + 2p \in [1, \sqrt{2}]$,
   the wall support radius is $a/2 = \frac{1}{2} + p$. For any unit separating normal
   $n$ with $c = \lvert n_x \rvert$, $s = \lvert n_y \rvert$, and
   $b = \lVert R^T n \rVert_1$, submultiplicativity on $n = R(R^T n)$ gives
   $c + s = \lVert n \rVert_1 \le ab$, so
   $$b + 2p(c + s) \ge \left(\frac{1}{a} + a - 1\right)(c + s) = \left(1 + \frac{(a - 1)^2}{a}\right)(c + s) \ge c + s.$$
   Since any second unit square has support radius
   $\frac{1}{2}\lVert R_2^T n \rVert_1 \ge \frac{1}{2}\lVert n \rVert_2 = \frac{1}{2}$,
   absolute coordinate differences bounded by $U - p$ and $V - p$ imply
   $2(U - p)c + 2(V - p)s \ge b + 1$, hence
   $(U - \frac{1}{2})c + (V - \frac{1}{2})s \ge \frac{1}{2} > 0$. Squaring and applying
   Cauchy–Schwarz with $c^2 + s^2 = 1$ gives
   $$(U - \tfrac{1}{2})^2 + (V - \tfrac{1}{2})^2 \ge \tfrac{1}{4}$$ unconditionally
   (even without assuming $U, V \ge \frac{1}{2}$, though both hold in every
   application).

4. **Peripheral corners, side strips, and symmetry reductions (Sections 4–5).**
   - *At most 1 center per peripheral corner:* Choosing the tile with smaller $p$ bounds
     both coordinate differences by $\frac{497}{400} - \frac{1}{2} - p = 0.7425 - p$,
     contradicting (1) since $2 \cdot (97/400)^2 = 9{,}409/80{,}000 < \frac{1}{4}$.
   - *At most 2 centers per side strip (Exclusion B):* Any of the four side strips maps
     via $D_4$ to the left strip alongside either $P$ or $P^T$ (reflections preserve
     both; $90^\circ$ rotation/transpose swaps $P \leftrightarrow P^T$). Each of the 6
     strip subintervals (five of width $5858$ ticks, one of $5860$ ticks; sum $35150$)
     has squared diagonal at most
     $7425^2 + 5860^2 = 89{,}470{,}225 < 100{,}000{,}000 = U^2$, holding at most one
     center. Thus $\ge 3$ centers in any strip must occupy one of $2 \binom{6}{3} = 40$
     triples. For each arc $I_k$, the concave wall support radius
     $R(\cos\alpha + \sin\alpha)$ is minimized at an endpoint, and `comp(z.a, z.b, 1)`
     rounds down, relaxing `a.b[k].h[2] = T - shift` outward.
     (The Section 5 remark that 5 equal intervals of width $7030$ also suffice checks
     out via exact fractions: $1.4144^2 > 2$ and
     $0.2425^2 + (0.703 + 0.2072 - 0.5)^2 = 22{,}707{,}029/10^8 < \frac{1}{4}$.)
   - *Four corners (Exclusion C):* With 12 outer centers, $\le 2$ per strip, and $\le 1$
     per corner, all 4 peripheral corners must be occupied.
     Pairing each corner tile (using its own $p$) with its adjacent deep corner occupant
     at inward offsets $(u_k, v_k) \in [0, 7030]^2$ yields
     $(u_k + 2425)^2 + (v_k + 2425)^2 \ge 5000^2$ for $k \in \{0, 1, 2, 3\}$.
     Transposing selects $P$; horizontal and vertical reflections preserve $P$ and act
     transitively on the four corners, so assuming $u_0 + v_0 \le u_k + v_k$
     ($k = 1, 2, 3$, ties allowed, no $u_0 \le v_0$ ordering imposed) is exact.
     The 7 intervals `[0, 250, 500, 750, 1000, 1800, 2800, 7030]` partition $[0, 7030]$
     completely.

5. **Continuous-angle separation bounds (Sections 6–7).** For a first-quadrant normal
   $(\cos\alpha, \sin\alpha)$ with $\alpha \in I_k \subseteq [0, \pi/2]$ and second tile
   angle $\beta \in I_l \subseteq [0, \pi/2]$:
   - When $k = l$, $\cos(\alpha - \beta) + \lvert\sin(\alpha - \beta)\rvert \ge 1$, so
     $x \ge G_{I_k}(2R, Y) = \inf_{\alpha \in I_k} (2R - Y\sin\alpha)/\cos\alpha$.
   - When $k \ne l$, $\sigma = \operatorname{sgn}(k - l)$ is constant on
     $I_k \times I_l$, and
     $h_2(\alpha, \beta) = R(\cos(\alpha - \beta) + \sigma\sin(\alpha - \beta))$
     satisfies $\partial_\beta^2 h_2 = -h_2 \le -R < 0$, so $h_2$ is strictly concave in
     $\beta$ and minimized at an endpoint $\beta^* \in \partial I_l$ (including adjacent
     arcs). Rounding $p_x(\beta^*)$ and $p_y(\beta^*)$ down to ticks via `comp` only
     lowers the RHS because $\cos\alpha, \sin\alpha \ge 0$.
   - For $G_I(r, Y)$, $g'(\alpha) = (r\sin\alpha - Y)/\cos^2\alpha$ changes sign once at
     $r\sin\alpha = Y$; the vertical ray $(0, 10000)$ returns `-INF` whenever $y \ge r$
     (preserving contact at $y = r$) and is never reached for $y < r$.

## Code and Rounding Audit

`enumerate.cpp` (88 lines), `boxes.cpp` (359 lines), `controls.cpp` (54 lines), and
`verify.py` (150 lines) were read line by line:

- **Integer arithmetic and overflow bounds.** `root(ll n)` corrects `std::sqrt` with
  integer squaring loops to return exact $\lfloor \sqrt{n} \rfloor$. All intermediate
  products stay well inside type bounds: in `endreq`, `sq(r) * (sq(v.a) + sq(v.b))` is
  at most $2 \times 10^{16} \ll 2^{63} - 1$ and
  $\lvert v.b \cdot y \rvert \le 2.21 \times 10^8 \ll 2^{31} - 1$; in `greq`,
  `sq(y) * (sq(l.a) + sq(l.b))` is at most $4.9 \times 10^{16} \ll 2^{63} - 1$; in
  `comp`, `sq(z)` is at most $10^{16}$. Exact mathematical floor division is used for
  both positive and negative numerators in `endreq`, and `comp` returns `-w - 1` for
  negative `z` (at most 1 extra tick downward, strictly relaxing).
- **Four-quadrant SAT reduction in `cons()` (`boxes.cpp:124–141`).** Because `rays[]` is
  asserted symmetric across $\pi/4$ (`rays[i].a == rays[L - i].b`), arc $K - 1 - k$ is
  exactly $\frac{\pi}{2} - I_k$. For `r = 0`, `p = min(look(f, u), look(g, w))` covers
  Quadrants I and IV ($n_x \ge 0$) and `q = min(look(f, w), look(g, u))` covers
  Quadrants III and II ($n_x \le 0$). For `r = 1`, rotating the plane clockwise by
  $90^\circ$ ($(X, Y) \mapsto (Y, -X)$) fixes both squares’ arcs modulo $\pi/2$ and maps
  $(+X, +Y, -X, -Y) \mapsto (+Y, -X, -Y, +X)$, matching `u = ind(v[2])` and
  `w = ind(v[0])` identically.
  `ind(x)` rounds coordinate upper bounds up to multiples of `STEP = 10` (clamping below
  `-15000` to `0` and above `+15000` to `-INF`), which only relaxes `ff` because
  $G_I(r, Y)$ is non-increasing in $Y$.
- **Hull short-circuiting (`boxes.cpp:166–189`) and `corners()` (`boxes.cpp:200–224`).**
  In `paircheck()` for `K != 4`, skipping off-diagonal pairs `(k, l)` only when both
  `s[k] == A.b[k]` and `t[l] == B.b[l]` is bit-identical to the full loop because
  `cons()` only shrinks boxes.
  In `corners()`, every index and sign across all four corners `k = 0..3`, the
  downward-rounded square-root bounds `root(sq(R) - sq(...)) - G`, and the two-way
  propagation of $u_0 + v_0 \le u_k + v_k$ were verified against exact box inequalities.
- **Branching completeness (`boxes.cpp:272–313`).** Every split divides a box into two
  closed overlapping halves $(-\infty, \text{sv}]$ and $[\text{sv}, +\infty)$ and
  returns `0` only if both children return `0`. Finite propagation iteration caps (`30`
  for `K = 4`, `300` for `K != 4`) only stop contraction early and cannot cause a false
  exclusion. Array bounds (`State::a[21]`, `edges[240]` for $\binom{21}{2} = 210$,
  `adj[21]`, `wt[25]`, `K <= 24`) have comfortable headroom.

## Clean-Room Verification, UBSan, and Negative Controls

1. **Full `ff` lookup-table audit (5,137,712 entries).** Every entry of `ff[i][j][h]`
   across all 7 distinct ray grids (`40, 80, 120, 160, 161, 202, 243`) and every strip
   wall shift was compared against an independent 50-digit `Decimal` evaluation of the
   exact continuous infimum:

| Profile | `ff` entries | Tight 50-digit Decimal checks | Inward violations | Strip shift violations |
| --- | --- | --- | --- | --- |
| `40` | 48,016 | 44,251 | 0 | 0 |
| `80` / `85` | 192,064 | 181,529 | 0 | 0 |
| `120` | 432,144 | 398,289 | 0 | 0 |
| `160` | 768,256 | 709,337 | 0 | 0 |
| `161` | 768,256 | 744,327 | 0 | 0 |
| `202` | 1,200,400 | 1,163,771 | 0 | 0 |
| `243` | 1,728,576 | 1,669,881 | 0 | 0 |
| **Total** | **5,137,712** | **4,911,385** | **0** | **0** |

2. **Continuous Minkowski-contact stress test.** 100,000 exact continuous boundary
   contacts (25,000 each on profiles `40, 80, 161, 243`, combining arbitrary
   non-rational angles and arc-boundary angles) passed `cons()` in both argument orders
   with `0` failures.

3. **Compiler warnings and UBSan.** Apple Clang 21.0.0 (`-std=c++17 -Wall -Wextra -O2
   -fsanitize=undefined -fno-sanitize-recover=all`) emitted **0 warnings** on
   `enumerate.cpp`, `boxes.cpp` (`K = 4` and `K = 16`), and `controls.cpp`. `sh
   controls.sh` passed all 8 profiles (`188,180` rational contacts each, tangent
   $4\times 4$ array, strict overlap) in `16 s`. Under UBSan, `enumerate.cpp` ran all
   $2^{25}$ masks (`1.79 s`), and 39 cases across all 6 active profiles
   (`40, 80, 85, 120, 161, 202`, including all 7 cases of Section C and 10 cases of
   Section B) closed cleanly with 0 sanitizer errors.

4. **Clean-room Python spot-check.** An independent pure-Python implementation agreed
   with `enumerate.cpp` on 1,025/1,025 sampled surviving orbits and 1,000/1,000 sampled
   excluded orbits (`0` disagreements), and an independent pure-Python angular
   branch-and-bound solver closed 15/15 sampled Exclusion A masks while refusing to
   close Pattern P (`29028027`).

5. **Negative and mutant controls (`M1`–`M5d`, 8/8 passed):**
   - `M1`: Pattern P (`29028027`) on unmodified `boxes.cpp` (`K = 8`): not excluded
     (`flag = 2`, cap `20,001`).
   - `M2`: Enlarging cell width `D = 7030 -> 10000` (trivially feasible $5 \times 5$
     unit grid) on mask `1568703` (1-node exclusion at `D = 7030`): unresolved leaf
     (`flag = 1`, `260` nodes).
   - `M3`: Relaxing corner offset `G = 2425 -> 5000` (vacuous corner bound) on Section C
     case `-1`: not excluded (`flag = 2`, cap `20,001`).
   - `M4`: Relaxing strip width `T = 7425 -> 20000` on Section B triple `7`: not
     excluded (`flag = 2`, cap `20,001`).
   - `M5a–M5d`: Dropping a row, duplicating a row, substituting a non-$D_4$-equivalent
     `run_mask`, or perturbing a node count by `+2` in `cases.csv` caused `verify.py` to
     abort with non-zero exit code in all four cases.

## Full Local Replay Results

Replayed on macOS arm64 (Apple M1 Pro, Apple Clang 21.0.0, `-std=c++17 -O3 -UNDEBUG
-march=native`, $\le 4$ cores):

| Profile | Section(s) | Cases | Expected nodes (`cases.csv`) | Local nodes | Exact node match | Closure (`flag = 0`) |
| --- | --- | --- | --- | --- | --- | --- |
| `40` (`K=4`) | A | 25,849 | 6,656,617 | 6,600,918 (+223 at `K=8`) | 11,077 / 25,849 (`libc++` sort; see F1) | 25,848 at `K=4` + 1 (`24862271`) at `K=8` = **25,849 / 25,849** |
| `80` (`K=8`) | A, C | 716 | 2,451,884 | 2,451,884 | **716 / 716 (100%)** | **716 / 716** |
| `85` (`K=8, G=5`) | B | 24 | 119,044 | 119,044 | **24 / 24 (100%)** | **24 / 24** |
| `120` (`K=12`) | A, B | 53 | 690,289 | 690,289 | **53 / 53 (100%)** | **53 / 53** |
| `161` (`K=16, G=1`) | A, C | 34 | 1,077,380 | 1,077,380 | **34 / 34 (100%)** | **34 / 34** |
| `202` (`K=20, G=2`) | A | 4 | 402,836 | 402,836 | **4 / 4 (100%)** | **4 / 4** |
| **Total** | **A + B + C** | **26,680** | **11,398,050** | **11,342,574** | **100% on all 831 non-`K=4` cases** | **26,680 / 26,680 (100%)** |

Total replay time across unmodified `boxes.cpp`: `428.14 s` wall (`1214.84 s` user CPU,
`6.35 s` sys) on 3 cores for all 831 non-`K=4` cases plus `334.37 s` wall on 1 core for
all 25,849 `K=4` cases (~`1549 s` / `25.8` CPU-min combined).
In addition, unmodified `verify.py --section B --native --jobs 1` (`179.6 s` wall,
`468,200` nodes) and `verify.py --section C --native --jobs 1` (`140.2 s` wall,
`255,591` nodes) both completed verbatim.

## Non-Blocking Findings and Recommendations

- **F1 (Portability — `std::sort` tie-breaking in `boxes.cpp:265` breaks `verify.py` on
  `libc++`).** In `makeedges()`, `std::sort(edges, edges + Nedge, ...)` compares only
  `dist(a) < dist(b)` with no tie-breaker.
  While `K != 4` never reads `edges[]` during propagation (making all 831 non-`K=4`
  cases 100% bit-reproducible across standard libraries), `K == 4` iterates `edges[]`
  directly (`boxes.cpp:232`). On macOS (`libc++`), equal-distance edge permutations
  cause two distinct failures under unmodified `verify.py`: (i) bucket `cap` exhaustion
  (`flag = 2`, e.g. `24983415` needs `11,373` nodes vs bucket cap `10,947`), and (ii)
  **one unresolved 80-tick leaf** (`flag = 1` on `24862271` in `1,938` nodes, vs `3,571`
  closed on `libstdc++`; it closes in `223` nodes at `K = 8`). *Recommendation:* add a
  deterministic tie-breaker
  (`auto da = dist(a), db = dist(b); return da != db ? da < db : a < b;`) or use
  `std::stable_sort`, and regenerate `cases.csv` (upgrading `24862271` to `profile = 80`
  if needed). That eliminates all cross-library drift without changing any mathematical
  bound.
- **F2 (Packaging / attribution clarity).** Inside `Boundary-check.zip`, `README.md` and
  `Boundary-check.pdf` still carry “Private mathematical review … Please keep these
  files private and offline” headers (intentionally retained to preserve the archive
  byte-for-byte, as explained in issue #1328), while the repository root `LICENSE` is
  MIT naming only `Copyright (c) 2026 David Park`. If the archive is redistributed or
  vendored downstream, adding an explicit co-author / MIT notice covering Joost de
  Winter’s reconstructed files in a follow-up release would avoid licence ambiguity.
- **F3 (Minor manifest housekeeping).** `verify.py` defines 8 profiles (`PROFILES = {40,
  80, 120, 160, 161, 202, 243, 85}`) and `controls.sh` tests all 8, whereas `cases.csv`
  uses 6 of them (`160` and `243` have 0 rows).
  This is harmless and does not affect coverage.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
