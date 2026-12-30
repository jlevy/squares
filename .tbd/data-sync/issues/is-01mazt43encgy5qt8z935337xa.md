---
type: is
id: is-01mazt43encgy5qt8z935337xa
title: "Stage 4 review of #1492 (Karakuş): two orientations suffice for a large optimum iff s(n) is an integer, three inclinations needed at large noninteger optima, sharp orders by orientation count and explicit Q-005 bounds, in Lean (67b915fc4a47; A-048 pending intake, not registered)"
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
created_at: 2026-12-29T02:29:58.356Z
updated_at: 2026-12-30T08:09:27.580Z
started_at: 2026-12-29T08:27:21.163Z
closed_at: 2026-12-30T08:09:27.580Z
close_reason: "Completed blind Stage 4 mathematical and static Lean 4 reviews, promoted A-032/A-047..A-054 (subsuming A-045) to review_audited on squaremath.org/asymptotics.html (PR #1508 merged ea06805727, Pages deploy 8952613064 verified 11,594/11,594), and posted/recorded all Stage 7 replies and S4 News coverage (PR #1511 merged 57f524a7e9). Local Lean 4 builds remain tracked on think-hxer, think-6eev, and think-wi9d."
resolution: null
duplicate_of: null
---
Stage 4 mathematical review owed for jlevy/squares#1492 (Hakan Karakuş, Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), registered by lane-aq-1229 (29 December 2026 intake pass, think-sy2r) at V0/C0 as T-613.

Claim: for all sufficiently large n, s^{(2)}(n) = s(n) if and only if s(n) is an integer, and every sufficiently large noninteger optimum needs at least three distinct inclinations; with the sharp-order table for W^{(j)}(k + r), s^{(j)}(k^2 + 1) - k and D^{(j)}(k) (j = 2, 3, >= 4), intervals 18000 k^{3/8} <= m <= c k^{2/5} where s(k^2 - m) <= s^{(4)} < s^{(3)} = k, W^{(1)}(k + r) = Theta_r(k), the fixed-list repacking statement, and explicit bounds for Q-005 (W^{(2)}(L) <= 5 L^{2/3} for L >= 0, W(L) <= W^{(3)}(L) <= 1800 L^{3/5} for L >= 2000^5, and so for every L > 0).

Read: the issue, papers/three-orientations-are-necessary-at-large-noninteger-optima.tex, papers/two-orientation-square-packing-near-integers.tex, papers/three-orientations-suffice-for-optimal-order-square-packing.tex, papers/how-many-orientations-does-strict-compression-need.tex, papers/tilt-scales-and-one-extra-square.tex, the statements in SquarePacking/WastedSpace/NonintegerOptima/{Comparison,Optimal,Exceptions}.lean, TwoOrientations.lean, TwoOrientationLower.lean, TwoOrientationBelow.lean, Orientations.lean, ThreeAngles.lean, CompressionAngles/{Three,Four,Interval}.lean, FixedOrientations/Improvement.lean, Chords.lean (line 122), OrientationThreshold.lean, docs/orientations.md. It overlaps think-c2ve (A-045, A-046 at 6e51f3b and e00f2f5), which this source supersedes in part. Blind to the import lane's notes until the verdict is written. The Lean build is priced on its own validation bead.

Done when: a review record gives a verdict and T-613's rung follows it, with A-045's row updated to the reviewed statement.

## Notes

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n), drafted as T-615) is T-584, and T-613 (the 229 lower bounds, drafted as T-616) is T-585; T-612 to T-616 are not on main. #1491, #1492 and #1493 are not registered: their theorems are pending intake as A-047, A-048 and A-032. Every reply and record cites the main ids.
