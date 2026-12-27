---
type: is
id: is-01matmqr46bgjccf2k0ep3sghs
title: "Stage 4 review of Ender Bailey's packing of 72 (#1467): blind dual-route exact verification, option D and identity against T-338"
kind: task
status: closed
priority: 1
version: 6
delegate: coord-1225
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01matm188rhb8xxt3hdkydxmzv
hold: null
hold_until: null
created_at: 2026-12-27T02:19:38.502Z
updated_at: 2026-12-27T07:04:41.866Z
started_at: 2026-12-27T02:39:57.026Z
closed_at: 2026-12-27T07:04:41.866Z
close_reason: "The blind stage 4 review of #1467 (lane-v-1227) accepted T-532 at V3/C3, S3: docs/project/reviews/review-2026-12-27-bailey-1467-n72-upper.md and packing/resources/web/bailey-1467-review-2026-12-27/. It merged in pull request 1469 (738ae7d8c2, 27 December 2026), after reviews A to E of that pull request, whose correctness review B re-decided the certificate. Its open questions are the owner's, carried as items 17, 22, 27 and the beads think-zp5u, think-9g32, think-o9hf and think-yvvo; the adoption at 72 is think-307l's."
resolution: null
duplicate_of: null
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

## Notes

2026-12-27 03:08Z (lane-v-1227, under think-sy2r, coord-1225): blind stage 4 review done on branch lane-v-1227 (not pushed). Verdict: ACCEPTED.

Commits: 00320377eb (plan, controls, issue text frozen), 88a8e789b6 (driver v1467_run.py and v1467_measure.sh frozen), ee6f50b5ab (receipts and findings frozen, before the import lane's replay or T-532 was read), bf226f633a (review docs/project/reviews/review-2026-12-27-bailey-1467-n72-upper.md and packet README), 3a1005e947 (T-532 reviews entry, artifacts, controls, composition/notes/next_rung no longer "pending"; deferral kept and re-owned; RESULTS.md; release record), feeba2d873 (T-532's unpublished site-urls.yaml row gains the same two artifacts, so site_urls --check passes).

Numbers: S = 89995628635800467964949993500516855554773/10^40; 9 - S = 4371364199532035050006499483144445227/10^40; ceil12 8.999562863581 exact. Route 1 (sqpack exact_verify GMP) on an admitted copy of the witness and on a centre-basis copy, Route 2 (r1318_exact.py, digest 41bc8cff...5e03) on the pin form, the admitted copy and the centre-basis copy: all valid, 2,556 pairs, 0 touching, wall clearance 0 (20 corner coordinates on walls), least gap 6.762402e-41 (squares 2 and 14), exact agreement. Pin and witness: same corners in file order. Witness as submitted: loader refuses (no claim block; square id 0); check_rational_witness_independent accepts it as submitted. Controls 9/9 (K0,K1,K2,K4,K5 + contact and 1e-60 rows). Option D vs W-known-best-n072: within_margin false (grid margin 0); own margin 6.281e-40. Identity vs grid: no symmetry pairs, 45 moved beyond 0.1. measure_identity refuses T-338's 90 (other count); r1395_parent/r1418_parent_tilted: 64/72 within 0.1 under flip-x, 27/32 tilted found (grid calibration 44, 0). Kind not decided.

Import-lane comparison: no disagreement on any number (pin byte-identical, SHA-256 393f70e3...9306). Wording: "33 of them tilted" (32 beyond 1 degree, one by ~4.8e-4 degrees); replay's "corner order differs" is relative to evand_exact_certificates.corner_squares (the witness is in pose_corners order); T-532 claim says the sharp controls "accept the certificate".

Checks: packing-validate --records 54/54 (exit 0), check_results --certificates, check_requests, check_bead_tree, check_certificate_citations, check_release_impact --baseline-ref origin/main, site_urls --check, pytest test_contributor_occurrences/test_bound_citations/test_certificate_citations 170 passed.

Left for the coordinator: compare_paper_renders for packing/release-records/no-public-change/2026-12-27-lane-v-1227-review-1467.yaml; #1467's intake summary and notes still say the review is pending and that the identity measurement decides the kind (it does not; kind is the owner's); T-532 significance by: still "draft" (S3 left as drafted; review's view S3, consistent with T-303). think-l4w2: the schema also refuses integer square id 0, which first_id does not cover. Owner questions in the review: credit, kind, the admitted witness form, JoostdeWinter641 (decision 17), S4. Blindness breaches recorded (tbd show printed think-307l's notes; a grep printed fragments of the intake entry).
