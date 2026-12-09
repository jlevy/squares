---
type: is
id: is-01m9c64ygrp3dyj16h4gtd74fm
title: "Phase 4: Add per-page max-n configuration and interactive Range (1-324 | 1-1024) toggle across homepage, atlas, frontier, and workbench"
kind: task
status: open
priority: 1
version: 2
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels: []
dependencies:
  - type: blocks
    target: is-01m9c66z9hspzwe5y16xt2yvmf
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
created_at: 2026-12-09T01:19:38.519Z
updated_at: 2026-12-09T01:20:44.847Z
---
Add a single build-time per-page horizon config (default max-n and available max-n for index.html, atlas.html, frontier.html, workbench/) plus a Range (1-324 | 1-1024) tablist (?max-n=324 / ?max-n=1024) in .site-atlas-controls, embed.js pre-paint bootstrap, and templates. Preserve exact 1..324 behavior, pacing, and HTML page budgets (< HARD_HTML_LIMIT) whenever 324 is selected or default.
