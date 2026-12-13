---
type: is
id: is-01m9q3avjm2txfq9wy9bbytz4s
title: "Validate #1228: clean-room r1185 decision of the thirteen finite measures (42, 50, 51, 65, 66, 74, 83, 84, 85, 93, 104, 105, 127)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-w1-val1228
labels: []
dependencies:
  - type: blocks
    target: is-01m9pr6xycrcv5aybrn8tzmdrc
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
review: null
created_at: 2026-12-13T07:02:05.140Z
updated_at: 2026-12-13T15:07:57.622Z
started_at: 2026-12-13T14:08:32.802Z
closed_at: 2026-12-13T15:07:57.622Z
close_reason: "Settled in PR #1239 (b8b2816887): all 13 remaining finite measures of #1228 (3,532/3,532 cells) independently decided on frozen r1185 in 0.83 CPU-h, 4/4 negative controls refuted."
resolution: null
duplicate_of: null
---
Held by the stage 4 review of #1228 (docs/project/reviews/review-2026-12-13-karakus-1228-half-integer.md): 37 and 67 were decided by the clean-room r1185 checker; the other thirteen measures were replayed with the source's checker only. Run r1185_decide.py of packet karakus-1228-review-2026-12-13 on each through r1228_r1185_adapt.py (--pad (L - F)/2 at 42, 65, 83 and 105), two workers. Estimated 1 to 5 CPU-hours, about 3 central; subset 42 then 127. Done when every cell of each is DECIDED or a refusal is reported. Records #1228; import bead think-rm6v.
