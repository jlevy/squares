---
type: is
id: is-01mah1rmpd5xdbzy13xj1wtd95
title: Complete replay of issue 1373 (s(29) > 5.890, s(41) > 6.850, s(42) > 6.900) with the source's engine, addendum to the 23 Dec review
kind: task
status: closed
priority: 2
version: 4
delegate: lane-p1373
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T08:54:54.924Z
updated_at: 2026-12-23T13:51:01.521Z
started_at: 2026-12-23T08:55:16.131Z
closed_at: 2026-12-23T13:51:01.520Z
close_reason: Replay merged in PR 1388
resolution: null
duplicate_of: null
---

## Notes

lane-p1373, 2026-12-23: complete replay of issue 1373 done; draft PR 1388, branch claude/replay-1373-p1373, head 20254b6577 (main merged at 43b63f0872).

Source's engine mark_prover (pin 229359883bbc, tree and ten digests verified, unmodified, env -i, 78 single-thread chunks): n=29 20,535 of 20,535 excluded, n=41 37,526 of 37,526, n=42 3,611 of 3,611; 0 open, 0 not reached; 1,568.7 + 11,274.6 + 5,801.0 CPU-s (5.18 CPU-h).
Clean-room engine rlb_exclude (packet file unchanged, frozen digest verified): n=29 all 20,535 excluded (8,710.4 CPU-s); n=42 602 excluded (the review's sample completed with its 194 unreached classes, plus rank 6 mod 12), 3,009 not run (8,943.2 CPU-s); n=41 the review's 293 only, not extended.
Comparison run: mark_prover on the source's own representatives reproduces the published n=29 counts exactly (5,467 / 162,713 / 109 / 10). Review's three sample lines reproduced identically.
Total 10.9 CPU-h of the 12 CPU-h lane cap; largest process 1,541 CPU-s.
Deviations: clean-room n=42 not run in full (about 16 CPU-h needed, 3 left); two unnamed runs added (0.77 CPU-h); raw clean-room receipts not retained (digests and all rows kept).
Held for the owner: whether one source-engine replay plus this coverage suffices for 41 and 42 (review finding F2: that engine restates issue 1363's); whether to finish 42 (about 15 CPU-h) and 41 (18 to 20) with the clean-room engine. Review Q1, Q3, Q4 untouched.
packing-validate --edit passes on the head. Bead left open for the coordinator.
