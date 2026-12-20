# Joost de Winter’s Nine Strict Lower Bounds for Counts 112–188 and 316 (#1351): Stage 4 Mathematical Review

**Date:** 2026-12-20 UTC. **Subject:** issue
[#1351](https://github.com/jlevy/squares/issues/1351) (“Raised lower bounds for nine
counts: 112, 113, 135, 136, 160, 161, 187, 188 and 316”, filed 2026-12-20T16:44:19Z by
Joost de Winter, `@JoostdeWinter`). It rests on `eight_deletions_dec20/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f3e1105391d6889626bdf975f6d111bbdcd1a269/eight_deletions_dec20)
at commit `f3e1105391d6889626bdf975f6d111bbdcd1a269` (2026-12-20T16:27:42Z, MIT):

- `eight_deletions_dec20/` (91 tracked files inside the subtree plus root `LICENSE`, 92
  files and 6,898,441 bytes total, Git tree `498d1d1dcac6bb8ab25b738f248a2d81a6c823b4`):
  `SquareMath-Eight-Deletions.pdf` and `.tex`, `README.md`, `Issue.md`, `FAST.md`,
  `bounds.csv` (14 rows total; the 9 rows for `112, 113, 135, 136, 160, 161, 187, 188,
  316` are the scope of `#1351`, standing independently of the 5 contraction rows
  `833–953`), `eight.csv`, `SHA256SUMS` (89/89 entries verified; only `SHA256SUMS`
  itself and `.gitignore` are unlisted), Python drivers (`verify.py`, `verify_files.py`,
  `tables.py`, `check316.py`, `area/{area,rebuild,replay}.py`), C++17 area verifier
  (`area/src/{cover.cpp,batch.hpp,geometry.hpp,spatial.hpp,translations.hpp}`), 8
  derived area density grids (`area/data/*.txt`), 8 seed grids (`area/seed/*.txt`),
  archived area receipts (`area/logs/*.txt`), C++17 line verifiers
  (`line/{main,fast,cross,other}.cpp`), line-measure witnesses
  (`line/{lines.txt,fine,groups}`), and subdivision hint streams
  (`line/{branches,other}.z`).

The issue claims nine strict lower bounds $s(n) > L$ for unit squares with unrestricted
independent rotations and disjoint interiors, split into two independent groups:

- **A, eight strict rule-0 area-density lower bounds (Section 9).** Counts
  `112, 113, 135, 136, 160, 161, 187, 188` ($k^2 - 8$ and $k^2 - 9$ for
  $11 \le k \le 14$), improving the standing `#1325` endpoints by `+0.00017659` to
  `+0.00120764` and crossing $L^2 - n > 25/4$ at $n = 112$ (`6.25040049`) and
  $L^2 - n > 20/3$ at $n = 188$ (`6.66667529`).
