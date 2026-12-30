---
type: is
id: is-01mazt44g0de575f5f7ff82t6a
title: "Stage 4 review of #1493 (Karakuş): s(k^2 + 1) - k = Theta(k^(-2/5)), grid optimal on [k, k + c k^(-2/5)), s(k^2 + m) - k = Theta(k^(-2/5) + m/k), sharp coefficient for m = o(k); the F5 review of the #1245 follow-up, A-032 and Q-015 (67b915fc4a47; not registered)"
kind: task
status: closed
priority: 2
version: 7
delegate: lane-r1492-1493-1230
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-29T02:29:59.424Z
updated_at: 2026-12-30T08:09:27.586Z
started_at: 2026-12-29T08:27:21.890Z
closed_at: 2026-12-30T08:09:27.586Z
close_reason: "Completed blind Stage 4 mathematical and static Lean 4 reviews, promoted A-032/A-047..A-054 (subsuming A-045) to review_audited on squaremath.org/asymptotics.html (PR #1508 merged ea06805727, Pages deploy 8952613064 verified 11,594/11,594), and posted/recorded all Stage 7 replies and S4 News coverage (PR #1511 merged 57f524a7e9). Local Lean 4 builds remain tracked on think-hxer, think-6eev, and think-wi9d."
resolution: null
duplicate_of: null
---
Stage 4 mathematical review owed for jlevy/squares#1493 (Hakan Karakuş, Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), registered by lane-aq-1229 (29 December 2026 intake pass, think-sy2r) at V0/C0 as T-614. This is the separate review that finding F5 of docs/project/reviews/review-2026-12-14-evand-1245-above-integer-lean.md asks for, of the follow-up to #1245 that A-032 tracks (think-unl7, at 8be3389); the issue proposes it as the answer to Q-015.

Claim: delta_k = s(k^2 + 1) - k = Theta(k^{-2/5}); the grid is optimal on [k, k + c k^{-2/5}) for every k >= 1 (P(k + t) = k^2); a packing of n > k^2 tiles at side k + eps leaves at least c_0 eps^{-3/2}; uniformly for 1 <= m <= k, s(k^2 + m) - k = Theta(k^{-2/5} + m/k); for fixed 0 < eta < 2, uniformly for 1 <= m <= (2 - eta) k, s(k^2 + m) = sqrt(k^2 + m) + Theta_eta(k^{-2/5}); for m = o(k), s(k^2 + m) - sqrt(k^2 + m) = (A + o(1)) k^{-2/5}, and k^{2/5}(s(k^2 + m) - k) -> A + b/2 when m/k^{3/5} -> b.

Read: the issue, papers/one-more-square-above-a-grid.tex, papers/extra-squares-and-a-fixed-tilt.tex, papers/the-first-extra-square-and-the-waste-transition.tex, docs/adding-squares.md, the statements in SquarePacking/WastedSpace/GridThreshold.lean (lines 39-66), GridThreshold/SideBounds.lean (24-26), OrientationThreshold.lean, AboveGridWaste.lean (89-93), Finite/UniformGap.lean (156-164) and Transition.lean (108-144). Check in particular whether the upper bound is now unconditional (F5's point), and the periodic weight's modification and its phase and Fourier estimates. Blind to the import lane's notes until the verdict is written. The Lean build is priced on its own validation bead.

Done when: a review record gives a verdict, T-614's rung follows it, and A-032 and Q-015 carry the reviewed statement.

## Notes

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n), drafted as T-615) is T-584, and T-613 (the 229 lower bounds, drafted as T-616) is T-585; T-612 to T-616 are not on main. #1491, #1492 and #1493 are not registered: their theorems are pending intake as A-047, A-048 and A-032. Every reply and record cites the main ids.
