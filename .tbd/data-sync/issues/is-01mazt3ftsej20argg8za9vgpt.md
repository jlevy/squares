---
type: is
id: is-01mazt3ftsej20argg8za9vgpt
title: "Stage 4 review of #1491 (Karakuş): sharp leading term W(k + r) = 2 min{kr, A(1 - r)^(2/5) k^(3/5)} + o(k^(3/5)), A = 10/3^(3/5), and its consequences, in Lean (Hakkush-07/square-packing 67b915fc4a47; T-612)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T02:29:38.265Z
updated_at: 2026-12-29T02:29:38.265Z
---
Stage 4 mathematical review owed for jlevy/squares#1491 (Hakan Karakuş, Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), registered by lane-aq-1229 (29 December 2026 intake pass, think-sy2r) at V0/C0 as T-612.

Claim: as k -> infinity, uniformly for 0 <= r <= 1, W(k + r) = 2 min{kr, A(1 - r)^{2/5} k^{3/5}} + o(k^{3/5}), A = 10/3^{3/5}; consequences: fixed-fraction limits 2A(1 - r)^{2/5} (half-integer 10/3 (6 sqrt 2)^{2/5} = 7.8405...; Q-006), just above an integer lim W(k + c k^{-2/5})/k^{3/5} = 2 min{c, A} and s(k^2 + 1) - k ~ A k^{-2/5}, just below an integer, limit set of W(L)/L^{3/5} equal to [0, 2A], four orientations attain the sharp coefficient and three do not, and s(n) = sqrt n + A rho(n)^{2/5} n^{-1/5} + o(n^{-1/5}).

Read: the issue, papers/sharp-waste-at-a-fixed-fractional-part.tex, papers/a-four-orientation-upper-bound-for-square-packing.tex, the statements in SquarePacking/WastedSpace.lean and SquarePacking/WastedSpace/Row.lean, docs/verification.md's proof coverage table (it marks the main claims "No external inputs"). Audit that the Lean statements say what the issue says (definitions of minimumWaste, coefficientAt, sideCoefficient, gridGap, optimizer), the axioms (verification/Axioms.lean), and the proof's lower-bound step (why mixing the grid and the tilted bands cannot improve the leading term). Blind to the import lane's notes until the review's own verdict is written. The Lean build is priced on its own validation bead; this bead is the reading.

Done when: a review record under docs/project/reviews/ gives a verdict on the statements and proof, and T-612's rung, composition and next_rung follow it.
