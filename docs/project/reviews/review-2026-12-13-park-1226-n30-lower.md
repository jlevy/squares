# David Park’s Lower Bounds for 30 Squares (#1226): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the claims of issue
[#1226](https://github.com/jlevy/squares/issues/1226) (“Proposed improved lower bound
for s(30) > 5.8945 — Request for independent verification”, filed 2026-12-12T20:18:12Z
by `davidpark7500-code`, with Revision 2 comment
[#7664692116](https://github.com/jlevy/squares/issues/1226#issuecomment-7664692116) on
2026-12-13T02:51:48Z), attaching two GitHub user-attachment archives:

- `Thirty-Squares-Public.zip` (528,621 bytes, SHA-256
  `fd80ed4ba1dc24e2024cdb5dc07bf12cc14a929d41e58da1ab8584511ecb8d7b`, matching the issue
  body), claiming $s(30) > 11789/2000 = 5.8945$ for unrestricted rotations of 30 unit
  squares via `bound/measure.json` (477 rows, total mass $30 - 10^{-9}$) and
  `bound/angles.json` (3,423 intervals), plus supplementary restricted-rotation and
  method-limitation results in `fast/` and `Projection-Note.md`;
- `Frontier-30-58952.zip` (235,112 bytes, SHA-256
  `7864ad7a0a9b37a3ed670387b8bed65f879f3082610e670c2f1d9edbbdac6f38`, no digest stated
  in the comment), Revision 2, claiming $s(30) > 7369/1250 = 5.8952$ for unrestricted
  rotations via `measure.json` (481 rows, total mass $30 - 10^{-9}$) and `angles.json`
  (4,473 intervals), plus a fixed-orbit reweighting obstruction at $L = 5.896$ in
  `limit/obstruction.json`.

The register’s verified and reported lower bound at $n = 30$ is `T-375`’s
$589339001/100000000 = 5.89339001$. Revision 1 is $110999/100000000 = 0.00110999$ above
`T-375`, and Revision 2 is $180999/100000000 = 0.00180999$ above `T-375` ($7/10000$
above Revision 1).

**Reviewed at:** `main` at `0d33cc5b21`, and the two downloaded archives above
(retrieved 2026-12-13T14:09:36Z at HTTP 200).

**Reviewer:** Gemini, tbd-strong-max, maximum reasoning, run as the blind Stage 4
mathematical and computational review lane `r1226` (import bead `think-kk7y`). The issue
declares that David Park initiated and directed the investigation while ChatGPT
developed the methods, mathematical arguments, verification code, and drafts; this
reviewer is a different system family (F8). The freeze order, clean-room programs,
controls, and receipts are in
[`packing/resources/web/park-1226-review-2026-12-13/`](../../../packing/resources/web/park-1226-review-2026-12-13/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: no mathematical or computational gap found.
Both unrestricted lower bounds — $s(30) > 11789/2000 = 5.8945$ (Revision 1) and
$s(30) > 7369/1250 = 5.8952$ (Revision 2, which supersedes Revision 1) — are confirmed,
independently re-implemented in exact integer arithmetic from your PDF specifications
before opening any of your `.py` or `.cpp` source files, and also reproduced node for
node with your own `verify.py` / `check.cpp` and `audit.py` / `batch.cpp` offline.** All
four supplementary results in the two archives are likewise sound and independently
verified in exact arithmetic.

| Certificate | Side | Input rows / $D_4$ rects | Intervals | Clean-room `r1226_decide_v2.c` | Producer `verify.py` replay | Least exact unit square found |
| --- | --- | ---: | ---: | --- | --- | --- |
| Revision 1 (`zip1/bound/`) | $11789/2000$ | 477 / 3,816 | 3,423 | `PASS`, 3,423/3,423 (34,620,111 nodes) | `PASS`, 34,620,199 nodes (exact match) | $1.0006100056$ (axis corner) |
| Revision 2 (`zip2/`) | $7369/1250$ | 481 / 3,848 | 4,473 | `PASS`, 4,473/4,473 (47,144,521 nodes) | `PASS`, 47,144,767 nodes (exact match) | $1.0003339792$ (axis corner) |

- **Independent clean-room whole-domain decision.** Before reading any `.py` or `.cpp`
  file in either archive, this review wrote exact-rational premise and polygon-clipping
  checkers plus an independent exact-`__int128` C decider (`r1226_decide_v2.c`, using
  exact integer edge-line intersections with zero floating-point polygon clipping).
  It decided all 3,423 intervals of Revision 1 and all 4,473 intervals of Revision 2 in
  single uninterrupted passes with zero failures, and refused mutated certificates on
  every negative control (K1–K3).
- **Exact node-for-node producer replays.** After the clean-room checks completed, every
  `.py` and `.cpp` file in both archives was audited line by line (no soundness or
  overflow bugs found) and replayed offline in a clean environment (`env -i`):
  `zip1/bound/verify.py 8` gave `34,620,199` nodes, `zip2/verify.py 8` gave `47,144,767`
  nodes, and `zip2/audit.py` (wrapping Joost de Winter’s archived `gram.cpp`, verified
  byte for byte by SHA-256) gave `4,484` intervals and `47,248,746` accepted nodes with
  11 splits — matching every number in your logs.
- **Supplementary results confirmed.** Clean-room exact checkers reproduced Theorem 1
  ($s_{\text{restricted}}(30) = 6$ on 6,824 cells, 1,188 eliminated across 9 rounds,
  $30 \times 100{,}000{,}002 > 2{,}996{,}333{,}192$), Theorem 2 (180-copy barrier at
  $B = 5 + 2\sqrt{2}/3$ with maximum open-interior depth 6 in exact
  $\mathbb{Q}(\sqrt{2})$), the 30-square invalid layout in `Projection-Note.md` (435
  pairs passing corrected 4-direction and distance checks, 61 overlapping), and Zip 2’s
  fixed-orbit obstruction at $L = 5.896$ (upper bound $0.999999976973 < 1$).

Eight findings, all notes (zero blocking, zero major, zero minor).
There are three [questions for the owner](#questions-for-the-owner) and three
[questions for the author](#questions-for-the-author).

## Claims by Status

| Claim of the issue | Status | Result |
| --- | --- | --- |
| $s(30) > 11789/2000 = 5.8945$ (Revision 1) | independently re-implemented & replayed | holds; 3,423/3,423 intervals `PASS` clean-room and producer |
| $s(30) > 7369/1250 = 5.8952$ (Revision 2) | independently re-implemented & replayed | holds; 4,473/4,473 intervals `PASS` clean-room and producer; supersedes Revision 1 |
| Revision 1 primary run: 34,620,199 nodes | replayed | reproduced identically |
| Revision 2 primary run: 47,144,767 nodes; alternate kernel: 4,484 intervals, 47,248,746 nodes | replayed | reproduced identically (11 splits) |
| Restricted optimum $s_{\text{restricted}}(30) = 6$ for angles in $\{0\} \cup [\arccos(5/7), \pi/4]$ (`zip1/fast/`) | independently re-implemented & replayed | holds; 6,824 cells, 1,188 removed, $3 \times 10^9 + 60 > 2{,}996{,}333{,}192$ |
| Single-measure barrier $B = 5 + 2\sqrt{2}/3$ for $0^\circ / 45^\circ$ tiles (`zip1/fast/`) | independently re-implemented & replayed | holds; 180 copies, exact $\mathbb{Q}(\sqrt{2})$ max open-interior depth 6 |
| Invalid 30-square layout on side $5.79$ (`zip1/Projection-Note.md`) | independently re-implemented & replayed | holds; 435/435 pass corrected 4-direction + distance $> 1$ ($d_{\min}^2 = 2009/2000$), 61 overlap |
| Fixed-orbit reweighting obstruction at $L = 5.896$ (`zip2/limit/`) | independently re-implemented & replayed | holds; exact upper bound $0.999999976973 < 1$ for increase $\le 0.7396$ (F3) |
| AI assistance: David Park directed; ChatGPT developed methods, arguments, code, drafts | read only | recorded as stated (F8) |

## Scope

- **Before Plan Freeze (`f8e9510f15`):** read issue #1226 and comments,
  `packing/campaign/result-requests.yaml`, `packing/frontier/n-030.md`, the Stage 4
  procedure in `packing/campaign/result-import.md`, the review template
  `review-2026-12-13-de-winter-1225-n38-lower.md`, the zip member listings and
  `SHA256SUMS`, the upstream `notices/`, the prose `.md` files and three PDF notes in
  both archives, and the top-level JSON structure of `measure.json`, `angles.json`,
  `charges.json`, and `limit/obstruction.json`. Zero `.py`, `.cpp`, `.log`, or `.csv`
  files were opened.
- **Before Checker Freeze (`b11c593f37`):** wrote `r1226_premises.py`, `r1226_exact.py`,
  `r1226_decide.c`, `r1226_decide.py`, `r1226_supp.py`, `r1226_selftest.py`, and
  `r1226_controls.py`, and ran synthetic self-tests `K0a`–`K0h` (`out/selftest.json`)
  without touching any real submission file or source code.
- **Between Checker Freeze and Source Reading:** ran all clean-room premises,
  supplementary checks, controls `K1`–`K8`, and whole-domain decider passes.
  After `r1226_decide.c` (v1) dropped grazing vertices on thin rectangles, wrote
  `r1226_decide_v2.c` and `r1226_decide_v2.py` while still blind to all submission
  source code, self-tested `v2` (`out/selftest-v2.json`), and ran `v2` on both
  certificates (`out/decide-v2-rev1.json`, `out/decide-v2-rev2-full.json`).
- **After Clean-Room Code Was Complete (Before Findings Freeze `2b1763b4c0`):** audited
  every `.py` and `.cpp` file in both archives line by line, checked
  `reference/gram.cpp` by SHA-256 against the repository’s archived copy, and ran
  isolated offline (`env -i`, `-EB`) source replays in fresh copies outside the source
  tree (`out/source-*.log`).

## Custody and Licences

- Both GitHub user-attachment URLs returned HTTP 200 on 2026-12-13T14:09:36Z and were
  extracted into an isolated scratch directory outside this repository after verifying
  zero absolute paths, zero `..` path components, and zero symlinks.
- `Thirty-Squares-Public.zip`: 528,621 bytes, SHA-256
  `fd80ed4ba1dc24e2024cdb5dc07bf12cc14a929d41e58da1ab8584511ecb8d7b` (exact match to the
  issue body); 32 member files, every line of `bound/SHA256SUMS` and `fast/SHA256SUMS`
  verified.
- `Frontier-30-58952.zip`: 235,112 bytes, SHA-256
  `7864ad7a0a9b37a3ed670387b8bed65f879f3082610e670c2f1d9edbbdac6f38` (no digest stated
  in comment #7664692116); 24 member files, every line of `SHA256SUMS` verified.
- `bound/reference/gram.cpp` (Zip 1) and `reference/gram.cpp` (Zip 2) are byte-identical
  with SHA-256 `97ba749fb59c0fb967244c6969c7e30fd1746d409a193ce1b8231aff1d37022a`,
  matching Joost de Winter’s archived `proof/gram.cpp` retained in this repository.
- Both archives include upstream notices (`DE_WINTER_LICENSE.txt` MIT,
  `HOSONO_LICENSE.txt` MIT, `SQUARES_PROJECT_LICENSE.txt`), and neither includes a
  licence file covering David Park’s own newly authored files (F2).
- This review packet retains none of the submission’s files;
  `programs/source-files.json` records the member names, sizes, and SHA-256 digests
  only.

## The Argument, Re-Derived

The primary proof for both Revision 1 ($L = 11789/2000$) and Revision 2
($L = 7369/1250$) has five steps, each re-derived from first principles:

1. **Mass contradiction and strict inequality.** Let $\mu$ be the sum of uniform
   densities over finitely many positive-area rectangles inside $[0, L]^2$, with total
   mass $M = 30 - 10^{-9} < 30$. Because $\mu$ is absolutely continuous with respect to
   2D Lebesgue measure, unit-square boundaries carry zero mass; hence 30
   interior-disjoint unit squares in $[0, L]^2$ satisfy
   $\sum_{i=1}^{30} \mu(T_i) \le M < 30$. If every contained unit square satisfies
   $\mu(T) \ge 1$, no packing of 30 unit squares fits in $[0, L]^2$, so $s(30) \ge L$.
   Because any packing in $[0, s]^2$ with $s \le 6$ ranges over a nonempty compact set
   of poses defined by closed containment and closed interior-disjointness constraints,
   the minimum $s(30)$ is attained; ruling out $L$ therefore establishes the strict
   inequality $s(30) > L$.
2. **$D_4$ symmetry reduction.** Each input row $[x, y, X, Y, m]$ distributes $m/8$
   uniformly over each of the eight dihedral images of $[x, X] \times [y, Y]$ in
   $[0, L]^2$, making $\mu$ strictly $D_4$-invariant.
   Reflecting any tile’s center into $[L/2, L]^2$, reducing its angle modulo $\pi/2$
   into $[0, \pi/2)$, and swapping $(x, y) \mapsto (y, x)$ if $\theta > \pi/4$ reduces
   all poses to $c_x, c_y \in [L/2, L]$ and $t = \tan(\theta/2) \in [0, \sqrt{2} - 1]$.
   On $[0, \sqrt{2} - 1]$, the half-extent $h(t) = (1 + 2t - t^2)/(2(1 + t^2))$ has
   derivative $(1 - 2t - t^2)/(1 + t^2)^2 \ge 0$, so $h$ is strictly increasing; for any
   $t \in [a, b] \cap [0, \sqrt{2} - 1]$, tile containment forces
   $c_x, c_y \in [L/2, L - h(a)]$.
3. **Angular cover and common octagon.** Each `[k, j]` entry represents
   $[a, b] = [83j/(200k), 83(j+1)/(200k)]$. Exact rational contiguity from $0$ until
   $(1 + b_{\text{last}})^2 \ge 2$ covers $[0, \sqrt{2} - 1]$ with zero gaps.
   At the midpoint $t_0 = (a + b)/2$, the unit vector
   $(\cos\theta_0, \sin\theta_0) = ((1 - t_0^2)/(1 + t_0^2), 2t_0/(1 + t_0^2))$ is exact
   rational. Since $\frac{d}{dt}(2\arctan t) = 2/(1 + t^2)$ decreases on $[0, \infty)$,
   every $t \in [a, b]$ satisfies
   $\lvert 2\arctan t - 2\arctan t_0 \rvert \le \frac{2}{1 + a^2} \cdot \frac{b - a}{2} = \frac{b - a}{1 + a^2} \le \varepsilon$.
   For any rotation offset $\lvert \delta \rvert \le \varepsilon$ relative to the
   midpoint frame $(u, v)$,
   $\lvert u\cos\delta + v\sin\delta \rvert \le \lvert u \rvert + \varepsilon \lvert v \rvert$
   and
   $\lvert -u\sin\delta + v\cos\delta \rvert \le \lvert v \rvert + \varepsilon \lvert u \rvert$.
   Hence the common octagon
   $Q = \{(u, v) : \lvert u \rvert + \varepsilon\lvert v \rvert \le 1/2,\ \lvert v \rvert + \varepsilon\lvert u \rvert \le 1/2\}$
   lies inside every tile with $t \in [a, b]$ centered at the same point.
4. **Brunn–Minkowski triangle bound and PSD supporting plane.** Partitioning an outward
   center box $[bx_0, bx_1] \times [by_0, by_1]$ into two triangles, any
   $p = \sum_{i=1}^3 \lambda_i p_i$ ($\lambda_i \ge 0, \sum \lambda_i = 1$) satisfies
   $R \cap (Q + p) \supseteq \sum_{i=1}^3 \lambda_i (R \cap (Q + p_i))$ by convexity of
   $R$ and $Q$. When all three corner intersections have positive area, 2D
   Brunn–Minkowski gives
   $\sqrt{\mu_R(Q + p)} \ge \sum_{i=1}^3 \lambda_i \sqrt{\mu_R(Q + p_i)} \ge \lambda^\top v_R$
   for any $0 \le v_{R,i} \le \sqrt{\mu_R(Q + p_i)}$. Summing squares over contributing
   rectangles yields $\mu_{\text{part}}(Q + p) \ge \lambda^\top H \lambda$ with
   $H = \sum_R v_R v_R^\top \succeq 0$. For any $z \in \mathbb{R}^3$,
   $(\lambda - z)^\top H (\lambda - z) \ge 0$ implies
   $\lambda^\top H \lambda \ge 2\lambda^\top H z - z^\top H z \ge 2\min_i (Hz)_i - z^\top H z$.
5. **Exact integer arithmetic and overflow margins.** Coordinates at scale $2^{30}$,
   densities rounded down at $2^{32}$, full masses rounded down at $2^{48}$, exact
   `__int128` verification of every inner lattice vertex against inward rectangle bounds
   and all eight exact octagon half-planes, exact integer convex hull area, exact
   integer `isqrt` floor, and exact `__int128` evaluation of the supporting-plane
   inequality ensure floating-point proposals can only lower bounds and never cause an
   unsound acceptance. Explicit bit-width checks confirm at most 92 bits for
   area-times-density products and 113–114 bits for half-plane evaluations, well within
   signed 128-bit range.

## What This Review Decided With Its Own Programs

| Field | Side | Input rows | Coalesced $D_4$ rects | $30 - M$ | Premises | Intervals | Clean-room `v2` status | Clean-room nodes | Clean-room leaves |
| --- | --- | ---: | ---: | --- | --- | ---: | --- | ---: | ---: |
| Revision 1 | $11789/2000$ | 477 | 3,816 | $10^{-9}$ | `ok` | 3,423 | `PASS` (3,423/3,423) | 34,620,111 | 17,311,767 |
| Revision 2 | $7369/1250$ | 481 | 3,848 | $10^{-9}$ | `ok` | 4,473 | `PASS` (4,473/4,473) | 47,144,521 | 23,574,497 |

**Exact rational pose samples (`K4`).** For each certificate, 118 poses (axis-parallel
and near-$45^\circ$ corners/walls/centers, 100 random rational poses, and 12 refined
minima from float coordinate search) were evaluated by exact `Fraction`
Sutherland–Hodgman clipping (`r1226_exact.py`). Zero poses fell below 1:

- **Revision 1 ($5.8945$):** least exact unit-square capture found is $1.000610005600$
  (margin $+6.100 \times 10^{-4}$ at the axis-parallel corner
  $(10789/2000, 10789/2000)$, $t = 0$; exact octagon capture at that pose on interval 0
  is $1.000609941945$).
- **Revision 2 ($5.8952$):** least exact unit-square capture found is $1.000333979200$
  (margin $+3.340 \times 10^{-4}$ at the axis-parallel corner $(3372/625, 3372/625)$,
  $t = 0$; exact octagon capture at that pose on interval 0 is $1.000333906620$).

## The Replays

All producer replays ran offline in fresh copies outside the source tree with `env -i`
and `-EB`, after the clean-room programs were complete:

| Replay | Result | Intervals | Nodes | Matches bundled log | Wall (s) | CPU (s) |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| `zip1/bound/verify.py 8` | `PASS` | 3,423 | 34,620,199 | exact | 75.4 | 531.0 |
| `zip2/verify.py 8` | `PASS` | 4,473 | 47,144,767 | exact | 99.9 | 714.7 |
| `zip2/audit.py` (`batch.cpp` = `gram.cpp`) | `PASS` | 4,484 (11 splits) | 47,248,746 | exact | 159.5 | 903.2 |
| Seven quick scripts (`fast/run_all.py`, `projection_test.py`, both `controls.py`, `audit.py --inputs`, `limit/check_limit.py`, `limit/reverse.py`) | all `PASS` | — | — | exact | ~30 | ~30 |

## Supplementary Claims

All four supplementary results across the two archives were checked independently in
exact arithmetic (`r1226_supp.py`, `out/supplementary.json`, `out/controls-v2-k1.json`)
before reading any source `.py` files, and also replayed with the author’s scripts:

1. **Restricted optimum (`zip1/fast/`, Theorem 1):** $s_{\text{restricted}}(30) = 6$
   when every tile is either axis-parallel or tilted by at least $\arccos(5/7)$ from the
   nearest board axis. Re-derived the inscribed diamond radius $5/\cos\theta \ge 7$ for
   $\cos\theta \le 5/7$, the generic perturbation to open bins on $(-30, 30)^2$, and the
   exact separating-axis exclusion.
   Clean-room `r1226_supp.py` rebuilt all 2,500 straight and 4,324 diamond cells (6,824
   total), verified explicit pairwise conflict with every low cell in all 9 elimination
   rounds (removing 160, 236, 184, 72, 16, 32, 48, 368, 72 = 1,188 cells, leaving
   5,636), and confirmed round 10’s exact integer contradiction
   $30 \times 100{,}000{,}002 = 3{,}000{,}000{,}060 > 2{,}996{,}333{,}192$.
2. **Single-measure barrier (`zip1/fast/`, Theorem 2):** on any board of side
   $L > B = 5 + 2\sqrt{2}/3$, no nonnegative measure assigning mass $\ge 1$ to every
   closed $0^\circ$ and $45^\circ$ unit square has total mass $< 30$. Re-derived the
   dilation-and-shrink boundary argument.
   Clean-room `r1226_supp.py` constructed the 180-copy multiset (100 distinct centers:
   132 straight, 48 diagonal) directly from page 4 of `Thirty-Squares-Two-Results.pdf`
   in exact $\mathbb{Q}(\sqrt{2})$ arithmetic, confirmed board containment, and verified
   exact maximum open-interior depth 6 by exact vertical-slab sweep.
   Producer `barrier.py` and parametric `family.py` (66,097 subset tests on
   $0 < t \le 1/4$) also passed.
3. **Invalid 30-square layout (`zip1/Projection-Note.md`):** clean-room `r1226_supp.py`
   verified in exact `Fraction` arithmetic that the $(24/25, 7/25)$-tilted 30-square
   layout fits inside side $579/100$, all 435 pairs pass both the corrected
   four-direction projection test ($D = 863/625$) and center distance $> 1$ (minimum
   squared distance $2009/2000$), and 61 pairs strictly overlap along the true tile
   axes.
4. **Fixed-orbit reweighting obstruction at $L = 5.896$ (`zip2/limit/`):** clean-room
   `r1226_supp.py` verified exact legality of all 170 test unit squares in
   $[0, 5.896]^2$ and exact rational polygon-clipping expected fractions across all 623
   orbits, confirming the linear upper bound $0.999999976973 < 1$ (margin
   $2.303 \times 10^{-8}$) for any reweighting with total mass $\le 30$ and positive
   increase $\le 0.7396$. Follow-up check `out/controls-v2-k1.json` confirmed that the
   481 nonzero-weight orbits (interleaved with 142 zero-weight orbits, F3) match
   `zip2/measure.json` masses in order with all endpoint shifts in $[0, 0.0008]$.

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| `K0a`–`K0h` (synthetic self-tests before Checker Freeze, plus `v2` self-test) | all pass; `K0f` 200/200 sound | all pass (`out/selftest.json`, `out/selftest-v2.json`); `K0f` max conservative gap $8.27 \times 10^{-8}$ |
| `K1`: scale masses by $99/100$ and tight factor ($998779/1000000$ Rev 1, $249833/250000$ Rev 2) on interval 0 | refused by `v1` and `v2`; exact capture $< 1$ | refused by both `v1` and `v2` on both certificates; exact capture $0.999388$ (Rev 1) and $0.999666$ (Rev 2) |
| `K2`: add $10^{-9}$ to one row mass (total $= 30$) | refused (`TOTAL_MASS_GE_N`) | refused on both Rev 1 and Rev 2 |
| `K3`: rectangle outside board, negative mass, angle gap, truncated angle cover | each refused by named code | all 4 refused by exact expected code on both Rev 1 and Rev 2 |
| `K4`: exact `Fraction` evaluation of 118 poses per field | zero below 1 | 0 below 1; least found $1.000610$ (Rev 1) and $1.000334$ (Rev 2) |
| `K5`: stress-test 20 Rev 2 intervals scaled by $1 - 10^{-7}$ under `v1` | reported | 14/20 `PASS`, 6/20 `FAIL`/`ABORT` |
| `K6`: supplementary Theorem 1 with zero final row or dropped round 0 | refused | both refused |
| `K7`: supplementary Theorem 2 with one extra overlapping tile | depth rises to 7 | exact depth $= 7$ detected |
| `K8`: supplementary Zip 2 obstruction with increase cap raised to $1.0$ | upper bound $\ge 1$ | bound $1.000078 \ge 1$ detected |

## Trust Boundaries

- **What is independently re-implemented.** `r1226_premises.py`, `r1226_exact.py`,
  `r1226_decide_v2.c`, `r1226_decide_v2.py`, and `r1226_supp.py` were written clean-room
  from the PDF mathematical specifications before reading any `.py` or `.cpp` file in
  either archive, and share zero source code with `verify.py`, `check.cpp`, `audit.py`,
  `gram.cpp`, `fast/*.py`, `projection_test.py`, or `limit/*.py`.
- **What is shared.** Both `r1226_decide_v2.c` and the producer’s two kernels
  (`check.cpp` and `reference/batch.cpp`) implement the same mathematical reduction
  (symmetric rectangle measure $\to$ rational half-angle tangent intervals $\to$ common
  octagon $\to$ 2D Brunn–Minkowski triangle Gram matrix + PSD supporting plane) on the
  same two JSON certificate files (`measure.json` and `angles.json`). A second
  method-distinct verifier (such as `sqverify-fast`, which uses a continuous core-side
  box bound without Brunn–Minkowski triangles) was not run here.
- **What is trusted.** Python 3.14’s `fractions.Fraction`, Apple Clang 21.0.0 C11/C++17
  signed `__int128` arithmetic, and the mathematical proofs re-derived above.

## Findings

Each finding is graded blocking, major, minor, or note.
None is blocking, major, or minor.

**F1 (note): both unrestricted lower bounds hold; Revision 2 supersedes Revision 1.**
$s(30) > 11789/2000 = 5.8945$ and $s(30) > 7369/1250 = 5.8952$ are both established by
independent clean-room verification (`r1226_decide_v2.c`) and reproduced node for node
by the producer’s code (`verify.py` / `check.cpp` and `audit.py` / `batch.cpp`).
Revision 2 strictly improves Revision 1 by $7/10000$.

**F2 (note): custody and licence gaps.** Neither zip includes a licence covering David
Park’s own newly authored files (only upstream notices for de Winter, Hosono, and this
repository). `Frontier-30-58952.zip` had no SHA-256 stated in comment #7664692116
(measured here as `7864ad7a0a9b37a3ed670387b8bed65f879f3082610e670c2f1d9edbbdac6f38`),
and both archives are currently hosted only as GitHub user attachments rather than in a
pinned public Git repository.

**F3 (note): interleaved zero-weight orbits in `zip2/limit/obstruction.json`.** Page 4
of `Frontier-30-58952.pdf` states that “The baseline $w$ copies the 481 masses from the
certificate in order, with zeros for 142 additional orbits.”
In the file, the 142 zero-weight orbits are interleaved among the 481 nonzero orbits
rather than appended after them; the 481-element nonzero subsequence matches
`measure.json` in order with all endpoint shifts in $[0, 0.0008]$, matching
`limit/check_limit.py` lines 45–47.

**F4 (note): minor command discrepancy in `Frontier-30-58952.pdf`.** Page 3 section 5
says `Run python3 verify.py 8`, whereas `zip2/README.md` and the issue comment say
`python3 -B verify.py 5`. The argument is only the worker thread count and does not
affect verification.

**F5 (note): Python `-I` isolated mode drops sibling imports.** Running `controls.py`,
`audit.py`, or `fast/run_all.py` with `python3 -I` fails with `ModuleNotFoundError`
because `-I` omits the script directory from `sys.path`. Standard `python3 -B` (or
`python3 -EB` with `env -i`) succeeds cleanly.

**F6 (note): confirmation relation and shared theorem.** Both main bounds are confirmed
by an independent clean-room re-implementation (`r1226_decide_v2.c`, written blind
before opening any submission source code) and also reproduced with the producer’s code
(`verify.py` / `check.cpp` and `audit.py` / `batch.cpp`). All three checkers share the
same common-octagon + Brunn–Minkowski mathematical method on the same certificate files.

**F7 (note): supplementary results are sound and separate from the unrestricted bound.**
Theorem 1 ($s_{\text{restricted}}(30) = 6$), Theorem 2 (single-measure barrier
$B = 5 + 2\sqrt{2}/3$), the `Projection-Note.md` 30-square counterexample, and Zip 2’s
$L = 5.896$ reweighting obstruction are all mathematically sound and independently
verified in exact arithmetic.
None enters the proof of $s(30) > 5.8945$ or $s(30) > 5.8952$.

**F8 (note): distinct AI system family from the submission.** The issue and READMEs
attribute computational methods, arguments, code, and drafts to ChatGPT (OpenAI family)
under David Park’s direction; this review was conducted by Gemini, a different system
family.

## Things That Did Not Go to Plan

Two clean-room engineering bugs occurred in this review’s own C decider before reaching
the final uninterrupted `PASS` runs; both were diagnosed and fixed while still blind to
all submission source code, and all intermediate receipts remain frozen in `out/`:

- **Float vertex-proposal loss in frozen `r1226_decide.c` (v1).** On Revision 1, `v1`
  passed 2,815 of 3,423 intervals and returned `FAIL` on 608 (`out/decide-rev1.json`).
  Diagnosing interval 5 showed exact octagon capture was $1.010549$ at the failing box:
  float Sutherland–Hodgman clipping suffered cancellation on grazing thin rectangles, so
  the 3-unit inward nudge dropped vertices.
  Keeping frozen `v1` untouched, we wrote `r1226_decide_v2.c` (still blind to all
  submission code), replacing float polygon clipping with exact `__int128` edge-line
  intersections and raising `MAX_DEPTH` to 72.
- **45-degree octagon-vertex nudge bug in first `v2` run.** The first Revision 2 pass of
  `v2` (`out/decide-v2-rev2.json`) passed all 3,772 intervals `0..3771` and failed 168
  high-angle intervals (`3772..4472`). Diagnosing interval 3772 showed exact octagon
  capture was $1.000340$ while `v2` computed $0.9999994$ because nudging the
  near-vertical octagon vertex $(0.08, 0.70)$ along $(-1, -1)$ stepped outside the
  octagon and dropped that vertex.
  Switching vertex shrinkage to radial scaling toward the origin immediately passed all
  701/701 tail intervals (`out/decide-v2-rev2-tail.json`) and then passed both complete
  certificates in single uninterrupted runs (`out/decide-v2-rev1.json` and
  `out/decide-v2-rev2-full.json`).
- **Interleaved zeros in `r1226_supp.py` on `zip2/limit/obstruction.json`.** Our frozen
  clean-room reader checked `0..480` against `zip2/measure.json` and reported
  `baseline_match_zip2: false` (while still verifying exact bound $0.999999976973 < 1$);
  reading `limit/check_limit.py` after the clean-room phase revealed the 142 zero-weight
  orbits are interleaved, and `out/controls-v2-k1.json` verified exact order-preserving
  agreement on the 481 nonzero entries (F3).

## Questions for the Owner

This review decides none of these.

1. **Retention and pin.** Both archives were retrieved directly from GitHub
   user-attachments and verified by SHA-256 here, with no licence for Park’s own files
   (F2). Should the import lane retain them under the submitter-presumption rule (with a
   licence follow-up bead) or wait for Park’s pinned public repository?
2. **Revision 1 vs Revision 2.** Revision 2 ($7369/1250 = 5.8952$) strictly supersedes
   Revision 1 ($11789/2000 = 5.8945$) by $7/10000$; whether to register both or only
   Revision 2 (noting Revision 1 in history) is the owner’s call.
3. **Supplementary results.** Whether Theorem 1 (restricted optimum $6$) and Theorem 2
   (single-measure barrier $5 + 2\sqrt{2}/3$) should be tracked as separate non-register
   notes or literature/campaign records, and whether `S3` is the right significance rung
   for $s(30) > 7369/1250$.

## Questions for the Author

1. Would you publish both archives (or their contents) in a pinned public Git repository
   with an explicit licence covering your newly authored files and the SHA-256 of
   `Frontier-30-58952.zip` (F2)?
2. In `Frontier-30-58952.pdf` page 4, would you clarify that the 142 zero-weight orbits
   are interleaved among the 481 nonzero orbits in `limit/obstruction.json` (F3), and
   harmonize the `verify.py 8` vs `verify.py 5` command on page 3 (F4)?
3. Is “David Park initiated and directed the investigation; ChatGPT developed the
   methods, arguments, verification code, and drafts” the exact credit and AI disclosure
   you want recorded?

## Verdict

**Both unrestricted lower bounds hold without gap.** $s(30) > 11789/2000 = 5.8945$
(Revision 1) and $s(30) > 7369/1250 = 5.8952$ (Revision 2, superseding Revision 1) are
confirmed, **independently re-implemented** from the PDF specifications in exact
`__int128` / `Fraction` arithmetic (`r1226_decide_v2.c` and `r1226_premises.py`, written
blind before opening any submission source code, passing all 3,423/3,423 and 4,473/4,473
intervals and refusing all negative controls) and also **reproduced with the producer’s
code** (`verify.py` / `check.cpp` and `audit.py` / `batch.cpp`, matching all bundled
node counts identically).
All four supplementary results are likewise sound and independently verified.

## After the Freeze

Written after the findings freeze (`2b1763b4c0`).

- **No earlier review to compare.** `main` at `0d33cc5b21` holds no earlier review of
  #1226. The intake entry in `packing/campaign/result-requests.yaml` noted that the
  previous session received HTTP 403 on the two GitHub user-attachment URLs and
  therefore read neither archive; this session retrieved both cleanly at HTTP 200 and
  verified the stated SHA-256 of `Thirty-Squares-Public.zip`.
- **No changes to verdict or findings after `2b1763b4c0`.** All measurements, receipts,
  and graded findings above were frozen in `frozen/findings.txt` prior to drafting this
  document.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing; the choices are the owner’s.

**Kind:** `lower-bound`, one count ($n = 30$), two unrestricted certificates (Revision 2
superseding Revision 1), plus four supplementary results.
Each unrestricted certificate is self-contained and depends on no previously registered
result.

- **Verification (`V`):** both unrestricted bounds carry self-contained machine
  certificates that replay completely and pass all exact premises and negative controls,
  supporting **`V3`**.
- **Confirmation (`C`):** both bounds are confirmed by a complete, blind, clean-room
  **independent re-implementation** (`r1226_decide_v2.c` + `r1226_premises.py`) AND
  complete offline **reproduction with the producer’s code** (`verify.py` / `check.cpp`
  and `audit.py` / `batch.cpp`), supporting **`C3`** (independent re-implementation of
  the same octagon + Brunn–Minkowski theorem; a method-distinct checker such as
  `sqverify-fast` has not been run).
- **Significance (`S`):** **`S3`** for Revision 2 ($s(30) > 7369/1250 = 5.8952$): a
  single-count improvement of $+0.00180999$ over `T-375` (`S4`, $5.89339001$), closing
  $1.70\%$ of the gap to $6$, matching the scale of single-count lower-bound advances
  scored `S3` (such as #1225 at $n = 38$, $+0.0021$). Revision 1 ($+0.00110999$) is
  superseded once Revision 2 stands.
- **Novelty:** both $5.8945$ and $5.8952$ are strictly above the register’s $5.89339001$
  (`T-375`) at $n = 30$, with no competing open issue at $n = 30$.
- **Credit and AI disclosure as stated:** David Park (`davidpark7500-code`,
  `@davidwilliamp`) initiated and directed the investigation; ChatGPT developed the
  computational methods, mathematical arguments, verification code, and drafts; building
  on Joost de Winter (issue #1060, `e4c15d87fca5debc`), Hiroaki Hosono (`wand125`), and
  the Squares Project.

## What I Ran

Host: 10-core Apple Silicon macOS (arm64), Apple Clang 21.0.0, project Python 3.14.7
(`.venv/bin/python3`).

| Run | Result | Wall (s) | CPU / worker-wall (s) |
| --- | --- | ---: | ---: |
| Synthetic self-tests (`r1226_selftest.py`, `selftest-v2.json`) | all `PASS` (`K0a`–`K0h`) | ~2 | ~2 |
| Clean-room exact premises (`r1226_premises.py`) and 4 supplementary checks (`r1226_supp.py`) | all `PASS` (see F3 for interleaved zeros) | ~12 | ~12 |
| Clean-room controls (`r1226_controls.py` `K1`–`K8`, `controls-v2-k1.json`) | all `PASS` | ~85 | ~80 |
| Clean-room `r1226_decide_v2.py` Rev 1 (3,423 intervals, 8 workers) | `PASS`, 3,423/3,423 (34,620,111 nodes) | 375.2 | 2,971.3 |
| Clean-room `r1226_decide_v2.py` Rev 2 (4,473 intervals, 8 workers) | `PASS`, 4,473/4,473 (47,144,521 nodes) | 459.5 | 3,627.4 |
| Isolated offline producer replay `zip1/bound/verify.py 8` | `PASS`, 34,620,199 nodes | 75.4 | 531.0 |
| Isolated offline producer replay `zip2/verify.py 8` | `PASS`, 47,144,767 nodes | 99.9 | 714.7 |
| Isolated offline producer replay `zip2/audit.py` | `PASS`, 4,484 intervals, 47,248,746 nodes | 159.5 | 903.2 |
| Seven isolated offline quick producer replays | all `PASS` | ~30 | ~30 |
| Superseded diagnostic clean-room runs (`decide-rev1.json`, `decide-v2-rev2.json`, `decide-v2-rev2-tail.json`) | diagnosed & fixed blind (see above) | 1,571.3 | 11,236.6 |

Final deciding clean-room passes plus controls, premises, supplementary checks, and all
isolated producer replays: **8,871 CPU-seconds (~2.46 CPU-hours)**. Including the three
superseded diagnostic runs during blind clean-room development: **20,108 CPU-seconds
(~5.59 CPU-hours)** total across the lane.

## Relation to the Import

This review is strictly review-only and modifies no register, frontier case, witness,
claim, or campaign file.

- **For the import lane (`think-kk7y`).** Both archives are verified by SHA-256 above
  (`fd80ed4ba1dc24e2024cdb5dc07bf12cc14a929d41e58da1ab8584511ecb8d7b` and
  `7864ad7a0a9b37a3ed670387b8bed65f879f3082610e670c2f1d9edbbdac6f38`); no third-party
  files were copied into this repository.
  The deciding clean-room receipts are `out/decide-v2-rev1.json` and
  `out/decide-v2-rev2-full.json`, alongside premises (`out/premises-rev1.json`,
  `out/premises-rev2.json`), controls (`out/controls.json`, `out/controls-v2-k1.json`),
  supplementary checks (`out/supplementary.json`), and isolated offline producer replay
  logs (`out/source-replay-rev1.log`, `out/source-replay-rev2.log`,
  `out/source-replay-rev2-audit.log`, `out/source-quick-replays.log`).
- **Recommended primary entry:** Revision 2 ($s(30) > 7369/1250 = 5.8952$) supersedes
  Revision 1 ($11789/2000 = 5.8945$) and raises `n = 30` by $+0.00180999$ above `T-375`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
