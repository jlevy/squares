---
type: is
id: is-01m9zbradf9wszjj0zz26n9qty
title: "Blind stage-4 review of issue 1293 (Bystrov: Lean proof of s(18) exact, ViktorBystrov72/math b8287ded)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1293
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T12:03:10.382Z
updated_at: 2026-12-16T14:36:08.435Z
started_at: 2026-12-16T12:03:12.830Z
closed_at: 2026-12-16T14:36:08.427Z
close_reason: PR 1298 merged; full Lean replay is an owner question
resolution: null
duplicate_of: null
---

## Notes

lane-r1293, 2026-12-16: stage 4 review written; draft PR 1298 (head f87e1761fb), branch claude/intake-2026-12-16-review-1293. Bead left open for the coordinator.

Verdict per claim. Upper bound: formally proved and replayed here (Lean 4.36.0 on Linux x86-64 and a second kernel, nanoda_bin 0.4.17), recomputed exactly clean-room; the construction is Hamalainen's eight-tilt layout, W-known-best-n018. Lower bound: formally proved per the author's record and audited by reading; the reduction (all 187 classes excluded implies the exact side) is replayed here in two kernels; Excluded i is replayed here for 149 of 187 classes (118 in two kernels); the other 38, all 18 leaf classes among them, rest on the author's verification.txt. Exact value: status of the lower bound. Statement faithful. Trust base: kernel, Mathlib at the pin, propext/Classical.choice/Quot.sound; zero escape tokens over 390 modules; the 276 traces are untrusted hints.

Not done: the full build (about 31 more hours at the rate seen on this loaded machine; author's leanchecker figure 13.6 CPU-hours). Nothing registered. Owner questions are listed in the review: registration and kind, credit, evidence class, whether to fund the full replay and a second-kernel pass, T-383 and T-396, licence, retention of the 313 MB asset, relation to issue 1287, the paper.

Review: docs/project/reviews/review-2026-12-16-bystrov-1293-s18-lean.md. Packet: packing/resources/web/bystrov-1293-review-2026-12-16/. Cost about 5 CPU-hours.
