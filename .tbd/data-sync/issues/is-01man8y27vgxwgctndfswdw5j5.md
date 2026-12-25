---
type: is
id: is-01man8y27vgxwgctndfswdw5j5
title: "PR #1338 E19 (L2): Q-019 turns coefficient kappa into exponent O(k^kappa) instead of waste ~ kappa*k with kappa<1 (open-questions.yaml:410)"
kind: bug
status: closed
priority: 2
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-review-e-1339
labels: []
dependencies: []
parent_id: is-01man8xg1d64c7tpb5c54hmvr3
hold: null
hold_until: null
review: null
created_at: 2026-12-25T00:17:10.394Z
updated_at: 2026-12-25T12:23:58.503Z
started_at: 2026-12-25T00:17:11.180Z
closed_at: 2026-12-25T12:23:58.503Z
close_reason: "Addressed in Stack #1339 (L2 `722b2dd3f1`, L3 `85177770f4`; CI 5/5 CLEAN at 67a16138bd): Fixed. Corrected `Q-019` to waste coefficient $\\kappa < 1$ in $\\text{waste} \\approx \\kappa k$ rather than exponent $O(k^\\kappa)$."
resolution: null
duplicate_of: null
---
Review E finding E19 (L2) from https://github.com/jlevy/squares/pull/1338#pullrequestreview-6502002167. Q-019 turns coefficient kappa into exponent O(k^kappa) instead of waste ~ kappa*k with kappa<1 (open-questions.yaml:410)
