# Feature: Results Activity Stacked Bar Chart

**Date:** 2026-12-23 (last updated 2026-12-23)

**Author:** Joshua Levy (with agent assistance)

**Status:** Draft (Visual Review Pending)

## Overview

Add an editorial, server-rendered stacked bar chart of registered SquareMath results
over time on `results.html`, with a **By Week / By Day** granularity toggle,
significance shading from dark (`S5`, bottom) to light (`S1`, top), and color coding by
result type using the site’s existing `oklch` topic hue tokens.

## Goals

- Give readers an immediate visual pulse of project velocity and breakthroughs across
  the full archive (`468` registered results spanning 2026-09-01 through the latest
  landed day).
- Support toggling cleanly between **Weekly** (default, continuous Monday-anchored
  weeks) and **Daily** (continuous calendar days, showing quiet stretches honestly)
  without layout shift.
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
  legend pills to isolate or compare types, and full keyboard accessibility.
- Preserve zero-JS progressive enhancement: both the Weekly and Daily charts are
  rendered server-side as semantic inline SVG so the initial view paints immediately
  with zero script dependency.
- Conform strictly to every repository floor: `paper-design.md` first,
  `check_colour_tokens` (`oklch` custom properties only, light and dark themes),
  `check_no_embedded_js`, Biome, `tsc -p tsconfig.overview.json`, Ruff, and
  BasedPyright.

## Non-Goals

- Modifying `index.html` layout or adding client-side charting libraries (D3, Chart.js,
  etc.).
- Counting unmerged or beyond-horizon GCS-only rows not present in
  `frontier/results.yaml` (tracked separately in `think-31o1`).
- Merging before visual approval of light, dark, desktop, and mobile renders.

## Background

`results.html` lists all 468 registered results in a sortable, filterable table, and
`changelog.html` lists each day’s entries in disclosures.
Neither gives an at-a-glance picture of how activity waves (such as the December
optimality & formalization surges) compare across weeks or days, nor how `S5`/`S4`
breakthroughs relate to `S3`/`S2`/`S1` volume by result type.

## Design

### Approach

1. **Server-side SVG renderer (`packing/devtools/activity_chart.py`)** reads
   `overview_data.Overview` (`landed_day(result)` for each registered result), builds
   both the continuous **Weekly** (ISO Monday buckets) and **Daily** (every calendar day
   from first to last landed date) series, and emits two clean inline SVGs inside a
   single `<figure class="site-activity">` block directly above the results table on
   `results.html`.
2. **Stacking order:** Within every bar, segments stack strictly from `S5` at the bottom
   (baseline `y = plot_bottom`) up through `S4`, `S3`, `S2`, and `S1` at the top.
   Within each significance band, result types appear in fixed semantic order
   (`optimality`, `formalization`, `lower-bound`, `upper-bound`, `structure`) so both
   the significance gradient (dark bottom -> light top) and the type composition read
   consistently across all bars.
3. **Color tokens (`packing/devtools/templates/site.css` &
   `packing/devtools/overview/results.css`):** Every bar fill uses one parametric
   `oklch(L(s) C(s) var(--activity-hue))` rule with theme-aware custom properties
   declared on `:root` and the dark theme selector, passing
   `devtools.check_colour_tokens` with zero hardcoded colors.
4. **Progressive enhancement (`packing/devtools/overview/activity-chart.js`):** Strict
   JSDoc-typed classic script (included in `tsconfig.overview.json`, checked by Biome
   and `tsc`) that wires:
   - **By Week / By Day** toggle buttons (`.site-tabs.site-chooser-small`, matching
     `news-filters.js`), switching between the pre-rendered Weekly and Daily SVG panels
     and updating summary stats.
   - **Clickable type legend chips** (multi-toggle or single-type isolate) that re-stack
     or highlight active types smoothly and keep the `S5 -> S1` luminance swatch ramp
     visible.
   - **Hover / keyboard-focus tooltip** displaying the bucket date range, total count,
     per-significance breakdown (`S5..S1`), and per-type breakdown.

### Components

- `packing/devtools/templates/paper-design.md` — documents the Results Activity Chart
  color scale, stacking order, and controls.
- `packing/devtools/activity_chart.py` — pure data aggregation (`bucket_results`,
  `render_activity_chart`) and server-rendered SVG/HTML markup.
- `packing/devtools/overview/results.css` — layout, responsive figure framing, toggle
  bar, legend, significance swatch ramp, tooltip, and `oklch` segment fills (light &
  dark).
- `packing/devtools/overview/activity-chart.js` — accessible toggle, type filter, and
  hover/focus tooltip controller.
- `packing/devtools/templates/all-results-article.md` &
  `packing/devtools/render_overview.py` — injects `{{ACTIVITY_CHART}}` and
  `ACTIVITY_CHART_SCRIPT` on `results.html`.
- `packing/tests/test_activity_chart.py` — unit tests for bucketing, stacking order
  (`S5` lowest `y`, monotonic upward to `S1`), zero-gap calendar axis, type mapping
  coverage across all `results.yaml` kinds, and rendered SVG contract.

## Implementation Plan

### Phase 1: Design, Renderer, Controls, and Visual Verification

- [ ] Document the chart tokens and visual grammar in `paper-design.md`.
- [ ] Implement `packing/devtools/activity_chart.py` and `results.css` `oklch` tokens
  (light + dark).
- [ ] Implement `packing/devtools/overview/activity-chart.js` (By Week / By Day toggle,
  type legend filter, accessible tooltip).
- [ ] Wire into `results.html` (`all-results-article.md`, `render_overview.py`).
- [ ] Add `packing/tests/test_activity_chart.py` and verify Ruff, BasedPyright, Biome,
  `tsc`, `check_colour_tokens`, `check_no_embedded_js`, and Chrome headless renders
  (light, dark, weekly, daily, tooltip, mobile).

## Testing Strategy

- Unit tests verifying every `kind` in `results.yaml` maps to one of the 5 type groups,
  exact sum of bar heights equals `len(overview.results)` in both Weekly and Daily
  views, `S5` segments sit strictly below `S4`..`S1` in SVG coordinates, and continuous
  calendar axes contain no missing weeks/days.
- Repo quality floor checks: `ruff`, `basedpyright`, `check_colour_tokens`,
  `check_no_embedded_js`, `biome`, `tsc -p tsconfig.overview.json`.
- Headless Chromium visual verification on the full rendered `results.html` at `1280px`
  (light weekly, light daily, light hover tooltip, dark weekly) and `390px` mobile.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
