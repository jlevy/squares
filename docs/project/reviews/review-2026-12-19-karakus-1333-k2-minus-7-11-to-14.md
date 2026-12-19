# Hakan Karakuş’s $s(k^2 - 7) = k$ for $11 \le k \le 14$ and Four Strict Lower Bounds (#1333): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1333](https://github.com/jlevy/squares/issues/1333) (“s(k^2-7)=k for k=11,12,13,14”,
filed 2026-12-19T13:55:42Z by Hakan Karakuş, `@Hakkush-07`, zero comments when read).
It pins
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/27aca0cc4a750ae5af757594885c0ef335f905af)
at commit `27aca0cc4a750ae5af757594885c0ef335f905af` (2026-12-19T13:39:31Z, Apache-2.0
with MIT notice for code adapted from Joost de Winter):

- `verification/external/seven-deletions/` (42 files, Git tree
  `746ac1929282c17ec45ba693178e935c8f2171a2`): `verify.sh`, `check.py`, `inputs.txt`,
  `Export.lean`, 11 C++17 verifier sources/headers, 13 integer certificate files
  (`data/`), and 10 reference logs (`reference/`);
- `papers/seven-deletions-from-a-square-grid.tex` (377 source lines) and its PDF;
- `SquarePacking/Finite/SevenDeletions.lean` and seven supporting modules under
  `SquarePacking/Finite/SevenDeletions/` (988 lines of Lean 4 total).

The issue makes two claim groups, both for unit squares with arbitrary independent
rotations and disjoint interiors:

- **A, four exact values ($11 \le k \le 14$).** $s(114) = 11$, $s(137) = 12$,
  $s(162) = 13$, and $s(189) = 14$.
- **B, four strict lower bounds ($7 \le k \le 10$).** $s(42) > 6.875$, $s(57) > 7.914$,
  $s(74) > 8.9465$, and $s(93) > 9.975$ ($399/40$).

