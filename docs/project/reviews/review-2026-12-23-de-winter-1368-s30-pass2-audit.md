# Joost de Winter’s Candidate Proof of $s(30) = 6$ (#1368): Pass-2 Distinct-Family Stage 4 Audit and Full 2,751-Class Local Replay

**Date:** 2026-12-23 UTC. **Subject:**
[jlevy/squares#1368](https://github.com/jlevy/squares/issues/1368), claiming
$s(30) = 6$, pinned to
`JoostdeWinter/square-packing@1f416463539f3f92fbbd0c2ed602846517ac54ee`, folder
`s30_proof/` (tree `f4324268aa2bef0a29e88869c65596ef1f174465`, 117 files, 2,865,296
bytes, MIT licence).
**Reviewer:** Gemini (distinct model family from both the disclosed author, OpenAI
GPT-6.3 Astra, and the source checker / Pass-1 reviewer, Anthropic Claude).
**Scope:** Independent Pass-2 Stage 4 audit closing the two unchecked
proof-and-execution gaps left open by Pass 1
(`docs/project/reviews/review-2026-12-23-de-winter-1368-1360-1364-s30.md`):

1. **F2 (Group-Width Lemma):** Line-by-line verification from first principles of
   `Rays.md` §§1-4, `SharpRays.md` §1 (load-bearing) and §2-4 rational checks,
   `Moving.md`, `ProofNinth.md` §§1-6, `RankSpan.md` §§1-6, and their finite checkers
   (`grid.py`, `patterns.py`, `moving.cpp`, `grid12.py`, `ninth.py`, `check_ninth.py`),
   including strict fatal UBSan on `moving.cpp` across all 1,666 cases.
2. **F1 (C++ Search Rules and Full 2,751-Class Local Replay):** Line-by-line audit of
   all 13 geometric pruning and branching rules across `plus.cc`, `direct.cc`,
   `sight.cc`, all eight headers, and `fast/route.h`; full local replay of all
   2,751/2,751 zero-margin classes on macOS arm64; strict fatal UBSan across all 11
   active schedule modes (13 solver classes); and 8 targeted negative mutant controls.

No tracked repository files were modified.
This document is an independent AI technical audit, not a human oversight record.

## Executive Verdict

- **Mathematical and implementation verdict: Accepted (no errors found).** Every step in
  the Group-Width Lemma chain (`Rays.md`, `SharpRays.md` §1, `Moving.md`,
  `ProofNinth.md`, `RankSpan.md`, `moving.cpp`, `ninth.py`, `grid.py`) and all 13
  geometric rules in the C++ search solvers (`plus.cc`, `direct.cc`, `sight.cc`, and all
  8 headers) passed adversarial line-by-line verification with zero mathematical gaps,
  zero rounding-direction errors, zero sign/symmetry errors, and zero signed integer
  overflows.
- **Full local replay: `FULL PASS` across all 2,751/2,751 classes.** All prerequisites
  (`SHA256SUMS` outer and inner, `cover.py`, `initial.py`, `count.py`, `moving.cpp`,
  `ninth.py`, `check_ninth.py`, and all 8 built-in C++ controls) and all 2,751
  zero-margin searches reproduced locally on Apple M1 Pro (arm64, Apple clang 21.0.0) in
  5,412.1 s wall / 18,730.3 s search CPU (5.2029 CPU-h), yielding `1,360,510` nodes,
  `5,470,722` terminals, `0` wall margin, `0` stalled, `0` failed, and exact canonical
  SHA-256 parity across all 30 deterministic columns of all 2,751 rows against upstream
  `evidence/full-run.csv`
  (`b392db01f90582a61799a3556fabb9be1d7068a13606ec48d47d035385f3122e`).
- **Strict fatal UBSan and negative mutants: 100% clean.** Zero UBSan trips across
  `moving.cpp` (all 1,666/1,666 cases) and 13 solver classes spanning all 11 active
  schedule modes (including `rankcut`-active near-grid class `1010`), with 100% exact
  tree counter parity; 8/8 negative mutant controls passed, including an explicit strict
  30-square packing at side `6.001` (`gap = -500`) on class `1010` that directly
  exercises all direct search rules on 30 tiles (resolving Pass-1 F5).
- **Epistemic classification under `epistemics.md`: Recommend `V3/C2` (or conservatively
  `V3/C1` unconditional alongside `V3/C3` reproduced with the producer’s code for the
  conditional implication *Group-Width Lemma implies $s(30) = 6$*), holding
  unconditional `C3` / verified-lane adoption for an owner policy call.** See
  [Epistemic Verdict Under `epistemics.md`](#epistemic-verdict-under-epistemicsmd).

## Full 2,751-Class Local Replay

Both `s30_proof/SHA256SUMS` and `s30_proof/proof/SHA256SUMS` verified 100% before
execution. The replay ran via `python3 run.py full --jobs 8` on macOS arm64
(`Apple M1 Pro`, Apple clang 21.0.0, Python 3.14.7).

| Schedule | Solver | Classes | Nodes | Terminals | Max depth | Max margin | Search CPU (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordinary (`schedule.csv`) | `plus.cc` (56/64 bins) | 1,034 | 288,152 | 1,612,514 | 46 | 0 | 3,280.0 |
| Extra direct (`extra.csv`) | `direct.cc` (64 bins) | 1,553 | 787,782 | 3,076,348 | 46 | 0 | 10,972.4 |
| Conditional (`views-rank.csv`) | `sight.cc` + `route.h` (64 bins) | 164 | 284,576 | 781,860 | 75 | 0 | 4,477.8 |
| **Total** |  | **2,751** | **1,360,510** | **5,470,722** | **75** | **0** | **18,730.3** |

- **Total elapsed:** 5,412.1 s wall (`5,441.23 s` real, `18,653.11 s` user + `216.49 s`
  sys = 5.2416 total CPU-h).
- **Cross-platform canonical parity:** Hashing all 30 deterministic columns (`status`
  through `terminals`, omitting only machine-dependent `cpu`, `initial_cpu`, and
  `rss_kib`) over classes `0..2750` yields
  `b392db01f90582a61799a3556fabb9be1d7068a13606ec48d47d035385f3122e` locally and
  identically for upstream `evidence/full-run.csv` (Linux GCC x86-64 vs macOS Apple
  clang arm64, zero discrepancies including `sources`).
- **Route-hint soundness (`fast/route.h`):** Audited line by line (30 lines).
  `route.h` only selects `(owner, axis, mid)` after verifying live ownership, valid
  interval `[low, high]` with `high - low > 1000`, and strict interior bisection
  `low < mid < high`; both children are searched identically by the unpatched solver.

## Line-by-Line Audit of the Group-Width Lemma (F2)

The theorem (`proof/rank/RankSpan.md`) states that for 30 pairwise disjoint closed unit
squares strictly inside $(0, 6)^2$, sorting the 30 centres by $x$ and by $y$ into six
consecutive ranks of five leaves at least one of the twelve ranks with width strictly
greater than $K = \sqrt2 - 1$.

### Exact Dependency Scope and Resolution of F7 / Q3

- **Scope of `SharpRays.md`:** `RankSpan.md` depends only on `SharpRays.md` §1 (lines
  13-54: the concave cost function $g(x) = h_x + (1+x)/h_x - 2 - Kx$, inequality (A)
  $C(z,p,q) \ge K\lvert p-q\rvert + \lvert g(P(p)) - g(P(q))\rvert$, and
  $g(1/a) + F_a \ge K(1+a)$ for $a \ge 1$). Sections 2-4 of `SharpRays.md` are not used
  by `RankSpan.md` (we still independently verified the exact rational squares check for
  $f(43/80) > 0$).
- **Resolution of Pass-1 F7 / Q3 (unpinned slope-$1/10$ proof):** `Rays.md:14` and
  `:166` mention an earlier unpinned slope-$1/10$ proof as historical lineage for
  `grid.py`. Line-by-line comparison of `rays/grid.py`, `rank/grid.py`, and
  `slope/grid12.py` confirms that every combinatorial implication in `transform()`,
  `grid()`, and `propagate()` is proved completely within the pinned documents `Rays.md`
  \+ `Moving.md` (for arbitrary angles) and `ProofNinth.md` (for slopes at most $1/9$).
  Zero unproven premise is carried over.

### Summary of Line-by-Line Verification

1. **`Rays.md` §§1-4 and `Moving.md`:**
   - Verified the exact projected width
     $H(z,p) = (\lvert 1+zp\rvert + \lvert z-p\rvert)/h_z$ and concavity minimization
     over $\lvert z\rvert \le 1$ giving
     $h_y + (\lvert 1+pq\rvert + \lvert p-q\rvert)/h_y$.
   - Verified inequality (1) $C(z,p,q) \ge K(\lvert p-q\rvert + \lvert P(p)-P(q)\rvert)$
     across all four subcases ($y \le 1$ equal and opposite signs, including
     $2(1+y^2) \le (1+y)(1+h_y)$; $y \ge 1$ opposite signs on $[0, 1/y]$ and $[1/y, y]$;
     $y \ge 1$ equal signs minimized at $x = 0$) and inequality (2)
     $H(z,p) \ge h_z + K(\lvert p\rvert - P(p))$.
   - Verified `Moving.md`: distinct rank pairs via $K\sqrt2 < 1$; positive longitudinal
     normal component via transverse difference at most $K < 1$; transverse shift
     $m = (\min v_i + \max v_i)/2$ yielding $A_j(p) > K P(p) + 2pm$ and inequality (M)
     $2u_i > F_{z_i}$ (strictly positive even at $z_i = 0$); mutual exclusion of two
     recorded axes and diagonal tilt-tie impossibility $u+v > F_1 > B_1$; $(2+t)F_t < t$
     for both favourable and marked adverse tiles giving $t < 0.82$ and
     $T_t \ge K(1-t^2)$; nonpositive incoming slope contradiction via
     $2w_t(1-t) + 3F_t - t = 2F_t^2/h_t > 0$; positive incoming slopes $0 < p \le 1$ via
     $2v_i < 1$ and $2(F_1 - F_t)/(1-t) = 2(1+t)/(\sqrt2+h_t) \le W_t$; and steep
     incoming slopes $p > 1$ via negative-slope favourable predecessor
     ($J_j(p) > -(p-1)$ vs $W_t(p-t) > p-1$).
2. **`SharpRays.md` §1:**
   - Verified $g'(x) = x/h_x + (1-x)/h_x^3 - K > 0$, $g''(x) = -3x(1-x)/h_x^5 \le 0$,
     inequality (A) across all cases (including equal minus opposite $\ge 0$ via
     $(x-1)/(x h_y) \le 1/4 < K$), and $g(1/a) + F_a \ge K(1+a)$ for $a \ge 1$ via
     $\Phi'(a) = (a/h_a - K) - r^2 g'(r) \ge 0$ since
     $(r^2 g'(r))' \ge r(2g'(1) - 4/9) > 0$.
3. **`ProofNinth.md` §§1-6, `grid12.py`, `ninth.py`, `check_ninth.py`:**
   - Verified $T = 0$ exclusion on the original board of side $L < 6$ (25 cells of side
     $(L-1)/5 < 1$), chord deficit monotonicity $d(q)/2 - w(q) = (1-c_q)(1-s_q)$ on
     $(0, 1/9]$, greedy 5-colouring, and displacement bounds (1).
   - Verified the suffix-minimum monotone reduction: exact edge identity
     $\lvert a_{k+1}-a_k\rvert - \lvert\tilde{a}_{k+1}-\tilde{a}_k\rvert = \lvert e_{k+1}-e_k\rvert$,
     angle shortening at least $\text{lost}/(1+T^2)$, concave $\phi'$ average giving net
     saving at least $(0.809 - S)\delta \ge 0.284\delta$, and one-wall bounds (2)-(3)
     via $B_q + F_q - q d_q = w_q$.
   - Verified virtual-wall bound (4) $U_{ia} < 0.174$ forcing $U_{i,1-a} > F_{q_i}/2$,
     algebraic derivation of transport inequalities (5)-(7), ordinary join
     $E_s + E_t \le 0$, monotonicity of modified gaps across all four sign orderings,
     extra diagonal criterion §3 ($100 U_{L,a} \le 441 D$ encoding $y \le 0.49$), and
     every update in `ninth.py` against §§4-5 (eqs.
     (9)-(17), `drift()`, outward rounding at $D = 10^7$, step-function integral $R$,
     virtual-wall bound $K_{ia,s} \le 5C/6$, and auxiliary adverse rectangle bound).
4. **`RankSpan.md` §§1-6, `grid.py`, `patterns.py`, `moving.cpp`:**
   - Verified the exact global/local sign convention $\epsilon_a = (1-2a)d_0 d_1 s$
     consistently across `grid.py`, `patterns.py`, and `moving.cpp:178`; interior rank
     $U_a \le K$ and outside rank $U_a \le 1$.
   - Verified the shifted sharp one-wall bound $m = b + \min_j v_j$ (exact cancellation
     of $Kq$ at $p = q$ yielding (1)), identity (2), monotonicity of $w$, $(q-F)w$, and
     $(q+F)w$, and `Bin` outward rounding in `moving.cpp`.
   - Verified chord radius identity
     $\rho = (\cos\theta+\sin\theta)/2 - \cos\theta\sin\theta = 1/2 - w - 2w^2 \ge b$
     and the exact 4+4 anti-sorted matching test in `all_chords()`.
   - Verified every frame choice in `step()` (including why reversed diagonal
     $\eta = -1$ forces both $b_i \le 0$ and $b_j \le 0$, since any outward tile in
     consecutive rank lies in an interior rank with $U \le K$), exact algebraic
     derivation of (5), exact linear optimization over the cut rectangle in `maximum()`
     and `cap_owner()`, and both branches of §5 (`moving.cpp:315-326`), including
     boundary $p = 0$ impossibility ($u_B > w_a + x \ge w_a$ contradicting recorded
     $u_B < w_a$).
   - Verified exact handoff $D/9 = 9,000,000$ (`D = 81,000,000`) to `ProofNinth.md`, and
     ran `moving.cpp` under strict fatal UBSan across all 1,666/1,666 cases:
     `1626 + 32 + 5`, 1 diagonal split, 41 high-slope trials, `0` unresolved, `0` UBSan
     trips.

## Line-by-Line Audit of the C++ Search Rules (F1)

Diffing `plus.cc` (1,404 lines), `direct.cc` (1,458 lines; 243-line diff from
`plus.cc`), and `sight.cc` (1,447 lines; 291-line diff from `direct.cc`) plus all eight
headers (1,225 lines total) yields ~2,900 unique lines of solver code.
Every geometric pruning and branching rule across all 11 active schedule modes was
audited line by line:

- **Floating-point confinement:** All `double` variables in `plus.cc`, `direct.cc`, and
  `sight.cc` serve exclusively for heuristic branch selection (`linePick`, bisection
  scoring) and timing; all 8 headers contain zero floating-point types.
- **Core polygon & R4 exclusion:** Verified `crossing()` 64-bit overflow guard
  (`u < 2^40`, `delta <= U`, product $< 6.6 \times 10^{18} < 2^{63}-1$) and `__int128`
  fallback; `Ban::apply()` keeps boundary vertices and removes only the open interior;
  exact cancellation of $\sin\phi$ in the tangent-midpoint `mid[k][j]` identity
  $\cos(\theta - \theta_m) \le 1$; linearity of target support on non-matching bins
  ($u \ne k$) and inscribed-disk same-bin bound `C[k][a]`; and exact 1-tick floor
  compensation `(T[b]-1)` in `Arcs::coarse()`.
- **Chords, reach, and slabs (`cap5`, `bandCut`, `armPass`, `slabs`, `fine`):** Verified
  `h[k]` downward rounding (`207106` at $\pi/4$); three overlapping closed intervals in
  `bandCut`; `armInit` minimizing both half-width and $(1/2 + sT)/c$;
  `290000 < 1 - \sqrt2/2 \approx 0.292893$ left/right ordering guarantee in `armPass` and six-chord contradiction on $y = y_i$ for `l
  \+ r >= 5`; and the same-quadrant corner property making `slabs::draw` exact for all 8
  seam normals.
- **Sign-path, bends, axis split, deep-mark Hall, four-view, and rank-cut (`signpath`,
  `affast.h`, `choice.h`, `axis.h`, `deepmark.h`, `hall.h`, `sight.h`, `rankcut.h`):**
  - Verified that the guard `X >= 1000*e` in `signpath::forced` simultaneously forces
    $y \le D$ and monotonicity $f'(t) \ge 0$ on $[0, e/1000]$; verified `rate[e]`, mode
    `262144`, $G(e)$ in `twoarm()`, and signed 10-trapezoid integral
    $\le 40000\cdot\text{gap}$ in `mandatory()`.
  - Verified `Profiles.md` (1)-(2) on an $81^3$ grid (minimum slack
    $-4.44 \times 10^{-16}$), `choice.h` corner sign checks, segment-wise lower-function
    combination, and outward-rounded secant crossings in `cropBins()`.
  - Verified `axischoice::init` keeping both endpoints of every bin intersecting the
    dominant sector (bin width $< \pi/4$), `deepmark.h` exact stationary-point
    minimization and quarter-turn coordinates for `axis = 1`, `hall.h` non-coincidence
    of active chord centre heights justifying `<=`, `sight.h` `tight()` integer
    divisions for negative $P+Q$ and $P-q$, Berge/Regin alternating-cycle matching
    filter, and `rankcut.h` open-rectangle exclusion with
    $W = 414213 < (\sqrt2 - 1)\cdot 10^6$.

**Remaining architectural limitation (F1):** The 2,751-class search still has a single
C++ implementation (`same-implementation`) and emits summary counters rather than
exported proof-tree certificates that a small independent verifier could check without
re-running the search.

## Strict Fatal UBSan and Negative Mutant Controls

### Strict Fatal UBSan (`-std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=undefined`)

All 1,666 cases of `moving.cpp` and 13 solver runs spanning all 11 active schedule modes
across `plus.cc` (56 and 64 bins), `direct.cc`, `sight.cc` with `route.h`, and
`sight.cc` with original `picks.h` passed with **0 UBSan trips** and **100% exact tree
counter parity**:

| Target | Solver | Class | Mode | Nodes | Terminals | Wall (s) | UBSan trips | Parity |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `moving.cpp` (all 1,666) | `moving_ubsan` | 1,666 cases | n=30/54/99 | — | 41 trials | 181.0 | 0 | Exact |
| `schedule.csv` (7 modes) | `plus56`/`plus64` | 1191, 2691, 1044, 1104, 2403, 2577, 2200 | 3989..1044229 | 94..584 | 595..2333 | 10.9..31.4 | 0 | Exact |
| `extra.csv` (2 modes) | `direct64` | 2202, 2581 | 2027269, 4124421 | 709, 472 | 2816, 1761 | 43.0, 32.6 | 0 | Exact |
| `views-rank.csv` (2 modes) | `walk64` | 312, 1736 | 26144517, 26210053 | 947, 655 | 3651, 2991 | 145.2, 225.7 | 0 | Exact |
| `views-rank.csv` (orig `picks.h`) | `sight64` | 312 | 26144517 | 947 | 3651 | 199.9 | 0 | Exact tree |
| `views-rank.csv` (`rankcut` active) | `walk64` | 1010 | 26210053 | 652 | 1883 | 67.3 | 0 | Exact (551 calls, 16 closures, 824 trims) |

### Eight Targeted Negative Mutant Controls (8/8 Passed)

| ID | Control / Planted Defect | Expected | Observed | Verdict |
| --- | --- | --- | --- | --- |
| M1 | Real 25- and 29-square strict packings (`driver.cc` 64-bin under UBSan) | Retained, exit 0, 0 UBSan | Exit 0, 0 UBSan | PASS |
| M2 | Explicit strict 30-square packing at side `6.001` (`gap = -500`) on class `1010` in `direct.cc` (`mode = 4124421`) | `INCOMPLETE` (exit 1) | `INCOMPLETE`, exit 1 | PASS |
| M3 | Disable `rankcut` (clear bit `8388608`) on near-grid class `1010` at `limit = 1000` (> 652 actual nodes) | `INCOMPLETE` (exit 1) | `INCOMPLETE` (nodes=1000, depth=76), exit 1 | PASS |
| M4 | 1-byte tamper in `data/initial-64` | Rejected by `initial.py` | Exit 1 | PASS |
| M5 | Unsound chord radius `h[k] += 50000` in `driver.cc` | Rejected by controls | Aborted (rc = -6) | PASS |
| M6 | `moving.cpp` with `B = 16775649` (M6a) and removed diagonal split on `145032`/`001000` (M6b) | Compile fail + `unresolved 1` | M6a `static_assert` fail (rc=1); M6b `unresolved 1` (rc=1) | PASS |
| M7 | Live fatal UBSan signed 64-bit overflow trap in `direct.cc` | Fatal abort + UBSan diagnostic | Aborted (rc = -6), `signed integer overflow` | PASS |
| M8 | Perturbed `rankcut` threshold `W = 450000` on near-grid class `1010` | Tree diverges from pinned reference | 627 nodes / 666 trims vs 652 nodes / 824 trims | PASS |

**Note on M2 and Pass-1 F5:** Constructing an explicit strict 30-square packing inside
$(-0.0005, 6.0005)^2$ (side `6.001`, 5 tiles per row and per column, landing in
near-grid class `1010`) and verifying that `direct.cc` with all direct rules active
(`mode = 4124421`) refuses to close it at `gap = -500` directly fills the 30-tile
non-width-rule test gap noted in Pass-1 F5.

## Epistemic Verdict Under `epistemics.md`

Every mathematical step we audited is sound and the full 2,751-class computation
reproduces identically.
Nevertheless, `epistemics.md` enforces strict structural rules on `V` and `C` that
prevent rubber-stamping an extraordinary `S5` open-case closure to unconditional `V3/C3`
without explicit owner disposition:

1. **Verification (`V3` supported):** Under `epistemics.md` (*Verification*), `V3` is
   supported both by `method: proof-audited` with a scoped proof audit (Group-Width
   Lemma) and by `interval-certified` with a passing full replay (the 2,751-class search
   plus `count.py`/`ninth.py`/`moving.cpp`).
2. **Confirmation (`C` — why strict `epistemics.md` caps unconditional confirmation
   below `C3`):**
   - `epistemics.md` (*Reported Formal Proofs and Source Builds*, lines 107-118) states:
     *“A conditional proof verifies its implication even while a premise remains open.
     Its unconditional conclusion takes the weakest support along every cited premise
     chain, separately for V and C. Each premise needs a complete, scope-covering
     machine execution, exact, interval-certified or proof-assistant … A published or
     audited proof of a premise is read, not run, and discharges nothing, even with a
     passing status: until a premise is executed, its theorem stands as the
     implication.”*
   - `epistemics.md` (*Scope and Composition*, line 379) states: *“A compound claim
     takes the minimum rung of its load-bearing parts, on both axes.”*
   - Because the 164 conditional classes (including near-grid class `1010`, confirmed
     load-bearing by M3) depend on the Group-Width Lemma, and that lemma’s ~100 KB of
     geometric reductions (`Rays.md`, `SharpRays.md` §1, `Moving.md`, `ProofNinth.md`,
     `RankSpan.md`) are prose-audited rather than formally checked in a proof assistant,
     the **strictest literal derivation** under `epistemics.md` gives:
     - **Conditional implication** (*Group-Width Lemma implies $s(30) = 6$*):
       **`V3/C3`**, *reproduced with the producer’s code*.
     - **Unconditional claim** ($s(30) = 6$): **`V3/C2`** (crediting the passing full
       non-certificate replay of both the 2,751-class search and the lemma’s finite
       programs alongside the line-by-line prose audit) or conservatively **`V3/C1`**
       (treating the prose lemma as read-only under line 112).
   - **Alternative owner policy option:** If the owner treats the now line-by-line
     distinct-family audited Group-Width Lemma as an audited geometric rule of an
     `interval-certified` verifier suite (analogous to hand-proved geometric reductions
     underlying `T-441` and `T-459`), the full 2,751-class local replay with retained
     receipts and 8 controls structurally satisfies **`V3/C3`**, *reproduced with the
     producer’s code* (`same-implementation`). Because `s(30) = 6` is an extraordinary
     `S5` closure of a central open case relying on both ~100 KB of unformalized prose
     mathematics (F2) and a single-implementation counter solver without tree
     certificates (F1), **we recommend recording `V3/C2` (or holding verified-lane
     adoption pending owner sign-off)** until either the Group-Width Lemma is formalized
     in Lean or a second independent implementation / certificate checker is built.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
