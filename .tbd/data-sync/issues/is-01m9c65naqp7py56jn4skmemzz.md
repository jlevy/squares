---
type: is
id: is-01m9c65naqp7py56jn4skmemzz
title: "Phase 3: Generate frontier/n-325..1024.md, update evidence.yaml, migrate historical 325..1024 BH claims, and widen KNOWN_BEST_CORPUS to 1024"
kind: task
status: in_progress
priority: 1
version: 6
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane13-cases-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c66kbdzywfjnx3v0132yg1
  - type: blocks
    target: is-01m9c66z9hspzwe5y16xt2yvmf
  - type: blocks
    target: is-01m9c67brexxg83q7a4j6bys2b
  - type: blocks
    target: is-01m9c68501jg2jb85nk16b8p2x
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
created_at: 2026-12-09T01:20:01.876Z
updated_at: 2026-12-09T22:14:14.797Z
started_at: 2026-12-09T22:14:14.795Z
---
Extend generate_frontier_case.py beyond source-availability-101-324.json; generate typed SquarePackingCase/v2 records for n = 325..1024; widen evidence.yaml scopes (keeping E-kingbird-grid-completeness bounded at 324 and adding scoped 325..1024 baseline evidence); migrate/archive the 2,061 historical 325..1024 beyond_horizon_claims cleanly so frozen walks stay green; widen KNOWN_BEST_CORPUS and case_corpus.n_max to 1024 while keeping CALIBRATION_CORPUS at 100 and KNOWN_BEST_COMPOSITES at (1..100, 1..324).
