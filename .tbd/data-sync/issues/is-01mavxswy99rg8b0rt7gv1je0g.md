---
type: is
id: is-01mavxswy99rg8b0rt7gv1je0g
title: "Register the regularized view at 72: s(72) <= 1799912572716001991838837223701/(2*10^29), 3.684e-14 below T-532, Ender Bailey's packing regularized by the project with Evan Daniel's driver"
kind: task
status: in_progress
priority: 2
version: 2
delegate: lane-ac-1227
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T14:17:20.584Z
updated_at: 2026-12-27T14:51:26.573Z
started_at: 2026-12-27T14:51:26.572Z
---
Found by the adoption of T-532 at 72 (think-307l, lane-y-1227, 27 December 2026): the evand driver's KKT solve of the new house (run adopt-2026-12-27-n72-evand, row 3 of the selection) verifies exactly on both maintained routes at side 1799912572716001991838837223701/(2*10^29), 3.684e-14 below T-532's 89995628635800467964949993500516855554773/10^40, about 5.9e25 times the house's contraction margin (6.281246e-40), so under the owner's option D of 17 November 2026 (think-b0w5) it is a new result, not a restatement (docs/project/guides/regularization-process.md, Register Candidates). Raised as A1 and B1 by the senior and correctness reviews of the pass's next pull request. To do: stage 3 registration as a batch result through register_regularized_bounds (T-155 and T-156 the precedents), crediting Bailey's packing and the regularizer, with the next count's ceiling read for monotonicity; stage 4 review; then adoption as the house at 72 by the house rule. Its 12-place display is unchanged (8.999562863581); its 16-place display would be 8.9995628635800100. The solved view and exact witness are retained beside the evand receipt in the pull request that opens this bead.
