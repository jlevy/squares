---
type: is
id: is-01mapn1evd20cacq8x3j3qf5ay
title: Evidence entries for T-387 and T-388 still call T-180 V0/C1 and unreplayed (~5,000 CPU-h)
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-25T13:07:58.957Z
updated_at: 2026-12-25T13:07:58.957Z
---
Found while addressing PR #1445 reviews A4/B1 (think-43dh, think-vg7p), outside both reviews' scope. packing/frontier/evidence.yaml: E-de-winter-1042-t180-conditional-report (note and limitations, around lines 73415-73431) and E-de-winter-1060-v0-conditional-report carry the same sentence the PR reworded in results.yaml T-387/T-388: T-180 V0/C1, ~5,000 CPU-h, not replayed under compute policy. T-180 has stood at V3/C3 since 2026-12-20 (#1350, T-456). These are dated audit records (source_reviewed 2026-12-10), so the owner or the next record pass decides whether to add a dated note there; rungs are unaffected (the unreplayed reflected corner modifications hold both at V0/C1).
