---
type: is
id: is-01m9c5ytrwzxhhtv3ewhvfehkx
title: Decide per-page default max-n (324 vs 1024) and descriptive census / escape-screen horizon above 324
kind: task
status: open
priority: 2
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels:
  - decision
dependencies:
  - type: blocks
    target: is-01m9c64ygrp3dyj16h4gtd74fm
  - type: blocks
    target: is-01m9c68501jg2jb85nk16b8p2x
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
created_at: 2026-12-09T01:16:18.074Z
updated_at: 2026-12-09T01:21:23.455Z
---
Questions (Open Questions 4 & 5 in plan-2026-12-08-expand-coverage-to-1024.md): (1) Default max-n per page once Phase 4 Canvas rendering ships? Recommended: index.html defaults to 324 with 1-click 1-1024 toggle (keeps homepage scroll runway concise), atlas.html defaults to 1024 with 1-324 toggle, frontier.html defaults to 324 with 1-1024 toggle, workbench defaults to 324 with on-demand shard streaming to 1024. (2) Pin classify_known_best_families and census_atlas_contact_shades at 1..324 (mirroring D4's 1..100 calibration pin) and run incremental/sharded translation-escape screening on changed counts above 324, or run full deep-gate sweeps over all 1,024? Accountable decider: owner (Joshua Levy).
