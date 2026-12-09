---
type: is
id: is-01m9c5t4reg9krkhdp2c93j8p9
title: "Phase 1: Fix frontend and workbench scaling bugs (widest row, CSS ref borders, lazy decode, double-parse)"
kind: task
status: closed
priority: 1
version: 6
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane3-frontend-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c63bpk7p793wyrghvyprsg
  - type: blocks
    target: is-01m9c64ygrp3dyj16h4gtd74fm
  - type: blocks
    target: is-01m9c67brexxg83q7a4j6bys2b
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:13:44.455Z
updated_at: 2026-12-09T02:18:04.571Z
started_at: 2026-12-09T01:24:40.753Z
closed_at: 2026-12-09T02:18:04.571Z
close_reason: Implemented dynamic --site-atlas-widest and data-atlas-max-n, dynamic forward.js ceiling, 44.9% smaller reference SVGs, viewport-bounded atlas-grid.js decode queue (95.2% fewer initial decodes at n=1024), zero-stringify corpus handoff in published.ts, and zero steady-state allocations/DOM writes in application.js (commit afc9d1ce08). Browser floor and 80 Chromium tests green.
resolution: null
duplicate_of: null
---
Zero-regression frontend and workbench performance unblockers: (1) replace hardcoded --site-atlas-widest: 35 in site.css:2643 with dynamic --site-atlas-widest emitted by overview_sections._atlas_rows(); (2) read data-atlas-max-n in forward.js:193 instead of <= 324; (3) replace repeated inline <svg class='site-atlas-reference'> with pure CSS borders; (4) replace eager all-row prepareRow() decode storm in atlas-grid.js with viewport IntersectionObserver; (5) remove double JSON stringify/parse in packages/workbench/src/published.ts and per-frame new Map + syncStageAccessibility churn in src/application.js.
