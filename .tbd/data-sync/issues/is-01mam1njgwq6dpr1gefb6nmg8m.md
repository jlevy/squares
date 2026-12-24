---
type: is
id: is-01mam1njgwq6dpr1gefb6nmg8m
title: Correct waste and covering statements and Figure 1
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
created_at: 2026-12-24T12:50:57.691Z
updated_at: 2026-12-24T18:24:12.358Z
started_at: 2026-12-24T16:41:45.966Z
closed_at: 2026-12-24T18:24:12.358Z
close_reason: "Remediated W(x) domains, Theta definition, A-008/A-013/G-021/Q-001/Q-002/Q-007/Q-008 qualifiers, and schematic Figure 1 half-integer samples across Layers 1-4 (258695df48, 783c87c8f4, 7f6a750618, a272395159); locked in test_math_correctness_review_invariants and verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Fix Q-008 (pointwise C(x)=Theta(W(x)) fails at x=k+k^-2), Q-001 and both tutorial summaries (Roth–Vaughan and Bian domains and proof-method attribution), Q-007 (Bui's little-o obstruction for trapezoid waste), and Q-002 (strictly positive c in Challenges 2 and 3). Label Figure 1 and the related text as schematic and half-integer samples as attaining the worst-case order. Retain the separate covering O(x^(3/5)) question. Use the source formulas and counterexamples in the Wasted Space and Covering section of think-10om.
