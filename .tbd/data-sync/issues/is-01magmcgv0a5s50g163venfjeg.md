---
type: is
id: is-01magmcgv0a5s50g163venfjeg
title: "Blind stage-4 review of issues 1368, 1360, 1364 (de Winter: s(30)=6, s(30)>=299/50, near-axis bound)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r30
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T05:01:06.272Z
updated_at: 2026-12-23T09:02:05.924Z
started_at: 2026-12-23T05:01:09.006Z
closed_at: 2026-12-23T09:02:05.924Z
close_reason: "Review merged in PR 1380: no error located, s(30)=6 not confirmed"
resolution: null
duplicate_of: null
---

## Notes

lane-r30, 2026-12-23. Blind stage 4 review of issues 1368, 1360, 1364 delivered as draft PR 1380
(branch claude/review-1368-s30-r30, head 4d6ee71ca7 when opened).

- Review: docs/project/reviews/review-2026-12-23-de-winter-1368-1360-1364-s30.md
- Packet: packing/resources/web/de-winter-1368-review-2026-12-23/ (pin, three digest files, programs, receipts)
- No registry record. No evidence class, credit or priority decided: six owner questions O1 to O6 in the review.

Result: no error located, claim not confirmed. Reduction, 33-mark cover and 2,751 classes verified here.
280 classes (hash sample of 121 and all 164 conditional) reproduced with the producer's solvers, all counters
equal. Group-width lemma read and attacked numerically, not verified as a proof: named as the weakest step (F2).
Search has one implementation and no certificates (F1). Minor: mark attribution, second-check wording,
search test cannot reach the width rule, AI-statement mismatch on 1360 and 1364.

Cost: about 2.6 CPU-hours of 6 (out/cpu-ledger.json). Deviations D1 to D5 in the review (no clean-room class
checker, K4 not run; four programs written after the checker freeze; 30-minute cap applied per solver process
in CPU time on an oversubscribed machine; replay order; the source's driver replaced by a launcher).

Left for the coordinator: owner questions, merge, issue comments. Bead left open.
