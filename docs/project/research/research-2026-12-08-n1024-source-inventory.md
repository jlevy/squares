# Source Inventory and Frontier Audit for Unit-Square Packings Across $n = 1\ldots1024$

**Date:** 2026-12-08

**Author:** Lane 4 (`gemini-lane4-audit-agid01m9`), bead `think-d9m4`

**Status:** Complete for the inventory baseline.
Every table and count below comes directly from running
[`audit_n1024_sources.py`](../../../packing/devtools/audit_n1024_sources.py) against the
repository’s frontier files and the local `evand/square-packing` checkout at commit
`06d9a45` (built 2026-12-05, stored outside Git under `attic/evand-square-packing`).

## Overview

The repository’s case corpus covers $n = 1\ldots324$ (`packing/frontier/n-*.md`), while
[`source-coverage.yaml`](../../../packing/frontier/source-coverage.yaml) tracks
beyond-horizon upper-bound claims across $n = 325\ldots1024$. Before widening the case
corpus or ingesting external packings to $n = 1024$, this audit establishes an exact
count-by-count inventory across four layers: in-repo records, classical exact
constructions, universal lower bounds and exact families, and Evan Daniel’s public
`n <= 1024` frontier dataset.

Every count is audited by
[`packing/devtools/audit_n1024_sources.py`](../../../packing/devtools/audit_n1024_sources.py),
reproducible from `packing/` with:

```bash
.venv/bin/python3 -m devtools.audit_n1024_sources --evand-root attic/evand-square-packing
```

Claims below are grouped by evidential status:

- **Verified in repository:** replayed proofs and exact constructions checked inside
  this repository (`n = 1..324` verified lanes, the $k^2$, `T-084`, `T-086`, and `T-064`
  families, Karakuş’s `T-083` floor, Göbel’s families, Friedman’s off-centre family, and
  50 verified beyond-horizon upper bounds).
- **Reported but not replayed in full:** external proofs or bounds retained in the
  register awaiting full local replay (`T-081`, `T-298`, Hosono’s `T-180` closed form,
  and 319 reported beyond-horizon upper bounds).
- **Public coordinates from external aggregation:** the 406 non-grid packings for
  $n = 325\ldots1024$ in `evand/square-packing` (`site/www/data/frontier.json` and
  `frontier.bin`), drawn from public Kaggle notebooks, `franciscouzo/square-packing`,
  and Ellsworth’s catalogue, not yet re-verified by `sqpack`.
- **Asserted without public coordinates:** Kaggle leaderboard claims marked `behind`
  (340 in $325\ldots1024$, 17 in $2\ldots324$) or `claim-only` (5 in $325\ldots1024$).

## In-Repo Baseline Across $n = 1\ldots1024$

### Case Corpus ($n = 1\ldots324$)

All 324 case records exist and parse cleanly:

- **Verified optimality status (`status`):** 82 proved, 242 open.
- **Reported optimality status (`reported_status`):** 100 proved, 224 open.
- **Upper-bound algebraic metadata:** 305 cases carry an `exact_form` string (including
  exact rationals from regularization), 96 carry an `algebraic_degree`, and 24 carry a
  `minimal_polynomial`.

### Beyond-Horizon Claims ($n = 325\ldots1024$)

[`source-coverage.yaml`](../../../packing/frontier/source-coverage.yaml)
(`last_reviewed: 2026-10-16`, later updated by November intakes) holds 2,061
`beyond_horizon_claims` rows, all with `claim: upper-bound` and all inside
$325\ldots1024$:

| Disposition | Rows | Notes |
| --- | ---: | --- |
| `tracked-outside-case-corpus` | 369 | Current frontier rows, zero duplicate counts |
| `superseded` | 1,683 | Earlier dated reports beaten by a newer row |
| `above-classical-construction` | 9 | Beaten by Göbel’s three families ($n = 369, 375, 376$) |
| **Total** | **2,061** | **0 rows above $n = 1024$** |

