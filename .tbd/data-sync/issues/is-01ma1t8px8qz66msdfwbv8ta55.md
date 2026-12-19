---
type: is
id: is-01ma1t8px8qz66msdfwbv8ta55
title: "Blind stage-4 review of issue 1318 (de Winter: certified upper bounds at n=544, 581, 902, folder kaggle_level_dec17)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1318
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-17T10:55:16.391Z
updated_at: 2026-12-17T11:50:21.312Z
started_at: 2026-12-17T10:55:17.548Z
closed_at: 2026-12-17T11:50:21.307Z
close_reason: PR 1320 merged; review on main, nothing registered
resolution: null
duplicate_of: null
---

## Notes

2026-12-17 lane-r1318: review done, draft PR 1320 (branch claude/review-1318-q7m4, head 4ff7c8e5c4 at opening). Source pinned at JoostdeWinter/square-packing 94b9193cde3e960b6e10b816790cdbcd50e9e88d, folder kaggle_level_dec17. All three certificates pass on two exact routes (sqpack exact_verify GMP all pairs; clean-room r1318_exact.py on the integer certificate and on the Witness/v2 file), exact agreement, 12 of 12 controls refused by both, 13 of 13 self-tests. Sides: 544 = 464729092681633845713/19531250000000000000 (23.7941295452996529005056), 581 = 240173582829945165627/9765625000000000000 (24.5937748817863849602048), 902 = 305140787740619704216119/10^22 (30.5140787740619704216119). Exact gains over the standing sides 0.0015751767511036994944, 0.0022682360107272397952, 0.0025790446361763783881; option D within_margin false at all three. Identity measured: 544 keeps most of the standing arrangement with a changed joint; 581 and 902 match the standing packing under no symmetry. The author's verify.py was read then run isolated: exit 0, all numbers equal. Nothing registered; no registry, witness, result-requests or intake-watch edit. Owner questions (none decided): credit per count; licences of the Kaggle parents; kind; the earlier Kaggle scores with non-public coordinates; gain mostly public already at 544 and 902 (pointer issue 1281, think-224f); registration path; the claim value and extra blocks; which AI statement.
