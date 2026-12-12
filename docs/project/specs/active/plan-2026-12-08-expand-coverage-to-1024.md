# Feature: Expand Squares Coverage, Records, and Visuals to `n = 1024`

Date: 2026-12-08 (last updated 2026-12-08)

Author: Joshua Levy, with Antigravity (Gemini) assistance

Status: Draft

**Owns:** The architecture, source-assembly plan, storage boundaries, frontend rendering
redesign, per-page horizon controls, validation budgets, and phased rollout for widening
the Squares Project case corpus, records, interactive visuals, and print poster from
$n = 1\ldots324$ to $n = 1\ldots1024$.

**Does not own:** Beyond-horizon rows above $n = 1024$ (owned by
[`plan-2026-10-24-rows-above-1024.md`](plan-2026-10-24-rows-above-1024.md)), calibration
annotations pinned to $n = 1\ldots100$ (Decision D4 of
[`plan-2026-09-07-atlas-expansion-to-324.md`](plan-2026-09-07-atlas-expansion-to-324.md)),
evidential rating rules ([`epistemics.md`](../../../../epistemics.md)), or attribution
rules ([`attribution.md`](../../../../attribution.md)).

## Overview

The case corpus, known-best atlas, published case pages, and interactive visual atlas
currently cover $n = 1\ldots324$ ($18^2$, 52,650 unit squares total).
Above 324, the repository tracks upper-bound reports only as flat
`beyond_horizon_claims` rows in
[`source-coverage.yaml`](../../../../packing/frontier/source-coverage.yaml) (2,061 rows
across 370 counts in $n = 325\ldots998$), with no per-case frontier record, no atlas
rendering, no lower-bound record, and no interactive visual coverage.

Widening to $n = 1\ldots1024$ ($32^2$, 524,800 unit squares total) multiplies case
counts by $3.16\times$, total squares by $9.97\times$, and square pairs by
$31.47\times$. Four concrete problems block naive expansion:

1. **Source and record gaps.** Evan Daniel’s
   [`evand/square-packing`](https://github.com/evand/square-packing) repository (commit
   `06d9a4590005`, 5 December 2026) already publishes a frontier dataset for
   $n = 2\ldots1024$ (`site/www/data/frontier.json` and `frontier.bin`, 406 non-grid
   public packings in $325\ldots1024$), beating this repository’s current beyond-horizon
   rows on 353 counts and adding 36 missing counts, mostly from 11 Kaggle competition
   notebooks, plus 5 claim-only counts and 340 tighter unverified leaderboard claims.
   Separately, retained in-repo sources (`GeiserX/squares-in-squares`, Friedman’s
   off-centre family in `packing/cases/gobel_offcentre/packing.py`, and stale watches on
   `franciscouzo`, `Mishapolk`, and `kingbird-current`) also hold unimported
   improvements.
2. **Code, schema, and `n >= 1000` cliffs.** Six schemas and multiple globs assume
   3-digit filenames (`n-[0-9]{3}`) or lexicographic `sorted(glob("n-*"))` ordering
   (where `n-1000.md` sorts before `n-101.md`). Six modules duplicate the `324` horizon
   constant, and the 30 frozen beyond-horizon releases in `beyond_horizon_replay.py`
   assume `324` as their historical start.
   In `sqpack/render/color.py`, `_full_side_contacts` runs an unbucketed $O(n^2)$ loop
   that will scale $31.47\times$.
3. **Storage and CI ceilings (`OR-13`, `OR-14`, `OR-17`, `OR-18`).** Committing 700 new
   rational `Witness/v2` YAML files (~350 MB raw / ~61.5 MB zlib), per-$n$ house SVGs
   (~479 MB raw / ~43.2 MB zlib), and regularized `.yaml.gz` views (~96 MB compressed)
   breaches `added-blobs.yaml` (5 MiB per blob, 48 MiB thin pack per PR) and
   `SNAPSHOT_MAX_BYTES` (512 MiB). Unmodified validation checks and `pages.yml` renders
   would breach PR and deep-gate ceilings.
4. **Frontend rendering and homepage animation limits.** On the homepage and
   `atlas.html`, the current DOM-and-`<img>` scroll-follow triangle wraps all rows at XL
   scale inside one `will-change: transform` layer.
   At $n = 1024$ (32 rows, 63 tiles wide), that layer reaches $15{,}253 \times 9{,}480$
   CSS px at 1280px width ($17{,}277 \times 10{,}545$ CSS px at 1440px, exceeding 16,384
   px GPU texture limits and 2.3–2.9 GB RGBA at 2x DPR), fires 1,024 eager SVG decodes,
   and pushes `frontier.html` (~2.31 MB) and `index.html` (~1.8–2.0 MB) past
   `HARD_HTML_LIMIT = 2_000_000`.

This specification resolves all four areas in five phases.
The `n = 1..324` print poster and PDF remain active through Phases 1–4, with the
`n = 1..1024` poster and vector PDF phased in as Phase 5 once records and interactive
visuals are working.

