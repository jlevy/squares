# Joost de Winter’s Strict Lower Bounds for 94 Counts Between 325 and 733 and $s(n)^2 > n + 49/8$ up to $k = 20$ (#1344): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1344](https://github.com/jlevy/squares/issues/1344) (“Strict lower bounds for 94
counts between 325 and 733, and s(n)² > n + 49/8 up to k = 20”, filed
2026-12-19T20:27:57Z by Joost de Winter, `@JoostdeWinter`, zero comments when read).
It rests on `lower_bounds_dec19_area/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/370c42de4507152cd9ab2bd7be0e33b1059e0042/lower_bounds_dec19_area)
at commit `370c42de4507152cd9ab2bd7be0e33b1059e0042` (2026-12-19T20:22:30Z, MIT; unique
commit touching the folder, `main` HEAD when fetched):

- `lower_bounds_dec19_area/` (548 tracked files inside the folder plus root `LICENSE`,
  7,627,272 bytes total, Git tree `a10a4b523eee882250e69be49a15728ab2fdc0f1`):
  `Public-comparison.csv`, `bounds.csv` (57 new area boards), `prior.csv` (32 earlier
  unpublished area boards), `improvements.csv` (60 rows), `intervals.csv` (276 rows),
  `capacity.csv` (57 rows), `SHA256SUMS` (547 entries covering every other file in the
  subtree, 547/547 verified), documentation (`README.md`, `PROOF.md`, `FAST.md`,
  `V2.md`, `TIMES.md`, `BENCHMARK.md`, `SOURCES.md`, `lines/Proof.md`), Python drivers
  (`replay.py`, `fast.py`, `verify.py`, `area.py`, `inputs.py`, `audit_v2.py`,
  `check_v2.py`, `quick.py`, `selftest.py`, `lines/verify.py`), C++17 area verifiers
  (`v2src/`, `fastsrc/`, `src/`), C++17 line verifiers (`lines/{check,original}.cpp`),
  89 area density grids (`data/`), 89 prepaid allowance schedules (`allowances/`),
  archived v1/v2 receipts (`logs/`, `benchmark/fast/`, `measurements/roots/`), and 7
  line-charge witnesses (`lines/data/`).

The issue makes four claim groups for unit squares with unrestricted rotations and
disjoint interiors:

- **A, 89 strict area-density lower bounds.** Counts `325–350` (26), `362–390` (29),
  `401–431` (31), `455`, `628`, and `731`.
- **B, one new strict line-measure lower bound and six strictness upgrades.** New strict
  bound $s(351) > 18.898$, plus upgrading six non-strict `#1330` line bounds
  ($352, 353, 391, 392, 432, 433$) from `>=` to `>` at unchanged decimals via Hakan
  Karakuş’s nonintegral-board aligned-tile perturbation
  ([#1333](review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md)).
- **C, four strict lower bounds by square deletion.** $s(456) > 21.475$ (from 455),
  $s(629) > 25.174$ (from 628), and $s(732), s(733) > 27.145$ (from 731). With the
  accepted upper bound of [#1332](review-2026-12-19-de-winter-1332-n678-n731-upper.md),
  this brackets $27.145 < s(731) \le 27.523850947699$.
- **D, unused-area corollary through $k = 20$.** $s(n)^2 > n + 49/8$ for all 96 counts
  with $18 \le k \le 20$ and $k^2 < n \le (k + 1)^2 - 7$ (and, combining with the 180
  counts of
  [#1325](review-2026-12-19-de-winter-1325-k2-minus-7-15-to-18-and-lower-bounds.md) and
  the exact values $s(354) = 19, s(393) = 20, s(434) = 21$ from
  [#1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md) and
  [#1331](review-2026-12-19-vachharajani-1331-k2-minus-7-family.md), all 276 counts for
  $9 \le k \le 20$).

**Reviewed at:** standing `main` commit `fbbc7b0810a7c4bb8a9596c3b2d3ffaa9a38e85e` and
published witness partition `corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`).

**Reviewer:** Gemini (Antigravity blind Stage 4 review lane, Lane L). The issue,
`README.md`, and `SOURCES.md` state “GPT-6.3 Astra did the work”, C++ headers credit
OpenAI ChatGPT and Codex, and commit `370c42de4507` carries a
`Co-Authored-By: Claude Opus 5.5` trailer (see finding F1); this reviewer is of a
different model family from both.
This review is read-only on the repository and modifies no frontier or registry file;
receipts and custody digests are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: `V3/C3` — confirmed across all 94 raised strict lower bounds (89 area, 1
line, 4 by deletion), all 6 strictness upgrades of `#1330`, and the $s(n)^2 > n + 49/8$
corollary for $18 \le k \le 20$ (276 counts for $9 \le k \le 20$ given `#1325`, `#1330`,
and `#1331`).**

No mathematical, algorithmic, or numerical soundness defect was found in any verifier or
certificate.

- **Complete 96-proof local replay passed from source.** Every C++17 verifier
  (`v2src/cover.cpp`, `lines/check.cpp`, `lines/original.cpp`) compiled with zero
  warnings under `-Wall -Wextra -fsanitize=undefined -O2`. Running
  `replay.py --cxx clang++ --jobs 4` replayed all **89 area certificates** (7,476
  angular roots, 461,526,141 nodes, 257,498,205 leaves) in **577.46 s wall** (2,264.08
  CPU s) and all **7 supporting line certificates** (538,176 roots, 87,530,547 visits)
  in **120.09 s wall** (448.14 CPU s) — **697.55 s wall** (2,712.22 CPU s / 0.75339
  CPU-hours) total, ending with `COMPLETE 89 area proofs and 7 supporting line proofs.`
- **89/89 byte-for-byte area receipt reproducibility.** Every fresh v2 area receipt
  generated on Apple M1 Pro (`arm64`, Apple clang 21.0.0) matched the producer’s
  archived Linux/GCC 14.2 receipt in `measurements/roots/*.txt` byte for byte.
- **Dual-checker UBSan verification and 8/8 negative mutants.** The new line certificate
  $n = 351$ passed full replay under `-fsanitize=undefined` on **both**
  `lines/check.cpp` and `lines/original.cpp` (`80,143` roots, `8,762,897` visits, depth
  `46`). Independent rational polygon clipping passed 55,295 v2 poses
  (`check_v2.py --sanitize`) and 26,475 v1 poses (`selftest.py --sanitize`) under UBSan,
  and 8/8 independent negative/mutant controls were strictly rejected.
- **Clean-room table and frontier audit.** Independent exact `Fraction` recomputation
  verified all 89 area density integrals, all 89 prepaid allowance schedules, all 7 line
  budgets, all 100 rows of `Public-comparison.csv`, and all 276 rows of `intervals.csv`.
  Every bound lies strictly below standing `main`’s verified upper bound in
  `corpus/n-325-1024/witnesses/v1/manifest.json` (0/100 contradictions; tightest gap
  `0.025` at $n = 392$) and strictly above standing `main`’s universal lower bounds
  (`T-083` Karakuş verified and `T-180` Hosono reported).

### Top 10 direct increases and monotonicity consequences

The 90 direct increases over `#1290` / `#1330` span `0.016358` ($n = 337$) to
`0.0509992` ($n = 628$) with median `0.027311`, matching the issue summary identically:

| $n$ | New strict LB | Earlier public LB | Increase | Standing `main` UB | Gap to UB | Basis |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 628 | $> 25.174$ | $> 25.1230008$ | $0.050999$ | $25.535534$ | $0.361534$ | area |
| 330 | $> 18.336$ | $> 18.291196275$ | $0.044804$ | $18.687653$ | $0.351653$ | area |
| 333 | $> 18.418$ | $> 18.373279113$ | $0.044721$ | $18.765425$ | $0.347425$ | area |
| 371 | $> 19.422$ | $> 19.378302024$ | $0.043698$ | $19.776424$ | $0.354424$ | area |
| 414 | $> 20.502$ | $> 20.461447287$ | $0.040553$ | $20.861534$ | $0.359534$ | area |
| 373 | $> 19.473$ | $> 19.434111906$ | $0.038888$ | $19.832326$ | $0.359326$ | area |
| 336 | $> 18.498$ | $> 18.45941032$ | $0.038590$ | $18.854837$ | $0.356837$ | area |
| 370 | $> 19.3972$ | $> 19.359194156$ | $0.038006$ | $19.749573$ | $0.352373$ | area |
| 335 | $> 18.47$ | $> 18.432232412$ | $0.037768$ | $18.828427$ | $0.358427$ | area |
| 374 | $> 19.498$ | $> 19.460460727$ | $0.037539$ | $19.857690$ | $0.359690$ | area |
| 456 | $> 21.475$ | $> 21.463056915$ | $0.011943$ | $21.846667$ | $0.371667$ | deletion (455) |
| 629 | $> 25.174$ | $> 25.147641351$ | $0.026359$ | $25.566006$ | $0.392006$ | deletion (628) |
| 731 | $> 27.145$ | $> 27.122168$ | $0.022832$ | $27.523851$\* | $0.378851$ | area |
| 732 | $> 27.145$ | $> 27.122168$ | $0.022832$ | $27.535534$ | $0.390534$ | deletion (731) |
| 733 | $> 27.145$ | $> 27.1321103$ | $0.012890$ | $27.565624$ | $0.420624$ | deletion (731) |

\*From accepted [#1332](review-2026-12-19-de-winter-1332-n678-n731-upper.md)
($27.523850947699$); `manifest.json` on `main` holds `27.525117` (gap `0.380117`).

### Supporting line certificates (1 new bound + 6 strict upgrades of `#1330`)

| $n$ | $k$ | Side $L$ | $b$ | Threshold $T$ | Cost $C$ | Margin | Roots | Visits (macOS / Linux) | Depth | Status |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| 351 | 19 | $18.898$ | 2 | 999,996,248 | 350,998,682,928 | 120 | 80,143 | 8,762,897 / 8,762,855 | 46 | PASS (new, +0.01798; dual UBSan) |
| 352 | 19 | $18.932$ | 1 | 999,819,926 | 351,936,613,632 | 320 | 68,607 | 4,621,499 / 4,621,495 | 31 | PASS (strict upgrade of `#1330`) |
| 353 | 19 | $18.971$ | 1 | 999,845,693 | 352,945,529,596 | 33 | 68,607 | 17,384,369 / 17,384,383 | 37 | PASS (strict upgrade of `#1330`) |
| 391 | 20 | $19.936$ | 1 | 999,838,993 | 390,937,045,912 | 351 | 75,712 | 5,107,287 / 5,107,293 | 30 | PASS (strict upgrade of `#1330`) |
| 392 | 20 | $19.975$ | 1 | 999,857,814 | 391,944,262,856 | 232 | 75,712 | 21,481,434 / 21,481,414 | 37 | PASS (strict upgrade of `#1330`) |
| 432 | 21 | $20.939$ | 1 | 999,870,734 | 431,944,156,936 | 152 | 84,700 | 7,170,456 / 7,170,470 | 28 | PASS (strict upgrade of `#1330`) |
| 433 | 21 | $20.974$ | 1 | 999,885,112 | 432,950,253,228 | 268 | 84,700 | 23,002,605 / 23,002,599 | 50 | PASS (strict upgrade of `#1330`) |

## Mathematical and Code Audit

Every Python driver (`replay.py`, `fast.py`, `verify.py`, `area.py`, `inputs.py`,
`audit_v2.py`, `check_v2.py`, `selftest.py`, `lines/verify.py`) and every C++17 source
and header in `v2src/` and `lines/` was read line by line.

### 1. Prepaid symmetric shortfall allowance (`replay.py`, `v2src/spatial.hpp`, `v2src/translations.hpp`)

- **Separation and reflection counting (`V2.md` §1, `PROOF.md` §1).** Reflect each
  packing tile’s center into $[0, L/2]^2$ via one of the 4 midline reflections (before
  the optional transpose that normalizes tilt into $[0, \pi/4]$) and assign it to bin
  $(i, j) = (\lfloor 3x/2 \rfloor, \lfloor 3y/2 \rfloor)$. Each half-open bin has
  diameter $2\sqrt{2}/3 < 1$, so for each of the 4 reflection maps at most one tile
  center lands in $(i, j)$ — at most 4 tiles total per ordered bin.
  Because the allowance schedule is verified symmetric ($d_{ij} = d_{ji}$), the optional
  transpose does not change a tile’s bin credit, so
  $\sum_{a=1}^n (p + d_{i_a', j_a'}) \le np + 4 \sum_{i,j} d_{ij}$.
- **Exact budget and conservative lookup.** `replay.py:budget` enforces
  $0 \le p < M = 2^{48}$, $0 < d_{ij} < M - p$, $0 \le i, j < 32$, uniqueness, exact
  symmetry, and $A + (np + 4\sum d_{ij})/M < n$ strictly in exact `Fraction` arithmetic
  (smallest v2 residual margin: `6.863e-5` at $n = 362$ in `bounds.csv` and `2.292e-9`
  at $n = 330$ across all 89 boards).
  `v2src/spatial.hpp:credit(Box)` takes the minimum of `allowance[x][y]` over the entire
  closed bin rectangle `[first..last] × [low..high]` (inclusive of both endpoints) and
  adds `base_credit` once; neither `fast_decide` nor `shared` ever passes `credit(b)`
  into child `inherited` mass.
  Every root must finish with `least >= M` and zero `D ` debit lines
  (`read_log(..., rule=0)`).

### 2. Version 2 area-density verifier (`v2src/`)

- **Single-face affine support (`v2src/affine.hpp`).** For angular enclosure
  $\lvert\sin\delta\rvert \le \eta \le 1/200$ and
  $\lambda = (1 + \sin\delta/\eta)/2 \in [0, 1]$, displacements in $[-2G, 2G]^2$ incur
  rounding error at most $4G$, covered by $K = (G/2 - 4)G$. On the single active face,
  $(2\lambda - 1)J \le -\text{lo} + \lambda(\text{lo} + \text{hi})$ yields an affine
  slack $z(p, q, \lambda)$; the chord over $[l, R]$ (using the exact convex-region
  tangent $P(z) = t(2z - t)/\lvert AB\rvert$ when $l < \min(X, Y)$) is rounded downward
  via exact signed floor shifts `floor_shift(..., 48)` with
  $b_0 = \min(\text{bot}, \text{top} - \lceil kD/M \rceil)$ and checked against
  per-column overflow budgets `lim`.
- **Two adjacent edges (`v2src/corner.hpp`).** All four adjacent-face masks
  (`3, 6, 12, 9`) were verified by hand for coordinate rotation, axis swap (`swap`), and
  exact signs of $(ix, iy, it)$ and $(jx, jy, jt)$. At height
  $y \in [0, t] \subseteq [0, h]$, the retained horizontal overlap is bounded below by
  $\min(w, (z - by)/a) + \min(0, (s - ay)/b)$; integrating each term gives a globally
  concave piecewise quadratic $F(u)$ evaluated with exact 128-bit outward-rounded
  arithmetic (guarding `b >= G/6` and negative lower endpoints).
  Both affine minorants share $(p, q, \lambda)$ and are summed and budget-checked before
  accumulation.
- **Shallow-tilt normalized slope (`v2src/tangent.hpp`, `v2src/translations.hpp:353`).**
  Active when central $\sin\theta_0 \le 1/20$. Rotating the single active face to $+X$
  yields $A_\lambda X + B_\lambda Y \le K$ with $A_0, A_1 \ge G/2$. Interpolating the
  inward-rounded endpoint lines $GX + m_j Y \le k_j$
  ($k_j = \lfloor GK/A_j\rfloor - 2G$, covering
  $\lvert m_j - GB_j/A_j\rvert \cdot \lvert Y\rvert < 2G$) with the common parameter
  $\rho = \lambda A_1 / ((1 - \lambda)A_0 + \lambda A_1) \in [0, 1]$ gives a sufficient
  cut at every pose. The clipped integral over $[0, L]$ is concave in $(p, q)$ at fixed
  $\rho$ and concave in $\rho$ at fixed $(p, q)$, so the trilinear combination of its 8
  exact vertex integrals (handling $m > 0$, $m < 0$, and $m = 0$ cleanly, and guarding
  `bb == 0` via `mid > 0` before `mid / bb`) lower-bounds the area using scale
  $M / (2G^3) = 2^{-43}$ and exact signed floor shifts.
- **Base geometry (`v2src/geometry.hpp`, `v2src/batch.hpp`).** Byte-identical to the
  audited `#1325` `geometry.hpp` (`b72e729a88e84a43`) and `batch.hpp`
  (`54eea30a5ebe494e`); 84 trisected roots cover
  $\tan(\theta/2) \in [0, 167/400] \supset [0, \sqrt{2} - 1]$
  (`static_assert(567*567 >= 2*400*400)`), and `inputs.py` matches `area.py` byte for
  byte on all 89 boards (`selftest.py`).

### 3. Strict line-measure verifier (`lines/Proof.md`, `lines/verify.py`, `lines/{check,original}.cpp`)

- **Strict inequality for nonintegral $L$ (`lines/Proof.md` §1).** Both
  `lines/verify.py` and `lines/check.cpp` enforce $0 < d < 2G/r < G$ so $L = k - d/G$ is
  strictly nonintegral, with pure 1D length measures on axis-parallel segments (zero
  point atoms and zero selectors).
  Translating each axis-aligned tile $(a, b)$ by $\epsilon(\eta(a), \eta(b))$ with
  $\eta(x) = -1$ if $x - L \in \mathbb{Z}$ and $+1$ otherwise keeps every tile in
  $[0, L]^2$ (since $\eta(0) = +1$ and $\eta(L - 1) = -1$), preserves
  interior-disjointness of aligned pairs while moving every aligned edge off the finite
  set of charged lines (zero shared mass), and drives aligned–tilted overlap mass to $0$
  by dominated convergence; multiplicity counting gives $nT \le C + o(1)$, contradicting
  $C < nT$, and compactness yields $s(n) > L$.
- **Exact arithmetic and `b = 2` gap bisection.** At $n = 351$, $b = 2$ bisects each
  period’s gap width $d/2 = 51{,}000{,}000$; knot palindromicity ($X_q + X_{m-q} = N$),
  strict monotonicity, row factorization recovery, reflection symmetry, and
  upward-rounded line cost $C = 2\sum \lceil r w_{ij}(X_{j+1} - X_j)/G \rceil$ are
  asserted in both Python and C++. Both `check.cpp` (with 64-bit `ShortList` widening to
  `__int128_t` at $2^{62}$) and `original.cpp` (pure `__int128_t`) passed UBSan with
  zero findings.

### 4. Unused-area corollary ($s(n)^2 > n + 49/8$)

Clean-room exact `Fraction` evaluation over all 276 entries of `intervals.csv`
($9 \le k \le 20$, $k^2 < n \le (k + 1)^2 - 7$) confirms $L^2 - n > 49/8 = 6.125$
throughout:

- $k = 18$ (30 counts, `325–354`): minimum `245009/40000 = 6.125225` at $n = 346$.
- $k = 19$ (32 counts, `362–393`): minimum `153173321/25000000 = 6.12693284` at
  $n = 389$.
- $k = 20$ (34 counts, `401–434`): minimum `612654081/100000000 = 6.12654081` at
  $n = 406$ (giving $s(n)^2 - n > 6.12654081$ across all 66 counts of
  $k \in \{19, 20\}$, strict at $406$ because $s(406) > 20.3009$).
- Combined with `#1325` ($9 \le k \le 17$, global minimum `6.1251737624187241` at
  $n = 104$) and `#1330`/`#1331` ($s(354) = 19, s(393) = 20, s(434) = 21$), all 276
  counts satisfy $s(n)^2 > n + 49/8$.

## Non-Blocking Findings

- **F1 (AI-authorship disclosure mismatch, non-blocking).** Issue `#1344`, `README.md`,
  and `SOURCES.md` credit “GPT-6.3 Astra”, while commit `370c42de4507` carries a
  `Co-Authored-By: Claude Opus 5.5` trailer (matching the pattern noted in `#1290`,
  `#1325`, and `#1330`). Does not affect mathematical validity or reviewer independence.
- **F2 (Non-stable `std::sort` tie-breaking on macOS `libc++`, non-blocking).**
  `lines/check.cpp:521` and `lines/original.cpp:309` sort row segments by `a.l < b.l`
  without a secondary tie-breaker on `a.r`. Between macOS `libc++` and Linux
  `libstdc++`, equal-`l` segment order shifts greedy mixed-sign selection in
  `Sums::lower()` by `+42, +4, -14, -6, +20, -14, +6` visits across the 7 line proofs
  (out of 4.6M–23.0M visits each), with identical root counts, identical max depths, and
  zero soundness impact.
  Unlike `#1330`’s `check40.py`, `lines/verify.py` does not assert exact visit equality,
  so `replay.py` succeeds out of the box on macOS.
- **F3 (`replay.py` stdout omits `n = 456` deletion line, non-blocking).** `replay.py`
  builds its `consequences` map from `improvements.csv` (`629, 732, 733`), so its final
  output prints `PASS ... by deletion` for those three counts but not for `n = 456`
  (whose source `n = 455` sits in `prior.csv` rather than `bounds.csv`, though
  `Public-comparison.csv` lists `456` via `certificate_n = 455`). Board `455` itself
  passes full geometric replay (`s(455) > 21.475`), making $s(456) \ge s(455) > 21.475$
  immediate.

## Replay Receipts and Negative Controls

Host: Apple M1 Pro (`arm64` macOS, Apple clang 21.0.0, 4 workers via `--jobs 4`).

- **Build checks (`-Wall -Wextra -fsanitize=undefined -O2 -UNDEBUG`):** 0 warnings on
  `v2src/cover.cpp`, `lines/check.cpp`, and `lines/original.cpp`.
- **Full local replay (`replay.py --cxx clang++ --jobs 4 --logs ...`):**
  `COMPLETE 89 area proofs and 7 supporting line proofs.` in **697.55 s wall** /
  **2,712.22 CPU s** (`0.75339` CPU-hours):
  - 89 area proofs: 7,476 angular roots, 461,526,141 nodes, 257,498,205 leaves, 577.46 s
    wall / 2,264.08 CPU s; **89/89 fresh receipts byte-identical** to
    `measurements/roots/*.txt`.
  - 7 line proofs: 538,176 roots, 87,530,547 visits, 120.09 s wall / 448.14 CPU s; all 7
    pass with 0 failures.
- **UBSan cross-checks and rational tests:**
  - `lines/verify.py --n 351 --jobs 4 --sanitize` (`check.cpp`): PASS (`80,143` roots,
    `8,762,897` visits, depth `46`).
  - `lines/verify.py --n 351 --jobs 4 --original --sanitize` (`original.cpp`): PASS
    (`80,143` roots, `8,762,897` visits, depth `46`).
  - `check_v2.py --sanitize`: PASS 55,295 rational clips (15,490 normalized slope,
    11,715 one-side, 28,090 two-side; 47,412 positive estimates).
  - `selftest.py --sanitize`: PASS 26,475 v1 rational clips, 89/89 identical inputs, and
    4 malformed-receipt controls.
  - `tests/v2smoke.py`: PASS 5 UBSan area roots (`388 r3`, `362 r11`, `426 r35`,
    `628 r7`, `731 r75`) matching archived records plus schedule/zero-credit rejections.
- **Independent negative / mutant controls under UBSan (8/8 rejected):**
  - `1344-M1` (`data/731.txt` densities $\times 99/100$): `v2src/cover.cpp` rejected
    (`exit 1`, retried original traversal, `Undecided root 0`).
  - `1344-M2` (`data/731.txt` side $L \times 1.005$): `v2src/cover.cpp` rejected
    (`exit 1`, `Undecided root 0`).
  - `1344-M3a` (`allowances/362.txt` `base_credit` $+ 10^{12}$): `replay.py:budget`
    rejected (`ValueError: nonpositive proof margin`).
  - `1344-M3b` (`allowances/731.txt` single off-diagonal $+1$): `replay.py:budget`
    rejected (`ValueError: asymmetric allowances`).
  - `1344-M4a` & `1344-M4b` (`lines/data/351/lines.txt` weights $\times 99/100$): both
    `lines/check.cpp` and `lines/original.cpp` rejected (`exit 1`, `UNDECIDED 0 0 0`).
  - `1344-M5` (`lines/data/351` threshold $T + 500{,}000$): `lines/check.cpp` rejected
    (`exit 1`, `UNDECIDED 0 0 0`).
  - `1344-M6` (`lines/data/351/lines.txt` entry `[0][0] + 1`): `lines/check.cpp`
    rejected (`SIGABRT`, reflection-symmetry assertion at `check.cpp:536`).

## Custody Digests

Commit `370c42de4507152cd9ab2bd7be0e33b1059e0042`, subtree `lower_bounds_dec19_area/`
Git tree `a10a4b523eee882250e69be49a15728ab2fdc0f1` (549 files including root `LICENSE`,
7,627,272 bytes; 547/547 `SHA256SUMS` entries verified; root and folder `LICENSE`
identical MIT). Key SHA-256 prefixes (full digests retained in the lane custody log
outside Git under OR-18):

- `LICENSE`: `324f918c18cdddf7` · `SHA256SUMS`: `b8a7c5143eb1aa73` ·
  `Public-comparison.csv`: `931fc2964f5c0ea5`
- `bounds.csv`: `e4b6b26001c43b33` · `prior.csv`: `1a2c273f4176553b` ·
  `improvements.csv`: `c002f06beb1cdade` · `intervals.csv`: `c9bfeec13ade5db0`
- `replay.py`: `376c771863ad5c3a` · `fast.py`: `ea8c2854430c0981` · `verify.py`:
  `9ece80136018b8d9` · `area.py`: `2f8554e0e15cb726` · `inputs.py`: `8afde8668e366dd2`
- `v2src/cover.cpp`: `7732b4c7fa921879` · `v2src/batch.hpp`: `54eea30a5ebe494e` ·
  `v2src/geometry.hpp`: `b72e729a88e84a43` · `v2src/spatial.hpp`: `f750fe8124cc5755`
- `v2src/affine.hpp`: `737a52e6d5ae5993` · `v2src/corner.hpp`: `40708e964a3d5534` ·
  `v2src/tangent.hpp`: `9464218d6ffdf274` · `v2src/translations.hpp`: `929e4137ea2429aa`
- `lines/verify.py`: `959e3e5feb4527c2` · `lines/check.cpp`: `1847e6c8b8ce0439` ·
  `lines/original.cpp`: `c5cc6cb6c318f8d8` · `lines/Proof.md`: `cd6247ace2983141`

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
