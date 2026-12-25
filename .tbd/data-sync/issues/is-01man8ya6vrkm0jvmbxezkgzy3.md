---
type: is
id: is-01man8ya6vrkm0jvmbxezkgzy3
title: "PR #1338 E27 (L2,L3): Compact table cells in _TABLE_FORMULA_OVERRIDES duplicate registers by hand; move compact form into YAML rows validated by schema"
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
created_at: 2026-12-25T00:17:18.554Z
updated_at: 2026-12-25T12:24:01.600Z
started_at: 2026-12-25T00:17:19.515Z
closed_at: 2026-12-25T12:24:01.600Z
close_reason: "Addressed in Stack #1339 (L2 `722b2dd3f1`, L3 `85177770f4`; CI 5/5 CLEAN at 67a16138bd): Fixed. Moved all four override tables (`_TABLE_FORMULA_OVERRIDES`, `_POPOVER_DISPLAY_OVERRIDES`, `_POPOVER_BOUND_TITLES`, `_POPOVER_PROSE_OVERRIDES`) into validated YAML fields (`table_bound`, `display_equation`, `short_title`, `popover_prose`) and asserted none remain in `render_asymptotics.py`."
resolution: null
duplicate_of: null
---
Review E finding E27 (L2,L3) from https://github.com/jlevy/squares/pull/1338#pullrequestreview-6502002167. Compact table cells in _TABLE_FORMULA_OVERRIDES duplicate registers by hand; move compact form into YAML rows validated by schema
