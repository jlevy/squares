---
type: is
id: is-01mazt43encgy5qt8z935337xa
title: "Stage 4 review of #1492 (Karakuş): two orientations suffice for a large optimum iff s(n) is an integer, three inclinations needed at large noninteger optima, sharp orders by orientation count and explicit Q-005 bounds, in Lean (67b915fc4a47; T-613)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T02:29:58.356Z
updated_at: 2026-12-29T02:29:58.356Z
---
Stage 4 mathematical review owed for jlevy/squares#1492 (Hakan Karakuş, Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), registered by lane-aq-1229 (29 December 2026 intake pass, think-sy2r) at V0/C0 as T-613.

Claim: for all sufficiently large n, s^{(2)}(n) = s(n) if and only if s(n) is an integer, and every sufficiently large noninteger optimum needs at least three distinct inclinations; with the sharp-order table for W^{(j)}(k + r), s^{(j)}(k^2 + 1) - k and D^{(j)}(k) (j = 2, 3, >= 4), intervals 18000 k^{3/8} <= m <= c k^{2/5} where s(k^2 - m) <= s^{(4)} < s^{(3)} = k, W^{(1)}(k + r) = Theta_r(k), the fixed-list repacking statement, and explicit bounds for Q-005 (W^{(2)}(L) <= 5 L^{2/3} for L >= 0, W(L) <= W^{(3)}(L) <= 1800 L^{3/5} for L >= 2000^5, and so for every L > 0).

Read: the issue, papers/three-orientations-are-necessary-at-large-noninteger-optima.tex, papers/two-orientation-square-packing-near-integers.tex, papers/three-orientations-suffice-for-optimal-order-square-packing.tex, papers/how-many-orientations-does-strict-compression-need.tex, papers/tilt-scales-and-one-extra-square.tex, the statements in SquarePacking/WastedSpace/NonintegerOptima/{Comparison,Optimal,Exceptions}.lean, TwoOrientations.lean, TwoOrientationLower.lean, TwoOrientationBelow.lean, Orientations.lean, ThreeAngles.lean, CompressionAngles/{Three,Four,Interval}.lean, FixedOrientations/Improvement.lean, Chords.lean (line 122), OrientationThreshold.lean, docs/orientations.md. It overlaps think-c2ve (A-045, A-046 at 6e51f3b and e00f2f5), which this source supersedes in part. Blind to the import lane's notes until the verdict is written. The Lean build is priced on its own validation bead.

Done when: a review record gives a verdict and T-613's rung follows it, with A-045's row updated to the reviewed statement.
