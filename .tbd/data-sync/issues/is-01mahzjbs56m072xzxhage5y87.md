---
type: is
id: is-01mahzjbs56m072xzxhage5y87
title: "Stage-4 review of issue 1395 (de Winter: 14 upper bounds, 342..999)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1395
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T17:35:46.469Z
updated_at: 2026-12-23T19:55:34.354Z
started_at: 2026-12-23T17:36:11.696Z
closed_at: 2026-12-23T19:55:34.353Z
close_reason: Review merged in PR 1396
resolution: null
duplicate_of: null
---

## Notes

lane-r1395, 2026-12-23 UTC. Stage 4 review of issue 1395 delivered as draft PR 1396 (branch claude/review-1395-r1395, head d0135a122c at the time of this note).

Verdict: all fourteen certificates (342, 371, 411, 417, 461, 462, 542, 605, 644, 761, 868, 903, 989, 999) are valid on both exact routes (sqpack exact_verify, GMP, all pairs; the 1318 clean-room Fraction verifier on the pin and on the Witness/v2 file), with exact agreement, and each 12-place side of the issue is the exact ceiling. 70 of 70 controls as planned. Source pinned at JoostdeWinter/square-packing@8ae6f7c627e5500e59639b306dc732707f4129f7. No source program was opened or run; no Kaggle data fetched.

Against main: the standing verified side at each count is the n = 325..1024 partition witness (no T- id holds any of the fourteen as an upper bound; T-189's beyond-horizon sides at 342, 461, 542 are larger). Option D within_margin false at all fourteen. Also false at 461 against issue 1369's certificate and at 999 against issue 1278's latest. 605 is below the side on record for issue 1362 by 1.78e-4; option D and identity against that packing are NOT measured (the attachment of issue 1362 answered HTTP 403).

Identity against the standing packing: 342 and 868 pair under a symmetry (17 and 34 squares beyond 0.1), 644 moves 33; the other eleven do not pair. Lineage (new packet program r1395_parent.py, binary64): the new 605 contains all 556 squares of the author's 556 of issue 1278; 369 of 371 squares of the new 371 are in the new 411; the standing witness at the named start count is mostly present at 644, 761, 868, 903, 989, 411, and at six of those the manifest's holder is not the author the issue names.

Two author statements not reproduced, neither touching a bound: the 461 "best public" difference is the gain over issue 1369's certificate cut, not rounded, at 8 places; the README's "nine squares moved by more than 0.05" at 342 against 20 measured.

Nineteen findings, all notes. Owner questions listed in the review, not decided: credit of the starting packings' authors and the kept credit lines; kind per count; 605 and the pinwheel credit; report order against Kaggle scores without coordinates and against issues 1278, 1279, 1362, 1369; registration path into the partition; licences and the GeiserX notice; the witness claim value; the AI statement; whether the lineage measurement becomes a maintained tool (OR-1).

Cost: about 95 CPU-minutes of checking and measurement (cap two CPU-hours; longest single computation 930 CPU-seconds), plus one packing-validate --edit run. No registry record, no result-requests change. Bead left open for the coordinator.

CI on d0135a122c: 16 check runs succeeded (packing-required and pages-required among them), 53 skipped by scope, none failed. PR 1396 stays a draft; not merged, not marked ready.
