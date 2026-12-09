# De Winter’s Pure-Python Restricted Sub-Claims for Twenty Unit Squares (#1055): Stage 4 Mathematical Review

**Date:** 2026-12-07. **Subject:** GitHub issue
[#1055](https://github.com/jlevy/squares/issues/1055) (bead `think-guls` for the
extension comment
[7058955337](https://github.com/jlevy/squares/issues/1055#issuecomment-7058955337);
`think-6ul3` for the original `s(20) > 99/20` claim remains separate and blocked): Joost
de Winter’s pinned archive `attachments/n20-proof-499755.zip` at
`JoostdeWinter/square-packing@dad9c3fd3443bcb9f8950bc302445bdf1e3fbbcc` (1,425,895
bytes; SHA-256 `475d7ef50e21ce4a83cfb4c8415c9e9852d619beeade5c4c8745c2c963d6c867`),
specifically its unblocked pure-Python restricted sub-claims:

1. `common-orientation` (minimum enclosing side for 20 parallel unit squares across all
   common tilts $\theta$, closed board $S = 5$ excluded whenever
   $\theta \not\equiv 0 \pmod{\pi/2}$).
2. `n20-one-axis-equal-magnitude` (one axis-aligned unit square and 19 independently
   signed equal-magnitude tilts $\pm\theta$ on $0 \le \tan(\theta/2) \le 1/24$, proving
   $S < 5$ impossible and $S = 5$ attained at $\theta = 0$).
3. `small-equal-tilt` (the $0 < \tan(\theta/2) \le 1/24$ sub-lemma of
   `n20-equal-absolute-tilt`, proving $S < 5$ impossible for 20 independently signed
   tilts $\pm\theta$ on that small-angle band).

**Reviewed at:** `main` commit `55d4851201` (staged on `fee3631cbd`, after Wave B
`T-374` raised [`packing/frontier/n-020.md`](../../../packing/frontier/n-020.md)’s
unrestricted verified lower bound from `393/80 = 4.9125` to
`491274373/100000000 = 4.91274373`); retained preparation packet
[`packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/README.md).

**Reviewer:** Gemini (AI review), stage 4 clean-room verification lane (`think-guls`).
The verifiers were written after reading the contributor’s proof notes and MIT-licensed
Python sources, so this review is an independent clean-room reimplementation after
source exposure rather than a blind review.
None of the verifiers import or execute any contributor Python module, and zero files
from unlicensed `Mira-Cult/math@78bec6aacebf304d942a9225e16c2f18165778ff` were
extracted, copied, compiled, or run.
All arithmetic uses Python 3.14 standard-library integers and exact rationals
(`fractions.Fraction`) with no third-party packages.
Retained review programs (stored as `.py.txt`, matching the packet convention) and
receipts live in
[`packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/README.md).
This review is not a human oversight record.

## Summary for the Author

**Verdict: accepted (`V3/C3`, `S2`) for the restricted theorems `common-orientation` and
`n20-one-axis-equal-magnitude`, and for the `small-equal-tilt` ($0 < t \le 1/24$)
sub-lemma, with licence-boundary and scope notes (F1–F7).** All unrestricted lower
bounds and large-angle-dependent claims on `#1055` remain strictly blocked on
`Mira-Cult/math@78bec6aa` licensing.

- **`common-orientation` (all angles, closed board $S = 5$)—accepted (`V3/C3`).**
  Independent clean-room verification confirms the exact zero-tilt packing at $S = 5$
  and 16-cell pigeonhole exclusion for $S < 5$; all 41 polynomial Farkas duals and all
  5,685 near-zero separation graphs across 120 vacancy permutations (33 rotational
  classes, 1,686 representative graphs, 0 uncovered) on $0 < t \le 1/31$; all 7,360
  excluded subsets covering all 1,647,030 twenty-cell selections across 31 contiguous
  middle intervals on $1/31 \le t \le 3/20$ using outward-rounded integer hulls; and all
  27 closed-boundary fractional covers checked directly pixel-by-pixel across 55,724
  pixels on $3/20 \le t \le 21/50$ (covering $\tan(\pi/8) = \sqrt{2} - 1$), with largest
  fractional mass `198571571/10000000` (`19.8571571 < 20`). All 14/14 predeclared
  controls passed. Zero Mira-Cult dependency.
- **`n20-one-axis-equal-magnitude` ($0 \le t \le 1/24$)—accepted (`V3/C3`).** Closing
  the two remaining open items in
  [`packing/campaign/result-requests.yaml`](../../../packing/campaign/result-requests.yaml)
  and the November preparation packet, clean-room verification checks all 8 exact
  rational and polynomial geometric reduction prerequisites on $[0, 1/24]$, re-verifies
  all 576 polynomial certificates in `one_axis_24.json.gz`, enumerates all 3,671
  canonical $D_4$ cases from accepted `case-clauses.json.gz` and
  `path-covariance.json.gz` (matching all 16 pilot cases identically and yielding
  273,584 Boolean separation graphs with 3,671 DPLL nodes), extracts exact geometric
  rules directly from `(vacancy, sign_mask, aligned_index, graph_mask)`, and verifies
  explicit rule-set inclusion `cert_rules <= graph_rules` for all 273,584/273,584 graphs
  (0 uncovered; 532/576 distinct verified certificates used under anchor indexing).
  All 11/11 predeclared controls passed.
  Zero Mira-Cult dependency.
- **`small-equal-tilt` ($0 < t \le 1/24$ sub-lemma of
  `n20-equal-absolute-tilt`)—accepted (`V3/C3` as a small-angle sub-lemma only).**
  Clean-room verification proves all 6 exact geometric prerequisites on $[0, 1/24]$,
  re-verifies all 117 polynomial certificates in `equal_tilt_through_24.json.gz`
  (byte-identical to `proofs/equal_tilt_through_24.json.gz` in the pinned ZIP), excludes
  all 992 one-diagonal chains, and enumerates all 3,636 surviving sign assignments (240
  uniform-sign assignments delegated to verified `common-orientation`; 3,396 mixed-sign
  assignments in 430 $D_4$ orbits, of which 174 are UNSAT by path exclusions and 256
  representatives yield 26,611 mixed contact graphs), covering all 26,611/26,611 graphs
  (0 uncovered). All 11/11 controls passed.
  Zero Mira-Cult dependency for $t \le 1/24$; the full `n20-equal-absolute-tilt` theorem
  remains blocked on the `[1/24, 23/25]` large-angle band.
- **Unrestricted lower bounds and `[1/24, 23/25]` large-angle band—strictly blocked.**
  `n20-lower-99-over-20` (`think-6ul3`, $s(20) > 4.95$), `n20-lower-99951-over-20000`
  (`think-guls`, $s(20) > 4.99755$), `side-five-screen`, `large-angle`
  (`[1/24, 23/25]`), full `n20-equal-absolute-tilt`, and `n20-angle-diversity` all
  depend on 20 embedded C++ and geometry files from
  `Mira-Cult/math@78bec6aacebf304d942a9225e16c2f18165778ff` without an upstream licence
  grant. No public replay, vendoring, or verification of those claims may proceed until
  that licence is resolved or an independent first-party geometry kernel replaces it.
- **Frontier boundary, custody, and OR-18.** None of these restricted theorems raise the
  unrestricted lower bound in
  [`packing/frontier/n-020.md`](../../../packing/frontier/n-020.md)
  (`verified_lower_bound: 491274373/100000000 = 4.91274373` after Wave B `T-374`, raised
  from the pre-Wave-B baseline `393/80 = 4.9125` at review commit `55d4851201`;
  `status: open`). Every input digest matches the pinned archive and accepted repository
  receipts byte for byte; no unlicensed source files and no bulk archives enter Git.

## Sub-Claim Audit Summary

All verified sub-claims are restricted-orientation theorems or sub-lemmas for $n = 20$.
None modifies the unrestricted lower-bound lane of $s(20)$.

| Sub-claim | Exact domain | Independent clean-room coverage | Controls | Mira-Cult dependency | Verdict |
| --- | --- | --- | --- | --- | --- |
| `common-orientation` | 20 unit squares at one common tilt $\theta$ (arbitrary translations); closed board $S = 5$ excluded for $\theta \not\equiv 0 \pmod{\pi/2}$ | Zero-tilt + 41 duals / 5,685 near-zero graphs + 31 middle intervals / 7,360 subsets / 1,647,030 twenty-cell choices + 27 closed-boundary covers / 55,724 pixels (0 uncovered) | 14/14 | None | Accepted (`V3/C3`, restricted) |
| `n20-one-axis-equal-magnitude` | 1 axis-aligned square and 19 independently signed $\pm\theta$, $0 \le \tan(\theta/2) \le 1/24$; $S < 5$ excluded ($S = 5$ at $\theta = 0$) | 8 exact rational prerequisites + 576 polynomial certs + 3,671 canonical cases / 273,584 separation graphs with explicit rule-set inclusion (0 uncovered; 16/16 pilot match) | 11/11 | None | Accepted (`V3/C3`, restricted) |
| `small-equal-tilt` | 20 independently signed tilts $\pm\theta$, $0 < \tan(\theta/2) \le 1/24$; $S < 5$ excluded (uniform signs delegated to `common-orientation`) | 6 exact prerequisites + 117 polynomial certs + 992 one-diagonal chains + 3,636 sign assignments / 430 mixed $D_4$ orbits / 26,611 mixed graphs (0 uncovered) | 11/11 | None for $t \le 1/24$; blocked for $t \ge 1/24$ | Accepted (`V3/C3`, sub-lemma only; full theorem blocked) |
| `n20-lower-99-over-20` (`think-6ul3`), `n20-lower-99951-over-20000`, `side-five-screen`, `large-angle` (`[1/24, 23/25]`), full `n20-equal-absolute-tilt`, `n20-angle-diversity` | Unrestricted $s(20) > 4.95$, $s(20) > 4.99755$, and all claims requiring `[1/24, 23/25]` band exclusion | Not inspected or executed | — | Strictly blocked on `Mira-Cult/math@78bec6aa` (20 files, no licence grant) | Blocked |

## Mathematical Methodology and Verification Details

### Common-Orientation Theorem (All Angles, Closed Board $S = 5$)

By $D_4$ board symmetry and $90^\circ$ unit-square symmetry, every common orientation
reduces without loss of generality to $0 \le \theta \le \pi/4$, equivalently
$0 \le t = \tan(\theta/2) \le \sqrt{2} - 1 \approx 0.41421356$. Every lane treats the
closed board $[0, 5]^2$ (boundary contact allowed) with independent translations:

1. **Zero tilt ($t = 0$).** The $4 \times 5$ aligned grid fits 20 unit squares in
   $[0, 5]^2$ (checked directly).
   For any $S < 5$, centers lie in $[1/2, S - 1/2]^2$ of side $S - 1 < 4$, partitioned
   into $4 \times 4 = 16$ cells of width $(S - 1)/4 < 1$, holding at most 16 centers.
2. **Near-zero lane ($0 < t \le 1/31$).** In tile-frame coordinates
   $(X, Y) = (cx + sy, -sx + cy)$ with $c = (1 - t^2)/(1 + t^2)$, $s = 2t/(1 + t^2)$,
   and $u = c + s$, disjoint interiors require
   $\max(\lvert\Delta X\rvert, \lvert\Delta Y\rvert) \ge 1$. The center domain
   $[u/2, 5 - u/2]^2$ has $X$- and $Y$-extents $u(5 - u)$, split into five bands of
   width $b(t) = u(5 - u)/5$. Exact rational Bernstein coefficients on $[0, 1/31]$ of
   $5(1 + t^2)^2(1 - 5t - b(t)) = 1 - 31t + 12t^2 - 64t^3 + 11t^4 - 25t^5$ prove
   $b(t) < 1 - 5t < 1$ strictly (value `296304/28629151 > 0` at $t = 1/31$). A 5-center
   $X$-chain ($\Delta X \ge 4$) satisfies $c\Delta X - s\Delta Y = \Delta x \le 5 - u$,
   so $\Delta Y \ge 1 - 5(1 - c)/s = 1 - 5t > b$, forcing the last center into a
   strictly higher row; symmetrically a 5-center $Y$-chain ends in a strictly lower
   column. Hence all five rows and five columns contain four occupied cells, so the five
   vacancies form a permutation of $\{0, 1, 2, 3, 4\}$. Across all 120 permutations (33
   rotational classes under $90^\circ$ rotation), `verify_common_cleanroom.py.txt`
   enumerates 1,686 representative graphs (5,685 graphs across all 120 permutations) by
   independent DPLL, checks every clause on every model, and covers every graph (0
   uncovered) with the 41 polynomial Farkas duals in `parallel_certificates.json`
   (re-verified by exact integer-node interpolation and normalized rational Bernstein
   positivity on $[0, 1/31]$).
3. **Middle-angle lane ($1/31 \le t \le 3/20$, 31 contiguous rational intervals).** On
   each interval $[a, b]$ with midpoint angle $\theta_m$ at $t_m = (a + b)/2$, the side
   extent $w(\theta) = 5 - \cos\theta - \sin\theta$ has
   $w''(\theta) = \cos\theta + \sin\theta > 0$ on $[0, \pi/2]$ and therefore attains its
   maximum at an endpoint $\max(w(a), w(b))$. Likewise
   $\cos(\theta - \theta_m) + \lvert\sin(\theta - \theta_m)\rvert$ increases strictly
   with $\lvert\theta - \theta_m\rvert$ on $[0, \pi/4]$ and attains its maximum at an
   endpoint. The rotated square $R(-\theta_m)[-H, H]^2$ is thus an exact rational outer
   enclosure of every feasible center for all $t \in [a, b]$. Clipping this square to
   $5 \times 5 = 25$ closed grid cells in exact `Fraction` arithmetic, scaling by
   $D = 10^6$, and taking the convex hull of all four outward-rounded lattice corners
   (`floor`/`ceil`) per vertex produces 25 outer integer polygons, each confirmed to
   have width $< D$ and height $< D$ strictly (at most one center per cell).
   Independent outward-rounded integer polygon pruning (axis-forcing and open forbidden
   rectangle $(X_j - D, x_j + D) \times (Y_j - D, y_j + D)$ exclusion) certifies all
   7,360 impossible subsets across the 31 contiguous intervals and covers all
   $\binom{25}{20} = 53{,}130$ twenty-cell selections per interval (1,647,030 total
   twenty-cell choices).
4. **Large-angle lane ($3/20 \le t \le \sqrt{2} - 1 < 21/50$, 27 contiguous fractional
   covers).** Exact rational arithmetic confirms $(1 + 21/50)^2 = 5041/2500 > 2$, so
   $21/50 > \tan(\pi/8) = \sqrt{2} - 1$. The final interval `[41/100, 21/50]` straddles
   $\tan(\pi/8)$, where $w(\theta)$ changes from decreasing to increasing; because
   $w''(\theta) > 0$ on all of $[0, \pi/2]$,
   $\max_{[a, b]} w(\theta) = \max(w(a), w(b))$ remains exact on `[41/100, 21/50]`. Each
   half-open unit window $[x_0, x_0 + 1) \times [y_0, y_0 + 1)$ holds at most one center
   even with boundary touching.
   `verify_common_cleanroom.py.txt` constructs the exact closed-boundary pixel set
   (including top and right integer-boundary pixels) and checks all 55,724 pixels
   directly pixel-by-pixel without an event sweep, confirming $\min\text{mass} \ge D$ on
   every pixel and $\text{total mass} < 20D$ on all 27 certificates, with largest
   fractional mass `198571571/10000000` (`19.8571571 < 20`).
5. **Fourteen predeclared controls (14/14 passed).** Near-zero: altered margin
   (`rhs-identity`), negative multiplier (`nonnegative`), broken center cancellation
   (`center-identity`), dropped required certificate `#6` (`nz-uncovered-graph`), cutoff
   relaxed to $Q = 20$ (`nonnegative`). Middle-angle: dropped required mask in interval
   0 (`middle-twenty-cell-uncovered`), feasible 4-corner subset accepted as not
   excluded, feasible 9-cell stride-2 grid accepted as not excluded, interval gap
   (`middle-interval-gap`). Large-angle: deleted window (`frac-under-covered`), inflated
   mass $\ge 20D$ (`frac-mass-not-below-20`), negative weight (`frac-window-type`),
   closed-boundary pixel set containing all four outer polygon vertices on
   `[41/100, 21/50]`. Zero-tilt: 16-cell pigeonhole check.

### One-Axis Plus Nineteen Equal-Magnitude Tilts ($0 \le t \le 1/24$)

This lane closes the two remaining open gates in
[`packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/README.md`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/README.md)
and
[`packing/campaign/result-requests.yaml`](../../../packing/campaign/result-requests.yaml),
building on seven previously accepted independent slices retained in the repository:

- `review-one-axis-bank` (576 conditional polynomial certificates, 16 controls).
- `review-one-axis-bridges` (3,488 positive-cost bridge profiles excluded via 15,696
  normal choices, 12 controls).
- `review-one-axis-sign-census` (2,400 vacancy and aligned-position cases, 29,368
  surviving assignments, 234,944 $D_4$ images, 3,671 canonical $D_4$ orbits, 12
  controls).
- `review-one-axis-general-paths` (29,008 local path profiles classified: 23,286
  excluded, 5,722 not certified, 20 controls).
- `review-one-axis-path-covariance` (18,128 occupied paths and 960 $D_4$ geometry maps,
  13 controls).
- `review-one-axis-case-clauses` (3,671 canonical cases bound to 554,159 path
  applications: 339,191 excluded clauses, 214,968 not certified, 13 controls).
- `review-one-axis-graph-pilot` (16-case pilot enumerating 1,280 Boolean models, 17
  controls).

`verify_one_axis_full_cleanroom.py.txt` independently completes the proof chain from
exact prerequisites through exhaustive graph coverage:

1. **Eight exact geometric reduction prerequisites on $[0, 1/24]$.** Every inequality is
   proved via normalized rational Bernstein coefficients on $[0, 1/24]$ without
   floating-point or $e = 1/12$ approximations:
   - $d = u(u - 1) \ge 0$ (`14329/165888` at $1/24$; aligned square chord radius
     $1/2 \ge (1 - d)/2$ obeys the same rank-group bounds as tilted tiles).
   - $1 - 5d > 0$ (`21071/36864` at $1/24$; forward step sign matches `trans`, and
     $1 - 4d > 0$ rules out aligned transverse separation on straight steps).
   - $1 - 32d^2 > 0$ (`84560728193/110075314176` at $1/24$; disjoint inscribed
     radius-$1/2$ disks force at most one center per $5 \times 5$ rank cell, hence four
     centers per row and column and permutation vacancies).
   - $cu \ge 1$ (`527/6912` excess at $1/24$) and $H = (1 + u)/2 \ge 1$ (`23/288` excess
     at $1/24$), confirming $\min(1, cu, H) = 1$.
   - $1 - (s(1 + 3d) + 4cd) > 0$ (`35359763/63700992` at $1/24$; rules out tilted
     transverse separating normals on all straight steps).
   - $c(1 - 5d) - s(1 + 3d) > 0$ (`29645027/63700992` at $1/24$; rules out
     backward-pointing separating normals on straight and diagonal steps).
   - $2(1 - 5d) - t(1 + u) > 0$ (`87607/82944` at $1/24$; proves
     $\Delta x \ge H \implies c\Delta x + ns\Delta y \ge H$ on favorable aligned-tilted
     diagonals, justifying `zero_favored`).
   - Elementary sign and extremum bounds justify `zero_flat`, `zero_straight`,
     `mixedstraight`, and `mixdiag` unconditionally.
2. **Full 3,671-case separation-graph enumeration.** Reading accepted
   `case-clauses.json.gz` (raw SHA-256
   `d7dd3ba492405d5b9a61dbd6a18a21164dc9c18b9b1b64d6d4633de6c9f40237`) and
   `path-covariance.json.gz` (raw SHA-256
   `2a9a4d4df1c2e42b345225ebb1dfc5417c3a121e1562056e3a2d30456a533a90`), the independent
   DPLL solver decides all 3,671 canonical cases: 1,361 UNSAT (0-model) cases and 2,310
   positive-model cases (maximum 2,048 models in one case; 3,671 search nodes total, so
   every case resolves by pure unit propagation with zero recursive splits).
   It enumerates 273,584 surviving Boolean separation graphs, checks clause satisfaction
   on every model, and matches all 16 pilot cases in `graph-pilot.json.gz` identically.
   Full model roster SHA-256:
   `0a52c0d34526f4098a36efe90c640071b3b11f04464ced59c4eae4c13ae1a617`.
3. **Clean-room rule extraction and exhaustive certificate coverage.** Re-verifying all
   576 polynomial certificates in `one_axis_24.json.gz` (raw SHA-256
   `774cf1ffc704886c9ff3802600dc7d112ef87b25024d7147176bc2af4f14ee9f`) and deriving the
   exact geometric rule set (`wall`, `wall0`, `rank`, `same`, `mixdiag`,
   `mixedstraight`, `zero_favored`, `zero_flat`, `zero_straight`, `aligned`) directly
   from `(vacancy, sign_mask, aligned_index, graph_mask)`, the verifier checks explicit
   Python set inclusion `cert_rules <= graph_rules` for every graph: **273,584/273,584
   covered, 0 uncovered**, using 532/576 distinct verified certificates under anchor
   indexing (the author’s first-match order uses 566/576). Full coverage roster SHA-256:
   `bcad11833be8b2a67f630a063d3c1fbbcce278495d0737e8381c47291f30dddd`.
4. **Zero-tilt boundary ($t = 0$).** Covered by the aligned-grid packing at $S = 5$ and
   the 16-cell pigeonhole exclusion for $S < 5$.
5. **Eleven predeclared controls (11/11 passed).** Cutoff relaxed to $Q = 10$
   (`nonnegative`), altered margin constant (`rhs-identity`), negative multiplier
   (`nonnegative`), dropped uniquely required certificate `#3` on witness case 0 / graph
   mask `2113665` (`uncovered-separation-graph`), inverted bit polarity on case 0
   (`uncovered-separation-graph`), wrong vertical `zero_favored` normal sign
   (`uncovered-separation-graph`), negated `same` rule sign on case 0
   (`uncovered-separation-graph`), omitted `rank` rules (`uncovered-separation-graph`),
   dropped unit clauses on UNSAT case 244 (`uncovered-separation-graph`), mutated pilot
   model list (`pilot-model-set-mismatch`), and anchor-index equivalence to brute-force
   scan across all 1,280 pilot models (accepted).

### Small-Angle Equal-Absolute-Tilt Sub-Lemma ($0 < t \le 1/24$)

`verify_small_equal_tilt_cleanroom.py.txt` independently closes the small-angle half of
`n20-equal-absolute-tilt` (20 unit squares with independently signed tilts $\pm\theta$
on $0 < \tan(\theta/2) \le 1/24$, proving $S < 5$ impossible), extending the November
preparation check from local corroboration to exhaustive enumeration and coverage:

1. **Input custody and prerequisites.** Confirms `source/equal_tilt_through_24.json.gz`
   (5,878 bytes compressed, SHA-256
   `009441b65a3364e5f2abc5736a07dc46632dfba32b03d880780fb7c6849e238f`; 87,586 bytes raw,
   SHA-256 `f438ff5f00ab22feda5fe635e1cfd6c016251d5ad6f3794cec622239ffcad967`) is byte
   for byte identical to `proofs/equal_tilt_through_24.json.gz` in the pinned archive.
   Proves all 6 exact geometric prerequisites on $[0, 1/24]$ (`d_pos_open_left`,
   `one_minus_5d_pos`, `one_minus_32d2_pos`, `cu_ge_one`,
   `straight_transverse_excluded`, `backward_normal_excluded`).
2. **Certificate bank and one-diagonal chains.** Independently re-verifies all 117
   polynomial certificates and excludes all 992/992 one-diagonal chains (0 unproven).
3. **Full bridge, sign, and graph enumeration.** Across all 120 vacancy permutations
   (bridge histogram: 92 with four bridges, 24 with five, 4 with six), 3,636 sign
   assignments survive paired-chain bridge filters: 240 uniform-sign assignments
   delegated to the verified `common-orientation` theorem, and 3,396 mixed-sign
   assignments falling into 430 $D_4$ orbits (174 UNSAT by path exclusions; 256
   representatives yielding 26,611 mixed contact graphs across 53,140 DPLL nodes,
   corresponding to 2,022 noncanonical mixed-sign assignments with graphs).
   Explicit geometric rule extraction and set inclusion cover all **26,611/26,611 graphs
   (0 uncovered)** using 92 distinct verified certificates under anchor indexing
   (117/117 under first-match order).
   Model roster SHA-256:
   `d9bf0e9889d65cd0822657072d564223bbc1b6be184f801d176c603a69853e0c`; coverage roster
   SHA-256: `11653eded88a1286f3d2dd22b0c30a52e1f61bf28333f37d4bbac8ddb63cd3b8`.
4. **Eleven predeclared controls (11/11 passed).** Relaxed prerequisite cutoff $Q = 10$
   (`nonnegative`), mutated certificate margin (`margin-mismatch`), negative multiplier
   (`nonnegative`), broken center cancellation (`center-cancellation`), bridge chain
   relaxed to $Q = 12$ (`bridge-chain-not-excluded`), flipped vertical `same` cross sign
   (`center-cancellation`), dropped uniquely required certificate `#20`
   (`uncovered-graph`), inverted diagonal bit polarity (`uncovered-graph`), omitted
   `rank` rules (`uncovered-graph`), dropped clauses on an UNSAT case
   (`uncovered-graph`), and positive lookup plus $D_4$-equivariance check across 896
   sample graphs and all 8 $D_4$ images (accepted, confirming all 117 certificates used
   under first-match order).

### Blocked Unrestricted and Large-Angle Claims (Mira-Cult Licence Boundary)

The remaining `#1055` claims depend on 20 embedded C++ and geometry files derived from
`Mira-Cult/math@78bec6aacebf304d942a9225e16c2f18165778ff` whose licence has not been
established. Because the repository’s MIT notice covers Joost de Winter’s own work and
does not grant rights to upstream Mira-Cult code, none of those files were extracted,
copied, built, or executed, and all dependent claims remain blocked:

- **`n20-lower-99-over-20` (`think-6ul3`):** unrestricted $s(20) > 99/20 = 4.95$ (67
  vacancy classes, 75 terminals).
- **`n20-lower-99951-over-20000` (`think-guls`):** unrestricted
  $s(20) > 99951/20000 = 4.99755$ (depends on `side-five-screen` and 89 native geometric
  terminals).
- **`side-five-screen` and `large-angle` (`[1/24, 23/25]`):** 1,142 labelled assignments
  and native C++ band exclusions.
- **Full `n20-equal-absolute-tilt` and `n20-angle-diversity`:** although uniform signs
  (`common-orientation`) and the small-angle band ($0 < t \le 1/24$, `small-equal-tilt`)
  are now verified in pure Python, both full theorems require the blocked
  `[1/24, 23/25]` large-angle exclusion.

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F1 | note | `common-orientation` (`parallel_certificates.json`, `common_interval_masks.json`, 27 large-angle certs) | All four lanes ($t = 0$, $0 < t \le 1/31$, $1/31 \le t \le 3/20$, $3/20 \le t \le 21/50$) verified independently: 41 near-zero duals covering 5,685 graphs, 31 middle intervals covering 1,647,030 twenty-cell choices, 27 closed-boundary covers verified pixel-by-pixel across 55,724 pixels (max mass `19.8571571 < 20`), and 14/14 controls passed. |
| F2 | note | `common-orientation` interval `[41/100, 21/50]` | The upper interval straddles $\tan(\pi/8) = \sqrt{2} - 1$, where $w(\theta) = 5 - \cos\theta - \sin\theta$ changes monotonicity; because $w''(\theta) = \cos\theta + \sin\theta > 0$ on $[0, \pi/2]$, $\max_{[a, b]} w(\theta) = \max(w(a), w(b))$ remains exact without splitting at $\pi/8$. |
| F3 | note | `n20-one-axis-equal-magnitude` (`one_axis_24.json.gz`, `case-clauses.json.gz`, `path-covariance.json.gz`) | Closes the final two open items from November preparation: 8 exact rational Bernstein prerequisites on $[0, 1/24]$, 576 re-verified certificates, exhaustive 3,671-case DPLL enumeration (273,584 graphs, 16/16 pilot match), explicit geometric rule extraction and coverage of 273,584/273,584 graphs (0 uncovered), and 11/11 controls passed. |
| F4 | note | `small-equal-tilt` (`source/equal_tilt_through_24.json.gz`) | Independently closes the $0 < t \le 1/24$ sub-lemma of `n20-equal-absolute-tilt`: 6 exact prerequisites, 117 certificates, 992 one-diagonal chains, 3,636 surviving sign assignments (240 uniform delegated to `common-orientation`; 3,396 mixed in 430 $D_4$ orbits), 26,611/26,611 mixed graphs covered (0 uncovered), and 11/11 controls passed. |
| F5 | blocker (licence) | `Mira-Cult/math@78bec6aa` (20 embedded C++ and geometry files) | Zero unlicensed Mira-Cult files were extracted, copied, built, or executed. `n20-lower-99-over-20` (`think-6ul3`), `n20-lower-99951-over-20000`, `side-five-screen`, `large-angle` (`[1/24, 23/25]`), full `n20-equal-absolute-tilt`, and `n20-angle-diversity` remain strictly blocked pending an explicit upstream licence grant or a first-party replacement kernel. |
| F6 | note (scope) | `packing/frontier/n-020.md` | Unrestricted frontier lanes remain unchanged (`verified_lower_bound: 491274373/100000000 = 4.91274373` after Wave B `T-374`, raised from the pre-Wave-B baseline `393/80 = 4.9125` at review commit `55d4851201`; `status: open`). All verified claims here are restricted-orientation theorems or sub-lemmas and do not raise the unrestricted lower bound for $s(20)$. |
| F7 | note (records) | `packing/campaign/result-requests.yaml` and packet staging | `n20-one-axis-equal-magnitude` clears Stage 4 / `V3/C3` as a restricted theorem; `common-orientation` clears `V3/C3` as a restricted theorem (uniform-sign component of `n20-equal-absolute-tilt`); `small-equal-tilt` clears `V3/C3` as the $0 < t \le 1/24$ sub-lemma only. Keep `#1055`, `think-6ul3`, and `think-guls` open for all blocked claims. |

## What the Checkers Share and Trust Boundary

- **System family and exposure.** Joost de Winter directed the submission, with GPT6.2
  Astra identified as the AI author.
  This review was written by a Gemini agent after reading the contributor’s proof notes
  and MIT-licensed pure-Python sources.
  All three verifiers reimplement polynomial arithmetic, exact Bernstein checks, DPLL
  enumeration, outward-rounded integer polygon clipping, direct pixel-by-pixel cover
  verification, and geometric rule extraction from scratch without importing or
  executing any contributor module.
- **Computational trust boundary.** CPython 3.14.7 (`packing/.venv/bin/python3`) using
  the Python standard library only (`fractions`, `math`, `json`, `gzip`, `hashlib`,
  `zipfile`); zero third-party packages and zero C/C++ extensions from the submission.
  No Mira-Cult source file was extracted, compiled, or executed.
  This is an exact computational verification, not a proof-assistant formalization or
  human oversight record.

## Significance

**S2 confirmed for the verified restricted-orientation results.** `common-orientation`
and `n20-one-axis-equal-magnitude` settle exact restricted-orientation minima at
$n = 20$ ($S = 5$, with nonzero common tilt strictly exceeding $5$ on the closed board,
and one axis-aligned square plus 19 equal-magnitude tilts on
$0 \le \tan(\theta/2) \le 1/24$ excluded below $5$), and `small-equal-tilt` completes
the small-angle half ($0 < \tan(\theta/2) \le 1/24$) of the equal-absolute-tilt problem.
None of these results raises the unrestricted lower bound
`491274373/100000000 = 4.91274373` (pre-Wave-B `393/80 = 4.9125`) on
[`packing/frontier/n-020.md`](../../../packing/frontier/n-020.md), and unrestricted
optimality $s(20) = 5$ remains open.

## What I Ran

All runs used CPython 3.14.7 (`packing/.venv/bin/python3`) on macOS with `TMPDIR` on
external storage. Retained verifier scripts (stored as `.py.txt`, byte-identical to the
executed `.py` programs) and JSON receipts live in
[`packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/README.md).

| Program (SHA-256 prefix) | Receipt (SHA-256 prefix) | Outcome | Wall time |
| --- | --- | --- | ---: |
| [`verify_common_cleanroom.py.txt`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/verify_common_cleanroom.py.txt) (`f93d27b8`) | [`cleanroom_common_receipt.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/cleanroom_common_receipt.json) (`e7b911df`) | Zero-tilt + 41 duals / 5,685 near-zero graphs + 31 middle intervals / 7,360 subsets / 1,647,030 twenty-cell choices + 27 closed-boundary covers / 55,724 pixels (max mass `19.8571571 < 20`); 0 uncovered; 14/14 controls passed; 11.87 s CPU, 29.98 MiB peak RSS | 42.30 s |
| Producer replay `check_common.py --workers 1` | [`producer_common_replay.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/producer_common_replay.json) (`4f8bb7ba`) | Matches `runs/common_verified.json` on all fields (corroboration only; MIT-licensed pure Python, zero Mira-Cult files) | 30.81 s |
| [`verify_one_axis_full_cleanroom.py.txt`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/verify_one_axis_full_cleanroom.py.txt) (`5fe61dab`) | [`cleanroom_one_axis_full_receipt.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/cleanroom_one_axis_full_receipt.json) (`779bad78`) | 8 exact Bernstein prerequisites on $[0, 1/24]$; 576 re-verified certificates; 3,671 canonical cases / 273,584 separation graphs (16/16 pilot match); 273,584/273,584 covered by explicit rule-set inclusion (0 uncovered; 532/576 certs used); 11/11 controls passed; 6.48 s CPU, 256.52 MiB peak RSS | 19.34 s |
| [`verify_small_equal_tilt_cleanroom.py.txt`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/verify_small_equal_tilt_cleanroom.py.txt) (`f02f0896`) | [`cleanroom_small_equal_tilt_receipt.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/cleanroom_small_equal_tilt_receipt.json) (`79388c72`) | ZIP byte-parity match; 6 exact prerequisites on $[0, 1/24]$; 117 certificates; 992/992 one-diagonal chains excluded; 3,636 sign assignments (240 uniform delegated, 3,396 mixed in 430 $D_4$ orbits) / 26,611/26,611 mixed graphs covered (0 uncovered); 11/11 controls passed; 2.61 s CPU, 35.95 MiB peak RSS | 7.88 s |

### Artifact Digest Manifest

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [`verify_common_cleanroom.py.txt`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/verify_common_cleanroom.py.txt) | 41,780 | `f93d27b8398c09b02a4733a5b9057ea13e546e17fbe9edb0f43057cd0318159f` |
| [`cleanroom_common_receipt.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/cleanroom_common_receipt.json) | 15,037 | `e7b911df94e1295b8c5a58c9763b9bf489a5204b5c8427cb7f5953fd5454dabf` |
| [`producer_common_replay.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/producer_common_replay.json) | 374 | `4f8bb7ba7dd65a60f8a3f6b7f9c9bdb78144b883c850c99f04ae51a6aa1b9b30` |
| [`verify_one_axis_full_cleanroom.py.txt`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/verify_one_axis_full_cleanroom.py.txt) | 37,153 | `5fe61dabf596ffa09d56afbe93b1aa468420bf6f94cf3a60cba15826568a28e5` |
| [`cleanroom_one_axis_full_receipt.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/cleanroom_one_axis_full_receipt.json) | 5,926 | `779bad78298a41be1b594f75f5cd3bcc5bffb5645193e9074187b75a47222c44` |
| [`verify_small_equal_tilt_cleanroom.py.txt`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/verify_small_equal_tilt_cleanroom.py.txt) | 45,662 | `f02f0896309a3563300819af46a12095115d3325ca51b38608b5ae816aeff482` |
| [`cleanroom_small_equal_tilt_receipt.json`](../../../packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/cleanroom_small_equal_tilt_receipt.json) | 4,660 | `79388c725bf03d95b3bd94ea70d342d2dd886a6c7b64b92f15635d41ced9e663` |
| Source archive `n20-proof-499755.zip` (read-only) | 1,425,895 | `475d7ef50e21ce4a83cfb4c8415c9e9852d619beeade5c4c8745c2c963d6c867` |

## Verdict

**Accepted (`V3/C3`, `S2`) for `common-orientation` (all angles, closed board $S = 5$),
`n20-one-axis-equal-magnitude` ($0 \le \tan(\theta/2) \le 1/24$), and the
`small-equal-tilt` sub-lemma ($0 < \tan(\theta/2) \le 1/24$), with licence-boundary and
scope notes (F1–F7).** Every verified claim uses pure standard-library Python 3.14 exact
arithmetic and passes all predeclared negative and positive controls (14/14, 11/11, and
11/11) with zero unlicensed `Mira-Cult/math` files touched.
The unrestricted lower bounds `s(20) > 4.95` (`think-6ul3`) and `s(20) > 4.99755`
(`think-guls`), the `[1/24, 23/25]` large-angle band exclusion, full
`n20-equal-absolute-tilt`, and `n20-angle-diversity` remain strictly blocked on
`Mira-Cult/math@78bec6aa` licensing, and `packing/frontier/n-020.md`’s unrestricted
lower bound remains `491274373/100000000 = 4.91274373` (unchanged by this
restricted-orientation review; `393/80 = 4.9125` prior to Wave B `T-374`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
