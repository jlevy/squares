---
type: is
id: is-01mam1np3tckndt42xrr40wzw8
title: Restore hypotheses in general-theorem cards and correct structural claims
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
created_at: 2026-12-24T12:51:01.368Z
updated_at: 2026-12-24T18:24:16.071Z
started_at: 2026-12-24T16:41:48.165Z
closed_at: 2026-12-24T18:24:16.071Z
close_reason: "Remediated G-004, G-006, G-009 (+ T-517), G-011, G-013, G-014 (s(17) minimal-polynomial splitting field), G-017, G-020, G-023/Q-027 (Wegner 64-rectangle gap-2 vs family -> 5/2), and G-024 (both sides strictly smaller) across Layers 1-4 (258695df48, 783c87c8f4, 7f6a750618, a272395159); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Audit formula overrides against the registers. Fix G-004's antecedent, G-006's nonsquare restriction, G-011's parameter range, G-013's finite set of local-minimum side values and its proof rationale, G-017's genericity, G-020's fixed separating-axis requirement, G-024's strictly smaller rectangle sides, and Q-020's restriction to noninteger optima. Restore the integer-dimension and squeezing conditions for G-009. Name the minimal polynomial's splitting field in G-014. Distinguish the gap-2 64-rectangle example from the family tending to 5/2 in G-023, Q-027, and the rendered formula. See the explicit counterexamples, sources, and suggested fixes in think-10om.
