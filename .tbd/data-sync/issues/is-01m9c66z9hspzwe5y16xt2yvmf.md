---
type: is
id: is-01m9c66z9hspzwe5y16xt2yvmf
title: "Phase 4: Scale frontier.html, parallelize cases/1..1024.html rendering, and benchmark headless Chromium performance at n = 324 and 1024"
kind: task
status: in_progress
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane12-site-wiring-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c68g380yrk6t98zdbdmpkx
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
created_at: 2026-12-09T01:20:44.847Z
updated_at: 2026-12-09T21:39:54.785Z
started_at: 2026-12-09T21:39:54.783Z
---
Keep frontier.html below HARD_HTML_LIMIT (2 MB) by retaining 1..324 static rows and dynamically loading frontier-cases-325-1024.json; parallelize render_case_pages.py and render_frontier_page.drawing_files() so pages.yml overview stays inside its 180s wall budget; run Playwright Chromium checks verifying CLS <= 0.1, LCP <= 4000ms, longestTaskMs <= 300ms, blockingMs <= 600ms, smooth 60fps scroll-follow/FLIP animations, and bounded GPU memory at both max-n=324 and max-n=1024.