## Goals

- Eliminate every 3-digit filename, lexicographic-sorting, hardcoded-horizon, and
  $O(n^2)$ rendering cliff blocking $n = 1024$.
- Build a maintained source-audit tool (`devtools.audit_n1024_sources`) and assemble
  complete, attributed records for every $n = 1\ldots1024$ across all known sources,
  including a systematic review and import of Evan Daniel’s `evand/square-packing`
  records, upstream Kaggle notebooks, `GeiserX`, `franciscouzo`, `Mishapolk`,
  `JoostdeWinter`, `kingbird-current`, classical constructions, and universal
  lower-bound families.
- Promote $n = 325\ldots1024$ into typed `SquarePackingCase/v2` frontier records and
  hosted exact witness shards (`sqpack.hosted_data` and `devtools.hosted_shards`),
  keeping Git thin packs, worker snapshots, and CI gates within their stated ceilings.
- Re-engineer the homepage and atlas visuals on a quantized binary pose bundle and a
  viewport-sized Canvas 2D tiled/LOD renderer that runs all homepage scroll-follow,
  Grid-to-Triangle, size, scale, and drawing animations at 60 fps up to $n = 1024$, with
  bounded GPU memory and a clean per-page `max-n` configuration and interactive `1–324`
  / `1–1024` toggle.
- Scale `frontier.html`, `cases/1..1024.html`, and `packages/workbench/` without
  breaching `HARD_HTML_LIMIT = 2_000_000` or main-thread startup budgets.
- Deliver the `n = 1..1024` print poster, vector PDF, and README triangle image in a
  final phase after Phases 1–4 are working, keeping the `1..324` PDF intact until then.

## Non-Goals

- Do not widen `CALIBRATION_CORPUS = 1..100` (chunk census, partitions, contact
  overlays, grammar coverage stay pinned at $n \le 100$ per D4).
- Do not fold above-1024 beyond-horizon record slices (R1–R5 of
  `plan-2026-10-24-rows-above-1024.md`) into this plan; keep the frozen `325..1024`
  historical walks intact while separating them cleanly from the widened case corpus.
- Do not commit verbose per-$n$ house SVGs (~479 MB), regularized `.yaml.gz` views (~96
  MB), rational witnesses (~350 MB raw), or an 80 MB `known-best-1-1024.svg` to Git
  (`OR-18`).
- Do not assert completeness for $n > 324$ from the Kingbird catalogue; `325..1024`
  records carry explicit source provenance and separate verified public packings from
  unverified Kaggle leaderboard claims.
- Do not replace or alter the existing `known-best-1-100` or `known-best-1-324` print
  poster editions during Phases 1–4.

## Background

### Scaling Multipliers

| Quantity | `1..324` (measured) | `+325..1024` (added) | `1..1024` (total) | Multiplier |
| --- | ---: | ---: | ---: | ---: |
| Case counts ($N$) | 324 | +700 | 1,024 | 3.16x |
| Triangle rows ($k$) | 18 | +14 | 32 | 1.78x |
| Widest row ($2k - 1$) | 35 | +28 | 63 | 1.80x |
| Total unit squares ($\sum n$) | 52,650 | +472,150 | 524,800 | 9.97x |
| Square pairs ($\sum n^2$) | 11,389,950 | +347,048,450 | 358,438,400 | 31.47x |

### Current Repository Coverage for `n = 325..1024`

Audit of `packing/frontier/source-coverage.yaml` and `packing/frontier/results.yaml` on
`main` (`c9b05640c8`) partitions the 700 counts in $n = 325\ldots1024$
($k = 19\ldots32$) into four disjoint classes:

| Class | Counts | Current Evidence in Repository |
| --- | ---: | --- |
| Current `beyond_horizon_claims` row | 369 | 351 rational `.cert` files and 18 L-border recipes; 50 `verified` (`JoostdeWinter`, `vitamoon`), 319 `reported` (`franciscouzo`, `Mishapolk`, `muglich`, `amundsk`, Kaggle-via-Couzo); all 369 strictly beat both $k$ and Göbel |
| Exact $s(k^2 - c) = k$ families ($c = 0\ldots5$) | 84 | 14 each: $k^2$ (trivial, `V3/C3`), $k^2 - 1$ (`T-084`, `V3/C3`), $k^2 - 2$ (`T-086`, `V3/C3`), $k^2 - 3$ (`T-064`, `V3/C3`), $k^2 - 4$ (`T-081`, `V0/C1`), $k^2 - 5$ (`T-298`, `V0/C1`) |
| Göbel classical construction only | 28 | 24 Göbel strips and 4 Göbel squares (`goebel_construction.py`); beats grid with no current BH row |
| Grid $\lceil\sqrt{n}\rceil$ upper bound only | 219 | Deficit $c \ge 6$; neither Göbel nor current BH rows beat $k$ |

