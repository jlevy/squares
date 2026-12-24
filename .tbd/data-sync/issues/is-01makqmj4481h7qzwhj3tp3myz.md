---
type: is
id: is-01makqmj4481h7qzwhj3tp3myz
title: "Blind review of issue 1418: upper bounds for 17 counts between 342 and 975 (de Winter)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1418
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-24T09:55:38.756Z
updated_at: 2026-12-24T11:20:18.937Z
started_at: 2026-12-24T09:55:40.134Z
closed_at: 2026-12-24T11:20:18.937Z
close_reason: Review merged in PR 1423
resolution: null
duplicate_of: null
---

## Notes

lane-r1418, 2026-12-24: blind stage-4 review of issue 1418 in progress on branch claude/review-1418-r1418.
- Plan, controls and issue text frozen and pushed at 57911d4784 before any object of the source was fetched; subjects, r1418_extent.py, r1418_fractions.py and the self-test receipt frozen at 991741a386 before any source program was opened (none opened).
- Source pinned at JoostdeWinter/square-packing 91e42d4063328cdf33bc66b3e1a76f2c9587a198, folder seventeen_packings_dec24 (85 files extracted, SHA256SUMS 77 of 77).
- Running: Route 1 + Route 2 + five controls per count, option D, identity, lineage.


lane-r1418, 2026-12-24, done: draft pull request 1423 on branch claude/review-1418-r1418, head ec5c06fb06, with origin/main at 56ee56a22e merged in. Hosted CI on the head: 16 succeeded (packing-required among them), 53 skipped by scope, none failed or pending; suite-c 630 s. packing-validate --edit on the head: all 71 steps passed.
- Verdict: all seventeen packings (342, 370, 405, 409, 461, 553, 582, 635, 640, 643, 736, 759, 794, 918, 919, 970, 975) valid on both exact routes with exact agreement; 85 of 85 controls as planned; 3,992,205 pairs; each issue side is the exact 12-place ceiling; each side below the standing one; option D within_margin false at all seventeen and against issue 1395's 342 and 461 and issue 1369's 461. No rung proposed, no registry record, result-requests.yaml untouched.
- Findings frozen at 76b35d955f (22 notes, none blocking). Review: docs/project/reviews/review-2026-12-24-de-winter-1418-upper-bounds-17-counts.md; packet: packing/resources/web/de-winter-1418-review-2026-12-24/.
- Not measured: option D and identity against issue 1362's 970 and 975, and the new 794 against issue 1362's 738 (the attachment answered HTTP 403, one attempt); issue 1279's sides (never held); Kaggle scores and the nine public sides not held here (stated, not checked).
- Held for the owner, decided nowhere: report order against Kaggle scores without coordinates ("equal" at 409 and 461) and against issues 1279, 1281, 1362, 1369; whether issue 1395's 342 and 461 are superseded; credit of starting-packing authors; licences (794 and 919 stated under CC BY-SA 4.0; Donart's 683 with no licence file, used in 405 and 970); whether related constructions across counts (582 and 736; 794 and issue 1362's 738) are recorded separately; kind; the 1e-14 margin of thirteen certificates; the claim value; the AI statement; a maintained lineage tool.
- Not merged, not marked ready, no issue comment: the coordinator does those. Bead left open as briefed.
