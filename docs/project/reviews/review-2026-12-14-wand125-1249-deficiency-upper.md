# wand125’s Uniform Deficiency Upper Bound $c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$ (#1249): Stage 4 Mathematical Review

**Date:** 2026-12-14 UTC. **Subject:** the claims of issue
[#1249](https://github.com/jlevy/squares/issues/1249)
(“$c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$ for every integer $K \ge 2$: registration
request”, filed 2026-12-14T10:56:08Z by `wand125`), pinned at
[wand125/square-packing@b4ed3157](https://github.com/wand125/square-packing/tree/b4ed315701592dab2b5013aa07f6d749369dcd5d/problems/square-deficiency)
and release
[square-deficiency-v1](https://github.com/wand125/square-packing/releases/tag/square-deficiency-v1):

1. **Theorem 1 (Uniform bound for every integer $K \ge 2$):** There exists a packing of
   $K^2 - C$ closed unit squares with pairwise disjoint open interiors in a square of
   side strictly less than $K$, with $0 < C < 25 K^{3/8}$ (and $C < K^2$), yielding
   $$c^*(K) \;\le\; \lceil 25 K^{3/8} \rceil - 2 \qquad (\forall K \in \mathbb{Z},\; K \ge 2).$$
   The proof partitions $K \ge 2$ into three regimes:
   - $2 \le K \le 32$: the $(K - 1) \times (K - 1)$ axis-parallel grid;
   - $33 \le K \le 2^{92}$: 2,778 consecutive integer intervals verified in exact
     rational and integer arithmetic;
   - $K > 2^{92}$: an analytic parameter choice and rational interval estimates proving
     $C / K^{3/8} < 24.962 < 25$.
2. **Theorem 2 (Asymptotic bound):** As $K \to \infty$ through the integers,
   $$c^*(K) \;\le\; 64\left(\frac{\sqrt{2}}{6}\right)^{3/4} K^{3/8} + O(K^{7/20}),$$
   with leading coefficient $64(\sqrt{2}/6)^{3/4} \approx 21.649745$.

| Release Asset (`square-deficiency-v1`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `square-deficiency-v1.tar.gz` | 66,913,486 | `fd05a8cf8299d7e8a3b159b8740fdcdaf49864fefb1a55583188bfdbef059882` |
| `PAPER.pdf` | 495,290 | `e6dd1bf0523a0815f25905a25ad6e6021a2c1774308438aebf6cd3d1c9b486f7` |
| `PAPER-source.zip` | 164,719 | `5ba17f77f78d4ae5a6fd716da4fadc3a36e00b23804dc623fec5ec6ffd3e5ac6` |
| `problems/square-deficiency/PAPER.md` (git pin & tarball, identical) | 48,692 | `1b1846b8019729e532b503e6d095f97c6066a98b9e6d04d63218952e81b684dd` |

Full SHA-256 pins for all release assets and git files at `b4ed3157` are retained in
[`out/custody-pins-1249.json`](../../../packing/resources/web/wand125-1249-review-2026-12-14/out/custody-pins-1249.json).

**Reviewed at:** `main` at `30d54c2f91`, `wand125/square-packing@b4ed3157`, and release
`square-deficiency-v1`.

**Reviewer:** Gemini, strongest tier, high reasoning: an AI reviewer run as a blind
Stage 4 mathematical and computational review lane, prompted independently of any triage
or records lane. The lane froze its plan and controls, then its pre-inspection checkers,
then its clean-room interval, tail, and SAT findings before opening any `.py` or `.cpp`
file of the source; all digests are retained in
[`packing/resources/web/wand125-1249-review-2026-12-14/`](../../../packing/resources/web/wand125-1249-review-2026-12-14/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: mathematically sound; no blocking, major, or minor mathematical defect found.
The finite 2,778-interval cover ($33 \le K \le 2^{92}$) and the $K > 2^{92}$ rational
tail estimates are independently re-implemented clean-room in exact Python `Fraction`
arithmetic and match every single reported count and bound; both your Python and C++/GMP
verifiers also reproduce completely.**

- **Grid range and ceiling arithmetic:** All 31 exact integer inequalities
  $(2K - 1)^8 < 25^8 K^3$ hold for $2 \le K \le 32$ (in fact the $(K-1)\times(K-1)$ grid
  satisfies $2K - 1 < 25 K^{3/8}$ through $K = 57$ and fails from $K = 58$). The strict
  implication $C < 25 K^{3/8} \implies c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$ holds on
  every integer $K \ge 2$, including exact 8th powers $K = m^8$ where $25 K^{3/8}$ is an
  integer ($K = 256, 6561, 65536$).
- **All 2,778 intervals independently re-implemented clean-room:** Written solely from
  `PAPER.md` and `finite/README.md` before opening any source code,
  `r1249_clean_intervals.py` checked contiguous gap-free coverage of $[33, 2^{92}]$ and
  recomputed every column of all 2,778 rows in exact `Fraction` arithmetic (`3,231.5 s`
  CPU): 160 Profile $-2$, 336 Profile $-1$, and 2,282 split-end intervals, **4,039,288**
  accepted intermediate blocks (one end per band), endpoint deficit sum
  **36,893,768,240,716**, all transfer conditions, and the tightest ratio at
  $[13{,}354{,}663{,}937,\; 13{,}388{,}218{,}368]$ with $C = 156{,}694$
  ($C/l^{3/8} \approx 24.999999831$, exact margin
  $25^8 l^3 - C^8 = 19{,}601{,}821{,}694{,}725{,}694{,}777{,}901{,}769{,}902{,}460{,}609 > 0$).
- **Explicit clean-room SAT geometry verification:** Our frozen exact rational
  Separating Axis Theorem verifier (`r1249_sat_verifier.py`) checked 10 explicit Profile
  $-2$ packings across both endpoints of 5 intervals
  ($K = 33, 34, 35, 36, 41, 42, 53, 54, 81, 84$) and two full two-block split-end +
  rotated gap isometry + 5-trapezoid packings ($K = 140$, $N = 19{,}260$, 98,684 pairs;
  transferred $K = 132$, $N = 17{,}084$, 88,944 pairs, identical $C = 340$), accepting
  every valid packing and refuting all 7 negative controls.
- **$K > 2^{92}$ tail proof and Theorem 2 independently re-implemented:** Written solely
  from `PAPER.md` Sections 6–10 and `tail/RANGES.md`, `r1249_clean_tail.py` verified
  every Section 7 row, every Section 8–9 rescaled rational interval, the sum $6.94$, and
  Equation (25) ($\le 24.96139146 < 24.962$ at $r \in \{0.61, 0.641\}$), plus Theorem
  2’s leading coefficient
  $64(\sqrt{2}/6)^{3/4} \in [21.6497449580096469, 21.6497449580096470]$ and
  $O(K^{7/20})$ error exponent.
- **Source replays after findings freeze:** C++17/GMP `finite/check.cpp` passed in
  `23.03 s` CPU (`75.79 s` wall) and Python `verify.py` returned `PASS all` in
  `156.12 s` CPU (`394.05 s` wall), covering all 11 parts (including the 986 small
  packings, 2 power packings, 3 nested hull-coordinate proofs, and all negative tests).

## Claims by Status

| Claim of #1249 | Status | Result |
| --- | --- | --- |
| $(K-1)\times(K-1)$ grid covers $2 \le K \le 32$ | independently re-implemented (clean-room) | all 31 exact integer checks hold (grid holds through $K = 57$) |
| $C < 25 K^{3/8} \implies c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$ | re-derived; boundary-checked | exact for all $K \ge 2$, including exact 8th powers $K = m^8$ |
| Geometric lemmas (Sections 2–4) and Transfer Lemma (Section 5) | re-derived; SAT-checked on explicit instances | airtight; 10 Profile $-2$ + 2 split-end explicit packings SAT-verified |
| Finite cover $33 \le K \le 2^{92}$ (2,778 intervals, 4,039,288 blocks, $\sum C = 36{,}893{,}768{,}240{,}716$) | independently re-implemented (clean-room); also reproduced with producer’s Python and C++/GMP code | exact match across all three implementations; zero gaps |
| Analytic tail proof $K > 2^{92}$ ($C/K^{3/8} < 24.962$) | re-derived; rational estimates independently re-implemented (clean-room) | every Section 7–9 bound reproduced; upper coefficient `24.96139146` |
| Theorem 2: $c^*(K) \le 64(\sqrt{2}/6)^{3/4} K^{3/8} + O(K^{7/20})$ | re-derived; 50-digit interval-checked | constant `21.649744958...`; error $O(h^{14/5}) = O(K^{7/20})$ exact |
| 38.5% reduction vs Ryu v1.1 `40.62` and ledger comparison | independently re-implemented (exact integers + intervals) | `38.454%` vs `40.62`; beats all theorem-wide ledger rows for $K \ge 145{,}265$ |

## Scope and Custody

- **Before Commit 1 (`167bac7d`):** Read only GitHub issue #1249 (body and comment) and
  repository records (`asymptotic-waste-bounds.yaml`, `deficiency_family.py`). Froze
  plan and controls `W-CTRL-1..6`.
- **Before Commit 2 (`c8d950ec`):** Wrote and self-tested `r1249_bounds_and_compare.py`
  and `r1249_sat_verifier.py` on synthetic controls only; froze digests.
- **Before Commit 3 (`b4a91323`):** Cloned `wand125/square-packing@b4ed3157` with
  `--no-checkout` and downloaded release `square-deficiency-v1` into external scratch
  space; verified `SHA256SUMS`; confirmed release `PAPER.md` is byte-identical to git
  `b4ed3157`. Read ONLY `PAPER.md`, `README.md`, `ASSET.json`, `finite/README.md`,
  `tail/README.md`, `tail/RANGES.md`, and the CSV headers.
  Wrote and ran `r1249_clean_intervals.py`, `r1249_clean_tail.py`, and
  `r1249_sat_geometry_probe.py`; froze all findings before opening any source `.py` or
  `.cpp` file.
- **After Commit 3:** Inspected `verify.py` and `finite/check.cpp` for safety and ran
  both replays in isolated scratch space (`out/source-replay.log`). No third-party
  source file is copied into this repository.

## Mathematical Audit

### Section 2: Block Lemma (Columns Joined to Horizontal Rows)

With $a = (1-t^2)/(1+t^2)$, $u = 2t/(1+t^2)$, $q = 1-a$, $T = u/a$, $\lambda = 1/a$,
$d = 1 + zT$, $w = u - za$, $Z = qd/(z\lambda)$, $\kappa = (\lambda - 1)Z = q^2 d / z$,
and $c = T + \lambda - 1$:
- The coordinate $\xi = x + Ty$ advances by $\lambda$ along edge $(a, u)$ and by $0$
  along $(-u, a)$, turning the ceiling $y \le \chi + zx$ into $dy \le \chi + z\xi$.
- Because $z \le T$, $w = a(T - z) \ge 0$ and $a + zu > 0$, so $y - zx$ attains its
  maximum on every tilted square at its top-right corner.
  In column $i$ ($0 \le i < P$),
  $d y_{\mathrm{top}} = \varrho(M) + qd J_i + z\lambda \le r(s) + z(i+1)\lambda = \chi + z\xi$
  since $qd J_i \le z i \lambda$. Least $x$ is
  $s + i\lambda - (Ma + qJ_i)T \ge s - MT \ge 0$.
- On a nonempty horizontal row $j$ ($0 \le j < M$, $p_j = \lceil(j+1)Z\rceil < P$), the
  top-left corner satisfies
  $r(s + p_j\lambda - jT) \ge (Ma + (j+1)q)d + w - jzT \ge (j+1)d + w - jzT = j + 1 + w + zT > j + 1$.
- Disjointness: columns separate in $\xi$; rows separate in $y$; for $i < p_j$, column
  $i$ has $\xi \le s + p_j\lambda$ while row $j$ has $\xi \ge s + p_j\lambda$; for
  $i \ge p_j$, column $i$ has $y \ge J_i \ge j + 1$ while row $j$ has $y \le j + 1$.
  Total count is $\sum_j p_j + \sum_j (P - p_j) = MP$.
- Boundary (4): on column $i$,
  $\xi - \kappa y < s + i + \lambda + \kappa < s + P + c = e$; on nonempty row $j$
  ($p_j < (j+1)Z + 1$), the top-right corner satisfies
  $\xi - \kappa y < s + P + (j+1)\kappa + (\lambda - 1) - j\kappa + T - \kappa = e$
  (exact cancellation of $j\kappa$), and $j + 1 < P/Z = J$ yields
  $\xi < e + \kappa J = V$.

### Section 3: Frame, Two-Block Split, and Gap Isometry

- $t_b = 1/b + 1/b^3$ gives $\epsilon = b - W = 2t_b(bt_b - 1)/(1 + t_b^2) > 0$ and
  $L_0 = K - \epsilon < K$. The $(K-b)^2$ grid, right band $[K-b, L_0]\times[0, L_0]$,
  and top band $[0, K-b]\times[K-b, L_0]$ tile $[0, L_0]^2$ with disjoint interiors.
- In each band, central row $j$ occupies
  $y - zx \in [\chi + j/\gamma, \chi + (j+1)/\gamma]$, and
  $\ell - 2\chi - zW = R/\gamma$, so $\mathcal{T}(\chi, z, W)$ and its half-turn are
  disjoint from the $bR$ central squares whenever $\chi > 0$.
- The ceiling for $m$ in (6) gives $r(s) \ge \varrho(m)$ because the coefficient of $m$
  is $1/\gamma - a + zqT$; choosing $s_2^0 = s + ad/z$ adds exactly
  $ad = \varrho(m+1) - \varrho(m)$ to the ceiling, so Block 2 gains one level at the
  same tilt.
- The orthogonal reflection-rotation $(x, y) = (s_2 - aX - uY, -uX + aY)$ maps
  $x + Ty \le s_2$, $x + \tau y \ge e$, $y \ge 0$, $y \le \chi + zx$ exactly to
  $0 \le X \le W_m - \zeta Y$ and $TX \le Y \le H + S_m X$ (using
  $u - a\tau = a\kappa$). The three gap trapezoids (Bottom $Y \le G$, Middle
  $G \le Y \le U$, Top $U \le Y$) are strictly separated by $G < U = H - G$ and stay
  inside $X \le W_m - \zeta Y$ and $TX \le Y \le H + S_m X$.
- Subtracting $(K-b)^2 + b(K - 2m_V) + b(K - b - 2m_H)$ and the four ends from $K^2$
  yields Equation (7) identically.

### Sections 4–5: Chain Endings and Transfer Lemma

- Closing with rows (11): $p_j \le W_j = \min(P, (j+1)Z + 1)$ guarantees every row ends
  at or before $L$; $L - s \ge \lambda P$ gives $n_j \ge 0$; $P - 1 < (H+1)Z$ gives
  $J_i \le H$ for all $i < P$, so $\sum_{j<H} p_j = PH - \sum_i J_i$ and the total count
  matches $N_0$ identically.
  Top rows ($j \ge H$) satisfy $\xi = ((j+1)d - \chi)/z > v$ since $j + 1 > Y = r(v)/d$,
  so they clear all tilted columns.
- Transfer Lemma: shortening $K \in [l, k]$ by $\Delta K = k - K$ shrinks both $\ell$
  and $R$ by $\Delta K$, raising $y_0$ and $\chi$ by
  $\frac12 \Delta K (1/\gamma - 1) \ge 0$. Keeping the original end coordinates
  (including the original $\chi$ in the left trapezoid’s map $(y', \chi - x')$) keeps
  the lower end inside $y - zx \le \chi \le \chi'$ and its half-turn inside
  $y - zx \ge \ell' - \chi - zW \ge \chi' + R'/\gamma$, preserving disjointness and
  keeping $C$ constant across $[l, k]$.

### Sections 6–10: Area Loss Identities, Tail Proof ($K > 2^{92}$), and Theorem 2

- Equations (13)–(16) were re-derived term-by-term: in (13), $\kappa = q^2 d/z$ cancels
  the quadratic $M^2$ term; in (15), $\lambda a = 1$, $\lambda q = \lambda - 1$, and
  $z P \lambda = J q d$ cancel $MP + \kappa J^2/2$ identically and combine
  $c(Ma + qJ/2)$ with $\frac12 qJc$ into $(Ma + qJ)c$.
- Every numerical step of Sections 7–9 was independently verified in exact `Fraction`
  and exact rational interval arithmetic (`FInt`) by `r1249_clean_tail.py`: all 5
  Section 7 table rows, all Section 8–9 rescaled inequalities from `tail/RANGES.md`
  (obtaining $\lvert e_{1,\mathrm{first}}\rvert / t^2 \le 2.6579 < 22$,
  $\lvert e_{1,\mathrm{second}}\rvert / t^2 \le 2.2994 < 20.625$,
  $\zeta h^3 \in [8.36, 10.22]$), the outside 4-subinterval convex trapezoidal integral
  `2.12698 < 2.127`, the contact block cost `1.15491 < 1.155`, the normalized sum
  `6.94`, and Equation (25) giving `24.84807` at $r = 0.61$ and `24.96139146` at
  $r = 0.641$ (strictly below `24.962 < 25`).
- Section 10 (Theorem 2): choosing $i = \lceil(\rho K^{1/8})^{1/10}\rceil$,
  $h = i^{10}$, $A = h^{1/5}$, $F = 2 h^{17/5}$, and $G = h^{14/5}$ concentrates the
  leading $h^3$ loss entirely in the primary blocks ($2\sqrt{2K}/h$) and the two outside
  trapezoids ($2 \cdot 2 h^3 = 4 h^3$, since $\omega \to 1/2$ minimizes
  $4\omega + 1/\omega$ at $4$), while every remaining region (contact block, middle
  sub-trapezoids at scale $h^{3/5}$, two caps, and $O(h^{-1/10})$ tenth-root rounding
  around the stationary point $\Phi'(\rho) = 0$) contributes
  $O(h^{14/5}) = O(K^{7/20})$. At $\rho = (\sqrt{2}/6)^{1/4}$,
  $\Phi(\rho) = 4(2\sqrt{2}/\rho + 4\rho^3) = 64\rho^3 = 64(\sqrt{2}/6)^{3/4} \approx 21.649744958$.

## Comparison Against the Existing Ledger (`asymptotic-waste-bounds.yaml`)

Decided in exact integer arithmetic (one $K$ at a time to $K = 220{,}000$, and for all
$K \ge 220{,}000$ by an interval-certified tail lemma in `r1249_bounds_and_compare.py`):

| Existing statement in `deficiency_upper_bounds` | Comparison with $\lceil 25 K^{3/8} \rceil - 2$ |
| --- | --- |
| Grid $2K - 2$ / atlas ($2 \le K \le 18$, $n \le 324$) | Grid and atlas are strictly smaller at every $K \le 18$ (no $n \le 324$ case moves) |
| Kevin Fang T-163 ($k - 1 - F(k)$, $k \ge 15$) | T-163 stays strictly smaller on its entire current window ($15\text{–}33, 36\text{–}38$) |
| Sungjoon Ryu Thm 1.4 ($8\lceil\sqrt{k-4}\rceil - 1$, $k \ge 6$) | wand125 first smaller at $K = 8{,}469$; strictly smaller for all $K \ge 9{,}030$ |
| Kevin Fang Thm A ($\lceil\sqrt{32k}\rceil$, $k \ge 6$) | wand125 first smaller at $K = 144{,}454$; strictly smaller for all $K \ge 144{,}857$ |
| Evan Daniel `RyuLayers` ($4\lceil\sqrt{2k-7}\rceil - 1$, $k \ge 7$) | wand125 first smaller at $K = 143{,}652$; strictly smaller for all $K \ge 145{,}265$ |
| Sungjoon Ryu Thm 1.2 ($20.668 k^{2/5} + 0.623$, $k \ge 1.6 \times 10^7$) | wand125 is strictly smaller for every $K \ge 1.6 \times 10^7$ (crossing near $K \approx 2{,}022$) |
| Sungjoon Ryu Thm 1.6 (5 finite certificates, $10^5\text{–}10^8$) | Ryu’s 5 isolated certificates remain slightly smaller than $\lceil 25 K^{3/8} \rceil - 2$ (e.g. `24,790` vs `24,998` at $10^8$) |
| Sungjoon Ryu v1.0 & v1.1 ($k^{3/8}$ tiers, best `40.62` from $3.4 \times 10^{26}$) | wand125 is strictly smaller everywhere; `25` is `38.454%` below `40.62` (`40.603%` below `42.09`) |

## Findings

All three findings are **notes** (zero blocking, major, or minor mathematical defects):

- **F1 (note — tie-breaking and early-exit fallback in `intervals.csv`):** Two minor
  implementation conventions surfaced during clean-room re-implementation and are
  mathematically sound: (i) on row 501 (`[8757706753, 8791261184]`), plain columns and
  the chain tie at `3,464` in `bottom_V` and the certificate picks plain columns (`0`
  steps, i.e. `plain >= chain`); (ii) on row 1229 (`[63216549889, 63350767616]`),
  `bottom_V` encounters $P < 1$ on trial step 2 and falls back to plain columns
  (`12,414`, `0` steps), matching Section 4’s “Require $P, M' \ge 1$”.
- **F2 (note — folder-level licence clarity):** `wand125/square-packing@b4ed3157` has no
  `LICENSE` file inside `problems/square-deficiency/` or `problems/`; root `LICENSE.md`
  says “If a folder has no `LICENSE`, the nearest enclosing folder’s license applies”,
  leaving the intended licence for `problems/square-deficiency/` implicit (while
  `small/UPSTREAM-LICENSE.txt` retains Evan Daniel’s MIT notice).
  No third-party code is copied into this repository; pin by commit and release
  checksums only until clarified.
- **F3 (note — registration hook in `deficiency_family.py`):** Adding this row to
  [`packing/frontier/asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml)
  under `deficiency_upper_bounds` requires registering wand125’s statement in
  `packing/cases/asymptotic/deficiency_family.py` so `test_deficiency_family.py`
  recomputes Kevin Fang’s T-163 `record_scope.assessment` cleanly.

## Recommended Registration Metadata

- **Target record:** `packing/frontier/asymptotic-waste-bounds.yaml`
  (`deficiency_upper_bounds`, `exponent: 0.375`); do not add to `results.yaml` (settles
  no finite count $n \le 324$).
- **Rungs:** **`V3/C1`** for the whole unformalized theorems (with `C3`-grade clean-room
  independent exact confirmation of all 2,778 intervals, the Sections 7–9 rational tail
  inequalities, and explicit SAT packings, plus full reproduction with the producer’s
  Python and C++/GMP verifiers, stated beside the rung; no human oversight record, so
  below `V4/C4` and rung 5).
- **Significance:** **`S4`** (reusable two-block split-end and rotated three-trapezoid
  gap construction establishing the first uniform $O(K^{3/8})$ deficiency upper bound
  valid for every integer $K \ge 2$, cutting Ryu’s best asymptotic constant by 38.45%
  and overtaking every theorem-wide bound in `deficiency_upper_bounds` from
  $K = 145{,}265$ onward).

## Questions for the Author

1. Could you add an explicit `LICENSE` file in `problems/square-deficiency/` (or state
   the intended licence in `problems/square-deficiency/README.md`) so downstream
   archives know the exact redistribution terms for the manuscript and supplement?

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
