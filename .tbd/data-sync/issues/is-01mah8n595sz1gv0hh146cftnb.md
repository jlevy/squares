---
type: is
id: is-01mah8n595sz1gv0hh146cftnb
title: Replay the remaining 18 compiled evaluations of issue 1357 (FFMeat s(28)), addendum to the 23 Dec review
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1357
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T10:55:20.869Z
updated_at: 2026-12-24T02:52:49.283Z
started_at: 2026-12-23T10:55:35.501Z
closed_at: 2026-12-24T02:52:49.283Z
close_reason: Replay merged in PR 1409
resolution: null
duplicate_of: null
---

## Notes

lane-r1357, 2026-12-24T02:40Z. Replay finished; draft PR 1409 (branch claude/replay-1357-r1357b) holds the addendum and receipts. Bead left open for the coordinator.

What was run, on the pin d0f86062 from a fresh clone (manifest 157 of 157), with the packet's driver unchanged:
- The 18 evaluations the review left unrun: all 18 returned true, none stopped, none failed. 53,906 CPU-s against 20,789 producer seconds (2.59 times; 2.02 to 3.03).
- With the first replay's 9, all 27 have returned true on this machine; 9,094 of 9,094 classes decided here.
- The first replay's nine, run again: all true, each compiled module byte-identical to the first replay's (11,892 CPU-s).
- The 86 kernel-only modules rebuilt from the unchanged files (Global.Blocks whole), then Sq28.Results, Sq28.Solution and the root file compiled; largest resident 4,752 MB (Global.AllMasks), no process reached 6 GiB.
- Axiom report of Sq28.squares_in_squares_28: propext, Classical.choice, Quot.sound and the 27 generated assertions, equal as a list to the producer's results/theorem-axioms.txt.
- Lane total in the driver's logs: 116 lean runs, 66,923 CPU-s, 18.59 CPU-hours of the 21 allowed.

Where: addendum at the end of docs/project/reviews/review-2026-12-23-ffmeat-1357-s28-exact-lean.md; receipts in packing/resources/web/ffmeat-1357-review-2026-12-23/replay-remaining-2026-12-23/ (digests.txt).

Not done: leanchecker, a second kernel, the source's type audit, the C++ checkers, an independent search. No rung stated, no registry record, result-requests.yaml untouched.

For the owner or the import lane: T-465 and its two evidence entries on main still say 18 of 27 evaluations had not been rebuilt here.
