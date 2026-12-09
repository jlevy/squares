---
type: is
id: is-01m9c64ygrp3dyj16h4gtd74fm
title: "Phase 4: Add per-page max-n configuration and interactive Range (1-324 | 1-1024) toggle across homepage, atlas, frontier, and workbench"
kind: task
status: open
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane9-horizons-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c66z9hspzwe5y16xt2yvmf
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
created_at: 2026-12-09T01:19:38.519Z
updated_at: 2026-12-09T03:27:16.999Z
started_at: 2026-12-09T02:53:35.828Z
---
Add a single build-time per-page horizon config (default max-n and available max-n for index.html, atlas.html, frontier.html, workbench/) plus a Range (1-324 | 1-1024) tablist (?max-n=324 / ?max-n=1024) in .site-atlas-controls, embed.js pre-paint bootstrap, and templates. Preserve exact 1..324 behavior, pacing, and HTML page budgets (< HARD_HTML_LIMIT) whenever 324 is selected or default.

## Notes

Foundation implemented and committed in 75d9c17e9b (site_horizons.py PAGE_HORIZONS, atlas_range_tabs, embed.js ?max-n= pre-paint bootstrap, atlas-view.js maxNOf/searchForMaxN + Range tab wiring, atlas-grid.js progressive SiteAtlasCanvas mount, atlas-canvas script family registration; 495 pytest + 78 Chromium + full browser floor passing). Remaining work: apply final per-page defaults once owner resolves think-vm2u and wire frontier.html/workbench/ range controls after Phase 3 widens the corpus.
