---
type: is
id: is-01m9yxkfs93sbtw5mv0313weck
title: "Blind stage-4 review of issue 1277 (de Winter: six upper bounds, folder under325_dec16)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1277
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T07:55:51.977Z
updated_at: 2026-12-16T09:33:44.488Z
started_at: 2026-12-16T07:55:52.955Z
closed_at: 2026-12-16T09:33:44.488Z
close_reason: PR 1282 merged
resolution: null
duplicate_of: null
---

## Notes

lane-r1277, 2026-12-16: blind stage-4 review done; draft PR 1282, branch claude/intake-2026-12-16-review-1277, head fd14cacce6 (hosted CI green on it; the first review head 1c89a057fd failed suite-a on test_no_undeclared_consumer_reads_the_field, corrected by rewording one sentence, and overview on a one-off atlas.html CLS reading that passed on the next head). Source pinned at 15f6f778e136d1398b9eceb394fc1aceb8857836.

All six witnesses valid on two exact routes (sqpack.witness.exact_verify GMP; clean-room r1277_exact.py), 42/42 controls, each 12-place ceiling equal to the issue's, each side below the register and below the house at first contact (within_margin false at all six). Margins: 127 2.589462236e-3; 232 6.788482771e-4; 271 2.284110718e-3; 304 2.723081646e-4; 306 6.710609077e-8; 308 1.669365120e-4. 306 is a one-to-one refinement of T-408 (largest move 0.0083). Eleven findings, all notes.

Held for the owner: 304 disposition (author's comment of 08:04:11Z asks to remove it and credit samanyu1808; source deleted the 304 files after the pin); 306 keep or drop; credit at 306, 304, 308; the source's request to credit GPT 6.3 Astra; CC BY-SA 4.0 on the 304 layout; registration and significance.

Validation: --edit exit 0 (71 of 113 steps), --records exit 0 (55 of 113 steps). Review: docs/project/reviews/review-2026-12-16-de-winter-1277-six-upper-bounds.md. Packet: packing/resources/web/de-winter-1277-review-2026-12-16/. Bead left open for the coordinator.
