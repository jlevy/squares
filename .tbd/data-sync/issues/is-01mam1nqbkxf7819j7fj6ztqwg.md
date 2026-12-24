---
type: is
id: is-01mam1nqbkxf7819j7fj6ztqwg
title: "Record the independently checked Erdős #106 witness"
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
created_at: 2026-12-24T12:51:02.642Z
updated_at: 2026-12-24T18:24:22.625Z
started_at: 2026-12-24T16:41:49.268Z
closed_at: 2026-12-24T18:24:22.625Z
close_reason: "Remediated Q-025 and A-027 (plus tutorials) with the exact rational Erdős #106 check (Sprite143/erdos-106-counterexample construct.py, 68 vertices, 136 pairs, sum 2190452873/547596200, border propagation k >= 4, plateau open, kept distinct from register rungs) across Layers 2-4 (783c87c8f4, 7f6a750618, a272395159); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Update Q-025 and its rendered copy with the first-hand exact geometry check from think-10om and cite the primary rational construction. The check tests 68 vertices and all 136 pair separations and obtains total side length 4+68073/547596200. Record what was checked and the elementary border propagation argument for k>=4, while keeping the plateau question open. Preserve the distinction between evidence checked in this review and any assigned register rung.
