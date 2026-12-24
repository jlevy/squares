---
type: is
id: is-01majkrwv68fn2z34g5120phnd
title: "Triage issue 1405 (Tessera: s(521) = 23 via a finite covering certificate)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-t1385
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T23:28:52.070Z
updated_at: 2026-12-24T00:48:04.237Z
started_at: 2026-12-23T23:29:16.630Z
closed_at: 2026-12-24T00:48:04.236Z
close_reason: Merged in PR 1407
resolution: null
duplicate_of: null
---

## Notes

23 December 2026, lane-t1385: done on branch claude/intake-1405-triage, draft PR 1407, head b3b1f4d4daaa87d5005a0603cbce9d661b101da6. Entry 1405 entered with triage pending, result n521-exact-value queued on the new import bead think-quz9, review bead think-85jv; intake label added. Witness and supplement are GitHub attachments only (not fetched); the checker is stated to be asa20261224/squares-k2-minus-8 at c393827 unmodified (the pin holds exact/verify_exact.c and k24_k25/verify_finite_b.c; equality with the archive's copies not checked). Main holds 22.9589 <= s(521) <= 23 (T-441, T-458 family bound, grid); no contradiction. Main read through 22c8bafe75. packing-validate --records passed after the last edit; check_requests --github 0 differences at 23:35Z. No owner question decided.

24 December 2026, lane-t1385: one more commit on PR 1407, head fea714224792f6504a00f355d6a361aff23d0a04, after a merge of main at 5092fe2fd3: the review of issue 1402 (PR 1408) recorded as a note on entry 1402 (four bounds not checked, registers nothing, triage pending), and the main read moved to 5092fe2. packing-validate --records passed; check_requests --github 0 differences at 00:26Z.