Together with Joost de Winter’s exact values for $15 \le k \le 18$
([#1325](review-2026-12-19-de-winter-1325-k2-minus-7-15-to-18-and-lower-bounds.md)) and
$19 \le k \le 33$ ([#1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md)),
and Poojan Vachharajani’s exact family for $k \ge 19$
([#1331](review-2026-12-19-vachharajani-1331-k2-minus-7-family.md)), group A completes
$s(k^2 - 7) = k$ for every integer $k \ge 11$.

The author explicitly requested review of two arguments: (1) the local compensation and
triangle-free request graph for $n = 114$, and (2) the strict-inequality perturbation
argument for $n = 93$ at side $399/40$.

**Reviewed at:** standing `main` commit `d20bb6ff6ac50465e5254005d04acd56bcd63550`.

**Reviewer:** Gemini (Antigravity blind Stage 4 review lane, Lane H). The author
disclosed ChatGPT and Codex assistance for the mathematics, certificate search,
implementation, verification, Lean formalization, and writing; this reviewer is of a
different model family.
This review is read-only on the repository and changes no frontier, `results.yaml`, or
`evidence.yaml` record; receipts and custody digests are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: `V3/C3` — confirmed across all 8 claims (4 exact values, 4 strict lower
bounds), reproduced with the producer’s audited code plus independent clean-room
verification of all budgets, disk coverages, and the complete $n = 114$ compensation
graph and residual grouping.**

No mathematical, algorithmic, or numerical defect was found.
Every C++17 source file, Python accounting script, Lean 4 module, and section of the
paper was read in full.
All 8 boards were replayed locally from scratch with signed-integer-overflow
sanitization enabled (plus full `-fsanitize=undefined` on `114/local.cpp` and
`137/direct.cpp`), matching all 8 reported margins to the exact tick and passing 3/3
negative mutant controls.

| $n$ | $k$ | Claim | Standing `main` LB | #1325 LB | Final margin (ticks) | Local replay status |
| ---: | ---: | --- | ---: | ---: | ---: | --- |
| 42 | 7 | $s(42) > 6.875$ | $6.8729015$ | $> 6.87389647894$ | 1,863,659 | PASS (`g++-14`, 48.7s, diff-0) |
| 57 | 8 | $s(57) > 7.914$ | $7.895242$ | $> 7.90830725$ | 3,041,841 | PASS (`g++-14`, 41.8s, diff-0) |
| 74 | 9 | $s(74) > 8.9465$ | $8.88826$ | $> 8.94596047$ | 718,135 | PASS (`g++-14`, 195.3s, diff-0) |
| 93 | 10 | $s(93) > 9.975$ | $9.9003$ | $> 9.96036629$ | 472,509 | PASS (`g++-14`, 380.1s, diff-0) |
| 114 | 11 | $s(114) = 11$ | $10.89485$ | $> 10.96158481$ | 461,172 | PASS (`clang++`, 1111.7s and 23.1s; `local` UBSan 87.3s) |
| 137 | 12 | $s(137) = 12$ | $11.924446$ | $> 11.97052432$ | 4,099,036 | PASS (`g++-14`, 607.0s, diff-0; `direct` UBSan 11.6s) |
| 162 | 13 | $s(162) = 13$ | $12.933693$ | $\ge 12.975$ | 4,552,316 | PASS (`clang++`, 727.9s, PAY diff-0) |
| 189 | 14 | $s(189) = 14$ | $13.932695$ | $\ge 13.992$ | 3,070,020 | PASS (`g++-14`, 509.2s, primary and cross diff-0) |

All 8 counts are `open` on standing `main` (`d20bb6ff6a`), every claim strictly improves
both `main` and #1325 (superseding #1325’s weak bounds at $n = 162$ and $n = 189$ with
exact integer sides 13 and 14), no claim exceeds `main`’s upper bound, and equality with
the upper bound holds at exactly the four exact values $114, 137, 162, 189$.

## Audit of the Two Requested Arguments

### 1. Local compensation and request graph at $n = 114$

The argument in Section 5 of the paper,
`114/{local.cpp,interior.hpp,neighbors.hpp,walls.hpp}`, `check.py`, and
`Compensation.lean` is sound.

- **Strict compression reduction.** By `Tilt.lean` (`exists_tilted`), any packing of 114
  unit squares on side $x < 11$ dilates to a family of 114 pairwise disjoint *closed*,
  strictly tilted unit squares inside $[0, 11]^2$. Disjointness of closed tiles makes
  both ordinary line charges and integrated directional selectors exclusive
  (`Field.disjoint`).

- **Global coverage and 20 exceptional roots.** Replaying `114/verify.cpp` on all
  $160^2 \cdot 5 = 128{,}000$ folded roots (81,383,352 boxes under `clang++` with
  `-fsanitize=signed-integer-overflow`) reproduces all 20 `PAY` lines identically to
  `reference/114.txt` (total raw `loose = 2,956,392`). Every root outside these 20 pays
  at least $T = 997{,}865{,}500$; each of the 20 pays at least $T - d$ across the whole
  root.

- **Twelve marked roots (`114/local.cpp`).**
  - Six interior roots (`interior.hpp`, `neighbors.hpp`): `locate` partitions each root
    into boxes paying $\ge T$ and boxes contained in listed sub-bodies `u.cells`. For
    each sub-body $A$ and assigned ordinary segment $P$: (i) `outside(A, P)` verifies
    strict separation on one of the four edge-normal half-spaces of $A$, proving $A$
    misses $P$; (ii) `solve` checks all possible tilted neighbors $B$ in $[0, 11]^2$
    within $3/4 > \sqrt{2}/2$ of $P$, both for positive slope $t \in (0, 1]$ and (via
    diagonal transposition `transpose`) for negative slope $t \in [-1, 0)$, verifying
    every sub-box either fails board containment, misses $P$ (`outside`), strictly
    overlaps $A$ on all four edge normals (`overlap`, Separating Axis Theorem), or
    receives charge $\ge T + \text{excess}$ (310,000 or 600,000 ticks).
  - Six wall roots on $y = 1$ (`walls.hpp`, `wall(0..3)`): `localized` proves every
    deficient tile $A$ lies in `AX × AY × AT`, contains an interior point $(p, 1)$
    strictly inside $A$ ($p < \text{seg.l}$), and misses $(\text{seg}, 1)$. For both
    signs of neighbor slope (`sig ∈ {-1, +1}`), the grid loop covers
    $x \in [\text{seg.l} - 0.71, \text{seg.u} + 0.71]$ and $y \in [16/32, 55/32]$
    ($55/32 = 1.71875 > 1 + \sqrt{2}/2$). `excluded` eliminates $B$ if it misses
    $(\text{seg}, 1)$, if it must contain $(p, 1)$ (checked both directly via the two
    monotone support signs and via the chord-left-end bound $X - (1-t)/2 \le p$ for
    $t > 0, Y \le 1$, which we re-derived algebraically:
    $(2 + t + t^2)^2 - (2 + t - t^2)^2(1 + t^2) = t^2(4 + 3t^2 + 2t^3 - t^4) > 0$ on
    $(0, 1]$), or if `overlap` proves interior intersection with $A$. Otherwise
    `check(w, T + 310000)` certifies excess $\ge 310{,}000$.
  - Note on paying tiles: because every paying tile has charge $\ge T + 310{,}000 > T$,
    no paying tile can itself be deficient, and any tile meeting two segments $P_1, P_2$
    satisfies both excess lower bounds, so its surplus is at least
    $\max(\text{excess}_1, \text{excess}_2)$.

- **Clean-room verification of the 96-vertex / 108-edge graph (`cleanroom_1333.py`).**
  - Recomputing all 12 segment weights directly from `data/114.txt` matches every `MARK`
    weight to the tick, and every mark has
    $\text{deficit} \le \min(\text{weight}, \text{excess})$.
  - Expanding the 12 marks across all 8 dihedral symmetries yields 96 vertices.
    Every vertex’s center cell has diameter $\sqrt{2}/32 < 1$, so at most one tile
    center can occupy any vertex.
  - Of the $\binom{96}{2} = 4{,}560$ vertex pairs, 4,260 can coexist in a packing
    ($\max\text{dist}(\text{cell}_a, \text{cell}_b) \ge 1$). Every one of these 4,260
    pairs has strictly disjoint segments; the minimum coexisting segment separation is
    $0.7351 > 0$, guaranteeing vacant segment weights are never double-counted.
  - Exactly 108 coexisting pairs have segment distance $\le \sqrt{2}$ (the diameter of a
    unit square). The graph splits into four isomorphic 22-vertex components and 8
    isolated vertices (degrees in $[0, 6]$).
  - An exhaustive check over all $\binom{96}{3} = 142{,}880$ triples confirms **0
    triangles**, hence maximum clique size $\le 2$. Because all requests assigned to one
    paying tile have pairwise coexisting cells and segments within $\sqrt{2}$, they form
    a clique and therefore number at most 2.
  - Across all 108 edges, every pair satisfies
    $d_a + d_b \le \max(\text{excess}_a, \text{excess}_b)$. Four edges have both
    excesses equal to 310,000 (images of $(28, 58, 4)$ paired with each other, total
    deficit 152,406); the tightest of all 108 edges pairs $(28, 90, 4)$ with a
    transposed $(118, 58, 4)$ for combined deficit $147{,}681 + 422{,}893 = 570{,}574$
    against guaranteed excess $600{,}000$ (margin 29,426 ticks).

- **Residual grouping of the remaining 8 types.** The 8 unmarked deficient roots produce
  64 oriented cells, partitioned cleanly with zero omissions or overlaps into 36 groups:
  - 8 copies of $\{(24,126,4), (37,100,4), (129,33,2)^\top\}$: max squared diameter
    $0.9033203125 < 1$, cap $229{,}420$, subtotal $1{,}835{,}360$;
  - 8 copies of $\{(91,65,1), (62,97,2)^\top\}$: max squared diameter
    $0.0634765625 < 1$, cap $41{,}102$, subtotal $328{,}816$;
  - 4 reflection copies of $\{(24,30,4), (24,30,4)^\top\}$: max squared diameter
    $2(7/32)^2 = 0.095703125 < 1$, cap $13{,}604$, subtotal $54{,}416$;
  - 8 copies of $\{(28,89,4)\}$: cap $2{,}406$, subtotal $19{,}248$;
  - 8 copies of $\{(95,127,1)\}$: cap $46{,}202$, subtotal $369{,}616$.

  Total $E = 2{,}607{,}456$; overall max group diameter is $0.9504 < 1$, so at most one
  tile center in any packing can fall in each group.
  Combining with $B = 113{,}753{,}598{,}372$ gives
  $114 T - B - E = 113{,}756{,}667{,}000 - 113{,}753{,}598{,}372 - 2{,}607{,}456 = 461{,}172 > 0$.

### 2. Strict-inequality perturbation argument at $n = 93$ ($s(93) > 399/40$)

The argument in Section 2.3 of the paper and `Projection.lean`, `Perturbation.lean`, and
`Contact.lean` is mathematically complete and verified line by line:

- **Perturbation `move L m q` ($\varepsilon = 1/(m+1)$).**
  - A tilted tile keeps its center fixed and rotates by $\pm \varepsilon$ in the
    direction that strictly decreases its axis half-span
    $R(\theta) = (\lvert\cos\theta\rvert + \lvert\sin\theta\rvert)/2$. For sufficiently
    large $m$, both $\theta \pm \varepsilon$ remain in the same open quadrant, where
    $R(\theta + \varepsilon) + R(\theta - \varepsilon) = 2 R(\theta)\cos\varepsilon < 2 R(\theta)$,
    so at least one turn strictly shrinks $R$ (including at $\theta = \pi/4$).
  - An aligned tile with lower-left corner $(a, b)$ translates by
    $-\varepsilon(e(a), e(b))$ (where $e(x) = +1$ if
    $\operatorname{fract}(x) = \operatorname{fract}(L)$, else $-1$) and rotates by
    $+\varepsilon$. Its half-span increases by at most $\varepsilon/2$, so the
    translation dominates: at the lower wall ($a = 0$,
    $\operatorname{fract}(0) = 0 \ne \operatorname{fract}(399/40)$, $e(0) = -1$) the
    tile moves inward by $+\varepsilon$ (net wall clearance $\ge \varepsilon/2$); at the
    upper wall ($a + 1 = L$, $\operatorname{fract}(a) = \operatorname{fract}(L)$,
    $e(a) = +1$) it moves inward by $-\varepsilon$ (net clearance $\ge \varepsilon/2$).
    For all large $m$, every perturbed tile is strictly tilted and inside $[0, L]^2$.
- **Vanishing double-claimed mass (`Field.endpoint_bound`).**
  - For any two distinct tiles $q, r$ with disjoint open interiors, Hahn–Banach
    (`Projection.separate`) gives a separating vector $v$ that is either a positive
    coordinate axis or oblique ($v_1 \ne 0, v_2 \ne 0$), with
    $\operatorname{upper}(q, v) \le \operatorname{lower}(r, v)$ (after possibly swapping
    $q, r$).
  - Any selector $z$ claimed by both moved tiles for infinitely many $m$ must satisfy
    $q_z(v) = \operatorname{upper}(q, v) = \operatorname{lower}(r, v) =: a$ by
    continuity of projection endpoints.
  - If $v$ is oblique, `{z | q_z(v) = a}` has $\mu$-measure zero by `Field.Diffuse`:
    along every horizontal or vertical parameter line, $q(v) = X v_1 + h v_2 + f(v)$ (or
    transposed) has nonzero slope $v_1$ or $v_2$, so it hits level $a$ at most once, a
    singleton of zero Lebesgue-density measure (`Field.diffuse_of_lines`). Crucially,
    $n = 93$ uses **zero disks and zero point masses** ($D = 0$), so the entire measure
    is a finite sum of diffuse parameter lines.
  - If $v$ is an axis, both cases $\operatorname{fract}(a) = \operatorname{fract}(L)$
    and $\operatorname{fract}(a) \ne \operatorname{fract}(L)$ force strict withdrawal of
    one tile from level $a$: tilted tiles strictly shrink, while aligned tiles share
    $e(a-1) = e(a)$ and translate together by $\varepsilon$ against a half-span growth
    of at most $\varepsilon/2$, so one projection strictly clears $a$.
  - Hence the multiple-claim set $B_m$ has indicator $\mathbf{1}_{B_m} \to 0$
    $\mu$-a.e.; bounded convergence gives $\mu(B_m) \to 0$, yielding
    $93(T - \mu(B_m)) \le \mu(\Omega) \le B$, and in the limit $93T \le B$.
- **External check alignment.** Replaying `93/verify.cpp` covers all
  $89^2 \cdot 5 = 39{,}605$ positive-tilt roots (11,887,438 boxes, depth 37,
  `loose = 0`, zero unresolved leaves) at $T = 997{,}866{,}000$, including arbitrarily
  small positive tilts $t \to 0^+$ via the convex tangent under $1/t$ at $t = b$.
  Clean-room rational summation confirms exact mass $5{,}568{,}063{,}929{,}423/60$,
  ceiling $B = 92{,}801{,}065{,}491$, and margin $93T - B = 472{,}509 > 0$. By
  compactness of packings, $s(93) > 399/40$.

## Code, Arithmetic, and Lean Formalization Audit

- **C++17 integer arithmetic and outward rounding.** Audited all 11 C++ files in full
  (`lines.cpp`, `selectors.cpp`, `93/verify.cpp`,
  `114/{core.hpp,verify.cpp,local.cpp,interior.hpp,neighbors.hpp,walls.hpp}`,
  `137/{verify.cpp,direct.cpp}`, `189/{verify.cpp,cross.cpp}`):
  - `sqroot` guarantees $s_i \le G\sigma < s_i + 1$ by assertion.
  - `Params` rounds $s, w, f, r$ down and $R$ up; the $1/t$ tangent lower bound (at
    $t = b$ when $a = 0$, at $(a+b)/2$ when $a > 0$) and concave secant for $z < 0$
    (asserting $a > 0$) are exact.
  - Curvature loss `cdiv((y.z + G/4) * delta^2, 4 * D^2)` bounds
    $\max(0, 1/2 + 2\beta)\Delta^2/8$ upward.
  - Shifted-selector cone interpolation `fit` matches exact homogeneity
    $g(t) = f(1, t), q(t) = f(-t, 1)$ between $1/m$ and $1/n$ (and $A_{\max} t$ on
    $[0, 1/m_{\max}]$) with outward `cdiv`/`fdiv` rounding; concavity of $R, P_m, N_m$
    on each sector (including $m = 2$ at $t = 1/2$ where $a(2t^2 - 1) - 3bt = 0$) and
    the fallback containment test $n(2D^2 + t^2) \le G(D+t)D^2$ (using
    $\sqrt{1+u^2} \le 1 + u^2/2$) are all sound.
  - The fast common-chord, running-minimum, and `qa`/`qb` summation in `93/verify.cpp`,
    `114/core.hpp`, `137/verify.cpp`, and `189/cross.cpp` integrates every level run
    meeting $[V, U]$ once and processes strictly external pieces (`l >= pos[i+1] > U`
    and `r <= pos[j] < V`) disjointly.
  - The affine wall cut $R(t) = \frac{1}{2} + t\frac{1+\sigma-t}{2\sigma(1+\sigma)}$ is
    an exact identity with coefficient strictly decreasing in both $t$ and $\sigma$ on
    $[0, 1]$.
  - One-sided ownership at $n = 42, 57, 74$ (`Boundary.lean`) is matched by `lines.cpp`
    checking both aligned tiles (`axis(a, b)`) and tilted tiles (`k = 0..4`), with disks
    of radius $1/G$ (`check.py:disks`, corner test `dx^2 + dy^2 <= (H - 1)^2`) having
    uniform 2D density so tilted boundaries carry zero mass.
- **Lean 4 modules (static audit).** All 8 files under `SquarePacking/Finite/` contain
  zero `sorry` and zero custom axioms, and their 8 `Row` constants and
  `groupCap_sum = 2607456` match `inputs.txt` identically.
  Lean was not compiled locally (`lean`/`lake` is absent on this host); the author’s
  GitHub Actions run `50494190984` reports job “Lean proofs and verifier inputs”
  succeeded. As documented by the author, Lean proves the analytical reductions and
  counting/compensation inequalities under explicit hypotheses (`OneSided`, `Endpoint`,
  `NeighborChecks`, `Covered`), while the finite geometric coverage and
  compensation-data construction are verified externally by C++ and Python.

## Replay Receipts and Negative Controls

Host: Apple M1 Pro (arm64 macOS, 4 threads via `OMP_NUM_THREADS=4`).

- `42, 57, 74, 93, 137, 189`: unmodified `bash verify.sh <n>` with Homebrew GCC 14.2.0
  (`-std=c++17 -O3 -fopenmp -fsanitize=signed-integer-overflow -fno-sanitize-recover=all
  -fsanitize-undefined-trap-on-error`). Every output diffed 0 lines against
  `reference/`.
- `162, 114`: Apple clang 21.0.0 (`-std=c++17 -O3 -mcpu=apple-m1 -Xpreprocessor
  -fopenmp -lomp -fsanitize=signed-integer-overflow -fno-sanitize-recover=all`),
  followed by `check.py <n>`. All `PAY` lines (`4` at $n = 162$, `20` at $n = 114$) and
  all `MARK`/`CHECK` lines of `114/local.cpp` matched `reference/` identically.
- Full `-fsanitize=undefined` (`clang++`): `114/local.cpp` passed in 87.30s (diff-0) and
  `137/direct.cpp` passed in 11.58s (direct shortfalls 32,433 and 62,498, below the
  primary bounds 34,963 and 82,051).
- **Minor engineering observations (non-defects):**
  1. `std::sort` on `lines[i]` compares only `a.l < b.l` without a secondary key on
     `a.r`, so `clang++` (libc++) and `g++` (libstdc++) tie-break equal-left segments
     differently in `Sums::lower`. On `n = 42, 114, 162`, `clang++` visited slightly
     different node counts (1,805,362 vs 1,805,354; 81,383,352 vs 81,383,748; 40,905,099
     vs 40,905,003) while certifying the exact same `PAY` records and margins.
     Because `verify.sh` diffs the full `DONE` line against GCC’s `reference/*.txt`,
     `verify.sh` itself expects GCC’s `std::sort`.
  2. In `114/core.hpp:307`, `m` has type `int64_t` while `W(1000) * M` exceeds
     `INT64_MAX`, triggering `-Wtautological-constant-out-of-range-compare` under
     `clang++` (harmless; signed overflow sanitization still guards all `int64_t`
     accumulations).
- **Negative / mutant controls (3/3 rejected):**
  - `1333-A` (`data/93.txt` ordinary weights scaled by `99/100`): `93/verify.cpp`
    aborted (`exit 134`, `Unresolved root 3 3 4`).
  - `1333-B` (`114.txt` residual cell `(28, 89, 4)` deficit raised by `+58,000`, pushing
    margin to `-2,828`): `check.py 114` rejected (`AssertionError`).
  - `1333-C` (`114-local.txt` first `MARK` segment weight bumped by `+1`): `check.py
    114` rejected (`AssertionError` on recomputed `weight(segment) == w`).

## Custody Digests

Commit `27aca0cc4a750ae5af757594885c0ef335f905af`, subtree
`verification/external/seven-deletions/` Git tree
`746ac1929282c17ec45ba693178e935c8f2171a2` (53 sparse-checked-out files, 2,097,092
bytes). Key SHA-256 prefixes (full digests retained in the lane custody log outside Git
under OR-18):

- `verify.sh`: `91c2f87b8bcd2ab8` · `check.py`: `55ce021f656058a7` · `inputs.txt`:
  `523a780f733f8fe1`
- `lines.cpp`: `bb8a081e7b9e477c` · `selectors.cpp`: `4d69f12b17546132` ·
  `93/verify.cpp`: `d9c4ffaddcade18a`
- `114/core.hpp`: `6f227419f4e05f66` · `114/verify.cpp`: `59ea25848e28e371` ·
  `114/local.cpp`: `77592a4d21b15a08`
- `114/neighbors.hpp`: `5b81baddb9d8f707` · `114/walls.hpp`: `476c74cbcb7ecba0` ·
  `114/interior.hpp`: `a48acdb4d69aeb39`
- `137/verify.cpp`: `efcccebff29067a5` · `137/direct.cpp`: `7e341c2772294e54` ·
  `189/verify.cpp`: `3f222aa1729d5272` · `189/cross.cpp`: `f7bf960790b1fa2a`
- `SquarePacking/Finite/SevenDeletions.lean`: `5e7f0a9c106f31d7` · `Contact.lean`:
  `c4a2f4df4901dab5` · `Perturbation.lean`: `fa2fa7121a43126e` · `Compensation.lean`:
  `14d1aec0d1007472`
- `papers/seven-deletions-from-a-square-grid.pdf`: `51f6c48ba4462d90` · `LICENSE`:
  `b40930bbcf80744c`

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
