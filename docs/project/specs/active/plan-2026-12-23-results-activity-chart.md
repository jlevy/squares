# Feature: Results Activity Stacked Bar Chart

**Date:** 2026-12-23 (last updated 2026-12-23)

**Author:** Joshua Levy (with agent assistance)

**Status:** Draft (Visual Review Pending)

## Overview

Add an editorial, server-rendered stacked bar chart of published SquareMath results over
time on **`news.html`** and inside the **News preview section on `index.html`** (leaving
`results.html` uncluttered as the full detailed table).
The chart provides a **By Week / By Day** granularity toggle, significance shading from
dark (`S5`, bottom) to light (`S1`, top), and color coding by result type using the
site’s existing `oklch` topic hue tokens.
Bars bucket each registered result by its **official publication or announcement date**
(`result.dated`, i.e., `published` or `established`), not by its website import date
(which belongs to the Changelog).

## Goals

- Give readers on **`news.html`** and in the homepage **`#news` preview** an immediate
  visual pulse of published research velocity and breakthroughs.
- Keep **`results.html`** focused solely on the detailed sortable/filterable results
  table without adding charts above it.
- Timestamp bars by **official result publication/announcement date** (`result.dated`
  parsed via `overview_sections.first_day`), distinguishing mathematical publication
  history (News) from repository import dates (Changelog).
- Plot the continuous modern research series (`>= 2026-01-01`, starting `2026-08-21`) on
  a uniform **By Week** (default, Monday-anchored) or **By Day** calendar axis without
  compressing 47 years of classical literature onto the same scale, while stating the
  earlier classical results (`1979–2018`) transparently in the chart subtitle.
- Encode **significance (`S5` -> `S1`)** monotonically from dark/saturated at the
  baseline (`S5` anchored on the x-axis) to pale/light at the top (`S1`), so the
  heaviest milestones form a readable dark bedrock.
- Encode **result type** with five perceptually distinct `oklch` hues drawn directly
  from the existing design system (`site.css` / `paper-design.md`):
  - **Optimality** (`optimality`, `restricted-optimality`, `uniqueness`): plum
    (`hue 310`)
  - **Formalization & audits** (`formalization`, `audit`): cobalt (`hue 250`)
  - **Lower bounds** (`lower-bound`, `case-exclusion`): terracotta (`hue 25`)
  - **Upper bounds** (`upper-bound`): emerald (`hue 145`)
  - **Exact sides & structure** (`exact-side`, `rigidity`, `correction`, `method-limit`,
    `simplification`): ochre (`hue 70`)
- Support interactive exploration: hover/focus breakdown tooltip per bar, clickable type
  legend pills to isolate or compare types (with dynamic re-stacking and y-axis
  rescaling), and full keyboard accessibility.
- Preserve zero-JS progressive enhancement and identical script/no-script geometry: both
  the Weekly and Daily charts are rendered server-side as semantic inline SVG aligned
  flush with the `.site-news` column.
- Conform strictly to every repository floor: `paper-design.md` first,
  `check_colour_tokens` (`oklch` custom properties only, light and dark themes),
  `check_no_embedded_js`, Biome, `tsc -p tsconfig.overview.json`, Ruff, BasedPyright,
  and homepage Chromium layout tests.

## Non-Goals

- Adding charts to `results.html` or introducing client-side charting libraries (D3,
  Chart.js, etc.).
- Counting unmerged or beyond-horizon GCS-only rows not present in
  `frontier/results.yaml` (tracked separately in `think-31o1`).
- Merging before visual approval of light, dark, desktop, and mobile renders on both
  `news.html` and the `index.html` News preview.

## Background

`news.html` and the homepage `#news` preview highlight recent mathematical milestones,
while `changelog.html` records website imports and engineering changes by merge date.
Putting the results-by-publication-date chart directly in News (and its homepage
preview) gives readers immediate visual context for the recent research surges while
keeping `results.html` focused on the full data table and `changelog.html` focused on
site import dates.

## Design

### Approach

1. **Server-side SVG renderer (`packing/devtools/activity_chart.py`)** reads
   `overview_data.Overview`, parses each result’s official date via
   `date.fromisoformat(overview_sections.first_day(result.dated[1]))`, separates the
   continuous modern series (`>= SERIES_START`, `2026-01-01`) from earlier classical
   literature results (`< SERIES_START`), builds both the continuous **Weekly** (ISO
   Monday buckets) and **Daily** (every calendar day) series, and emits two inline SVGs
   inside `<figure class="site-activity">` sized to match the `.site-news` column flush
   on both `news.html` and `index.html`.
2. **Stacking order:** Within every bar, segments stack strictly from `S5` at the bottom
   (baseline `y = plot_bottom`) up through `S4`, `S3`, `S2`, and `S1` at the top.
   Within each significance band, result types appear in fixed semantic order
   (`optimality`, `formalization`, `lower-bound`, `upper-bound`, `structure`) so both
   the significance gradient (dark bottom -> light top) and the type composition read
   consistently across all bars.
