---
type: is
id: is-01mam1nnd27qnq6758afkmjtxn
title: Correct near-integer side-length formulas, domains, and n2 evidence
kind: bug
status: closed
priority: 2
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
created_at: 2026-12-24T12:51:00.641Z
updated_at: 2026-12-24T18:24:21.542Z
started_at: 2026-12-24T16:41:48.531Z
closed_at: 2026-12-24T18:24:21.542Z
close_reason: "Remediated A-030 (exact T-083 radical, strict area comparison, T-180/T-395), A-028/Q-016 (Couzo #763 n = 1765 -> n_2 <= 42 outside horizon vs published 43 T-494, plus Daniel pending b55995f clean-band note), and A-032 (small-epsilon guard & separate 8be3389 vs 6e51f3b4 revisions) across Layers 2-4 (783c87c8f4, 7f6a750618, a272395159); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Give the exact T-083 radical in A-030 and correct the strict comparison with the true area bound. Present it as a simple universal floor and acknowledge stronger T-180/T-395 bounds where applicable. Define Theta using two-sided constant factors in the basic tutorial. Update Q-016, A-028, the card, and surveys/tutorials to distinguish the checked Couzo n=1765 witness (n2<=42, outside the registration horizon) from Kearney–Shiu's published 43. Correct A-032's small-epsilon guard and separate the earlier conditional Lean upper from the later unconditional pin. Qualify A-028's explicit-bound standing in light of the pending Daniel improvement. See think-10om for exact lines, pins, and replay.
