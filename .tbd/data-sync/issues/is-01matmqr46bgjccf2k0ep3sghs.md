---
type: is
id: is-01matmqr46bgjccf2k0ep3sghs
title: "Stage 4 review of Ender Bailey's packing of 72 (#1467): blind dual-route exact verification, option D and identity against T-338"
kind: task
status: in_progress
priority: 1
version: 2
delegate: lane-v-1227
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01matm188rhb8xxt3hdkydxmzv
hold: null
hold_until: null
created_at: 2026-12-27T02:19:38.502Z
updated_at: 2026-12-27T02:39:57.027Z
started_at: 2026-12-27T02:39:57.026Z
---
Stage 4 review of Ender Bailey's packing of 72 unit squares (jlevy/squares#1467), under the import bead think-307l and the epic think-sy2r. Created by lane-t-1227 on 27 December 2026 for the coordinator to dispatch; this lane may not start sub-agents.

The house rule adopts a packing only once its register entry stands at V3/C3 with an accepted review covering it (packing/campaign/result-import.md, The House Rule). The replay of 27 December (packing/resources/web/bailey-1467-n72-upper-2026-12-26/receipts/exact-replay.json) is not that review: it was written by the import lane, which also wrote the replay program.

## Validation
- Claim: s(72) <= 89995628635800467964949993500516855554773/10^40 = 8.99956286358004679649... (12-place ceiling 8.999562863581), by the certificate n072/n072.cert.json and its Witness/v2 copy n072/n072_witness.yaml at ender-bailey/square-packing-results@50b18cdae2e1aac9221c0ec362d213eafeb172c5 (MIT), retained in packing/resources/web/bailey-1467-n72-upper-2026-12-26/source/n072/.
- Run: a blind review in the house form of docs/project/reviews/review-2026-12-23-upper-bounds-1359-to-1372.md: both files decided on two exact routes that share no code (sqpack.witness.exact_verify in GMP rationals, and the #1318 packet's clean-room r1318_exact.py on the pin form and on the witness), exact agreement on side, least wall clearance and least pair gap, perturbed controls, and the 12-place ceiling. Add devtools.contraction_margin (option D) against the house W-known-best-n072 (the 9 x 9 grid) and devtools.measure_identity against T-338's packing of 90, which the source says the 72 was shrunk from, for the kind (a new packing or a refinement) and the credit lineage. The reviewer must not open or run the source's programs and need not build the Lean project.
- Cost: seconds of CPU per route (the lane's replay: 8 s wall in all, 1.4 CPU-s for three jobs on two routes, 5.5 CPU-s for the six sharp controls); a review of about 30 to 60 minutes of agent time.
- Budget status: runnable (no CPU-hour cap is needed).
- Possible subset under the cap: not needed.
- Depends on: think-307l's retained packet (lane-t-1227's commits on branch lane-t-1227).
- Done when: a review document under docs/project/reviews/ with its receipts packet, merged, accepted, and cited by the register entry, which then lets the adoption run (think-307l's adoption estimate).
- Machine note: any machine; shares with a gate.