3. **Isolated stylesheet (`packing/devtools/overview/activity-chart.css`):** Dedicated
   page stylesheet loaded only by `news_page()` and `overview_page()`. Every bar fill
   uses one parametric `oklch(var(--activity-l) var(--activity-c) var(--activity-hue))`
   rule with theme-aware custom properties declared on `:root` and the dark theme
   selector, verified token-clean by `devtools.check_colour_tokens.stylesheet_findings`.
4. **Progressive enhancement (`packing/devtools/overview/activity-chart.js`):** Strict
   JSDoc-typed classic script (included in `tsconfig.overview.json`, checked by Biome
   and `tsc`) that wires:
   - **By Type / By Significance** toggle buttons (`.site-tabs.site-chooser-small`,
     default **By Type**), switching between five topic hues (`By Type`, with clickable
     type-filter pills + `S5 -> S1` ramp) and the unified significance ramp
     (`By Significance`, fusing each `S5..S1` tier into one solid band with clickable
     `S5`–`S1` filter pills).
   - **By Week / By Day** toggle buttons (`.site-tabs.site-chooser-small`, matching
     `news-filters.js`, default **By Week**), switching between the pre-rendered Weekly
     and Daily SVG panels and updating summary stats.
   - **Clickable legend chips** (single-click isolates, subsequent clicks toggle, `All`
     resets) that dynamically re-stack bars `S5 -> S1`, rescale the y-axis, and describe
     the exact active subset in the subtitle (e.g.,
     `46 Optimality results since Aug 2026` or
     `415 of 461 results (excluding Optimality)`).
   - **Hover / keyboard-focus tooltip** positioned beside the active bar column (never
     covering the bar or legend) showing bucket date range, total count, `S5..S1` chips,
     and per-type counts.

### Components

- `packing/devtools/templates/paper-design.md` — documents the Results Activity Chart
  placement (`news.html` and homepage `#news`), publication-date axis, color scale, and
  stacking order.
- `packing/devtools/activity_chart.py` — pure data aggregation (`publication_day`,
  `partition_by_era`, `bucket_results`, `render_activity_chart`) and server-rendered
  SVG/HTML markup.
- `packing/devtools/overview/activity-chart.css` — dedicated stylesheet for layout,
  square-corner editorial framing matching `.site-news-day`, toggle bar, legend,
  significance swatch ramp, tooltip, and `oklch` segment fills (light & dark).
- `packing/devtools/overview/activity-chart.js` — accessible toggle, type filter, and
  hover/focus tooltip controller.
- `packing/devtools/templates/news-article.md`,
  `packing/devtools/templates/overview-article.md`, &
  `packing/devtools/render_overview.py` — injects `{{ACTIVITY_CHART}}`,
  `ACTIVITY_CHART_CSS`, and `ACTIVITY_CHART_SCRIPT` on `news.html` and `index.html`
  (removing all activity chart markup/scripts/CSS from `results.html` and
  `results.css`).
- `packing/tests/test_news_highlights.py` — unit tests for official publication-date
  bucketing, modern/classical era partitioning, stacking order (`S5` lowest `y`,
  monotonic upward to `S1`), compact daily JSON payload, zero-gap calendar axis, type
  mapping coverage across all `results.yaml` kinds, token-clean CSS verification, HTML
  byte budget (`news.html < 700 KB`), and page placement contract.

## Implementation Plan

### Phase 1: Design, Renderer, Controls, and Visual Verification

- [x] Document the chart tokens and visual grammar in `paper-design.md`.
- [x] Implement initial `packing/devtools/activity_chart.py`, CSS tokens, and
  `activity-chart.js`.
- [ ] Revise placement to `news.html` and homepage `#news` preview (remove from
  `results.html` and move CSS to `activity-chart.css`).
- [ ] Switch bucketing from `landed_day` to official publication/announcement date
  (`result.dated`) with continuous modern axis (`>= 2026-01-01`) and transparent
  classical count note.
- [ ] Update `packing/tests/test_activity_chart.py` and verify Ruff, BasedPyright,
  Biome, `tsc`, `check_colour_tokens`, `check_no_embedded_js`, homepage News/Changelog
  Playwright contract, and Chrome headless renders of `news.html` and `index.html`
  (light, dark, weekly, daily, tooltip, mobile).

## Testing Strategy

- Unit tests verifying every `kind` in `results.yaml` maps to one of the 5 type groups,
  `len(plotted) + len(earlier) == len(overview.results)`, official `result.dated` dates
  are used (not `landed_day`), `S5` segments sit strictly below `S4`..`S1` in SVG
  coordinates, continuous calendar axes contain no missing weeks/days,
  `activity-chart.css` passes `check_colour_tokens.stylesheet_findings`, and the chart
  renders on `news.html` and `index.html` but not `results.html`.
- Repo quality floor checks: `ruff`, `basedpyright`, `check_colour_tokens`,
  `check_no_embedded_js`, `biome`, `tsc -p tsconfig.overview.json`.
- Existing Playwright homepage contract:
  `tests/test_site_homepage.py -k "test_news_and_the_changelog or test_every_line_of_the_log"`.
- Headless Chromium visual verification on full rendered `news.html` and `index.html` at
  `1280px` (light weekly, light daily, light hover tooltip, dark weekly) and `390px`
  mobile.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
