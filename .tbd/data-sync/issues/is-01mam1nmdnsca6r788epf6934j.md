---
type: is
id: is-01mam1nmdnsca6r788epf6934j
title: Require verified witnesses when the deficiency staircase labels an exact value
kind: bug
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-remediate-1339
labels:
  - review
dependencies: []
parent_id: is-01mam1m6918gybpavj6t2q00x9
hold: null
hold_until: null
review: null
created_at: 2026-12-24T12:50:59.636Z
updated_at: 2026-12-24T18:24:14.978Z
started_at: 2026-12-24T16:41:47.433Z
closed_at: 2026-12-24T18:24:14.978Z
close_reason: "Split compute_cstar_staircase into strictly verified_upper_bound-gated verified_le (decides exact) vs combined packing_le in render_asymptotics.py and locked with the n = 43 reported_upper_bound = 6.99999999999999 negative control in test_asymptotics_page.py on Layer 3 (7f6a750618); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Separate the exact flag's verified ceiling from the combined reported/verified best-packing ceiling in compute_cstar_staircase and its consumers. Add the reported-only n=43 control from think-10om: setting reported s(43) upper to 6.99999999999999 can narrow the best-packing interval but must leave the verified c*(7) interval at 5..7. Preserve the exact verified rows k=2,3,5 and grid fallback. Run the targeted renderer tests.
