---
type: is
id: is-01mazt3ftsej20argg8za9vgpt
title: "Stage 4 review of #1491 (Karakuş): sharp leading term W(k + r) = 2 min{kr, A(1 - r)^(2/5) k^(3/5)} + o(k^(3/5)), A = 10/3^(3/5), and its consequences, in Lean (Hakkush-07/square-packing 67b915fc4a47; A-047 pending intake, not registered)"
kind: task
status: closed
priority: 2
version: 7
delegate: lane-r1491-1230
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-29T02:29:38.265Z
updated_at: 2026-12-30T08:09:27.545Z
started_at: 2026-12-29T08:27:20.454Z
closed_at: 2026-12-30T08:09:27.545Z
close_reason: "Completed blind Stage 4 mathematical and static Lean 4 reviews, promoted A-032/A-047..A-054 (subsuming A-045) to review_audited on squaremath.org/asymptotics.html (PR #1508 merged ea06805727, Pages deploy 8952613064 verified 11,594/11,594), and posted/recorded all Stage 7 replies and S4 News coverage (PR #1511 merged 57f524a7e9). Local Lean 4 builds remain tracked on think-hxer, think-6eev, and think-wi9d."
resolution: null
duplicate_of: null
---
Stage 4 mathematical review owed for jlevy/squares#1491 (Hakan Karakuş, Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), registered by lane-aq-1229 (29 December 2026 intake pass, think-sy2r) at V0/C0 as T-612.

Claim: as k -> infinity, uniformly for 0 <= r <= 1, W(k + r) = 2 min{kr, A(1 - r)^{2/5} k^{3/5}} + o(k^{3/5}), A = 10/3^{3/5}; consequences: fixed-fraction limits 2A(1 - r)^{2/5} (half-integer 10/3 (6 sqrt 2)^{2/5} = 7.8405...; Q-006), just above an integer lim W(k + c k^{-2/5})/k^{3/5} = 2 min{c, A} and s(k^2 + 1) - k ~ A k^{-2/5}, just below an integer, limit set of W(L)/L^{3/5} equal to [0, 2A], four orientations attain the sharp coefficient and three do not, and s(n) = sqrt n + A rho(n)^{2/5} n^{-1/5} + o(n^{-1/5}).

Read: the issue, papers/sharp-waste-at-a-fixed-fractional-part.tex, papers/a-four-orientation-upper-bound-for-square-packing.tex, the statements in SquarePacking/WastedSpace.lean and SquarePacking/WastedSpace/Row.lean, docs/verification.md's proof coverage table (it marks the main claims "No external inputs"). Audit that the Lean statements say what the issue says (definitions of minimumWaste, coefficientAt, sideCoefficient, gridGap, optimizer), the axioms (verification/Axioms.lean), and the proof's lower-bound step (why mixing the grid and the tilted bands cannot improve the leading term). Blind to the import lane's notes until the review's own verdict is written. The Lean build is priced on its own validation bead; this bead is the reading.

Done when: a review record under docs/project/reviews/ gives a verdict on the statements and proof, and T-612's rung, composition and next_rung follow it.

## Notes

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n), drafted as T-615) is T-584, and T-613 (the 229 lower bounds, drafted as T-616) is T-585; T-612 to T-616 are not on main. #1491, #1492 and #1493 are not registered: their theorems are pending intake as A-047, A-048 and A-032. Every reply and record cites the main ids.
