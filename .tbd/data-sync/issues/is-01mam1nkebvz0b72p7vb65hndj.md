---
type: is
id: is-01mam1nkebvz0b72p7vb65hndj
title: Correct deficiency endpoint identities and visible Ryu bounds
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
created_at: 2026-12-24T12:50:58.634Z
updated_at: 2026-12-24T18:24:13.465Z
started_at: 2026-12-24T16:41:46.692Z
closed_at: 2026-12-24T18:24:13.465Z
close_reason: "Remediated k >= 2 three-term identity and closed-set-disjoint M(k) in A-014/Q-012/CStarUnitSteps, Ryu A-011/Q-010 (floor(0.06285 k^{1/3}), review-checked k >= 10^24 vs preprint liminf), Ryu A-023 tiers (A5 3.4e26), and plain-text \\Rightarrow conversion in render_contributors.py across Layers 1-5 (258695df48, 783c87c8f4, 7f6a750618, a272395159, 68a61727f8); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Fix Q-012 and its renderer summary at k=1, where c*(1)=0 and c*(2)=2. Ask the remaining question for k>=2 and explain the linked Lean proposition's guard. Define Ryu's closed-set-disjoint M(k) and restrict the three-term identity to k>=2 in the article and plan. Give the exact floor and k>=10^24 threshold for the effective Ryu lower bound in the card, article, and Q-010. Label the finite cutoff as checked in the project review and distinguish the preprint liminf. Restore A-023 A5's 3.4e26 threshold in its compact formula. See Deficiency and Figure 3 in think-10om.
