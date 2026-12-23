---
type: is
id: is-01mahktk5sr1hqs946d1v8cqn8
title: Default Finite Frontier (frontier.html) to n=1..1024 horizon and hydrate preview
kind: task
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-asymptotics-rename-1024
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
review: null
created_at: 2026-12-23T14:10:33.272Z
updated_at: 2026-12-23T15:22:46.822Z
started_at: 2026-12-23T14:10:36.260Z
closed_at: 2026-12-23T15:22:46.822Z
close_reason: Switched PAGE_HORIZONS['frontier'].default_max_n from 324 to 1024 (clamping to 324 when extended data is absent), added horizon-aware scope prose, updated horizon/n1024 tests (Layer 3 d8b5fdc542), and hydrated+verified all 1,024 rows in live local preview.
resolution: null
duplicate_of: null
---
Switch PAGE_HORIZONS['frontier'].default_max_n from 324 to 1024 (EXTENDED_HORIZON_MAX_N) in packing/devtools/site_horizons.py (matching homepage and Visual Atlas while clamping cleanly to 324 when extended data is absent), update horizon/frontier tests and prose, and hydrate 325..1024 data in the local preview so frontier.html displays all 1,024 values by default.
