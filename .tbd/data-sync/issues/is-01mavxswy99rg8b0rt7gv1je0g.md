---
type: is
id: is-01mavxswy99rg8b0rt7gv1je0g
title: "Register the regularized view at 72: s(72) <= 1799912572716001991838837223701/(2*10^29), 3.684e-14 below T-532, Ender Bailey's packing regularized by the project with Evan Daniel's driver"
kind: task
status: in_progress
priority: 2
version: 4
assignee: lane-ad-1227
delegate: lane-ac-1227
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T14:17:20.584Z
updated_at: 2026-12-27T15:48:45.825Z
started_at: 2026-12-27T14:51:26.572Z
---
Found by the adoption of T-532 at 72 (think-307l, lane-y-1227, 27 December 2026): the evand driver's KKT solve of the new house (run adopt-2026-12-27-n72-evand, row 3 of the selection) verifies exactly on both maintained routes at side 1799912572716001991838837223701/(2*10^29), 3.684e-14 below T-532's 89995628635800467964949993500516855554773/10^40, about 5.9e25 times the house's contraction margin (6.281246e-40), so under the owner's option D of 17 November 2026 (think-b0w5) it is a new result, not a restatement (docs/project/guides/regularization-process.md, Register Candidates). Raised as A1 and B1 by the senior and correctness reviews of the pass's next pull request. To do: stage 3 registration as a batch result through register_regularized_bounds (T-155 and T-156 the precedents), crediting Bailey's packing and the regularizer, with the next count's ceiling read for monotonicity; stage 4 review; then adoption as the house at 72 by the house rule. Its 12-place display is unchanged (8.999562863581); its 16-place display would be 8.9995628635800100. The solved view and exact witness are retained beside the evand receipt in the pull request that opens this bead.

## Notes

2026-12-27, lane-ac-1227 (worktree /home/user/wt-ac, branch lane-ac-1227 from 88d96ead31).

Registered (commit 90f83d1b31): T-533, s(72) <= 1799912572716001991838837223701/(2 x 10^29), 8.9995628635800100 at 16 places, the same 12-place print as T-532 (8.999562863581). Kind REGULARIZED through devtools.register_candidates (batch think-vaoh-2026-12-27, the T-341 path), V3/C3 on the replay (both exact routes plus the half-angle area check), S1. Option D: T-532's contraction margin is 6.281246e-40, the gain is 3.684e-14, within_margin false. Monotonicity: 73's ceiling is the grid's 9, so the bound is new. Credit: the packing stays Ender Bailey's (T-532); the regularization is the project's, using Evan Daniel's method (MIT). The confirming review is the lane's own and not blind (docs/project/reviews/review-2026-12-27-squares-project-regularized-n72.md); a blind lane is the coordinator's call.

Review C5: the retained run file packing/cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand/n-072/view-solved.yaml.gz keeps the driver's default witness id W-known-best-n072-regularized and a schema path that resolves only inside a run directory. Its bytes are unchanged because the digests bind them. The registered witness has its own id, W-register-candidate-1227-n072 (witness_prefix W-register-candidate-1227-n).

Adoption NOT committed. It is written in the worktree, saved as scratchpad/lane-ac/adoption-uncommitted.patch with adoption-untracked.tgz. It covers ADOPTED[72] = T-533, Prose/Credit, n-072.md, the atlas, the strong runs on T-533's witness (decided no better, SETTLED 72, evidence under cases/regularized_drawings/think-vaoh-2026-12-27/), custody, landings, the generated views, and the #1467, T-532 and think-307l README notes. Blocker: one day's prior-state archive holds one state per count (adopt_houses.retain_history), so a second move at 72 on 27 December fails test_house_adoption::test_the_writer_rebuilds_every_adopted_record_from_its_prior_state (n=72 priority_notes). The precedent for 268 and 260 (ADOPTED_NEXT_DAY) is to stage the count, or to move it the next UTC day. Owner or coordinator to choose. Also unresolved: 7 test_overview setup errors in that run, not diagnosed. Not done: the 4c4183d3ec merge, the release record and the re-pin. Compute is about 36 CPU-minutes, over the 30 cap, mostly the affected-test runs.
