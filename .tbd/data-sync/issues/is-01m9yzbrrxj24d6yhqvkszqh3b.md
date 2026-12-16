---
type: is
id: is-01m9yzbrrxj24d6yhqvkszqh3b
title: "Blind stage-4 review of issue 1278 (de Winter: eleven upper bounds, folders pinwheels_dec16 and n735_n912_n978)"
kind: task
status: in_progress
priority: 2
version: 6
delegate: lane-r1278c
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T08:26:36.189Z
updated_at: 2026-12-16T10:40:58.603Z
started_at: 2026-12-16T08:26:37.568Z
---

## Notes

lane-r1278, 2026-12-16: blind stage 4 review done in two passes; draft PR 1285, branch claude/intake-2026-12-16-review-1278, head 065ecd6822 (includes main at a6bf72dca8).

- First pass, source pinned at JoostdeWinter/square-packing 52aabe548c21d02b9b0641a447d71b437c7c0aca, folders pinwheels_dec16 and n735_n912_n978. Nothing of the source was run.
- First-pass verdict: all eleven witnesses (343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000) valid on sqpack.witness.exact_verify (GMP, all pairs) and on the clean-room r1278_exact.py, exact agreement; 44 of 44 controls refused by both; each issue value is the exact 12-place ceiling; each side strictly below the standing witness of corpus/n-325-1024/witnesses/v1; within_margin false at all eleven.
- Second pass, after the author's comment of 09:02:47Z replaced six pinwheel packings: source pinned at 84c36205cc245aacaa4a47dc537f0715bb26b8ed (its head when read). All six replaced witnesses (421, 707, 876, 937, 999, 1000) valid on both routes with exact agreement; 24 of 24 controls refused; each comment value is the exact 12-place ceiling; each side strictly below the first version's and below the standing witness; within_margin false at all six. Both versions of each count are valid. Receipts under out/pass2/. The files at 343, 556, 735, 912, 978 are byte-identical at both pins.
- Finding F1/F10 (minor): the eight pinwheels_dec16 witness files, the six replacements included, have no claim block and do not load as submitted; geometry sound with a claim block added in memory.
- Finding F2/F11: at 1000 the issue and the comment compare with the claim-only Kaggle figure 31.996998725105; the witness on record is the grid of side 32 (margin against the record 0.003086358824 for the first version, 0.003209111133 for the second).
- Held for the owner, not decided: credit, licence acceptability (Apache-2.0 and CC BY-SA 4.0 texts in n735_n912_n978/credits/, no licence named for Squares-Feeder), kind per count, registration and the path above 324, the reference stated at 1000, how the eight claim-less files are read at import, and which version of the six replaced counts an import reads.
- Validation on the head: packing-validate --edit 71 of 113 steps passed, exit 0; --records 55 of 113 steps passed, exit 0.
- Review: docs/project/reviews/review-2026-12-16-de-winter-1278-eleven-upper-bounds.md; packet packing/resources/web/de-winter-1278-review-2026-12-16/.
- Not covered: the author's second comment (10:15:56Z) replaces 421, 876 and 999 a third time at source commit 8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8 (stated bounds 20.967154020948, 29.989254462627, 31.993784086525). Seen after the second pass was pushed and its hosted CI was green (16 of 16); not verified.
Bead left open for the coordinator.
