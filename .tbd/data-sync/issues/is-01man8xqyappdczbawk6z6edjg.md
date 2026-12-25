---
type: is
id: is-01man8xqyappdczbawk6z6edjg
title: "PR #1338 E9 (L2,L3): Tests do not protect page math against mutations; compute/export leader table from deficiency_family.py and add golden/cross-check tests"
kind: bug
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-review-e-1339
labels: []
dependencies: []
parent_id: is-01man8xg1d64c7tpb5c54hmvr3
hold: null
hold_until: null
review: null
created_at: 2026-12-25T00:16:59.849Z
updated_at: 2026-12-25T12:23:54.787Z
started_at: 2026-12-25T00:17:00.616Z
closed_at: 2026-12-25T12:23:54.787Z
close_reason: "Addressed in Stack #1339 (L2 `722b2dd3f1`, L3 `85177770f4`; CI 5/5 CLEAN at 67a16138bd): Fixed. Added `HOSONO_TAIL`, `leader_summary()`, and `--summary` to `deficiency_family.py`; exposed `figure3_series()` and `figure4_series()` in `render_asymptotics.py`; added mutation-killing golden Figure 3/4, `leader_summary()` parity, derived-rung parity, and `validate_schemas` negative-control tests."
resolution: null
duplicate_of: null
---
Review E finding E9 (L2,L3) from https://github.com/jlevy/squares/pull/1338#pullrequestreview-6502002167. Tests do not protect page math against mutations; compute/export leader table from deficiency_family.py and add golden/cross-check tests
