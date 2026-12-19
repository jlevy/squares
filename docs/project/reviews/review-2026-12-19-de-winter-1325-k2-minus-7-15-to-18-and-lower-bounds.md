# Joost de Winter’s Exact Values $s(k^2 - 7) = k$ for $15 \le k \le 18$ and 205 Raised Lower Bounds Below 325 (#1325): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1325](https://github.com/jlevy/squares/issues/1325) (“Exact values s(218) = 15, s(249)
= 16, s(282) = 17, s(317) = 18, and raised lower bounds for 205 counts below 325”, filed
2026-12-18T07:44:07Z by Joost de Winter, `@JoostdeWinter`, zero comments when read).
It rests on `lower_bounds_dec18/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5/lower_bounds_dec18)
at commit `294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5` (2026-12-18T07:32:48Z, MIT). Commit
comparison against `3448143e4577` (referenced from #1333) confirms `3448143e4577`
modified zero files under `lower_bounds_dec18/`;
`294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5` is the unique commit touching the folder:

- `lower_bounds_dec18/` (725 files inside the folder plus root `LICENSE`, 15,783,579
  bytes total, Git tree `531214130e72f12bab0b32ae6b5234d26f87b7bc`): `bounds.csv`,
  `charges.csv`, `catalog.csv`, `comparison.csv`, `SHA256SUMS` (724 entries, all
  verified), `Seven-Deletions.pdf`, `PROOF.md`, `CHARGES.md`, 4 Python drivers
  (`verify.py`, `lineproof.py`, `charge.py`, `area.py`), 7 C++17 verifier files
  (`src/{charges.cpp,replay.cpp,cover.cpp,batch.hpp,geometry.hpp,spatial.hpp,translations.hpp}`),
  8 charge certificates (`charges/`), and 645 area witnesses (`witnesses/`).

The issue makes three claim groups for unit squares with arbitrary rotations and
disjoint interiors:

- **A, four exact values ($15 \le k \le 18$).** $s(218) = 15$, $s(249) = 16$,
  $s(282) = 17$, and $s(317) = 18$, via line-only charge certificates verified by two
  distinct C++17 implementations (`src/charges.cpp` and `src/replay.cpp`). Together with
  Hakan Karakuş’s $11 \le k \le 14$
  ([#1333](review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md)), de Winter’s
  $19 \le k \le 33$ ([#1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md)),
  and Poojan Vachharajani’s $k \ge 19$ family
  ([#1331](review-2026-12-19-vachharajani-1331-k2-minus-7-family.md)), these settle
  $s(k^2 - 7) = k$ for every $k \ge 11$.
- **B, 205 raised lower bounds below 325.** 202 strict lower bounds (`>`, area-density
  certificates) and 3 weak lower bounds (`>=`, shortened-board charge certificates:
  $s(58) \ge 7.975$, $s(162) \ge 12.975$, $s(189) \ge 13.992$). Note that $n = 162$ and
  $n = 189$ (as well as 42, 57, 74, 93, 114, 137) are superseded by Hakan Karakuş’s
  stronger bounds and exact values in
  [#1333](review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md).
- **C, unused-area corollaries.** $s(n)^2 > n + 6.125$ for all 180 counts
  $k^2 < n \le (k+1)^2 - 7$ ($9 \le k \le 17$), and $s(n)^2 > n + 6$ for
  $66 \le n \le 74$.

**Reviewed at:** standing `main` commit `d20bb6ff6ac50465e5254005d04acd56bcd63550`.

**Reviewer:** Gemini (Antigravity blind Stage 4 review lane, Lane H). The issue states
“GPT-6.3 Astra did the work”, C++ headers credit OpenAI ChatGPT and Codex, and commit
`294c1eb0da3b` carries a `Co-Authored-By: Claude Opus 5.5` trailer; this reviewer is of
a different model family.
This review is read-only on the repository and changes no frontier, `results.yaml`, or
`evidence.yaml` record; receipts and custody digests are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: `V3/C3` — confirmed across all 209 claims (4 exact values, 202 strict lower
bounds, 3 weak lower bounds) and both unused-area corollaries, reproduced in full with
the producer’s audited code plus independent clean-room verification of all file
digests, all 8 charge budgets, and all 209 table comparisons against standing `main`.**

No mathematical, algorithmic, or numerical defect was found.
Every Python driver and every C++17 source and header file in `lower_bounds_dec18/` was
read in full. All 4 exact certificates passed both primary (`charges.cpp`) and secondary
(`replay.cpp`) checkers under full `-fsanitize=undefined`; representative selector
(`n = 58`) and area (`n = 271`) proofs also passed under full `-fsanitize=undefined`;
the complete 209/209 suite passed from scratch in 1,431.88 s wall time on 4 cores; and
3/3 negative mutant controls were rejected.

### Exact values ($15 \le k \le 18$) and weak charge bounds

| $n$ | $k$ | Claim | Standing `main` LB | Scale $G$, res. $r$ | Target $T$ | Total cost $L+S+P$ | Margin | Primary / Cross UBSan |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 218 | 15 | $s(218) = 15$ | $14.937202$ | $997{,}920{,}000$, 14 | 997,699,676 | 217,498,202,384 | 326,984 | PASS 121.9s / 296.3s |
| 249 | 16 | $s(249) = 16$ | $15.941142$ | $997{,}920{,}000$, 12 | 997,471,148 | 248,369,942,540 | 373,312 | PASS 88.3s / 148.3s |
| 282 | 17 | $s(282) = 17$ | $16.944616$ | $10^9$, 10 | 999,742,500 | 281,927,280,140 | 104,860 | PASS 56.7s / 101.5s |
| 317 | 18 | $s(317) = 18$ | $17.947702$ | $10^9$, 10 | 999,461,168 | 316,828,714,992 | 475,264 | PASS 54.3s / 75.3s |
| 58 | 8 | $s(58) \ge 7.975$ | $7.951825$ | $10^9$, 10 | 997,749,310 | 57,869,373,036 | 86,944 | PASS 13.8s (UBSan) |
| 162 | 13 | $s(162) \ge 12.975$ | $12.933693$ | $997{,}920{,}000$, 12 | 997,645,770 | 161,618,371,768 | 242,972 | PASS 7.7s (full suite)\* |
| 189 | 14 | $s(189) \ge 13.992$ | $13.932695$ | $997{,}920{,}000$, 14 | 997,650,306 | 188,555,624,412 | 283,422 | PASS 16.5s (full suite)\* |

\*Superseded on `main` registration by
[#1333](review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md)’s exact values
$s(162) = 13$ and $s(189) = 14$. Note `charges.csv` also contains an eighth charge
certificate (`charge136`, $s(136) \ge 11.921$, margin 203,904), whose budget verified
cleanly in our clean-room audit; `bounds.csv` selects a stronger strict area proof for
$n = 136$.

### Comparison against standing `main` (`d20bb6ff6a`)

Checked exhaustively across all 209 rows of `bounds.csv` (`cleanroom_1325_and_main.py`):

- All **209 / 209** counts are `open` on standing `main`.
- All **209 / 209** claims strictly exceed `main`’s verified lower bound (every row in
  `bounds.csv` uses a direct proof at its own count: 209 direct, 0 borrowed via border
  implication).
- **0 / 209** claims exceed `main`’s upper bound; equality with `main`’s upper bound
  holds at **exactly** the 4 exact values $218, 249, 282, 317$.
- Largest strict improvements over
  [#1290](review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md) (and over
  `main`): $n = 271$ ($> 16.66826577$, $+0.052021$ over #1290, $+0.060256$ over `main`),
  $n = 159$ ($> 12.87143165$, $+0.052017$ over #1290, $+0.063298$ over `main`), and
  $n = 134$ ($> 11.8523591$, $+0.051888$ over #1290, $+0.069909$ over `main`).
- Registration note when landing #1325 alongside
  [#1333](review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md) and
  [#1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md): 8 counts overlap
  with #1333 ($42, 57, 74, 93, 114, 137, 162, 189$), and #1333 strictly dominates #1325
  on all 8; at $n = 58$, #1330 raises the weak bound further to $s(58) \ge 7.98035$. The
  remaining 200 counts of #1325 (including the 4 exact values $218, 249, 282, 317$) are
  uncontested.

## Mathematical and Code Audit

### 1. Line, point, and directional-selector charge verifier (`charge.py`, `charges.cpp`, `replay.cpp`)

- **Strict vs. weak endpoint discipline.** Because line, point, and selector measures
  concentrate on sets of area zero, closed tiles touching along a shared edge could
  double-count charges at side $L$. The dilation argument (`CHARGES.md`, Section 1)
  dilates any packing on side $l < L$ by $L/l > 1$, making closed tiles pairwise
  disjoint and proving $s(n) \ge L$. `lineproof.py` enforces `relation == '='` only when
  `shorten == 0` and $n = k^2 - 7$ (matching the $k \times k$ grid upper bound), and
  `'>='` whenever `shorten > 0` ($n = 58, 162, 189$).
- **Exact budget accounting.** Clean-room arbitrary-precision recomputation of all 8
  entries in `charges.csv` matches every `line_cost`, `selector_cost`, `point_cost`,
  `threshold`, and `margin` to the exact integer.
  On integer boards (`shorten == 0`), $X_{j+1} - X_j = G/r$, so the ceiling in
  $2\sum_{i,j}\lceil r w_{ij}(X_{j+1} - X_j)/G \rceil$ is exact ($2\sum w_{ij}$). Every
  point seed ($n = 189$) and directional-selector seed ($n = 58$) is charged 8 times
  with multiplicity under the dihedral symmetries.
- **Primary geometric checker (`src/charges.cpp`).** Audited all 499 lines:
  - Uses signed 64-bit (`int64_t`) and 128-bit (`__int128_t`) arithmetic with outward
    rounding: `sqroot` corrects `sqrt(double)` by exact squaring loops; `s, w, f, r`
    round down and `R` rounds up; `right` uses the exact curvature loss
    $\lceil\max(0, y_z + G/4)\Delta^2 / (4 D^2)\rceil$ and exact $1/t$ tangent /
    concave-secant bounds; vertical lines transpose axes and swap reaches on matching
    vertex indices `m`.
  - Wall cut $c \le (1 + \sigma - b')/(2\sigma(1+\sigma))$ rounds down validly.
  - Point credits (`loadpoints`) test all four cell corners against the closed inscribed
    disk radius $H = G/2$ (`W(p)*p + W(q)*q <= W(H)*H`), sound for pairwise disjoint
    closed tiles under dilation.
  - Directional selectors (`loadselectors`, `Quick`, `Rail`, used at $n = 58$): the
    12-knot piecewise linear prescription and its $D_4$ dihedral transform
    $q'(v) = q(A^\top v) + b \cdot v$ are exact.
    For fixed knot $z$, the projected half-width
    $\rho(z, t) = (1 + zt + \lvert z - t \rvert)/(2\sqrt{1+t^2})$ is decreasing for
    $t \le z$ and unimodal (derivative sign $(1+z) - (1-z)t$, no interior minimum) for
    $t \ge z$, so checking the two tilt endpoints plus $s(a)/2$ at crossings and at the
    moving break $z = t$ (`Rail`) is sound.
  - Zero-tilt limit (`t = 0`) is handled by compactness and reverse Fatou for closed
    tile charges and closed selector inequalities (`CHARGES.md`, Section 6).
- **Secondary independent checker (`src/replay.cpp`, `--cross`).** Audited all 290
  lines: uses independent slope denominator $P = 40 \cdot 2^{18}$ (vs.
  $D = 2^{24}$), pure integer bisection `Level(t)`, monotone-stack layer decomposition
  `factor()`, distinct slope cuts $\{0, 1/40, 1/20, 3/40, 1/5, 7/20, 1/2, 3/4, 1\}$,
  positive-sum signed subset selection, and asserts the binary-forest completeness
  identity $2(\text{leaves} + \text{empties}) = \text{visits} + \text{roots}$.

### 2. Area-density verifier (`area.py`, `cover.cpp`, `batch.hpp`, `geometry.hpp`, `spatial.hpp`, `translations.hpp`)

Audited all 1,210 lines across the 5 C++ files and `area.py`:

- **Strict lower bounds.** Nonnegative piecewise-constant area densities integrate
  strictly below $n$ over $\mathbb{R}^2$ (verified in exact `Fraction` arithmetic in
  `area.py`, including concentric frame shift $F \ge L$ paying for all mass outside
  $[0, L]^2$). Shared tile boundaries have 2D Lebesgue measure zero, so certifying
  $\int_Q f \ge 1$ for every closed unit square $Q \subseteq [0, L]^2$ rules out side
  $L$; attainment by compactness yields $s(n) > L$.
- **Angle coverage (`cover.cpp`, `batch.hpp`).** 84 trisected roots at $b = 200$ cover
  $t = \tan(\theta/2) \in [0, 167/400] \supset [0, \sqrt{2}-1]$
  (`static_assert(567*567 >= 2*400*400)`). The tightened angle-error bound
  $\lvert\sin\delta\rvert \le \frac{2\lvert t - a/b\rvert}{1 + t a/b}$ rounds upward in
  128-bit integer arithmetic (`batch.hpp:12-14`).
- **Inward polygon and clipping (`geometry.hpp`, `spatial.hpp`).** `fill_edges` verifies
  all 8 lattice octagon vertices against the exact inner-polygon inequalities and checks
  strict counterclockwise convexity by `cross > 0`. `short_clip` reserves threshold
  $K = (G/2 - 4)G$ covering rounding error $\le \lvert x\rvert + \lvert y\rvert \le 4G$
  on $[-2G, 2G]^2$, falling back to exact Green’s-theorem integration `green_clip`
  whenever $> 1$ cut is active or sign straddles zero.
- **Brunn–Minkowski and grouped translations (`geometry.hpp`, `translations.hpp`).**
  Both the two-triangle PSD Gram minorant $2\min_j (H_0 z)_j - z^\top H_0 z$ and the
  four-corner grouped affine minorant $q(2v_j - q) \le v_j^2$ (with safe negative floor
  `down(x, s) = -1 - ((-1 - x) >> s)` and 128-bit pre-checked 64-bit accumulation
  budgets in `assemble`) are mathematically sound.
  Any failed grouped root falls back cleanly to the ungrouped `decide` traversal
  (`batch.hpp:18-28`).
- **Border implication (`verify.py:77-86`).** $s(n) \ge \lfloor\sqrt{n}\rfloor = j$
  implies adding a border of width $t \in \mathbb{Z}_{\ge 0}$ fits at least $(2j + t)t$
  unit squares, so $m \le n + (2j + t)t$ transfers $s(m) > B$ to $s(n) > B - t$. Exact
  rational checking in `verify.py` is sound (and all 209 rows of `bounds.csv` are
  direct, $t = 0$).

## Replay Receipts and Negative Controls

Host: Apple M1 Pro (arm64 macOS, Apple clang 21.0.0, 4 workers via `--jobs 4`).

- **Exact values primary (`charges.cpp`, full `-fsanitize=undefined`):** 4/4 PASS in
  357.54 s (`218`: 67,228 roots / 6,377,458 visits; `249`: 56,700 / 4,768,632; `282`:
  44,800 / 5,477,015; `317`: 50,575 / 4,753,424).
- **Exact values secondary (`replay.cpp --cross`, full `-fsanitize=undefined`):** 4/4
  PASS in 637.21 s (`218`: 230,496 roots / 18,716,126 visits; `249`: 259,200 /
  10,727,922; `282`: 204,800 / 13,473,996; `317`: 231,200 / 10,766,056).
- **UBSan spot checks on selectors and area (`--sanitize`):** `n = 58` (directional
  selectors) PASS in 13.82 s (11,767 roots, 3,987,546 visits); `n = 271` (largest
  strict-gain area proof) PASS in 23.05 s (84 roots, 1,783,481 leaves).
- **Complete suite (`verify.py --cxx clang++ --jobs 4`):** `COMPLETE 209 claims 209
  proofs` in 1,431.88 s wall time (7 charge proofs in 93.9 s and 202 area proofs
  visiting 534,005,566 leaves across 16,968 angle roots), plus both unused-area
  corollary assertions (`s(n)^2 > n + 49/8` for 180 counts; `s(n)^2 > n + 6` for
  $66 \le n \le 74$).
- **Negative / mutant controls (3/3 rejected):**
  - `1325-A` (`charges/317/lines.txt` weights scaled by `99/100`): `charges.cpp`
    rejected (`exit 1`, `UNDECIDED 0 0 0`).
  - `1325-B` (`charges/317/points.txt` threshold raised by `+200,000`): `charges.cpp`
    rejected (`exit 1`, `UNDECIDED 10 19 0`).
  - `1325-C` (`n = 28` area densities scaled by `99/100`): `cover.cpp` (under UBSan)
    rejected (`exit 1`, retried original traversal, `Undecided root 0`).

## Custody Digests

Commit `294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5`, subtree `lower_bounds_dec18/` Git
tree `531214130e72f12bab0b32ae6b5234d26f87b7bc` (726 files including root `LICENSE`,
15,783,579 bytes; all 724 entries of `SHA256SUMS` independently verified).
Key SHA-256 prefixes (full digests retained in the lane custody log outside Git under
OR-18):

- `LICENSE`: `324f918c18cdddf7` · `SHA256SUMS`: `dde6158019532afe` · `bounds.csv`:
  `9ee9789d14cf6f7f`
- `charges.csv`: `627e8ef80348ce7d` · `catalog.csv`: `0fd4990828f30e43` ·
  `comparison.csv`: `f432f6e24706766c`
- `verify.py`: `096d6dec4cc53f90` · `lineproof.py`: `f21049349b86edbe` · `charge.py`:
  `3bbed3d95412ec8e` · `area.py`: `3248619c519275a6`
- `src/charges.cpp`: `05bfeb3964cb32e4` · `src/replay.cpp`: `7c71319bac3b57ff` ·
  `src/cover.cpp`: `83de9852ff285166`
- `src/batch.hpp`: `20f5617803192e63` · `src/geometry.hpp`: `b72e729a88e84a43` ·
  `src/spatial.hpp`: `a014d4647b5f2c67` · `src/translations.hpp`: `4d841bca7cf4053e`
- `Seven-Deletions.pdf`: `35f3848be1bbcc1e`

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
