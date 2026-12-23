---
type: is
id: is-01mahfhha1cg9qaad6cwm484vw
title: Triage issue 1385 (exact sides for current packings at 30 counts below 325), watch reads of main and de Winter f6ec49e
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
created_at: 2026-12-23T12:55:42.145Z
updated_at: 2026-12-23T13:42:52.866Z
started_at: 2026-12-23T12:56:20.559Z
closed_at: 2026-12-23T13:42:52.866Z
close_reason: Merged in PR 1387
resolution: null
duplicate_of: null
---

## Notes

lane-t1385, 2026-12-23: draft PR 1387 (branch claude/intake-1385-triage-t1385, head 37c9dd6cb6 when opened), three files. Issue 1385 entered with triage pending, two results (exact sides; strict local minima within the contact pattern) queued on the new import bead think-rd2g; review bead think-t6qm (lane-r1385). The owner's reply of 12:13:38Z recorded as an acknowledgement; the issue already carried the intake label. Pin: JoostdeWinter/square-packing f6ec49eba0703723670319d6638c524e2d33e554 (the issue names no commit; attachments/exact-sides-30.zip, 3,201,036 bytes; not opened). Watch reads: that repository through f6ec49e, main through 43b63f0872.

Mapping (house exact side less the issue's 18-place value): 28 of 31 rows agree at the 18-place ceiling; the house is above the issue's value at 127 (T-430, +8.0e-21), 110 for the packing of 1372 (T-460, +2.99e-16) and 306 (T-433, +4.14e-15). Full table in the entry's notes and the PR body.

Local: packing-validate --records passed (55 steps); check_requests --github 0 differences.

Stale after PR 1386 (not rewritten, listed in the lane report): notes of entry 1379 ("It registers nothing. Triage stays pending ...", "the result carries blocked_on think-iu7p", "Open for the owner in think-iu7p, not decided"), entries 1373 and 1375 where they cite 1363 as pending and T-440 as the standing bound at 29, the watch notes for think-qx0o and think-iq86, and the descriptions of beads think-qx0o, think-iq86 and think-iu7p (still open, "nothing registered").

lane-t1385, later on 2026-12-23: head 82628499fd; hosted CI green on the head (16 success, 41 skipped). The first head 37c9dd6cb6 failed validate on the bead-tree step alone ("think-rd2g: no such bead"): the bead was created before the push but synced at 13:09:48Z, four seconds after that job started. Not re-run; the second commit adds this pull request's number to the watch note of main. Lesson for a triage lane: run tbd sync after tbd create and before the first push. Main was still 43b63f0872 at the final guard. Bead left open for the coordinator.
