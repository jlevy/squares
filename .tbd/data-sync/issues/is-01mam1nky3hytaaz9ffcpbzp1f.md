---
type: is
id: is-01mam1nky3hytaaz9ffcpbzp1f
title: Fix Figure 3 envelopes, finite winners, and Hosono crossover
kind: bug
status: in_progress
priority: 1
version: 2
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-remediate-1339
labels:
  - review
dependencies: []
parent_id: is-01mam1m6918gybpavj6t2q00x9
hold: null
hold_until: null
created_at: 2026-12-24T12:50:59.138Z
updated_at: 2026-12-24T16:41:47.062Z
started_at: 2026-12-24T16:41:47.061Z
---
Figure 3 calls selected Ryu lower-bound values exact c*, labels curves as best while omitting the A-042 fixed-deficit floor and verified atlas ceilings at k=10,11,18, and treats the competitor-specific crossover at 143652 as the first global one. Use the actual envelope where advertised or label the selected comparisons and interpolated segments. The first global tie is 143917, first strict lead 144454, and permanent strict lead starts at 145265. Clarify last Fang wins and ties in the A-024 comparison. Keep strict and weak Ryu projections and breakpoint tests intact. See the verified enumerations and source links in think-10om.
