---
type: is
id: is-01magmchz5552hk1gntvwby6fn
title: Stage-4 exact verification of upper bounds in issues 1359, 1365, 1366, 1367, 1369, 1370, 1371, 1372
kind: task
status: closed
priority: 2
version: 5
delegate: lane-rub
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T05:01:07.429Z
updated_at: 2026-12-23T07:18:26.661Z
started_at: 2026-12-23T05:01:09.825Z
closed_at: 2026-12-23T07:18:26.661Z
close_reason: "Review merged in PR 1376: 28 counts pass on two exact routes"
resolution: null
duplicate_of: null
---

## Notes

lane-rub, 2026-12-23: Stage 4 verification done; draft PR 1376 (branch claude/review-ub-1223-rub), bead left open for the coordinator.

Result: all 28 packings (issues 1359, 1365, 1366, 1367, 1369, 1370, 1371, 1372) pass both exact routes (sqpack.witness.exact_verify, GMP, all pairs; clean-room Fraction verifier r1318_exact.py reused unchanged on pin and Witness/v2), exact agreement on side, wall clearance and pair gap; each issue's 12-place side is the exact ceiling. 140 of 140 controls as planned (scale-down by 1e-9 and two planted overlaps refused by both routes at every count). Every new side strictly below the standing side. Option D (think-b0w5): within_margin false at 27 counts by devtools.contraction_margin; 636 standing is algebraic (Goebel), tool refuses it, margin 0 derived from its 2,250 touching pairs. 110: house T-174 (W-known-best-n110), gain 0.002217269129..., not a restatement.

Pins: JoostdeWinter/square-packing at c2621e8b51b328610b5322ca800105b0b1b5cdc6 (MIT); cubres/unit-square-certificates at d0551b8ae0ff71aa44204c25301cb3b13e2f30d6 (Apache 2.0). Digests in the packet's out/custody.json and out/summary.json.

Not checked: no program of a source opened or run; no Kaggle data and no attachment fetched (pointer sides of 1279 and 1362 are as the reporters read them).

Held for the owner (ten questions in the review): attribution where a public parent is named; accounts (JoostdeWinter641 beside JoostdeWinter; cubres asking for credit name prvsiyan); licence acceptability; kind per count; report order at 735, 911, 912 against 1278 and 1281 and at 762, 801, 861, 912 and 19 counts against pointers 1362 and 1279; Kaggle scores; registration in the 325..1024 partition and adoption at 110; 1e-12 padding of 1369's certificates; claim value; AI statement.

Cost: about 100 CPU-minutes (cap 3 CPU-hours). Local packing-validate --edit: 69 of 71 steps passed first time; a dead anchor was fixed and check_documentation re-run green; the type floor was killed for memory on the shared machine (see the lane report for the retry).

lane-rub, later on 2026-12-23: head 85a0e391cd; hosted CI green on the head (Packing validation, Certificate page, Branch mergeability; typecheck included). The local type floor was killed for memory twice on the shared machine and was not retried a third time; the five packet programs pass basedpyright alone (0 errors).
