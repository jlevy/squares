---
type: is
id: is-01m8tmjz2016wvced8n8hdx4cn
title: Stage 4 blind review of issue 1115's 18-square case exclusion
kind: task
status: closed
priority: 2
version: 5
delegate: r1115
labels:
  - intake
  - review
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-02T05:45:38.111Z
updated_at: 2026-12-02T09:03:29.573Z
started_at: 2026-12-02T05:45:44.707Z
closed_at: 2026-12-02T09:03:29.565Z
close_reason: Review merged in PR 1122
resolution: null
duplicate_of: null
---
Blind stage 4 mathematical review (lane r1115) of jlevy/squares issue 1115: zengxiaohan66-ui's conditional claim that 18 unit squares, 16 axis-parallel and two with reduced tilt in [36 deg, 45 deg], need a container of side at least 603/125. Source pin zengxiaohan66-ui/square-packing-18-case-exclusion at 096d5e4aa92c365dabb3c4efbfbc0aa8972573b6. Branch claude/intake-2026-12-02-review-1115. Deliverables: review doc docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md, packet packing/resources/web/zeng-n18-1115-review-2026-12-02/, document-map and SYNOPSIS rows. No registry records. Import bead: think-omud.

## Notes

2 December 2026, lane r1115. Blind stage 4 review of issue 1115 done. Verdict: proved; no gap; no blocking or major finding (F1 minor: the source's verify.py depends on assertions being enabled; F2 to F6 notes). Draft pull request 1122 (branch claude/intake-2026-12-02-review-1115, head 8b18000233), labels intake and n-18; local packing-validate --edit and --records pass; hosted CI green at 8b18000233 (16 succeeded, 64 skipped, none failed; packing-required and pages-required succeeded; one deep-gate-required run cancelled by the workflow's own concurrency group when the two label events arrived together). Review: docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md; packet: packing/resources/web/zeng-n18-1115-review-2026-12-02/. Freezes: plan 452a06bbad, checkers 0823898e9d and ba429d3540, findings 49d0e4644b. No registry record, no retention, no reply. About 1.9 CPU-hours of the 40 cap.

Held for the owner (not decided by this lane): whether and as what the exclusion is registered (the record's kind `case exclusion` fits its wording; T-035 is the instance on main); licence (none in the source); credit (the handle); the draft significance (none on main; the review reads the nearest anchor as S2). Facts: the family holds neither record packing (10 parallel + 8 tilted, and 12 + 6, all at 24.295 degrees); the search's least side in the family is 4.9066926 (both tilts at 36 degrees), an exactly verified family packing at 4.9066937; with the two tilts free the search's least is 4 + 2/sqrt 5 = 4.8944.

Disclosed departures: the six mixed-integer runs were chosen after that program was frozen (all six reported; the run at d = 0.8235 was added to get a margin outside solver tolerance); the search driver's last step was rerun alone after the host's two-hour limit stopped the driver.
