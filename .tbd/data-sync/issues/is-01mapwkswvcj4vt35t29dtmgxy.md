---
type: is
id: is-01mapwkswvcj4vt35t29dtmgxy
title: "PR #1445 D2: a T-018 data change fails the control at a writer assertion"
kind: bug
status: closed
priority: 2
version: 3
delegate: addr-1445-r3
labels: []
dependencies: []
parent_id: is-01mapwkrawj56cg70za2ctfhjn
hold: null
hold_until: null
created_at: 2026-12-25T15:20:20.123Z
updated_at: 2026-12-25T16:15:27.876Z
started_at: 2026-12-25T15:20:22.242Z
closed_at: 2026-12-25T16:15:27.875Z
close_reason: "Fixed in 96a2f41c7d; mutations proved data and writer failures read differently. Reply: https://github.com/jlevy/squares/pull/1445#issuecomment-8070847171"
resolution: null
duplicate_of: null
---
Low (suggestion). packing/tests/test_site_math_faces.py:82 and :318; check T-018's precondition in one_bound with messages; message each control check; update docstring. PR #1445, review D: https://github.com/jlevy/squares/pull/1445#pullrequestreview-6508662947