Of the 369 current rows, 50 have `assurance: verified` (de Winter issues #941, #942,
#979, and `a0c4fc8`: 39 rows; Yim certificates: 11 rows) and 319 have
`assurance: reported` (led by `couzo-43f666c-2026-10-24` with 101,
`couzo-issue763-2026-10-23` with 89, `couzo-index-2026-10-15` with 39, and
`tymchishin-reclosure-v3-2026-10-23` with 25).

### Partition of All 700 Counts in $n = 325\ldots1024$

Every integer $n \in \{325, \ldots, 1024\}$ falls into exactly one category under the
priority order: current beyond-horizon claim, universal exact family $k^2 - c$
($c \in \{0, \ldots, 5\}$, $k = \lceil\sqrt{n}\rceil$), Friedman’s off-centre family
([`gobel_offcentre/packing.py`](../../../packing/cases/gobel_offcentre/packing.py)) with
deletion, Göbel’s three families
([`goebel_construction.py`](../../../packing/devtools/goebel_construction.py)) with
deletion, or trivial grid only:

| Category | Count | Evidential Status |
| --- | ---: | --- |
| Current `beyond_horizon_claims` | 369 | 50 verified, 319 reported |
| Exact $k^2 - 0\ldots3$ ($k^2$, `T-084`, `T-086`, `T-064`) | 56 | Proved and verified in repository |
| Exact $k^2 - 4, 5$ (`T-081`, `T-298`) | 28 | Reported infinite families (14 each) |
| Friedman off-centre only ($n = 368$) | 1 | Exact algebraic construction |
| Göbel families only | 27 | Exact algebraic constructions |
| Grid only (open) | 219 | Trivial $\lceil\sqrt{n}\rceil$ packing only |
| **Total** | **700** |  |

Cross-checks on the 369 current beyond-horizon rows establish three invariants and one
defect:

- **Zero exact-family collisions:** no current beyond-horizon row lies at $k^2 - c$ for
  $c \le 5$, and none equals or exceeds $\lceil\sqrt{n}\rceil$.
- **Zero Göbel regressions:** no current beyond-horizon row equals or exceeds the best
  Göbel construction at its count.
- **Four rows beaten by Friedman’s off-centre family:** four `couzo-index-2026-10-15`
  rows sit strictly above Friedman’s 1997/2009 off-centre construction
  $s = a + \frac{3}{2} + \frac{b}{2}\sqrt{2}$ for $n = 2a^2 + 4a + b^2 + 1$ (with
  deletion), because the existing `above-classical-construction` filter checked only
  Göbel’s three families:

| $n$ | Current BH Side | BH Source | Off-Centre Form | From Count | Off-Centre Side | Excess $\Delta$ |
| ---: | ---: | --- | --- | ---: | ---: | ---: |
| 367 | `19.704232790737` | `couzo-index-2026-10-15` | $21/2 + (13/2)\sqrt{2}$ | 368 | `19.692388155425` | `0.011845` |
| 626 | `25.535533905933` | `couzo-index-2026-10-15` | $27/2 + (17/2)\sqrt{2}$ | 626 | `25.520815280171` | `0.014719` |
| 848 | `29.656854249525` | `couzo-index-2026-10-15` | $31/2 + 10\sqrt{2}$ | 849 | `29.642135623731` | `0.014719` |
| 849 | `29.656854249526` | `couzo-index-2026-10-15` | $31/2 + 10\sqrt{2}$ | 849 | `29.642135623731` | `0.014719` |

At $n = 626$, the off-centre value $25.52081528017130\ldots$ is the isolated Kingbird
record catalogued in
[the 2026-09-07 beyond-100 survey](research-2026-09-07-square-packing-sources-beyond-100.md).

## Monotonicity Audit of Current Beyond-Horizon Claims

Because deleting $n' - n$ squares from a valid packing of $n'$ squares yields a valid
packing of $n$ squares of the same side, any optimal upper-bound table must satisfy
$s_{\mathrm{ub}}(n) \le s_{\mathrm{ub}}(n')$ for all $n < n'$. Across the 369 current
beyond-horizon rows, 17 counts violate monotonicity: 14 nontrivial violations
($\Delta > 10^{-9}$, up to `0.018011`) where a later verified intake improved $n'$
without propagating by deletion to $n$, and 3 rounding-level violations
($\Delta \approx 2.6\times 10^{-11}$) between older Couzo rows and Mishapolk’s tighter
decimal for the same $k + 2\sqrt{2}$ band:

| $n$ | BH Side | Source | Witness $n'$ | Witness Side | Witness Source | $\Delta$ | Class |
| ---: | ---: | --- | ---: | ---: | --- | ---: | --- |
| 683 | `26.656854249498` | `couzo-43f666c-2026-10-24` | 684 | `26.6456964776` | `de-winter-issue942-2026-11-10` | `1.116e-02` | nontrivial |
| 690 | `26.789303783750` | `couzo-issue763-2026-10-23` | 691 | `26.786715806974` | `couzo-43f666c-2026-10-24` | `2.588e-03` | nontrivial |
| 742 | `27.764050051550` | `couzo-43f666c-2026-10-24` | 744 | `27.7601633593` | `de-winter-issue942-2026-11-10` | `3.887e-03` | nontrivial |
| 743 | `27.778174593058` | `couzo-issue763-2026-10-23` | 744 | `27.7601633593` | `de-winter-issue942-2026-11-10` | `1.801e-02` | nontrivial |
| 755 | `27.931358508016` | `couzo-43f666c-2026-10-24` | 756 | `27.9245802503` | `de-winter-issue942-2026-11-10` | `6.778e-03` | nontrivial |
| 804 | `28.845430623594` | `couzo-issue763-2026-10-23` | 805 | `28.8450303356` | `de-winter-issue942-2026-11-10` | `4.003e-04` | nontrivial |
| 813 | `28.954990077044` | `couzo-43f666c-2026-10-24` | 814 | `28.9549571055` | `de-winter-issue942-2026-11-10` | `3.297e-05` | nontrivial |
| 848 | `29.656854249525` | `couzo-index-2026-10-15` | 850 | `29.656854249499` | `mishapolk-issue732-f1ceee4-2026-10-23` | `2.600e-11` | rounding |
| 849 | `29.656854249526` | `couzo-index-2026-10-15` | 850 | `29.656854249499` | `mishapolk-issue732-f1ceee4-2026-10-23` | `2.700e-11` | rounding |
| 863 | `29.858737702544` | `couzo-issue763-2026-10-23` | 864 | `29.8530288378` | `de-winter-a0c4fc8-2026-11-10` | `5.709e-03` | nontrivial |
| 908 | `30.656854249526` | `couzo-index-2026-10-15` | 909 | `30.656854249499` | `mishapolk-issue732-f1ceee4-2026-10-23` | `2.700e-11` | rounding |
| 917 | `30.795318768594` | `couzo-43f666c-2026-10-24` | 918 | `30.7867372035` | `de-winter-issue942-2026-11-10` | `8.582e-03` | nontrivial |
| 923 | `30.858737702974` | `lavrentev-cuda-run-361589987-2026-10-23` | 924 | `30.8553857463` | `de-winter-issue942-2026-11-10` | `3.352e-03` | nontrivial |
| 934 | `30.987571925313` | `couzo-issue763-2026-10-23` | 935 | `30.9800571865` | `de-winter-issue942-2026-11-10` | `7.515e-03` | nontrivial |
| 969 | `31.656854249526` | `couzo-index-2026-10-15` | 970 | `31.6389903231` | `de-winter-issue942-2026-11-10` | `1.786e-02` | nontrivial |
| 988 | `31.893149351640` | `couzo-43f666c-2026-10-24` | 989 | `31.8889473785` | `de-winter-issue942-2026-11-10` | `4.202e-03` | nontrivial |
| 990 | `31.910156904043` | `couzo-issue763-2026-10-23` | 991 | `31.9019684133` | `de-winter-a0c4fc8-2026-11-10` | `8.188e-03` | nontrivial |

## Universal Lower Bounds and Exact Families ($n = 1\ldots1024$)

Six exact-value families and two general non-square lower bounds apply uniformly past
the $n = 324$ horizon:

| Theorem | Family / Formula | Applicable Domain | Counts in $1\ldots1024$ | Counts in $325\ldots1024$ | Repo Evidential Status |
| --- | --- | --- | ---: | ---: | --- |
| `trivial-k2` | $s(k^2) = k$ (area bound) | $k \ge 1$ | 32 | 14 | Verified |
| `T-084` | Karakuş Cor. 1.2: $s(k^2 - 1) = k$ | $k \ge 3$ | 30 | 14 | Verified (re-derived and machine-checked) |
| `T-086` | chelokot: $s(k^2 - 2) = k$ | $k \ge 2$ | 31 | 14 | Verified (Lean kernel-checked here) |
| `T-064` | Evan Daniel: $s(k^2 - 3) = k$ | $k \ge 6$ | 27 | 14 | Verified (two exact checkers and Lean reduction) |
| `T-081` | Evan Daniel: $s(k^2 - 4) = k$ | $k \ge 5$ (family $k \ge 8$) | 28 | 14 | Reported (full replay pending) |
| `T-298` | Khalili and Gharabaghi: $s(k^2 - 5) = k$ | $k \ge 7$ (family $k \ge 10$) | 26 | 14 | Reported (diagnostic replay; full replay pending) |
| `T-083` | Karakuş Cor. 6.2: $\frac{1}{2} + \sqrt{n - \lfloor\sqrt{n}\rfloor + \frac{1}{4}}$ | Non-square $n \ge 8$ | 987 | 686 | Verified |
| `T-180` | Hosono closed form $a(n)$ (34 intervals) | Non-square $n \ge 49$ | 949 | 686 | Reported (producer `replay4d`; calibration only here) |

Evaluating all 34 exact rational intervals retained in
`packing/resources/web/wand125-closed-form-2026-10-14/square-packing/problems/closed-form/intervals.json.gz`
at 60-digit `Decimal` precision yields:

- **Full agreement with the packet evaluation:** exact agreement across all 276
  evaluated counts in $49\ldots324$ to 30 decimal places and active interval index.
- **Dominance over `T-083`:** across the 686 non-square counts in $325\ldots1024$,
  `T-180` strictly exceeds `T-083` at 672 counts and ties `T-083` at the 14 counts
  $k^2 - 1$ where both reach $k$.
- **Exact grid closure:** `T-180` reaches $\lceil\sqrt{n}\rceil$ at 42 counts in
  $325\ldots1024$ ($k^2 - 1$, $k^2 - 2$, and $k^2 - 3$ for $k = 19\ldots32$).
- **Zero contradictions:** neither in-repo upper bounds, classical constructions, nor
  any public or claimed side in `evand/square-packing` falls below `T-083`, `T-180`, or
  any exact family bound across $n = 1\ldots1024$.

## Head-to-Head Comparison Against `evand/square-packing`

### Dataset Integrity (`frontier.json` and `frontier.bin`)

The local checkout `attic/evand-square-packing` (`06d9a45`, `built: 2026-12-05`,
`newest_public: 2026-12-05`, `claims_asof: 2026-12-05`) holds 1,023 frontier cells
($n = 2\ldots1024$): 460 `grid`, 201 `match`, 357 `behind`, and 5 `claim-only`
(`claims_nmax: 1000`, `tol: 1e-8`).

Binary geometry validation of `site/www/data/frontier.bin` passes every structural
check:

- Exact file size: `4,468,665` bytes, matching `297,911` squares $\times$ 15 bytes per
  square (three little-endian `float32` values `x, y, angle_deg` followed by `uint8`
  `r, g, b`).
- Packed cells: 558 non-grid cells (`152` in $2\ldots324$, `406` in $325\ldots1024$),
  whose `cell.n` values sum to `297,911` with strictly contiguous, gap-free `off`
  indices from `0` to `297,911`.
- Numeric sanity: 0 non-finite `float32` values across all 893,733 coordinate entries.

Because `frontier.bin` stores `float32` poses for web rendering, full-precision
coordinate intake must pull from the upstream Kaggle notebooks or GitHub repositories
named in each cell’s `cr.url` field rather than from `frontier.bin`.

### Beyond-Horizon Head-to-Head ($n = 325\ldots1024$)

Comparing `evand`’s public packing side `cell.s` against our 369 current beyond-horizon
rows at `evand`’s own tie tolerance $\tau = 10^{-8}$ partitions all 700 counts as
follows:

| Outcome ($\tau = 10^{-8}$) | Counts | Breakdown / Notes |
| --- | ---: | --- |
| `evand` improved over current BH | 344 | Median improvement `0.017439`, max `0.050970` |
| `evand` new (missing from current BH) | 37 | 19 beat Göbel, 8 tie Göbel, 1 ties Friedman off-centre ($368$), 9 beat grid |
| Tie with current BH ($\lvert\Delta\rvert \le 10^{-8}$) | 25 | Includes 10 Couzo rows agreeing to $2.6\times 10^{-13}$ |
| Current BH strictly better than `evand` | 0 | Zero public regressions against `evand` |
| `claim-only` (Kaggle claim, no public packing) | 5 | $n \in \{605, 762, 819, 877, 1000\}$, all by `Cats and boxes 😼` |
| Both grid | 289 | 84 exact $k^2 - 0\ldots5$ plus 205 remaining open grid counts |
| **Total** | **700** | **406 non-grid public packings (`344 + 37 + 25`)** |

The 9 counts that move off the trivial grid for the first time in public coordinates are
$n \in \{423, 510, 556, 707, 818, 876, 936, 937, 999\}$.

**Tolerance sensitivity:** Tightening the tie threshold shows that the 25 ties split
into float64-precision matches and 10th-digit numerical polish:

| Tolerance $\tau$ | `evand` Improved | Tie | BH Better |
| ---: | ---: | ---: | ---: |
| `0` | 368 | 0 | 1 ($n = 334$, $\Delta = 1.58\times 10^{-10}$) |
| `1e-12` | 358 | 10 | 1 |
| `1e-10` | 353 | 15 | 1 |
| `1e-9` | 352 | 17 | 0 |
| `1e-8` | 344 | 25 | 0 |
| `1e-7` | 341 | 28 | 0 |

**Improvement magnitude distribution (344 improved counts):**

| $\Delta = s_{\mathrm{BH}} - s_{\mathrm{evand}}$ | Count | Share |
| --- | ---: | ---: |
| $[10^{-2}, 10^{-1})$ | 251 | 73.0% |
| $[10^{-3}, 10^{-2})$ | 83 | 24.1% |
| $[10^{-4}, 10^{-3})$ | 5 | 1.5% |
| $[10^{-6}, 10^{-4})$ | 2 | 0.6% |
| $< 10^{-6}$ | 3 | 0.9% |

The largest gains occur at $n = 848, 908, 969$ (each improving by `0.050970`, replacing
stale `couzo-index-2026-10-15` rows with `areebbb`’s notebook), followed by $n = 910$
(`0.042910`, `avazaku`), $n = 971$ (`0.041991`, `areebbb`), and $n = 972$ (`0.040377`,
`areebbb`).

**Leaderboard claims without public packings:** Across $n = 325\ldots1024$, 340 of the
406 public non-grid packings are marked `behind` a Kaggle leaderboard claim (plus 5
`claim-only` counts: 605, 762, 819, 877, and 1000). Gaps between the public packing and
the claimed side span `2.04e-08` to `0.016071` (median `0.003388`), led by $n = 738$
(`0.016071`, `James Press`), $n = 491$ (`0.015155`, `Sunstone North Lab`), and $n = 962$
(`0.014188`, `Cats and boxes 😼`). Twenty-nine distinct Kaggle teams hold those 340
`behind` claims, led by `Cats and boxes 😼` (225), `Nevska` (30), `bbarclay6` (19),
`Sunstone North Lab` (14), and `rahulb26` (9).

### Per-Band Breakdown ($k = 19\ldots32$)

| $k$ | Range | Total | BH | Exact $k^2-0\ldots5$ | Off-Centre | Göbel | Grid | `evand` New | `evand` Imp. | Tie | Claim-Only | Behind | `evand` Grid |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 | `325..361` | 37 | 19 | 6 | 0 | 1 | 11 | 1 | 15 | 4 | 0 | 12 | 17 |
| 20 | `362..400` | 39 | 19 | 6 | 1 | 1 | 12 | 2 | 16 | 3 | 0 | 15 | 18 |
| 21 | `401..441` | 41 | 20 | 6 | 0 | 2 | 13 | 3 | 17 | 3 | 0 | 18 | 18 |
| 22 | `442..484` | 43 | 22 | 6 | 0 | 2 | 13 | 2 | 21 | 1 | 0 | 19 | 19 |
| 23 | `485..529` | 45 | 21 | 6 | 0 | 4 | 14 | 5 | 20 | 1 | 0 | 23 | 19 |
| 24 | `530..576` | 47 | 25 | 6 | 0 | 1 | 15 | 2 | 22 | 3 | 0 | 19 | 20 |
| 25 | `577..625` | 49 | 26 | 6 | 0 | 2 | 15 | 2 | 25 | 1 | 1 | 24 | 20 |
| 26 | `626..676` | 51 | 27 | 6 | 0 | 3 | 15 | 3 | 25 | 2 | 0 | 24 | 21 |
| 27 | `677..729` | 53 | 27 | 6 | 0 | 3 | 17 | 4 | 25 | 2 | 0 | 28 | 22 |
| 28 | `730..784` | 55 | 31 | 6 | 0 | 1 | 17 | 1 | 30 | 1 | 1 | 25 | 22 |
| 29 | `785..841` | 57 | 32 | 6 | 0 | 1 | 18 | 2 | 31 | 1 | 1 | 31 | 22 |
| 30 | `842..900` | 59 | 32 | 6 | 0 | 2 | 19 | 3 | 31 | 1 | 1 | 33 | 23 |
| 31 | `901..961` | 61 | 33 | 6 | 0 | 2 | 20 | 4 | 32 | 1 | 0 | 34 | 24 |
| 32 | `962..1024` | 63 | 35 | 6 | 0 | 2 | 20 | 3 | 34 | 1 | 1 | 35 | 24 |
| **All** | **`325..1024`** | **700** | **369** | **84** | **1** | **27** | **219** | **37** | **344** | **25** | **5** | **340** | **289** |

### Upstream Provenance of All 406 Non-Grid Packings ($n = 325\ldots1024$)

By source category, `evand`’s 406 beyond-horizon public packings split into 378 from
Kaggle competition notebooks (93.1%), 19 from GitHub `franciscouzo/square-packing`
(4.7%), 6 from Ellsworth’s Kingbird catalogue (1.5%), and 3 from a Kaggle competition
file without a notebook URL (0.7%). Just five Kaggle notebooks supply 362 of the 406
packings (89.2%):

| Packings | Author | Source Category | Upstream URL |
| ---: | --- | --- | --- |
| 110 | `prvsiyan` | Kaggle competition notebook | https://www.kaggle.com/code/prvsiyan/a-square-deal-research-to-verified-packings |
| 103 | `malyshevdanil` | Kaggle competition notebook | https://www.kaggle.com/code/malyshevdanil/squares-in-squares-living-atlas-of-tight-packings |
| 78 | `areebbb` | Kaggle competition notebook | https://www.kaggle.com/code/areebbb/sis-how-tight-can-1-000-packings-get |
| 55 | `avazaku` | Kaggle competition notebook | https://www.kaggle.com/code/avazaku/squares-in-squares-contact-residual-search |
| 16 | `alexchilton` | Kaggle competition notebook | https://www.kaggle.com/code/alexchilton/fault-line-dp-basin-hopping-lb-22-2620 |
| 11 | Francisco Couzo | GitHub `franciscouzo/square-packing` | https://github.com/franciscouzo/square-packing/tree/58a7833 |
| 9 | `nilanjansaha123` | Kaggle competition notebook | https://www.kaggle.com/code/nilanjansaha123/its-a-secret |
| 5 | Frits Göbel | Ellsworth’s catalogue | https://kingbird.myphotos.cc/packing/squares_in_squares.html |
| 4 | `lollipoll` | GitHub `franciscouzo/square-packing` | https://github.com/franciscouzo/square-packing/tree/43f666c |
| 3 | `lightningv08` | Kaggle competition file | *(none recorded in `frontier.json`)* |
| 3 | `seshurajup` | Kaggle competition notebook | https://www.kaggle.com/code/seshurajup/1000-puzzles-ensemble-lb-22-374662 |
| 3 | `lollipoll` | GitHub `franciscouzo/square-packing` | https://github.com/franciscouzo/square-packing/tree/1c17153 |
| 1 | `penguin069` | Kaggle competition notebook | https://www.kaggle.com/code/penguin069/squares-multicloud401-certified-union |
| 1 | `lollipoll` | GitHub `franciscouzo/square-packing` | https://github.com/franciscouzo/square-packing/tree/af8cb79 |
| 1 | *(unspecified; $n = 369$)* | Ellsworth’s catalogue | https://kingbird.myphotos.cc/packing/squares_in_squares.html |
| 1 | `samanyu1808` | Kaggle competition notebook | https://www.kaggle.com/code/samanyu1808/sis-submit-v2-certified-search |
| 1 | `jiwasawa` | Kaggle competition notebook | https://www.kaggle.com/code/jiwasawa/squares-in-squares-d4-seam-dp-dual-gpu-lbfgs |
| 1 | `malyshevdanil` | Kaggle competition notebook | https://www.kaggle.com/code/malyshevdanil/squares-in-squares-neighbour-transfer-squeeze |

## Parity Check Below the Horizon ($n \le 324$)

Auditing `evand`’s four below-horizon datasets against `packing/frontier/n-*.md` yields:

- **`site/www/data/frontier.json` ($n = 2\ldots324$):** 323 of 323 counts tie our
  `reported_upper_bound` within $10^{-8}$ (zero public upper-bound misses in
  $n \le 324$). Seventeen of those 323 counts are flagged `behind` private Kaggle
  leaderboard claims (`n` in 155, 199, 206, 210, 232, 264, 266, 269, 271, 272, 292, 295,
  298, 303, 304, 306, 308).
- **`site/www/data/index.json` (329 Kingbird-era records):** 324 records in $1\ldots324$
  plus 5 isolated records above 324 (626, 1453, 1765, 1850, and 2043). Within
  $1\ldots324$, our repository is strictly smaller than `index.json` at 47 counts and
  never worse.
- **`site/www/data/lower_bounds.json` (`updated: 2026-10-17`):**
  - Against `reported_lower_bound`: 0 counts where `evand` is higher, 87 ties, and 237
    counts where our repository is strictly higher (driven by `T-180` at 97 counts, de
    Winter issue #1060 at 94, Friedman DS7 at 19, de Winter cut bounds at 8, and `T-298`
    at 8).
  - Against `verified_lower_bound`: 114 counts where our repository is strictly higher,
    202 ties, and 8 counts where `evand` is higher—precisely $k^2 - 4$ for
    $k = 11\ldots18$ (`n` in 117, 140, 165, 192, 221, 252, 285, 320), where `evand`
    lists his own `T-081` bound $k$ as `best`, while this repository holds `T-081` in
    the reported lane pending full replay.
- **`search/exact/exact_forms.json` (269 `exact`, 55 `open`) and
  `search/exact/cur/results.json` (23 `VALID` exact forms, 23 `crosscheck.json` entries,
  23 `.minpoly.json.gz` files):**
  - Of the 269 `exact` entries in `exact_forms.json`, 236 match our current record side
    within $10^{-8}$, 33 belong to older superseded packings, and 0 beat our current
    side. Three matching entries supply exact algebraic minimal polynomials for cases
    where our repository currently holds neither `exact_form` nor `minimal_polynomial`:
    $n = 106$ (degree 32), $n = 152$ (degree 40), and $n = 177$ (degree 32).
  - Conversely, 7 of the 55 counts marked `open` in `exact_forms.json` already have a
    `minimal_polynomial` in our repository (`n` in 123, 179, 207, 228, 235, 263, 302).
  - Of the 23 entries in `search/exact/cur/results.json`, 13 match our current record
    side to $10^{-17}\ldots10^{-19}$ and 10 belong to superseded packings.
    Eight of the 13 already match our repository’s exact algebraic form and degree (51,
    70, 102, 123, 153, 207, 258, and 302); the remaining 5 are actionable algebraic
    upgrades:

| $n$ | Source File | `evand` Degree | Repo Current State | Side Agreement $\lvert\Delta\rvert$ |
| ---: | --- | ---: | --- | ---: |
| 106 | `exact_forms.json` | 32 | No `exact_form` or `minimal_polynomial` | `5.19e-18` |
| 152 | `exact_forms.json` | 40 | No `exact_form` or `minimal_polynomial` | `4.99e-18` |
| 177 | `exact_forms.json` | 32 | No `exact_form` or `minimal_polynomial` | `2.32e-19` |
| 301 | `cur/results.json` | 4 | No `exact_form` or `minimal_polynomial` | `1.78e-19` |
| 88 | `cur/results.json` | 7 | Degree-1 rationalized decimal only | `8.07e-17` |
| 126 | `cur/results.json` | 2 | Degree-1 rationalized decimal only | `5.36e-17` |
| 266 | `cur/results.json` | 32 | Degree-1 rationalized decimal only | `1.68e-19` |
| 267 | `cur/results.json` | 41 | Degree-1 rationalized decimal only | `3.97e-17` |

## Actionable Priorities for $n \le 1024$ Expansion

1. **Extend the classical-construction filter to Friedman’s off-centre family:** mark
   the 4 superseded `couzo-index-2026-10-15` rows ($n = 367, 626, 848, 849$) and include
   $n = 368$ from `cases.gobel_offcentre.packing` directly in classical baselines.
2. **Repair the 17 beyond-horizon monotonicity violations:** propagate verified November
   packings (especially de Winter #942 and `a0c4fc8`) downward by square deletion so
   every count $n < n'$ inherits $s(n) \le s(n')$.
3. **Target the top five public Kaggle notebooks for verified coordinate intake:**
   `prvsiyan` (110), `malyshevdanil` (103), `areebbb` (78), `avazaku` (55), and
   `alexchilton` (16) cover 362 of the 406 beyond-horizon non-grid packings in `evand`
   and supply up to 344 improvements and 9 newly non-grid counts once their
   full-precision coordinates are retrieved and verified by `sqpack`.
4. **Promote the 8 matching `evand` exact algebraic forms at $n \le 324$:** verify and
   record the minimal polynomials at $n \in \{106, 152, 177, 301\}$ (currently missing)
   and $n \in \{88, 126, 266, 267\}$ (currently degree-1 rationalized decimals).
5. **Track universal exact-family replays separately from reported bounds:** 56 counts
   in $325\ldots1024$ are already settled by repo-verified families ($k^2 - 0\ldots3$),
   while replaying `T-081` ($k^2 - 4$) and `T-298` ($k^2 - 5$) would move another 28
   beyond-horizon counts (plus 8 corpus counts at $117\ldots320$ for `T-081`) from
   reported to verified optimality.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
