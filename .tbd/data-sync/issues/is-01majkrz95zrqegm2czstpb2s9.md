---
type: is
id: is-01majkrz95zrqegm2czstpb2s9
title: Stage-4 review of issue 1405 (s(521) = 23), after the 1399 review whose checker it uses
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1405
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T23:28:54.565Z
updated_at: 2026-12-24T03:09:07.944Z
started_at: 2026-12-24T01:19:38.398Z
closed_at: 2026-12-24T03:09:07.944Z
close_reason: Review merged in PR 1411
resolution: null
duplicate_of: null
---

## Notes

lane-r1405, 2026-12-24: stage 4 review of issue 1405 delivered as draft pull request 1411
(branch claude/review-1405-r1405, head 22c3b977bc). Bead left open for the coordinator.

Result: the claim s(521) = 23 is NOT CHECKED. Both attachments answered HTTP 403 through
the session proxy (one attempt each, 01:20:38Z); no other route tried. Nothing found
contradicts the claim; nothing verifies it. No rung, no registry record, no
result-requests.yaml row.

What the lane did instead: an audit of the exact C checker the claim rests on
(exact/verify_exact.c at asa20261224/squares-k2-minus-8@c3938276, the source of issue
1399). Read in full against PROOF.md, no defect found; general in the side, side 23
inside every hypothesis; eight planted bad certificates, none accepted (one search
killed at the 20-minute limit after printing 43 open boxes, before REJECTED); bounds
below exact values on 7,014 boxes (least gap 16,422 ticks against a slack of 16,384);
three of four mutations of the bounds caught, a dropped second-order remainder not
caught. Findings F4 to F8, F10, F11 bear on issue 1399's entry.

Review: docs/project/reviews/review-2026-12-24-tessera-1405-s521-exact.md
Packet: packing/resources/web/tessera-1405-review-2026-12-24/ (52 files)
Cost: about 51 CPU-minutes of computation, plus one packing-validate --edit.

Owner questions (decided by no one): (1) how the witness is obtained and retained; with
the file a full replay is 14 to 17 CPU-minutes; (2) evidence class of a lower bound
resting on one exact C program and a hand proof; (3) credit between the pseudonym
Tessera and asa.jp; (4) whether this checker audit carries to the entry of issue 1399;
(5) a Lean proof for side 23; (6) relation of issues 1399 and 1405; (7) a reviewer of
another model family (reviewer Claude Fable 5.2, checker by Claude Opus 5.6).

Questions for the reporter are in the review (publish side23-cover.txt and the twelve
logs in a repository; one PROVED run or twelve PARTIAL runs; digest of the archive's
verify_exact.c; which seed; which models). Nothing was posted on the issue.