Universal lower bounds already apply across all 700 counts: Karakuş 2026 Cor.
6.2 (`T-083`, `V3/C3`) provides a verified lower bound for every non-square $n \ge 8$,
and Hosono’s `T-180` (`V0/C1`) provides a reported closed-form lower bound for every
non-square $n \ge 49$.

### Audit of Evan Daniel’s `evand/square-packing` (`06d9a4590005`, 5 December 2026)

Inspection of `attic/evand-square-packing` (MIT licence) shows two data layers:

1. **Atlas and exact-forms pipeline (`n = 1..324`):** `search/regularize/lists/`,
   `search/exact/`, `site/www/data/{index,lower_bounds,credits}.json`. At $n \le 324$,
   every public packing matches our `frontier/n-NNN.md` within $10^{-9}$ (0 public UB
   gaps; `lower_bounds.json` is behind our register at 237 counts).
   Only minor metadata syncs remain: 3 high-degree exact forms (`106`, `152`, `177`,
   registered as `T-120..T-123` V0/C0) and 5 `n-NNN.md` algebraic-degree fields (`88`,
   `126`, `266`, `267`, `301`).
2. **Frontier map (`n = 2..1024`, `site/www/data/frontier.json` and `frontier.bin`, 4.47
   MB):** Built 5 December 2026 from Evan Daniel’s local packing store and Kaggle
   competition per-puzzle claims ($n \le 1000$).
   - **406 non-grid public packings in $n = 325\ldots1024$** (all in $325\ldots999$),
     plus **5 `claim-only` counts** (`605, 762, 819, 877, 1000`) and **289 grids**.
   - Compared against our 369 current `beyond_horizon_claims` plus Göbel and grid
     baselines: **`evand` beats our current record at 381 counts** (353 improved over
     existing BH rows, median gain $0.01727$, max $0.05097$, plus 28 new non-grid counts
     and 8 classical Göbel/Couzo counts missing from BH; 17 ties; 0 counts where we beat
     `evand`).
   - **Upstream source breakdown of `evand`’s 406 non-grid packings in
     $325\ldots1024$:**
     - 378 from 11 distinct Kaggle competition notebook URLs (`prvsiyan` 110,
       `malyshevdanil` 104, `areebbb` 78, `avazaku` 55, `alexchilton` 16,
       `nilanjansaha123` 9, `seshurajup` 3, `penguin069` 1, `samanyu1808` 1, `jiwasawa`
       1).
     - 19 from `franciscouzo/square-packing` (`58a7833`: 11, `43f666c`: 4, `1c17153`: 3,
       `af8cb79`: 1).
     - 6 from David Ellsworth’s Kingbird catalogue (`331, 369, 408, 449, 493, 586`).
     - 3 from `lightningv08` Kaggle competition files (`327, 533, 628` — all L-border or
       $\mathbb{Q}(\sqrt{2})$ exact constructions).
   - **Precision boundary:** `frontier.bin` stores display-regularized `float32`
     coordinates (15 bytes per square: `3 x float32` pose plus `3 x uint8` RGB, 297,911
     non-grid squares; grids omitted and synthesized in JS). All 558 non-grid packings
     pass SAT to float32 tolerance (worst pair overlap $-2.38 \times 10^{-6}$). Under
     this repository’s verification rules, `frontier.bin` provides high-value seeds and
     provenance pointers, not exact certificates: intake must fetch primary upstream
     files (Kaggle notebooks, GitHub repos, Ellsworth) or polish and certify seeds to
     exact rational `Witness/v2` certificates verified on both maintained exact routes.

### Other Immediate Unimported Sources for `n = 325..1024`

- **Friedman’s off-centre family (`packing/cases/gobel_offcentre/packing.py`, already in
  repo):** Exact $\mathbb{Q}(\sqrt{2})$ constructions immediately beat our current
  frontier at `n = 368` ($21/2 + 13/\sqrt{2} \approx 19.692388$), `n = 626` (Kingbird
  record, $27/2 + 17/\sqrt{2} \approx 25.520815$), and `n = 849`
  ($31/2 + 20/\sqrt{2} \approx 29.642136$).
- **`GeiserX/squares-in-squares` (CC BY 4.0, digest-pinned in
  `geiserx-squares-in-squares-2026-11-18`):** `data/submission-best.csv.gz` holds
  binary64 packings for all $n = 1\ldots1000$; 17 of 19 counts in its retained round-33
  TSV already beat our current BH/Göbel bounds.
- **Stale watch reads:** `franciscouzo/square-packing` (31 Oct),
  `Mishapolk/square-packing-records` (31 Oct), `kingbird-current` (5 Oct),
  `RobertBarnettProjects/square-packing-research` (12 Oct), and
  `chelokot/square-packing-archive` (23 Oct); `GeiserX`, `amundsk` gists, and `karimi`
  lack `intake-watch.yaml` entries.
