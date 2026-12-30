---
type: is
id: is-01mb2jraxn27jfbqd3f0kx2ckq
title: "Stage 4 review of #1506 (Xingchen Li): three-phase bounds c max(k^(3/8), k^(6/11) delta^(3/11), k^(3/5) delta^(2/5)) <= W(k - delta) <= C max(...), in Lean (lixc21/square-packing 4070f3c; A-051 to A-054 pending intake, not registered)"
kind: task
status: closed
priority: 2
version: 3
delegate: lane-r1506-1230
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-30T04:18:56.052Z
updated_at: 2026-12-30T08:09:27.574Z
started_at: 2026-12-30T04:56:42.808Z
closed_at: 2026-12-30T08:09:27.574Z
close_reason: "Completed blind Stage 4 mathematical and static Lean 4 reviews, promoted A-032/A-047..A-054 (subsuming A-045) to review_audited on squaremath.org/asymptotics.html (PR #1508 merged ea06805727, Pages deploy 8952613064 verified 11,594/11,594), and posted/recorded all Stage 7 replies and S4 News coverage (PR #1511 merged 57f524a7e9). Local Lean 4 builds remain tracked on think-hxer, think-6eev, and think-wi9d."
resolution: null
duplicate_of: null
---
Stage 4 mathematical review owed for jlevy/squares#1506 (Xingchen Li, lixc21/square-packing at 4070f3cc76f126a5db341c4f28f7589e13ab83e0), entered by lane-bo-1230 (30 December 2026 intake pass, think-sy2r) as pending intake A-051 to A-054, not registered. Opened as think-is5b was for #1505 (review A of PR 1507, A3) and think-5u5y for #1491.

Claim: for every integer k >= 2 and 0 < delta <= 1/2, c max(k^{3/8}, k^{6/11} delta^{3/11}, k^{3/5} delta^{2/5}) <= W(k - delta) <= C max(...), with explicit rationals c_lb = c_phase3 = 8.2251e-171 and C_ub = 2e24 in Lean (SquarePacking.main_three_phase_theorem), and c = 1e-20, C = 1e6 in the manuscript; consequences for Q-004 (A-052), Q-005 (A-053) and Q-010's effective half (A-054).

Read: the issue, paper/main.tex, and the Lean statements in packing/resources/web/li-1506-2026-12-30/ (the definitions of Packing, wastedArea and minWastedArea; main_three_phase_theorem and main_three_phase_packing_theorem; minWastedArea_three_fifths_lb, explicit_three_fifths_ub, minWastedArea_three_fifths_ub, phase_I_lower_bound, minWastedArea_three_eighths_lb). Audit that the statements say what the issue says, the proof's lower-bound steps (tilt-gradient conservation and the level-set localization), and what the Lean leaves to the manuscript: the constants 1e-20 and 1e6 (and Corollary A.1(2), which needs c_3 rather than c), the upper bound for fractional parts below 1/2, and the step to c*(k). The repository ships no axioms check. Blind to the import lane's notes until the review's own verdict is written. A Lean build runs the source's programs and waits on the owner's go-ahead (think-ihae); this bead is the reading.

Done when: a review record under docs/project/reviews/ gives a verdict on the statements and proof, and A-051 to A-054's status follow it.
