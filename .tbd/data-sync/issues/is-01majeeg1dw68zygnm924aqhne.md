---
type: is
id: is-01majeeg1dw68zygnm924aqhne
title: Triage issue 1399 (s(k^2-8) = k for k >= 24, Lean 4) and batched watch reads
kind: task
status: closed
priority: 2
version: 4
delegate: lane-t1385
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T21:55:48.396Z
updated_at: 2026-12-23T23:28:42.459Z
started_at: 2026-12-23T21:55:54.843Z
closed_at: 2026-12-23T23:28:42.459Z
close_reason: Merged in PR 1401
resolution: null
duplicate_of: null
---

## Notes

23 December 2026, lane-t1385: done on branch claude/intake-1399-triage, draft PR 1401, head 8a2a88bb2ada5120ff45dde4946166719265b8c0 (two commits and a merge of main at 301806fcfb). Entry 1399 entered with triage pending, result exact-family-k2-minus-8-k24-onwards-lean queued on the new import bead think-bqrb, review bead think-v1dc; intake label added to the issue. Reading against main: T-458 and T-462 are lower bounds below k (k - 0.95/k < s(k^2 - 8) <= k on main); the claim s(k^2 - 8) = k contradicts neither, and every standing side at the 81 counts k^2 - 8 <= n <= k^2, 24 <= k <= 32, is exactly k. Watch reads: Hakkush-07/square-packing cf7b2ad (think-c2ve, note appended), JoostdeWinter/joostdewinter.github.io 2f45475, jlevy/squares 301806f. No watch read of asa20261224/squares-k2-minus-8: the sweep reports a read of a repository no packet or register source cites as one to remove. packing-validate --records passed after the last edit; check_requests --github 0 differences at 22:17Z. No owner question decided; they are listed in the entry's last note and in think-bqrb's title.