- **Monotonicity gaps:** 17 current BH rows list sides strictly larger than an imported
  $n' > n$ row (`683, 690, 742, 743, 755, 804, 813, 848, 849, 863, 908, 917, 923, 934,
  969, 988, 990`).

## Design

### Architectural Decisions

**D1: Decouple `LEGACY_WALK_HORIZON = 324` from live `KNOWN_BEST_CORPUS`.** The 7 frozen
report-order walks and 30 frozen `RELEASES` in `beyond_horizon_replay.py` (plus
`couzo_678_replay.py`, `couzo_715_replay.py`, `couzo_763_claims.py`, and frozen packet
receipts) were computed against the $n = 324$ horizon.
They keep `LEGACY_WALK_HORIZON =
324` as an immutable historical constant while live `KNOWN_BEST_CORPUS` and
`source-coverage.yaml:case_corpus.n_max` move to `1024`. Historical `325..1024`
beyond-horizon claims migrate cleanly into a retained archival section (or promoted
`selected_overrides` and `superseded_reports`) so `check_source_coverage` still accounts
for every declared `claims_record` without triggering the `n <= n_max` collision check.

**D2: Keep `n-001`..`n-999` filenames unchanged; widen patterns to `n-[0-9]{3,}` and
sort numerically.** Preserves every existing URL, witness path, and citation while
handling `n-1000`..`n-1024` cleanly via a single shared `sqpack.known_best.case_number`
and `sorted_case_paths` helper.

**D3: OR-18 hosted custody for bulk `n = 325..1024` geometry and views.**
- **In Git:** `frontier/n-325..1024.md`, widened `evidence.yaml`, compact JSON indexes
  (`manifest.json`, `default-drawings.json`, `flip-regularization.json`,
  `bound-citations.json`), and hosted-data manifests under `packing/hosted/`.
- **Hosted via `sqpack.hosted_data` and `devtools.hosted_shards` (`tar.xz` shards with
  per-file SHA-256 verification):** Exact rational `Witness/v2` files for non-grid
  $n = 325\ldots1024$ and regularized `.yaml.gz` views for $n = 325\ldots1024$.
- **Generated on demand (never committed to Git for $n > 324$):** Exact-grid witnesses
  (deterministic from $(n, k)$), verbose per-$n$ house SVGs, and regularized SVGs.
  The site build renders compact `units=1000` SVGs (~20 B/sq) and binary pose bundles
  directly from witnesses.

**D4: Canvas 2D tiled/LOD renderer with quantized binary pose bundles for `n = 1..1024`
visuals.**
- Rather than wrapping 1,024 DOM tiles and 1,024 eager `<img>` SVGs inside a
  17,000-pixel-wide XL compositor layer, build a deterministic binary pose bundle split
  into two progressive shards:
  - `atlas/poses-1-324.bin` (~100–200 KB gzipped) for instant cold load of
    $n = 1\ldots324$.
  - `atlas/poses-325-1024.bin` (~1.0–1.5 MB gzipped) fetched on demand when `1–1024` is
    selected.
  - `atlas/meta.json` (~30–50 KB gzipped) holding per-$n$ side, row $k$, grid flag,
    regularized/original pose offsets, and credit summary.
  - Grids (~460 counts) store zero pose bytes and synthesize in JS from $(n, k)$ at
    load.
- Render onto a single viewport-sized DPR-aware `<canvas>` (< 12 MB VRAM regardless of
  $n$), using a $2^{1/4}$-stepped LOD offscreen tile cache with octave supersampling,
  bilinear downblit cascade, bounded LRU memory budget, and time-sliced center-first
  raster pump.
- Preserve every homepage interaction and animation at 60 fps: scroll-following sticky
  stage (`curve`, `spanAt`, `zoomAlong`, `followLeft`, `sideways` wheel/touch pan,
  calibrated runway for 32 rows), Grid-to-Triangle and S/M/L/XL and Fixed/Row/Global and
  Range `324 <-> 1024` smooth transitions, Regularized/Original drawing switch, $O(1)$
  hit-testing opening `case-popover.js`, keyboard arrow navigation, ARIA roving grid,
  and static HTML fallback (`1..324` links or `<noscript>`) keeping `index.html` under
  1.3 MB and `atlas.html` under 400 KB.
- Keep `frontier.html` within `HARD_HTML_LIMIT = 2_000_000` by keeping `1..324` static
  rows (~730 KB) and loading `325..1024` dynamically from `frontier-cases-325-1024.json`
  when switching the Range control.

**D5: Per-page configurable `max-n` and interactive `Range` toggle (`1–324` /
`1–1024`).**
- A single build-time site config declares per-page default `max-n` and available
  `max-n` (`324` or `1024`) independently for `index.html`, `atlas.html`,
  `frontier.html`, and `workbench/`.
- Every atlas block emits `data-atlas-max-n`, `data-atlas-available-max-n`, and dynamic
  `--site-atlas-widest` (35 at 324, 63 at 1024), paired with a `Range` tablist (`1–324`
  | `1–1024`, query param `?max-n=324` or `?max-n=1024`). Existing `1..324` behavior,
  pacing, and tests stay 100% reproducible by configuration or query param.

**D6: Large-$n$ regularization policy (owner decision required).** `evand-regularize`’s
80-digit KKT Newton solver scales ~$O(n^{2.5}\text{–}n^3)$ and would require hundreds to
over 1,000 CPU-hours across ~406 non-grid counts at $n \sim 325\ldots1000$. Recommend
amending [`regularization-policy.md`](../../policies/regularization-policy.md) so that
for $n > 324$, `flip_regularization` (all 1,024 counts, ~14 s total) plus
`regularize_grid_slack/3` and `regularize_axis_components/2` form the required strong
pass, with `evand-regularize` optional/capped above a size threshold and regularized
views stored in hosted shards.

**D7: Phase `known-best-1-1024` print poster and PDF last (Phase 5).**
`KNOWN_BEST_COMPOSITES` is decoupled from `KNOWN_BEST_CORPUS` (`COMPOSITES_MAY_TRAIL =
True`). Keep `known-best-1-100` and `known-best-1-324`
(`square-packings-324-20261008.pdf`) active through Phases 1–4. In Phase 5, implement a
direct `cairocffi` vector PDF builder (137.30 x 97.70 in / 9,886 x 7,034 pt, natively
inside PDF 1.7’s 14,400 pt page limit) plus compact color-grouped `<path>` SVG (~12 MB
raw / ~2.2 MB gz), hosted via `sqpack.hosted_data` under OR-18, and regenerate a
quantized `docs/images/atlas-triangle-1-1024.png` (< 1 MB) via `measure_atlas_views.py`.

### Components

| Component / Path | Change |
| --- | --- |
| `packing/src/sqpack/render/color.py` | Spatial bucketing in `_full_side_contacts` (exact $O(n)$ replacement for $O(n^2)$ loop) |
| `packing/src/sqpack/known_best.py` | Shared `case_number` / `sorted_case_paths`; widen `KNOWN_BEST_CORPUS` to `1..1024` in Phase 3; adjust sample strides |
| `packing/frontier/*.schema.yaml`, `packing/atlas/known-best/*.schema.yaml` | Widen `[0-9]{3}` patterns to `[0-9]{3,}`; lift `maximum: 324` / `maxItems: 324` caps |
| `packing/devtools/beyond_horizon_replay.py`, `upper_bound_reports.py`, `intake_ledger.py`, `goebel_construction.py` | Pin `LEGACY_WALK_HORIZON = 324` for frozen walks; keep live corpus horizon separate |
| `packing/devtools/audit_n1024_sources.py` (new) | Reusable `OR-1` cross-source inventory comparing repo, `evand/square-packing`, classical families, and lower bounds for $n = 1\ldots1024$ |
| `packing/devtools/generate_frontier_case.py` | Support $n = 325\ldots1024$ generation from assembled source manifest + universal lower bounds (`T-083`, `T-084`, `T-086`, `T-064`, `T-081`, `T-298`, `T-180`) |
| `packing/hosted/known-best-325-1024-v1.yaml` (new) | Hosted `tar.xz` shard manifest for rational witnesses and regularized views above 324 |
| `packing/devtools/build_atlas_pose_bundle.py` (new) | Build quantized binary pose shards (`poses-1-324.bin`, `poses-325-1024.bin`) and `meta.json` |
| `packing/devtools/overview/{atlas-canvas.js,atlas-view.js,atlas-grid.js,forward.js,embed.js}` | Canvas 2D tiled/LOD atlas engine with 60 fps scroll-follow and FLIP animations, per-page `max-n` and `Range` toggle, `IntersectionObserver` fallback, dynamic `--site-atlas-widest` |
| `packing/devtools/{overview_sections.py,render_overview.py,render_frontier_page.py,render_case_pages.py}` | Per-page `max-n` config, CSS reference borders (removing inline reference SVGs), dynamic `frontier.html` `325..1024` JSON loading, parallel case rendering |
| `packages/workbench/` | Remove double JSON parse (`published.ts`), fix per-frame DOM churn (`application.js`), shard corpus, add Canvas 2D `StageRenderer`, lift `N_MAX`/`MAX_ANIMATION_SQUARES`/`REL_EDGE_CAP` |
| `packing/devtools/render_composite_pdf.py`, `build_known_best_atlas.py`, `measure_atlas_views.py` | Phase 5 direct `cairocffi` `1..1024` PDF/poster pipeline and hosted release assets |

### API Changes

- `sqpack.known_best.case_number_from_path(path: Path) -> int` and
  `sorted_case_paths(paths: Iterable[Path]) -> list[Path]`: numeric sorting for `n-NNN`
  and `n-NNNN` files.
- `devtools.audit_n1024_sources`: CLI `--evand-root PATH --json-out PATH --md-out PATH`
  reporting per-count upper/lower bounds, provenance, and exact-certification status
  across $n = 1\ldots1024$.
- `devtools.build_atlas_pose_bundle`: CLI `--output DIR --max-n 1024 --check` emitting
  deterministic binary pose shards (`poses-1-324.bin`, `poses-325-1024.bin`) and
  `meta.json`.
- URL query contract on `index.html`, `atlas.html`, and `frontier.html`: optional
  `?max-n=324` / `?max-n=1024` alongside existing `?atlas=`, `?size=`, and `?scale=`
  parameters; `data-atlas-max-n` and `data-atlas-available-max-n` DOM attributes.

## Implementation Plan

Each phase maps to one reviewable pull request (or a tightly scoped stack under
`github-stacked-prs`).

### Phase 1: Scale Prerequisites, Performance Unblockers, and Source Audit Tooling

Zero horizon flip; all existing $n = 1\ldots324$ behavior and outputs stay unchanged.

- [ ] Add `sqpack/render/color.py` exact spatial bucketing in `_full_side_contacts` with
  equivalence tests and measured `default_drawings` speedup.
- [ ] Widen all six schema regexes (`n-[0-9]{3}` to `n-[0-9]{3,}`), lift `324` schema
  caps, and replace lexicographic `glob("n-*")` sorting with numeric `sorted_case_paths`
  across `devtools/` and `sqpack/`.
- [ ] Separate `LEGACY_WALK_HORIZON = 324` from live corpus horizon constants across
  `beyond_horizon_replay.py`, `upper_bound_reports.py`, `intake_ledger.py`,
  `goebel_construction.py`, `flip_regularization.py`, and
  `census_drawing_regularity.py`.
- [ ] Fix immediate frontend and workbench bottlenecks: dynamic `--site-atlas-widest` in
  `site.css` and `overview_sections.py`, DOM-read max-$n$ in `forward.js`, pure CSS
  reference borders replacing inline `<svg class="site-atlas-reference">`,
  `IntersectionObserver` decode queue in `atlas-grid.js`, and eliminating double JSON
  parse (`published.ts`) and per-frame DOM churn (`application.js`).
- [ ] Build `devtools.audit_n1024_sources` (with unit tests) and run a complete
  `n = 1..1024` audit against `evand/square-packing` (`06d9a4590005`), in-repo
  `beyond_horizon_claims`, classical families, and universal lower bounds; publish the
  structured inventory report under `docs/project/research/`.

### Phase 2: Systematic External Source Review and `n = 325..1024` Record Assembly

W1 survey plus W2 certification covering every count $n = 325\ldots1024$ and remaining
`evand` metadata syncs at $n \le 324$.

- [ ] Refresh stale watch reads (`franciscouzo`, `Mishapolk`, `kingbird-current`,
  `RobertBarnettProjects`, `chelokot`) and add missing watch entries (`GeiserX`,
  `amundsk`, `karimi`, `evand/square-packing@06d9a45` Frontier index).
- [ ] Assemble and exact-verify Tier A analytical and classical baselines: exact grids,
  Göbel constructions (`goebel_construction.py`), Friedman’s off-centre family
  (`gobel_offcentre/packing.py`: `368`, `626`, `849`), and monotonicity-tightened
  deletions.
- [ ] Materialize exact witnesses for all 18 L-border recipes in current
  `beyond_horizon_claims` (`construction_checker`) and compile verification receipts for
  the 369 current BH rows.
- [ ] Screen, certify, and attribute improvements from `GeiserX/squares-in-squares`
  (`submission-best.csv.gz`, CC BY 4.0) and refreshed GitHub repositories
  (`franciscouzo`, `Mishapolk`, `JoostdeWinter`).
- [ ] Systematically review and import all 406 non-grid `325..1024` packings and 5
  claim-only entries from Evan Daniel’s `evand/square-packing` (`frontier.json` and
  `frontier.bin`), acquiring primary upstream files from the 11 Kaggle notebooks,
  `franciscouzo`, and Ellsworth where available, and polishing/certifying exact rational
  witnesses on both maintained exact routes with full upstream attribution (`cr.who`,
  `cr.url`, `cr.date`, `evand@06d9a45`).
- [ ] Assemble universal lower bounds and exact-family statuses across all 700 counts
  (`k^2`, `T-084`, `T-086`, `T-064`, `T-081`, `T-298`, `T-083`, `T-180`) and close minor
  `n <= 324` exact-form metadata parity with `evand`.

### Phase 3: Corpus Widening (`n = 1..1024`), Hosted Custody, Regularization, and CI Gates

- [ ] Settle owner policy decisions on OR-18 hosted witness/view shards (D3) and
  large-$n$ regularization rules (D6).
- [ ] Stage hosted `tar.xz` shards (`packing/hosted/known-best-325-1024-v1.yaml`) via
  `devtools.hosted_shards` and `devtools.hosted_data`, avoiding committed verbose SVGs
  and bulk YAML in Git.
- [ ] Extend `generate_frontier_case.py` and generate `packing/frontier/n-325.md`
  through `n-1024.md`, update `evidence.yaml` (keeping `E-kingbird-grid-completeness`
  bounded to 324), migrate historical `325..1024` BH claims cleanly, and widen
  `KNOWN_BEST_CORPUS` to `1..1024` while keeping `KNOWN_BEST_COMPOSITES` at
  `(1..100, 1..324)`.
- [ ] Run `flip_regularization` across all 1,024 counts and settle non-grid
  regularization batches for `325..1024` under the owner-approved D6 policy.
- [ ] Update `sqpack/cli/validate.py` tables, tune `ATLAS_SAMPLE_STRIDE`,
  `SCREEN_SAMPLE_STRIDE`, `GRID_SAMPLE_STRIDE`, add `--sample` mode to
  `default_drawings --check`, shard deep-gate jobs (`deferred-atlas-grid`, `screen`,
  `regularized-views`), and confirm PR and deep-gate walls stay inside `OR-13` / `OR-14`
  / `OR-17` ceilings.

### Phase 4: Scalable Homepage and Atlas Visuals (`n = 1..1024`), Per-Page `max-n` Toggle, and Workbench

- [ ] Implement `devtools.build_atlas_pose_bundle` emitting split quantized binary
  shards (`poses-1-324.bin`, `poses-325-1024.bin`) and `meta.json` with deterministic
  tests.
- [ ] Build the Canvas 2D tiled/LOD atlas renderer (`atlas-canvas.js` / strict TS
  module) supporting 60 fps scroll-following sticky stage, Grid-to-Triangle and
  size/scale animations, Regularized/Original switch, $O(1)$ hit-testing into
  `case-popover.js`, roving ARIA/keyboard support, and static fallback.
- [ ] Wire per-page `max-n` configuration and the interactive `Range: 1–324 | 1–1024`
  toggle (`?max-n=`) across `index.html`, `atlas.html`, `frontier.html`, and
  `workbench/`, preserving exact `1..324` behavior and HTML page budgets
  (`< HARD_HTML_LIMIT`).
- [ ] Scale `frontier.html` (dynamic `325..1024` JSON rows), parallelize
  `render_case_pages.py` for `cases/1..1024.html`, and benchmark real headless Chromium
  performance (`CLS`, `LCP`, `longestTaskMs`, `blockingMs`, frame rate, GPU memory) at
  both `max-n=324` and `max-n=1024`.
- [ ] Scale `packages/workbench/`: sharded corpus loading with procedural grid frames,
  cached pair matching in `build_candidate.py`, Canvas 2D `StageRenderer`, sparse
  relationship graph replacing `REL_EDGE_CAP = 60000`, and lifted `N_MAX` /
  `MAX_ANIMATION_SQUARES` / `MAX_COUNT`.

### Phase 5: `n = 1..1024` Print Poster, Vector PDF, and README Graphic

Phased in after Phases 1–4 are complete; `square-packings-324-20261008.pdf` remains the
featured PDF until this phase lands.

- [ ] Implement direct `cairocffi` vector PDF rendering (`137.30 x 97.70 in`) and
  compact color-grouped `<path>` SVG output for `known-best-1-1024`.
- [ ] Publish `known-best-1-1024.{svg,png,pdf}` as GitHub Release assets via
  `sqpack.hosted_data` (OR-18), wire receipts and poster cards into `posters.html` and
  `index.html`, and generate a quantized `docs/images/atlas-triangle-1-1024.png` (< 1
  MB) via `measure_atlas_views.py`.

## Testing Strategy

- **Algorithmic equivalence:** Assert byte-identical contact sets and SVG outputs before
  and after `color.py` spatial bucketing across all 324 existing packings, plus timing
  benchmark showing removal of the $O(n^2)$ bottleneck.
- **4-digit and horizon regression:** Unit tests covering `n = 999, 1000, 1024` across
  all 6 updated schemas, `sorted_case_paths`, `generate_frontier_case.py`, and
  `LEGACY_WALK_HORIZON = 324` invariance on all 30 frozen `beyond_horizon_replay`
  releases.
- **Exact mathematical verification:** Every promoted packing in `325..1024` passes both
  maintained exact rational or algebraic verification routes
  (`sqpack.witness.exact_verify` and `check_rational_witness_independent.py` /
  `check_algebraic_witness_independent.py`), plus sharp negative controls.
- **Frontend performance and browser floor:** Biome, type-aware ESLint, `tsc`, Node unit
  tests for binary pose decoder and Canvas layout/LOD/hit-testing, and Playwright
  Chromium checks verifying `CLS <= 0.1`, `LCP <= 4000ms`, `longestTaskMs <= 300ms`,
  `blockingMs <= 600ms`, `HTML < HARD_HTML_LIMIT`, smooth scroll-follow and toggle
  transitions at both `max-n=324` and `max-n=1024`, and zero console errors.
- **Gate budgets:** Measure `--records`, `--edit`, `--fast` (all 10 PR jobs),
  `pages.yml`, and `deep-gate.yml` before and after widening, updating
  `gate-budgets.yaml` only with measured attribution (`OR-14`, `OR-17`).

## Rollout Plan

1. Develop on `squares_coverage_n1024`, landing Phase 1 first as a clean prerequisite PR
   with zero user-visible horizon change and immediate performance and hygiene gains.
2. Land Phase 2 source audits, refreshed watches, and certified `325..1024` intake
   packets in focused reviewable batches (respecting `added-blobs.yaml` and compute
   caps).
3. After owner sign-off on D3 (hosted shards) and D6 (large-$n$ regularization), land
   Phase 3 corpus widening with `KNOWN_BEST_COMPOSITES` kept at `1..324`.
4. Land Phase 4 scalable Canvas visuals, per-page `max-n` controls (starting with
   `index.html` defaulting to `324` with 1-click `1024` toggle and `atlas.html`
   supporting `1024` cleanly, configurable per page), and Workbench sharding.
5. Land Phase 5 `1..1024` vector PDF poster and hosted release assets once Phases 1–4
   are live on `main`.

## Open Questions

1. **D3 — OR-18 Hosted Custody for `n = 325..1024` Witnesses and Regularized Views:**
   Approve storing rational `Witness/v2` files and regularized `.yaml.gz` views for
   $n = 325\ldots1024$ as hosted `tar.xz` shards (`sqpack.hosted_data`) and omitting
   committed per-$n$ house/regularized SVGs above 324? *(Recommended: yes; committing
   them adds ~900 MB raw / ~200 MB compressed and breaches `added-blobs.yaml` and
   `SNAPSHOT_MAX_BYTES`.)*
2. **D6 — Large-$n$ Regularization Policy ($n > 324$):** Approve amending
   `regularization-policy.md` so `flip_regularization` plus `regularize_grid_slack/3`
   and `regularize_axis_components/2` settle counts above 324, making `evand-regularize`
   optional above a size threshold?
   *(Recommended: yes; `evand-regularize` projects to hundreds of CPU-hours above 324.)*
3. **Kaggle Upstream Packings vs `evand` `frontier.bin` Seed Polishing:** Where a Kaggle
   competition notebook cited by `evand/square-packing` (`frontier.json`) lacks an
   explicit licence or direct download, should we (a) polish from `evand`’s MIT-licensed
   `frontier.bin` float32 seed and certify an exact rational witness crediting the
   upstream author and `evand@06d9a45` under the mathematical-facts policy
   (`conventions.md` §6), or (b) hold those counts at our earlier GitHub-certified BH
   bounds until direct upstream exports are confirmed?
   *(Recommended: (a) for exact mathematical verification with full lineage credit,
   while recording Kaggle claims without coordinates strictly as unverified reports.)*
4. **Per-Page Default `max-n` (`324` vs `1024`):** Once Phase 4 Canvas rendering ships,
   what default `max-n` should each page open at?
   *(Recommended: `index.html` defaults to `324` with an immediate `1–1024` toggle to
   keep the homepage scroll runway concise; `atlas.html` defaults to `1024` with a
   `1–324` toggle; `frontier.html` defaults to `324` with a `1–1024` toggle;
   `workbench/` defaults to `324` with on-demand shard streaming to `1024`.)*
5. **Descriptive Censuses and Translation-Escape Screen Above 324:** Should
   `classify_known_best_families`, `census_atlas_contact_shades`, and full
   `screen_translation_escape` stay pinned at `1..324` (mirroring D4’s `1..100`
   calibration pin) or shard across deep-gate runners for `1..1024`? *(Recommended: pin
   descriptive censuses at `1..324`, and run incremental/sharded escape screening on
   changed counts above 324.)*

## References

- [`plan-2026-09-07-atlas-expansion-to-324.md`](plan-2026-09-07-atlas-expansion-to-324.md)
  (precedent for widening from 100 to 324 and Decision D4)
- [`plan-2026-10-24-rows-above-1024.md`](plan-2026-10-24-rows-above-1024.md)
  (beyond-horizon architecture, `hosted_shards.py`, `goebel_construction.py`,
  `construction_checker.py`)
- [`plan-2026-10-25-exact-side-register.md`](plan-2026-10-25-exact-side-register.md)
- [`regularization-policy.md`](../../policies/regularization-policy.md)
- [`operating-rules.md`](../../../../operating-rules.md) (`OR-1`, `OR-13`, `OR-14`,
  `OR-17`, `OR-18`, `OR-19`)
- [`result-import.md`](../../../../packing/campaign/result-import.md)
- [`research-2026-09-07-square-packing-sources-beyond-100.md`](../../research/research-2026-09-07-square-packing-sources-beyond-100.md)
- [`evand/square-packing`](https://github.com/evand/square-packing) (commit
  `06d9a4590005b3d9a75f71d902584cd2862e57b0`, MIT)

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
