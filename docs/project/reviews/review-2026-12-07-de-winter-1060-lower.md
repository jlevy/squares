# De Winter’s 95 Active Non-`T-180` Lower Bounds (#1060 Attachment D): Stage 4 Mathematical Review

**Date:** 2026-12-07. **Subject:** 95 active rational lower bounds (`>` and `>=`) for
freely rotatable unit squares packed in a square, submitted by Joost de Winter in
[issue #1060](https://github.com/jlevy/squares/issues/1060)
(`lower-bounds-{A,B,C,D}.zip`, `claims-final.csv`, 166 total rows minus 60 held `T-180`
rows, 2 held `wand125` `V0`-base rows, and 9 rows superseded by `V3/C3` theorems `T-362`
and `T-367`).

Bead `think-uz7g`.

**Reviewer:** Gemini (AI review), Stage 4 blind mathematical review lane, separately
prompted. It read the unpacked MIT source archives and Wave B2 replay receipts as data,
re-derived all six proof families and all five C++17 integer kernels from first
principles, wrote and froze an independent stdlib-only Python 3.14 clean-room verifier
covering all 95 active counts and 12 mutated negative controls, and audited the full
dependency graph for `T-180` and `V0` base contamination.
It is not a human oversight record.

## Summary and Verdict

**Verdict: mathematically sound; verified at `V3/C3` (confirmed, reproduced with the
producer’s code) across all 95 active non-`T-180` counts.** Every proof family’s
geometric, analytic, and integer-arithmetic obligations hold without gap.
No finding is blocking or major; three findings are minor (F1–F3) and four are notes
(F4–F7).

- **Complete clean-room premise verification (95/95 counts):** our frozen stdlib-only
  Python 3.14 verifier (`b2-review/frozen/verify_b2_premises.py.txt`, SHA-256
  `72985123…`) independently checked exact rational bounds, relations (`>` vs `>=`),
  angular covers, wall-strip cutoffs, parallel-chord interval tables (`86,256` boxes
  across uniform, layered, and fine lemmas), periodic weight reconstruction and
  $D_4$-symmetry, line-gap losses, regional Abel summation (`n = 279`), mixed half-angle
  gap and override inequalities (all 10 mixed counts), and `local_corner` repair
  premises across all 95 active counts in `12.75 s`.
- **Negative controls (46/46 refused):** `12/12` independent clean-room negative
  controls (spanning all six proof families plus the dependency contamination guard) and
  `34/34` Wave B2 replay negative controls refused every mutated input.
- **Zero `T-180` and zero `V0` base contamination:** `0/95` active counts depend on
  `T-180` (`family_cut`, 60 rows strictly held), `0/95` depend on `wand125` `V0` bases
  (`n = 28, 42` strictly held), and `0/95` overlap `T-362`/`T-367`-superseded counts
  (`27, 53, 55–58, 93, 132, 133`). Notably, **`n = 279` is freed from `T-180`** by a
  standalone periodic `regional` proof (`V119-9R1`, 28,679 pose boxes, 61.5M integer
  nodes), and the lone `registered_boundary` count among the 95 (`n = 94`) binds
  bit-for-bit to Ozden’s committed `V3/C3` certificate `T-266`.
- **Replay compute accounting:** full Wave B2 replay + negative controls totaled **10.80
  CPU-h** (`10.7989 CPU-h` exact: `38,343.40 s` = `10.6509 CPU-h` replay across 97 Wave
  B2 counts — `37,773.09 s` = `10.4925 CPU-h` for the 95 `#1060` counts plus `570.31 s`
  = `0.1584 CPU-h` for `#1042` exclusive `n = 18, 20` — and `532.61 s` = `0.1480 CPU-h`
  across 34 replay negative controls).

### Summary by Proof Family (95 Active `#1060` Counts)

| Family | Sub-families | Counts | Relation | Active counts | Replay CPU-h | Clean-room checks |
| --- | --- | ---: | --- | --- | ---: | --- |
| **Family 1** | `wall-bounds` | 14 | `>` | `71, 72, 74, 84, 86, 88, 90, 92, 105, 108, 113, 129, 136, 187` | 1.9026 | 14/14 full premises, covers, cutoffs, `n = 187` repair |
| **Family 2** | `overnight-combined` | 2 | `>` | `162, 318` | 0.1559 | 2/2 exact `surplus + area + line == margin > 0`, $d > 0$ |
| **Family 3** | `fine-verify` (5), `reserve` (4) | 9 | `>` | `163, 248, 250, 283, 314`; `190, 247, 249, 280` | 0.6428 | 9/9 exact constants (`86,256` boxes), `area`, `surplus`, `line` |
| **Family 4** | `wallplus` (5), `baseline` L0/L1 (6) | 11 | `>=` | `115, 138, 219, 282, 317`; `189, 218, 279, 281, 315, 316` | 0.5186 | 11/11 wall sets, 55×55 covers, `n = 279` exact Abel sum |
| **Family 5** | `wall` (6), `small-search` (4) | 10 | `>` | `29, 31, 38, 40, 41, 43`; `26, 30, 37, 39` | 1.9429 | 10/10 covers (incl. subdivision), cutoffs, `mass < n` |
| **Family 6** | L2–L5 `mixed` (10), edges/bnd/add (39) | 49 | `>=` | `50–52, 54, 65–70, 73, 75, 82, 83, 85, 87, 89, 91, 94, 101–104, 106, 107, 109–112, 114, 122–125, 128, 130, 131, 134, 135, 137, 145–148, 160, 161, 188, 216, 217` | 5.3297 | 49/49 mixed gaps/overrides, repairs, compact covers, `T-266` |
| **Total `#1060` active** | **15 sub-families** | **95** | **35 `>`, 60 `>=`** | **95 unique active counts** | **10.4925** | **95/95 PASS + 12/12 clean-room controls refused** |

*(Wave B2 also replayed `#1042` exclusive counts `18` and `20` in `0.1584 CPU-h`, plus
34 replay negative controls in `0.1480 CPU-h`, yielding the combined Wave B2 total of
`10.7989 ≈ 10.80 CPU-h`.)*

## Custody, Archive Digests, and Licence

All four upstream ZIP archives (kept external under `OR-18` and verified against
[acquisition.json](../../../packing/resources/web/de-winter-1060-1063-2026-11-21/acquisition.json))
match the recorded digests bit-for-bit:

| Archive | Bytes | SHA-256 | Matches `acquisition.json` |
| --- | ---: | --- | --- |
| `lower-bounds-A.zip` | 24,406,568 | `efc7a02b00b4231145c971295e94fbaec6820c18d00700b45dcc7da6b9dbf8bd` | yes |
| `lower-bounds-B.zip` | 20,941,393 | `fbe704a02d7834ddbb93c2e71bb231824e2f40a2b256a241e219be4cd1cd5a7a` | yes |
| `lower-bounds-C.zip` | 8,422,901 | `a671a2cba6152d3c38efef350a2b1abea3dab6ba7eebdb35b56273c9021dea4d` | yes |
| `lower-bounds-D.zip` | 4,055,901 | `1e1fd7ec9a42342f895434891e2b1a70be7e7bdffe7d612fb20e49a5e05aaf83` | yes |

- **Total archive size:** `57,826,763` bytes (~55.15 MiB). Under `OR-18`, all four ZIP
  archives stay external and are referenced by SHA-256 rather than committed to Git.
- **Licence:** MIT License (copyright 2026 Joost de Winter); underlying periodic family
  measures are credited to Mohsen Khalili and Sara Gharabaghi (`sol_exact_family.txt`,
  SHA-256 `643c1734…`, and `gen_fam10_data.py`, SHA-256 `091949d6…`).
- **Exact CSV agreement:** all 95 active counts in `b2-all-summary.json` match
  `claims-final.csv` in both exact `Fraction` endpoint and comparison relation (`>` vs
  `>=`) with zero discrepancies.
- **Shared C++17 kernel identity:** `gram.cpp` (`97ba749fb59c0fb9…`) and `octagon.cpp`
  (`372cb24b6f70fc9e…`) are byte-for-byte identical across `wall-bounds/checker/` and
  `baseline/.../first_66/checker/` — and `gram.cpp` is byte-for-byte identical to the
  kernel audited in
  [review-2026-12-06-de-winter-1134-eight-lower.md](review-2026-12-06-de-winter-1134-eight-lower.md).

## Mathematical Audit of All Six Proof Families

### Family 1: `wall-bounds` (14 Counts)

Counts: `71, 72, 74, 84, 86, 88, 90, 92, 105, 108, 113, 129, 136, 187` (all strict `>`).

1. **Concentric wall-extension reduction.** Let $\mu$ be a $D_4$-symmetric atom-free
   rectangle-density measure on $[0, L]^2$ with total mass $\mu([0, L]^2) \le M < n$
   certifying that every unit square inside $[0, L]^2$ captures mass $\ge 1$, extended
   concentrically to `old_side` $= T_1 > L$ via `old-wall` and further to `end`
   $= T_2 > T_1$. In source coordinates, the old board is
   $[-(T_1 - L)/2, (L + T_1)/2]^2$ and the new board is $[-(T_2 - L)/2, (L + T_2)/2]^2$.
   Fold any unit square $Q$ in the new board by $D_4$ symmetry to center
   $(x, y) \in [L/2, (L + T_2)/2]^2$ and angle $\theta \in [0, \pi/4]$. If $Q$ escapes
   the old board, then $\max(x, y) + h(\theta) > (L + T_1)/2$, where
   $h(\theta) = (\cos\theta + \sin\theta)/2 = (1 + 2t - t^2)/(2(1 + t^2))$ for
   $t = \tan(\theta/2) \in [0, \sqrt{2} - 1]$.
2. **Domain coverage and angular cover.** Because $h(t)$ is strictly increasing on
   $[0, \sqrt{2} - 1]$ with $h(\sqrt{2} - 1) = \sqrt{2}/2 < 707107/10^6$, on each
   angular interval $[(2j - 1)\frac{83}{400k}, (2j + 1)\frac{83}{400k}]$ the verifier
   enforces `cutoff = floor(G * ((L + T_1)/2 - h_hi))` on `axis` and upper bound
   `ceil(G * ((L + T_2)/2 - h(lo)))` on both axes.
   `boundary.fields` drops only nonnegative rectangles far from the active wall
   (`r[6 + axis] >= floor((L - 2) * G)`), preserving lower bounds.
   Both faces (`axis = 0, 1`) are covered contiguously from $0$ past $\sqrt{2} - 1$ with
   no gaps (`right^2 + 2*right >= 1`).
3. **Core and repair replay.** Wave B2 ran `wall-bounds/replay.py --full-core`, which
   replays the native core (plus built-in negative controls), the `local_corner` repair
   for `n = 187` (`104` directions, `removed_mass = 831/1000`), every `old-wall`
   interval, and every new wall interval with unmodified `gram.cpp`. Across all 14
   `old-wall` receipt sets, `max E = 944,796,737,761` (40 bits, well below $10^{13}$)
   and `max num = 123,182` (24.64% of $500{,}000$). Because $\mu$ has no point atoms and
   $M < n$, compactness yields strict $s(n) > T_2$.

### Family 2: `overnight/combined` (2 Counts)

Counts: `162` (`> 12896484854176723/1000000000000000`), `318`
(`> 1797459518711171/100000000000000`).

1. **Additive measure decomposition and strictness transition (`>=` to `>`).** On the
   periodic $q$-board ($q = \lfloor \sqrt{n} \rfloor + 1$) padded by $e = E/10^6$ on
   each side, Khalili–Gharabaghi’s measure decomposes additively as
   $\mu = \mu_{\text{2D-core}} + \mu_{\text{1D-lines}}$, where $\mu_{\text{2D-core}}$
   has unit density on the central square $C = [19/5, q - 19/5]^2$ of side
   $c = q - 38/5$ and $\mu_{\text{1D-lines}}$ is supported on grid lines at spacing
   $1/10$. A packing of $n$ unit squares in $[0, S]^2$ rescales to $n$ disjoint-interior
   squares $Q_i$ of side $a = (q + 2e)/S$ in $[-e, q + e]^2$. Choosing
   $S < \mathrm{cap} = (q + 2e)/b$ makes $d = (a - b)/2 > 0$, so the concentric test
   squares $T_i \subset Q_i$ of side $b$ stay at distance $\ge d > 0$ from
   $\partial Q_i$ and are strictly pairwise disjoint even including their boundaries.
   This eliminates any double counting on 1D line atoms at side $S$, so the closed board
   at $S$ is strictly excluded and compactness gives $s(n) > S$.
2. **Balance with negative raw capture surplus.** Because the $T_i$ are pairwise
   disjoint and $\mu = \mu_{\text{2D-core}} + \mu_{\text{1D-lines}}$ is additive,
   $$\sum_{i=1}^n \mu(T_i) + \mu_{\text{2D-core}}\!\left(C \setminus \bigcup_{i=1}^n T_i\right) + \mu_{\text{1D-lines}}\!\left(\text{lines} \setminus \bigcup_{i=1}^n T_i\right) \le \mu([0, q]^2) = M_{\mathrm{tot}}.$$
   Thus
   $(\text{capture} - M_{\mathrm{tot}}) + \text{missing\_area} + \text{missing\_line} > 0$
   is a valid contradiction even when raw `surplus = (capture - M_tot)/(2*10^12)` is
   slightly negative (`-46960799/250000000000` at `n = 162`, `-29260949/2000000000000`
   at `n = 318`). Wave B2 ran `overnight/combined.py --full`, replaying full base
   periodic geometry, enlarged wall strips (`56,882` and `114,582` poses), and exact
   fine chord and line arithmetic.
   Our clean-room verifier reproduced `area`, `line`, `surplus`, and `margin > 0`
   bit-for-bit on both counts.

### Family 3: `fine_verify` (5 Counts) and `reserve` (4 Counts)

Counts: `fine_verify` (`163, 248, 250, 283, 314`, all `>`) and `reserve`
(`190, 247, 249, 280`, all `>`).

We re-derived the **parallel-chord missing-area lemma** (`chords.py` and
`fine_chords.py`) and the **analytic line-gap lemma** (`line_gaps.py`) from first
principles:

1. **Divergence charge and inward-chord charging.** For $m$ positive-area convex
   intersections $K_i = T_i \cap C$ with total area $A$ and perimeter $P$, the 2D
   divergence theorem about each tile center yields
   $$4A/b - P = \sum_{i=1}^m \sum_{e \subset \partial K_i \cap \partial C} \left(\frac{2 h_e}{b} - 1\right)\lvert e\rvert.$$
   Only edges with $h_e \in (b/2, H)$ contribute positively.
   In normalized coordinates ($b = 1$, $u = \cos\theta \ge v = \sin\theta > 0$,
   $w = u + v = 2H$, $h = (1 + (w - 1)z)/2$), the tip chord length is $(H - h)/(uv)$ and
   the positive charge is at most $(w - 1)^2 z(1 - z)/(2uv)$. Charging it to the
   pairwise-disjoint inward chord of the same tile at $x = h - 3/5$ (length
   $\min(1/u, (H - \lvert h - 3/5\rvert)/(uv))$) gives the exact density ratio
   $$\max\!\left(\frac{t(1 - t)^2 z(1 - z)}{1 + t^2}, \, \frac{(w - 1)^2 z(1 - z)}{2(w/2 - \lvert h - 3/5\rvert)}\right).$$
   Outward interval arithmetic over $t \in [0, \sqrt{2} - 1]$ and $z \in [0, 1]$
   (`16,600` boxes in uniform/layered `chords.py`; `53,056` boxes in `fine_chords.py`)
   certifies both `den > 0`, `ratio < RHO = 34/1000`, and tangential displacement
   $\le \text{EXTENT} = 101/100$. Reverse running maxima over exterior strips of width
   $b/100$ (layered) or $b/200$ (fine) upper-bound the exterior overhang integral per
   end, giving $P \ge 4A/b - D$.
2. **Steiner parallel-area bound and interior-square bonus.** Expanding each $K_i$ by a
   disk of radius $d$ gives pairwise-disjoint subsets of $C \oplus B(0, d)$, so
   $A + dP + \pi d^2(m - 1) \le c^2 + 4cd$ (one $\pi d^2$ cancels against the four
   rounded corners of $C \oplus B(0, d)$). Any $T_i$ intersecting the inset square $H$
   of side $h = \max(0, c - 2 \cdot \text{ROOT2\_HI}\cdot(b + d))$ has its full
   concentric $a$-square inside $C$, contributing $(4 - \pi)d^2$ additional disjoint
   area. Because at least $R \ge (A - (c^2 - h^2))/b^2$ tiles meet $H$ (trivially true
   even when the right-hand side is negative), substituting Machin’s certified bounds
   ($\text{PI\_LO} < 16\arctan(1/5) - 4\arctan(1/239) < \text{PI\_HI}$, verified via
   8-term alternating series) yields two valid rational upper bounds on $A$ for each
   integer $m \in [1, \lceil c^2/b^2 \rceil]$; for $m \ge \lceil c^2/b^2 \rceil$, all
   active branches are non-increasing in $m$.
3. **Analytic line-gap loss (`line_gaps.py`) and DP Bellman verification
   (`intervals.cpp`).** On a grid line at distance
   $d_{\text{wall}} = \text{depth}/10 + e$ from the padded wall, the maximum $b$-chord
   is $b^2 / \sqrt{b^2 - d_{\text{wall}}^2}$ when $2 d_{\text{wall}}^2 < b^2$ (else
   $\sqrt{2} b$), bounded upward by integer `isqrt` truncation.
   Each chord of length $\ell_i$ has outer $a$-square extensions
   $e_{i,L}, e_{i,R} \ge \max(\delta, (\delta/b)\ell_i)$ on both ends, yielding all four
   exact upper-bound terms in `length_loss` (whose maximum over $k \ge 2$ is attained at
   $k \le \lceil L/b \rceil$). For the three `clipped_disk_dp` reserve counts
   (`247, 249, 280`), `intervals.cpp` tightens line loss via dynamic programming, and
   `dual.hpp` independently certifies every Bellman inequality via static prefix/suffix
   block maxima. Clean-room checks verified all 5 `fine_verify` counts and `n = 190`
   bit-for-bit, and verified exact `area`, `surplus`, `inside_count` (`n = 249`),
   `core_bonus` (`n = 280`), and `dp_line >= analytic_line` on `247, 249, 280`.

### Family 4: `wallplus` (5 Counts) and `baseline` L0/L1 (6 Counts)

Counts: `wallplus` (`115, 138, 219, 282, 317`), `baseline-L0` (`189, 218`), and
`baseline-L1` (`279, 281, 315, 316`), all `>=`.

1. **Integer periodic kernels (`regional.cpp` and `weighted.cpp`).** Both kernels verify
   all poses in the folded 11-board quadrant $[0, 5.5]^2$ (`55 × 55` cells of pitch
   $P = 10^5$, $G = 10^6$, angle $t = \tan(\theta/2)$ on $[0, 54292/131072]$ with
   $54292^2 + 2\cdot 54292\cdot 131072 > 131072^2$). We audited every branch:
   - *Inscribed fixed-angle square:* `half = floor(B * T / (2 * (T + hi - lo)))` uses
     $\lvert \theta - \theta_{\text{mid}}\rvert \le (hi - lo)/T$ and
     $\cos\delta + \sin\lvert \delta\rvert \le 1 + \lvert \delta\rvert$.
   - *Piecewise-constant 1D line concavity:* clamping corner chord endpoints to
     `lower = max_j (ls[j]/P)*P` and `upper = min_j ceil(us[j]/P)*P` restricts all four
     corners’ left endpoints to a single constant-weight $P$-segment and all four right
     endpoints to a single constant-weight $P$-segment, making `piece` exact-affine over
     the box while remaining a lower bound under nonnegative weights.
   - *Core area and Popoviciu variance bound:* `area()` computes the exact convex hull
     of exactly verified interior lattice points; `true_area()` subtracts strip and
     right-wedge triangular upper bounds ($2\cos\theta\sin\theta = \sin 2\theta$
     increasing on $[0, \pi/4]$); and `loss = min(ceil(gap/4), ceil(gap^2/(16*amin)))`
     strictly upper-bounds $(\sqrt{a_{\max}} - \sqrt{a_{\min}})^2/4$ in `__int128_t`
     (max `gap^2 <= 1.6e35 << 2^127`).
   - *Axis-aligned shortcut:* `axis_local` / `axis_min` partitions at all grid-line and
     core-edge events `k*P`, `k*P - A`, where the integral is bilinear and attains its
     minimum at one of the four cell corners; `axisB` containment holds whenever
     $B(T^2 + j^2) \ge \text{axisB}(T^2 - j^2 + 2jT)$.
2. **Occupancy, `footprints.cpp`, and LP dual capture (`wallplus`).** On any $q$-board
   ($10 \le q \le 18$), `transfer(q)` matches 18-cell periodic neighborhoods (sound
   because $2 B^2 < 1.6\times 10^6{}^2 \implies \frac{\sqrt{2}}{2}B < 8P$) to the
   11-board, mapping floors across $D_4$ reflections.
   `footprints.cpp` bounds weak-cell occupancy by intersecting rotated $2B$-squares with
   concentric disks of radius $\sqrt{B^2 + (B - \text{leg})^2}$, using inscribed lattice
   fans for lower-bound footprint area and horizontal slab unions for upper-bound
   dilated area (with exact midline symmetry check `values[j] == values[m - 1 - j]`). In
   `wallplus`, `capture_certificate` verifies integer LP duality
   $n t - \sum_j \text{price}_j \cdot \text{cap}_j \ge \text{capture}$ with positive
   integer prices and exact independent-set / footprint / marker bounds (note:
   `scipy.optimize.linprog` appears only in `--optimize` search mode, never in
   verification).
3. **Spotlight on `n = 279` (freed from `T-180`).** Our clean-room verifier
   independently re-implemented `transfer(17)`, `center_map`, `max_occupancy`, and
   layer-cake Abel summation directly from `floors.json.gz`, reproducing exact
   `population_bounds`, `captured = 571,388,487,127,950`,
   `total_mass = 571,341,167,205,020`, and `margin = 4731992293/200000000000 > 0` at
   $s(279) \ge 3400000/202389$.

### Family 5: `wall` (6 Counts) and `small_search` (4 Counts)

Counts: `wall` (`29, 31, 38, 40, 41, 43`, all `>`) and `small_search` (`26, 30, 37, 39`,
all `>`).

Both families extend concentric boundary certificates (`L3`/`L4` foundations) via
batched `gram.cpp` (verified identical reset of all mutable globals per batch entry:
`nodes`, `clips`, `leaves`, `maxdepth`, `least`, and `cache`). `small_search` optionally
subdivides angular intervals by `factor in {1, 2, 4, 8, 16, 32}` (`factor = 2` at
`n = 37`, `factor = 1` at `26, 30, 39`) and verifies the refined cover with
`check_cover`. Wave B2 ran `--replay-foundations` (`wall`) and `--full`
(`small_search`), replaying both the `#1039` `archived_boundary` foundations
(`26, 31, 37, 38, 40, 41, 43`) and the direct `21d944c` `boundary` foundations
(`29, 30, 39`), plus `wall/controls.py` (72 rational rotated clipped-tiling controls).
Zero `registered_boundary` or `wand125` `V0` bases appear in this family (`28` and `42`
remain excluded).

### Family 6: L2–L5 `mixed` and `baseline` Edges/Boundaries/Additional (49 Counts)

Counts: 10 `mixed` counts (`101, 102, 122–125` at L3; `145–148` at L2) and 39 edge /
boundary / additional counts (`52` at L2; `216, 217` at L3-additional;
`50, 82, 103, 106,
130, 135` at L3-edges; 25 counts at L4-edges; `128, 160, 161` at L5-first66; `75, 94` at
L5-nearsq), all `>=`.

1. **Mixed-angle projection kernel (`mixedproj.cpp`) and half-angle inequalities.** We
   audited `mixedproj.cpp` (73 lines): each swept strip/segment/point is
   outward-projected into the rotated square’s axis-aligned frame; `restrict_interval`
   rounds `lo` up and `hi` down; concavity of `hi - lo` on its positive support
   (requiring all 4 corners strictly positive) validates the 4-corner minimum;
   inverse-rotation exclusion tests use exact `__int128_t` products; and `tot <= 400*M`
   is guarded inside the input loop.
   For consecutive half-angle tangents $a < b$ with
   $g = (b - a)/(1 + ab) = \tan(\Delta\theta/2)$, an uncovered gap requires
   $(B S (1 + g))^2 \le L^2(1 + g^2)$ (since max distance to the nearer endpoint is
   $\Delta\theta/2 = \arctan g$, giving
   $\cos\delta + \sin\delta = (1 + g)/\sqrt{1 + g^2}$), while an override
   `(a, b, l, h, t, size)` covers `[a, l]` and `[h, b]` from one endpoint each via
   full-angle factor $(1 + 2\tau - \tau^2)/(1 + \tau^2)$ and `[l, h]` from `t` at side
   `size`. Clean-room checks verified all 10 `mixed` counts (every single override and
   direct gap across all 10 counts, plus `scalar >= 1` and `mass < n`).
2. **`local_corner` repairs (`n = 216, 217` and derived boundaries) and `n = 94`
   binding.** `local_corner.py` removes exact mass `removed_mass` only within corner
   margin `corner`, retains all rectangles within `corner + 142/100 / board_scale`, and
   verifies all unit-square centers above `floor(G * (side - corner - 707107/10^6))`
   over a contiguous angular union through $\sqrt{2} - 1$. Wave B2 replayed both
   `additional/verify.py` and the full `local_corner` repairs (`replay=True`) for `216`
   and `217`, plus `--replay-existing` on their shared `n = 160, 161` sources in
   `L5-first66`. For `n = 94` (`L5-nearsq`), clean-room SHA-256 verification confirmed
   both source (`f59d4c95…`) and receipt (`1fbe52d8…`) match Ozden’s committed `V3/C3`
   certificate `T-266` in `jlevy/squares`.

## Clean-Room Independent Verification and Negative Controls

Frozen verifier and receipts are retained in
[de-winter-1060-review-2026-12-07](../../../packing/resources/web/de-winter-1060-review-2026-12-07/README.md):

- Frozen clean-room script: `frozen/verify_b2_premises.py.txt` (SHA-256
  `729851233b8a363b89e2a10daeab17714abc3935baf9b43f896bd647163f0451`) — stdlib-only
  Python 3.14.7, zero imports from producer archives or `sqpack`.
- Clean-room receipt: `out/b2-clean-room-receipt.json` (SHA-256
  `f70267bd23bd310cfdb839bedb3c48c2561f000cb9096597cd38a686d0b28ab2`).
- Digest manifest: `SHA256SUMS`.

### Clean-Room Sample & Full-Scope Results

| Audit check | Scope | Result |
| --- | --- | --- |
| Archive custody & `claims-final.csv` alignment | All 4 ZIPs + all 95 active counts | 4/4 ZIP SHA-256 match; 0/95 bound/relation mismatches |
| Zero `T-180` / zero `V0` contamination audit | All 95 active counts + 60 `T-180` + `28, 42` + 9 superseded | 0 `T-180` hits; 0 `wand125` `V0` hits; `n = 94` matches `T-266`; `n = 279` freed to `regional` |
| Family 1 (`wall-bounds`) exact premises & covers | All 14 counts (spotlight `72, 187`) | 14/14 PASS; contiguous covers both faces; `max E` 40 bits; `max num = 123,182` |
| Parallel-chord constants (Machin + interval grid) | Uniform (`16,600`), layered (`16,600`), fine (`53,056`) | `86,256/86,256` boxes PASS; `fine_r = 1688909/50000000`, `fine_mass = 3094298933/10^11` |
| Family 2 (`overnight/combined`) strict balance | Both counts (`162, 318`) | 2/2 bit-exact match (`area`, `line`, `surplus`, `margin > 0`), $d > 0$ |
| Family 3 (`fine_verify` & `reserve`) balance | All 9 counts (`163, 248, 250, 283, 314`; `190, 247, 249, 280`) | 6/6 analytic exact match; 3/3 DP (`247, 249, 280`) exact `area`, `surplus`, `dp_line >= analytic_line` |
| Family 4 (`wallplus` & `baseline` L0/L1) | All 11 counts (spotlight `115, 279`) | 5/5 `wallplus` wall sets & margins PASS; 6/6 55×55 covers PASS; `n = 279` exact Abel sum PASS |
| Family 5 (`wall` & `small_search`) covers & cutoffs | All 10 counts (spotlight `26, 29, 37`) | 10/10 PASS (incl. `n = 37` 2× angular subdivision) |
| Family 6 (L2–L5 `mixed`, edges, repairs, `T-266`) | All 49 counts (spotlight `145, 52, 216, 161, 94`) | 10/10 `mixed` gaps & overrides PASS; 39/39 boundary/repair/edge premises PASS |

### Clean-Room Negative Controls (12/12 Refused)

| ID | Family | Mutation tested | Clean-room outcome |
| --- | --- | --- | --- |
| NC1 | Family 1 | `n = 72` `end_side` mutated below `old_side` | Refused (`end_side <= old_side`) |
| NC2 | Family 1 | `n = 72` dropped angle interval `(1, 170, 38)` | Refused (angular gap `249/2720` to `6391/68000`) |
| NC3 | Family 2 | `n = 162` side bumped `+1e-8` (below cap) | Refused (`margin = -5.631e-08 <= 0`) |
| NC4 | Family 2 | `n = 318` side set to cap ($d = 0$) | Refused (strictness requires $S < \text{cap}$) |
| NC5 | Family 3 | `fine_chords` `RHO` mutated to `1/1000` | Refused (central chord ratio $\ge \text{RHO}$ at `k = 8`) |
| NC6 | Family 3 | `n = 190` side bumped `+1e-6` | Refused (`margin = -6.663e-06 <= 0`) |
| NC7 | Family 4 | `n = 115` `wallplus` dropped one required wall cell | Refused (`missing wall cell(s): 1`) |
| NC8 | Family 4 | `n = 279` `total_mass` inflated by `+0.025` | Refused (Abel sum `diff = -2680077070 <= 0`) |
| NC9 | Family 5 | `n = 29` `wall` dropped angle interval | Refused (angular gap `35773/367200` to `35939/367200`) |
| NC10 | Family 6 | `n = 145` `mixed-L2` side bumped `+1e-2` | Refused (override inequality failed) |
| NC11 | Family 6 | `n = 216` `local_corner` repair dropped one direction | Refused (local angular gap `581/32000 < 747/32000`) |
| NC12 | Dependency | Injected `n = 28` (`wand125` `V0`) and `n = 152` (`T-180`) | Refused (dependency guard caught `n = 28`) |

*(In addition, Wave B2’s replay suite passed `34/34` native negative controls across all
verifiers, C++ kernels, and SHA-256 manifests in `532.61 s`.)*

## Compute Accounting (Wave B2 + Stage 4 Review)

Host: 10-core Apple Silicon (`arm64-apple-darwin25.5.0`), Apple clang 21.0.0
(`-O3 -std=c++17`), CPython 3.14.7, external scratch `TMPDIR`.

| Phase | Counts / Items | CPU-s | CPU-h |
| --- | ---: | ---: | ---: |
| Wave B2.1 (`wall-bounds`, `overnight-combined`, `#1042` `18, 20`) | 18 (16 `#1060` + 2 `#1042`) | 7,980.76 | 2.2169 |
| Wave B2.2 (`baseline` L0/L1, `fine-verify`, `reserve`, `wallplus`) | 20 (`#1060`) | 4,180.83 | 1.1613 |
| Wave B2.3 (`mixed` L2/L3, `small-search`, `wall`) | 20 (`#1060`) | 10,783.25 | 2.9953 |
| Wave B2.4 (L2–L5 edges, boundaries, additional, first66, nearsq) | 39 (`#1060`) | 15,398.56 | 4.2774 |
| **Wave B2 replay subtotal (97 counts; 95 `#1060` = `10.4925 CPU-h`)** | **97** | **38,343.40** | **10.6509** |
| Wave B2 replay negative controls (`B2.1`–`B2.4`) | 34 | 532.61 | 0.1480 |
| **Combined Wave B2 total** | **97 + 34 controls** | **38,876.01** | **10.7989 (~10.80)** |
| Stage 4 clean-room verifier (`verify_b2_premises.py.txt`) | 95 counts + 12 controls | 12.75 | 0.0035 |

## Findings

No finding is blocking or major.

| ID | Severity | Scope | Finding |
| --- | --- | --- | --- |
| **F1** | minor | Family 6 (`mixed-L2`/`L3`: 10 counts) | `mixed/verify.py --full-foundations` and `mixed_replay.py` replay all expanded (`prior_recipes`), override, and additional directions fresh, while inheriting the 3,167–3,303 base `#1039` `mixedproj.cpp` directions (`n = 101, 122, 145`) from `lower-bounds-56.zip`. Wave B1 (`receipts/k2-and-x.json`) independently replayed 100% of those base directions (`9,671/9,671` `PASS`), so linking Wave B1’s receipt alongside Wave B2’s closes the full `V3/C3` chain. |
| **F2** | minor | Families 1, 5, 6 (`gram.cpp`) | Shared `gram.cpp` (`97ba749f…`) is byte-identical to `#1134` and carries the same two defensive-coding notes: it relies on Python callers to guard `rect2 * r.den < 2^126` and checks `total > 400*M` after its input loop rather than inside it. Observed maxima sit far below overflow limits; `mixedproj.cpp`, `regional.cpp`, and `weighted.cpp` all enforce their input guards inside their loops. |
| **F3** | minor | Family 3 (`reserve`: `247, 249, 280`) | Unlike `n = 190` (which uses analytic `missing_line` and matches our clean-room formula bit-for-bit), `247, 249, 280` use C++ DP (`intervals.cpp`) for line loss. Every run is unconditionally self-certified by `dual.hpp`’s independent prefix/suffix Bellman verifier, and clean-room checks verified exact `area`, `surplus`, and `dp_line >= analytic_line`. |
| **F4** | note | Family 4 (`baseline-L1`: `n = 279`) | `#1060 Attachment D` moves `n = 279` completely off `T-180` (`family_cut` in historical L4) onto a standalone periodic `regional` proof (`V119-9R1`, 28,679 pose boxes, 61.5M nodes), independently confirmed by clean-room Abel summation. |
| **F5** | note | Family 5 (`wall`: `n = 31`) | `s(31) > 149447/25000 = 5.97788` strictly raises `main`’s verified lower lane (`5.9775`, `T-232`), while remaining below `T-366` (`5.978`, `V0/C1` reported only) and open `#1132`. |
| **F6** | note | Custody (`OR-18`) | All four ZIPs (`57.83 MB` total) match `acquisition.json` under MIT licence and stay external per `OR-18`. |
| **F7** | note | Family 2 (`combined`: `162, 318`) | Both counts carry negative raw capture surplus (`-1.88e-4` and `-1.46e-5`) strictly overcome by `missing_area + missing_line` under additive measure decomposition $\mu = \mu_{\text{2D-core}} + \mu_{\text{1D-lines}}$, with $S < (q + 2e)/b$ ($d > 0$) establishing strict `>`. |

## Epistemic Rung and Scope Boundary (`V3/C3` vs Held Rows)

- **Eligible for `V3/C3` (confirmed, reproduced with the producer’s code) — 95 counts:**
  all 95 verified active non-`T-180` counts of `#1060 Attachment D`
  (`26, 29–31, 37–41, 43,
  50–52, 54, 65–75, 82–92, 94, 101–115, 122–125, 128–131, 134–138, 145–148, 160–163,
  187–190, 216–219, 247–250, 279–283, 314–318`), backed by Wave B2 full replay receipts
  (plus Wave B1 `k2-and-x.json` for `#1039` mixed base directions at `101, 122, 145` and
  committed `T-266` for `n = 94`) and this Stage 4 mathematical review (`95/95`
  clean-room premises, `46/46` negative controls).
- **Held / excluded from `V3/C3` promotion — 71 of 166 rows in `claims-final.csv`:**
  - **60 `T-180`-dependent rows**
    (`152–159, 179–186, 207–215, 235–240, 242–246, 267–272,
    274–278, 301–313`): stay held behind `T-180` (`V0/C1`).
  - **2 `wand125` `V0`-base rows** (`28` extending `T-192` `V0/C1`; `42` extending
    unregistered `mixed_n42_L68725`): stay held pending independent base-certificate
    verification.
  - **9 superseded rows** (`27` superseded by `T-367` exact `V3/C3`;
    `53, 55, 56, 57, 58,
    93, 132, 133` superseded by `T-362` `#1134` `V3/C3`): already strictly beaten on the
    verified frontier.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
