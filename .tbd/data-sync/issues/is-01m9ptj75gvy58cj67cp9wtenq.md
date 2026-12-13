---
type: is
id: is-01m9ptj75gvy58cj67cp9wtenq
title: "Validate #1224 at 217: r1185 whole-board replay (about 1.3 CPU-h, 8 levels)"
kind: task
status: closed
priority: 2
version: 3
delegate: lane-w1-val1224
labels: []
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
review: null
created_at: 2026-12-13T04:28:49.200Z
updated_at: 2026-12-13T15:15:11.651Z
started_at: 2026-12-13T14:08:32.019Z
closed_at: 2026-12-13T15:15:11.651Z
close_reason: "Settled in PR #1240 (152f9713e3): n=217 whole-board r1185 decided (784/784 cells, 2,236.6s CPU, bit-identical cross-architecture match against archive, 0 cover gaps, K1-K3 refused)."
resolution: null
duplicate_of: null
---
Held by the intake pass of 2026-12-13: the source states 4,712.6 CPU-s, above the minutes cap for a pass with no owner-set compute cap. Run this repository's V-de-winter-1185-review-slit-bnb on the 217 field file with --lowest 40 at 8 levels, after the stage 4 review of think-n0x7 settles PROOF.md's rounding argument for coordinates up to 15 (the r1185 allowance was written for coordinates up to 14). Records #1224.
