---
type: is
id: is-01ma27yvc3zh0w7rq37yg42hv9
title: "Replay #1293 (Bystrov s(18) = (7+sqrt(7))/2) remaining 38/187 Lean 4 classes (~14-31 CPU-h) to close n=18 at V3/C3"
kind: task
status: open
priority: 2
version: 2
labels:
  - intake
  - validation
  - n-18
dependencies: []
created_at: 2026-12-17T14:54:33.346Z
updated_at: 2026-12-20T21:18:41.901Z
---
Issue #1293 (Viktor Bystrov, @b8287ded + 313 MB tarball): Stage 4 review (review-2026-12-16-bystrov-1293-s18-lean.md) replayed upper bound, reduction, and 149/187 classes in Lean (118 in nanoda) with 0 escape tokens. Replaying the remaining 38 classes (including the 18 leaf classes carrying (7+sqrt(7))/2; ~13.6-31 CPU-h) promotes #1293 to V3/C3 proof-assistant-checked and closes open case n=18.

## Notes

2026-12-20: n = 18 is now CLOSED at V3/C3 via #1348 (T-383 promoted, T-455 registered, PR #1349, 4f4819354e). This bead now specifically tracks promoting Bystrov's Lean 4 formalization T-451 (#1293, currently V0/C1 S5) once elan/lake compute is available.