- **B, one strict line-measure lower bound at $n = 316$ (Section 1).** $s(316) > 17.975$
  ($719/40$), raising `#1330`’s weak lower bound $s(316) \ge 17.974$ by `+0.001` and
  upgrading strictness via Hakan Karakuş’s nonintegral-board perturbation
  ([#1333](review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md)), using a weighted
  cover of 469 incompatible center cells by 183 diameter-$< 1$ sets per quadrant and two
  distinct C++17 line-geometry verifiers.

**Reviewed at:** standing `main` commit `4f4819354ee1e03fd9ff04993d6ac1384550f954`.

**Reviewer:** Gemini (Antigravity blind Stage 4 review lane).
The issue, `README.md`, `Issue.md`, and `SquareMath-Eight-Deletions.tex` state “GPT-6.3
Astra did the work”, inherited C++ headers credit OpenAI ChatGPT and Codex, and commit
`f3e1105391d6` carries a `Co-Authored-By: Claude Opus 5.5` trailer and `Claude-Session`
header (see finding F1); this reviewer is of a different model family from both.
This review is read-only on the repository and modifies no frontier or registry file;
receipts and custody digests are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: `V3/C3` — confirmed across all nine strict lower bounds (`112, 113, 135, 136,
160, 161, 187, 188` via direct rule-0 area-density certificates and `316` via pure 1D
line measure, weighted incompatible-cell clique cover, and dual-program replay).**
**Recommended significance rubric:** **`S3`** (distinct noteworthy frontier advance
across nine open counts, crossing empty-area milestones $25/4$ at $n = 112$ and $20/3$
at $n = 188$, raising $s(316)$ strictly past $17.975$ with gap $0.025$ to $18$, and
introducing the weighted incompatible-cell clique-cover budget with dual-program replay;
no exact optimum or infinite family is claimed in `#1351`).

No mathematical, algorithmic, or numerical soundness defect was found in any verifier,
certificate, or strictness argument.

- **Complete optimized and strict fatal UBSan local replays passed from source.** All
  five C++17 sources (`area/src/cover.cpp`, `line/main.cpp`, `line/fast.cpp`,
  `line/other.cpp`, `line/cross.cpp`) compiled with zero warnings under
  `clang++ -std=c++17 -O2 -Wall -Wextra -fsanitize=undefined -fno-sanitize-recover=all -UNDEBUG`.
  On Apple M1 Pro (`arm64` macOS, Apple clang 21.0.0, 4 workers):
  - All 8 area certificates (`verify.py --n 112..188 --jobs 4`) passed in **43.43 s
    wall** (**164.30 s CPU**) optimized and **68.21 s wall** (**262.11 s CPU**) under
    fatal UBSan (`672` angular roots, `20,374,493` leaves, `0` debit ticks, exact leaf
    match on 8/8 boards and byte-for-byte receipt match on sampled `n = 113, 187`).
  - `n = 316` primary hint-free verifier (`check316.py --jobs 4`, `line/main.cpp`)
    passed in **28.15 s wall** (**101.39 s CPU**) optimized and **50.69 s wall**
    (**184.23 s CPU**) under fatal UBSan (`60,543` roots, `19,935,080` nodes, max depth
    `50`, `264` adjusted regions, `0` failures).
  - `n = 316` secondary verifier (`verify.crosscheck`, `line/other.cpp` +
    `line/other.z`) passed in **30.62 s wall** (**115.57 s CPU**) optimized and **52.88
    s wall** (**201.95 s CPU**) under fatal UBSan (`337,242` roots, `45,564,396` nodes,
    `22,949,404` fresh leaf checks, `1,415` empty boxes, `0` failures).
  - Combined replay across all 9 counts plus dual `316` verification: **102.20 s wall /
    381.26 s CPU** optimized and **171.78 s wall / 648.29 s CPU** under strict fatal
    UBSan (`0` sanitizer findings).
- **Clean-room exact `Fraction` and frontier verification.** All 9 counts are `open` on
  standing `main` (`4f4819354e`), all 9 standing lower bounds match `bounds.csv`’s
  `public_endpoint` to the exact rational, all 9 new endpoints strictly beat both
  reported and verified lower lanes on `main`, and all 9 lie strictly below standing
  `main`’s verified upper bound (`0/9` contradictions; tightest gap `0.025` at
  $n = 316$). Every area density integral, grid symmetry check, exact line integral,
  weighted group cover, and strict diameter gap ($\max_g D_g = \sqrt{0.999025} \approx
  0.999512$, gap $4.876 \times 10^{-4} > 0$) was independently recomputed in exact
  rational arithmetic.
- **8/8 independent negative and mutant controls strictly rejected under UBSan.**

### Frontier Comparison Across All Nine Counts

Every standing lower bound below matches both the reported and verified lower lanes in
`packing/frontier/n-*.md` at `4f4819354e` (`#1325` for `112–188`, `#1330` for `316`).

| $n$ | $k$ | $d$ | New strict LB | Standing `main` LB | Gain | Standing UB | Gap to UB | $L^2 - n$ | Method | Replay summary |
| ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 112 | 11 | 9 | $> 10.8743$ | $10.87412341$ | $+0.00017659$ | $11$ | $0.1257$ | $6.25040049$ | area | PASS (84 roots, 1,815,014 leaves, UBSan) |
| 113 | 11 | 8 | $> 10.915$ | $10.91448579$ | $+0.00051421$ | $11$ | $0.0850$ | $6.137225$ | area | PASS (84 roots, 1,597,412 leaves, UBSan) |
| 135 | 12 | 9 | $> 11.8965$ | $11.89626796$ | $+0.00023204$ | $12$ | $0.1035$ | $6.52671225$ | area | PASS (84 roots, 3,370,246 leaves, UBSan) |
| 136 | 12 | 8 | $> 11.933$ | $11.93252826$ | $+0.00047174$ | $12$ | $0.0670$ | $6.396489$ | area | PASS (84 roots, 2,871,127 leaves, UBSan) |
| 160 | 13 | 9 | $> 12.9095$ | $12.90910901$ | $+0.00039099$ | $13$ | $0.0905$ | $6.65519025$ | area | PASS (84 roots, 2,845,419 leaves, UBSan) |
| 161 | 13 | 8 | $> 12.9434$ | $12.94286418$ | $+0.00053582$ | $13$ | $0.0566$ | $6.53160356$ | area | PASS (84 roots, 3,046,150 leaves, UBSan) |
| 187 | 14 | 9 | $> 13.907$ | $13.90579236$ | $+0.00120764$ | $14$ | $0.0930$ | $6.404649$ | area | PASS (84 roots, 1,223,736 leaves, UBSan) |
| 188 | 14 | 8 | $> 13.9523$ | $13.95179532$ | $+0.00050468$ | $14$ | $0.0477$ | $6.66667529$ | area | PASS (84 roots, 3,605,389 leaves, UBSan) |
| 316 | 18 | 8 | $> 17.975$ | $\ge 17.974$ | $+0.00100000$ | $18$ | $0.0250$ | $7.100625$ | line | PASS dual UBSan (60,543 & 337,242 roots) |

## Mathematical and Source-Code Audit

Section 1 and Section 9 of `SquareMath-Eight-Deletions.tex`, `area/PROOF.md`,
`line/Lines.md`, `FAST.md`, every Python driver (`verify.py`, `verify_files.py`,
`tables.py`, `check316.py`, `area/{area,rebuild,replay}.py`), and every C++17 source and
header in `area/src/` and `line/` were read line by line.

### 1. Eight direct rule-0 area certificates (`112–188`, Section 9)

- **Measure-theoretic deduction and strictness.** For each count $n \in \{112, 113, 135,
  136, 160, 161, 187, 188\}$, `area/data/<n>.txt` defines a nonnegative $D_4$-symmetric
  step density $f$ on $[0, L]^2$ whose exact rational integral $A = \int_{[0, L]^2} f$
  satisfies $n - A > 0$ (minimum margin `7.200179e-5` at $n = 136$; maximum
  `6.800022e-4` at $n = 187$). All 8 boards pass `area/rebuild.py` identically from the
  `#1325` seeds, though the proof depends only on the final density files in
  `area/data/`. Because every run uses `rule = 0` (`least >= M = 2^48`, `loss = 0`,
  `bins = 0`), every eligible unit square $U \subset [0, L]^2$ satisfies
  $\int_U f \ge 1$. Pairwise intersections of interior-disjoint tiles have 2D Lebesgue
  measure zero even when full edges touch, so $n$ tiles would require $A \ge n$,
  contradicting $A < n$. Compactness of centers and orientations then yields $s(n) > L$
  strictly.
- **Exact rounding and C++17 area verifier (`area/src/`).**
  - `area.py:grid` verifies strict knot monotonicity, reflection symmetry
    $z_i + z_{N-i} = V$, nonnegativity, and exact total integral over $[0, L]^2$, while
    retaining every cell with $\max(z_i, z_j) \le L/2 + 3/4$ (enclosing all tiles
    centered in $[0, L/2]^2$, since $\sqrt{2}/2 < 3/4$; dropping any nonnegative cell
    could only weaken the lower bound).
    `area.py:geometry` encloses each cell outward (`floor/ceil`) for full containment
    (`enclosed`) and inward (`ceil/floor`) for partial clips, rounding densities
    $d = \lfloor 2^{32} m / \text{area}\rfloor$ and whole-cell masses
    $\lfloor M m\rfloor$ strictly down.
  - `cover.cpp` covers $t = \tan(\theta/2) \in [0, 167/400] \supset [0, \sqrt{2} - 1]$
    (`static_assert(567*567 >= 2*400*400)`) across 84 trisected angular roots, bounding
    lower center coordinates downward via $h(t) = (1 + 2t - t^2)/(2 + 2t^2)$ at each
    interval’s left endpoint and upper center coordinates upward via
    $\lceil G L / 2\rceil$.
  - `batch.hpp` sharpens $|\sin\delta| \le 2|\tan(\delta/2)|$ with an exact
    upward-rounded denominator; `geometry.hpp` uses $K = (G/2 - 4)G$ to pay for
    nearest-integer normal rounding on $[-2G, 2G]^2$, validates convexity and
    feasibility of all 8 inward octagon vertices via `std::abort()`, and applies
    Brunn–Minkowski rank-one Gram minorants on both diagonal triangles of every center
    box.
  - `translations.hpp` (`periodic_cover`) shares inward unit-density cell clips across
    integer-shifted patches using the common concave minorant $q(2v_j - q) \le A_0$,
    signed floor shift `down(x, s) = x < 0 ? -1 - ((-1 - x) >> s) : (x >> s)` (no
    negative-shift UB), and a 128-bit overflow precheck `budget[id] <= INT64_MAX` before
    64-bit accumulation.
    All `rule = 0` checks disable the deficit branch in `spatial.hpp:164`.

### 2. Strict line-measure certificate and weighted clique cover for $n = 316$ (Section 1)

- **Exact 1D line measure and repeating mesh (`line/Lines.md`, `check316.py`).** Set
  $G = 10^9$, $k = 18$, $r = 10$, $d = 25{,}000{,}000$, $L = 18 - d/G = 17.975$, and
  $T = 1{,}000{,}000{,}800$ ticks.
  The 198 knots $X_{11a+j} = a G + j(G - d)/10$ ($0 \le a \le 17, 0 \le j \le 10$) are
  strictly increasing and palindromic ($X_q + X_{197-q} = N = 17{,}975{,}000{,}000$).
  `line/lines.txt` is verified nonnegative and invariant under both horizontal and
  vertical reflections; adding its transpose produces a $D_4$-invariant pure 1D length
  measure (zero point atoms, zero directional selectors) with exact integral
  $\mathcal{C} = 1{,}579{,}997{,}153{,}574 / 5 = 315{,}999{,}430{,}714.8$ ticks.
  (Both C++ programs also verify segment-by-segment upward-rounded cost
  `315,999,463,712` ticks as a consistency check, while the global budget legitimately
  uses the exact Lebesgue line integral $\mathcal{C}$ because horizontal and vertical
  lines meet in finitely many points of 1D measure zero.)
- **Weighted clique cover of incompatible center cells (`line/fine`, `line/groups`).**
  Assign each tile of a perturbed packing to one of the 4 physical quadrants of
  $[0, L]^2$ and reflect that quadrant isometrically into $[0, L/2]^2$, partitioned by
  the 94 knots $B$ into $93 \times 93$ closed cells $C_{i, j}$. Because the reflection
  is an isometry of each quadrant, any two distinct tiles in the same quadrant retain
  center distance $\ge 1$ in untransposed reflected coordinates.
  To normalize slope into $(0, 1]$, a tile with negative slope is transposed
  $(x, y) \mapsto (y, x)$, moving its center from $(i, j)$ to $(j, i)$ without changing
  its charge. `check316.py:33-36` defines
  $\text{required}[93i + j] = \max(\max_a \text{fine}[i, j, a], \max_a
  \text{fine}[j, i, a])$ across all 264 nonzero entries of `line/fine` (yielding 469
  cells with positive required debit), so every tile whose untransposed reflected center
  lands in $C_{i, j}$ incurs deficit at most $\text{required}[93i + j]$ regardless of
  orientation sign. In `line/groups`, 183 weighted cell sets $(w_g, S_g)$ satisfy:
  1. $w_g > 0$ and every unordered pair $(p, q) \in S_g \times S_g$ (including $p = q$
     via `combinations_with_replacement`) satisfies
     $\max_{x \in C_p, y \in C_q} \|x - y\|^2 < 1$. Clean-room exact integer evaluation
     gives $\max_g D_g^2 = 999{,}025{,}000{,}000{,}000{,}000 < 10^{18}$, i.e.
     $\max_g D_g = \sqrt{0.999025} \approx 0.999512381114$, with strict diameter gap
     $\delta_0 = 1 - \max_g D_g \approx 4.87619 \times 10^{-4} > 0$ (attained in group
     43 between cells 2936 and 2101).
  2. For every one of the 469 cells $p$,
     $\sum_{g : p \in S_g} w_g \ge \text{required}[p]$. By LP duality (fractional clique
     cover), if $n_p \in \{0, 1\}$ counts tiles in one quadrant assigned to cell $p$,
     then $\sum_{p \in S_g} n_p \le 1$ for every group $g$, giving quadrant deficit
     $\le \sum_g w_g = 202{,}773$ ticks and four-quadrant total deficit $\le 811{,}092$
     ticks. The exact global proof margin is
     $$316 T - \mathcal{C} - 811{,}092 = \frac{54{,}966}{5} = 10{,}993.2\text{ ticks} > 0.$$
- **Strictness and Karakuş’s perturbation (`#1333`, Section 1).** Because $L = 17.975$
  is nonintegral, shifting each axis-aligned tile $(a, b)$ by $\epsilon(\sigma(a),
  \sigma(b))$ with $\sigma(x) = -1$ if $x - L \in \mathbb{Z}$ and $+1$ otherwise, then
  rotating by $\epsilon$ about its new center (half-span growth $\le \epsilon/2$), keeps
  every aligned tile strictly inside $[0, L]^2$ for small $\epsilon > 0$. Turning each
  already tilted tile slightly toward its nearest axis strictly reduces both half-spans
  while keeping its center fixed.
  Every perturbed tile is therefore strictly tilted ($t \in (0, 1]$ after $D_4$
  normalization), bringing it under the geometric verifier.
  Because the original centers are separated by $\ge 1$ and each perturbed center moves
  by at most $\sqrt{2}\epsilon$, for $0 < \epsilon < \delta_0 / (2\sqrt{2}) \approx
  1.724 \times 10^{-4}$ every pair of perturbed centers remains strictly farther apart
  than $\max_g D_g$, so the $811{,}092$-tick group debit bound persists unchanged.
  For any two original tiles separated by a line $\ell$: if $\ell$ is oblique,
  $\mu(\ell) = 0$; if $\ell$ is axis-parallel, either a tilted tile withdraws strictly
  off $\ell$ or two aligned tiles share $\sigma$ (since their coordinates differ by $1$)
  so one withdraws strictly off $\ell$. Hence
  $\mathbf{1}_{U_a^\epsilon \cap U_b^\epsilon}
  \to 0$ $\mu$-almost everywhere as $\epsilon \downarrow 0$. Dominated convergence
  yields $\sum_{a < b} \mu(U_a^\epsilon \cap U_b^\epsilon) \to 0$, contradicting the
  positive margin $10{,}993.2$ ticks.
  Compactness gives $s(316) > 17.975$.
- **Dual C++17 line-geometry verifiers and hint-stream soundness
  (`line/{main,fast,other,cross}.cpp`).** Both independent implementations
  (`main.cpp`/`fast.cpp` with $D = 2^{24}$ and 7 slope bands; `other.cpp`/`cross.cpp`
  with $P = 40 \cdot 2^{21}$ and 11 slope cuts, using the per-cell worst debit
  $\max_a \text{fine}[x, y, a]$) verify row factorization exactness, reflection
  symmetry, wall-cut lower bounds, inward-rounded chord cuts (`right` and `reachBound`)
  with exact sign orientation on both horizontal and transposed vertical scans, and
  exact 128-bit or overflow-guarded 64-bit (`ShortList` widening at $2^{62}$) subset
  sums. In `other.cpp`, each mixed-sign segment is toggled at most once at all eight
  vertices simultaneously, guaranteeing a valid subset lower bound, and the reach cache
  compares all four key fields `(box.a, box.b, d, slope)` with `box.b >= 1` never
  colliding with zero-initialized entries.
  In both `fast.cpp` and `other.cpp`, the `.z` hint files act strictly as untrusted
  subdivision oracles: `0` forces both partitioning children to pass, `1` requires a
  fresh geometric leaf proof $\ge T - \text{debit}$, and exact stream-consumption and
  binary-forest assertions are enforced at exit.

## Non-Blocking Findings

- **F1 (AI-authorship disclosure mismatch, non-blocking).** Issue `#1351`, `README.md`,
  `Issue.md`, and `SquareMath-Eight-Deletions.tex` state “GPT-6.3 Astra did the work”,
  inherited C++ headers credit OpenAI ChatGPT and Codex, and commit `f3e1105391d6`
  carries a `Co-Authored-By: Claude Opus 5.5` trailer and `Claude-Session` header
  (matching the pattern noted on `#1325`, `#1330`, and `#1344`). Does not affect
  mathematical validity or reviewer independence.
- **F2 (Non-stable `std::sort` tie-breaking in `line/fast.cpp:531` breaks `branches.z`
  replay on macOS `libc++`, non-blocking).** Running `verify.py --n ... 316 --cross`
  under Apple clang (`libc++`) fails on 12/24 parts of `line/fast.cpp` (`parts 2, 3, 6,
  7, 9, 10, 11, 12, 14, 16, 18, 19`, each exiting 1 with `UNDECIDED <x> <y> 0`). The
  exact cause is `line/fast.cpp:531`: its `std::sort` comparator on `seg` checks only
  `a.l < b.l` and omits a secondary tie-breaker on `a.r`. Different equal-`l` ordering
  between Linux `libstdc++` (which generated `line/branches.z`) and macOS `libc++`
  shifts the greedy mixed-sign subset choice in `ShortList::lower`, so hint-free
  `line/main.cpp` visits `19,935,080` nodes on `libc++` versus `19,935,078` in
  `receipts/316.log` on `libstdc++` (`+2` net), while `line/fast.cpp` rejects at leaves
  where `branches.z` forces a leaf check instead of splitting.
  By contrast, `line/other.cpp:330` tie-breaks explicitly
  (`a.l != b.l ? a.l < b.l : a.r < b.r`), so both hint-free `line/main.cpp`
  (`check316.py --jobs 4`) and `line/other.cpp` + `line/other.z` (`verify.crosscheck`)
  pass 100% on macOS `libc++` under both optimized and strict fatal UBSan builds.
  Adding the secondary tie-breaker `a.r < b.r` (and regenerating `branches.z`) would
  make `verify.py` portable across standard libraries.

## Replay Receipts and Negative Controls

Host: Apple M1 Pro (`arm64` macOS 26, Apple clang 21.0.0, 4 workers).

- **Build checks (`-std=c++17 -O2 -Wall -Wextra -fsanitize=undefined
  -fno-sanitize-recover=all -UNDEBUG`):** 0 warnings across `area/src/cover.cpp`,
  `line/fast.cpp`, `line/main.cpp`, `line/other.cpp`, and `line/cross.cpp`.
- **Quick arithmetic and integrity checks:** `verify_files.py` (`PASS 89 file digests`),
  `tables.py` (`PASS 14 endpoints, gains and empty areas`), `area/rebuild.py` (`8/8`
  exact match), `area/replay.py --audit` (`AUDIT PASS 8 area certificates`), and
  `check316.py --budget` (`PASS 316 budget`, margin `54966/5` ticks).
- **Optimized local replays (`-O3 -march=native -UNDEBUG`, 4 workers):**
  - 8 area certificates (`verify.py --n 112 113 135 136 160 161 187 188 --jobs 4`):
    `COMPLETE 43.35 s` (`43.43 s` wall / `164.30 s` CPU), `672` roots, `20,374,493`
    leaves, `0` debit ticks.
  - `316` primary hint-free (`check316.py --jobs 4`, `line/main.cpp`): `PASS s(316) >
    17.975` in `28.15 s` wall / `101.39 s` CPU (`60,543` roots, `19,935,080` nodes, max
    depth `50`).
  - `316` secondary (`verify.crosscheck`, `line/other.cpp` + `line/other.z`): `PASS
    second 316 geometry` in `30.62 s` wall / `115.57 s` CPU (`337,242` roots,
    `45,564,396` nodes, `22,949,404` fresh leaf checks, `1,415` empty boxes).
- **Strict fatal UBSan replays (`-fsanitize=undefined -fno-sanitize-recover=all`, 4
  workers, 0 findings):**
  - 8 area certificates (`verify.py --n 112..188 --jobs 4 --sanitize`): `68.21 s` wall /
    `262.11 s` CPU (`20,374,493` leaves; byte-for-byte match with
    `area/logs/{113,187}.txt` confirmed directly on `cover.cpp`).
  - `316` primary hint-free (`line/main.cpp`, 24 parts): `50.69 s` wall / `184.23 s` CPU
    (`60,543` roots, `19,935,080` nodes, max depth `50`, `264` adjusted regions).
  - `316` secondary (`verify.crosscheck(..., sanitize=True)`, `line/other.cpp` +
    `line/other.z`): `52.88 s` wall / `201.95 s` CPU (`337,242` roots, `22,949,404`
    fresh leaf checks).
- **Independent negative / mutant controls under UBSan (8/8 strictly rejected):**
  - `1351-M1` (`area/data/188.txt` densities $\times 99/100$): `cover.cpp` (UBSan)
    rejected (`exit 1`, retried original traversal, `Undecided root 0`).
  - `1351-M2` (`area/data/112.txt` side $L \times 1.005$, symmetric knots): `cover.cpp`
    (UBSan) rejected (`exit 1`, `Undecided root 0`).
  - `1351-M3` (`area/data/113.txt` knot `[1] + 1` asymmetry and density $+ 5\times 10^6$
    budget breach): `area.py:grid` rejected (`ValueError: asymmetric cuts`) and boosted
    mass `113.005837 >= 113` failed the strict budget.
  - `1351-M4` (`line/lines.txt` weights $\times 99/100$): both `line/main.cpp` and
    `line/other.cpp` (UBSan) rejected (`exit 1`, `UNDECIDED 0 0 0` / `undecided 0 0 0`).
  - `1351-M5` (`316` threshold $T + 500{,}000 = 1{,}000{,}500{,}800$): `line/main.cpp`
    (UBSan) rejected (`exit 1`, `UNDECIDED 0 0 0`).
  - `1351-M6` (`line/lines.txt` entry `[0][0] + 1` symmetry break): both `line/main.cpp`
    and `line/other.cpp` (UBSan) aborted (`SIGABRT`, reflection-symmetry assertion).
  - `1351-M7` (`line/other.z` and `line/branches.z` part 0, first split byte `0` flipped
    to leaf `1`): both `line/other.cpp` and `line/fast.cpp` (UBSan) rejected (`exit 1`,
    `undecided 0 0 0` / `UNDECIDED 0 0 0`).
  - `1351-M8` (`line/groups` cover sabotage): adding a distant cell to group 0 violated
    $d^2 < G^2$ (`135,638,281,250,000,000,000 >= 10^18`), and decrementing group 0’s
    weight by 1 left 1 cell underpaid (`paid < required`).

## Custody Digests

Commit `f3e1105391d6889626bdf975f6d111bbdcd1a269`, subtree `eight_deletions_dec20/` Git
tree `498d1d1dcac6bb8ab25b738f248a2d81a6c823b4` (92 files including root `LICENSE`,
6,898,441 bytes; 89/89 `SHA256SUMS` entries verified; root `LICENSE` verified MIT). Key
SHA-256 prefixes (full digests retained outside Git under OR-18):

- `LICENSE`: `324f918c18cdddf7` · `SHA256SUMS`: `b655c70694865def` · `bounds.csv`:
  `377319dc4ac692aa`
- `SquareMath-Eight-Deletions.pdf`: `55209d5c8a6d8c34` ·
  `SquareMath-Eight-Deletions.tex`: `ee5673298a370d37` · `FAST.md`: `87577907c47a2445`
- `verify.py`: `98fc7fa24c0a5e48` · `check316.py`: `b45c6ab65df59126` · `tables.py`:
  `9ef0435e9eaa76af` · `verify_files.py`: `8b337d693b90fa84`
- `area/area.py`: `2f8554e0e15cb726` · `area/rebuild.py`: `86e58c9f4baf55ad` ·
  `area/replay.py`: `eddc32d66762b900` · `area/bounds.csv`: `d3c60665d29001ae`
- `area/src/cover.cpp`: `25a133fabed158f5` · `area/src/batch.hpp`: `54eea30a5ebe494e` ·
  `area/src/geometry.hpp`: `b72e729a88e84a43` · `area/src/spatial.hpp`:
  `516224eba73b974f` · `area/src/translations.hpp`: `4d841bca7cf4053e`
- `line/main.cpp`: `101e66a5812f7f47` · `line/fast.cpp`: `a8f3778b4aa9e8db` ·
  `line/other.cpp`: `3860e92a312d971b` · `line/cross.cpp`: `1142a865f1884ce3`
- `line/lines.txt`: `86852ad649ec84db` · `line/fine`: `cafbf407a300b866` ·
  `line/groups`: `60acf1e31c080214` · `line/branches.z`: `2ee55feb56594156` ·
  `line/other.z`: `127b7e58e26d1ad5`

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
