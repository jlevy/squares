---
type: is
id: is-01mahmmq9d4t3zj5r23ydvjjyt
title: "Stage-4 review of issue 1390 (cubres: upper bounds at five counts)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1390
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T14:24:49.453Z
updated_at: 2026-12-23T15:49:40.952Z
started_at: 2026-12-23T14:25:14.026Z
closed_at: 2026-12-23T15:49:40.952Z
close_reason: Review merged in PR 1393
resolution: null
duplicate_of: null
---

## Notes

lane-r1390, 2026-12-23: stage 4 verification of issue 1390 done; draft PR 1393 (branch claude/review-1390-r1390, final head caec47c1e4, hosted CI green; origin/main bce517fc67 merged in).

Source pinned at cubres/unit-square-certificates@2142d6b4a4af13b909e199b91038d0f0ec356d8f. Plan frozen cd4f77f96d (before any source object), subjects cc9ac0250d (before any source program; none opened), receipts and findings 89f833cbd7.

Verdict: all five valid on both exact routes (sqpack exact_verify GMP all pairs; r1318_exact.py on pin and Witness/v2), exact agreement; each 12-place side is the exact ceiling; 25/25 controls as planned; 1,269,517 pairs.
Exact sides: 603 24.981007542937360810242429; 654 25.986122340959481036293255; 707 26.991645109443620498268501; 762 27.995594884204880514744218; 819 28.999827218611368806477912.
Gains over the standing partition witnesses (no T- id): 0.000469546225365689757571; 0.001369592358791563706745; 0.003480035988717101731499; 0.004405115795119485255782; 0.000172781388631193522088.
Option D within_margin false at all five against standing; false at 762 against issue 1369's certificate (gain 0.000496862803677973817724, 1.8e7 margins; same arrangement by measure, 4 squares moved beyond 0.1); false at 707 against issue 1278's latest (gain 1.63e-3; no symmetry pairing).
Padding: pairs about 1e-13 apart, own margin 2.4e-12 to 2.7e-12.
Eighteen findings, all notes. Owner questions held: credit and the cubres/prvsiyan account; licence; kind; report order at 707, 762, 603, 654; the reporter says shorter public coordinates exist at all five counts and certifies none; registration path; padded certificates; claim value; AI statement.
Not checked: source programs (not opened), Kaggle, attachments of 1279 and 1362.
CPU: about 15 minutes of the 2-hour cap.
