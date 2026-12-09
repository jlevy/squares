---
type: is
id: is-01m9c5sr0dcsjyd5xmaf544jkx
title: "Phase 1: Widen 3-digit schemas, add numeric n-NNN/n-NNNN sorting, and decouple LEGACY_WALK_HORIZON = 324"
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane2-schemas-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c61gq7day5dnedgt65myvc
  - type: blocks
    target: is-01m9c65naqp7py56jn4skmemzz
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:13:31.404Z
updated_at: 2026-12-09T02:18:03.989Z
started_at: 2026-12-09T01:24:25.009Z
closed_at: 2026-12-09T02:18:03.989Z
close_reason: Widened 7 schemas to [0-9]{3,}, added sorted_case_paths/case_number_from_path across 23 modules, and decoupled LEGACY_WALK_HORIZON = 324 from KNOWN_BEST_CORPUS (commit afc9d1ce08). 30/30 new contract tests in test_n1000_scaling_contracts.py pass.
resolution: null
duplicate_of: null
---
Fix n >= 1000 filename and horizon blockers before widening KNOWN_BEST_CORPUS: (1) update 6 schemas from n-[0-9]{3} to n-[0-9]{3,} and lift maximum/maxItems 324 caps; (2) add sqpack.known_best.case_number_from_path and sorted_case_paths and replace all lexicographic glob('n-*') sorts and 3-digit globs; (3) separate LEGACY_WALK_HORIZON = 324 for the 30 frozen beyond_horizon_replay releases and 7 frozen walks from live KNOWN_BEST_CORPUS; (4) derive COUNTS/MAX_N from KNOWN_BEST_CORPUS in flip_regularization, census_drawing_regularity, audit_ds7_lower_bounds, check_karakus_strip_measure.
