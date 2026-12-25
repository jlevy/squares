---
type: is
id: is-01maq4g8ca33gr2f9szjmazzd3
title: "PR #1451 A6: #1357's posted final reply still lists resolving licence terms (F4), and no follow-up is scheduled"
kind: bug
status: closed
priority: 3
version: 3
delegate: addr-a-1451
labels:
  - result-import
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
hold: null
hold_until: null
created_at: 2026-12-25T17:38:12.490Z
updated_at: 2026-12-25T17:55:17.858Z
started_at: 2026-12-25T17:38:40.118Z
closed_at: 2026-12-25T17:55:17.858Z
close_reason: "fixed in 808ba2525d (PR 1451): #1357's notes say the final reply's 'resolving licence terms (F4)' step is retired by PR 1451, so a follow-up is posted after it merges (stage 7, the coordinator's), and why check_requests lists none due; the day-granularity gap is noted on think-k64d and think-piw4."
resolution: null
duplicate_of: null
---
Review A of PR 1451, https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639, severity Low. packing/campaign/result-requests.yaml:52810 and the #1357 note at :53016-53051. Fix: a dated note in #1357's entry that a follow-up posts after the PR merges (stage 7); note the day-granularity gap of replies_due on think-k64d.
