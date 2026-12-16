---
type: is
id: is-01m9yzbrrxj24d6yhqvkszqh3b
title: "Blind stage-4 review of issue 1278 (de Winter: eleven upper bounds, folders pinwheels_dec16 and n735_n912_n978)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-r1278
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T08:26:36.189Z
updated_at: 2026-12-16T09:44:20.240Z
started_at: 2026-12-16T08:26:37.568Z
---

## Notes

lane-r1278, 2026-12-16: blind stage 4 review done; draft PR 1285, branch claude/intake-2026-12-16-review-1278, head f95fcc053d (includes main at a6bf72dca8).

- Source pinned: JoostdeWinter/square-packing 52aabe548c21d02b9b0641a447d71b437c7c0aca, folders pinwheels_dec16 and n735_n912_n978. Nothing of the source was run.
- Verdict: all eleven witnesses (343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000) valid on sqpack.witness.exact_verify (GMP, all pairs) and on the clean-room r1278_exact.py, exact agreement; 44 of 44 controls refused by both; each issue value is the exact 12-place ceiling; each side strictly below the standing witness of corpus/n-325-1024/witnesses/v1; within_margin false at all eleven.
- Finding F1 (minor): the eight pinwheels_dec16 witness files have no claim block and do not load as submitted; geometry sound with a claim block added in memory.
- Finding F2: at 1000 the issue compares with the claim-only Kaggle figure 31.996998725105; the witness on record is the grid of side 32 (margin 0.003086358824 against the record).
- Held for the owner, not decided: credit, licence acceptability (Apache-2.0 and CC BY-SA 4.0 texts in n735_n912_n978/credits/, no licence named for Squares-Feeder), kind per count, registration and the path above 324, the reference stated at 1000, how the eight claim-less files are read at import.
- Validation on the head: packing-validate --edit 71 of 113 steps passed, exit 0; --records 55 of 113 steps passed, exit 0.
- Review: docs/project/reviews/review-2026-12-16-de-winter-1278-eleven-upper-bounds.md; packet packing/resources/web/de-winter-1278-review-2026-12-16/.
Bead left open for the coordinator.
