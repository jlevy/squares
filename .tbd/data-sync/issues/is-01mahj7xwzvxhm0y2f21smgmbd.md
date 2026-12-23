---
type: is
id: is-01mahj7xwzvxhm0y2f21smgmbd
title: "Records pass 23 Dec (c): bring review notes on entries 1363, 1372, 1373, 1375, 1379 and two watch reads into line with wave 5a (T-460, T-461, T-462)"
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
created_at: 2026-12-23T13:42:53.087Z
updated_at: 2026-12-23T15:18:13.176Z
started_at: 2026-12-23T13:43:09.443Z
closed_at: 2026-12-23T15:18:13.172Z
close_reason: Merged in PR 1389
resolution: null
duplicate_of: null
---

## Notes

lane-t1385, 2026-12-23: draft PR 1389 (branch claude/intake-records-1223c), three files, two commits and a merge of main (11fee112f7).

Commit 1 (050d4e6aab, hosted CI green, 16 success): the stale notes on entries 1363, 1372, 1373, 1375, 1379 and the two watch notes of think-qx0o and think-iq86 dated or corrected against T-460, T-461, T-462; at 29 the standing bound is T-461's 5849/1000 and 1373's claim is exactly 0.041 above; 1373's owner question on recording 5.890 beside T-461 stays open.

Commit 2 (head 911ace7123): closes of 1363, 1372, 1379 with the owner's final replies (T-461 V3/C3, T-460 V3/C3, T-462 V3/C2 for both results; each reply agrees with main, deployment not checked); entry 1373's planned-replay line replaced by the addendum of PR 1388; first watch read of cyanseek/square-contraction-bounds at 5ee4e41406 (git only); main read through 11fee112f7.

Hosted CI on the head 911ace7123: 14 success, suite-c FAILED on a timeout (fast behavioral tests, shard C: command timed out after 900 s against a recorded 190 s; no test failure printed), packing-required after it. A runner hang by its shape; the same shard was green on commit 1, and commit 2 changes two YAML records and one release record. Not re-run.

Local: packing-validate --records passed (55 steps). check_requests --github ends at 1 difference, not 0: issue 1390 (cubres, opened 13:57:28Z, upper bounds at five counts) is new and not entered here; the watch note says so. Bead left open.
